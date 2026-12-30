"""Shared views for specialist products and bookmarked company pages."""
from html import escape as esc
import json
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

SRC = Path(__file__).resolve().parent
FIBRE = json.loads((SRC / 'fibre.json').read_text())
OPTICS = '/ProductCatagory/WiringHarness/Products/'
APPS = '/About/Mecwin/Privacy/'
POLICIES = {
    'Nethra2G.html': ('Mecwin Nethra (2G)', 'May 23, 2024', 'SMS permissions and pump control'),
    'Nethra4G.html': ('Mecwin Nethra (4G)', 'January 9, 2025', 'Pump monitoring, location and support tickets'),
    'workroute.html': ('Mecwin WorkRoute', 'October 3, 2024', 'Account details, location and travel history'),
}


def app_pages(render):
    choices = ''
    for file, (name, date, scope) in POLICIES.items():
        title = 'Privacy Policy for ' + name
        article = (SRC / 'policies' / file).read_text()
        body = f'''<div class="wrap catalog" id="main-content">
        <div class="breadcrumbs"><a href="/">Home</a> / <a href="{APPS}index.html">App privacy</a></div>
        <div class="app-policy"><h1>{title}</h1><p class="intro">Last updated: {date}</p>
        {article}<a href="{APPS}index.html">All app policies</a></div></div>'''
        render('app-policy', title, f'{scope}. Read the published privacy policy for {name} and find the contact for privacy questions.',
               body, 'digital', retained_path=APPS+file)
        choices += f'''<article><h2><a href="{APPS}{file}">{name}</a></h2>
        <p>{scope}</p><small>Updated {date}</small></article>'''
    return f'''<div class="community-list">{choices}</div>
    <div class="buyer-links"><a href="/privacy/">Website privacy</a>
    <a href="/privacy/#preferences">Website cookie settings</a></div>'''


def archive():
    """Keep the historical files accessible. Only the quality register discusses status."""
    files = [('iso-9001', 'ISO 9001'), ('iso-27001', 'ISO/IEC 27001'),
             ('iso-14001', 'ISO 14001'), ('iso-45001', 'ISO 45001'),
             ('iso-50001', 'ISO 50001'), ('compliance-3', 'UK Global compliance record')]
    links = ''.join(f'<a href="/assets/records/{key}.pdf">{name} (PDF)</a>' for key, name in files)
    return f'''<a class="btn" href="/company/quality/#certifications">View the certificate register</a>
    <div class="section"><h2>Original scans</h2><p>Use the register to check the printed scope, entity and expiry date.
    Ask for current evidence for your site and programme before relying on a copy.</p>
    <div class="buyer-links">{links}</div></div>'''


def matrix(title, rows):
    """Publish accessible, keyboard-scrollable specification tables with row headings."""
    columns = len(rows[0])
    head = ''.join(f'<th scope="col">{esc(value)}</th>' for value in rows[0])
    body = ''
    for name, *values in rows[1:]:
        assert len(values) in (1, columns-1), (title, values)
        span = f' colspan="{columns-1}"' if len(values) == 1 and columns > 2 else ''
        cells = ''.join(f'<td{span}>{esc(value)}</td>' for value in values)
        body += f'<tr><th scope="row">{esc(name)}</th>{cells}</tr>'
    return f'''<div class="spec-scroll" role="region" tabindex="0" aria-label="{esc(title)}">
    <table><caption>{esc(title)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'''


def pair(title, text, second_title, notes):
    return f'''<section class="pair"><div><h2>{title}</h2><p>{text}</p></div>
    <div><h2>{second_title}</h2><p>{notes}</p></div></section>'''


