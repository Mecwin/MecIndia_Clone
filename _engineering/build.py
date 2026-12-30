"""Compile the public pages using Python 3.10+ and no external dependencies."""
import json
import os
import re
import xml.etree.ElementTree as ET
from html import escape as esc
from pathlib import Path
from urllib.parse import quote, unquote

SRC = Path(__file__).resolve().parent
os.chdir(SRC.parent)
BASE = 'https://mecwinindia.com'
EMAIL = 'marketing@mecwinindia.com'
NAME = 'Mecwin Technologies India Pvt. Ltd.'
ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'
sections = {
    'industries':'Industries', 'products':'Products', 'technologies':'Motor Technologies',
    'services':'Engineering Services', 'digital':'Software, AI & IT Solutions', 'company':'Company',
    'equipment':'Material Handling Applications', 'resources':'Engineering Resources'
}
intro = {
    'industries':'Explore the operating conditions, equipment and documentation that shape each engineering programme.',
    'products':'Explore electric motors, drone motors, motorised actuators and wiring harnesses by application. Each division includes technical references and options for custom engineering.',
    'technologies':'Compare motor designs by duty cycle, space, supply voltage, speed and torque.',
    'services':'Bring a drawing for a machining quote, a duty cycle for motor design or a first prototype for testing. Mecwin supports individual engineering tasks and development through to production.',
    'digital':'Mecwin develops software, connects equipment and supplies IT infrastructure. Bring us a business workflow, a field installation or a server specification. We can deliver individual components or build and test the complete system.',
    'company':'Meet Mecwin and find engineering, manufacturing and sourcing contacts for your project.',
    'equipment':'Choose the machine or function to review drive sizing and prepare an application-specific enquiry.',
    'resources':'Search Mecwin catalogues and technical data by product or model. Browse manuals, warranty terms and engineering guides.'
}
groups = {g:[] for g in sections}
pages = {}
for line in (SRC/'pages.txt').read_text().splitlines():
    if not line or line.startswith('#'):
        continue
    if line.startswith('['):
        group = line[1:-1]
        continue
    key,title,img,summary,detail,inputs,related = line.split('|')
    assert key not in pages and Path('assets',img+'.webp').exists()
    groups[group].append(key)
    pages[key] = dict(group=group,title=title,img=img,description=summary,detail=detail,inputs=inputs,related=related.split())
technologies=json.loads((SRC/'technologies.json').read_text())
divisions={}
family={}
records={}
for row in (SRC/'divisions.txt').read_text().splitlines():
    if not row or row.startswith('#'):continue
    if row.startswith('['):
        parent=row[1:-1]
        divisions[parent]=[]
        continue
    k,title,photo,description,detail,inputs,related,items=row.split('|')
    assert k not in pages and Path(f'assets/ranges/{photo}.webp').exists(),k
    pages[k]=dict(group='products',title=title,img='ranges/'+photo,description=description,detail=detail,inputs=inputs,related=related.split())
    divisions[parent].append(k)
    family[k]=parent
    records[k]=items.split()
assert set(technologies)==set(groups['technologies'])
for k in technologies:
    pages[k]['img']='sections/'+k
    pages[k]['related']=technologies[k][-1]
paths = {k:f"/{v['group']}/{k}/" for k,v in pages.items()}
paths.update({g:f'/{g}/' for g in sections})
paths.update(home='/',rfq='/rfq/',privacy='/privacy/')
names = {k:v['title'] for k,v in pages.items()} | sections | dict(home='Home',rfq='Submit RFQ',privacy='Website privacy')
org = {'@type':'Organization','contactPoint':[
       {'@type':'ContactPoint','contactType':'Sales','areaServed':'GB','telephone':'+447404031886','email':'sales@mecwinindia.com'},
       {'@type':'ContactPoint','contactType':'US representative','areaServed':'US','telephone':'+12814590111','email':'info@indus-usa.com'},
       {'@type':'ContactPoint','contactType':'Customer service','telephone':'+919741229797'}],'@id':BASE+'/#company','name':NAME,'alternateName':'Mecwin',
       'url':BASE+'/', 'email':EMAIL,'telephone':'+916364592495','logo':BASE+'/images/logoC.png',
       'address':{'@type':'PostalAddress','addressLocality':'Bengaluru','addressCountry':'IN'}}
def link(k,label=None):
    return f'<a href="{paths[k]}">{esc(label or names[k])}</a>'
def btn(url,label,style=''):
    return f'<a class="btn {style}" href="{esc(url)}">{esc(label)} {ARROW}</a>'
def menu_group(group, title=None):
    links=''.join(link(key) for key in groups[group])
    return f'<div class="menu-group">{link(group,title)}{links}</div>'

# Original category pages hold the full product lists, figures and technical tables.
ranges={
    'aerospace-space-defence':('AerospaceDefence','Aerospace & defence'),
    'industrial':('IndustrialAutomation','Industrial motors'),
    'material-handling':('MaterialHandling','Material handling & off-highway'),
    'wiring-harnesses':('WiringHarness','Wiring harnesses'),
    'agriculture':('Agriculture','Agriculture & solar pumps'),
    'iot':('IoT','IoT & SCADA'),
    'ai-development':('AIML','AI & machine learning'),
}
original={key:f'/ProductCatagory/{folder}/index.html' for key,(folder,_) in ranges.items()}
def range_links():
    return ''.join(f'<a href="{original[k]}">{esc(label)}</a>' for k,(_,label) in ranges.items())
downloads_link='<a href="/resources/#catalogues">PDF catalogues</a>'
contact_links='<a href="/contact/company-contacts.html">Contact us</a><a href="/WorkWithUs/professional-opportunities.html">Work with us</a>'
shop='''<a href="https://www.mecwinstore.com/" class="shop"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M1 3h3l3 13h13l2-9H6M9 20a1 1 0 1 0 0 .1M19 20a1 1 0 1 0 0 .1"/></svg>Shop Here</a>'''
search_icon='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 6 6"/></svg>'
search_panel=f'''<dialog class="finder" id="finder" aria-labelledby="search-title">
  <div class="finder-heading"><h2 id="search-title">Search Mecwin</h2>
  <button class="dismiss" aria-label="Close search" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg></button></div>
  <form role="search" action="/products.html">{search_icon}
    <input autofocus type="search" placeholder="Product, service or model" aria-label="Search products, services and PDFs" maxlength="100" autocomplete="off">
  </form>
  <p role="status" class="match-count"></p>
  <div class="matches"></div>
  <div class="finder-links"><a href="/products.html">Product directory</a>{downloads_link}<a href="/contact/company-contacts.html">Contact us</a></div>
</dialog>'''
def divisions_html(menu=False):
    cards=''
    for k,items in divisions.items():
        title=esc(names[k])
        image=f'<img src="/assets/{pages[k]["img"]}.webp" alt="" loading="lazy" width="360" height="190">'
        if menu:
            cards+=f"""<div><a class="division-title" href="{paths[k]}">{image}<strong>{title}</strong></a>
            <button type="button" class="range-toggle" aria-label="{title} categories" aria-controls="nav-{k}"></button>
            <div class="range-contents" id="nav-{k}">{''.join(link(t) for t in items)}
            <a class="view-all" aria-label="View all {title}" href="{paths[k]}">View All {ARROW}</a></div></div>"""
        else:
            cards+=f"""<a href="{paths[k]}">{image}<h2>{title}</h2><span>Explore Products {ARROW}</span></a>"""
    return f'<div class="{"division-menu" if menu else "division-row"}">{cards}</div>'
def technology_grid():
    return '<div class="technology-grid">'+''.join(
        f"""<a href="{paths[k]}"><img src="/assets/sections/{k}.webp" width="174" height="126" loading="lazy" alt="">
        <span><strong>{tech[0]}</strong><small>{tech[1]}</small><span>Explore Technology {ARROW}</span></span></a>"""
        for k,tech in technologies.items())+'</div>'
def strip(question,action,key):
    return f'<div class="consult">{question} <a href="/rfq/?topic={key}">{action} {ARROW}</a></div>'
def dropdown(title,content,style='links',bottom=''):
    return f'<details><summary>{title}</summary><div class="mega {style}"><div class="mega-inner">{content}</div>{bottom}</div></details>'
