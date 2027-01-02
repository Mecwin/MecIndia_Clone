"""Static, searchable buyer guides. The page scripts enhance these links and tables."""
from html import escape as esc
import json
from pathlib import Path
from urllib.parse import quote

import evaluation

SOURCE = Path(__file__).resolve().parent
APPLICATIONS = json.loads((SOURCE / 'aerospace.json').read_text())
DEFENCE = json.loads((SOURCE / 'defence.json').read_text())
HARNESSES = json.loads((SOURCE / 'harnesses.json').read_text())
HANDLING = json.loads((SOURCE / 'material-handling.json').read_text())
PRODUCTS = HANDLING['products']
PDF = 'Mecwin-Material-Handling.pdf'
META = {
    'aerospace-motors': dict(title='Aerospace Motors', description=(
        'Explore Mecwin aerospace motors for cooling, scavenge fans, rotary actuators, eVTOL, positioning, pumps and windshield wipers. Discuss a custom design.')),
    'defence-motors': dict(title='Ground Defence Motors', description=(
        'Explore Mecwin motors for ground vehicle traction, wheel hubs, steering, track tension and suspension. Review contract standards and request a quote.')),
    'wiring-harnesses': dict(title='Wiring Harnesses', description=(
        'Compare eight build-to-print wiring harness families for power, signals, data and rugged equipment. Review testing, download the catalogue and request a quote.')),
    'material-handling': dict(title='Material handling', description=(
        'Compare Mecwin drive wheels, steering motors, AGV drives and actuators for material handling. Filter by voltage and shortlist models for a quotation.')),
}
CLOSE = '<form method="dialog"><button aria-label="Close" class="close-sheet">×</button></form>'


def draft_link(email, subject, body):
    return f'mailto:{email}?subject={quote(subject)}&amp;body={quote(body)}'


def application_card(item, media, icon, sheet, heading, content, draft='', image=''):
    """Keep the email link separate from the keyboard-accessible detail link."""
    title = esc(item['name'])
    anchor = item.get('icon') or item['slug']
    if draft:
        action = f'<a class="application-email" href="{draft}" aria-label="Email draft for {title}">Email draft {icon("arrow")}</a>'
    else:
        action = f'<span class="application-email">Choose market {icon("arrow")}</span>'
    tile = f'''<article id="{anchor}">
        <a class="application-tile" href="#{sheet}" aria-haspopup="dialog" aria-controls="{sheet}">
        {media}{icon('ne')}<h2>{title}</h2><span>{esc(item['application'])}</span>{action if not draft else ''}</a>
        {action if draft else ''}</article>'''
    dialog = f'''<dialog id="{sheet}" class="buyer-sheet" aria-labelledby="{heading}">
        {CLOSE}{image or media}<h2 id="{heading}">{title}</h2>{content}</dialog>'''
    return tile, dialog


def application_grid(cards, label, note, email):
    tiles, dialogs = zip(*cards)
    return f'''<section id="families" class="application-grid" aria-label="{label}">{''.join(tiles)}</section>
        <div class="catalogue-note"><p>{esc(note)}</p>
        <a href="mailto:{email}">{email}</a></div>{''.join(dialogs)}'''


def enquiry_content(item, draft, icon, extra='', actions='', notice=''):
    reminder = f'<p class="sharing-note">{esc(notice)}</p>' if notice else ''
    return f'''<p>{esc(item['purpose'])}</p>{extra}
        <div class="enquiry-inputs"><h3>Include in your enquiry</h3><p>{esc(item['include'])}</p></div>
        {reminder}<div class="sheet-actions"><a class="btn" href="{draft}">Draft enquiry {icon('ne')}</a>{actions}</div>'''


def motor_heading(key, email, icon):
    return f'''<div class="catalogue-heading"><h1>{META[key]['title']}</h1>
        <a class="btn" href="mailto:{email}">Contact engineering {icon('ne')}</a></div>'''