def labs():
    return pair('Lab equipment', 'List the number of workstations in simultaneous use, the exercises and the motor, sensor or robot interfaces. Separate shared computing hardware from equipment at each bench.',
                'Teaching and support', 'Identify who will install the equipment, train instructors and maintain software images. Specify the support period, spare parts and course material required.') + '''
    <section class="record-plan" id="process-heading"><div><div class="kicker">Example acceptance exercise</div>
    <h2 id="coe-heading">From a sensor to a plot</h2><p>Agree on the exercise and success criteria before ordering the lab.</p></div>
    <dl id="why-heading"><dt>Set up a workstation</dt><dd>Use the instructor account to prepare an exercise with a motor speed signal and a reference data set.</dd>
    <dt>Run a practical session</dt><dd>Have a learner capture a reading, plot speed against time and identify a missing sample.</dd>
    <dt id="faq-heading">Confirm handover</dt><dd>Repeat the exercise at the agreed class size. Record issues, reset the workstations and have the instructor sign off the exercise.</dd></dl></section>
    <div class="buyer-links"><a href="/rfq/?topic=public-sector&amp;scope=software&amp;scope=infrastructure&amp;product=AI%20and%20robotics%20training%20lab">Request a lab proposal</a>
    <a href="/digital/skill-development/">Training software and labs</a>
    <a href="/company/public-sector/">Tender planning</a><a href="/digital/it-equipment/">Workstations and servers</a>
    <a id="energy-heading" href="/digital/ai-development/#scope">Demand forecasting for utilities</a></div>'''


CUTTER = [('Power', '1 kW'), ('Speed', '3,000 rpm'), ('Torque', '3–4 Nm'), ('Motor weight', 'Less than 2 kg')]


def cutter():
    return '''<section class="feature lead"><div><h2>Motor selection</h2>''' + matrix('Published motor data', [
        ('Parameter', 'Value'), *CUTTER
    ]) + '''</div><img class="studio" src="/assets/products/e87b277633d2.webp" alt="Grass cutter drive motor"></section>''' + pair(
        'Confirm the operating point', 'Ask for the model reference, supply voltage and torque at your working speed. Confirm the test duration and temperature rise for the intended duty.',
        'Check the complete machine', 'Include the cutting head inertia, shaft dimensions and stopping requirement. Verify stopping time with the drive and cutting head fitted.') + '''
    <div class="buyer-links"><a href="/rfq/?topic=agriculture&amp;product=1%20kW%20grass%20cutter%20motor">Request a motor drawing</a>
    <a href="/ProductCatagory/Agriculture/index.html">Agricultural equipment</a></div>'''


def fibre_index(items):
    rows = ''
    for slug, data in FIBRE.items():
        item = items[slug]
        photo = quote(data['images'][0])
        rows += f'''<a href="{OPTICS}{slug}.html"><img loading="lazy" src="/images/{photo}" alt="">
        <div><h3>{esc(item['name'])}</h3><p>{esc(item['summary'])}</p></div></a>'''
    return f'''<section class="optical-range"><h2>Optical components</h2><div class="tiles">{rows}</div></section>
    <section class="section" id="closures"><h2>Compare joint closures</h2>''' + matrix('Cable layout and site conditions', [
        ('Selection detail', 'Dome closure', 'JC-96F flat closure'),
        ('Splice layout', 'Up to 96 cores in four 24F trays', 'Reversible trays. Confirm the loaded tray count.'),
        ('Cable entry', '6 × Ø18 mm and 2 × Ø12 mm spare', '1 elliptical and 8 circular ports'),
        ('Operating temperature', '−40°C to +65°C', '−25°C to +65°C'),
        ('Kit to confirm', 'Entry seals, trays and mounting hardware', 'Grounding device, pressure valve and fixings')
    ]) + '''<div class="buyer-links"><a href="/rfq/?topic=products&amp;product=FTTH%20optical%20components">Request an optical component quote</a>
    <a href="/company/public-sector/">Utility procurement</a></div></section>'''