product_menu=dropdown('Products',divisions_html(True),'ranges',strip('Looking for a customised engineering solution?','Discuss Your Requirements','products'))
tech_menu=dropdown('Technologies',technology_grid(),'tech',strip('Need help selecting the right motor technology?','Talk to Our Engineers','technologies'))
industries_menu=dropdown('Industries',menu_group('industries')+f"""<div class="menu-group">{link('equipment')}{''.join(link(t) for t in ['forklifts','pallet-trucks','agv','amr','lift-drives','conveyors'])}</div>""")
services_menu=dropdown('Engineering Services',menu_group('services')+menu_group('digital'))
company_menu=dropdown('Company',menu_group('company')+f"""<div class="menu-group">{link('resources')}{downloads_link}{link('motor-selection','Motor selection guide')}{link('monitoring-pilot')}<a href="/About/Mecwin/CsrActivities.html">Community</a><a href="/WorkWithUs/professional-opportunities.html">Careers</a>{shop}</div>""")
phone_icon='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3H4Q2 3 3 8q3 10 13 13 5 1 5-1v-4l-5-2-2 2Q10 14 8 10l2-2Z"/></svg>'
mail_icon='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="1"/><path d="m3 6 9 7 9-7"/></svg>'
header=f'''<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <div class="utility"><div>
    <a class="sales-line" href="tel:+916364592495">{phone_icon}+91 63645 92495</a>
    <a class="email-line" href="mailto:{EMAIL}">{mail_icon}{EMAIL}</a>
    <a class="pdf-link" href="/resources/#catalogues">PDF Catalogues</a>
    <a href="/products.html" class="find" aria-label="Search Mecwin" aria-haspopup="dialog">{search_icon}<span>Search</span></a>
    <a class="rfq" href="/rfq/">Submit RFQ {ARROW}</a>
  </div></div>
  <div class="mast-row">
    <a href="/" class="brand"><span><img class="logo" src="/images/logoC.png" width="150" height="60" alt="Mecwin"></span><small>Motors • Actuators • Wiring Harnesses</small></a>
    <button type="button" class="menu" aria-expanded="false" aria-controls="nav" aria-label="Toggle menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 5h20M2 12h20M2 19h20"/></svg></button>
    <nav aria-label="Main navigation" id="nav">
      {product_menu}
      {tech_menu}
      {industries_menu}
      {services_menu}
      <a href="/company/capabilities/">Capabilities</a>
      <a href="/company/quality/">Quality &amp; Certifications</a>
      {company_menu}
      <a href="/contact/company-contacts.html" class="contact-link">Contact Us</a>
      <div class="mobile-links">{downloads_link}{link('public-sector','PSU enquiries')}<a href="tel:+916364592495">Sales +91 63645 92495</a></div>
    </nav>
  </div>
  <noscript><div class="fallback-links">{link('products')}{link('technologies')}{link('services')}{link('digital')}{contact_links}</div></noscript>
</header>{search_panel}'''
footer=f'''<footer class="directory"><div class="wrap">
<div class="columns">
<div><strong>Corporate Office</strong><p>2/106, 3rd Floor, Kassia Udyog Bhawan, 17th Cross, Service Road, Vijayanagar, Magadi, Bengaluru 560040, India</p><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><strong>Manufacturing</strong><p>Mecwin Infinity Tech Park, #42/2, opposite Machohalli Lake, K.G. Lakkenahalli Road, Bengaluru North 560091, India</p><a href="/company/capabilities/">Facilities &amp; capabilities</a></div>
<div><strong>United Kingdom</strong><p>12 Amber Close, Rugby CV22 5GE, United Kingdom</p><a href="tel:+447404031886">+44 74040 31886</a><a href="mailto:sales@mecwinindia.com">sales@mecwinindia.com</a></div>
<div><strong>US Representative</strong><p>Indus USA Inc, 18510 Green Land Way, Ste E, Houston, TX 77084, USA</p><a href="tel:+12814590111">+1 281 459 0111</a><a href="mailto:info@indus-usa.com">info@indus-usa.com</a></div>
<div><strong>Sales &amp; Service</strong><a href="tel:+916364592495">Sales +91 6364592495</a><a href="tel:+919741229797">Service +91 9741229797</a><a href="https://wa.me/919606485937">WhatsApp</a>{link('rfq')}{link('public-sector','PSU enquiries')}</div></div>
<div class="foot-links">{link('industries')}{link('products')}{link('technologies')}{link('services')}{link('digital')}{link('resources')}<a href="/products.html">Product directory</a>{downloads_link}<a href="/About/Mecwin/Warranty.html">Warranty terms</a></div>
<div class="legal">© {NAME} <span>{link('privacy','Privacy')} · <a href="/About/Mecwin/Privacy/index.html">App privacy</a> · <a href="/privacy/#preferences">Cookie settings</a> · <a href="https://www.linkedin.com/company/102040230/">LinkedIn</a> · <a href="https://www.facebook.com/profile.php?id=61574735027705">Facebook</a> · <a href="/sitemap.xml">Sitemap</a></span></div></div></footer>'''
cutouts = 'steering automated actuator motors control harness drone pmsm flame cut motor solar pmdc bldc'.split()
def picture(img,alt='',eager=False):
    return f'<img class="{"studio" if img in cutouts else "photo"}" src="/assets/{img}.webp" alt="{esc(alt)}" loading="{"eager" if eager else "lazy"}" fetchpriority="{"high" if eager else "auto"}">'
def tiles(keys,images=False):
    items=''
    for k in keys:
        p=pages[k]
        media=picture(p['img']) if images else ''
        items+=f'<a href="{paths[k]}">{media}<div><h3>{esc(names[k])} {ARROW}</h3><p>{esc(p["description"])}</p></div></a>'
    return '<div class="tiles">'+items+'</div>'
def section(g,title=None,shade=False,images=False):
    return f'''<section class="section {'shade' if shade else ''}"><div class="wrap">
    <div class="row"><h2>{esc(title or names[g])}</h2>{btn(paths[g],"View all","text")}</div>
    {tiles(groups[g],images)}</div></section>'''
def cta(key):
    return f'''<section class="cta"><div class="wrap row"><h2>Discuss your project with Mecwin</h2>
    {btn('/rfq/?topic='+key,'Submit RFQ')}</div></section>'''
def contact():
    return '''<div class="regions"><div><h3>United States</h3><p>Houston representative<br><a href="tel:+12814590111">+1 281 459 0111</a></p></div>
    <div><h3>United Kingdom &amp; Europe</h3><p>Rugby, UK<br><a href="tel:+447404031886">+44 74040 31886</a></p></div>
    <div><h3>India &amp; global enquiries</h3><p>Bengaluru headquarters<br><a href="tel:+916364592495">+91 6364592495</a></p></div></div>'''
def home():
    market_arrow=ARROW.replace('<svg ', '<svg width="20" height="20" ')
    return f'''<section class="flagship"><div class="frame">
      <div class="main-copy"><h1>Electric Motors,<br> Actuators &amp;<br> Wiring Harnesses</h1>
      <p>Design, development and precision manufacturing for aerospace, defence and industrial applications worldwide.</p>
      <div class="actions">{btn('#products','Explore Products')}{btn('/services/','Engineering Services','outline')}</div></div>
      <img class="studio-hero" src="/assets/portfolio.webp" width="1536" height="1024" fetchpriority="high" alt="Mecwin industrial motor, motorised actuator, drone motor and aerospace wiring harness">
    </div></section>
    <section class="frame" id="products" aria-label="Product divisions">{divisions_html()}</section>
    <section class="workbench"><div class="frame">
      {picture('testbench','Mecwin motor testing facility')}
      <div><div class="kicker">Engineering capabilities</div>
      <h2>From motor design to production testing</h2>
      <p>Our Bengaluru teams design windings, machine shafts and housings, assemble electronics and test complete drives. Bring us a drawing, an existing assembly or the duty cycle for a new design.</p>
      <div class="actions">{btn('/company/capabilities/','Explore Capabilities')}{btn('/company/quality/','Quality & Certifications','text')}</div></div>
    </div></section>
    <section class="frame market-links"><div class="row"><h2>Industries</h2>{link('industries','All industries')}</div>
    <div class="market-grid">{''.join(f'<a href="{paths[k]}">{picture(img)}<span>{esc(title)}{market_arrow}</span></a>' for k,img,title in [('aerospace-space-defence','aero','Aerospace & Defence'),('industrial','motors','Industrial Automation'),('material-handling','handling','Material Handling & Off-Highway')])}</div></section>
    <section class="wrap disciplines">
    <div><h2>Engineering Services</h2><p>Develop a new assembly or refine an existing design for production.</p>{''.join(link(k) for k in groups['services'])}</div>
    <div><h2>Software, AI &amp; IT</h2><p>Develop an application, connect field equipment or specify a complete IT system.</p>{''.join(link(k) for k in groups['digital'])}</div>
    <div><h2>Technical Resources</h2><p>Compare product specifications and prepare an engineering enquiry.</p>{downloads_link}<a href="/products.html">Product directory</a>{link('motor-selection')}{link('monitoring-pilot')}{link('capabilities')}{link('quality')}</div></section>
    <section class="wrap global"><h2>Global sales &amp; support</h2>{contact()}<div class="actions">{btn(paths['international'],'US, UK & European OEMs','outline')}{btn(paths['public-sector'],'Indian PSU enquiries','outline')}{btn('/contact/company-contacts.html','Find your contact','outline')}{btn('/rfq/','Submit RFQ')}</div></section>'''
