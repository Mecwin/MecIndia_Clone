"""Connect preserved catalogue records to their application and engineering guides."""
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit

from applications import CHOICES

STYLES = '<link rel="stylesheet" href="/assets/technical-next.css?v=1">'
START = '<!-- technical next -->'
END = '<!-- /technical next -->'


def build(catalog, paths, icon):
    sources = {}
    for product in catalog:
        path = Path(unquote(urlsplit(product['url']).path).lstrip('/'))
        key = (path.parts[1], path.stem)
        assert key not in sources, path
        sources[key] = path

    links = {}
    for row in Path(__file__).with_name('technical-paths.txt').read_text().splitlines():
        if not row or row.startswith('#'):
            continue
        if row.startswith('['):
            group = row[1:-1]
            continue
        stem, heading, note, target, action = row.split('|')
        path = sources.pop((group, stem))
        key, _, case = target.partition('#')
        anchor = ''
        if case:
            anchor = 'use-' + case
            assert anchor in {item.anchor for item in CHOICES[key]}, target
        elif key in CHOICES and key != 'frameless-motors':
            anchor = 'application-guide'
        href = paths[key] + ('#' + anchor if anchor else '')
        links[path] = f'''{START}<aside class="spec-next" aria-labelledby="spec-review">
    <div><h2 id="spec-review">{escape(heading)}</h2><p>{escape(note)}</p></div>
    <a href="{escape(href)}">{escape(action)}{icon("arrow")}</a></aside>{END}'''
    assert not sources, sources
    return links


def refresh_legacy(html, block):
    # Keep the preserved technical record and its original tables intact.
    if START in html:
        start = html.index(START)
        html = html[:start] + html[html.index(END, start)+len(END):]
    assert html.count('</main>') == 1
    return html.replace('</main>', '</main>' + block, 1)