def application(slug):
    if slug in ('dome-splice-closure', 'joint-closure-jc-96f-flat'):
        if slug == 'dome-splice-closure':
            text = 'Check the mechanical seal and cable outside diameters against the port drawing. Specify pole, wall, aerial or underground mounting and the number of splices at installation and after expansion.'
        else:
            text = 'Confirm the tray count and installed splice capacity on the drawing. For the optional grounding device or pressure valve, ask which fittings are included. The listed insulation resistance is ≥ 2 × 10⁴ MΩ at 500 V DC, with a withstand test of ≥ 15,000 V DC for one minute.'
        return pair('Cable and splice plan', text, 'Drawing and kit', f'Ask for the dimensioned enclosure drawing, seal sizes, tray layout and a list of mounting parts for each site. <a href="{OPTICS}telecom.html#closures">Compare dome and flat closures</a>.')
    if slug == 'fiber-access-terminal':
        return matrix('Terminal selection', [
            ('Option', 'Fibre count', 'Confirm on the order'),
            ('FAT 16F', '16 fibres', 'Adapter count, splitter and drop ports'),
            ('FAT 24F', '24 fibres', 'Splice allocation, adapters and drop ports')
        ]) + pair('Fibre count and outlets', 'The family layout shows three inlets, 16 outlets and a maximum split of 1:16. Confirm the port map and connector polish for each variant. Fibre capacity alone does not specify the number of drops.',
                  'Installation kit', 'Specify quantities by variant and mounting method. Check the pole kit, wall fixings, pigtails, ties, tape, protection tube and heat shrink sleeves against the packing list. Confirm the dimensions below on the selected drawing.')
    if slug == 'fiber-management-system':
        return matrix('Space in the rack', [
            ('Variant', 'Published format', 'Installation check'),
            ('24F', '1U', '430 × 250 footprint'), ('48F', '2U', '430 × 250 footprint'),
            ('96F', '3U', '430 × 250 footprint'), ('144F', 'Request drawing', 'Confirm height and depth')
        ]) + pair('Rack drawing', 'Provide the rail spacing, working depth and cable entry direction. Confirm mounting dimensions and units against the variant drawing.',
                  'Supplied parts', 'For each rack, specify tray count, adapters, pigtails, cable entry seals, earthing parts and hardware. Allow room for routing and the minimum bend radius.')
    if slug == 'fiber-patch-cords-pigtails':
        return pair('Build an order line', 'State single-mode or multimode grade, simplex or duplex, connectors and polish, length in metres, cable diameter and PVC or LSZH jacket. Connector families include SC, FC, ST, LC and MTRJ.',
                    'Example request', 'Duplex OM2 patch cord, LC to LC, 3 m, LSZH. Confirm the polish, test wavelength and insertion and return loss records per assembly. For pigtails, specify the free end and strip length.') + '''
        <p>Patch cord code format <code>MW-PC-AAA-S/D-BBBCCC-LM-LSZH/PVC</code>. Confirm the fibre grade (AAA), cable type (S/D), end codes (BBB and CCC), length (LM) and jacket before placing an order.</p>'''
    assert slug == 'plc'
    return matrix('Package selection', [
        ('Package', 'Installation detail to supply', 'Confirm before ordering'),
        ('Cassette', 'Chassis or tray drawing', 'Mounting pattern and port order'),
        ('ABS enclosure', 'Available enclosure space', 'Body dimensions and lead exits'),
        ('Steel tube', 'Splice tray and routing space', 'Tube size and fibre protection')
    ]) + pair('Specify the split', 'Choose one or two inputs and 2, 4, 8, 16, 32 or 64 outputs using the optical tables below. Indicate SC/APC, SC/UPC, LC or FC terminations as applicable.',
              'Confirm the assembly', 'Request a drawing and optical test limits for the exact package, split ratio, lead length and connector combination. Confirm the loss budget at your operating wavelength.')


def fibre_page(slug, item):
    data = FIBRE[slug]
    title = esc(item['name'])
    images = [f'/images/{quote(name)}' for name in data['images']]
    views = ''.join(f'<a href="{image}"><img loading="lazy" src="{image}" alt="Open product view {n}"></a>'
                    for n, image in enumerate(images[1:], 2))
    tables = ''.join(matrix(label, rows) for label, rows in data['tables'].items())
    enquiry = '/rfq/?topic=products&amp;product='+quote('FTTH / '+item['name'], safe='')
    return f'''<div class="wrap catalog" id="main-content"><div class="breadcrumbs"><a href="/">Home</a> /
    <a href="/products.html">Technical index</a> / <a href="{OPTICS}telecom.html">Fibre optics</a></div>
    <section class="feature lead"><div><div class="kicker">Telecom · FTTH</div><h1>{title}</h1>
    <p>{esc(item['summary'])}</p><div class="actions"><a class="btn" href="{enquiry}">Request a quote</a>
    <a class="btn text" href="#specifications">View specifications</a></div></div>
    <div class="optical-photo"><a href="{images[0]}"><img class="studio" id="mainImg" src="{images[0]}" alt="{title}"></a>{views}</div></section>
    <section id="specifications">{application(slug)}{tables}</section>
    <div class="buyer-links"><a href="{enquiry}">Discuss this configuration</a><a href="{OPTICS}telecom.html">All fibre products</a>
    <a href="mailto:marketing@mecwinindia.com?subject={quote(item['name'])}">Email the technical enquiry</a></div></div>'''


