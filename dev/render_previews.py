#!/usr/bin/env python3
#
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
# dependencies = ["numpy", "pillow>=10.1", "pycollada", "pyrender", "PyOpenGL>=3.1.7", "pyyaml", "trimesh"]
#
# [tool.uv]
# override-dependencies = ["PyOpenGL>=3.1.7"]
# ///
"""Render preview images of components and presets without a display.

Run from a sourced ROS environment that contains a build of this package:

    uv run --python /usr/bin/python3 dev/render_previews.py            # everything
    uv run --python /usr/bin/python3 dev/render_previews.py v2/default_bimanual sensor/b0495

Images are written into the source tree:

- component <type>/<product>: assets/<type>/<product>/.preview/preview.png
- preset <group>/<name>:      docs/images/presets/<group>/<name>.png

The robot is posed as display_openarm.launch.py would show it (same Xacro
expansion, the systems' init_pos) and seen from the direction of its preview
view, framed to fill the image. Rendering uses EGL, so no X server or window
is needed.
"""

import argparse
import colorsys
import importlib.util
import math
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

os.environ.setdefault('PYOPENGL_PLATFORM', 'egl')

import collada  # noqa: E402
import numpy as np  # noqa: E402
import pyrender  # noqa: E402
import trimesh  # noqa: E402
import yaml  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import xacro  # noqa: E402
from ament_index_python.packages import get_package_share_directory  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TYPES = ('arm', 'body', 'end_effector', 'sensor', 'accessory')
# light grey: readable in light and dark themes
BACKGROUND = (222, 224, 228)
DEFAULT_COLOR = (0.8, 0.8, 0.8, 1.0)  # RViz colour for meshes without material
FOV = math.pi / 4                  # RViz Orbit view field of view

# Extra renders: (name, preset, xacro mappings, link-name suffixes drawn as axes)
VARIANTS = [
    ('v2/default_bimanual_grasp_frame', 'v2/default_bimanual',
     {'emit_grasp_frame': 'true'}, ('grasp_frame',)),
]


