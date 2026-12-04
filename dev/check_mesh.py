#!/usr/bin/env python3
# Copyright 2026 Enactic, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# SPDX-License-Identifier: Apache-2.0
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pycollada", "scipy", "trimesh"]
# ///
"""Read-only checks for one visual, collision mesh or explicitly declared convex STL."""
import argparse
import sys
from pathlib import Path

try:
    import numpy as np
    import trimesh
    from scipy.spatial import ConvexHull, QhullError
except ImportError as exc:
    print(f'Unable to check mesh: {exc}. Run this script with `uv run`, '
          'or install NumPy, SciPy, trimesh and pycollada.', file=sys.stderr)
    sys.exit(2)


def primitives(path, errors):
    """Yield triangle coordinates, authored normals and the local-to-metre matrix."""
    if path.suffix.lower() == '.stl':
        from trimesh.exchange.stl import load_stl
        with path.open('rb') as stream:
            data = load_stl(stream)
        solids = data.get('geometry', {'stl': data})
        for solid in solids.values():
            triangles = solid['vertices'][solid['faces']]
            normals = solid.get('face_normals')
            yield 'STL', triangles, normals[:, None, :] if normals is not None else None, np.eye(4)
        return

    if path.suffix.lower() != '.dae':
        raise ValueError('supported formats are DAE and STL')
    import collada
    doc = collada.Collada(str(path))
    unit = doc.assetInfo.unitmeter
    unit = 1.0 if unit is None else unit
    # pycollada defaults absent or invalid declarations to Y_UP.
    axis = doc.xmlnode.findtext(doc.tag('asset') + '/' + doc.tag('up_axis'))
    axis = axis.strip() if axis else '(missing)'
    print(f'DAE unit={unit} m, up_axis={axis}')
    if axis != 'Z_UP':
        errors.append(
            f'DAE requires explicit <up_axis>Z_UP</up_axis>; found {axis}')
    if doc.scene is None or not np.isfinite(unit) or unit <= 0:
        raise ValueError(
            'expected an active DAE scene and a positive length unit')
    for index, instance in enumerate(doc.scene.objects('geometry')):
        matrix = np.array(instance.matrix, dtype=float, copy=True)
        matrix[:3] *= unit
        for part in instance.original.primitives:
            if not isinstance(part, collada.triangleset.TriangleSet):
                if not hasattr(part, 'triangleset'):
                    raise ValueError(
                        f'unsupported DAE primitive: {type(part).__name__}')
                part = part.triangleset()
            normals = part.normal[part.normal_index] if part.normal_index is not None else None
            yield f'{instance.original.id}[{index}]', part.vertex[part.vertex_index], normals, matrix


