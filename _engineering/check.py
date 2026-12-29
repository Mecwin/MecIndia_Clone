"""Validate the static website with the standard library. Run from the repo root."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, quote, unquote
from xml.etree import ElementTree

host = 'https://mecwinindia.com/'
def target(url, source='index.html'):
    url=urlsplit(urljoin(host+quote(str(source)),url.strip()))
    if url.hostname not in ('mecwinindia.com','www.mecwinindia.com'):
        return None
    file=Path(unquote(url.path.lstrip('/')))
    return file/'index.html' if file.is_dir() else file

class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.file=file
        self.structured=False
        self.links=set()
        self.headings=0
        self.feed(file.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag=='script':
            self.structured=attrs.get('type')=='application/ld+json'
        if tag=='h1':
            self.headings+=1
        for name in ('href','src','data-src','poster'):
            value=attrs.get(name)
            if not value or value.startswith(('#','data:','javascript:')):
                continue
            f=target(value,self.file)
            if f is None:
                continue
            assert f.is_file() and f.stat().st_size,(self.file,f)
            if tag=='a' and f.suffix=='.html':
                self.links.add(f)

    def handle_endtag(self, tag):
        if tag=='script':
            self.structured=False

    def handle_data(self, data):
        if self.structured:
            json.loads(data)

def sitemap(name):
    items=[i.text for i in ElementTree.parse(name).findall('.//{*}loc')]
    assert items and len(items)==len(set(items))
    return {target(url) for url in items}

public=sitemap('sitemap.xml')
assert sitemap('sitemap-oem.xml')<=public
new={target(i['url']) for i in json.loads(Path('capabilities.json').read_text())['pages']}
assert new<=public
for item in json.loads(Path('products.json').read_text())['entries']:
    assert target(item['url']) in public
    for url in item.get('documents',[]):
        doc=target(url)
        assert doc.stat().st_size>0,doc
for url in re.findall(r'\]\((https://[^)]+)\)',Path('llms.txt').read_text()):
    assert target(url).is_file(),url
seen=set()
todo={Path('index.html')}
while todo:
    source=todo.pop()
    if source in seen:
        continue
    seen.add(source)
    page=Page(source)
    if source in new:
        assert page.headings==1,source
    todo.update(page.links-seen)
assert public==seen,(public-seen,seen-public)
print(f'{len(seen)} pages reachable. Sitemaps, static links, metadata and document paths passed.')
