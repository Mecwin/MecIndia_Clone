"""Check preserved routes, public records, legacy fixtures and agreed cross-links offline."""
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urljoin, unquote, urlsplit
from xml.etree import ElementTree

import applications
import knowledge
import portfolio
from documents import REGISTER

SRC = Path(__file__).resolve().parent
BASE = 'https://mecwinindia.com'
PUBLIC = {item.text.removeprefix(BASE) for item in ElementTree.parse('sitemap.xml').findall('.//{*}loc')}
INDEX = {row['path'] for row in json.loads(Path('assets/search.json').read_text())}


def page(path):
    path = Path(unquote(urlsplit(path).path.lstrip('/')))
    return (path / 'index.html' if path.is_dir() else path).read_text()


def text(html):
    return ' '.join(unescape(re.sub('<[^>]+>', ' ', html)).split())


def check_bookmarks():
    # These inputs are read from the old inventory, never from generated HTML.
    legacy = json.loads((SRC / 'bookmarks.json').read_text())
    for path, destination in legacy['utility'].items():
        body = page(path)
        assert path not in PUBLIC | INDEX
        assert re.search('<meta [^>]*name="robots"[^>]*noindex', body, re.I), path
        if destination:
            refresh = re.search(r'content="0;\s*url=([^"]+)"', body, re.I)
            assert refresh and urljoin(path, refresh[1]) == destination, path
            assert destination in PUBLIC and BASE+destination in body, path
            assert 'http-equiv="refresh"' not in page(destination), destination
    for source, target in legacy['review'].items():
        assert source in PUBLIC & INDEX and urlsplit(target).path in PUBLIC, source
        assert target in page(source), (source, target)
    for path, expected in legacy['fixtures'].items():
        main = re.search(r'<main\b.*?</main>', page(path), re.S)[0]
        markup = re.findall(r'<table\b.*?</table>', main, re.S) or [main]
        assert sha256(text(' '.join(markup)).encode()).hexdigest() == expected, path
    print('Legacy technical fixtures, bookmarked routes and utility destinations passed.')


def check_records():
    library = page('/resources/')
    assert len(REGISTER) == library.count('class="doc-note"')
    for path, record in REGISTER.items():
        assert record['sha256'] == sha256(Path(path).read_bytes()).hexdigest(), path
        assert record['review_team'] and record['pages'] > 0
        assert record['product'] in library and record['reference'] in library
        assert urlsplit(record['product']).path in PUBLIC
    for file in (SRC/'policies').glob('*.html'):
        assert file.read_text() in page('/About/Mecwin/Privacy/'+file.name)
    archive = page('/About/Mecwin/CertificationsAwards.html')
    for pdf in Path('assets/records').glob('*.pdf'):
        assert f'href="/{pdf}"' in archive
    for key, data in json.loads((SRC / 'fibre.json').read_text()).items():
        body = page(f'/ProductCatagory/WiringHarness/Products/{key}.html')
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',body,re.S)[1])['@graph']
        product, = [node for node in graph if node.get('@type')=='Product']
        assert product['manufacturer']['@id']==graph[0]['@id']
        tables = re.findall(r'<table>.*?</table>', body, re.S)
        for label, rows in data['tables'].items():
            table, = (t for t in tables if f'<caption>{label}</caption>' in t)
            assert [text(r) for r in re.findall(r'<tr>(.*?)</tr>', table, re.S)] == [' '.join(row) for row in rows]
    print('Document fingerprints, original policies, scan links and optical tables passed.')


