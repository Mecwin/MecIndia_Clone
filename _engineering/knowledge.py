"""Source-linked engineering examples and procurement guides. All routes work without scripts."""
from html import escape as esc
from typing import NamedTuple
from urllib.parse import quote

from documents import REGISTER


class Study(NamedTuple):
    title: str
    label: str
    image: str
    topic: str
    summary: str
    question: str
    headings: tuple
    rows: tuple
    finding: str
    verify: str
    source: str
    page: int
    reference: str
    more: tuple

    @property
    def pdf(self):
        return '/' + quote(self.source) + '#page=' + str(self.page)


STUDIES = {
    'uav-propeller-load': Study(
        'Propeller load on the P60 UAV motor', 'UAVs · Test data', 'markets/scene-1', 'drone-motors',
        'At 48 V and 50% throttle, the P60 Pin KV170 draws 5.4 A with the 20 × 6 propeller and 6.6 A with the 22 × 6.6. What does the extra current buy?',
        'An agricultural drone carries its heaviest load at take-off. To compare two propellers, start with the same motor and supply, then look at thrust and current together.',
        ('Propeller', '20 × 6 CF', '22 × 6.6 CF'),
        (('Thrust', '2,116 gf', '2,801 gf'), ('Current', '5.4 A', '6.6 A'), ('Input power', '259.2 W', '316.8 W'),
         ('Speed', '4,152 rpm', '3,703 rpm'), ('Thrust per watt', '8.16 gf/W', '8.84 gf/W')),
        'The larger propeller produces 685 gf more static thrust while drawing 1.2 A more per motor. Both readings are at the same throttle setting. In flight, the controller adjusts throttle to hold the aircraft at the required thrust.',
        'Compare both options again at the same required thrust. Check tip clearance, voltage under load, controller current and motor temperature over the intended flight. A static reading alone cannot predict flight time.',
        'Documents/P60 Pin Agricultural UAV Motor.pdf', 3, 'P60 Pin · KV170 load table, page 3',
        ('bldc', 'testing-validation', 'drones-uavs')),
    'pump-motor-speed': Study(
        'Choosing a replacement pump motor', 'Process pumps · Calculation', 'pump', 'industrial-motors',
        'Two 50 Hz frame 63 motors deliver 0.18 kW. At their listed speeds, one supplies about 0.60 N·m and the other 1.23 N·m.',
        'The pump nameplate is worn. The maintenance record still gives the motor output and frame. Can purchasing use those two details to order a replacement?',
        ('Motor', 'T3A631-2', 'T3A632-4'),
        (('Poles', '2', '4'), ('Shaft power', '0.18 kW', '0.18 kW'), ('Speed', '2,850 rpm', '1,400 rpm'),
         ('Calculated torque', '0.60 N·m', '1.23 N·m')),
        'Multiply mechanical output in kW by 9,549.3 and divide by shaft speed in rpm. The four-pole motor delivers about twice the running torque, but a directly coupled impeller would turn at less than half the speed.',
        'Recover the pump curve and the required flow and head. Verify operating speed, starting torque, flange, shaft and supply before selecting a replacement. Check the load again if a drive changes the running speed.',
        'Documents/Mecwin Induction Motors for Process Industry.pdf', 2, 'Process pump catalogue · Pages 2–3',
        ('ac-induction', 'motor-selection', 'process-chemical')),
    'pump-control-panel': Study(
        'A 300 hp pump control panel', 'Refinery · Project drawing', 'markets/scene-3', 'control-panel-wiring',
        'The outline for a refinery pump shows a 2,000 mm cabinet height. The front elevation adds another 200 mm for the canopy. Both matter when planning access.',
        'Can the panel reach its final position, and can an installer bring cables in from below? The elevation, bottom view and internal layout each answer a different part of the question.',
        ('Drawing', 'Detail shown', 'Site check'),
        (('Front view', '2,200 mm overall height', 'Route clearance'), ('Plan', '2,000 × 800 mm', 'Floor space'),
         ('Bottom view', 'Removable gland plate', 'Entry below'), ('Internal layout', 'Component positions', 'Service access')),
        'Page 2 marks the cabinet dimensions as tentative. Leave the foundation openings uncommitted until the panel builder confirms the outline, base and cable entry positions on a released drawing.',
        'Review the component layout on page 3 against door swing and maintenance space. Compare pages 4–5 with the site supply and agree who terminates each cable. The drawings document the design scope only. Request separate evidence for site acceptance.',
        'Documents/agriculture/Download 300hp controller details.pdf', 2, '300 hp pump panel · Pages 2–5',
        ('engineering-records', 'oem-manufacturing', 'oil-gas')),
    'drive-wheel-speed': Study(
        'From pallet truck speed to wheel rpm', 'Material handling · Calculation', 'lift', 'material-handling',
        'A truck travelling at 1.5 m/s needs about 159 rpm at a 180 mm wheel. The motor in the catalogue runs at 3,000 rpm. The gearbox connects those two speeds.',
        'Take the 24 V DC, 550 W drive on page 4 of the selection guide. For this example, assume the nominal diameter equals the rolling diameter and the tyre rolls without slipping.',
        ('Quantity', 'Value', 'Basis'),
        (('Wheel diameter', '180 mm', 'Catalogue'), ('Travel speed', '1.5 m/s', 'Example target'),
         ('Wheel speed', '159 rpm', 'Calculated'), ('Speed ratio', '18.85 to 1', 'Calculated')),
        'One revolution covers π × 0.18 m. Divide 90 metres per minute by that distance to get wheel rpm. Dividing the listed motor speed by the unrounded wheel speed gives the target reduction. The actual gearbox ratio needs confirmation.',
        'Check the loaded rolling radius and motor speed at the design load. Confirm the steepest ramp, restart torque, braking, floor grip and duty cycle. Ask for the assembled drive curve for MT100D550-24A1-30S / MTH180-25-001.',
        'industries/material-handling/Mecwin-Material-Handling.pdf', 4, 'Material handling selection guide · Page 4',
        ('motor-selection', 'geared-motors', 'engineering-records')),
    'instrument-cable': Study(
        'Checking a shielded instrument cable', 'Vehicle wiring · Reference build', 'markets/scene-2', 'wiring-harnesses',
        'The MWH-PC-2601 ammeter patch cable connects a vehicle meter to its shunt. The inspection plan has to cover the signal pair and the shield separately.',
        'A meter lead can pass a point-to-point check while the shield connection remains open. The reference build shows a screened twisted pair and a 360° termination in the backshell.',
        ('Feature', 'Reference build', 'Inspection'),
        (('Length', '3,000 mm overall', 'Drawing tolerance'), ('Ends', 'Ammeter / shunt', 'Marker and pin map'),
         ('Conductors', 'Twisted pair', 'Continuity and insulation'), ('Shield', 'Copper braid', 'Bond check')),
        'The catalogue identifies four checks for this build. A pin map identifies crossed connections, continuity checks the intended paths, insulation resistance checks isolation and the shield test checks the bond.',
        'Confirm the current drawing revision, connector orientation, test points and limits. Ask for results linked to the assembly identifier. The catalogue describes a reference build and gives no measured acceptance values.',
        'Documents/mecwin wiring harness Catalogue.pdf', 6, 'Wiring harness catalogue · Reference build 01, page 6',
        ('harness-manufacturing', 'engineering-records', 'off-highway')),
    'frameless-motor-fit': Study(
        'Will a frameless motor fit the joint?', 'Motion control · Design review', 'robotics', 'frameless-motors',
        'A 70 mm stator and a 60 mm core describe only part of a joint. Leave room for winding ends, the bearing arrangement and a route for heat to reach the housing.',
        'A designer has 100 mm of axial space and is considering two direct-drive motors. The stator diameter fits the proposed housing in both cases. Which design should go to a detailed review?',
        ('Motor', '3 N·m', '15 N·m'),
        (('Supply', '100 V DC', '270 V DC'), ('Stator diameter', '70 mm', '100 mm'), ('Core length', '60 mm', '110 mm'),
         ('Peak for 4 s', '4 N·m', '20 N·m')),
        'The 110 mm core alone exceeds the example depth by 10 mm. The shorter core leaves 40 mm before allowing for other parts. It remains a candidate only if the torque and supply requirements also match.',
        'Request the current interface drawing. Mark the winding overhang, shaft supports, encoder, cable exit and heat path on one section view. Validate the holding torque and repeated peaks with the intended controller and cooling.',
        'Documents/3Nm & 15Nm FRAMLESS BLDC MOTOR- REV - 001 1.pdf', 2, 'Frameless BLDC motors · Pages 2 and 4',
        ('mechanical-design', 'testing-validation', 'aerospace-space-defence')),
}

