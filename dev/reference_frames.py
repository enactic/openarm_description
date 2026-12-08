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

"""Numbered component reference frames with depth-tested axes and local mounting normals."""

import json
import math
from pathlib import Path

import numpy as np
import trimesh
import yaml
from PIL import Image, ImageDraw, ImageFont
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from render_previews import (
    AXIS_COLOURS,
    BACKGROUND,
    ROOT,
    MeshCache,
    link_poses,
    look_at,
    orthographic_view,
    render,
    yaml_origin,
    view_direction,
    visual_primitives,
)

import pyrender
from OpenGL import GL

CONTEXT_MAX_ALPHA = 23
CONTEXT_MIN_ALPHA = 8


def normalized(vector):
    return vector / np.linalg.norm(vector)


def rgb(value):
    return tuple(bytes.fromhex(value[1:]))


class TransparentSurface(pyrender.Primitive):
    """Test surfaces against the opaque arrows without hiding later translucent fragments.

    pyrender enables depth writes for the forward pass and has no per-material
    switch. Scope the override to this primitive and restore it after drawing.
    """

    def _bind(self):
        super()._bind()
        GL.glDepthMask(GL.GL_FALSE)

    def _unbind(self):
        GL.glDepthMask(GL.GL_TRUE)
        super()._unbind()


def render_triangles(vertices, colours, alpha, width, height, *, background=BACKGROUND):
    """Render projected triangles with the same orthographic, flat-colour EGL path."""
    scene = pyrender.Scene(bg_color=np.array((*background, 255)) / 255.)
    # Screen X/Y are in pixels, while Z measures physical depth in metres.
    positions = np.asarray(vertices, dtype=np.float32).copy()
    positions[:, :, 0] -= width / 2
    positions[:, :, 1] = height / 2 - positions[:, :, 1]
    depth = positions[:, :, 2]
    zmin, zmax = float(depth.min()), float(depth.max())
    pose = np.eye(4)
    pose[2, 3] = zmax + 1.
    scene.add(pyrender.OrthographicCamera(xmag=width/2, ymag=height/2,
                                          znear=.5, zfar=2. + zmax-zmin), pose=pose)
    for opaque in (True, False):
        indices = np.flatnonzero((alpha == 255) == opaque)
        if not len(indices):
            continue
        if not opaque:
            indices = indices[np.argsort(
                depth[indices].mean(axis=1), kind="stable")]
        rgba = np.empty((len(indices), 3, 4), dtype=np.float32)
        rgba[:, :, :3] = colours[indices] / 255.
        rgba[:, :, 3] = alpha[indices, None] / 255.
        material = pyrender.MetallicRoughnessMaterial(
            baseColorFactor=[1., 1., 1., 1.], doubleSided=True, alphaMode="OPAQUE" if opaque else "BLEND")
        primitive_type = pyrender.Primitive if opaque else TransparentSurface
        primitive = primitive_type(positions=positions[indices].reshape(-1, 3),
                                   color_0=rgba.reshape(-1, 4), material=material)
        scene.add(pyrender.Mesh([primitive]))
    renderer = pyrender.OffscreenRenderer(width, height)
    try:
        return renderer.render(scene, flags=pyrender.RenderFlags.FLAT)[0]
    finally:
        renderer.delete()


def mean_layers(positions, mask):
    """Measure coverage only along sample rays around the drawn axes."""
    # With depth writes disabled, black at 1/8 opacity on white measures
    # the number of overlapping surfaces. Sample only around the arrows.
    transparency = render_triangles(positions, np.zeros_like(positions),
                                    np.full(len(positions), 32), mask.shape[1],
                                    mask.shape[0], background=(255, 255, 255))
    transmission = np.maximum(transparency[:, :, 0][mask != 0], 1) / 255.
    return np.minimum(20, np.log(transmission) / np.log1p(-32/255.)).mean()