docs={
 'aerospace-space-defence':('Defence and aerospace portfolio','Mecwin_Defence_Aerospace_Portfolio.pdf'),
 'material-handling':('Material handling motors','Mecwin Material Handling.pdf'),
 'bldc':('Standard BLDC motor catalogue','Mecwin_Standard_BLDC_Motor_Catalogue 11_compressed.pdf'),
 'pmsm':('PMSM mid motor catalogue','PMSM Catalogue.pdf'),
 'pmdc':('PMDC motor catalogue','Mecwin PMDC Catalog 1.pdf'),
 'ac-induction':('Squirrel cage induction motors','INDUCTION SQIRREL-CAGE MOTOR catalogue final 1_compressed.pdf'),
 'process-chemical':('Induction motors for process duty','Mecwin Induction Motors for Process Industry.pdf'),
 'drone-motors':('Drone motor catalogue','Mecwin Drone Motors - REV 001.pdf'),
 'wiring-harnesses':('Cable assemblies and harnesses','mecwin wiring harness Catalogue.pdf'),
 'actuators':('Industrial actuators','Material Handling & Industrial Automation - Actuators.pdf'),
 'iot':('IoT overview','MECWIN - IOT.pdf'),
 'motors':('Frameless BLDC technical data','3Nm & 15Nm FRAMLESS BLDC MOTOR- REV - 001 1.pdf')
}
def document(k):
    title,file=docs[k]
    size=Path('Documents',file).stat().st_size
    assert size>0
    return btn('/Documents/'+quote(file),f'{title} (PDF, {size/1048576:.1f} MB)','text')
# The first file in each entry is the default PDF. Keep older URLs accessible too.
downloads = {}
for row in (SRC/'downloads.txt').read_text().splitlines():
    if row.startswith('['):
        section_id,heading = row[1:-1].split('|')
        downloads[section_id] = (heading, [])
    elif row:
        title,*files = row.split('|')
        downloads[section_id][1].append((title,files))
def pdf_link(title,file):
    size=Path(file).stat().st_size
    assert size > 0,file
    units=f'{size/1048576:.1f} MB' if size>=1048576 else f'{max(1,round(size/1024))} KB'
    return f'<a class="pdf" href="/{quote(file)}" download><span>{esc(title)}</span><small>PDF · {units}</small></a>'
def library():
    links=''.join(f'<a href="#{key}">{esc(title)}</a>' for key,(title,_) in downloads.items())
    content=''
    for key,(heading,entries) in downloads.items():
        items=''
        for title,files in entries:
            variants=''.join(pdf_link(Path(file).name,file) for file in files[1:])
            more=f'<details><summary>Additional PDF files</summary>{variants}</details>' if variants else ''
            items+=f'<li>{pdf_link(title,files[0])}{more}</li>'
        content+=f'<section id="{key}"><h3>{esc(heading)}</h3><ul>{items}</ul></section>'
    return f'''<section class="library" id="catalogues"><div class="row"><h2>Catalogues, datasheets and manuals</h2>
    <a href="/products.html">Product specifications</a></div>
    <div class="doc-search" hidden><label for="find-pdf">Find a PDF</label>
    <input type="search" id="find-pdf" placeholder="Product or model" autocomplete="off">
    <span role="status" id="doc-count"></span></div>
    <nav class="quick-links" aria-label="PDF categories">{links}</nav>
    <p>Choose a document to download the PDF. For current contact details, see <a href="/contact/company-contacts.html">Sales &amp; Service</a>.</p>
    <div class="download-groups">{content}</div></section>'''
catalog=json.loads(Path('products.json').read_text())['entries']
by_path={item['url'].removeprefix(BASE+'/ProductCatagory/'):item for item in catalog}
motor_records={
    'bldc':['IndustrialAutomation/Products/BLDCMotors.html','AerospaceDefence/Products/Frameless%20BLDC%20Motor.html'],
    'pmsm':['IndustrialAutomation/Products/PMSMMotors.html'],
    'pmdc':['IndustrialAutomation/Products/PMDCMotors.html'],
    'ac-induction':[f'IndustrialAutomation/Products/{name}.html' for name in (
        'InductionMotors','LowVoltageInductionMotors','HighVoltageInductionMotors',
        'SlipRingInductionMotors','LowVoltageFlameproofInductionMotors','HighVoltageFlameproofMotors')]
}
spec={k:by_path[paths_for_type[0]]['url'].removeprefix(BASE) for k,paths_for_type in motor_records.items()}
spec.update(quality='/About/Mecwin/CertificationsAwards.html',capabilities='/About/Mecwin/facilities-and-testing.html',
            agv='/ProductCatagory/MaterialHandling/Products/AGVs.html',steering='/ProductCatagory/MaterialHandling/Products/Steering%20Motor.html',
            agriculture='/ProductCatagory/Agriculture/index.html',iot='/ProductCatagory/IoT/index.html',
            **{'oil-gas':'/ProductCatagory/IndustrialAutomation/Products/HighVoltageFlameproofMotors.html'})
spec.update(original)
spec.update({'drone-motors':original['aerospace-space-defence'],'scada':original['iot'],
             'controllers':'/ProductCatagory/Agriculture/Products.html/pumpController.html',
             'process-chemical':'/ProductCatagory/IndustrialAutomation/Products/InductionMotors.html',
             'about':'/About/index.html','motors':'/products.html'})