# A direct reading path from each sector, technology and relevant product.
RELATED = {
    'uav-propeller-load': 'drones-uavs drone-motors heavy-lift-drone-motors agriculture',
    'pump-motor-speed': 'process-chemical industrial-motors ac-induction',
    'pump-control-panel': 'oil-gas control-panel-wiring',
    'drive-wheel-speed': 'material-handling geared-motors',
    'instrument-cable': 'defence off-highway wiring-harnesses defence-wiring-harnesses',
    'frameless-motor-fit': 'industrial aerospace-space-defence frameless-motors bldc',
}
READING = {key:slug for slug, keys in RELATED.items() for key in keys.split()}


def study_list(picture, arrow):
    items = ''
    for key, study in STUDIES.items():
        # Retain existing bookmarks to the process example and panel drawings.
        anchor = {'pump-motor-speed':'pump', 'pump-control-panel':'panel'}.get(key, key)
        items += f'''<article id="{anchor}">
        <a href="/resources/{key}/">{picture(study.image)}
        <span class="guide-label">{esc(study.label)}</span><h3>{esc(study.title)} {arrow}</h3></a>
        <p>{esc(study.summary)}</p><a class="study-source" href="{study.pdf}">{esc(study.reference)} · PDF</a>
        </article>'''
    return f'''<section class="wrap guide-block" id="examples"><h2>Engineering decisions in practice</h2>
    <div class="study-list">{items}</div></section>'''