def load_preview_module():
    spec = importlib.util.spec_from_file_location(
        'openarm_preview_config', ROOT/'scripts'/'preview_config.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --- Kinematics --------------------------------------------------------------

def rpy_matrix(roll, pitch, yaw):
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return np.array([
        [cy*cp, cy*sp*sr - sy*cr, cy*sp*cr + sy*sr],
        [sy*cp, sy*sp*sr + cy*cr, sy*sp*cr - cy*sr],
        [-sp, cp*sr, cp*cr]])


def origin_matrix(element):
    matrix = np.eye(4)
    if element is None:
        return matrix
    xyz = [float(v) for v in element.get('xyz', '0 0 0').split()]
    rpy = [float(v) for v in element.get('rpy', '0 0 0').split()]
    matrix[:3, :3] = rpy_matrix(*rpy)
    matrix[:3, 3] = xyz
    return matrix


def axis_angle(axis, angle):
    axis = np.asarray(axis, dtype=float)
    axis = axis / np.linalg.norm(axis)
    x, y, z = axis
    c, s, t = math.cos(angle), math.sin(angle), 1 - math.cos(angle)
    matrix = np.eye(4)
    matrix[:3, :3] = [
        [t*x*x + c, t*x*y - s*z, t*x*z + s*y],
        [t*x*y + s*z, t*y*y + c, t*y*z - s*x],
        [t*x*z - s*y, t*y*z + s*x, t*z*z + c]]
    return matrix


def link_poses(robot, positions):
    """Return {link: 4x4 pose in the root link frame}."""
    joints = robot.findall('joint')
    values = dict(positions)
    for joint in joints:
        mimic = joint.find('mimic')
        if mimic is not None:
            source = values.get(mimic.get('joint'), 0.0)
            values[joint.get('name')] = (float(mimic.get('multiplier', 1)) * source
                                         + float(mimic.get('offset', 0)))
    children = {}
    child_links = set()
    for joint in joints:
        parent = joint.find('parent').get('link')
        children.setdefault(parent, []).append(joint)
        child_links.add(joint.find('child').get('link'))
    roots = [link.get('name') for link in robot.findall('link')
             if link.get('name') not in child_links]
    poses = {}
    stack = [(root, np.eye(4)) for root in roots]
    while stack:
        name, pose = stack.pop()
        poses[name] = pose
        for joint in children.get(name, []):
            motion = np.eye(4)
            value = values.get(joint.get('name'), 0.0)
            axis_element = joint.find('axis')
            axis = ([float(v) for v in axis_element.get('xyz').split()]
                    if axis_element is not None else [1, 0, 0])
            kind = joint.get('type')
            if kind in ('revolute', 'continuous'):
                motion = axis_angle(axis, value)
            elif kind == 'prismatic':
                motion[:3, 3] = np.asarray(axis, dtype=float) * value
            stack.append((joint.find('child').get('link'),
                          pose @ origin_matrix(joint.find('origin')) @ motion))
    return poses


# --- Meshes ------------------------------------------------------------------

def resolve_uri(uri):
    if uri.startswith('package://'):
        package, _, relative = uri[len('package://'):].partition('/')
        return Path(get_package_share_directory(package))/relative
    if uri.startswith('file://'):
        return Path(uri[len('file://'):])
    return Path(uri)


def colour_of(material):
    """Return the DAE material's RGBA, or None when the mesh has no colour."""
    try:
        diffuse = material.effect.diffuse
    except AttributeError:
        return None
    if isinstance(diffuse, tuple) and len(diffuse) >= 3:
        rgba = tuple(float(v) for v in diffuse[:4])
        rgba = rgba + (1.0,) * (4 - len(rgba))
        transparency = getattr(material.effect, 'transparency', None)
        if isinstance(transparency, float) and 0.0 < transparency < 1.0:
            rgba = rgba[:3] + (rgba[3] * transparency,)
        return rgba
    return None


def load_mesh(path):
    """Return triangle corners, optional authored corner normals, scene transform and RGBA."""
    if path.suffix.lower() == '.stl':
        mesh = trimesh.load(str(path), force='mesh', process=False)
        return [(mesh.triangles, None, np.eye(4), None)]
    if path.suffix.lower() != '.dae':
        raise ValueError(f'unsupported mesh format: {path}')
    doc = collada.Collada(str(path))
    unit = doc.assetInfo.unitmeter or 1.0
    parts = []
    for bound in doc.scene.objects('geometry'):
        file_pose = np.array(bound.matrix, dtype=float, copy=True)
        file_pose[:3] *= unit
        for primitive in bound.primitives():
            if not isinstance(primitive, collada.triangleset.BoundTriangleSet):
                if not hasattr(primitive, 'triangleset'):
                    continue
                primitive = primitive.triangleset()
            if primitive.vertex_index is None or len(primitive.vertex_index) == 0:
                continue
            # DAE indexes positions and normals independently; one vertex may
            # carry a different normal on each side of a hard edge.
            source = primitive.original
            corners = source.vertex[source.vertex_index]
            normals = source.normal[source.normal_index] if source.normal_index is not None else None
            parts.append((corners, normals, file_pose,
                         colour_of(primitive.material)))
    return parts


class MeshCache:
    def __init__(self):
        self.parts = {}

    def get(self, uri):
        if uri not in self.parts:
            self.parts[uri] = load_mesh(resolve_uri(uri))
        return self.parts[uri]


def urdf_colour(visual, named):
    material = visual.find('material')
    if material is None:
        return None
    colour = material.find('color')
    if colour is None:
        return named.get(material.get('name'))
    return tuple(float(v) for v in colour.get('rgba').split())


def transform_triangles(corners, corner_normals, transform):
    """Return unindexed render vertices and unit normals in the root frame."""
    linear = transform[:3, :3]
    if np.linalg.det(linear) < 0:
        corners = corners[:, ::-1]
        if corner_normals is not None:
            corner_normals = corner_normals[:, ::-1]
    points = corners @ linear.T + transform[:3, 3]
    face_normals = np.cross(
        points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    if corner_normals is None:
        normals = np.repeat(face_normals[:, None], 3, axis=1)
    else:
        # Row-vector form of the inverse-transpose normal transform.
        normals = corner_normals @ np.linalg.inv(linear)
        valid = np.isfinite(normals).all(axis=2) & (
            np.linalg.norm(normals, axis=2) > 0)
        normals = np.where(valid[:, :, None], normals, face_normals[:, None])
    lengths = np.linalg.norm(normals, axis=2, keepdims=True)
    np.divide(normals, lengths, out=normals, where=lengths > 0)
    return points.reshape(-1, 3), normals.reshape(-1, 3)


def scene_parts(robot, poses, cache):
    """Yield (vertices and normals in the root frame, rgba) for every visual.

    As in RViz, a mesh's own material wins; the URDF <material> colours a mesh
    without one.
    """
    named = {}
    for material in robot.iter('material'):
        colour = material.find('color')
        if material.get('name') and colour is not None:
            named.setdefault(material.get('name'),
                             tuple(float(v) for v in colour.get('rgba').split()))
    for link in robot.findall('link'):
        pose = poses.get(link.get('name'))
        if pose is None:
            continue
        for visual in link.findall('visual'):
            mesh = visual.find('geometry/mesh')
            if mesh is None:
                continue
            scale = np.diag([float(v) for v in mesh.get(
                'scale', '1 1 1').split()] + [1.0])
            transform = pose @ origin_matrix(visual.find('origin')) @ scale
            fallback = urdf_colour(visual, named) or DEFAULT_COLOR
            for corners, normals, file_pose, rgba in cache.get(mesh.get('filename')):
                points, normals = transform_triangles(
                    corners, normals, transform @ file_pose)
                yield points, normals, rgba or fallback


# --- Rendering ---------------------------------------------------------------

def look_at(eye, target):
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    forward = target - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    pose = np.eye(4)
    pose[:3, 0], pose[:3, 1], pose[:3, 2], pose[:3, 3] = right, up, -forward, eye
    return pose


def fit_view(points, aspect, direction=(1.0, -1.0, 0.7), margin=1.08):
    """Frame all points, looking along -direction at their bounding-box centre."""
    low, high = points.min(axis=0), points.max(axis=0)
    centre = (low + high) / 2
    back = np.asarray(direction, dtype=float)
    back /= np.linalg.norm(back)
    right = np.cross(-back, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, -back)
    tan_v = math.tan(FOV / 2) / margin
    tan_h = tan_v * aspect
    if len(points) > 50000:
        points = points[np.random.default_rng(0).choice(
            len(points), 50000, replace=False)]
    offsets = points - centre
    x, y, z = offsets @ right, offsets @ up, offsets @ back
    distance = max(np.max(z + np.abs(x) / tan_h),
                   np.max(z + np.abs(y) / tan_v), 0.05)
    return centre + back * distance, centre


def orthographic_view(points, size, directions, margin=1.08):
    """Frame every requested orientation with a common centre and world units per pixel."""
    aspect = size[0] / size[1]
    views = [fit_view(points, aspect, direction, margin)
             for direction in directions]
    centre = views[0][1]
    distance = max(np.linalg.norm(eye - centre) for eye, _ in views)
    # Preserve the existing target-plane scale and include every projected corner.
    half_height = distance * math.tan(FOV / 2)
    offsets = points - centre
    for eye, _ in views:
        xy = offsets @ look_at(eye, centre)[:3, :2]
        x_extent, y_extent = np.max(np.abs(xy), axis=0)
        half_height = max(half_height, 1.05 * max(x_extent / aspect, y_extent))
    radius = np.linalg.norm(offsets, axis=1).max()
    distance = max(distance, radius + 0.01)
    projection = pyrender.OrthographicCamera(xmag=half_height * aspect, ymag=half_height,
                                             znear=0.001, zfar=distance + radius + 0.01)
    return centre, distance, projection


def axes_meshes(poses, length, radius):
    """RGB axis cylinders for each pose; lines would be one pixel wide."""
    meshes = []
    for colour, rotation in [((1.0, 0, 0, 1), trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0])),
                             ((0, 1.0, 0, 1),
                              trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])),
                             ((0, 0, 1.0, 1), np.eye(4))]:
        shaft = trimesh.creation.cylinder(radius=radius, height=length)
        shaft.apply_translation([0, 0, length / 2])
        shaft.apply_transform(rotation)
        material = pyrender.MetallicRoughnessMaterial(
            baseColorFactor=colour, metallicFactor=0.0)
        meshes.append(pyrender.Mesh.from_trimesh(
            [shaft.copy().apply_transform(pose) for pose in poses], material=material))
    return meshes


