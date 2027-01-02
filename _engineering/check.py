"""Validate the static website with the standard library. Run from the repo root."""
import json
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, quote, unquote, parse_qs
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
        self.options=set()
        self.enquiries=set()
        self.pdfs=set()
        self.ids=set()
        self.fragments=set()
        self.headings=0
        html=file.read_text()
        assert html.count('class="brand"')==1 and html.count('class="footer-intro"')==1,file
        assert html.count('class="catalogue-destination"')==12,file
        assert 'data-choice=' not in html and 'portfolio-preview' not in html,file
        assert not re.search(r'\b(medical|home[ -]?appliances?|EV motors?)\b',html,re.I),file
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag=='option' and attrs.get('value'):
            self.options.add(attrs['value'])
        if tag=='a' and attrs.get('href'):
            href=attrs['href']
            dest=target(href,self.file)
            if 'data-mw-rfq' in attrs or (self.file.parts[0]=='ProductCatagory' and 'model-quote' in attrs.get('class','').split()):
                assert href.startswith('/rfq/?topic='),(self.file,href)
            if dest==Path('rfq/index.html'):
                self.enquiries.update(parse_qs(urlsplit(href).query).get('topic',[]))
            anchor=unquote(urlsplit(href).fragment)
            if dest and dest.suffix.lower()=='.pdf':
                self.pdfs.add(dest)
            if dest and dest.suffix=='.html' and anchor:
                self.fragments.add((dest,anchor))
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
oem=sitemap('sitemap-oem.xml')
assert oem<=public
new={target(i['url']) for i in json.loads(Path('capabilities.json').read_text())['pages']}
assert new<=public
for item in json.loads(Path('products.json').read_text())['entries']:
    assert target(item['url']) in public
    for url in item.get('documents',[]):
        doc=target(url)
        assert doc.stat().st_size>0,doc
for url in re.findall(r'\]\((https://[^)]+)\)',Path('llms.txt').read_text()):
    assert target(url).is_file(),url
topics=Page(Path('rfq/index.html')).options
ids={}
fragments=set()
seen=set()
todo={Path('index.html')}
while todo:
    source=todo.pop()
    if source in seen:
        continue
    seen.add(source)
    page=Page(source)
    assert page.enquiries<=topics,(source,page.enquiries-topics)
    ids[source]=page.ids
    fragments.update(page.fragments)
    if source == Path('resources/index.html'):
        listed={Path(f) for row in Path('_engineering/downloads.txt').read_text().splitlines()
                if row and not row.startswith('[') for f in row.split('|')[1:]}
        assert listed == page.pdfs,listed ^ page.pdfs
        for pdf in listed:
            with pdf.open('rb') as file:
                assert file.read(5)==b'%PDF-',pdf
    assert page.headings==1,source
    todo.update(page.links-seen)
for source,anchor in fragments:
    assert anchor in ids[source],(source,anchor)
assert public==seen,(public-seen,seen-public)
print(f'{len(seen)} pages reachable. Sitemaps, static links, metadata and document paths passed.')

index=json.loads(Path('assets/search.json').read_text())
assert len(index)==len({i['path'] for i in index})
for item in index:
    dest=target(item['path'])
    assert item['title'] and item['kind'] and item['path'].startswith('/'),item
    assert dest in (listed if item['kind']=='PDF' else public),item
indexed={target(i['path']) for i in index}
assert public <= indexed,public-indexed
primary={Path(row.split('|')[1]) for row in Path('_engineering/downloads.txt').read_text().splitlines()
         if row and not row.startswith('[')}
assert primary <= indexed,primary-indexed
print(f'{len(index)} search destinations verified.')

# The category menus and filter must lead to real public pages with valid RFQ topics.
divisions={}
for row in Path('_engineering/divisions.txt').read_text().splitlines():
    if row.startswith('['):
        parent=row[1:-1]
        divisions[parent]=[]
    elif row and not row.startswith('#'):
        divisions[parent].append(row.split('|')[0])
assert [len(items) for items in divisions.values()]==[6,5,5,5]
tech=set(json.loads(Path('_engineering/technologies.json').read_text()))
assert tech=={'bldc','pmsm','pmdc','ac-induction','axial-flux','eesm'}
navigation=Path('index.html').read_text().split('<nav aria-label="Main navigation"')[1].split('</nav>')[0]
families=['motors','controllers','actuators','wiring-harnesses']
sectors=['aerospace-space-defence','defence','drones-uavs','industrial','material-handling',
         'process-chemical','oil-gas','agriculture']