def study_body(key, link, button, request):
    s = STUDIES[key]
    cols = ''.join(f'<th scope="col">{esc(name)}</th>' for name in s.headings)
    rows = ''.join(f'<tr><th scope="row">{esc(label)}</th><td>{esc(a)}</td><td>{esc(b)}</td></tr>'
                   for label, a, b in s.rows)
    return f'''<article class="wrap study-report" id="review">
    <div><div class="kicker">The brief</div><h2>What needs to be decided?</h2><p>{esc(s.question)}</p>
    <a href="{s.pdf}">{esc(s.reference)} · PDF</a></div>
    <table><caption>{esc(s.label)}</caption><thead><tr>{cols}</tr></thead><tbody>{rows}</tbody></table>
    <div><h2>What the figures tell us</h2><p>{esc(s.finding)}</p></div>
    <div><h2>Before you specify</h2><p>{esc(s.verify)}</p>
    {button(request(s.topic, s.title),'Discuss this application')}</div></article>
    <nav class="wrap buyer-links" aria-label="Further reading">{link(s.topic)}
    {''.join(link(k) for k in s.more)}{link('application-examples','All examples')}</nav>'''


class Market(NamedTuple):
    region: str
    title: str
    image: str
    summary: str
    sections: tuple
    sample: str
    contact: str
    phone: str