def build_scene(parts):
    scene = pyrender.Scene(bg_color=np.array(BACKGROUND + (255,)) / 255.0)
    grouped = {}
    for points, normals, rgba in parts:
        grouped.setdefault(rgba, []).append((points, normals))
    all_points = []
    for rgba, chunks in grouped.items():
        vertices, normals = zip(*chunks)
        points = np.vstack(vertices)
        all_points.append(points)
        # Mesh colours are sRGB as RViz shows them; pyrender expects linear.
        linear = tuple(c ** 2.2 for c in rgba[:3]) + (rgba[3],)
        material = pyrender.MetallicRoughnessMaterial(
            baseColorFactor=linear, metallicFactor=0.0, roughnessFactor=0.8,
            alphaMode='BLEND' if rgba[3] < 1.0 else 'OPAQUE', doubleSided=True)
        primitive = pyrender.Primitive(
            positions=points, normals=np.vstack(normals), material=material)
        scene.add(pyrender.Mesh(primitives=[primitive]))
    if not all_points:
        raise ValueError('nothing to render')
    return scene, np.vstack(all_points)


def draw_orientation_axes(image, camera_pose):
    """Project the render frame's unit axes onto the lower-left image plane."""
    draw = ImageDraw.Draw(image)
    length = min(image.size) * 0.096
    font_size = max(8, round(length * 0.46))
    font = ImageFont.load_default(size=font_size)
    width = max(1, round(length * 0.09))
    # Each row gives one world (or isolated link) axis in camera coordinates.
    # Draw the nearest axis last. Image coordinates increase downwards.
    axes = camera_pose[:3, :3]
    directions = axes[:, :2] * [1, -1]
    labels = directions * length * 1.29
    end_on = np.linalg.norm(directions, axis=1) < 0.2
    if np.any(end_on):
        # In a head-on view put the foreshortened axis label in the free quadrant.
        free = -directions[~end_on].sum(axis=0)
        labels[end_on] = free / np.linalg.norm(free) * length * 0.50
    # Anchor the projected triad by its bounds so a larger glyph stays in the corner.
    inset = min(image.size) * 0.018 + font_size / 2
    origin = np.array([inset - min(0, labels[:, 0].min()),
                       image.height - inset - max(0, labels[:, 1].max())])
    for idx in np.argsort(axes[:, 2]):
        direction = directions[idx]
        end = origin + direction * length
        colour = ('#c64039', '#288345', '#3269b1')[idx]
        if not end_on[idx]:
            along = direction / np.linalg.norm(direction)
            side = np.array([-along[1], along[0]])
            head_length = min(
                length * 0.30, np.linalg.norm(end - origin) * 0.42)
            neck = end - head_length * along
            shaft = side * width / 2
            wing = side * head_length * 0.48
            outline = [origin + shaft, neck + shaft, neck + wing, end,
                       neck - wing, neck - shaft, origin - shaft]
            draw.polygon([tuple(point) for point in outline], fill=colour)
        label = origin + labels[idx]
        draw.text(tuple(label), 'XYZ'[idx],
                  fill=colour, font=font, anchor='mm', stroke_width=max(1, round(font_size * 0.03)))

    for idx in np.flatnonzero(end_on):
        # Dot towards the camera, cross away from it.
        colour = ('#c64039', '#288345', '#3269b1')[idx]
        x, y = origin
        radius = width * 1.75
        draw.ellipse((x-radius, y-radius, x+radius, y+radius),
                     fill=BACKGROUND, outline=colour, width=max(1, width//2))
        if axes[idx, 2] > 0:
            draw.ellipse((x-width/2, y-width/2, x +
                         width/2, y+width/2), fill=colour)
        else:
            for sign in (-1, 1):
                draw.line([(x-width, y-sign*width), (x+width, y+sign*width)],
                          fill=colour, width=max(1, width//2))


def save_view(scene, eye, target, out, size, *, projection, collision=False):
    width, height = size
    camera_pose = look_at(eye, target)
    camera = scene.add(projection, pose=camera_pose)
    if collision:
        # The collision palette uses even lighting for part identification.
        scene.ambient_light = np.full(3, 0.35)
        key_pose, key_intensity, fill_intensity = camera_pose, 2.5, 1.5
    else:
        # Light the visual mesh from above and to camera-left to show its relief.
        scene.ambient_light = np.full(3, 0.22)
        light_direction = camera_pose[:3, :3] @ [-0.65, 0.65, 1.0]
        key_pose = look_at(light_direction, np.zeros(3))
        key_intensity, fill_intensity = 2.1, 0.65
    key = scene.add(pyrender.DirectionalLight(
        intensity=key_intensity), pose=key_pose)
    fill = scene.add(pyrender.DirectionalLight(intensity=fill_intensity),
                     pose=look_at([0, 0, 10], [0.1, 0.1, 0]))

    renderer = pyrender.OffscreenRenderer(
        width * 2, height * 2)
    try:
        colour, _ = renderer.render(scene)
    finally:
        renderer.delete()
        for node in (camera, key, fill):
            scene.remove_node(node)
    image = Image.fromarray(colour)
    draw_orientation_axes(image, camera_pose)
    image = image.resize((width, height), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, optimize=True)


def view_direction(view):
    if not view:
        return np.array([1.0, -1.0, 0.7])
    return np.array([float(view['eye'][k]) - float(view['lookat'][k]) for k in 'xyz'])


def render(robot, positions, view, out, size, axes_suffixes=()):
    poses = link_poses(robot, positions)
    scene, points = build_scene(scene_parts(robot, poses, MeshCache()))
    if axes_suffixes:
        marked = [pose for name, pose in poses.items(
        ) if name.endswith(axes_suffixes)]
        bounds = [points]
        for mesh in axes_meshes(marked, 0.1, 0.004):
            scene.add(mesh)
            bounds.extend(primitive.positions for primitive in mesh.primitives)
        points = np.vstack(bounds)

    # Keep the preview view's direction, but frame the model to fill the image.
    direction = view_direction(view)
    target, distance, projection = orthographic_view(points, size, [direction])
    eye = target + distance * np.asarray(direction) / np.linalg.norm(direction)
    save_view(scene, eye, target, out, size, projection=projection)


# Keep the original link4 palette, extending it for larger collision assemblies.
LINK_COLOURS = ('ef9c24', '4388c4', '46b48c', 'bb68a5', 'dd6552',
                '56bfcc', '8d81cd', 'ba875f', 'aac356')


def collision_parts(shapes):
    for index, (shape, transform) in enumerate(shapes):
        if index < len(LINK_COLOURS):
            rgb = tuple(v / 255 for v in bytes.fromhex(LINK_COLOURS[index]))
        else:
            rgb = colorsys.hsv_to_rgb((0.618034 * index) % 1, 0.58, 0.8)
        if isinstance(shape, Path):
            meshes = load_mesh(shape)
        else:
            meshes = [(shape.triangles, None, np.eye(4), None)]
        for corners, normals, pose, _ in meshes:
            points, normals = transform_triangles(
                corners, normals, transform @ pose)
            yield points, normals, rgb + (1.0,)


def urdf_collider(node):
    transform = origin_matrix(node.find('origin'))
    geom = node.find('geometry')[0]
    if geom.tag == 'mesh':
        scale = [float(v) for v in geom.get('scale', '1 1 1').split()]
        return resolve_uri(geom.get('filename')), transform @ np.diag(scale + [1.0])
    if geom.tag == 'box':
        shape = trimesh.creation.box(
            extents=[float(v) for v in geom.get('size').split()])
    elif geom.tag == 'cylinder':
        shape = trimesh.creation.cylinder(radius=float(
            geom.get('radius')), height=float(geom.get('length')))
    elif geom.tag == 'sphere':
        shape = trimesh.creation.icosphere(radius=float(geom.get('radius')))
    else:
        raise ValueError(f'Unsupported collision shape: {geom.tag}')
    return shape, transform


def yaml_collider(entry):
    geometry = entry['geometry']
    origin = entry['origin']
    transform = np.eye(4)
    transform[:3, :3] = rpy_matrix(*(origin[k]
                                   for k in ('roll', 'pitch', 'yaw')))
    transform[:3, 3] = [origin[k] for k in 'xyz']
    if 'box' in geometry:
        return trimesh.creation.box(extents=[geometry['box'][k] for k in 'xyz']), transform
    scale = [geometry['scale'][k] for k in 'xyz']
    return resolve_uri(geometry['mesh']), transform @ np.diag(scale + [1.0])


def link_gallery_rows(product, robot):
    """Match local config keys to emitted links, retaining vendor-only URDF geometry."""
    config = product/'config'
    groups_path = config/'link/collisions.yaml'
    groups = yaml.safe_load(groups_path.read_text()
                            ) if groups_path.exists() else {}
    topology = config/'struct/topology.yaml'
    local_names = {}
    if topology.exists():
        for key, attrs in yaml.safe_load(topology.read_text())['links'].items():
            local_names[attrs.get('name', key)] = key
    collision_root = product/'meshes/collision'
    for link in robot.findall('link'):
        if link.find('visual') is None or link.find('collision') is None:
            continue
        emitted = link.get('name')
        key = local_names.get(emitted, emitted)
        default = [urdf_collider(node) for node in link.findall('collision')]
        variants = {}
        for group, links in groups.items():
            if group == 'default' or key not in links:
                continue
            items = links[key]
            variants[group] = [yaml_collider(e) for e in (
                items if isinstance(items, list) else [items])]
        # The V2 arm gallery compares split geometry. Its split_isaac group
        # also covers the one link that has a single collision mesh.
        if 'split_isaac' not in variants:
            variants = {'default': default, **variants}
        if len(default) == 1 and isinstance(default[0][0], Path):
            base_path, placement = default[0]
            # Arm/gripper alternates are stored beside the link's single STL.
            # Their coordinates, including the gripper base rotation, share its placement.
            folder = collision_root/base_path.parent.name
            used = [{(mesh.parent.name, mesh.name) for mesh, _ in parts if isinstance(mesh, Path)}
                    for parts in variants.values()]
            if (folder/base_path.name).is_file():
                for alt in sorted(folder.iterdir()):
                    if not alt.is_dir():
                        continue
                    files = sorted(alt.glob('*.stl'))
                    if files and {(alt.name, f.name) for f in files} not in used:
                        variants[alt.name] = [(f, placement) for f in files]
        yield key, emitted, variants


def render_link_gallery(share, component, size):
    product = ROOT/'assets'/component
    robot, _, view, _, _ = component_job(share, component)
    cache = MeshCache()
    # Same elevation and scale, viewed from opposite sides of the link.
    front = view_direction(view)
    rear = front * [-1, -1, 1]
    out = product/'.preview'
    for name, emitted, variants in link_gallery_rows(product, robot):
        appearance, vp = build_scene(scene_parts(
            robot, {emitted: np.eye(4)}, cache))
        views_to_render = [(appearance, front, '')]
        point_sets = [vp]
        for variant, shapes in variants.items():
            collision, cp = build_scene(collision_parts(shapes))
            point_sets.append(cp)
            views_to_render.extend([(collision, front, '_' + variant),
                                    (collision, rear, '_' + variant + '_rear')])
        points = np.vstack(point_sets)
        centre, distance, projection = orthographic_view(
            points, size, (front, rear), margin=1.13)
        for scene, direction, suffix in views_to_render:
            eye = centre + distance * direction / np.linalg.norm(direction)
            save_view(scene, eye, centre, out /
                      (name + suffix + '.png'), size, projection=projection, collision=scene is not appearance)


# --- Targets -----------------------------------------------------------------

def component_job(share, component):
    path = ROOT/'assets'/component/'config'/'preview.yaml'
    settings = {}
    if path.is_file():
        settings = yaml.safe_load(path.read_text()) or {}
    description = xacro.process_file(
        os.path.join(share, 'urdf', 'component.urdf.xacro'),
        mappings={'component': component, 'config': repr(settings.get('config'))}).toxml()
    return (ET.fromstring(description), {}, settings.get('view'),
            ROOT/'assets'/component/'.preview'/'preview.png', ())


def preset_job(share, preview_module, name, preset_id, mappings, axes):
    preset = yaml.safe_load((ROOT/'presets'/(preset_id + '.yaml')).read_text())
    description, bindings = preview_module.expand_preview_model(
        os.path.join(share, 'urdf', 'openarm.urdf.xacro'),
        dict({'robot_preset': preset_id}, **mappings), preset)
    positions = preview_module.resolve_initial_positions(
        preset, bindings, description)
    return (ET.fromstring(description), positions, preset.get('preview', {}).get('view'),
            ROOT/'docs'/'images'/'presets'/(name + '.png'), axes)


def all_targets():
    targets = []
    for kind in TYPES:
        for directory in sorted((ROOT/'assets'/kind).iterdir()):
            if directory.is_dir():
                component = f'{kind}/{directory.name}'
                targets.extend([component, component + '/links'])
    for group in sorted(p for p in (ROOT/'presets').iterdir() if p.is_dir()):
        for path in sorted(group.glob('*.yaml')):
            targets.append(f'{group.name}/{path.stem}')
    targets += [name for name, *_ in VARIANTS]
    return targets


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('targets', nargs='*',
                        help='type/product or group/preset; default: all')
    parser.add_argument('--size', type=int, nargs=2,
                        metavar=('WIDTH', 'HEIGHT'))
    args = parser.parse_args()
    share = get_package_share_directory('openarm_description')
    preview_module = load_preview_module()
    variants = {name: rest for name, *rest in VARIANTS}
    failed = False
    for target in args.targets or all_targets():
        try:
            if target.endswith('/links') and target.split('/')[0] in TYPES:
                component = target.removesuffix('/links')
                render_link_gallery(share, component, args.size or (720, 600))
                print(f'{target}: assets/{component}/.preview/')
                continue
            kind = target.split('/')[0]
            if kind in TYPES:
                job = component_job(share, target)
            elif target in variants:
                preset_id, mappings, axes = variants[target]
                job = preset_job(share, preview_module, target,
                                 preset_id, mappings, axes)
            else:
                job = preset_job(share, preview_module, target, target, {}, ())
            robot, positions, view, out, axes = job
            render(robot, positions, view, out, args.size or (960, 720), axes)
            print(f'{target}: {out.relative_to(ROOT)}')
        except Exception as error:  # report every target, then fail
            failed = True
            print(f'{target}: FAILED: {error}', file=sys.stderr)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
