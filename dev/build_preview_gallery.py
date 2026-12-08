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

# /// script
# dependencies = ["markdown-it-py>=3,<5"]
# ///
"""Build the preview site from README.md, the component READMEs and the rendered images.

The front page is README.md with a preview image added to each row of its
preset tables. Presets that README.md does not list are appended to that
section, and every component with a README.md gets its own page. A component
page is its README.md followed by the overview image and the reference frames
and link previews that render_previews.py described in frames.json and
links.json.
"""

import argparse
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
from urllib.parse import urljoin

from markdown_it import MarkdownIt


ROOT = Path(__file__).resolve().parents[1]
STYLE = """body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem}
img{max-width:100%;height:auto}table{border-collapse:collapse}
td,th{border:1px solid #aaa;padding:.4rem;vertical-align:top}"""
PRESET_LINK = re.compile(r'\]\((?:\./)?presets/([^()\s#]+)\.yaml\)')
SECTION = '\n## Robot presets\n'


def write_page(path, title, body):
    path.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8">'
                    f'<meta name="viewport" content="width=device-width, initial-scale=1">'
                    f'<title>{escape(title)}</title><style>{STYLE}</style><main>{body}</main></html>\n')


def preset_images(preset, previews):
    images = [f'<img src="presets/{preset}.png" width="240" alt="{preset}">']
    if (previews/'presets'/f'{preset}_grasp_frame.png').is_file():
        images.append(f'<img src="presets/{preset}_grasp_frame.png" width="240" '
                      f'alt="{preset} with emit_grasp_frame:=true (red, green, blue: x, y, z)">')
    return '<br>'.join(images)


def add_preset_previews(readme, components, previews):
    """Add a Preview column to the preset tables and list the remaining presets."""
    head, section, rest = readme.partition(SECTION)
    if not section:
        raise ValueError(f'README.md is missing the{SECTION.rstrip()} section')
    body, next_heading, tail = rest.partition('\n## ')
    lines = []
    in_table = False
    for line in body.split('\n'):
        if not line.startswith('|'):
            in_table = False
        elif not in_table:
            in_table = True
            line = '| Preview ' + line
        elif re.fullmatch(r'\|[\s|:-]+', line):
            line = '| --- ' + line
        else:
            images = '<br>'.join(preset_images(p, previews)
                                 for p in PRESET_LINK.findall(line))
            line = f'| {images} ' + line
        lines.append(line)
    body = '\n'.join(lines).rstrip('\n')

    listed = set(PRESET_LINK.findall(readme))
    unlisted = sorted(path.relative_to(ROOT/'presets').with_suffix('').as_posix()
                      for path in (ROOT/'presets').glob('*/*.yaml'))
    unlisted = [preset for preset in unlisted if preset not in listed]
    if unlisted:
        body += '\n\n### Other presets\n\n| Preview | Preset |\n| --- | --- |\n'
        body += ''.join(f'| {preset_images(p, previews)} | [`{p}`](presets/{p}.yaml) |\n'
                        for p in unlisted)
    body += '\n\n## Components\n\n'
    body += ''.join(f'- [{escape(title)}]({location}/index.html)\n'
                    for location, title in components)
    return head + section + body + '\n' + next_heading + tail


def component_sections(images):
    """Markdown for the overview, reference frames and link previews of one component.

    The images are next to the component page, so their paths are file names.
    """
    sections = ''
    if (images/'preview.png').is_file():
        sections += f'\n## Overview\n\n<img src="preview.png" width="720" alt="Overview">\n'
    path = images/'frames.json'
    if path.is_file():
        frames = json.loads(path.read_text())
        sections += '\n## Reference frames\n\n'
        numbered = (f'<img src="reference_frames.png" width="420" '
                    'alt="Numbered reference frames">')
        if frames['locator']:
            sections += ('| Detail areas | Reference frames |\n| --- | --- |\n'
                         f'| <img src="reference_frames_locator.png" width="350" '
                         f'alt="Detail areas in the component overview"> | {numbered} |\n')
        else:
            sections += numbered.replace('width="420"', 'width="560"') + '\n'
        if any(frame['axis'] for frame in frames['frames']):
            sections += '\nGold arrows show the mounting normals.\n'
        sections += '\n'
        for number, frame in enumerate(frames['frames'], 1):
            axis = f' · `{frame["axis"]}`' if frame['axis'] else ''
            sections += f'{number}. `{frame["name"]}`{axis}\n'
    path = images/'links.json'
    rows = json.loads(path.read_text())['rows'] if path.is_file() else []
    if rows:
        sections += ('\n## Link previews\n\n'
                     '| Appearance | Collision · oblique | Collision · opposite |\n'
                     '| --- | --- | --- |\n')
        for row in rows:
            link = escape(row['link'])
            first = (f'<strong>{link}</strong><br><img src="{row["image"]}" '
                     f'width="280" alt="{link} appearance">')
            for collision in row['collisions']:
                name = escape(collision['title'] or '')
                title = f'<code>{name}</code>' if name else ''
                if name and collision['default']:
                    title += ' (default)'
                if title:
                    title += '<br>'
                cells = [f'{title}<img src="{collision[side]}" width="280" '
                         f'alt="{link} {name + " " if name else ""}collision, {view}">'
                         for side, view in (('front', 'oblique'), ('rear', 'opposite'))]
                sections += f'| {first} | {cells[0]} | {cells[1]} |\n'
                first = ''
            if first:
                sections += f'| {first} | | |\n'
    return sections


def render(md, text, doc, target, source_url):
    """Render Markdown, check its local images and link other files to GitHub."""
    html = md.render(text)
    for src in re.findall(r'src="([^":]+)"', html):
        if not (target/src).is_file():
            raise FileNotFoundError(
                f'{doc.relative_to(ROOT)}: missing {target/src}')
    doc_url = urljoin(source_url, doc.relative_to(ROOT).as_posix())

    def source_link(match):
        url = match[1]
        if re.match(r'[a-z][a-z0-9+.-]*:|#|/', url) or url.endswith('index.html'):
            return match[0]
        return f'href="{urljoin(doc_url, url)}"'

    return re.sub(r'href="([^"]+)"', source_link, html)


def build(previews, output):
    md = MarkdownIt('commonmark', {'html': True}).enable('table')
    source_url = ('https://github.com/' + os.getenv('GITHUB_REPOSITORY', 'enactic/openarm_description')
                  + '/blob/' + os.getenv('GITHUB_SHA', 'main') + '/')
    shutil.copytree(previews, output, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('*.json'))

    components = []
    for doc in sorted((ROOT/'assets').glob('*/*/README.md')):
        location = Path('components')/doc.parent.relative_to(ROOT/'assets')
        target = output/location
        target.mkdir(parents=True, exist_ok=True)
        text = doc.read_text().rstrip('\n') + '\n' + component_sections(previews/location)
        title = text.splitlines()[0].removeprefix('# ')
        back = os.path.relpath(output/'index.html', target)
        write_page(target/'index.html', title, f'<a href="{back}">OpenArm description</a>'
                   + render(md, text, doc, target, source_url))
        components.append((location.as_posix(), title))

    readme = ROOT/'README.md'
    text = add_preset_previews(readme.read_text(), components, previews)
    write_page(output/'index.html', text.splitlines()[0].removeprefix('# '),
               render(md, text, readme, output, source_url))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--previews', type=Path, default=ROOT/'previews',
                        help='images written by render_previews.py (default: %(default)s)')
    args = parser.parse_args()
    build(args.previews.resolve(), args.output.resolve())