def aerospace(email, icon):
    cards = []
    for i, app in enumerate(APPLICATIONS):
        symbol = (SOURCE / 'aerospace' / (app['icon']+'.svg')).read_text().strip()
        fields = app['fields'] + ['Quantity', 'Company']
        body = f"Dear Mecwin team,\n\nPlease review my requirement for {app['name']}.\n\n"
        body += ''.join(field+': \n' for field in fields)
        draft = draft_link(email, 'Aerospace | '+app['name'], body)
        details = ''
        if 'details' in app:
            details = f'''<a href="{esc(app['details'])}" target="_blank" rel="noopener">Product details {icon('ne')}</a>'''
        content = enquiry_content(app, draft, icon, f"<p>{esc(app['selection'])}</p>", details)
        cards.append(application_card(app, symbol, icon, f'm{i}', f'name{i}', content, draft))
    return motor_heading('aerospace-motors', email, icon) + application_grid(
        cards, 'Motor applications', 'Select a tile for details and enquiry options.', email)


def market_guide(icon):
    choices, panels = [], []
    for market in DEFENCE['markets']:
        name = market['market']
        anchor = 'market-' + name.lower()
        choices.append(f'<button type="button" aria-controls="{anchor}">{name}</button>')
        requirements = ''.join(f'<dt>{esc(title)}</dt><dd>{esc(text)}</dd>'
                               for title, text in market['requirements'])
        sources = ''.join(f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)} {icon("ne")}</a>'
                          for label, url in market['references'])
        panels.append(f'''<article id="{anchor}"><h3>{name}</h3><dl>{requirements}</dl>
            <div class="market-sources">{sources}</div></article>''')
    return f'''<p>Check the standards, editions and acceptance limits in your contract.
        These references do not establish qualification for a Mecwin product.</p>
        <div role="group" class="market-choices" aria-label="Market" hidden>{''.join(choices)}</div>
        <div class="market-panels" aria-live="polite">{''.join(panels)}</div>'''


def defence(email, icon, request):
    cards = []
    for i, app in enumerate(DEFENCE['applications']):
        symbol = (SOURCE / 'defence' / (app['icon']+'.svg')).read_text().strip()
        draft = ''
        if app['icon'] == 'military-standards':
            content = market_guide(icon)
        else:
            category = '' if app['icon'] == 'request-quote' else app['name']
            body = ('Dear Mecwin team,\n\nPlease review my ground vehicle enquiry.\n\n'
                    f'Category: {category}\nApplication: \nOperating requirements: \n'
                    'Applicable standards and revisions: \nQuantity: \nDelivery location: \nCompany: \n\n'
                    'Please advise how to share any controlled information securely.')
            draft = draft_link(email, 'Ground defence | '+app['name'], body)
            form = f'<a href="{esc(request("defence-motors", category or "Ground defence motors"))}">Use quotation form {icon("arrow")}</a>'
            content = enquiry_content(app, draft, icon, actions=form,
                notice='Share only non-confidential requirements in this enquiry.' if category else '')
        cards.append(application_card(app, symbol, icon, f'm{i}', f'name{i}', content, draft))
    return motor_heading('defence-motors', email, icon) + application_grid(
        cards, 'Motor applications', 'Start with a non-confidential brief. Agree on a secure channel before sharing controlled information.', email)


def harness_quality(email, icon):
    return f'''<section class="harness-quality" id="quality" aria-labelledby="quality-title">
        <div class="kicker">Build to print</div>
        <div class="row"><h2 id="quality-title">Quality &amp; traceability</h2>
        <a class="btn text" href="mailto:{email}?subject=Harness%20quality%20documentation">Request documentation {icon('ne')}</a></div>
        <ol>
        <li><h3>Drawing review</h3><p>We check the drawing revision, bill of materials and connector schedule. We ask for approval before substituting a part.</p></li>
        <li><h3>Assembly &amp; inspection</h3><p>Specify IPC/WHMA-A-620F Class 3 criteria where required. Options include MIL-DTL-38999 connectors, PTFE wire, shielding braid and moulded boots.</p></li>
        <li><h3>Electrical testing</h3><p>We check pin mapping and continuity on every harness. The agreed test plan defines insulation resistance, dielectric withstand and shield bonding tests.</p></li>
        <li><h3>Delivery records</h3><p>List the records you need with the shipment, such as first article inspection results, serialised test reports and certificates of conformity.</p></li>
        </ol></section>'''


