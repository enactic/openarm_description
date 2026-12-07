#!/usr/bin/env python3
# Copyright 2026 Enactic, Inc.
# SPDX-License-Identifier: Apache-2.0

# /// script
# dependencies = ["markdown-it-py>=3,<5"]
# ///
"""Package rendered previews and their README tables as a self-contained gallery."""

import argparse
from html import escape
import os
from pathlib import Path
import re
import shutil
from urllib.parse import urljoin

from markdown_it import MarkdownIt


ROOT = Path(__file__).resolve().parents[1]
PAGES = 'https://enactic.github.io/openarm_description/'
STYLE = """body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:2rem auto;padding:0 1rem}
img{max-width:100%;height:auto}table{border-collapse:collapse}
td,th{border:1px solid #aaa;padding:.4rem;vertical-align:top}"""


def write_page(path, title, body):
    path.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8">'
                    f'<meta name="viewport" content="width=device-width, initial-scale=1">'
                    f'<title>{escape(title)}</title><style>{STYLE}</style><main>{body}</main></html>\n')


def build(output):
    md = MarkdownIt('commonmark').enable('table')
    source_url = ('https://github.com/' + os.getenv('GITHUB_REPOSITORY', 'enactic/openarm_description')
                  + '/blob/' + os.getenv('GITHUB_SHA', 'main') + '/')
    entries = []
    pages = [(doc, Path('components') / doc.parent.relative_to(ROOT/'assets'), doc.parent/'.preview')
             for doc in sorted((ROOT/'assets').glob('*/*/README.md')) if PAGES in doc.read_text()]
    pages.append((ROOT/'docs/presets.md', Path('presets'),
                 ROOT/'docs/images/presets'))
    for doc, location, images in pages:
        target = output/location
        shutil.copytree(images, target, dirs_exist_ok=True)
        text = doc.read_text()
        if doc == ROOT/'docs/presets.md':
            text = '# Robot presets\n' + text.split('\n## Previews\n', 1)[1]
        title = text.splitlines()[0].removeprefix('# ')
        html = md.render(text)

        def local_image(match):
            image = output/match[1]
            if not image.is_file():
                raise FileNotFoundError(
                    f'{doc.relative_to(ROOT)} references missing {image}')
            return 'src="' + os.path.relpath(image, target) + '"'

        html = re.sub(r'src="' + re.escape(PAGES) +
                      r'([^"]+)"', local_image, html)
        doc_url = urljoin(source_url, doc.relative_to(ROOT).as_posix())
        html = re.sub(
            r'href="(\.\.?/[^"]+)"', lambda m: f'href="{urljoin(doc_url, m[1])}"', html)
        back = os.path.relpath(output/'index.html', target)
        write_page(target/'index.html', title,
                   f'<a href="{back}">Preview gallery</a>' + html)
        entries.append(
            f'<li><a href="{location}/index.html">{escape(title)}</a></li>')
    write_page(output/'index.html', 'OpenArm preview gallery',
               '<h1>OpenArm preview gallery</h1><ul>' + ''.join(entries) + '</ul>')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output.resolve())