assert re.findall('class="catalogue-destination" href="/industries/([^/]+)/"',navigation)==sectors
assert re.findall('class="catalogue-destination" href="/products/([^/]+)/"',navigation)==families
for group,keys in [('products',list(divisions)+['controllers']+sum(divisions.values(),[])),('technologies',tech)]:
    for key in keys:
        route=f'/{group}/{key}/'
        assert key in topics and target(route) in new,route
        if group=='technologies' or key in families:
            assert f'href="{route}"' in navigation,route
        if key in divisions or key=='controllers':
            parent=target('/products/motors/' if key=='drone-motors' else '/products/').read_text()
            assert f'href="{route}"' in parent,route
        for parent,children in divisions.items():
            if key in children:
                assert f'href="{route}"' in target('/products/'+parent+'/').read_text(),route
        assert f'/rfq/?topic={key}' in target(route).read_text(),route
motor_page=Path('products/motors/index.html').read_text()
for key in tech:
    assert f'data-motor="{key}"' in motor_page and f'data-matches="{key}"' in motor_page,key
print('Four families, eight industries, 21 specialist categories and six technologies verified.')

# The browser fetches these fragments only when a visitor explores a product.
# Validate the static fallback and the optional view against the same inventory.
quick=json.loads(Path('assets/explorer.json').read_text())
assert set(quick)==set(families)|tech
for key,fragment in quick.items():
    view=Page(Path('index.html'))
    view.links.clear()
    view.pdfs.clear()
    view.enquiries.clear()
    view.fragments.clear()
    view.feed(fragment)
    view.close()
    assert view.links<=public,(key,view.links-public)
    assert view.enquiries=={key},(key,view.enquiries)
    assert view.pdfs<=listed,(key,view.pdfs-listed)
    assert all(anchor in ids[source] for source,anchor in view.fragments),key
    if key=='controllers':
        assert all(target(route) in view.links for route in
                   ['/products/controllers/','/services/drive-development/','/services/pcb-build-test/','/digital/iot/'])
    elif key in divisions:
        assert all(target(f'/products/{child}/') in view.links for child in divisions[key]),key
    else:
        assert target(f'/technologies/{key}/') in view.links,key
        assert ('class="operating-points"' in fragment)==(key not in {'eesm','axial-flux'}),key
    assert '<script' not in fragment and 'data:image/' not in fragment,key
home=Path('index.html').read_text()
assert home.count('class="pin"')==home.count('class="card"')==4
assert home.count(' data-story')==3
assert 'Design preview' not in home
for section,keys in [('products',families),('technologies',tech),('industries',sectors)]:
    main=target('/'+section+'/').read_text().split('<main id="main">')[1].split('</main>')[0]
    for key in keys:
        assert f'href="/{section}/{key}/"' in main,key
programmes=json.loads(Path('_engineering/programmes.json').read_text())
hub=target('/services/').read_text()
service_menu=navigation.split('id="cap-services" class="cap-list">')[1].split('</div>')[0]
for surface in [service_menu,
                home.split('<div class="offer-index service-list">')[1].split('</section>')[0],
                hub.split('<div class="offer-index service-list">')[1].split('</section>')[0]]:
    assert re.findall(r'href="/services/([a-z-]+)/"',surface)==list(programmes['services'])
    for slug,item in programmes['services'].items():
        assert f'src="/assets/services/{slug}.webp"' in surface
        assert escape(item['label']) in surface
        if surface != service_menu:
            assert escape(item['summary']) in surface
print('Product finder links, specification tables and six engineering service entries verified.')

# Keep the new application, service and facility routes tied to the shared navigation.
assert set(programmes['industries'])==set(sectors)|{'off-highway'}
for section,expected in [('industries',9),('services',6),('digital',8),('facilities',8)]:
    assert len(programmes[section])==expected
    for slug in programmes[section]:
        url=f'/{section}/{slug}/'
        parent = target('/digital/').read_text() if section=='digital' else home
        assert target(url) in public and f'href="{url}"' in parent,url
        html=target(url).read_text()
        if section in ('services','digital'):
            assert html.count('id="quote"')==1 and f'option selected value="{slug}"' in html,url
        if section=='industries':
            assert 'id="discuss"' in html and 'id="options"' in html,url
            if slug in sectors:assert 'class="sector-list"' in html,url