MARKETS = {
    'us-motor-sourcing': Market(
        'United States', 'Sourcing a motor for US equipment', 'works/turning',
        'Replacing a 60 Hz motor starts with the nameplate and the driven shaft. Send Mecwin the frame drawing, rated horsepower, loaded speed and delivery ZIP code.',
        (('What changes at 60 Hz?', 'A four-pole field rotates at 1,800 rpm on 60 Hz and 1,500 rpm on 50 Hz. An induction rotor runs slower under load. Ask for the actual rated speed and voltage at the intended frequency before comparing pump or fan duty.'),
         ('How much torque is required?', 'A 5 hp mechanical output at 1,750 rpm requires about 15.0 lb·ft or 20.3 N·m of running torque. Record the loaded start separately. Include the driven inertia, acceleration time and starts per hour.'),
         ('Will the mounting match?', 'Give the NEMA frame where applicable. Compare shaft projection, key, pilot, bolt pattern and conduit box orientation against the machine drawing. Mark inch dimensions and tolerances explicitly.'),
         ('What should the quote include?', 'Specify the installation location, end use and any required listing or energy-efficiency evidence. Ask which documents cover the exact variant, who supplies them and whether extra testing affects cost or lead time.')),
        'We need a replacement for a 5 hp conveyor motor at 1,750 rpm, 460 V, three-phase, 60 Hz. Please check the existing frame and quote one sample with a dimensional report, delivered to Houston, TX 77002.',
        'Houston · US representative', '+1 281 459 0111'),
    'uk-drive-retrofit': Market(
        'United Kingdom', 'Specifying a UK drive retrofit', 'testbench',
        'For a UK production line retrofit, give Mecwin the output shaft duty, existing drive settings, available shutdown window and site postcode.',
        (('Which speed belongs on the enquiry?', 'Record the speed at the machine as well as the motor. A motor running at 1,450 rpm through a 20 to 1 reduction gives 72.5 rpm at the output. Include gearbox efficiency and service factor for a torque review.'),
         ('Can the existing inverter stay?', 'Share the drive model, supply, programmed current limit, feedback and braking arrangement. If the machine spends time at low speed, explain how the motor is cooled during those periods.'),
         ('What needs checking before shutdown?', 'Ask for a dimensioned outline. Compare shaft height, flange, key, terminal box and guard clearance with the installed unit. Agree who will check alignment, rotation and restart under load.'),
         ('Which records must travel with the unit?', 'Identify the destination in Great Britain or Northern Ireland, the role of the motor in the machine and the documentation your compliance team requires. Confirm marking, declarations, test records and delivery responsibilities for this order.')),
        'We are replacing a geared drive on a 400 V, 50 Hz line in Rugby. The output needs to run at 72.5 rpm. Please review inverter compatibility and quote a trial unit with an outline drawing before the shutdown.',
        'Rugby · Engineering and sales', '+44 7404 031886'),
    'eu-oem-qualification': Market(
        'European Union', 'Qualifying a motor for EU machinery', 'plant',
        'An EU equipment builder needs an agreed motor variant, a defined test duty and documents that match the destination. Start with the machine interface and country of installation.',
        (('What defines the variant?', 'Record voltage, frequency, IEC frame where relevant, mounting, enclosure, cooling and duty. Identify options such as a brake, encoder or thermal protection. Request a drawing revision that covers the complete configuration.'),
         ('Which evidence applies?', 'Ask your compliance team to identify applicable efficiency, ecodesign and conformity requirements for the motor, drive and finished machine. Request the supporting documents and their model scope from the supplier before approval.'),
         ('How will the sample be released?', 'For a pump, agree flow and head at the system level. Specify shaft speed, torque, input power and temperature limits for the motor test. Review sample results and open deviations before authorising a pilot lot.'),
         ('What goes on the purchase order?', 'Name the receiving country and delivery point, importer responsibilities, document language, packaging and part marking. Define how batch identifiers connect to reports and how future component changes will be approved.')),
        'Our pump assembly line in Rotterdam needs a 50 Hz motor. Please confirm the IEC mounting interface and applicable efficiency evidence, then quote two samples and a pilot lot separately with delivery terms.',
        'Rugby · UK and Europe enquiries', '+44 7404 031886'),
}

SUPPLIER = 'supplier-qualification'
GUIDES = {key:(s.title, s.summary, s.image, s.topic) for key,s in STUDIES.items()}
GUIDES.update({key:(m.title, m.summary, m.image, 'international') for key,m in MARKETS.items()})
GUIDES[SUPPLIER] = ('Supplier qualification checklist',
    'Plan a Mecwin supplier review from the first drawing request to sample acceptance and repeat orders. Select the evidence you need and save a checklist for your team.',
    'works/engineering', 'oem-manufacturing')