download_sections={
    'motors':'motors','industrial':'motors','bldc':'motors','pmsm':'motors','pmdc':'motors',
    'ac-induction':'motors','oil-gas':'motors','process-chemical':'motors',
    'material-handling':'handling','actuators':'handling','aerospace-space-defence':'aerospace',
    'drone-motors':'drones','agriculture':'pumps','controllers':'controllers',
    'iot':'systems','wiring-harnesses':'systems',**{k:'handling' for k in groups['equipment']}
}
# Product, production and software details from the Mecwin company profile.
technical_notes={
    'about': ('Company milestones',[
        ('2017–2019','Mecwin began designing solar pumps for Indian farms and developed controllers for pump installations across India.'),
        ('2024–2025','The industrial motor division opened in 2024. Development expanded to aerospace, defence and off-highway drives in 2025.'),
        ('2026','Mecwin integrated manufacturing facilities with dedicated production lines for its product families.')]),
    'capabilities': ('Inside the factory',[
        ('Motor components','High-speed stamping produces laminations. Shaft machining includes CNC turning, keyway cutting and gear hobbing.'),
        ('Assembly','Semi-automated production lines support multiple motor types, with electrical and mechanical checks during assembly.'),
        ('Validation','Motor dynamometers measure shaft performance. Environmental chambers and salt spray testing support qualification work.')]),
    'aerospace-space-defence': ('Aerospace components',[
        ('Motion','Frameless motors, geared drives and electromechanical actuators for integration into larger assemblies.'),
        ('Air management','Scavenge fan and axial fan motors for ventilation and equipment cooling.'),
        ('Interconnects','Build-to-print harnesses for instrumentation, sensors, rack equipment and power distribution.')]),
    'material-handling':('Equipment and duty cycles',[
        ('Warehouse equipment','Forklifts, pallet trucks and automated guided vehicles combine frequent starts with steering and braking loads.'),
        ('Lifting systems','Scissor lifts and mobile cranes require lifting and holding loads to be evaluated separately.'),
        ('Off-highway machinery','For tipping equipment, compactors, concrete mixers and mini excavators, specify the peak load and duration of each cycle.')]),
    'process-chemical':('Pump and motor selection',[
        ('Pump types','Diaphragm, dosing, gear, progressive cavity, peristaltic and lobe pumps each impose different shaft loads.'),
        ('Drive range','Mecwin’s process pump offering covers AC induction and permanent magnet synchronous motors from 0.18 to 110 kW across the range.'),
        ('Example selection','For 50 Hz duty, the T3A631-2 catalogue entry lists 0.18 kW at 2,850 rpm in a size 63 frame. Confirm the load curve before selection.')]),
    'oil-gas':('Hazardous-area selection',[
        ('Low voltage','Choose the frame and rated output from the model data. Confirm the installation voltage, mounting and cooling arrangement.'),
        ('High voltage','The high-voltage flameproof range covers 160 to 3,150 kW, with 6 kV and 10 kV options.'),
        ('Approval status','ATEX and PESO approvals are listed as pending in the company profile. Obtain the applicable certificate for the exact motor and site before specifying it.')]),
    'drone-motors':('Outrunner motor selection',[
        ('2306','The 1,900 KV data sheet includes the motor outline and performance information for compact aircraft.'),
        ('2807','Use the 1,300 KV drawing to check shaft dimensions and the mounting pattern against the airframe.'),
        ('3115','Compare 900, 1,050 and 1,200 KV windings against the intended battery voltage, propeller and controller current limit.')]),
    'iot':('Mecwin Nethra remote monitoring',[
        ('Equipment data','View motor and pump operating data, energy use and asset location on mobile, web or desktop.'),
        ('Control','Schedule pump operation and manage remote start and stop commands within the installation’s control limits.'),
        ('Support','Fault alerts and service tickets give the maintenance team an equipment history to review before dispatch.')]),
    'scada':('Monitoring applications',[
        ('Utilities','Collect substation measurements and present alarms, trends and status in an operator view.'),
        ('Infrastructure','Monitor lighting, lifts and escalators, with service alerts tied to individual equipment.'),
        ('Water systems','Combine pump state, electrical data and operating schedules with remote monitoring for irrigation and water supply.')]),
    'international':('Planning an international order',[
        ('Engineering review','For a replacement motor, send the nameplate and mounting drawing. For a new design, give the load cycle and identify interfaces that must stay fixed.'),
        ('Sample approval','Agree which dimensions and operating points need inspection. Identify any witness tests and the evidence your team needs to release the next batch.'),
        ('Software handover','For controls or monitoring software, specify the target hardware, deployment location and ownership of source files. Agree how your team will test a release and receive updates.')]),
    'mechanical-design':('Engineering review',[
        ('CAD','Check shaft, bearing and housing interfaces against the available envelope and mating parts.'),
        ('Structural analysis','Use finite element analysis to examine stress and deflection at the critical load cases.'),
        ('Thermal and flow analysis','Compare cooling paths, airflow and expected temperature rise using simulation and prototype measurements.')])
}
def technical_section(k):
    if k not in technical_notes:return ''
    heading,rows=technical_notes[k]
    cells=''.join(f'<div><h3>{esc(label)}</h3><p>{esc(text)}</p></div>' for label,text in rows)
    return f'<section class="wrap technical"><div class="row"><h2>{esc(heading)}</h2></div><div class="regions">{cells}</div></section>'
def product_links(k):
    # Join engineering summaries to the existing comparison tables and model pages.
    key={'controllers':'agriculture','drone-motors':'aerospace-space-defence',
         'scada':'iot','ac-induction':'industrial','oil-gas':'industrial',
         'actuators':'material-handling','process-chemical':'industrial'}.get(k,k)
    if key not in ranges:return ''
    filters={'controllers':'pumpController','drone-motors':'Drone|UAV|FPV','oil-gas':'Flameproof',
             'ac-induction':'Induction','process-chemical':'Induction','actuators':'Tipping|Scissor|Steering'}
    children=[item for item in catalog if item['url'].startswith(BASE+original[key].removesuffix('index.html'))
              and not item['url'].endswith('index.html') and re.search(filters.get(k,''),item['url'],re.I)]
    if not children:return ''
    items=''.join(f'<a href="{esc(item["url"].removeprefix(BASE))}">{esc(item["name"])}</a>' for item in children)
    title='Monitoring applications' if key=='iot' else 'Product details and specifications'
    if k=='scada':title='Explore monitoring systems'
    return f'<section class="wrap technical"><div class="row"><h2>{title}</h2></div><div class="spec-list">{items}</div></section>'
# Illustrative RFQs, not past projects or promises of performance.
examples={
    'electrical-design': ('Conveyor motor winding','Our conveyor has a fixed 48 V supply and a 20 A controller limit. Can you compare winding options for continuous running at 1,500 rpm and short starts under load?'),
    'mechanical-design': ('A shorter actuator housing','We need to shorten an actuator housing by 15 mm while keeping the existing shaft and bolt pattern. Please review bearing loads, clearances and heat dissipation.'),
    'prototyping': ('A first functional build','We need three actuator samples for a fit and temperature test. Which parts can we machine for the first trial, and which need production materials?'),
    'precision-machining': ('A pilot batch of shafts','Please quote 20 ground shafts and a follow-on batch of 500. We need an inspection record for bearing seat diameter, runout and surface finish.'),
    'pcb-build-test': ('Controller board bring-up','We have a PCB layout and parts list for a pump controller. Please quote ten assembled boards with supply rail, communications and sensor input checks before integration.'),
    'drive-development': ('Starting under load','Our pump sometimes stalls at start-up when supply voltage drops. Can you review the inverter current limit, starting sequence and fault recovery with our motor?'),
    'it-equipment': ('A GPU server for a shared AI lab','We need an on-premises server for 12 researchers. Four people may run vision models at the same time. Please quote the hardware separately from installation, model deployment and a test using our sample workload.'),
    'solution-integration': ('From inspection to a production record','Our cameras already capture part images. We need a local server and an application that sends flagged parts to a reviewer, records the decision against the batch and updates our quality system.'),
    'embedded-software': ('An offline service application','Our technicians need to read controller faults at sites without coverage. We need a service app that saves readings locally and synchronises the service record when the connection returns.'),
    'iot': ('Pump fleet monitoring','We operate 30 pumps across three sites. Can we track run hours and energy use, recover readings after a network outage and flag pumps that stop reporting?'),
    'scada': ('An operator alarm screen','We want one view of four pumping stations. Operators need to distinguish a communications failure from a pump trip, acknowledge alarms and review the events leading up to a shutdown.'),
    'ai-development': ('Earlier warning of bearing faults','We have vibration readings, speed, load and maintenance records for one production line. Can a pilot detect bearing problems earlier than our current alarm without increasing unnecessary inspections?'),
    'international': ('A US equipment retrofit','We need a replacement for a 60 Hz pump motor with an existing flange and coupling. Please separate sample, tooling and production costs and identify which drawings you need to check interchangeability.'),
    'public-sector': ('A pumping station upgrade','We need replacement motors and drives for three pumping stations, new control panels and a monitoring application. Please quote equipment, engineering, site integration and acceptance testing separately. Identify any deviations from the technical schedule.')
}

def example_section(k):
    title,brief=examples[k]
    return f"""<section class="wrap example" id="example">
    <div><span class="label">Example enquiry</span><h2>{esc(title)}</h2></div>
    <blockquote>{esc(brief)}</blockquote></section>"""

def selection_guide():
    options=[
        ('bldc','BLDC','Compact conveyors and electronically controlled fans','Check the DC bus, starting current and controller feedback.'),
        ('pmsm','PMSM','Variable-speed drives with frequent changes in load','Compare continuous torque and peak duration with the drive current limit.'),
        ('pmdc','PMDC','Intermittent mechanisms with simple DC control','Check brush access, starts per hour and expected service intervals.'),
        ('ac-induction','AC induction','Pumps, compressors and fans on an AC supply','Confirm frequency, frame, starting method and cooling at low speed.'),
        ('axial-flux','Axial flux','Assemblies with limited shaft length and room for a wider rotor','Check diameter, air gap and cooling. Axial flux describes geometry and can also use synchronous control.')]
    options.append(('eesm','EESM','Synchronous drives with adjustable rotor excitation','Review excitation current, rotor cooling and the starting sequence with the drive designer.'))
    rows=''.join(f"""<li><h3>{link(k,title)}</h3><p>{esc(use)}</p><p>{esc(check)}</p></li>""" for k,title,use,check in options)
    return f"""<section class="wrap selection" id="compare">
    <div class="row"><h2>Compare motor technologies</h2>{downloads_link}</div>
    <p>Start with the load, available power supply and space in the machine. Open a motor family to review its operating limits and design options.</p>
    <ol>{rows}</ol></section>
    <section class="wrap selection" id="torque">
    <div class="row"><h2>Shaft torque calculator</h2></div>
    <p>Use mechanical output power and speed at the same shaft. At 3 kW, reducing speed from 1,500 to 150 rpm increases running torque from about 19.1 to 191 N·m.</p>
    <div class="torque-tool" hidden>
      <label>Output power (kW)<input id="shaft-power" type="number" inputmode="decimal" step="any" min="0" placeholder="3"></label>
      <label>Shaft speed (rpm)<input id="shaft-speed" type="number" inputmode="decimal" step="any" min="0" placeholder="1500"></label>
      <div><strong>Running torque</strong><output for="shaft-power shaft-speed" aria-live="polite">Enter power and speed</output></div>
      <a class="btn" href="/rfq/?topic=motors">Request a motor quote</a>
    </div>
    <p class="formula">Torque (N·m) ≈ 9,549.3 × power (kW) ÷ speed (rpm). Use values from the same operating point. A catalogue may list peak torque and rated speed separately. Check starting loads and gearbox efficiency before choosing a model.</p>
    </section>"""