FACILITY_CHECKS = {
    'research-development': ('Correlate a prototype test', 'Record supply, shaft load, speed and ambient temperature for each run. Compare the measured temperature rise with the prediction and document any change to the design.',
                             '/resources/application-examples/#panel', 'See a published drawing review'),
    'actuator-manufacturing': ('Trace one assembly', 'Link the assembly serial number to the motor, transmission and feedback revisions. Agree on the test fixture and record travel, backlash and current against the drawing limits before acceptance.',
                               '/resources/engineering-records/', 'Plan the acceptance record'),
    'casting-foundry': ('Identify the casting source', 'Ask the supplier to name the pouring site, any partner operations and the inspection owner. Confirm tool size, alloy, maximum part envelope and the inspection report before authorising a die.',
                        '/company/oem-manufacturing/', 'Review the sourcing stages'),
    'electronics-assembly': ('From first board to production', 'For a prototype, agree who checks power rails and interfaces during bring-up. For repeat builds, freeze the bill of materials, firmware version and test fixture. Name the inspection owner and record results by serial number.',
                             '/services/pcb-build-test/', 'Plan PCB design and bring-up'),
}


def facility_check(key):
    if key not in FACILITY_CHECKS:
        return ''
    title, body, url, label = FACILITY_CHECKS[key]
    return f'''<section class="wrap record-plan"><div><h2>{title}</h2></div>
    <div><p>{body}</p><a href="{url}">{label}</a></div></section>'''


def monitoring(items, directory=False):
    groups = [
        ('Field equipment', ['Pump', 'Asset', 'Fault', 'Smart']),
        ('Reporting', ['Energy', 'Cloud']),
        ('Site systems', ['Lift', 'Substation']),
    ]
    by_name = {unquote(Path(item['url']).name).split()[0].split('-')[0]: item for item in items}
    # The original directory exposed filters as fragment targets.
    anchors = dict(Pump='pump-automation', Asset='asset-tracking', Fault='fault-detection',
                   Smart='smart-irrigation', Energy='energy-management', Cloud='cloud-monitoring',
                   Lift='lift-escalator', Substation='substation-monitoring', Lighting='lighting-control')
    assert len(items)==len(by_name) and by_name.keys() == anchors.keys()
    def anchor(key):
        row = by_name[key]
        attr = f' id="filter-{anchors[key]}"' if directory else ''
        return f'<a{attr} href="{urlsplit(row["url"]).path}">{esc(row["name"])}</a>'
    columns = ''.join(f'<div><h3>{name}</h3>{"".join(anchor(key) for key in keys)}</div>'
                      for name, keys in groups)
    if directory:
        return f'''<section id="range-products"><h2 id="filter-all">Application briefs</h2>
        <div class="equipment-index" id="product-grid">{columns}</div></section>
        <div class="buyer-links"><a href="/digital/iot/#demo">Try the monitoring example</a>
        <a href="/digital/scada/">SCADA integration</a>
        <a href="/company/public-sector/">Utility procurement</a>{anchor('Lighting')}</div>'''
    return f'''<section class="wrap section" id="applications"><h2>What do you need to monitor?</h2>
    <div class="equipment-index">{columns}</div>
    <div class="buyer-links"><a href="/resources/monitoring-pilot/">Plan a pilot</a>
    <a href="/About/Mecwin/Privacy/index.html">Nethra app policies</a></div></section>'''


def shift_report():
    return '''<section class="record-plan"><div><div class="kicker">Illustrative shift report</div>
    <h2>Compare energy per part</h2><p>Take readings at each shift boundary on the same meter. Compare equal shift lengths, part types and load conditions.</p></div>
    <div>''' + matrix('Energy use per accepted part', [
        ('Shift', 'Metered use', 'Parts', 'kWh per part'),
        ('Baseline', '480 kWh', '1,200', '0.40'),
        ('Shift B', '440 kWh', '1,000', '0.44')
    ]) + '''<p>The second shift used less total energy, but energy per part rose 10%. Check idle time and rejected parts before drawing a conclusion. These figures are illustrative.</p></div></section>'''


