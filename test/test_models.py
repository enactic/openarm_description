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

import re
from pathlib import Path
from urllib.parse import urlparse

from support import ROOT, expand, packages
import yaml


COMPONENT_TYPES = ('arm', 'body', 'accessory', 'end_effector', 'sensor')


def documented_table_keys(path, heading):
    section = path.read_text().split(f'## {heading}\n', 1)[
        1].split('\n## ', 1)[0]
    keys = set()
    for line in section.splitlines():
        if line.startswith('| `'):
            keys.update(re.findall(r'`([^`]+)`', line.split('|')[1]))
    return keys


def test_documented_model_selectors():
    presets = {path.relative_to(ROOT/'presets').with_suffix('').as_posix()
               for path in (ROOT/'presets').glob('*/*.yaml')}
    assert documented_table_keys(ROOT/'README.md', 'Robot presets') == presets

    # The shipped examples refer to products/presets exercised by the model test.
    # The component tutorial creates its own example files during the walkthrough.
    components = {f'{kind}/{product.name}' for kind in COMPONENT_TYPES
                  for product in (ROOT/'assets'/kind).iterdir() if product.is_dir()}
    for path in [ROOT/'README.md', ROOT/'docs/usage.md']:
        for arg, selector in re.findall(r'\b(robot_preset|component):=([\w.-]+/[\w.-]+)', path.read_text()):
            assert selector in (
                presets if arg == 'robot_preset' else components), (path, selector)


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
    for kind in COMPONENT_TYPES:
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