def buyer_links():
    return f"""<div class="buyer-links">{link('international','US, UK & European OEM sourcing')}{link('public-sector','Indian PSU tender enquiries')}{link('capabilities','Manufacturing & testing')}</div>"""

solutions=json.loads((SRC/'solutions.json').read_text())
psu_options={key:title for key,title,_,_ in solutions['public-sector']}
it_options={'supply':'Equipment supply only','integrated':'Equipment, software and integration'}
solution_headings={
    'embedded-software':'Software development services',
    'iot':'From field readings to service visits',
    'scada':'From field signals to the control room',
    'ai-development':'AI applications and deployment',
    'it-equipment':'Choosing the right configuration',
    'solution-integration':'From system design to handover'
}
def selection_fields():
    # PSU requests can combine disciplines. Hardware buyers choose one delivery scope.
    html=''
    for key,options,legend in [
        ('public-sector',psu_options,'What does your enquiry cover? Select all that apply.'),
        ('it-equipment',it_options,'What would you like us to quote?')]:
        attr='type="checkbox"' if key=='public-sector' else 'type="radio" name="delivery_scope"'
        choices=''.join(f'<label><input {attr} value="{code}">{esc(title)}</label>' for code,title in options.items())
        html+=f'<fieldset class="wide scope-options" data-topic="{key}" hidden disabled><legend>{legend}</legend><div>{choices}</div></fieldset>'
    return html

def procurement():
    links={'motors':'Motor families','controllers':'Controllers','actuators':'Actuators','equipment':'Equipment drives',
           'agriculture':'Solar pumps','process-chemical':'Process motors','oil-gas':'Flameproof motors',
           'aerospace-space-defence':'Aerospace','drone-motors':'Drone motors','wiring-harnesses':'Wiring harnesses',
           'electrical-design':'Electrical','mechanical-design':'Mechanical','drive-development':'Drives',
           'prototyping':'Prototyping','precision-machining':'Machining','pcb-build-test':'PCB build & test',
           'capabilities':'Facilities','iot':'IoT','scada':'SCADA','embedded-software':'Software',
           'ai-development':'AI development','it-equipment':'IT equipment','solution-integration':'Integration'}
    items=''
    for code,title,summary,targets in solutions['public-sector']:
        links_html=''.join(link(t,links[t]) for t in targets)
        items+=f"""<article><h3><label><input type="checkbox" name="scope" value="{code}">{esc(title)}</label></h3>
        <p>{esc(summary)}</p><div class="scope-links">{links_html}</div></article>"""
    return f"""<section class="wrap portfolio" id="scope">
    <div class="row"><h2>What does your procurement cover?</h2>{downloads_link}</div>
    <p>Select one or more areas to include in your enquiry. You can change your selection before sending.</p>
    <form id="psu-request" action="/rfq/" method="get">
    <input type="hidden" name="topic" value="public-sector">
    <div class="scope-grid">{items}</div>
    <div class="scope-submit"><span role="status">All categories are optional.</span><button type="submit" class="btn">Continue to enquiry</button></div></form>
    </section>"""

def solution_section(k):
    if k=='public-sector':return procurement()
    if k not in solution_headings:return ''
    items=''.join(f'<article><h3>{esc(title)}</h3><p>{esc(text)}</p></article>' for title,text in solutions[k])
    return f"""<section class="wrap portfolio" id="scope">
    <div class="row"><h2>{esc(solution_headings[k])}</h2>{btn('#example','Example enquiry','text')}</div>
    <div class="scope-grid">{items}</div></section>"""

def related_specs(k):
    items=[by_path[path] for path in records[k]]
    links=''.join(btn(item['url'].removeprefix(BASE),item['name'],'text') for item in items)
    group={'motors':'motors','actuators':'handling','wiring-harnesses':'systems','drone-motors':'drones'}[family[k]]
    return links+btn('/resources/#'+group,'Catalogues and technical PDFs','text')

def motor_result(k):
    matches=[by_path[path] for path in motor_records.get(k,[])]
    links=''.join(f'<a href="{esc(item["url"].removeprefix(BASE))}">{esc(item["name"])}</a>' for item in matches)
    heading='Models and specifications' if matches else 'Custom motor design'
    if not matches:
        links=link('custom-motors')+link('electrical-design')
    return f"""<div data-matches="{k}" hidden><h3>{heading}</h3>
        <p>{esc(pages[k]['detail'])}</p><div class="spec-list">{links}</div>
        <div class="actions">{btn('/rfq/?topic='+k,'Technical enquiry' if matches else 'Request a design review')}</div></div>"""

def product_families(k):
    content=''
    if k=='motors':
        controls=''.join(f'<button type="button" data-motor="{key}" aria-pressed="false">{tech[0].removesuffix(" Motors")}</button>' for key,tech in technologies.items())
        content=f"""<section class="wrap motor-browser" id="by-technology">
        <div class="row"><h2>Find a motor by technology</h2>{link('motor-selection','Compare technologies & calculate torque')}</div>
        <div class="choices" role="group" aria-label="Motor technology" hidden><button type="button" data-motor="all" aria-pressed="true">All</button>{controls}</div>
        <div class="motor-results" aria-live="polite">{technology_grid()}
        {''.join(motor_result(key) for key in technologies)}</div>
        </section>"""
    return f"""<section class="wrap families" id="families"><div class="row"><h2>{esc(names[k])} by application</h2>{downloads_link}</div>
    {tiles(divisions[k])}</section>"""+content

def technology_page(k):
    p=pages[k]
    title,subtitle,principle,advantages,applications,development,related=technologies[k]
    technical=document(k) if k in docs else ''
    if k in spec:technical+=btn(spec[k],'Model specifications','text')
    else:technical+=btn('/rfq/?topic='+k,'Request a design review','text')
    return f"""<div class="wrap"><div class="breadcrumbs">{link('home')} / {link('technologies')}</div>
    <section class="feature lead engineering"><div><div class="kicker">Motor technology</div>
    <h1>{esc(names[k])}</h1><p>{esc(p['description'])}</p>
    <div class="actions">{btn('/rfq/?topic='+k,'Technical enquiry')}{btn('#ratings','Operating range','text')}</div></div>
    <div>{picture(p['img'],title+' cutaway illustration',True)}<small>Illustrative section · Configuration varies by design</small></div></section>
    <section class="scope-grid principles"><article><h2>Construction &amp; working principle</h2><p>{esc(principle)}</p></article>
    <article><h2>Engineering advantages</h2><p>{esc(advantages)}</p></article></section>
    <section class="pair" id="ratings"><div><h2>Specifications &amp; operating range</h2><p>{esc(p['detail'])}</p>{technical}</div>
    <div><h2>Typical applications</h2><p>{esc(applications)}</p>{btn(paths['motor-selection'],'Compare motors & calculate torque','text')}</div></section>
    <section class="families"><div class="row"><h2>Related products &amp; services</h2>{link('motors','All electric motors')}</div>{tiles(related)}</section>
    <section class="pair"><div><h2>Custom design &amp; development</h2><p>{esc(development)}</p></div>
    <div><h2>Technical enquiry</h2><p>{esc(p['inputs'])}</p>{btn('/rfq/?topic='+k,'Talk to Our Engineers')}</div></section></div>"""