def connected_parts(primitives):
    """Separate solids within each geometry instance along welded triangle edges."""
    # A COLLADA geometry can contain multiple solids of the same material.
    # Weld coincident corners for grouping only; render the original triangles.
    groups = {}
    for points, normals, _, key in primitives:
        groups.setdefault(key, []).append((points, normals))
    parts = []
    for key, entries in groups.items():
        vertices = np.concatenate([v for v, _ in entries])
        normals = np.concatenate([n for _, n in entries])
        quantized = np.rint(vertices / 2e-7).astype(np.int64)
        _, vertex_ids = np.unique(quantized, return_inverse=True, axis=0)
        faces = vertex_ids.reshape(-1, 3)
        # Shared corners can occur where two parts touch. Join only faces that
        # share a full edge after welding.
        edges = np.sort(
            faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
        _, edge_index = np.unique(edges, return_inverse=True, axis=0)
        incidence = csr_matrix(
            (np.ones(len(edge_index), bool),
             (edge_index, np.repeat(np.arange(len(faces)), 3))),
            shape=(edge_index.max() + 1, len(faces)),
        )
        count, by_face = connected_components(
            incidence.T @ incidence, directed=False)
        if count == 1:
            parts.append((vertices, normals, (*key, 0)))
            continue
        # Keep the largest solid first, with original triangle order within each solid.
        counts = np.bincount(by_face)
        grouped = np.split(np.argsort(
            by_face, kind="stable"), counts.cumsum()[:-1])
        for index, selected in enumerate(sorted(grouped, key=len, reverse=True)):
            corners = (3 * selected[:, None] + np.arange(3)).ravel()
            parts.append((vertices[corners], normals[corners], (*key, index)))
    return parts


def part_roles(parts, robot, refs):
    """For each reference, identify the supporting piece(s) to keep more visible."""
    meshes = {key: points.reshape(-1, 3, 3) for points, _, key in parts}
    face_normals = {k: np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
                    for k, t in meshes.items()}
    face_areas = {k: np.linalg.norm(n, axis=1)
                  for k, n in face_normals.items()}  # twice the area
    lo = {k: v.min(1) for k, v in meshes.items()}
    hi = {k: v.max(1) for k, v in meshes.items()}
    parent = {
        j.find("child").get("link"): j.find("parent").get("link") for j in robot.findall("joint")
    }
    links = {k[0] for k in meshes}
    span = {k: float(np.max(hi[k].max(0) - lo[k].min(0))) for k in meshes}
    extent = np.max([v.max(0) for v in hi.values()], axis=0) - np.min(
        [v.min(0) for v in lo.values()], axis=0
    )
    radius = np.clip(0.17 * np.median(extent), 0.008, 0.027)

    def distance_to_piece(key, point):
        triangles = meshes[key]
        # The nearest triangle box supplies an upper bound via any of its vertices.
        boxes = np.linalg.norm(np.maximum(np.maximum(
            lo[key] - point, point - hi[key]), 0), axis=1)
        upper = np.linalg.norm(triangles[boxes.argmin()] - point, axis=1).min()
        nearby = triangles[boxes <= upper + 1e-10]
        with np.errstate(invalid="ignore", divide="ignore"):
            hits = trimesh.triangles.closest_point(
                nearby, np.broadcast_to(point, (len(nearby), 3)))
        distances = np.linalg.norm(hits - point, axis=1)
        return np.min(distances[np.isfinite(distances)], initial=upper)

    def face_hit(key, point, direction):
        triangles = meshes[key]
        normals = face_normals[key]
        alignment = normals @ direction
        aligned = (alignment > 1e-14) & (alignment >= .90 * face_areas[key])
        faces = triangles[aligned]
        distance = np.einsum(
            "ij,ij->i", faces[:, 0] - point, normals[aligned]) / alignment[aligned]
        near = (distance >= -2e-6) & (distance <= radius * 2.7)
        if not near.any():
            return math.inf
        distance = distance[near]
        hits = point + distance[:, None] * direction
        weights = trimesh.triangles.points_to_barycentric(faces[near], hits)
        inside = np.all(weights >= -1e-7, axis=1)
        return max(0., distance[inside].min(initial=math.inf))

    def seating_plane(key, p, d):
        triangles = meshes[key]
        v = triangles - p
        width = np.abs(v @ d).max(1)
        areas = face_areas[key]
        mask = ((width <= max(.00015, .055 * radius))
                & (face_normals[key] @ d >= .90 * areas) & (areas > 1e-12))
        if not mask.any():
            return float("inf"), None
        faces = triangles[mask]
        closest = trimesh.triangles.closest_point(
            faces, np.broadcast_to(p, (len(faces), 3)))
        dist = np.linalg.norm(closest - p, axis=1)
        n = int(np.argmin(dist))
        if dist[n] > 1.65 * radius:
            return float("inf"), None
        return float(dist[n]), closest[n]

    def surrounds_seat(key, on_plane, direction):
        if span[key] <= 3.1 * radius:
            return False
        tris = meshes[key]
        axial = (tris.mean(1) - on_plane) @ direction
        area = face_areas[key]
        total = area.sum()
        return (
            total > 0
            and area[axial > radius * 0.65].sum() > 0.12 * total
            and area[axial < -radius * 0.65].sum() > 0.12 * total
        )

    roles = {}
    for name, m, axis, owner in refs:
        p = m[:3, 3]
        profile = {}
        if not axis:
            # A free-space TCP can lie between two functional parts.
            nearest = {k: distance_to_piece(k, p) for k in meshes}
            nearest_d = min(nearest.values())
            cutoff = min(nearest_d + 0.20 * radius, 2.7 * radius)
            for key, distance in nearest.items():
                if distance <= cutoff:
                    profile[key] = 74
            roles[name] = profile
            continue
        while owner not in links and owner in parent:
            owner = parent[owner]
        candidates = [k for k in meshes if k[0] == owner] or list(meshes)
        direction = m[:3, "xyz".index(axis[1])] * (1 if axis[0] == "+" else -1)
        seats = {k: seating_plane(k, p, direction) for k in candidates}
        touching = [k for k, (_, q) in seats.items() if q is not None]
        if touching:
            # A mating ledge in an outer housing may share the seat plane with
            # a separate structural bracket. Keep the bracket and fade the
            # housing.
            supports = [k for k in touching if not surrounds_seat(
                k, seats[k][1], direction)]
            mount = min(supports or touching, key=lambda k: seats[k][0])
            on_plane = seats[mount][1]
            for k in supports:
                if seats[k][0] <= seats[mount][0] + 0.40 * radius:
                    profile[k] = 46
        else:
            hits = {k: face_hit(k, p, direction) for k in candidates}
            hit = min(hits, key=hits.get)
            if math.isfinite(hits[hit]):
                mount = hit
                on_plane = p + direction * hits[hit]
            else:
                nearest = {k: distance_to_piece(k, p) for k in candidates}
                mount = min(nearest, key=nearest.get)
                # A reference can be inside a cavity without a matching visual seat.
                # A distant housing wall does not become a mounting part by
                # default.
                if nearest[mount] > max(0.0006, 0.12 * radius):
                    roles[name] = profile
                    continue
                on_plane = None
        opacity = 46 if on_plane is not None and surrounds_seat(
            mount, on_plane, direction) else 74
        profile[mount] = opacity
        roles[name] = profile
    return roles


def frame_directions(matrix, axis):
    yield from matrix[:3, :3].T
    if axis:
        yield matrix[:3, "xyz".index(axis[-1])] * (1.82 if axis[0] == "+" else -1.82)


def frame_panel(parts, camera, frames, box, part_opacity, size, numbers):
    """Rasterize neutral meshes, local axes and outward normals into one depth-sorted view."""
    rotation, center, base_scale = camera
    width, height = 960, 720
    x, y, w, h = box

    def project(points):
        offsets = points - center
        xy = (offsets @ rotation[:, :2]) * [base_scale, -base_scale]
        xy = (xy + [width / 2 - x, height / 2 - y]) * \
            [sample_width / w, sample_height / h]
        depth = offsets @ rotation[:, 2]
        return np.concatenate((xy, depth[..., None]), axis=-1)

    sample_width, sample_height = (2 * dim for dim in size)
    glyph_scale = 2 if size[0] >= 720 else 1.63
    length = (49 if len(frames) > 3 else 58) * \
        glyph_scale / base_scale * w / sample_width
    # Keep one set of projected endpoints for the glyphs, opacity sample and number labels.
    projected = []
    for name, matrix, axis, _ in frames:
        point = matrix[:3, 3]
        tips = [project(point + direction * length)
                for direction in frame_directions(matrix, axis)]
        projected.append((name, axis, project(point), np.asarray(tips)))

    batches = []
    for points, normals, key in parts:
        coords = project(points.reshape(-1, 3, 3))
        filt = (
            (coords[:, :, 0].min(1) <= sample_width)
            & (coords[:, :, 0].max(1) >= 0)
            & (coords[:, :, 1].min(1) <= sample_height)
            & (coords[:, :, 1].max(1) >= 0)
        )
        if not filt.any():
            continue
        geom = coords[filt]
        n = normals.reshape(-1, 3, 3)[filt] @ rotation
        n = np.where(n[:, :, 2:3] < 0, -n, n)
        shade = 0.67 + 0.33 * \
            np.maximum(0, n @ normalized(np.array([-0.65, 0.65, 1.0])))
        alpha = part_opacity.get(key)
        neutral = (
            np.array([172.0, 182.0, 192.0]) if alpha is None else np.array(
                [163.0, 175.0, 187.0])
        )
        colors = neutral * shade[:, :, None]
        batches.append((np.concatenate([geom, colors], axis=2), alpha))

    context = [batch[:, :, :3] for batch, alpha in batches if alpha is None]
    context_alpha = CONTEXT_MAX_ALPHA
    if context:
        sample_w, sample_h = max(
            1, sample_width // 4), max(1, sample_height // 4)
        sample_scale = np.array(
            [sample_w / sample_width, sample_h / sample_height])
        mask = Image.new("L", (sample_w, sample_h), 0)
        draw = ImageDraw.Draw(mask)
        radius = max(4, round(0.045 * min(sample_w, sample_h)))

        for _, _, origin, tips in projected:
            start = tuple(origin[:2] * sample_scale)
            for tip in tips:
                end = tuple(tip[:2] * sample_scale)
                draw.line((start, end), fill=1, width=2 * radius + 1)
                for x, y in (start, end):
                    draw.ellipse(
                        (x-radius, y-radius, x+radius, y+radius), fill=1)

        context_positions = np.concatenate(context).astype(np.float32)
        context_positions[:, :, :2] *= sample_scale
        average_layers = mean_layers(context_positions, np.asarray(mask))
        cap = round(255 * (1 - (1 - .23) ** (1 / max(1., average_layers))))
        context_alpha = np.clip(cap, CONTEXT_MIN_ALPHA, CONTEXT_MAX_ALPHA)

    def add_glyph_faces(vertices, faces, colour):
        triangles = np.asarray(vertices)[faces]
        colours = np.broadcast_to(rgb(colour), triangles.shape)
        batches.append((np.concatenate([triangles, colours], axis=2), 255))

    def disk(point, radius, colour):
        angles = np.arange(19) * 2 * np.pi / 18
        rim = point + np.c_[np.cos(angles) * radius,
                            np.sin(angles) * radius, np.zeros(19)]
        faces = np.column_stack(
            [np.zeros(18, int), np.arange(1, 19), np.arange(2, 20)])
        add_glyph_faces(np.vstack([point, rim]), faces, colour)

    def stroke(a, b, width, colour):
        d = b[:2] - a[:2]
        length = np.linalg.norm(d)
        if length < 0.01:
            return
        side = np.r_[-d[1], d[0], 0.] * (width / (2 * length))
        add_glyph_faces([a+side, a-side, b-side, b+side],
                        [[0, 1, 2], [0, 2, 3]], colour)

    def glyph(a, b, width, head, color):
        d = b[:2] - a[:2]
        length = np.linalg.norm(d)
        if length < 4 * glyph_scale:
            disk(b, 3.4 * glyph_scale, color)
            return
        h = min(head, 0.42 * length)
        neck = length - h
        shaft = width * 0.5
        wing = max(0.46 * h, shaft + 0.65 * glyph_scale)
        contour = np.array(
            [
                [0, shaft],
                [neck, shaft],
                [neck, wing],
                [length, 0],
                [neck, -wing],
                [neck, -shaft],
                [0, -shaft],
            ]
        )
        edges = np.roll(contour, -1, axis=0) - contour
        outward = np.c_[-edges[:, 1], edges[:, 0]] / \
            np.linalg.norm(edges, axis=1)[:, None]
        incoming = np.roll(outward, 1, axis=0)
        miter = (incoming + outward) / \
            (1 + np.sum(incoming * outward, axis=1)[:, None])
        limit = np.maximum(np.linalg.norm(miter, axis=1) / 1.8, 1.0)
        rim = contour + 0.76 * glyph_scale * miter / limit[:, None]

        along = d / length
        across = np.array([-along[1], along[0]])

        def projected(v):
            xy = a[:2] + v[:, :1] * along + v[:, 1:] * across
            z = a[2] + np.clip(v[:, 0] / length, 0.0, 1.0) * (b[2] - a[2])
            return np.column_stack([xy, z])

        # The white stroke is only the perimeter strip of the connected silhouette.
        # Both halves of the coloured arrow meet at the same neck and depth.
        p = projected(contour)
        add_glyph_faces(p, [[0, 1, 5], [0, 5, 6], [2, 3, 4]], color)
        count = len(p)
        ring = np.vstack([p, projected(rim)])
        border = []
        for i in range(count):
            j = (i + 1) % count
            border.extend([[i, count+i, count+j], [i, count+j, j]])
        add_glyph_faces(ring, border, "#f5f7f7")

    letters = [
        [(0, 0, 6, 8), (0, 8, 6, 0)],
        [(0, 0, 3, 4), (6, 0, 3, 4), (3, 4, 3, 8)],
        [(0, 0, 6, 0), (6, 0, 0, 8), (0, 8, 6, 8)],
    ]
    # Use one XYZ label set on crowded panels, favouring a frame without a mounting arrow.
    label_frame = next(
        (name for name, axis, _, _ in projected if not axis), projected[0][0])
    for name, axis, c, tips in projected:
        for j, q in enumerate(tips[:3]):
            glyph(c, q, 3.5 * glyph_scale, 11 * glyph_scale, AXIS_COLOURS[j])
            if len(frames) <= 3 or name == label_frame:
                hvec = q[:2] - c[:2]
                unit_direction = hvec / max(np.linalg.norm(hvec), 1)
                offset = unit_direction * 9 * glyph_scale
                if axis == "+" + "xyz"[j]:
                    offset = (
                        unit_direction * glyph_scale
                        + np.array([-unit_direction[1],
                                   unit_direction[0]]) * 12.5 * glyph_scale
                    )
                font_scale = 1.18 * glyph_scale
                anchor = q + np.r_[offset -
                                   [3 * font_scale, 4 * font_scale], 0]
                for a, b, e, f in letters[j]:
                    stroke(
                        anchor + [a * font_scale, b * font_scale, 0],
                        anchor + [e * font_scale, f * font_scale, 0],
                        1.9 * glyph_scale,
                        AXIS_COLOURS[j],
                    )
        if axis:
            tip = tips[3]
            begin = c + (tip - c) * (1.06 / 1.82) if axis[0] == "+" else c
            glyph(begin, tip, 4.5 * glyph_scale, 14 * glyph_scale, "#d08a1a")
        disk(c, 3.5 * glyph_scale, "#28333a")
    vertices = np.concatenate(
        [batch for batch, _ in batches]).astype(np.float32)
    opacities = np.repeat([context_alpha if a is None else a for _, a in batches],
                          [len(batch) for batch, _ in batches]).astype(np.uint8)
    pixels = render_triangles(vertices[:, :, :3], vertices[:, :, 3:], opacities,
                              sample_width, sample_height)
    image = Image.fromarray(pixels).resize(size, Image.Resampling.LANCZOS)
    return numbered(image, projected, numbers)


def camera_box(points, camera, half, size=(720, 540)):
    rotation, center, scale = camera
    ps = (points - center) @ rotation
    coords = np.c_[480 + scale * ps[:, 0], 360 - scale * ps[:, 1]]
    lower = coords.min(0)
    upper = coords.max(0)
    mid = (lower + upper) * 0.5
    # Reserve room for the shafts in front of and behind each datum; clip to
    # original image extents.
    a, b = size
    g = math.gcd(a, b)
    a //= g
    b //= g
    h = max(2 * half * scale, (upper[0] - lower[0])
            * b / a / 0.56, (upper[1] - lower[1]) / 0.56)
    if size == (720, 540):
        h = 4 * math.ceil(h / 4)
    n = min(960 // a, 720 // b, max(1, math.ceil(h / b)))
    w = a * n
    h = b * n
    x = int(round(np.clip(mid[0] - w / 2, 0, 960 - w)))
    y = int(round(np.clip(mid[1] - h / 2, 0, 720 - h)))
    return (x, y, w, h)


def focus_groups(frames, camera):
    """Keep readable overviews; separate clusters with more than one label-span of clear space."""
    rotation, center, scale = camera
    screen = rotation[:, :2] * (0.75 * scale)
    points = np.array([m[:3, 3] for _, m, _, _ in frames])
    xy = (points - center) @ screen
    distances = np.linalg.norm(xy[:, None, :] - xy[None, :, :], axis=2)
    np.fill_diagonal(distances, np.inf)
    axis_pixels = min(.035 * np.linalg.norm(m[:3, :3].T @ screen, axis=1).max()
                      for _, m, _, _ in frames)
    if axis_pixels >= 42 and distances.min() >= 90:
        return [frames], True
    count, labels = connected_components(distances < 90, directed=False)
    return [[f for f, label in zip(frames, labels) if label == i] for i in range(count)], False


def distances_to_segments(points, starts, ends):
    """Distance from every point to every line segment in the image plane."""
    segments = ends - starts
    offsets = points[:, None] - starts
    t = (offsets * segments).sum(axis=-1) / \
        np.maximum((segments**2).sum(axis=-1), 1e-12)
    return np.linalg.norm(offsets - t.clip(0, 1)[:, :, None] * segments, axis=-1)


def numbered(image, projected, number):
    # Glyphs are rasterized at twice the output resolution.
    points = [(name, origin[:2] / 2) for name, _, origin, _ in projected]
    starts = np.concatenate([np.repeat([origin[:2] / 2], len(tips), axis=0)
                             for _, _, origin, tips in projected])
    ends = np.concatenate([tips[:, :2] / 2 for _, _, _, tips in projected])
    width, height = image.size
    badge = 13.2
    angles = np.linspace(0, 2*np.pi, 24, endpoint=False)
    directions = np.tile(np.column_stack(
        (np.cos(angles), np.sin(angles))), (7, 1))
    radii = np.repeat([30, 36, 43, 52, 62, 74, 88], len(angles))
    chosen = []
    for name, point in points:
        centres = point + radii[:, None]*directions
        edges = centres - badge*directions
        room = distances_to_segments(centres, starts, ends).min(axis=1)
        valid = (room >= badge+5) & np.all((centres >= badge+3) &
                                           (centres <= [width-badge-3, height-badge-3]), axis=1)
        for _, _, previous, _ in chosen:
            valid &= np.linalg.norm(centres-previous, axis=1) >= 2*badge+5
        if not valid.any():
            raise ValueError(
                f"No room for {name}; split the reference view into smaller panels")
        other = np.linalg.norm(starts-point, axis=1) > 1
        collisions = (distances_to_segments(starts[other], point, edges) < 2) | (
            distances_to_segments(ends[other], point, edges) < 2)
        score = radii + 10*collisions.sum(axis=0) - .06*np.minimum(room, 26)
        i = np.argmin(np.where(valid, score, np.inf))
        chosen.append((name, point, centres[i], edges[i]))
    canvas = image.convert("RGB")
    d = ImageDraw.Draw(canvas)
    for _, p, q, endpoint in chosen:
        d.line((tuple(p), tuple(endpoint)), fill="#f3f6fa", width=3)
        d.line((tuple(p), tuple(endpoint)), fill="#4c6376", width=1)
    for name, p, q, endpoint in chosen:
        x, y = q
        d.ellipse(
            (x - badge, y - badge, x + badge, y + badge), fill="#273847", outline="#f7fafe", width=2
        )
        d.text(
            (x, y + 0.8),
            str(number[name]),
            font=ImageFont.truetype("DejaVuSans-Bold.ttf", 16),
            fill="white",
            anchor="mm",
        )
    return canvas


def reference_points(folder, poses):
    """Read even un-emitted reference points; vendor and root links come from the URDF."""
    structure = folder / "config/struct"
    path = structure / "reference_points.yaml"
    frames = []
    if path.is_file():
        links = yaml.safe_load(
            (structure / "topology.yaml").read_text())["links"]
        for name, point in (yaml.safe_load(path.read_text()) or {}).items():
            local = yaml_origin(point["origin"])
            parent = point["parent"]
            owner = links[parent].get("name", parent)
            axis = point.get("outward_axis")
            if axis is not None and axis not in ("+x", "-x", "+y", "-y", "+z", "-z"):
                raise ValueError(
                    f"{path}: invalid outward_axis for {name}: {axis}")
            frames.append((name, poses[owner] @ local, axis, owner))
    # Camera adapters can expose the optical links directly in the vendor URDF.
    if folder.parent.name == 'sensor':
        extra = sorted(link for link in poses if link.endswith(
            ('_optical_frame', '_frame_optical')))
        if path.is_file() and extra and 'base_link' in links:
            extra.insert(0, links['base_link'].get('name', 'base_link'))
        declared = {f[0] for f in frames}
        frames = [(link, poses[link], None, link)
                  for link in extra if link not in declared] + frames
    return frames


def render_frames(component, robot, positions, view, out):
    folder = ROOT / "assets" / component
    heights = yaml.safe_load(
        Path(__file__).with_name('focus.yaml').read_text())
    poses = link_poses(robot, positions)
    frames = reference_points(folder, poses)
    if not frames:
        print(f"{component}: no reference frames")
        (out / "frames.json").unlink(missing_ok=True)
        return

    primitives = list(visual_primitives(robot, poses, MeshCache()))
    parts = connected_parts(primitives)
    xyz = np.concatenate([vertices for vertices, _, _, _ in primitives])
    back = normalized(view_direction(view))
    center, distance, projection = orthographic_view(xyz, (960, 720), [back])
    camera = look_at(center + back * distance,
                     center)[:3, :3], center, 360 / projection.ymag
    roles = part_roles(parts, robot, frames)
    numbers = {f[0]: i for i, f in enumerate(frames, 1)}
    groups, full = focus_groups(frames, camera)
    split = len(groups) > 1
    size = (350, 500) if split else (720, 540)
    page = Image.new("RGB", (362 * len(groups) - 4, 540),
                     "white") if split else None
    out.mkdir(parents=True, exist_ok=True)
    locator_path = out / "reference_frames_locator.png"
    if not full:
        # A locator is an annotation on the component's published overview.
        # Reuse its pixels; only a missing or differently sized overview needs
        # EGL.
        overview = out / "preview.png"
        locator = None
        if overview.exists():
            with Image.open(overview) as image:
                if image.size == (960, 720):
                    locator = image.convert("RGB")
        if locator is None:
            locator = render(robot, positions, view, (960, 720))
        draw = ImageDraw.Draw(locator)
    for index, group in enumerate(groups):
        names = [f[0] for f in group]
        points = np.array([f[1][:3, 3] for f in group])
        half = heights.get(component, .12)
        if split:
            half += np.ptp(points, axis=0).max() / 2
        box = (0, 0, 960, 720) if full else camera_box(
            points, camera, half, size)
        opacity = {}
        for name in names:
            for piece, alpha in roles[name].items():
                opacity[piece] = max(alpha, opacity.get(piece, 0))
        tile = frame_panel(parts, camera, group, box, opacity, size, numbers)
        if split:
            x = 4 + index * 362
            page.paste(tile, (x, 4))
            ImageDraw.Draw(page).text(
                (x + 7, 525),
                ", ".join(str(numbers[name]) for name in names),
                font=ImageFont.truetype("DejaVuSans.ttf", 18),
                fill="#29363f",
                anchor="lm",
            )
        else:
            page = tile
        if not full:
            x, y, w, h = box
            outer = "white" if split else "#fafafa"
            ink = ("#067f80", "#b16724")[index % 2] if split else "#536a79"
            draw.rectangle((x, y, x + w - 1, y + h - 1),
                           outline=outer, width=5 if split else 4)
            draw.rectangle(
                (x + 1, y + 1, x + w - 2, y + h - 2), outline=ink, width=3 if split else 2
            )
    page.save(out / "reference_frames.png", optimize=True)
    # build_preview_gallery.py turns this into the Reference frames section.
    (out / "frames.json").write_text(json.dumps({
        "locator": not full,
        "frames": [{"name": name, "axis": axis and axis.upper()}
                   for name, _, axis, _ in frames],
    }, indent=1) + "\n")
    if full:
        locator_path.unlink(missing_ok=True)
    else:
        locator.save(locator_path)
    print(f"{component}/frames: " +
          ", ".join(f"{n}. {name}" for name, n in numbers.items()))
