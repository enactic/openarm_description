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

from pathlib import Path
from urllib.parse import urlparse

from support import ROOT, expand, packages
import yaml


def test_shipped_presets_expand_and_resolve_resources():
    robots = [('<shared>', '<default>', expand(
        entry='urdf/openarm.urdf.xacro', ros2_control=True,
        use_fake_hardware=True, emit_grasp_frame=True))]
    for group in ('v1', 'v2', 'example'):
        for path in sorted((ROOT/'presets'/group).glob('*.yaml')):
            robot = expand(entry='urdf/openarm.urdf.xacro',
                           robot_preset=f'{group}/{path.stem}', ros2_control=True,
                           use_fake_hardware=True, emit_grasp_frame=True)
            robots.append((group, path.stem, robot))
    for kind in ('arm', 'body', 'accessory', 'end_effector', 'sensor'):
        for directory in sorted((ROOT/'assets'/kind).iterdir()):
            if directory.is_dir():
                component = f'{kind}/{directory.name}'
                preview = directory/'config'/'preview.yaml'
                settings = yaml.safe_load(preview.read_text()) or {} \
                    if preview.is_file() else {}
                robots.append(('component', component, expand(
                    entry='urdf/component.urdf.xacro', component=component,
                    config=repr(settings.get('config')))))
    for version, name, robot in robots:
        for mesh in robot.findall('.//geometry/mesh'):
            uri = urlparse(mesh.get('filename'))
            if uri.scheme == 'package':
                share = ROOT if uri.netloc == 'openarm_description' else Path(
                    packages.get_package_share_directory(uri.netloc))
                assert (share/uri.path.lstrip('/')
                        ).is_file(), (version, name, mesh.attrib)
            elif uri.scheme in ('', 'file'):
                assert Path(uri.path).is_file(), (version, name, mesh.attrib)


def test_shipped_mount_points_declare_outward_axis():
    axes = {sign + axis for sign in '+-' for axis in 'xyz'}
    references = {}
    for path in (ROOT/'assets').glob('*/*/config/struct/reference_points.yaml'):
        component = '/'.join(path.parts[-5:-3])
        for key, reference in (yaml.safe_load(path.read_text()) or {}).items():
            references[component, key] = reference
            if key.endswith('_mount_point') or 'outward_axis' in reference:
                assert reference.get('outward_axis') in axes, (component, key)

    # Signed normals of the wrist flanges and the front-mounted ZED bracket.
    for component, key, axis in (
            ('arm/openarm_v1.0', 'ee_mount_point', '+y'),
            ('arm/openarm_v2.0', 'ee_mount_point', '+x'),
            ('body/v2.0', 'camera_mount_point', '+x'),
            ('body/cell', 'lifter_camera_mount_point', '+x')):
        mount = (component, key)
        assert references[mount]['outward_axis'] == axis, mount

    for path in (ROOT/'presets').glob('*/*.yaml'):
        preset = yaml.safe_load(path.read_text())
        for name in preset['robot']['components']:
            connection = preset[name].get('connection') or {}
            if connection.get('parent_reference_point'):
                parent = preset[connection['attach_to']]
                key = (f"{parent['type']}/{parent['product']}",
                       connection['parent_reference_point'])
                if key in references:
                    assert 'outward_axis' in references[key], (
                        path.name, name, key)