assert re.findall('<summary>(.*?)</summary>', navigation)==[
    'Products &amp; Industries','Motor Technologies','Capabilities','Software, IoT &amp; AI/ML','Company']
utility=home.split('<div class="utility">')[1].split('<div class="mast-row">')[0]
assert re.findall('<summary>(.*?)</summary>',utility)==['Resources']
resources=utility.split('<div class="mega resources">')[1]
assert re.findall('href="(.*?)"',resources)[0]=='/resources/#catalogues'
for url in ['/resources/','/resources/#catalogues','/resources/motor-selection/#torque']:
    assert f'href="{url}"' in resources and f'href="{url}"' in navigation.split('class="mobile-links">')[1]
for group in ['services','capabilities','quality']:
    assert f'aria-controls="cap-{group}"' in navigation and f'id="cap-{group}"' in navigation
assert '/resources/#catalogues' in navigation.split('<summary>Products &amp; Industries</summary>')[1].split('</details>')[0]
assert '/industries/agriculture/' in navigation and '/products/controllers/' in navigation
assert 'href="/digital/"' in home.split('<main',1)[1].split('</main>',1)[0]
digital_hub=target('/digital/').read_text()
for surface in (navigation.split('class="visual-grid digital">')[1].split('</div>')[0],
                digital_hub.split('class="offer-index service-list">')[1].split('</section>')[0]):
    assert re.findall(r'href="/digital/([a-z-]+)/"',surface)==list(programmes['digital'])
    for entry in programmes['digital'].values():
        assert escape(entry['label']) in surface and escape(entry['summary']) in surface
def schema_node(html,kind):
    raw=html.split('<script type="application/ld+json">',1)[1].split('</script>',1)[0]
    return next(node for node in json.loads(raw)['@graph'] if node['@type']==kind)

entries=schema_node(digital_hub,'CollectionPage')['mainEntity']['itemListElement']
assert target('/digital/') in oem
for entry,(slug,service) in zip(entries,programmes['digital'].items(),strict=True):
    url=host+'digital/'+slug+'/'
    assert target(url) in oem and entry['url']==url
    assert entry['name']==service['label'] and entry['description']==service['summary']
    html=target(url).read_text()
    assert schema_node(html,'Service')['url']==url
    crumbs=schema_node(html,'BreadcrumbList')['itemListElement']
    assert [crumb['item'] for crumb in crumbs]==[host,host+'digital/',url]
assert digital_hub.count('id="demo"')==1
assert 'id="demo"' in target('/digital/iot/').read_text()
for path in ['/','/digital/']:
    assert 'class="scenarios"' not in target(path).read_text()
for path in ['/company/oem-manufacturing/', '/resources/engineering-records/', '/resources/application-examples/']:
    assert target(path) in new
    assert path in target('/company/' if path.startswith('/company') else '/resources/').read_text()
quality=target('/company/quality/').read_text()
for pdf in Path('assets/records').glob('*.pdf'):
    assert f'href="/{pdf}" download' in quality,pdf
    with pdf.open('rb') as file:
        assert file.read(5)==b'%PDF-',pdf
assert len(re.findall('class="record"',quality))==6
assert len(re.findall('class="on-request"',quality))==4
assert 'id="traceability"' in quality and 'id="approvals"' in quality
print('Industry routes, facility pages, 14 scoped forms and quality records verified.')

# The legacy directories and new comparison guides must remain usable without JS.
for source in public:
    body=source.read_text()
    header=body.split('<nav aria-label="Main navigation" id="nav">',1)[1].split('</nav>',1)[0]
    assert header==navigation.split(' id="nav">',1)[1],source
    assert utility in body,source
directory=Path('products.html').read_text()
for item in json.loads(Path('products.json').read_text())['entries']:
    assert 'href="'+escape(item['url'].removeprefix(host[:-1]))+'"' in directory,item['url']
for code in ['31MET046-2460','MT-RF-1.5','MTH180-25-001']:
    assert code in directory,code
    assert any(code in row['text'] for row in index),code
for path in ['/company/oem-manufacturing/', '/resources/engineering-records/', '/resources/application-examples/']:
    assert target(path) in sitemap('sitemap-oem.xml')
print('Uniform navigation, technical model lookup and OEM discovery routes passed.')