def harnesses(email, icon, request, catalogue, directory):
    cards = []
    for i, item in enumerate(HARNESSES, 1):
        body = (f"Dear Mecwin team,\n\nPlease quote for {item['name']}.\n\n"
                f"Application: \n{item['include'].removesuffix('.')}: \nPrototype quantity: \nBatch quantity: \n"
                "Required delivery: \nDelivery location: \nInspection and test requirements: \nNDA required: \n"
                "Company and contact: \n\nPlease advise how to share drawings securely.")
        draft = draft_link(email, 'Harness RFQ | '+item['name'], body)
        photo = f'<img src="/assets/harnesses/{item["slug"]}.webp" width="410" height="307"'
        image = f'<a class="sheet-photo" href="{catalogue}#page={item["page"]}" target="_blank" rel="noopener">{photo} alt="{esc(item["alt"])}"><span>Catalogue p. {item["page"]} {icon("ne")}</span></a>'
        features = '<ul>'+''.join(f'<li>{esc(s)}</li>' for s in item['features'])+'</ul>'
        form = f'<a href="{esc(request("wiring-harnesses", item["name"]))}">Use quotation form {icon("arrow")}</a>'
        content = enquiry_content(item, draft, icon, features, form,
            'Include prototype and batch quantities and your delivery date. Arrange a secure exchange for controlled drawings.')
        cards.append(application_card(item, photo+' alt="">', icon, f'f{i}', f't{i}', content, draft, image))
    heading = f'''<div class="catalogue-heading"><h1>Wiring Harnesses</h1>
        <div class="harness-actions"><button type="button" data-compare-options hidden>Compare applications</button>
        <a href="#quality">Quality &amp; testing</a>
        <a class="btn" href="{catalogue}" download="Mecwin-Wiring-Harness.pdf">{icon('download')} <span>Download <span class="wide-label">catalogue · </span>PDF</span></a></div></div>
        <p class="harness-intro">From prototypes to production batches, we build to your drawings and check every harness for pin mapping and continuity.</p>'''
    return heading + directory + application_grid(cards, 'Harness families',
        'Illustrative assemblies from the Mecwin catalogue. Select a family for specifications and a quote.', email) + harness_quality(email, icon)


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
    <div class="handling-heading"><div><div class="kicker">Material handling</div>
    <h2>{esc(data['heading'])}</h2><p>{esc(data['intro'])}</p></div>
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
    <button type="button" data-compare-options hidden>Compare</button>
    <button type="button" class="btn review-models" aria-haspopup="dialog">Review enquiry {icon('arrow')}</button></div>
    {evaluation.comparison("Compare shortlisted products", ["Model","Voltage","Power","Key specification"])}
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
    if key in ('aerospace-motors', 'defence-motors'):
        items = APPLICATIONS if key == 'aerospace-motors' else DEFENCE['applications']
        rows = [(a['name'], a['icon'], a['application']) for a in items]
    elif key == 'wiring-harnesses':
        rows = [(item['name'], item['slug'], item['application']) for item in HARNESSES]
    else:
        rows = [(p['name']+' · '+p['model'], f'product-{i}',
                 ' · '.join([p['voltage'], p['power'], p['spec']])+(' · Verify configuration' if p.get('verify') else ''))
                for i,p in enumerate(PRODUCTS,1)]
    return {'@type':'ItemList', 'name':META[key]['title'], 'numberOfItems':len(rows),
            'itemListElement':[{'@type':'ListItem','position':i,'name':name,'url':url+'#'+anchor,'description':desc}
                               for i,(name,anchor,desc) in enumerate(rows,1)]}