def market_links(link):
    return '<nav class="wrap buyer-links" aria-label="Destination guides"><strong>Sourcing guides</strong>' + ''.join(
        link(k, m.region) for k,m in MARKETS.items()) + link(SUPPLIER) + '</nav>'


def market_body(key, link, button, request):
    m = MARKETS[key]
    items = ''.join(f'<div><h2>{esc(title)}</h2><p>{esc(body)}</p></div>' for title,body in m.sections)
    return f'''<div class="wrap study-report" id="review">{items}</div>
    <section class="wrap example"><div><div class="kicker">Example enquiry</div><h2>{m.contact}</h2>
    <p><a href="tel:{m.phone.replace(' ','')}">{m.phone}</a></p>
    {button(request('international', m.title),'Prepare a sourcing enquiry')}</div>
    <blockquote>{esc(m.sample)}</blockquote></section>
    <nav class="wrap buyer-links" aria-label="Project planning">{link('international','All destinations')}
    {link(SUPPLIER)}{link('motor-selection','Shaft torque calculator')}{link('engineering-records')}</nav>'''


REVIEW = (
    ('Site and scope', 'Confirm the legal entity, operating site, applicable processes, subcontracted work and the scope and validity of each required certificate.', 'quality', '#certifications'),
    ('Drawing and CAD', 'State the part, issue, units, geometry format and mating interfaces. Agree a secure transfer method and document ownership before exchanging files.', 'engineering-records', '#drawings'),
    ('Capacity and tooling', 'Separate prototype, pilot and annual quantities. Review tooling ownership, lead times, bottlenecks and change approval.', 'capabilities', '#workshop'),
    ('Performance tests', 'Set load points, cooling, test duration, measurement tolerances, calibration records and witness requirements.', 'engineering-records', '#motor'),
    ('Wiring inspection', 'Identify controlled connectors, approved substitutes, pin maps, electrical limits and the required fixture records.', 'engineering-records', '#harness'),
    ('First article and delivery', 'Agree traceability, deviation closure, sample approval authority, batch documentation, packing and the named place of delivery.', 'international', '#destinations'),
)


def supplier_body(paths, button, request):
    rows = ''
    for title, copy, key, fragment in REVIEW:
        rows += f'''<li><label><input type="checkbox" checked><span><strong>{title}</strong>
        <span>{copy}</span></span></label><a href="{paths[key]+fragment}">Review {title[0].lower()+title[1:]}</a></li>'''
    return f'''<section class="wrap qualification" id="review">
    <div><div class="kicker">Purchasing worksheet</div><h2>What will your team review?</h2>
    <p>Keep the items that apply to this order. Add the responsible reviewer, due date and decision to your saved copy.</p>
    <div class="save-plan" hidden><button type="button" class="btn">Save checklist (.txt)</button>
    <p role="status"></p></div>
    <p>Selections stay on this page. Agree document availability with Mecwin before placing the order.</p></div>
    <ul>{rows}</ul></section>
    <nav class="wrap buyer-links" aria-label="Qualification documents"><a href="/resources/engineering-records/#drawings">Drawing library</a>
    <a href="/company/quality/#documents">Request quality records</a>
    {button(request('oem-manufacturing','Supplier qualification review'),'Discuss qualification','text')}</nav>'''


def drawings(button, request, models):
    files = ''
    for key, page, label in (('frameless-motor-fit',2,'Frameless motor · Stator and rotor'),
                             ('uav-propeller-load',2,'P60 Pin · Motor outline'),
                             ('pump-control-panel',2,'300 hp panel · Layout and circuits'),
                             ('instrument-cable',6,'Instrument cable · Reference build')):
        s = STUDIES[key]
        record = REGISTER[s.source]
        reference = record['reference'] or 'Issue to confirm'
        files += f'''<li><a href="/{quote(s.source)}#page={page}">{label}</a>
        <span>PDF · Page {page} of {record['pages']} · {esc(reference)}</span>
        <a href="/resources/{key}/">Read the example</a></li>'''
    choices = ''.join(f'<p hidden data-drawing-for="{esc(m["model"])}">Selected motor · '
                      '<a href="/resources/engineering-records/#drawings">Clear selection</a><br>'
                      f'<strong>{esc(m["model"])} · {m["torque"]}&nbsp;N·m</strong></p>'
                      for m in models)
    return f'''<section class="wrap drawing-shelf" id="drawings">
    <div><div class="kicker">Document library</div><h2>Drawings and CAD requests</h2>
    <p>Use these catalogue references for initial review. Ask for an approved interface drawing or CAD file for the exact model and revision before cutting metal.</p>
    <p>Include the model, file format and mating dimensions. Arrange an NDA and secure transfer before sharing controlled information.</p>
    {choices}{button(request('engineering-records','Interface drawing or CAD file'),'Request a drawing or CAD file')}</div>
    <ul>{files}</ul></section>'''