def detail(k):
    if k in technologies:return technology_page(k)
    p=pages[k]
    group=p['group']
    extra=''
    if k=='material-handling':extra=section('equipment','12 equipment applications',True)
    if k in divisions:extra=product_families(k)
    if k=='international':extra='<div class="wrap">'+contact()+'</div>'
    if k=='capabilities':
        stages=['Customer requirement','Concept','Engineering design','Simulation','Prototyping','Testing','Qualification','Manufacturing','Lifecycle support']
        extra='<ol class="flow wrap">'+''.join('<li>'+s+'</li>' for s in stages)+'</ol>'
    prefix=extra if k in divisions else ''
    if prefix:extra=''
    extra=(example_section(k) if k in examples else '')+technical_section(k)+product_links(k)+extra
    if k=='monitoring-pilot':
        extra+=technical_section('iot')
    if k=='motor-selection':
        extra=selection_guide()
    if k=='public-sector':
        extra+=f'''<section class="wrap technical"><div class="row"><h2>Tender documents and eligibility</h2></div>
        <p>Use the enquiry form for technical clarifications and budgetary quotations. Submit formal bids through the procurement channel specified in the tender. Vendor registration, past performance, local content and certificate requirements need a separate review for each tender.</p>
        <div class="buyer-links">{link('capabilities','Manufacturing & testing')}{link('quality','Quality planning')}{link('services','Engineering services')}{link('digital')}</div></section>'''
    if group in ('services','digital'):
        extra+='<div class="wrap">'+buyer_links()+'</div>'
    resources=document(k) if k in docs else ''
    if k in spec and k in examples:
        resources+=btn(spec[k],'AI labs and energy forecasting' if k=='ai-development' else 'View monitoring applications','text')
    if k in download_sections:
        group_id=download_sections[k]
        resources+=btn('/resources/#'+group_id,downloads[group_id][0]+' PDFs','text')
    if k in family:resources=related_specs(k)
    secondary=''
    if k in examples:secondary=btn('#example','See an example enquiry','text')
    elif k in spec:secondary=btn(spec[k],{'about':'Mecwin Group','quality':'Certificate records','capabilities':'Facilities & testing','motors':'Product directory'}.get(k,'View technical details'),'text')
    actions=btn('/rfq/?topic='+k,'Request a quote')+secondary
    if group=='digital':actions=btn('/rfq/?topic='+k,'Request a quote')+btn('#scope','Explore capabilities','text')
    if k=='it-equipment':
        actions=btn('/rfq/?topic=it-equipment&scope=supply','Quote equipment only')+btn('/rfq/?topic=it-equipment&scope=integrated','Quote a complete system','text')
    if k=='public-sector':
        actions=btn('#scope','Select products & services')+btn('/rfq/?topic=public-sector','Start a PSU enquiry','text')
    if k in divisions:actions=btn('#families','Explore Products')+btn('/rfq/?topic='+k,'Request a quote','text')
    if k=='motors' or family.get(k)=='motors':
        actions+=btn(paths['motors']+'#by-technology','Filter by technology','text')
    if k=='motor-selection':actions=btn('#torque','Calculate torque')+btn('#compare','Compare motor types','text')
    if k in divisions and k in spec:resources+=btn(spec[k],'View technical details','text')
    if k in ('motors','industrial'):
        resources+=btn(paths['motor-selection'],'Motor selection guide & torque calculator','text')
    headings={
        'motor-selection':('Checking the duty cycle','What to include in a brief'),
        'public-sector':('Preparing a tender enquiry','Budgetary quotes and bid deadlines'),
        'it-equipment':('Sizing a GPU server','What to send')
    }
    if k in examples:default=('Project scope','What to send')
    elif group=='company':default=('Company overview','Contact our team')
    else:default=('Engineering considerations','What to include in a brief')
    scope_heading,inputs_heading=headings.get(k,default)
    visual=picture(p['img'],eager=True)
    if k in family:
        visual=f'<figure class="sample">{picture(p["img"],names[family[k]]+" product example",True)}<figcaption>Representative product · {esc(names[family[k]])}</figcaption></figure>'
    elif k in divisions:
        visual=picture(p['img'],names[k],True)
    return f'''<div class="wrap"><div class="breadcrumbs">{link('home')} / {link(group)}{' / '+link(family[k]) if k in family else ''}</div>
    <section class="feature lead"><div><h1>{esc(names[k])}</h1><p>{esc(p['description'])}</p><div class="actions">{actions}</div></div>
    {visual}</section>
    </div>{prefix}{extra if k=='motor-selection' else solution_section(k)}
    <div class="wrap"><section class="pair"><div><h2>{scope_heading}</h2><p>{esc(p['detail'])}</p>{resources}</div>
    <div><h2>{inputs_heading}</h2><p>{esc(p['inputs'])}</p></div></section></div>
    {extra if k!='motor-selection' else ''}<section class="section wrap"><div class="row"><h2>Related capabilities</h2></div>{tiles(p['related'])}</section>{cta(k)}'''
def hub(g):
    if g in ('products','technologies'):
        grid=divisions_html() if g=='products' else technology_grid()
        tools=(btn('/products.html','Technical directory','text')+downloads_link if g=='products' else btn(paths['motor-selection'],'Compare motors & calculate torque','text'))
        return f'''<section class="frame directory-hub"><div class="breadcrumbs">{link('home')} / {esc(names[g])}</div>
        <h1>{esc(names[g])}</h1><p class="intro">{esc(intro[g])}</p>{grid}<div class="buyer-links">{tools}</div></section>{cta(g)}'''
    return f'''<section class="wrap catalog"><div class="breadcrumbs">{link('home')} / {esc(names[g])}</div><h1>{esc(names[g])}</h1>
    <p class="intro">{esc(intro[g])}</p>
    {library() if g=='resources' else ''}{'<div class="quick-links"><a href="/products.html">Product directory</a>'+downloads_link+range_links()+'</div>' if g in ('products','industries') else ''}
    {tiles(groups[g],g!='equipment')}{buyer_links() if g in ('services','digital') else ''}</section>{cta(g)}'''
def rfq():
    options='<optgroup label="General enquiries">'+''.join(
        f'<option value="{key}">{esc(label)}</option>' for key,label in sections.items())+'</optgroup>'
    for division,keys in divisions.items():
        options+=f'<optgroup label="{esc(names[division])}">'+''.join(
            f'<option value="{k}" data-hint="{esc(pages[k]["inputs"])}">{esc(names[k])}</option>' for k in keys)+'</optgroup>'
    online=' data-online="true"' if os.getenv('MECWIN_RFQ_ONLINE')=='1' else ''
    for group,keys in groups.items():
        options+=f'<optgroup label="{esc(sections[group])}">'+''.join(
            f'<option value="{k}" data-hint="{esc(pages[k]["inputs"])}">{esc(names[k])}</option>' for k in keys)+'</optgroup>'
    return f'''<div class="wrap quote-layout section">
    <div class="quote-intro"><div class="label">Sales and project enquiries</div><h1>Request a quotation</h1>
    <p>Tell us what you need to buy, build or integrate. <a class="psu-shortcut" href="/rfq/?topic=public-sector">Start a multi-item PSU enquiry</a></p>
    <p class="delivery-note">Review the draft in your email app, attach any non-confidential specifications and send it to Mecwin.</p>
    <div class="quote-contact"><strong>Contact sales directly</strong>
    <a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+916364592495">+91 63645 92495</a>
    <a href="/contact/company-contacts.html">Regional contacts</a></div></div>
    <form id="quote"{online} method="post" enctype="multipart/form-data" action="/api/rfq">
    <div class="wide"><h2>Project details</h2><p>Fields marked * are required.</p></div>
    <label class="wide">Product or service *<select name="topic" required><option value="">Select a product or service</option>{options}<option value="other">Other project</option></select></label>
    {selection_fields()}
    <p class="wide brief-hint" id="brief-hint" aria-live="polite" hidden></p>
    <label class="wide">Application details *<textarea aria-describedby="brief-hint" name="application" placeholder="Describe the equipment, operating conditions or project requirements." maxlength="1500" required></textarea></label>
    <details class="wide more-fields"><summary>Specifications, quantities and delivery (optional)</summary>
    <div class="extra-fields">
    <label class="wide">Technical requirements<textarea name="requirements" maxlength="1500"></textarea></label>
    <label>Industry<input name="industry" maxlength="140"></label>
    <label>Target delivery date<input type="date" name="delivery"></label>
    <label>Prototype quantity<input type="number" min="0" name="prototype"></label>
    <label>Annual volume<input type="number" min="0" name="annual"></label>
    </div></details>
    <h2 class="wide">Your contact details</h2>
    <label>Full name *<input name="name" autocomplete="name" maxlength="140" required></label>
    <label>Work email *<input name="email" type="email" autocomplete="email" maxlength="140" required></label>
    <label>Company *<input name="company" autocomplete="organization" maxlength="140" required></label>
    <label>Country *<input name="country" autocomplete="country-name" maxlength="140" required></label>
    <label>Phone (optional)<input type="tel" name="phone" autocomplete="tel" maxlength="140"></label>
    <label>NDA required<select name="nda"><option>No</option><option>Yes</option></select></label>
    <label class="wide" id="upload" hidden>Non-confidential drawing or specification (PDF, up to 5 MB)<input name="drawing" type="file" accept=".pdf,application/pdf" disabled></label>
    <input hidden name="website" tabindex="-1" autocomplete="off">
    <p class="wide">For sensitive files, ask us to arrange a secure transfer first. {link('privacy','Privacy policy')}</p>
    <div class="wide quote-actions"><button class="btn" type="submit" disabled>Prepare email</button><button type="button" id="copy">Copy enquiry</button></div>
    <p class="wide" id="status" role="status">Send the draft from your email app, or copy the enquiry into webmail.</p>
    </form><noscript>Send your request directly to <a href="mailto:{EMAIL}">{EMAIL}</a>.</noscript></div>'''