def topology(triangles, collision, strict):
    # Exact positional welding joins STL corners and DAE normal seams, without closing gaps.
    points, indices = np.unique(
        triangles.reshape(-1, 3), axis=0, return_inverse=True)
    faces = indices.reshape(-1, 3)
    mesh = trimesh.Trimesh(points, faces, process=False)
    edges = mesh.edges_sorted
    _, inverse, counts = np.unique(
        edges, axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    order = inverse.argsort()
    shared = inverse[order[1:]] == inverse[order[:-1]]
    pairs = np.column_stack((order[1:][shared] // 3, order[:-1][shared] // 3))
    labels = trimesh.graph.connected_component_labels(
        pairs, node_count=len(faces))
    sizes = np.bincount(labels)
    bad = []
    if not mesh.is_winding_consistent:
        bad.append('inconsistent winding along shared edges')
    closed = np.ones(len(sizes), dtype=bool)
    closed[labels[(counts[inverse].reshape(-1, 3) != 2).any(axis=1)]] = False
    shifted = triangles - points.mean(axis=0)
    volumes = np.bincount(labels, weights=np.einsum(
        'ij,ij->i', shifted[:, 0], np.cross(shifted[:, 1], shifted[:, 2])) / 6)
    if np.any(closed & (volumes <= 0)):
        bad.append('closed shell with inward winding or zero signed volume')
    if collision:
        for label, count in [('open edges', np.count_nonzero(counts == 1)), ('non-manifold edges', np.count_nonzero(counts > 2)),
                             ('fragments (1-3 triangles)', np.count_nonzero(sizes <= 3))]:
            if count:
                bad.append(f'{label}: {count}')
    if strict:
        import open3d as o3d
        surface = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(points),
                                            o3d.utility.Vector3iVector(faces))
        if len(sizes) != 1:
            bad.append(f'expected one connected shell, found {len(sizes)}')
        if not surface.is_vertex_manifold():
            bad.append('non-manifold vertices')
        if surface.is_self_intersecting():
            bad.append('self-intersection')
        if len(np.unique(np.sort(faces, axis=1), axis=0)) != len(faces):
            bad.append('duplicate faces')
        try:
            hull = ConvexHull(points)
            # Float32 STL vertices can shift nearly coplanar hull facets.
            if not np.isclose(volumes.sum(), hull.volume, rtol=1e-6, atol=0):
                bad.append('signed volume differs from convex hull')
        except QhullError:
            bad.append('no three-dimensional convex hull')
    return bad


def check(args):
    strict = args.role == 'convex'
    if strict and args.mesh.suffix.lower() != '.stl':
        raise ValueError('convex mode expects a declared convex STL')
    if args.max_span is not None and (not np.isfinite(args.max_span) or args.max_span <= 0):
        raise ValueError('--max-span must be a positive length in metres')
    scale = np.array(args.scale)
    if not np.isfinite(scale).all() or (scale == 0).any():
        raise ValueError('invalid URDF scale (zero or non-finite)')
    print(f'URDF scale={scale.tolist()}')
    parts, bounds, warnings = {}, [], []
    errors = []
    for name, triangles, normals, matrix in primitives(args.mesh, errors):
        if not len(triangles) or not np.isfinite(triangles).all():
            raise ValueError(f'{name}: empty or non-finite geometry')
        linear = matrix[:3, :3]
        transformed = (triangles @ linear.T + matrix[:3, 3]) * scale
        if not np.isfinite(transformed).all() or np.linalg.det(linear) == 0:
            raise ValueError(f'{name}: invalid scene transform')
        bounds.extend([transformed.min(axis=(0, 1)),
                      transformed.max(axis=(0, 1))])
        if np.linalg.det(scale[:, None] * linear) < 0:
            print(f'NOTE {name}: mirrored instance; verify intended handedness')
        triangles = triangles.astype(float)
        cross = np.cross(triangles[:, 1] - triangles[:, 0],
                         triangles[:, 2] - triangles[:, 0])
        if (np.linalg.norm(cross, axis=1) == 0).any():
            warnings.append(f'{name}: zero-area triangles')
        if normals is None:
            print(
                f'NOTE {name}: no authored normals; inspect shading in the consumer')
        else:
            if not np.isfinite(normals).all() or (np.linalg.norm(normals, axis=-1) == 0).any():
                warnings.append(f'{name}: zero or non-finite authored normals')
            backwards = (np.einsum('ij,ikj->ik', cross, normals)
                         < 0).any(axis=1)
            if backwards.any():
                warnings.append(
                    f'{name}: {backwards.sum()} faces with opposing authored normals')
        parts.setdefault(name, []).append(triangles)
    if not parts:
        raise ValueError('no triangle meshes')
    extent = np.ptp(bounds, axis=0)
    print(f'assembled size (m): {extent}')
    if args.max_span is not None and not np.isclose(extent.max(), args.max_span, rtol=0.01, atol=0):
        warnings.append(
            f'longest dimension differs from expected {args.max_span:g} m by over 1%')
    for name, group in parts.items():
        warnings.extend(f'{name}: {s}' for s in topology(
            np.concatenate(group), args.role != 'visual', strict))
    for message in warnings:
        print(('FAIL ' if strict else 'WARN ') + message)
    for message in errors:
        print('FAIL ' + message)
    return int(bool(errors) or (strict and bool(warnings)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=['visual', 'collision', 'convex'])
    parser.add_argument('mesh', type=Path)
    parser.add_argument('--scale', nargs=3, type=float,
                        default=(1, 1, 1), help='scale from generated URDF')
    parser.add_argument('--max-span', type=float,
                        help='known longest dimension in metres for this instance')
    try:
        sys.exit(check(parser.parse_args()))
    except (OSError, ValueError, ImportError) as exc:
        parser.exit(2, f'Unable to check mesh: {exc}\n')