def truck_links(key, family_link):
    options = {
        'forklifts': ['Drive wheels', 'Steering motors'],
        'pallet-trucks': ['Drive wheels'],
        'stackers': ['Drive wheels', 'Actuators & other'],
        'reach-trucks': ['Steering wheels', 'Steering motors'],
    }
    names = options.get(key)
    if not names:
        return ''
    links = ''.join(family_link(name) for name in names)
    return f'''<section class="wrap section"><h2>Compare by function</h2><div class="buyer-links">{links}
    <a href="/equipment/hydraulic-pumps/">Hydraulic pump sizing</a>
    <a href="/industries/material-handling/#warehouse">Warehouse truck guide</a></div></section>'''


def warehouse(family_link):
    return f'''<section class="wrap section" id="warehouse"><h2>Warehouse truck selection</h2>
    <p>Start with the function and loading cycle. Check compatibility against the machine drawing before ordering.</p>
    <div class="markets-list"><div><h3>Forklift travel and steering</h3>
    <p>For a loaded ramp start, check wheel torque against the gradient and available traction. Size steering separately at low travel speed.</p>
    {family_link('Steering motors')}</div>
    <div><h3>Pallet truck drive wheel</h3><p>Compare the 180 mm and 195 mm brushed wheel layouts against floor clearance, tiller space and the axle load.</p>
    {family_link('Drive wheels')}</div>
    <div><h3>Stacker lift cycle</h3><p>Record lifts per hour at each height, lowering time and rest periods. Use the pump pressure and flow to specify shaft duty.</p>
    <a href="/equipment/hydraulic-pumps/">Check pump drive requirements</a></div>
    <div><h3>Reach truck positioning</h3><p>Check steering clearance at full lock. Record when travel, mast lift and reach overlap on the shared supply.</p>
    {family_link('Steering wheels')}</div></div></section>'''


def add_schema(graph, key, path, photo, base, catalog):
    """Retain canonical item IDs and app issue dates when replacing old templates."""
    from datetime import datetime

    org, _, page = graph[:3]
    company = {'@id': org['@id']}
    url = page['url']
    crumbs = [('Home', base+'/')]
    if key in ('optical-component', 'cutter'):
        item = next(row for row in catalog if row['url']==url)
        product = {'@type':'Product', '@id':url+'#product', 'name':item['name'],
                   'description':item['summary'], 'url':url, 'category':item['category'],
                   'image':[photo], 'brand':{'@type':'Brand','name':'Mecwin'}, 'manufacturer':company}
        if key == 'cutter':
            crumbs.append(('Agriculture',base+'/industries/agriculture/'))
            product['additionalProperty'] = [
                {'@type':'PropertyValue', 'name':name, 'value':value} for name,value in CUTTER]
        else:
            crumbs.extend([('Technical index',base+'/products.html'),('Fibre optics',base+OPTICS+'telecom.html')])
        graph.append(product)
        page['mainEntity'] = {'@id':product['@id']}
    if key == 'app-policy':
        crumbs.append(('App privacy',base+APPS+'index.html'))
        issued = POLICIES[Path(path).name][1]
        page['mainEntity'] = {'@type':'Article', '@id':url+'#article','headline':page['name'],
                              'description':page['description'], 'publisher':company,'author':company,
                              'dateModified':datetime.strptime(issued,'%B %d, %Y').date().isoformat(),
                              'mainEntityOfPage':url}
    if key in ('optical-range', 'monitoring'):
        parent = OPTICS if key=='optical-range' else '/ProductCatagory/IoT/products/'
        items = [item for item in catalog if item['url'].startswith(base+parent) and item['url']!=url]
        page['@type'] = 'CollectionPage'
        page['mainEntity'] = {'@type':'ItemList','itemListElement':[
            {'@type':'ListItem','position':i,'name':item['name'],'url':item['url']}
            for i,item in enumerate(items,1)]}
    if len(crumbs)>1:
        crumbs.append((page['name'],url))
        graph.append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','name':title,'item':href,'position':i}
            for i,(title,href) in enumerate(crumbs,1)]})
