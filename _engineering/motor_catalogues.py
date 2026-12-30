"""Static, searchable buyer guides. The page scripts enhance these links and tables."""
from html import escape as esc
import json
from pathlib import Path
from urllib.parse import quote

SOURCE = Path(__file__).resolve().parent
APPLICATIONS = json.loads((SOURCE / 'aerospace.json').read_text())
HANDLING = json.loads((SOURCE / 'material-handling.json').read_text())
PRODUCTS = HANDLING['products']
PDF = 'Mecwin-Material-Handling.pdf'
META = {
    'aerospace-motors': dict(title='Aerospace Motors', description=(
        'Explore Mecwin aerospace motors for cooling, scavenge fans, rotary actuators, eVTOL, positioning, pumps and windshield wipers. Discuss a custom design.')),
    'material-handling': dict(title='Material handling', description=(
        'Compare Mecwin drive wheels, steering motors, AGV drives and actuators for material handling. Filter by voltage and shortlist models for a quotation.')),
}
CLOSE = '<form method="dialog"><button aria-label="Close" class="close-sheet">×</button></form>'


def aerospace(email, icon):
    tiles, dialogs = [], []
    for i, app in enumerate(APPLICATIONS):
        title = esc(app['name'])
        symbol = (SOURCE / 'aerospace' / (app['icon']+'.svg')).read_text().strip()
        subject = quote('Aerospace | '+app['name'])
        fields = app['fields'] + ['Quantity', 'Company']
        body = f"Dear Mecwin team,\n\nPlease review my requirement for {app['name']}.\n\n"
        body += ''.join(field+': \n' for field in fields)
        draft = f'mailto:{email}?subject={subject}&amp;body={quote(body)}'
        details = ''
        if 'details' in app:
            details = f'''<a href="{esc(app['details'])}" target="_blank" rel="noopener">Product details {icon('ne')}</a>'''
        tiles.append(f'''<article id="{app['icon']}">
            <a class="air-tile" href="#m{i}" aria-haspopup="dialog" aria-controls="m{i}">
            {symbol}{icon('ne')}<h2>{title}</h2><span>{esc(app['application'])}</span></a>
            <a class="air-email" href="{draft}" aria-label="Email draft for {title}">Email draft {icon('arrow')}</a></article>''')
        dialogs.append(f'''<dialog id="m{i}" class="buyer-sheet" aria-labelledby="name{i}">
            {CLOSE}{symbol}<h2 id="name{i}">{title}</h2>
            <p>{esc(app['purpose'])}</p><p>{esc(app['selection'])}</p>
            <div class="air-inputs"><h3>Include in your enquiry</h3><p>{esc(app['include'])}</p></div>
            <div class="sheet-actions"><a class="btn" href="{draft}">Draft enquiry {icon('ne')}</a>{details}</div>
            </dialog>''')
    return f'''<div class="catalogue-heading"><h1>Aerospace Motors</h1>
        <a class="btn" href="mailto:{email}">Contact engineering {icon('ne')}</a></div>
        <section class="air-tiles" aria-label="Motor applications">{''.join(tiles)}</section>
        <div class="catalogue-note"><p>Select a tile for details and enquiry options.</p>
        <a href="mailto:{email}">{email}</a></div>{''.join(dialogs)}'''


def product_row(index, product):
    name, model = esc(product['name']), esc(product['model'])
    warning = '<span class="verify">Verify configuration</span>' if product.get('verify') else ''
    page = product['page']
    return f'''<tr id="product-{index}" data-family="{esc(product['family'])}" data-page="{page}">
        <td class="product-photo"><img src="images/{index}.png" alt="" width="92" height="72" loading="lazy"></td>
        <th scope="row"><strong>{name}</strong><span class="model">{model}</span>
        <a href="{PDF}#page={page}" target="_blank" rel="noopener">PDF p. {page}</a>{warning}</th>
        <td class="voltage">{esc(product['voltage'])}</td><td class="power">{esc(product['power'])}</td>
        <td class="specification">{esc(product['spec'])}</td>
        <td class="pick"><button type="button" aria-pressed="false" aria-label="Select {name} {model}">+ Select</button></td>
        </tr>'''