def hub(paths, link, button, picture, cover, library, arrow):
    visual = picture('works/turning', eager=True)
    actions = button('#catalogues','Find a PDF') + button('/resources/motor-selection/#torque','Calculate torque','text')
    head = cover('resources',link('home')+' / Engineering resources','Technical resources',
                 'Engineering knowledge centre','Compare designs, check a calculation or prepare the documents for supplier approval.',actions,visual,'scene')
    groups = (
        ('Specify a motor', [('motor-selection','Motor selection guide'), ('technologies','Compare technologies'),
                             ('frameless-motors','Explore a motor in 3D','#model-3d')]),
        ('Review an application', [('application-examples','All engineering examples'), ('monitoring-pilot','Pump monitoring pilot'),
                                   ('oem-manufacturing','From brief to production','#journey')]),
        ('Qualify a supplier', [(SUPPLIER,'Supplier checklist'), ('engineering-records','Drawings and CAD requests','#drawings'),
                                ('engineering-records','Test and inspection plans')]))
    columns = ''
    for heading, items in groups:
        links = ''.join(f'<a href="{paths[key]}{"".join(fragment)}">{label}{arrow}</a>'
                        for key,label,*fragment in items)
        columns += f'<div><h2>{heading}</h2>{links}</div>'
    return head + f'''<nav class="wrap guide-shelf" aria-label="Engineering guides">{columns}</nav>
    {market_links(link)}
    <div class="wrap">{library()}</div>'''


def guide(key, paths, link, button, picture, cover, request):
    title, summary, image, topic = GUIDES[key]
    crumbs = link('home')+' / '+link('resources')
    label = 'Supplier review'
    action = 'Build your checklist'
    secondary = button(paths['engineering-records']+'#drawings','Drawing library','text')
    if key in STUDIES:
        s = STUDIES[key]
        crumbs += ' / '+link('application-examples')
        label, action = s.label, 'Read the example'
        extra = {'frameless-motor-fit':('/products/frameless-motors/#model-3d','Explore in 3D'),
                 'pump-motor-speed':('/resources/motor-selection/#torque','Calculate torque')}
        secondary = button(*extra.get(key,(s.pdf,'Source PDF')),'text')
        body = study_body(key,link,button,request)
    elif key in MARKETS:
        label, action = MARKETS[key].region+' · OEM sourcing', 'Review the requirements'
        secondary = button(request(topic,title),'Prepare an enquiry','text')
        body = market_body(key,link,button,request)
    else:
        body = supplier_body(paths,button,request)
    head = cover(key,crumbs,label,title,summary,button('#review',action)+secondary,
                 picture(image,eager=True),'scene' if key in STUDIES else 'workshop')
    return head+body


def article(key, base, author):
    title, summary, image, _ = GUIDES[key]
    result = {'@type':'TechArticle', 'headline':title, 'description':summary, 'author':{'@id':author},
              'url':base+'/resources/'+key+'/', 'image':base+'/assets/'+image+'.webp', 'inLanguage':'en'}
    if key in STUDIES:
        s = STUDIES[key]
        result['citation'] = {'@type':'DigitalDocument','name':s.reference,'url':base+s.pdf,'encodingFormat':'application/pdf'}
        result['articleBody'] = ' '.join([s.question, s.finding, s.verify])
    if key in MARKETS:
        result['spatialCoverage'] = {'@type':'Place','name':MARKETS[key].region}
    return result