def check_guides():
    oem = {node.text for node in ElementTree.parse('sitemap-oem.xml').findall('.//{*}loc')}
    llms = Path('llms.txt').read_text()
    resources = page('/resources/')
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', resources, re.S)[1])['@graph']
    hub, = [node for node in graph if node['@type']=='CollectionPage']
    indexed = {item['url'] for item in hub['mainEntity']['itemListElement']}
    examples = page('/resources/application-examples/')
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', examples, re.S)[1])['@graph']
    collection, = [node for node in graph if node['@type']=='CollectionPage']
    assert [i['url'] for i in collection['mainEntity']['itemListElement']] == [
        BASE+'/resources/'+k+'/' for k in knowledge.STUDIES]
    assert len({row['id'] for row in REGISTER.values()}) == len(REGISTER)
    for key,(title,summary,_,topic) in knowledge.GUIDES.items():
        path = '/resources/'+key+'/'
        body = page(path)
        assert BASE+path in indexed & oem and BASE+path in llms and path in PUBLIC & INDEX
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', body, re.S)[1])['@graph']
        article = graph[2]['mainEntity']
        assert article['@type']=='TechArticle' and article['url']==BASE+path
        assert article['headline']==title and article['description']==summary
        assert title in text(body) and summary in text(body)
        header = unescape(re.search(r'<a class="rfq" href="([^"]+)"', body)[1])
        fields = parse_qs(urlsplit(header).query)
        purpose = 'Supplier qualification review' if key == knowledge.SUPPLIER else title
        assert fields == {'topic':[topic], 'product':[purpose]},path
        if key in knowledge.STUDIES:
            trail, = [node for node in graph if node['@type']=='BreadcrumbList']
            assert trail['itemListElement'][-2]['item']==BASE+'/resources/application-examples/'
            s = knowledge.STUDIES[key]
            assert 1 <= s.page <= REGISTER[s.source]['pages']
            assert article['citation']['url']==BASE+s.pdf
            assert s.pdf in body and s.pdf in page('/resources/application-examples/')
            assert s.finding in text(body)
        if key in knowledge.MARKETS:
            assert article['spatialCoverage']['name']==knowledge.MARKETS[key].region
            assert path in page('/company/international/')
    for sector,study in knowledge.READING.items():
        path, = [route for route in PUBLIC if route.endswith('/'+sector+'/')]
        assert '/resources/'+study+'/' in page(path), (sector,study)
    print('Guide sources, regional metadata, sector links and enquiry topics passed.')


def check_applications():
    routes = {p for p in PUBLIC if re.fullmatch('/(products|industries|equipment)/[^/]+/', p)}
    options = set(re.findall(r'<option value="([a-z0-9-]+)"',page('/rfq/')))
    assert {p.split('/')[2] for p in routes} == set(applications.CHOICES)
    for path in routes:
        key = path.split('/')[2]
        body = page(path)
        assert body.count('id="application-guide"') == 1 and key in options, path
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',body,re.S)[1])['@graph']
        parts = {part['url']:part for part in graph[2]['hasPart'] if part.get('@type')=='WebPageElement'}
        for choice in applications.CHOICES[key]:
            assert body.count(f'id="{choice.anchor}"') == 1, path
            panel = body.split(f'id="{choice.anchor}"', 1)[1].split('</article>', 1)[0]
            part = parts[BASE+path+'#'+choice.anchor]
            assert part['name'] == choice.label and part['description'] == choice.advice
            assert choice.advice in text(panel) and choice.inputs in text(panel), path
            href, = re.findall('class="use-enquire" href="([^"]+)"', panel)
            assert parse_qs(urlsplit(unescape(href)).query) == {'topic':[key], 'product':[choice.label]}
    records = json.loads(Path('products.json').read_text())['entries']
    for item in records:
        path = urlsplit(item['url']).path
        assert path in PUBLIC and page(path).count('class="spec-next"') == 1, path
    print(f'{len(routes)} application guides and {len(records)} technical record links passed.')


def check_motor_series():
    oem = {node.text for node in ElementTree.parse('sitemap-oem.xml').findall('.//{*}loc')}
    shared = ['/products.html', '/products/motors/', '/products/drone-motors/', '/industries/drones-uavs/']
    for code,kv,prop in applications.OUTRUNNERS:
        path = portfolio.model_path(code)
        assert path in PUBLIC & INDEX and BASE+path in oem
        for route in shared:
            assert f'href="{path}"' in page(route), (route,code)
        body = page(path)
        assert kv in body and prop in body
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',body,re.S)[1])['@graph']
        product = graph[2]['about']
        assert (product['@type'],product['model'],product['url']) == ('Product',code,BASE+path)
        header, = re.findall(r'<a class="rfq" href="([^"]+)"',body)
        assert parse_qs(urlsplit(unescape(header)).query) == {'topic':['drone-motors'],'product':[code+' drone motor']}
    assert f'href="{portfolio.model_path("6215")}"' in page('/industries/agriculture/')
    print('Shared drone motor records, winding data and model-specific enquiries passed.')


def check_metadata():
    titles, summaries = set(), set()
    for path in sorted(PUBLIC):
        body = page(path)
        title, = re.findall(r'<title>(.*?)</title>', body.split('</head>')[0], re.S)
        summary, = re.findall(r'<meta\s+name="description"\s+content="([^"]+)"', body, re.I)
        canonical, = re.findall(r'<link\s+rel="canonical"\s+href="([^"]+)"', body, re.I)
        assert unquote(unescape(canonical)) == unquote(BASE+path), (path, canonical)
        assert title not in titles and summary not in summaries, path
        titles.add(title)
        summaries.add(summary)
    print('Distinct page titles, descriptions and matching canonical addresses passed.')


if __name__ == '__main__':
    check_bookmarks()
    check_applications()
    check_records()
    check_metadata()
    check_motor_series()
    check_guides()