listing=[]
def render(k,title,description,body,img='factory'):
    path=paths[k]
    url=BASE+path
    photo=BASE+'/assets/'+img+'.webp'
    group=pages.get(k,{}).get('group')
    listing.append(dict(title=title,url=url,description=description,section=group or k))
    graph=[org,{'@type':'WebSite','@id':BASE+'/#site','url':BASE+'/','name':NAME,'publisher':{'@id':org['@id']}},
           {'@type':'WebPage','name':title,'description':description,'url':url,'inLanguage':'en','isPartOf':{'@id':BASE+'/#site'}}]
    entries=divisions.get(k) or (list(divisions) if k in ('home','products') else groups.get(k))
    if entries and k!='resources':
        if k!='home':
            graph[2]['@type']='CollectionPage'
        graph[2]['mainEntity']={'@type':'ItemList','name':names['products'] if k=='home' else names[k],
            'itemListElement':[{'@type':'ListItem','position':i,'name':names[key],'url':BASE+paths[key]}
                               for i,key in enumerate(entries,1)]}
    if k=='resources':
        graph.append({'@type':'ItemList','name':'Mecwin technical downloads','itemListElement':[
            {'@type':'ListItem','position':i,'item':{'@type':'DigitalDocument','name':label,
             'url':BASE+'/'+quote(files[0]),'encodingFormat':'application/pdf','publisher':{'@id':org['@id']}}}
            for i,(label,files) in enumerate((entry for _,entries in downloads.values() for entry in entries),1)]})
    if k in solutions:
        subjects=psu_options.values() if k=='public-sector' else [row[0] for row in solutions[k]]
        graph[2]['about']=[{'@type':'Thing','name':name} for name in subjects]
    if group:
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':names[x],'item':BASE+paths[x]} for i,x in enumerate(['home',group]+([family[k]] if k in family else [])+[k],1)]})
        if k in family:
            graph[2].update({'about':{'@type':'Thing','name':title},'image':photo,'publisher':{'@id':org['@id']}})
        if group in ('services','digital'):
            graph.append({'@type':'Service','name':title,'description':description,'url':url,'provider':{'@id':org['@id']}})
    schema=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,indent=2)
    title=esc(title)+' | Mecwin'
    content=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/images/favicon_io/favicon-32x32.png">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{photo}">