STAGES = (
    ('Brief', 'What happens when the line stops?', '/images/Our%20People.webp', 'Component review',
     'A conveyor can stop fully loaded. On the first call, describe the hardest restart as well as normal running speed. Include the available power, space and annual quantities.',
     'A load cycle with the duration of each start, run and stop.', '/resources/motor-selection/', 'Plan the motor duty'),
    ('Design', 'Give the heat a way out', '/assets/works/engineering.webp', 'Motor engineering',
     'Agree on the motor and controller together. Mark the winding space, cooling path and mounting faces on a section drawing. Identify the dimensions that must stay fixed.',
     'A design revision, interface drawing and prototype test limits.', '/services/electrical-design/', 'Review the motor design'),
    ('Prototype', 'Check the fit before the first run', '/assets/works/turning.webp', 'CNC turning',
     'Inspect the shaft and bearing seats against the released dimensions. Check the winding connections, cable route and clearance in the assembled machine.',
     'A sample identifier linked to dimensional checks and deviations.', '/services/prototyping/', 'Plan a prototype'),
    ('Validation', 'Repeat the restart while warm', '/assets/testbench.webp', 'Motor test equipment',
     'Recreate the agreed duty on the test rig. Compare starting current, shaft torque, speed and temperature with the limits. Investigate any mismatch before approving the design.',
     'A test report with load points, actual readings and the release decision.', '/resources/engineering-records/#motor', 'Open the test plan'),
    ('Production', 'Keep the next batch consistent', '/assets/plant.webp', 'Manufacturing floor',
     'Use a pilot batch to check the build sequence, inspection points and tooling. Agree on approved alternatives, packaging and how future changes will be communicated.',
     'A signed sample reference, production revision and shipment checklist.', '/resources/supplier-qualification/', 'Prepare supplier approval'),
)


def journey():
    links, panels = '', ''
    for i,(label,title,image,caption,body,output,url,more) in enumerate(STAGES,1):
        links += f'<a href="#stage-{i}"><span>0{i}</span> {label}</a>'
        panels += f'''<article id="stage-{i}"><figure><img loading="lazy" src="{image}" alt="">
        <figcaption>{caption} · Bengaluru</figcaption></figure>
        <div><span class="guide-label">0{i} / 05 · {label}</span><h3>{title}</h3><p>{body}</p>
        <p><strong>Record to agree</strong> {output}</p><a href="{url}">{more}</a></div></article>'''
    return f'''<section id="journey" class="build-journey"><div class="wrap">
    <div class="kicker">Custom motor development</div><h2>From a loaded conveyor to a production motor</h2>
    <p>Follow an example project through five decisions at Mecwin.</p>
    <nav aria-label="Development stages">{links}</nav>{panels}
    <div class="actions"><a href="/company/capabilities/#tour">Watch the factory photo tour</a>
    <button type="button" class="btn" hidden>Next stage</button></div></div></section>'''


def locations():
    # Approximate equirectangular positions. Mark existing contacts only.
    contacts = (
        ('houston','Houston','US representative','+1 281 459 0111',24,36),
        ('rugby','Rugby','UK sales and engineering · Europe enquiries','+44 7404 031886',49.6,20),
        ('bengaluru','Bengaluru','Headquarters · India and global enquiries','+91 63645 92495',71.6,48),
    )
    markers, rows = '', ''
    for key, city, role, phone, x, y in contacts:
        markers += f'<a href="#{key}" style="left:{x}%;top:{y}%"><span>{city}</span></a>'
        rows += f'''<div id="{key}" tabindex="-1"><h3>{city}</h3><p>{role}</p>
        <a href="tel:{phone.replace(' ','')}">{phone}</a></div>'''
    return f'''<section class="wrap world-contacts" id="locations"><div>
    <div class="kicker">Regional contacts</div><h2>Where to start</h2>
    <p>Choose a location to find the team for your project.</p></div>
    <nav aria-label="Select a regional contact">{markers}</nav><div class="contact-rows">{rows}</div></section>'''