def handling(email, icon):
    data = HANDLING
    metrics = ''.join(f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>' for value,label in data['metrics'])
    families = []
    for i,(name,description) in enumerate(data['guidance'].items()):
        count = sum(p['family']==name for p in PRODUCTS) if i else len(PRODUCTS)
        value = esc(name) if i else ''
        families.append(f'''<button type="button" value="{value}" data-guidance="{esc(description)}"
            aria-pressed="{str(i==0).lower()}">{esc(name)} <span>{count}</span></button>''')
    voltages = sorted({v for p in PRODUCTS for v in p['voltage'].split(' / ') if v != 'Confirm'})
    options = ''.join(f'<option>{esc(v)}</option>' for v in voltages)
    rows = ''.join(product_row(n,p) for n,p in enumerate(PRODUCTS,1))
    return f'''<div class="buyer-catalogue handling" id="model-finder">
    <div class="handling-heading"><div><div class="kicker">Products / Material handling</div>
    <h1>{esc(data['heading'])}</h1><p>{esc(data['intro'])}</p></div>
    <a class="btn" href="{PDF}" download="{PDF}">{icon('download')} Download catalogue · PDF</a></div>
    <dl class="handling-metrics">{metrics}</dl>
    <div class="model-controls" hidden>
    <div class="family-tabs" role="group" aria-label="Product family">{''.join(families)}</div>
    <div class="model-fields">
    <label>Search products<input type="search" placeholder="Search model, size or keyword" autocomplete="off"></label>
    <label>Rated voltage<select><option value="">All voltages</option>{options}</select></label>
    <button type="button" class="reset-models">Reset</button>
    <span class="model-count" role="status"></span></div>
    <p class="family-guidance"></p></div>
    <p class="illustrations">Illustrations show product families. Confirm dimensions against the selected model drawing.</p>
    <table class="model-table" aria-label="Material handling products"><thead><tr>
    <th scope="col">Product</th><th scope="col">Name &amp; model</th><th scope="col">Voltage</th>
    <th scope="col">Power</th><th scope="col">Key specification</th><th scope="col" class="pick">Shortlist</th>
    </tr></thead><tbody>{rows}</tbody></table>
    <p class="no-products" hidden>No matching entries. Reset the filters to see all products.</p>
    <div class="model-bar" hidden><strong role="status"></strong><button type="button" class="clear-models">Clear</button>
    <button type="button" class="btn review-models" aria-haspopup="dialog">Review enquiry {icon('arrow')}</button></div>
    <section class="rating-note"><h2>Ratings and selection</h2><p>{esc(data['ratings'])}</p>
    <p>Need help with selection? <a href="mailto:{email}">{email}</a></p></section>
    <dialog class="buyer-sheet" aria-labelledby="review-title">{CLOSE}
    <h2 id="review-title">Request a quotation</h2>
    <p>Complete the details below, then open your email app and send the enquiry to <a href="mailto:{email}">{email}</a>.</p>
    <label>Enquiry details<textarea rows="12" spellcheck="false"></textarea></label>
    <p class="length-warning" role="status" hidden>For this long enquiry, copy the details into your email to avoid truncation.</p>
    <div class="sheet-actions"><a class="btn draft" href="mailto:{email}?subject=Material%20handling%20RFQ">Open email draft {icon('ne')}</a>
    <button type="button" class="copy-models">Copy details</button></div>
    <div role="status" class="copy-message"></div></dialog></div>'''


def schema(key, url):
    if key == 'aerospace-motors':
        rows = [(a['name'], a['icon'], a['application']) for a in APPLICATIONS]
    else:
        rows = [(p['name']+' · '+p['model'], f'product-{i}',
                 ' · '.join([p['voltage'], p['power'], p['spec']])+(' · Verify configuration' if p.get('verify') else ''))
                for i,p in enumerate(PRODUCTS,1)]
    return {'@type':'ItemList', 'name':META[key]['title'], 'numberOfItems':len(rows),
            'itemListElement':[{'@type':'ListItem','position':i,'name':name,'url':url+'#'+anchor,'description':desc}
                               for i,(name,anchor,desc) in enumerate(rows,1)]}