<meta property="og:type" content="website">
<link rel="preload" href="/assets/fonts/OpenSans-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/shell.css?v=6">
<link rel="stylesheet" href="/assets/site.css?v=6">
<link rel="alternate" type="application/json" href="/capabilities.json">
<script type="application/ld+json">{schema}</script>
<script defer src="/assets/site.js?v=6"></script>
</head>
<body>
{header.replace('class="rfq" href="/rfq/"', 'class="rfq" href="/rfq/?topic='+k+'"') if group else header}
<main id="main">{body}</main>
{footer}
</body></html>
'''
    dest=Path(path.lstrip('/'))/'index.html'
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(re.sub(r'^[ \t]+$', '', content, flags=re.M))
render('home','Electric Motors, Actuators & Wiring Harnesses','Mecwin designs and manufactures electric motors, drone motors, motorised actuators and wiring harnesses in Bengaluru, India for aerospace, defence and industrial applications worldwide.',home(),"portfolio")
for g in groups:
    render(g,sections[g],intro[g],hub(g),pages[groups[g][0]]['img'])
for k,p in pages.items():
    render(k,p['title'],p['description'],detail(k),p['img'])
render('rfq','Request a Quotation','Request a quote for equipment, manufacturing, engineering, software, AI or IT systems. Combine multiple items in one PSU enquiry.',rfq())
render('privacy','Website privacy','Information about handling project enquiries and technical documents.',f'''<section class="wrap section"><h1>Website privacy</h1>
<p class="intro">Mecwin uses the details you provide to assess your project, prepare a quotation and follow up on your request. Email drafts remain on your device until you send them. When online submission is enabled, enquiries go to the marketing team for review.</p>
<p class="intro">Do not submit confidential drawings, controlled technical information or unnecessary personal data. Request an NDA and secure transfer instructions first.</p>
<p class="intro">Optional analytics and marketing tags are disabled by default. If you opt in, Google Tag Manager may load third-party services that use cookies and process page and enquiry events. Your hosting provider may process request logs. For access, correction or deletion enquiries, contact <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<div id="preferences"><h2>Optional analytics and marketing</h2><p class="intro" id="preference" role="status"></p>
<div class="actions"><button type="button" class="btn" id="allow">Allow tags</button><button class="btn" type="button" id="deny">Keep off</button></div>
<p class="intro">You can change your choice here. Turning tags off prevents future loads. Clear previously set cookies in your browser.</p></div></section>''')
Path('capabilities.json').write_text(json.dumps(dict(organization=org,pages=listing),ensure_ascii=False,indent=2)+'\n')
# Search data is requested only after a visitor opens search. Every destination
# also has a static link in the site navigation, directory or download library.
def make_index():
    rows={}
    def entry(url,title,kind,summary=''):
        rows[url.removeprefix(BASE)] = [title,kind,summary]
    # Make buyer terminology searchable even when the page title uses an acronym.
    terms={
        'motor-selection':'motor sizing kW rpm Nm running torque comparison',
        'international':'USA United States UK Europe outsourcing engineering services software development',
        'public-sector':'Indian PSU PSUs PSU enquiries tender AI development software procurement India utility public sector undertaking government budgetary quotation GeM BOQ motors drives pumps harnesses engineering services prototyping machining controllers GPU servers equipment supply IoT SCADA',
        'it-equipment':'IT equipment supply GPU server hardware AI infrastructure workstation storage networking high performance computing HPC training inference BOQ',
        'digital':'IT services and solutions digital transformation software engineering AI IoT IT equipment supply',
        'solution-integration':'IT services system integrator complete IT solution hardware software supply installation testing commissioning',
        'embedded-software':'custom software development company web mobile app Android iOS desktop cloud enterprise application ERP CRM APIs embedded firmware development services migration India USA',
        'scada':'supervisory control data acquisition PLC HMI',
        'ai-development':'AI development services artificial intelligence machine learning predictive maintenance computer vision generative AI LLM document assistant RAG robotics labs India USA',
        'iot':'internet of things remote monitoring industrial IoT development services IIoT sensors gateways Nethra telemetry platforms pumps smart irrigation',
        'ac-induction':'squirrel cage ACI induction',
        'eesm':'EESM electrically excited synchronous motor wound rotor field excitation',
        'motors':'industrial electric motors BLDC PMSM PMDC AC induction axial flux EESM',
        'actuators':'motorized linear rotary electromechanical servo actuator',
        'drone-motors':'UAV propeller heavy lift multirotor fixed wing FPV',
        'wiring-harnesses':'cable assemblies control panel wiring looms',
        'pcb-build-test':'PCB build and test electronics manufacturing'
    }
    for item in listing:
        key=item['url'].rstrip('/').split('/')[-1]
        entry(item['url'],item['title'],sections.get(item['section'],'Mecwin'),
              (item['description']+' '+terms.get(key,'')).strip())
    for product in catalog:
        source=Path(unquote(product['url'].removeprefix(BASE+'/')))
        # Include the model identifiers from the specification sections.
        models=re.findall(r'<h[23] id="([^"]*\d[^"]*)"',source.read_text())
        entry(product['url'],product['name'],'Product',' '.join([product.get('summary',''),*models]))
    other={
        'About/Mecwin/Privacy/Nethra2G.html':'Nethra 2G privacy policy',
        'About/Mecwin/Privacy/Nethra4G.html':'Nethra 4G privacy policy',
        'About/Mecwin/Privacy/workroute.html':'WorkRoute privacy policy',
        'About/Mecwin/Privacy/index.html':'Mecwin privacy policy',
        'products.html':'Product directory', 'About/index.html':'Mecwin Group',
        'About/Mecwin/CertificationsAwards.html':'Certifications and awards',
        'About/Mecwin/CsrActivities.html':'Corporate social responsibility',
        'About/Mecwin/Warranty.html':'Warranty terms',
        'About/Mecwin/facilities-and-testing.html':'Facilities and testing',
        'WorkWithUs/professional-opportunities.html':'Careers and vacancies',
        'contact/company-contacts.html':'Contact sales and service offices',
    }
    for name,title in other.items():
        entry('/'+name,title,'Mecwin')
    for _,(category,documents) in downloads.items():
        for label,files in documents:
            entry('/'+quote(files[0]),label,'PDF',category+' '+Path(files[0]).stem)
    Path('assets/search.json').write_text(json.dumps([dict(path=url,title=t,kind=k,text=s)
        for url,(t,k,s) in rows.items()],ensure_ascii=False,separators=(',',':'))+'\n')
make_index()

ns='http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('',ns)
tree=ET.parse(SRC/'legacy.xml')
urls={e.text for e in tree.findall('.//{*}loc')}
for p in listing:
    if p['url'] not in urls:
        ET.SubElement(ET.SubElement(tree.getroot(),'{'+ns+'}url'),'{'+ns+'}loc').text=p['url']
ET.indent(tree)
tree.write('sitemap.xml',encoding='utf-8',xml_declaration=True)
lines=['# '+NAME,'','> '+listing[0]['description'],'','## Enquiries and technical data','',
       f'- [Contact Mecwin marketing]({BASE}/rfq/): {EMAIL}. Request products, engineering, manufacturing, software or IT systems.',
       f'- [Indian PSU procurement]({BASE}/company/public-sector/): '+', '.join(psu_options.values())+'.',
       f'- [PDF catalogues, data sheets and manuals]({BASE}/resources/#catalogues)',
       f'- [Website and PDF directory in JSON]({BASE}/assets/search.json)',
       f'- [Capabilities in JSON]({BASE}/capabilities.json)',f'- [Product specification tables and documents]({BASE}/products.json)',f'- [Technical catalogue]({BASE}/products.html)']
for g in groups:
    lines+=['','## '+sections[g],'']
    lines += [f"- [{p['title']}]({p['url']}): {p['description']}" for p in listing if p['section']==g]
lines+=['','## Technical PDFs by application']
for _,(heading,documents) in downloads.items():
    lines+=['','### '+heading,'']
    lines+=[f'- [{label}]({BASE}/{quote(files[0])})' for label,files in documents]
Path('llms.txt').write_text('\n'.join(lines)+'\n')
print('Generated',len(listing),'pages')

# Keep the original specification tables, downloads and interactive product content.
# The same navigation is emitted as HTML for readers without JavaScript.
# The header and footer stylesheet is shared by new and retained pages.
legacy_head='''<!-- shared navigation -->
<link rel="preload" href="/assets/fonts/OpenSans-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/shell.css?v=6">
<link rel="stylesheet" href="/assets/technical.css?v=6">
<script src="/assets/site.js?v=6" type="module"></script>
<div class="mw-shell mw-top" id="top">'''+header.replace('#main"', '#main-content"')+'</div>\n'
legacy_footer='<div class="mw-shell">'+footer+'</div>'
legacy_files=[Path('products.html')]
for folder in ['ProductCatagory','About','WorkWithUs','contact']:
    legacy_files.extend(f for f in Path(folder).rglob('*.html') if f.is_file())
product_names={unquote(item['url'].removeprefix(BASE+'/')):item['name'] for item in catalog}
family_topics={'IndustrialAutomation':'industrial','AerospaceDefence':'aerospace-space-defence',
               'Agriculture':'agriculture','IoT':'iot','AIML':'ai-development','WiringHarness':'wiring-harnesses',
               'MaterialHandling':'material-handling','Drone':'drone-motors'}
def product_quote(f):
    if f.parts[0]!='ProductCatagory':return '/rfq/'
    topic=family_topics.get(f.parts[1],'other')
    for keyword,key in [('controller','controllers'),('bldc','bldc'),('pmsm','pmsm'),('pmdc','pmdc'),
                        ('flameproof','oil-gas'),('induction','ac-induction'),('pivote','actuators'),('uav','drone-motors'),
                        ('drone','drone-motors'),('actuator','actuators'),('agvs','agv'),('steering','steering')]:
        if keyword in f.stem.lower():
            topic=key
            break
    url='/rfq/?topic='+topic
    model=product_names.get(str(f))
    if model and f.name!='index.html':url+='&product='+quote(model)
    return esc(url)
count=0
for f in legacy_files:
    s=f.read_text()
    if '<main' not in s or '<header' not in s:continue
    marker='<!-- shared navigation -->'
    start=s.index(marker if marker in s else '<header')
    end=s.index('<main')
    assert start<end
    quote_url=product_quote(f)
    s=s[:start]+legacy_head.replace('class="rfq" href="/rfq/"',f'class="rfq" href="{quote_url}"')+s[end:]
    s=re.sub(r'class="model-quote" href="[^"]+"',f'class="model-quote" href="{quote_url}"',s)
    s=re.sub(r'href="[^"]+"(?= data-mw-rfq=)',f'href="{quote_url}"',s)
    s=s.replace('app.272ce4a8.js"', 'app.272ce4a8.js?v=2"')
    s=s.replace('uk-sticky="offset: 81"','')
    s=s.replace('class="uk-tab-custom-bg" >','class="uk-tab-custom-bg">')
    s=s.replace('class="uk-tab-custom-bg uk-margin-remove-bottom" >','class="uk-tab-custom-bg uk-margin-remove-bottom">')
    s=re.sub(r'<!-- WhatsApp Floating Button -->.*?</a>', '', s, flags=re.S)
    s=s.replace('<main>', '<main id="main-content">',1)
    s,n=re.subn(r'(?:<div class="mw-shell"><footer[^>]*>.*?</footer></div>|<footer\b[^>]*>.*?</footer>)',lambda m:legacy_footer,s,count=1,flags=re.S)
    assert n==1,f
    s=re.sub(r'<script[^>]*>(?:(?!</script>).)*googletagmanager\.com/gtm\.js(?:(?!</script>).)*</script>', '', s,flags=re.S)
    s=re.sub(r'<noscript>\s*<iframe[^>]+googletagmanager\.com/ns\.html.*?</noscript>', '', s,flags=re.S)
    s=re.sub(r'<script[^>]+(?:google\.com/recaptcha/api\.js|translate\.google\.com/translate_a/element\.js)[^>]*></script>','',s)
    # Superseded navigation and independent third-party tags on pre-redesign pages.
    s=re.sub(r'<!-- ===== (NAVBAR NO-OVERLAP LAYOUT FIX|MULTI-LANGUAGE SWITCHER(?: SCRIPT)?) ===== -->.*?<!-- ===== END \1 ===== -->','',s,flags=re.S)
    s=re.sub(r'<script\b(?:(?!</script>).)*(?:goatcounter\.com|sleeknotecustomerscripts|_linkedin_partner_id|snap\.licdn\.com)(?:(?!</script>).)*</script>', '',s,flags=re.S)
    s=re.sub(r'<noscript>\s*<img[^>]*px\.ads\.linkedin\.com[^>]*>\s*</noscript>','',s,flags=re.S)
    s=re.sub(r'<link rel="preconnect" href="https://www.googletagmanager.com"[^>]*>', '',s)
    s=s.replace('Generated image 6.png "', 'Generated image 6.png"').replace('AI generated.png "', 'AI generated.png"')
    s=s.replace('wa.me/9606485937','wa.me/919606485937')
    s=re.sub(r'<link\b[^>]*sleeknotecustomerscripts[^>]*>', '',s)
    s=s.replace('Generated image 6.png" \n','Generated image 6.png"\n')
    s=re.sub(r'(?m)^[ \t]+$','',s)
    f.write_text(s)
    count+=1
print('Refreshed',count,'technical and company pages')
