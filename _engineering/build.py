"""Compile the public pages using Python 3.10+ and no external dependencies."""
import json
import os
import re
import xml.etree.ElementTree as ET
from html import escape as esc
from pathlib import Path
from urllib.parse import quote, unquote

import motor_catalogues
import buyer_guides
import knowledge
import discovery
import portfolio
import applications
import technical_paths
import inner
import evaluation
import workshop
import specialist
import documents as library_records

SRC = Path(__file__).resolve().parent
os.chdir(SRC.parent)
BASE = 'https://mecwinindia.com'
EMAIL = 'marketing@mecwinindia.com'
NAME = 'Mecwin Technologies India Pvt. Ltd.'
ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'
sections = {
    'industries':'Industries', 'products':'Products', 'technologies':'Motor Technologies',
    'services':'Engineering Services', 'digital':'Software, IoT & AI/ML', 'facilities':'Capabilities & Facilities', 'company':'Company',
    'equipment':'Material Handling Applications', 'resources':'Engineering Resources'
}
intro = {
    'industries':'Find motors, controllers, actuators and wiring harnesses for your equipment. Review the operating conditions, tests and records that matter in your industry.',
    'products':'Browse Mecwin motors, controllers, actuators and wiring harnesses by industry. Find a model or discuss your machine with an engineer.',
    'technologies':'Compare six motor designs by operating principle, power supply and control method. See how each works and what to check before specifying a motor.',
    'services':'Explore Mecwin engineering services for OEMs, from motor and mechanical design to rapid prototyping, controllers, CNC machining and PCB development.',
    'digital':'Mecwin builds custom software, connects industrial equipment and develops AI applications. We also supply IT equipment and set up training labs.',
    'company':'Meet Mecwin and find engineering, manufacturing and sourcing contacts for your project.',
    'equipment':'Choose the machine or function to review drive sizing and prepare an application-specific enquiry.',
    'resources':'Find Mecwin drawings, catalogues, motor calculations and engineering examples. Prepare an OEM supplier review for the US, UK or European Union.'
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
    image=('harnesses/' if parent=='wiring-harnesses' else 'ranges/')+photo
    assert k not in pages and Path(f'assets/{image}.webp').exists(),k
    pages[k]=dict(group='products',title=title,img=image,description=description,detail=detail,inputs=inputs,related=related.split())
    divisions[parent].append(k)
    family[k]=parent
    records[k]=items.split()
assert set(technologies)==set(groups['technologies'])
for k in technologies:
    pages[k]['img']='sections/'+k
    pages[k]['related']=technologies[k]['related']
    pages[k]['browser_title']=pages[k]['title'].split(' (')[0]
paths = {k:f"/{v['group']}/{k}/" for k,v in pages.items()}
paths.update({g:f'/{g}/' for g in sections})
paths.update(home='/',rfq='/rfq/',privacy='/privacy/')
paths['facilities']=paths['capabilities']
names = {k:v['title'] for k,v in pages.items()} | sections | dict(home='Home',rfq='Request a quote',privacy='Website privacy')
for key,(title,_,image,_) in knowledge.GUIDES.items():
    assert key not in paths and Path('assets',image+'.webp').is_file()
    paths[key] = '/resources/'+key+'/'
    names[key] = title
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
downloads_link='<a href="/resources/#catalogues">PDF catalogues</a>'
contact_links='<a href="/contact/company-contacts.html">Contact us</a><a href="/WorkWithUs/professional-opportunities.html">Work with us</a>'
shop='''<a href="https://www.mecwinstore.com/" class="shop"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M1 3h3l3 13h13l2-9H6M9 20a1 1 0 1 0 0 .1M19 20a1 1 0 1 0 0 .1"/></svg>Mecwin store</a>'''
search_icon='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 6 6"/></svg>'
search_panel=f'''<dialog class="finder" id="finder" aria-labelledby="search-title">
  <div class="finder-heading"><h2 id="search-title">Search Mecwin</h2>
  <button class="dismiss" aria-label="Close search" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg></button></div>
  <form role="search" action="/products.html">{search_icon}
    <input autofocus type="text" role="searchbox" enterkeyhint="search" placeholder="Product, service or model" aria-label="Search products, services and PDFs" maxlength="100" autocomplete="off">
  </form>
  <p role="status" class="match-count"></p>
  <div class="matches"></div>
  <div class="finder-links"><a href="/products.html">Technical index</a>{link("quality")}{downloads_link}<a href="/contact/company-contacts.html">Contact us</a></div>
</dialog>'''
# Shared line icons use paths only, so links work on every route and without scripts.
icons={
    'arrow':'<path d="M3 12h17m-7-7 7 7-7 7"/>',
    'ne':'<path d="M5 19 19 5M5 5h14v14"/>',
    'file':'<path d="M5 2H14L19 7V22H5ZM14 2V7H19M9 12H15M9 16H15"/>',
    'download':'<path d="M4 15v5h16v-5M12 3v12m-5-5 5 5 5-5"/>',
    'play':'<circle cx="12" cy="12" r="9.5"/><path d="M10 8l6 4-6 4z"/>',
    'plus':'<path d="M4 12h16M12 4v16"/>',
    'gauge':'<path d="M3 18a10 10 0 1 1 18 0H3ZM12 14l5-6"/><circle cx="12" cy="14" r="1.5"/>',
    'globe':'<circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.5" ry="10"/><path d="M2 12h20"/>',
}
def icon(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{icons[k]}</svg>'

def technology_grid(quick=True):
    action=f'<span>Explore Technology {ARROW}</span>' if quick else ''
    return '<div class="technology-grid">'+''.join(
        f"""<a {f'data-tech="{k}" ' if quick else ''}href="{paths[k]}"><img src="/assets/sections/{k}.webp" width="174" height="126" loading="lazy" alt="">
        <span><strong>{esc(tech['finder'])}</strong><small>{esc(tech['subtitle'])}</small>{action}</span>{'' if quick else ARROW}</a>"""
        for k,tech in technologies.items())+'</div>'
def dropdown(title,content,style='links',bottom=''):
    return f'<details><summary>{title}</summary><div class="mega {style}"><div class="mega-inner">{content}</div>{bottom}</div></details>'
def shortcuts(*items):
    return '<div class="consult">'+''.join(items)+'</div>'

programmes=json.loads((SRC/'programmes.json').read_text())
primary_markets=list(portfolio.INDUSTRIES)
engineering=programmes['services']
digital=programmes['digital']
service_intro='OEMs can choose a single service or work with Mecwin from design through prototype testing.'
assert set(primary_markets) | {'off-highway'} == set(groups['industries'])
for area in ['services','digital','facilities']:
    assert groups[area]==list(programmes[area])

directories=discovery.Directories(pages, divisions, programmes['industries'], technologies, paths, names, ARROW)

quality_areas=[
    ('management','Quality management'), ('certifications','Certifications & approvals'),
    ('aerospace','Aerospace quality'), ('inspection','Inspection & metrology'),
    ('traceability','Traceability & documentation'), ('environment','Environment, health & safety')
]
def service_asset(key):
    return 'services/'+key if key in engineering else pages[key]['img']

def service_image(key, lazy):
    loading=' loading="lazy"' if lazy else ''
    size=' width="512" height="512"' if key in engineering else ''
    return f'<img src="/assets/{service_asset(key)}.webp"{size} alt=""{loading}>'

def visual_grid(group):
    html=''
    for key in groups[group]:
        if group in ('services','digital'):
            item=programmes[group][key]
            img=service_image(key, lazy=True)
            label=f'<strong>{esc(item["label"])}</strong><small>{esc(item["summary"])}</small>'
        else:
            img=f'<img loading="lazy" src="/assets/{pages[key]["img"]}.webp" alt="">'
            label=esc('Precision Machining' if key=='cnc-machining' else names[key])
        html+=f'<a href="{paths[key]}">{img}<span>{label}</span>{ARROW}</a>'
    return f'<div class="visual-grid {group}">{html}</div>'

def request(topic,purpose):
    return '/rfq/?topic='+topic+'&product='+quote(purpose)

def area_menu(group,title,bottom=''):
    overview=f'<a class="area-title" href="{paths[group]}">{esc(names[group])} {ARROW}</a>'
    return dropdown(title,overview+visual_grid(group),'areas',bottom)

product_menu=dropdown('Products &amp; Industries',portfolio.menu(directories,link,icon),'portfolio')
digital_menu=area_menu('digital',esc(names['digital']),shortcuts(
    '<a href="/digital/iot/#demo">Pump monitoring demo</a>',
    '<a href="/ProductCatagory/AIML/index.html">AI &amp; robotics labs</a>',
    link('public-sector','PSU procurement'),'<a href="/rfq/?topic=digital">Request a proposal</a>'))
standards=''.join(f'<a href="{paths["quality"]}#{anchor}">{esc(label)}</a>'
                  for anchor,label in quality_areas)
def capability_group(key, title, entries):
    # The section title is a direct link at every width. On phones the adjacent
    # button expands the same list used in the three-column desktop menu.
    return f'''<div class="cap-group">
        <div class="cap-title"><a href="{paths[key]}">{esc(title)} {ARROW}</a>
        <button type="button" aria-label="{esc(title)} links" aria-expanded="false" aria-controls="cap-{key}">{icon('plus')}</button></div>
        <div id="cap-{key}" class="cap-list">{entries}</div></div>'''

service_links=''.join(f'<a href="{paths[key]}">{service_image(key, True)}{esc(item["label"])}</a>'
                      for key,item in engineering.items())
facility_links=''.join(link(key,'CNC machining' if key=='cnc-machining' else names[key].capitalize())
                       for key in groups['facilities'])
capabilities_menu=dropdown('Capabilities',
    capability_group('services','Engineering Services',service_links)+
    capability_group('capabilities','Manufacturing Facilities',facility_links)+
    capability_group('quality','Quality & Certifications',standards+
        '<a href="/company/quality/#documents">Quality documents</a><a href="/company/quality/#security">Customer IP protection</a>'),
    'capabilities',shortcuts(link('oem-manufacturing'),'<a href="/company/capabilities/#tour">Factory tour</a>',
    link('engineering-records','Sample inspection records'),
    f'<a href="{esc(request("quality","Supplier audit"))}">Request a supplier audit</a>',
    '<a href="/rfq/?topic=services">Discuss a project</a>'))

technology_menu=dropdown('Motor Technologies',
    '<a class="area-title" href="/technologies/">Motor technologies '+ARROW+'</a>'+technology_grid(quick=False),
    'tech',shortcuts('<a href="/technologies/#compare">Compare two motors</a>',
    '<a href="/resources/motor-selection/#torque">Torque calculator</a>',link('electrical-design','Motor design')))
torque_link='<a href="/resources/motor-selection/#torque">Shaft torque calculator</a>'
resources_menu=dropdown('Resources',
    '<div class="menu-group">'+downloads_link+'<a href="/products.html">Model index</a>'+
    link('motor-selection','Motor selection guide')+torque_link+link('resources','Engineering knowledge centre')+'</div>'+
    '<div class="menu-group">'+link('engineering-records','Engineering records')+link('application-examples','Application examples')+
    link('quality','Quality & certification records')+link(knowledge.SUPPLIER,'Supplier qualification')+
    '<a href="/About/Mecwin/Warranty.html">Warranty terms</a></div>',
    'resources',shortcuts(link('international','International enquiries'),'<a href="/contact/company-contacts.html">Service &amp; support</a>'))
company_menu=dropdown('Company','<div class="menu-group">'+link('company')+link('about')+link('international')+
    link('public-sector','Indian public sector')+'<a href="/About/Mecwin/CsrActivities.html">Community</a></div>'+
    '<div class="menu-group">'+contact_links+'<a href="/resources/#catalogues">Manuals &amp; catalogues</a>'+
    '<a href="/company/public-sector/#scope">IT &amp; project procurement</a>'+shop+'</div>'+
    f'''<a class="team-link" href="/company/capabilities/#tour">
    <img src="/images/Our%20People.webp" width="1024" height="500" alt="" loading="lazy">
    <span>Inside Mecwin <small>Bengaluru factory tour</small></span>{icon("play")}</a>''','links company-menu')
phone_icon='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3H4Q2 3 3 8q3 10 13 13 5 1 5-1v-4l-5-2-2 2Q10 14 8 10l2-2Z"/></svg>'
mail_icon='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="1"/><path d="m3 6 9 7 9-7"/></svg>'
header=f'''<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <div class="utility"><div>
    <a class="sales-line" href="tel:+916364592495">{phone_icon}+91 63645 92495</a>
    <a class="email-line" href="mailto:{EMAIL}">{mail_icon}{EMAIL}</a>
    <a class="global-link" href="/company/international/">{icon('globe')}Global sales</a>
    <a href="/contact/company-contacts.html">Contact us</a>
    {resources_menu}
    <a href="/products.html" class="find" aria-label="Search Mecwin" aria-haspopup="dialog">{search_icon}<span>Search</span></a>
  </div></div>
  <div class="mast-row">
    <a href="/" class="brand"><span><img class="logo" src="/images/logoC.png" width="150" height="60" alt="Mecwin"></span></a>
    <button type="button" class="menu" aria-expanded="false" aria-controls="nav" aria-label="Toggle menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 5h20M2 12h20M2 19h20"/></svg></button>
    <nav aria-label="Main navigation" id="nav">
      {product_menu}
      {technology_menu}
      {capabilities_menu}
      {digital_menu}
      {company_menu}
      <div class="mobile-links">
        {link('resources','Resources')}{downloads_link}<a href="/resources/motor-selection/#torque">Torque calculator</a>
        <a href="/contact/company-contacts.html">Contact us</a>{link("international","Global sales")}
        {link('public-sector','PSU enquiries')}<a href="tel:+916364592495">Sales +91 63645 92495</a>
      </div>
    </nav>
    <a class="rfq" href="/rfq/">Request a quote {icon('ne')}</a>
  </div>
  <noscript><style>
    @media(max-width:1199px){{
      .mw-top,body>.masthead{{position:static}}
      .masthead{{flex-wrap:wrap;height:auto;padding-top:10px}}
      .masthead .menu{{display:none}}
      .masthead nav{{display:block;position:static;order:2;flex:0 0 100%;padding:0;max-height:none;box-shadow:none}}
      .masthead .cap-title button{{display:none}}
      .masthead .cap-group .cap-list{{display:flex}}
    }}
  </style></noscript>
</header>{search_panel}'''
footer=f'''<footer class="directory"><div class="wrap">
<div class="footer-intro"><a href="/"><img src="/images/logoC.png" width="133" height="53" loading="lazy" alt="Mecwin home"></a>
<div>{link('international','International sales')}<a href="/contact/company-contacts.html">Contact us</a><a href="/rfq/">Request a quote {icon('ne')}</a></div></div>
<div class="columns">
<div><strong>Corporate Office</strong><p>2/106, 3rd Floor, Kassia Udyog Bhawan, 17th Cross, Service Road, Vijayanagar, Magadi, Bengaluru 560040, India</p><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><strong>Manufacturing</strong><p>Mecwin Infinity Tech Park, #42/2, opposite Machohalli Lake, K.G. Lakkenahalli Road, Bengaluru North 560091, India</p><a href="/company/capabilities/">Facilities &amp; capabilities</a></div>
<div><strong>United Kingdom</strong><p>12 Amber Close, Rugby CV22 5GE, United Kingdom</p><a href="tel:+447404031886">+44 74040 31886</a><a href="mailto:sales@mecwinindia.com">sales@mecwinindia.com</a></div>
<div><strong>US Representative</strong><p>Indus USA Inc, 18510 Green Land Way, Ste E, Houston, TX 77084, USA</p><a href="tel:+12814590111">+1 281 459 0111</a><a href="mailto:info@indus-usa.com">info@indus-usa.com</a></div>
<div><strong>Sales &amp; Service</strong><a href="tel:+916364592495">Sales +91 6364592495</a><a href="tel:+919741229797">Service +91 9741229797</a><a href="https://wa.me/919606485937">WhatsApp</a>{link('rfq')}{link('public-sector','PSU enquiries')}<strong class="additional">Product finder</strong>{link('products','Products & industries')}<a href="/products.html">Find a model</a></div></div>
<div class="foot-links">{link('industries')}{link('products')}{link('technologies')}{link('services')}{link('digital')}{link('resources')}<a href="/products.html">Technical index</a>{link("quality")}{downloads_link}<a href="/About/Mecwin/Warranty.html">Warranty terms</a></div>
<div class="legal">© {NAME} <span>{link('privacy','Privacy')} · <a href="/About/Mecwin/Privacy/index.html">App privacy</a> · <a href="/privacy/#preferences">Cookie settings</a> · <a href="https://www.linkedin.com/company/102040230/">LinkedIn</a> · <a href="https://www.facebook.com/profile.php?id=61574735027705">Facebook</a> · <a href="/sitemap.xml">Sitemap</a></span></div></div></footer>'''
cutouts = 'steering automated actuator motors control harness drone pmsm flame cut motor solar pmdc bldc'.split()
def picture(img,alt='',eager=False):
    return f'<img class="{"studio" if img in cutouts or img.startswith(('ranges/','sections/')) else "photo"}" src="/assets/{img}.webp" alt="{esc(alt)}" loading="{"eager" if eager else "lazy"}" fetchpriority="{"high" if eager else "auto"}">'
def tiles(keys,images=False):
    items=''
    for k in keys:
        p=pages[k]
        media=picture(p['img']) if images else ''
        items+=f'<a href="{paths[k]}">{media}<div><h3>{esc(names[k])} {ARROW}</h3><p>{esc(p["description"])}</p></div></a>'
    return '<div class="tiles">'+items+'</div>'
def next_steps(keys):
    return '<div class="wrap buyer-links">'+''.join(link(key) for key in keys)+'</div>'

def equipment_target(key):
    filters={
        'traction':'Drive wheels', 'pallet-trucks':'Drive wheels',
        'steering':'Steering motors', 'agv':'AGV & hub drives','amr':'AGV & hub drives',
        'lift-drives':'Actuators & other'
    }
    family_name=filters.get(key)
    if not family_name:
        return link('material-handling','Compare drive wheels and actuators')
    return compare_family(family_name)

def compare_family(family_name):
    assert family_name in motor_catalogues.HANDLING['guidance']
    destination=paths['material-handling']+'?family='+quote(family_name)+'#model-finder'
    return btn(destination,'Compare '+family_name.lower(),'text')

def equipment_index():
    families=[
        ('Warehouse trucks','forklifts pallet-trucks stackers reach-trucks'),
        ('Travel, steering and lifting','traction steering lift-drives hydraulic-pumps'),
        ('Automation and mobile machinery','agv amr conveyors auxiliary')
    ]
    return '<div class="equipment-index">'+''.join(
        f'<div><h3>{label}</h3>'+''.join(link(key) for key in keys.split())+'</div>'
        for label,keys in families)+'</div>'

def cta(key):
    return f'''<section class="cta team-cta"><div class="wrap row">
    <div class="team"><img src="/images/Our%20People.webp" width="1024" height="500"
    alt="Mecwin colleagues reviewing a machined component" loading="lazy">
    <div><div class="kicker">Bengaluru, India</div><h2>Discuss your project with Mecwin</h2></div></div>
    {btn('/rfq/?topic='+key,'Request a quote')}</div></section>'''
def contact():
    return '''<div class="regions"><div><h3>United States</h3><p>Houston representative<br><a href="tel:+12814590111">+1 281 459 0111</a></p></div>
    <div><h3>United Kingdom &amp; Europe</h3><p>Rugby, UK<br><a href="tel:+447404031886">+44 74040 31886</a></p></div>
    <div><h3>India &amp; global enquiries</h3><p>Bengaluru headquarters<br><a href="tel:+916364592495">+91 6364592495</a></p></div></div>'''
def service_cards(records,subheading,lazy=True):
    rows=[]
    for key,item in records.items():
        rows.append(f'''<a href="{paths[key]}">{service_image(key, lazy)}
            <div><{subheading}>{esc(item['label'])}</{subheading}>
            <p>{esc(item['summary'])}</p>{icon('ne')}</div></a>''')
    return '<div class="offer-index service-list">'+''.join(rows)+'</div>'

def service_directory(on_home=False):
    heading,subheading=('h2','h3') if on_home else ('h1','h2')
    action=f'<a href="{paths["services"]}">Explore all services {ARROW}</a>' if on_home else btn('/rfq/?topic=services','Request a quote')
    return f'''<section class="service-directory" aria-labelledby="services-title">
        <div class="service-heading"><{heading} id="services-title">Engineering Services</{heading}>{action}</div>
        <p class="service-lead">{esc(service_intro)}</p>
        {service_cards(engineering,subheading,lazy=on_home)}
    </section>'''

def engineering_hub():
    return f'''<div class="wrap engineering-hub"><div class="breadcrumbs">{link('home')} / Engineering Services</div>
        {service_directory()}
        <section class="pair"><div><h2>Connect existing equipment</h2>
        <p>Bring pump readings to a service team or integrate machine alarms with a plant control room.</p>
        {link('digital')}</div>
        <div><h2>Move from prototype to production</h2>
        <p>Plan tooling, first article inspection and pilot quantities for a drawing-based order.</p>
        {link('oem-manufacturing')}</div></section></div>
        <section class="cta"><div class="wrap row"><div><h2>Need more than one service?</h2>
        <p>Select the services you need in one enquiry. Include your project stage, expected quantities and target dates.</p></div>
        {btn('/rfq/?topic=services','Discuss your project')}</div></section>'''

def motor_cutaway():
    # The markers are positioned against the full illustration, independent of the hero crop.
    parts=[
        ('Stator windings','Current in the copper coils creates a magnetic field. The winding design affects the speed and torque available from your supply.',
         'Share your supply voltage and how long the motor runs under load.'),
        ('Rotor','The magnetic field acts on the rotor to turn the shaft. The inertia of the rotor and the driven load affects how quickly they can accelerate.',
         'Specify the load inertia, target speed and time available to reach it.'),
        ('Output shaft','The shaft transfers torque to the machine. A pulley can also pull sideways on the shaft and load the bearings.',
         'Send the coupling or pulley dimensions and any radial or axial loads.'),
    ]
    pins=notes=''
    for number,(name,description,hint) in enumerate(parts,1):
        pins+=f'''<button type="button" class="point" aria-label="{number}. {name}" aria-pressed="{str(number==1).lower()}" aria-controls="part-{number}">{number}</button>'''
        notes+=f'''<div id="part-{number}"{'' if number==1 else ' hidden'}><h3>{name}</h3>
        <p>{description}</p><p><strong>For your enquiry</strong> {hint}</p></div>'''
    return f'''<dialog id="cutaway" aria-labelledby="cutaway-title">
    <div class="cutaway-top"><h2 id="cutaway-title">Inside the motor</h2>
    <form method="dialog"><button aria-label="Close motor illustration" autofocus>{icon('plus')}</button></form></div>
    <div class="cutaway-body"><div class="cutaway-image">
        <img src="/assets/motor-detail.webp" width="1942" height="809" alt="Illustrative cutaway of a motor. Select a numbered part for design guidance.">{pins}
    </div><div class="cutaway-copy"><div class="part-notes" aria-live="polite" aria-atomic="true">{notes}</div>
    <a class="text" href="/technologies/#compare">Compare motor designs {ARROW}</a></div></div>
    </dialog>'''

def workshop_notes():
    # Both descriptions and links remain usable in the absence of scripting.
    steps=[
        ('Design', '/images/Our%20People.webp', 'Mecwin colleagues discussing a machined component',
         'It starts with your machine',
         'What does it move? How often does it start? How much room is there for the motor? These are the questions we ask before we draw the first part.',
         'Bring a sketch or a finished drawing. We can work through the load, the mounting points and the controller together.',
         'oem-manufacturing', 'Plan a build'),
        ('Machining', '/assets/works/turning.webp', 'CNC turning equipment on the Mecwin factory floor',
         'Where the shaft meets the bearing',
         'A few dimensions on a shaft drawing tell us how the bearing will sit and how the motor will connect to your machine.',
         'We check the fit, tolerances and surface finish on the drawing before we plan the machining and inspection steps.',
         'cnc-machining', 'See CNC machining'),
        ('Testing', '/assets/works/testing.webp', 'Motor test equipment at Mecwin in Bengaluru',
         'What happens under load?',
         'A motor can spin freely on a bench and still struggle to start your conveyor. The load at start-up matters as much as the running speed.',
         'Tell us how the load changes over a shift. We can agree which operating points to test and what to record.',
         'testing-validation', 'Explore testing')
    ]
    controls=stories=''
    for index,(label,image,alt,title,lead,detail,key,action) in enumerate(steps,1):
        controls+=f'<button type="button" aria-pressed="{str(index==1).lower()}" aria-controls="build-{index}">{label}</button>'
        stories+=f'''<article id="build-{index}" class="factory-story">
        <figure><img loading="lazy" src="{image}" alt="">
        <figcaption>{esc(alt)}<span aria-hidden="true">0{index} / 03</span></figcaption></figure>
        <div><h3>{esc(title)}</h3><p>{esc(lead)}</p><p>{esc(detail)}</p>
        <div class="actions">{btn(paths[key],action)}
        <a class="text" href="/company/capabilities/#tour">Tour the factory {icon('ne')}</a></div></div>
        </article>'''
    return f'''<section class="people"><div class="wrap">
        <div class="heading"><div><div class="eyebrow">Bengaluru, India</div><h2>Inside Mecwin</h2></div>
        <div class="steps" role="group" aria-label="Stages of a build" hidden>{controls}</div></div>
        {stories}<div class="story-index"><a class="text" href="/company/capabilities/#workshop">Read all six engineering stories {ARROW}</a></div></div></section>'''

def harness_drawing():
    """A sample drawing only. The controls, paths and text share the pin map."""
    paths=controls=description=''
    for pin,destination in enumerate((3,1,2),1):
        start,end=pin*50, destination*50
        label=f'A{pin} → B{destination}'
        description+=f'A{pin} to B{destination}. '
        route=f'M100 {start} C260 {start} 220 {end} 380 {end}'
        paths+=f'''<g id="wire-{pin}" class="wire">
        <path class="sleeve" d="{route}"/><path class="core" pathLength="1" d="{route}"/>
        <circle cx="100" cy="{start}" r="9"/><circle cx="380" cy="{end}" r="9"/>
        <text x="59" y="{start+6}">A{pin}</text><text x="421" y="{end+6}">B{destination}</text></g>'''
        controls+=f'<button type="button" aria-pressed="false" aria-controls="wire-{pin}">{label}</button>'
    return f'''<figure class="pin-map">
        <figcaption>Harness drawing <span>Illustrative pinout</span></figcaption>
        <svg viewBox="0 0 480 200" role="img" aria-label="Example connections. {description.strip()}">
        <defs><g id="socket">
            <path d="M31 19H93L101 27V173L93 181H31Z M39 27H84V173H39Z M18 48H31M18 53H31M18 98H31M18 103H31M18 148H31M18 153H31M39 75H84M39 125H84"/>
            <path d="M44 19V10H79V19M44 181V190H79V181M17 34V166M24 33V167"/>
        </g></defs>
        <use href="#socket"/><use href="#socket" transform="translate(480 0) scale(-1 1)"/>
        {paths}</svg>
        <div role="group" aria-label="Trace a wire" hidden>{controls}</div>
        </figure>'''

def home():
    cards=''
    for key in directories.families:
        title=esc(portfolio.FAMILIES[key])
        cards+=f'''<article class="product-preview">
        <a class="card" href="{paths[key]}"><div class="plate">{picture(pages[key]['img'])}</div><h3>{title} {icon('ne')}</h3></a>
        <a class="pin" data-family="{key}" href="{paths[key]}" aria-label="Quick view of {title}" title="Quick view">{icon('plus')}<span>Quick view</span></a></article>'''
    featured=primary_markets
    markets=''
    for k in featured:
        markets+=f'''<a class="market" href="{paths[k]}">{picture(pages[k]['img'])}
        <span>{esc(names[k])}</span>{icon('arrow')}</a>'''
    spotlights=''.join(f'''<div class="sector-photo" aria-hidden="true">{picture(pages[k]['img'])}
        <div><strong>{esc(names[k])}</strong><p>{esc(discovery.APPLICATIONS[k])}</p></div></div>''' for k in featured)
    return f'''<section class="hero" aria-label="Mecwin highlights" aria-roledescription="carousel">
    <div class="story" data-story>
        <img class="hero-photo" src="/assets/motor-detail.webp" width="1942" height="809" fetchpriority="high" alt="Illustration of the copper windings and shaft inside an electric motor">
        <div class="wrap"><div class="eyebrow">Mecwin Technologies India</div>
        <h1>Electric motors and motion systems for equipment manufacturers</h1>
        <p>Bring us a drawing or a duty cycle. Our Bengaluru team designs, builds and tests motors, controllers, actuators and wiring harnesses for your machine.</p>
        <div class="actions">{btn(paths['products'],'Products & industries')}
        <a class="tour-link" href="/company/capabilities/#tour"><span class="film">{icon('play')}</span>
        <span>Factory tour<small>Bengaluru · 1:03</small></span></a></div></div>
        <div class="wrap inspect"><button hidden type="button" aria-haspopup="dialog" aria-controls="cutaway">
        <svg class="leader" aria-hidden="true" viewBox="0 0 160 100"><path d="M160 90H95L21 16"/><circle cx="21" cy="16" r="12"/><circle cx="21" cy="16" r="5"/></svg>
        {icon('plus')} Inside the motor</button></div>
    </div>
    <div class="story" data-story hidden>
        {picture('markets/scene-0')}
        <div class="wrap"><div class="eyebrow">Aerospace &amp; space</div>
        <h2>Motion systems<br>for aircraft</h2>
        <p>Explore compact motors, actuators and harnesses for ventilation, positioning and onboard equipment.</p>
        <div class="actions">{btn(paths['aerospace-space-defence'],'Explore aerospace')}{btn(paths['aerospace-motors'],'View motors','ghost')}</div></div>
    </div>
    <div class="story" data-story hidden>
        {picture('digital')}
        <div class="wrap"><div class="eyebrow">Software, IoT &amp; AI/ML</div>
        <h2>From a sensor<br>to a service call</h2>
        <p>Follow a pump fault from a change in motor current to a maintenance decision in our interactive example.</p>
        <div class="actions">{btn('/digital/iot/#demo','Try the demo')}{btn(paths['digital'],'IT services','ghost')}</div></div>
    </div>
    <div class="story-controls wrap" hidden>
        <div class="chapters" role="group" aria-label="Choose a highlight">
        <button type="button" aria-pressed="true"><b aria-hidden="true">01</b>Motion<span> systems</span></button>
        <button type="button" aria-pressed="false"><b aria-hidden="true">02</b>Aerospace</button>
        <button type="button" aria-pressed="false"><b aria-hidden="true">03</b>Software<span> &amp; IoT</span></button>
        </div>
        <button class="prev-story" type="button" aria-label="Previous highlight">{icon('arrow')}</button>
        <button class="next-story" type="button" aria-label="Next highlight">{icon('arrow')}</button>
        <span class="story-status" aria-live="polite" aria-atomic="true"></span>
    </div></section>
    {motor_cutaway()}
    <dialog class="tour-viewer" aria-labelledby="tour-title">
        <div class="cutaway-top"><h2 id="tour-title">Inside our Bengaluru factory</h2>
        <form method="dialog"><button aria-label="Close factory tour" autofocus>{icon('plus')}</button></form></div>
        <video playsinline controls muted preload="none" aria-label="Silent factory photo tour" aria-describedby="tour-summary" src="/assets/works/bengaluru.mp4"></video>
        <div><p id="tour-summary">A silent photo tour from press tooling and shaft machining to motor assembly, balancing and electrical testing.</p>
        <a class="text" href="/company/capabilities/#tour">View facilities {ARROW}</a></div>
    </dialog>
    <section class="applications"><div class="wrap">
        <div class="heading"><h2>Explore by industry</h2><a class="text" href="/industries/">View all {icon('arrow')}</a></div>
        <div class="industry-index"><div class="sector-photos">{spotlights}</div>
        <nav class="markets" aria-label="Featured industries">{markets}</nav></div>
    </div></section>
    <section class="wrap product-range" id="products">
        <div class="heading"><h2>Product families</h2><a class="text" href="/products/">All products {icon('arrow')}</a></div>
        <div class="products">{cards}</div>
        <nav class="product-paths" aria-label="Other products and services">
        {link('drone-motors','Drone motors')}{link('agriculture','Solar pumping')}{link('material-handling','Drive wheels & traction')}
        <a href="#engineering">Engineering services</a><a href="/products.html">Find a model {icon('arrow')}</a>
        </nav>
    </section>
    <section class="technology-story"><div class="wrap factory-story">
        <div><div class="eyebrow">Motor technologies</div>
        <h2>Which motor fits your application?</h2>
        <p>Compare six motor designs by supply, control method and duty. Check shaft torque at your operating speed before choosing a range.</p>
        <div class="actions">{btn('/technologies/#compare','Compare technologies')}
        {btn('/resources/motor-selection/#torque','Calculate torque','text')}</div></div>
        <figure>{picture('design/assembly','Exploded view of a motor assembly showing the shaft, rotor, stator and end covers')}</figure>
    </div></section>
    {workshop_notes()}
    <div class="wrap" id="engineering">{service_directory(on_home=True)}</div>
    <section class="connected" id="digital">{picture('digital')}
        <div class="wrap"><div class="eyebrow">IT services &amp; infrastructure</div>
        <h2>{esc(names['digital'])}</h2>
        <p>Connect a factory floor, build software for field teams or equip a training centre. We work with industry, defence, public sector organisations and technical institutes.</p>
        <div class="actions">{btn(paths['digital'],'Explore IT services')}
        {btn('/rfq/?topic=digital','Request a proposal','ghost')}</div></div>
    </section>
    <section class="wrap bench">
        {harness_drawing()}
        <div><div class="eyebrow">On the shop floor</div>
        <h2>Where does each wire go?</h2>
        <p>A cable can look right and still be wired to the wrong pin. We check the path from each connector to its destination against the harness drawing.</p>
        <div class="actions">{btn('/resources/engineering-records/#harness','Inspection checklist','text')}
        {btn('/company/quality/#certifications','Quality records','text')}
        {btn(paths['wiring-harnesses'],'Explore harnesses','text')}</div></div>
    </section>
    <section class="wrap tools" aria-label="Technical resources">
        <a href="/resources/#catalogues">{icon('file')}PDF catalogues{icon('ne')}</a>
        <a href="/resources/motor-selection/#torque">{icon('gauge')}Torque calculator{icon('ne')}</a>
        <a href="/company/international/">{icon('globe')}Global OEM sourcing{icon('ne')}</a>
    </section>
    <section class="contact"><div class="wrap">
        <div><div class="eyebrow">Global sales &amp; support</div><h2>What are you building?</h2></div>
        <div class="actions"><a href="/rfq/" class="btn">Request a quote{icon('ne')}</a><a class="btn ghost" href="/contact/company-contacts.html">Contact us</a></div>
    </div></section>'''

docs={
 'aerospace-space-defence':('Defence and aerospace portfolio','Mecwin_Defence_Aerospace_Portfolio.pdf'),
 'material-handling':('Material handling motors','Mecwin Material Handling.pdf'),
 'bldc':('Standard and geared BLDC motors · 59 pages','Mecwin_Standard_BLDC_Motor_Catalogue 11_compressed.pdf'),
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
docs.update(defence=docs['aerospace-space-defence'], **{'drones-uavs':docs['drone-motors'],'off-highway':docs['material-handling']})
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
            items+=f'<li>{pdf_link(title,files[0])}{library_records.note(files[0],title)}{more}</li>'
        content+=f'<section id="{key}"><h3>{esc(heading)}</h3><ul>{items}</ul></section>'
    return f'''<section class="library" id="catalogues"><div class="row"><h2>Catalogues, datasheets and manuals</h2>
    <a href="/products.html">Technical index</a></div>
    <div class="doc-search" hidden><label for="find-pdf">Find a PDF</label>
    <input type="search" id="find-pdf" placeholder="Product or model" autocomplete="off">
    <span role="status" id="doc-count"></span></div>
    <nav class="quick-links" aria-label="PDF categories">{links}</nav>
    <p>Choose a title to download its PDF. Before ordering, confirm the current issue, model and documentation for your destination with <a href="/contact/company-contacts.html">Sales &amp; Service</a>.</p>
    <div class="download-groups">{content}</div></section>'''
catalog=json.loads(Path('products.json').read_text())['entries']
monitoring_items=[item for item in catalog if '/IoT/products/' in item['url']]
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
        ('Travel drives','Wheel diameter and ramp gradient affect the required shaft torque. Allow for peak loads as a pallet truck starts on an incline.')]),
    'process-chemical':('Pump and motor selection',[
        ('Pump types','Diaphragm, dosing, gear, progressive cavity, peristaltic and lobe pumps each impose different shaft loads.'),
        ('Drive range','Mecwin’s process pump offering covers AC induction and permanent magnet synchronous motors from 0.18 to 110 kW across the range.'),
        ('Example selection','For 50 Hz duty, the T3A631-2 catalogue entry lists 0.18 kW at 2,850 rpm in a size 63 frame. Confirm the load curve before selection.')]),
    'oil-gas':('Hazardous-area selection',[
        ('Low voltage','Choose the frame and rated output from the model data. Confirm the installation voltage, mounting and cooling arrangement.'),
        ('High voltage','For a high-voltage project in the 160 to 3,150 kW range, specify the 6 kV or 10 kV supply and starting method. Confirm design availability for the duty.'),
        ('Approval status','ATEX and PESO approvals are pending. Obtain the applicable certificate for the exact motor and site before specifying it.')]),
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
        ('Infrastructure','Review the available lift status signals with the equipment supplier before planning a monitoring installation.'),
        ('Water systems','Combine pump state, electrical data and operating schedules with remote monitoring for irrigation and water supply.')]),
    'drive-development':('Embedded software handover',[
        ('Interfaces','Document controller inputs, commands, feedback signals and the expected behaviour when communication stops.'),
        ('Bench tests','Check the agreed start, stop and load sequence. Record the board and firmware revisions alongside the results.'),
        ('Release','Define update responsibility, ownership of source files and the acceptance tests for a new revision.')]),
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
    if key not in ranges or k in ('iot','scada'):return ''
    filters={'controllers':'pumpController','drone-motors':'Drone|UAV|FPV','oil-gas':'Flameproof',
             'ac-induction':'Induction','process-chemical':'Induction','actuators':'Tipping|Scissor|Steering'}
    children=[item for item in catalog if item['url'].startswith(BASE+original[key].removesuffix('index.html'))
              and not item['url'].endswith('index.html') and re.search(filters.get(k,''),item['url'],re.I)]
    if not children:return ''
    items=''.join(f'<a href="{esc(item["url"].removeprefix(BASE))}">{esc(item["name"])}</a>' for item in children)
    title='Product details and specifications'
    return f'<section class="wrap technical"><div class="row"><h2>{title}</h2></div><div class="spec-list">{items}</div></section>'
# Illustrative RFQs, not past projects or promises of performance.
examples={
    'electrical-design': ('Conveyor motor winding','Our conveyor has a fixed 48 V supply and a 20 A controller limit. Can you compare winding options for continuous running at 1,500 rpm and short starts under load?'),
    'mechanical-design': ('A shorter actuator housing','We need to shorten an actuator housing by 15 mm while keeping the existing shaft and bolt pattern. Please review bearing loads, clearances and heat dissipation.'),
    'prototyping': ('A first functional build','We need three actuator samples for a fit and temperature test. Which parts can we machine for the first trial, and which need production materials?'),
    'precision-machining': ('A pilot batch of shafts','Please quote 20 ground shafts and a follow-on batch of 500. We need an inspection record for bearing seat diameter, runout and surface finish.'),
    'pcb-build-test': ('Controller board bring-up','We have a PCB layout and parts list for a pump controller. Please quote ten assembled boards with supply rail, communications and sensor input checks before integration.'),
    'drive-development': ('Starting under load','Our pump sometimes stalls at start-up when supply voltage drops. Can you review the inverter current limit, starting sequence and fault recovery with our motor?'),
    'skill-development': ('A lab for two training centres','We run two centres with 24 learners per batch. We need an online course portal, practical AI exercises and instructor reports. Can you quote the software, workstations and instructor training separately?'),
    'defence-psu-software': ('A maintenance portal for a PSU','We are preparing a budget estimate for an on-premises workshop application. Can you separate development, migration, user training and annual support costs, and outline how we would test the approval process?'),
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
    <label hidden class="power-unit">Power unit
      <select id="power-unit"><option value="kw">Kilowatts (kW)</option><option value="hp">Mechanical horsepower (hp)</option></select>
    </label>
    <div class="torque-tool" hidden>
      <label><span>Output power (kW)</span><input id="shaft-power" type="number" inputmode="decimal" step="any" min="0" placeholder="3"></label>
      <label>Shaft speed (rpm)<input id="shaft-speed" type="number" inputmode="decimal" step="any" min="0" placeholder="1500"></label>
      <div><strong>Running torque</strong><output for="shaft-power shaft-speed" aria-live="polite">Enter power and speed</output></div>
      <a class="btn" href="/rfq/?topic=motors">Request a motor quote</a>
    </div>
    <p class="formula">Torque (N·m) ≈ 9,549.3 × power (kW) ÷ speed (rpm). One mechanical horsepower is approximately 0.746 kW. Use values from the same operating point. A catalogue may list peak torque and rated speed separately. Check starting loads and gearbox efficiency before choosing a model.</p>
    </section>"""

solutions=json.loads((SRC/'solutions.json').read_text())
psu_options={key:title for key,title,_,_ in solutions['public-sector']}
it_options={'supply':'Equipment supply only','integrated':'Equipment, software and integration'}
solution_headings={
    'embedded-software':'Software development services',
    'skill-development':'Software and equipment for training centres',
    'defence-psu-software':'Applications and procurement requirements',
    'iot':'From field readings to service visits',
    'scada':'From field signals to the control room',
    'ai-development':'AI applications and deployment',
    'it-equipment':'Choosing the right configuration',
    'solution-integration':'From system design to handover'
}
def selection_fields(focus=None):
    # Project enquiries can combine services. Hardware buyers choose one delivery scope.
    html=''
    for key,options,legend in [
        ('services',{k:v['label'] for k,v in engineering.items()},'Which engineering services do you need? Select all that apply.'),
        ('digital',{k:v['label'] for k,v in digital.items()},'Which software and IT services do you need? Select all that apply.'),
        ('public-sector',psu_options,'What does your enquiry cover? Select all that apply.'),
        ('it-equipment',it_options,'What would you like us to quote?')]:
        if focus and key!=focus:continue
        attr='type="checkbox"' if key!='it-equipment' else 'type="radio" name="delivery_scope"'
        choices=''.join(f'<label><input {attr} value="{code}">{esc(title)}</label>' for code,title in options.items())
        html+=f'<fieldset class="wide scope-options" data-topic="{key}" hidden disabled><legend>{legend}</legend><div>{choices}</div></fieldset>'
    return html

def procurement():
    links={'motors':'Motor families','controllers':'Controllers','actuators':'Actuators','equipment':'Equipment drives',
           'agriculture':'Solar pumps','process-chemical':'Process motors','oil-gas':'Flameproof motors',
           'aerospace-space-defence':'Aerospace','drone-motors':'Drone motors','wiring-harnesses':'Wiring harnesses',
           'electrical-design':'Electrical','mechanical-design':'Mechanical','drive-development':'Drives',
           'prototyping':'Prototyping','precision-machining':'Machining','pcb-build-test':'PCB design & development',
           'capabilities':'Facilities','iot':'IoT','scada':'SCADA','embedded-software':'Software',
           'skill-development':'Training systems','defence-psu-software':'Defence & PSU software',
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

# The technology pages and the quick product finder use the same published examples.
operating_points={
    'bldc':[('Supply','Rated speed','Rated torque'),('24 V','4,600 rpm','8 mN·m'),('24 V','3,800 rpm','20 mN·m')],
    'pmsm':[('Rated power','Rated speed'),('1.2 kW','150 rpm'),('1.2 kW','1,500 rpm')],
    'pmdc':[('Model','Voltage','Power','Speed'),('31MET046-2460','24 V','9 W','3,000 rpm')],
    'ac-induction':[('Squirrel cage motor','Voltage','Power'),('Low voltage','380–690 V','0.18–355 kW'),('High voltage','6 or 10 kV','185–3,150 kW')]
}
def rating_table(k):
    if k not in operating_points:
        return ''
    columns,*values=operating_points[k]
    head=''.join(f'<th scope="col">{esc(c)}</th>' for c in columns)
    rows=''.join('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in row)+'</tr>' for row in values)
    label='Published model ranges' if k=='ac-induction' else 'Published model examples'
    return f'<table class="operating-points"><caption>{label}</caption><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'

def explorer():
    """Compile small HTML fragments for the optional quick view, using the public directory as its source."""
    entries={}
    files={'drone-motors':('drones',0),'actuators':('handling',2),'wiring-harnesses':('systems',0),
           'bldc':('motors',0),'pmsm':('motors',2),'pmdc':('motors',3),'ac-induction':('motors',4)}
    def pdf(k):
        if k=='controllers':
            return f'<a class="text" href="/resources/#controllers">Controller catalogues{icon("file")}</a>'
        if k=='motors':
            return f'<a class="text" href="/resources/#motors">Motor catalogues{icon("file")}</a>'
        group,index=files[k]
        label,documents=downloads[group][1][index]
        return f'<a class="text" href="/{quote(documents[0])}">{esc(label)} (PDF){icon("file")}</a>'
    for k,children in directories.families.items():
        cards=''.join(f'<a class="child" href="{paths[c]}">{picture(pages[c]["img"])}<b>{esc(names[c])}</b>{icon("arrow")}</a>' for c in children)
        modes=''
        alternate=''
        if k=='motors':
            modes="""<div class="modes" role="group" aria-label="Browse motors">
            <button data-mode="application" aria-pressed="true">By application</button>
            <button data-mode="technology" aria-pressed="false">By technology</button></div>"""
            tech=''.join(f'<a class="tech" data-tech="{key}" href="{paths[key]}">{picture(pages[key]["img"])}<span><b>{esc(v["finder"])}</b><small>{esc(v["subtitle"])}</small></span></a>' for key,v in technologies.items())
            alternate=f'<div class="product-list" data-options="technology" hidden>{tech}</div>'
        entries[k]=f"""<div class="intro">{picture(pages[k]['img'])}<div><h2>{esc(names[k])}</h2>
            <p>{esc(pages[k]['description'])}</p><a class="text" href="{paths[k]}">View full range {icon('arrow')}</a></div></div>
            {modes}<div class="product-list" data-options="application">{cards}</div>{alternate}
            <div class="bottom">{pdf(k)}<a class="btn" href="/rfq/?topic={k}">Request a quote{icon('arrow')}</a></div>"""
    for k,tech in technologies.items():
        points=rating_table(k)
        if points:
            ratings=points+f'<div class="actions"><a class="text" href="{esc(spec[k])}">Model specifications{icon("arrow")}</a>{pdf(k)}</div>'
        else:
            ratings=f'<h3>Operating range</h3><p>{esc(pages[k]["detail"])}</p>'
        entries[k]=f"""<div class="detail"><figure>{picture(pages[k]['img'])}<figcaption>Illustrative section</figcaption></figure>
            <div><h2>{esc(tech['finder'])}</h2><b>{esc(tech['subtitle'])}</b><p>{esc(pages[k]['description'])}</p>
            <a class="text" href="{paths[k]}">Explore technology {icon('arrow')}</a></div></div>
            <section class="rating">{ratings}</section>
            <div class="bottom"><a class="text" href="{paths['motor-selection']}">Compare technologies{icon('arrow')}</a>
            <a class="btn" href="/rfq/?topic={k}">Technical enquiry{icon('arrow')}</a></div>"""
    Path('assets/explorer.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
explorer()


def related_specs(k):
    items=[by_path[path] for path in records[k]]
    links=''.join(btn(item['url'].removeprefix(BASE),item['name'],'text') for item in items)
    group={'motors':'motors','actuators':'handling','wiring-harnesses':'systems','drone-motors':'drones'}[family[k]]
    return links+btn('/resources/#'+group,'Catalogues and technical PDFs','text')

industrial = json.loads((SRC/'industrial-motors.json').read_text())
industrial_path = paths['industrial-motors']

def industrial_range_url(item):
    if 'download' in item:
        return BASE+industrial_path+item['download']
    return by_path[item['record']]['url']

def industrial_enquiry(code, name):
    fields = ['Application', 'Supply voltage and frequency', 'Power', 'Speed and torque',
              'Duty cycle', 'Mounting', 'Quantity', 'Delivery location']
    lines = ['Dear Mecwin team,', f'Please recommend a model and quote for {name}.', '']
    lines.extend(f'{field}: ' for field in fields)
    body = '\r\n'.join(lines).rstrip()
    return f'mailto:{EMAIL}?subject={quote(code+" motor enquiry")}&body={quote(body)}'

def industrial_card(code, item):
    title = esc(item['name'])
    heading = title.replace('squirrel-cage motors','<span>squirrel-cage motors</span>')
    if 'download' in item:
        pdf = esc(item['download'])
        resource = f'<a href="{pdf}" download="{pdf}">BLDC catalogue · PDF {icon("download")}</a>'
    else:
        url = esc(industrial_range_url(item))
        resource = f'<a href="{url}" target="_blank" rel="noopener">View {code} range {icon("ne")}</a>'
    enquiry = esc(industrial_enquiry(code, item['name']))
    return f'''<article id="{code}" aria-labelledby="motor-{code}">
      <div class="range-photo"><img src="{item.get('image',code+'.webp')}" alt="{title}" width="400" height="260">
      <span aria-hidden="true">{code}</span></div>
      <h2 id="motor-{code}">{heading}</h2>
      <p class="range-power">{esc(item['power'])}</p>
      <p class="range-supply">{esc(item['supply'])}</p>
      <ul>{''.join(f'<li>{esc(line)}</li>' for line in item['features'])}</ul>
      <p class="range-duty">{esc(item['applications'])}</p>
      <div class="range-actions">{resource}
      <a class="btn" href="{enquiry}" aria-label="Enquire about {code} motors">Enquire {icon('arrow')}</a></div>
    </article>'''

assert set(applications.CHOICES)==set(groups['products'] + list(family) + groups['industries'] + groups['equipment'])

def application_selector(key):
    return applications.guide(key, pages, paths, names, knowledge.GUIDES, icon)

def industrial_page():
    cards = ''.join(industrial_card(key,item) for key,item in industrial['ranges'].items())
    page = pages['industrial-motors']
    return f'''<div class="industrial-page">
    <div class="breadcrumbs">{link('home')} / {link('products')} / {link('motors')}</div>
    <div class="industrial-heading"><h1>{esc(industrial['title'])}</h1>
    <div class="range-tools"><button type="button" data-compare-options hidden>Compare ranges</button>
    <a class="btn" href="mailto:{EMAIL}">Talk to an engineer {icon('ne')}</a></div></div>
    <div class="industrial-grid">{cards}</div>
    <div class="industrial-note"><p>Ratings vary by model. Confirm the required operating point before ordering.</p>
    <a href="mailto:{EMAIL}">{EMAIL}</a></div>
    {evaluation.ranges(industrial['ranges'])}
    {application_selector('industrial-motors')}
    <section class="industrial-support"><div><h2>Motor selection</h2>
    <p>{esc(page['detail'])}</p>
    <div class="actions">{btn('/rfq/?topic=industrial-motors','Request a quote')}
    {btn(paths['motor-selection'],'Calculate shaft torque','text')}</div></div>
    <div><h2>More ranges &amp; technical references</h2>
    <div class="industrial-links">{related_specs('industrial-motors')}
    <a href="/Documents/Mecwin-Slip-Ring-Induction-Motors-MEC60.pdf">MEC60 catalogue (PDF)</a>
    <a href="/ProductCatagory/IndustrialAutomation/Products/SpecialPurposeMotors.html">Special purpose motors</a>
    {btn(paths['motors']+'#by-technology','Filter by technology','text')}
    {link('ac-induction')}{link('industrial')}{study_link('industrial-motors')}</div></div></section>
    </div>'''

def industrial_list():
    entries = []
    for position,(code,item) in enumerate(industrial['ranges'].items(),1):
        entries.append({'@type':'ListItem', 'position':position, 'name':item['name'],
                        'url':industrial_range_url(item), 'image':BASE+industrial_path+code+'.webp',
                        'description':item['power']+' · '+item['supply']+' · '+item['applications']})
    return {'@type':'ItemList','name':industrial['title'],'itemListElement':entries}

def motor_result(k):
    matches=[by_path[path] for path in motor_records.get(k,[])]
    links=''.join(f'<a href="{esc(item["url"].removeprefix(BASE))}">{esc(item["name"])}</a>' for item in matches)
    heading='Models and specifications' if matches else 'Custom motor design'
    if not matches:
        links=link('custom-motors')+link('electrical-design')
    return f"""<div data-matches="{k}" hidden><h3>{heading}</h3>
        {rating_table(k)}<p>{esc(pages[k]['detail'])}</p><div class="spec-list">{links}</div>
        <div class="actions">{btn('/rfq/?topic='+k,'Technical enquiry' if matches else 'Request a design review')}</div></div>"""

def product_families(k):
    ranges=directories.families.get(k,divisions[k])
    content=''
    if k=='motors':
        controls=''.join(f'<button type="button" data-motor="{key}" aria-pressed="false">{esc(tech["finder"].removesuffix(" Motors"))}</button>' for key,tech in technologies.items())
        content=next_steps(['drone-motors','controllers','material-handling'])+f"""<section class="wrap motor-browser" id="by-technology">
        <div class="row"><h2>Find a motor by technology</h2>{link('motor-selection','Compare technologies & calculate torque')}</div>
        <div class="choices" role="group" aria-label="Motor technology" hidden><button type="button" data-motor="all" aria-pressed="true">All</button>{controls}</div>
        <div class="motor-results" aria-live="polite">{technology_grid()}
        {''.join(motor_result(key) for key in technologies)}</div>
        </section>"""
    if k=='drone-motors':
        content=buyer_guides.steps('Define the supply scope',[
            ('Select a motor','Identify the motor reference, winding, propeller and intended voltage. Confirm fit against a dimensioned drawing.'),
            ('Specify the interfaces','List the controller, connectors and mechanical interfaces you expect in the quotation. Identify the parts your team will supply.'),
            ('Request development','For custom or heavy-lift applications, separate prototype engineering and testing from recurring motor supply. Agree the acceptance data before ordering samples.')])
    return f"""<section class="wrap families" id="families"><div class="row"><h2>Choose a product range</h2>
    <div class="family-tools"><button type="button" data-compare-options hidden>Compare options</button>{downloads_link}</div></div>
    {tiles(ranges,True)}
    {evaluation.families(k,ranges,pages,paths)}</section>"""+application_selector(k)+content

hub_photos={'services':'design/assembly','digital':'digital','products':'portfolio',
            'technologies':'design/assembly','industries':'markets/scene-0','resources':'works/turning'}

def buying_directory(g):
    if g=='products':
        actions=''
        body=directories.catalogue(True,search_icon)
        next_links='<a href="/technologies/#compare">Compare motor designs</a>'+link('industries','Browse industries')+link('oem-manufacturing','Build to drawing')
        prompt='Need a custom assembly?'
        brief='Share the dimensions, duty cycle and quantities for your prototype and production run.'
    elif g=='industries':
        actions=''
        body=directories.catalogue(False,search_icon)
        next_links=link('application-examples')+link('engineering-records')+link('quality','Quality & certifications')
        prompt='Discuss your equipment'
        brief='Tell us what moves, the conditions on site and how you will test the assembly.'
    else:
        actions=btn('#compare','Compare technologies')+btn('/resources/motor-selection/#torque','Calculate torque','outline')
        body=directories.technologies_html()
        next_links=link('industrial-motors')+link('electrical-design','Motor design')+link('controllers')
        prompt='Need help selecting a motor?'
        brief='Include supply voltage, speed, continuous torque and how long the peak load lasts.'
    return (directories.banner(g,intro[g],hub_photos[g],actions) if actions else '')+body+f'''
    <nav class="wrap buyer-links" aria-label="Related resources">{next_links}</nav>
    <section class="cta"><div class="wrap row"><div><h2>{prompt}</h2><p>{brief}</p></div>
    {btn('/rfq/?topic='+g,'Discuss your application')}</div></section>'''

def drawing(image, caption):
    return f'''<figure class="drawing">
        <div class="drawing-art">{image}</div>
        <figcaption>{esc(caption)}
        <button type="button" hidden aria-haspopup="dialog" class="inspect-art">
        {icon('plus')} Enlarge</button></figcaption></figure>'''

def detail_cover(k, crumbs, label, heading, description, actions, visual, style):
    return f'''<div class="detail-cover {style}" data-page="{esc(k)}">
    <div class="wrap"><div class="breadcrumbs">{crumbs}</div>
    <section class="feature lead"><div><div class="kicker">{esc(label)}</div>
    <h1>{esc(heading)}</h1><p>{esc(description)}</p>
    <div class="actions">{actions}</div></div>{visual}</section></div></div>'''

def technology_page(k):
    p=pages[k]
    t=technologies[k]
    number=list(technologies).index(k)+1
    tabs=''
    for key,item in technologies.items():
        current=' aria-current="page"' if k==key else ''
        tabs+=f'<a href="{paths[key]}"{current}>{esc(item["menu"])}</a>'
    diagram=(SRC/'technologies'/f'{k}.html').read_text().strip()
    benefits=''.join(f'<li><h3>{esc(title)}</h3><p>{esc(text)}</p></li>' for title,text in t['advantages'])
    applications=''.join(f'<li>{esc(item)}</li>' for item in t['applications'])
    caution,note=t['advice']
    sources=''.join(f'<a href="{esc(url)}">{esc(label)}</a>' for label,url in t['sources'])
    subject=quote(f'Mecwin {k} enquiry')
    email=f'''<a class="btn engineer-email" href="mailto:{EMAIL}?subject={subject}">Talk to an engineer {icon('ne')}</a>'''
    rfq='/rfq/?topic='+k
    technical=document(k) if k in docs else ''
    if k in spec:
        technical+=btn(spec[k],'Model specifications','text')
    else:
        technical+=btn(rfq,'Request a design review','text')
    return f'''<article class="wrap motor-guide">
    <div class="guide-nav">
    <div class="breadcrumbs">{link('home')} / {link('technologies')}</div>
    <nav aria-label="Motor technologies">{tabs}</nav></div>
    <section class="guide-hero">
    <div><div class="kicker">Motor technologies <span>{number:02} / {len(technologies):02}</span></div>
    <h1>{esc(names[k])}</h1><p class="guide-tagline">{esc(t['tagline'])}</p>
    <p>{esc(t['intro'])}</p>
    <div class="actions">{email}{btn('#ratings','Operating range ↓','text')}
    {btn('/technologies/?motor='+k+'#compare','Compare motors','text')}</div></div>
    {drawing(inner.annotated_motor(k,picture(p['img'],names[k]+' cutaway',True)),'Illustrative section · Configuration varies by design')}
    </section>
    <section class="guide-principle">
    <div><div class="kicker">Operating principle</div><h2>How it works</h2><p>{esc(t['principle'])}</p>
    {inner.diagram_controls(k)}</div>
    {diagram}
    </section>
    <section class="guide-benefits"><h2>Key advantages</h2><ul>{benefits}</ul></section>
    <div class="guide-duty">
    <section><h2>Typical applications</h2><ul>{applications}</ul></section>
    <section class="guide-advice"><div class="kicker">Design note</div><h2>{esc(caution)}</h2><p>{esc(note)}</p></section></div>
    <section id="ratings">
    <div><h2>Specifications &amp; operating range</h2>{rating_table(k)}
    <p>{esc(p['detail'])}</p>{technical}</div>
    <div><h2>Related products &amp; services</h2>
    {''.join(link(key) for key in t['related'])}
    {link('motors','All electric motors')}{study_link(k)}
    <a href="/resources/motor-selection/#torque">Calculate shaft torque</a></div>
    </section>
    <section class="guide-contact">
    <div><h2>Discuss your application</h2><p>Please include {esc(t['include'])}</p></div>
    <div>{email}{btn(rfq,'Prepare a quotation request','text')}</div>
    </section>
    <section class="guide-sources"><h2>References</h2><div>{sources}</div>
    <p>Illustrative diagram and application examples. Confirm performance and suitability for your specific duty with Mecwin.</p>
    </section></article>'''

def feature(k,buttons,headline=None):
    p=pages[k]
    group=p['group']
    label='Industry applications' if group=='industries' else names[k] if headline else names[group]
    visual=picture(p['img'],eager=True)
    if p['img'].startswith('ranges/'):
        visual=drawing(picture(p['img'],names[k],True),'Representative component')
    style='scene' if group=='industries' else 'workshop'
    return detail_cover(k,link('home')+' / '+link(group),label,headline or names[k],p['description'],buttons,visual,style)

def split_list(title,items):
    return f'<section class="wrap checklist"><h2>{esc(title)}</h2><ul>'+''.join(
        f'<li>{esc(item)}</li>' for item in items)+'</ul></section>'

def preview_links(keys):
    return '<div class="jump-grid">'+''.join(
        f'<a href="{paths[key]}">{picture(pages[key]["img"])}<span>{esc(names[key])}</span>{ARROW}</a>'
        for key in keys)+'</div>'

def application_guide(k):
    breadcrumbs = link('home')+' / '+link('products')
    if k=='wiring-harnesses':
        catalogue = '/Documents/'+quote(docs[k][1])
        body = motor_catalogues.harnesses(EMAIL,icon,request,catalogue,portfolio.family_directory(k,directories))
        resources = ''.join(link(child) for child in divisions[k])
        resources += study_link(k) + link('harness-manufacturing') + link('quality','Quality records')
        resources += btn(spec[k],'Technical directory','text') + btn('/resources/#systems','Harness PDFs','text')
        # Keep the product division's five established application routes accessible.
        links = f'<section class="catalogue-resources"><h2>Applications &amp; manufacturing</h2><div class="spec-list">{resources}</div></section>'
    else:
        breadcrumbs += ' / '+link('motors')
        if k=='aerospace-motors':
            body = motor_catalogues.aerospace(EMAIL,icon)
            resources = related_specs(k)+link('aerospace-space-defence')+link('aerospace-wiring-harnesses')
        else:
            body = motor_catalogues.defence(EMAIL,icon,request)
            resources = link('defence','Defence capabilities')+link('defence-wiring-harnesses')+link('quality','Quality records')+related_specs(k)
        links = f'<section class="catalogue-resources"><h2>Engineering resources</h2><div class="spec-list">{resources}</div></section>'
    return f'''<div class="buyer-catalogue {k}">
    <div class="breadcrumbs">{breadcrumbs}</div>{body}{application_selector(k)}{links}
    {evaluation.families(k,divisions[k],pages,paths) if k in divisions else ''}</div>{cta(k)}'''

def study_link(k):
    return link(knowledge.READING[k]) if k in knowledge.READING else ''

def field_note(k):
    question,explanation,image,caption,facility=inner.FIELD_NOTES[k]
    reference=link('monitoring-pilot') if k=='agriculture' else study_link(k)
    location='Product example' if image=='works/harness-set' else 'Bengaluru, India'
    return f'''<section class="wrap field-note">
        <figure>{picture(image)}<figcaption>{esc(caption)} <span>{location}</span></figcaption></figure>
        <div><div class="kicker">Application note</div><h2>{esc(question)}</h2>
        <p>{esc(explanation)}</p><div class="actions">{btn(paths[facility],names[facility],'text')}
        {reference}</div></div>
        </section>'''

def industry_page(k):
    p=pages[k]
    products,uses,design,manufacturing,standards,works=programmes['industries'][k]
    head=feature(k,btn('#options','Explore products')+btn('#discuss','Discuss your requirements','text'))
    if k=='material-handling':
        head=feature(k,btn('#model-finder','Compare models')+btn('#options','Browse by function','text'))
    more_links=portfolio.industry_list(k,paths,ARROW) if k in primary_markets else preview_links(products.split())
    notice=f'<p class="duty-note">{esc(portfolio.NOTES[k])}</p>' if k in portfolio.NOTES else ''
    more=document(k) if k in docs else ''
    if k in spec:more+=btn(spec[k],'Technical directory','text')
    if k in download_sections:
        category=download_sections[k]
        more+=btn('/resources/#'+category,downloads[category][0]+' PDFs','text')
    if k=='defence':more+=btn(paths['defence-psu-software'],'Defence & PSU software','text')
    if k=='oil-gas':
        more+=btn(paths['electrical-design'],'Custom motor design','text')
    if k=='oil-gas':more+=btn('/company/quality/#approvals','Approval enquiries','text')
    if k=='drones-uavs':more=btn(paths['drone-motors']+'#propellers','Compare motor series','text')+more
    if k=='industrial':more=btn(paths['industrial-motors'],'Compare industrial motors','text')+more
    if k=='agriculture':
        more+=btn('/resources/#pumps','Pumps & manuals','text')
        more+=btn('/contact/company-contacts.html','Pump service','text')
    if k=='aerospace-space-defence':more=btn(paths['aerospace-motors'],'Aerospace motor catalogue','text')+more
    if k=='defence':more=btn(paths['defence-motors'],'Ground defence motor catalogue','text')+more
    related=technical_section(k)+product_links(k)
    if k=='agriculture':related+=next_steps(['drones-uavs',knowledge.READING[k],'controllers'])
    if k=='material-handling':
        related+=specialist.warehouse(compare_family)
    if k=='industrial':
        related+=next_steps(['conveyors','motor-selection','iot','oem-manufacturing'])
    if k=='off-highway':related+=next_steps(['auxiliary','hydraulic-pumps','instrument-cable'])
    if k=='aerospace-space-defence':related+=next_steps(['precision-machining','frameless-motor-fit','testing-validation'])
    if k=='defence':related+=next_steps(['engineering-records','instrument-cable','public-sector'])
    if k=='process-chemical':
        related+=next_steps(['pump-control-panel','motor-selection'])
    if k=='drones-uavs':related+=next_steps(['drone-motors','uav-propeller-load','testing-validation','quality'])
    compare={'industrial':['bldc','pmsm','ac-induction','pmdc'],'process-chemical':['ac-induction','pmsm'],
             'oil-gas':['ac-induction'],'drones-uavs':['bldc'],'material-handling':['pmsm','bldc']}.get(k,[])
    tech_links=''
    if compare:
        guides=''.join(link(t,technologies[t]['menu']) for t in compare)
        tech_links=f'''<nav class="wrap buyer-links" aria-label="Motor design guides">
        <strong>Motor technologies</strong>{guides}
        <a href="/technologies/?motor={compare[0]}#compare">Compare designs</a></nav>'''
    title=esc(applications.OFFER[k])
    if k=='process-chemical':
        more=(btn(request(k,'Pump motor and controller'),'Review my pump duty')
              +btn(paths['pump-motor-speed'],'Compare two pump motors','text')+more)
    return head+f'''<div class="shade"><section class="wrap offering" id="options">
    <div><div class="kicker">What Mecwin offers</div><h2>{title}</h2>
    <p>{esc(p['detail'])}</p>{notice}<div class="actions">{more}</div>
    <p class="industry-uses"><strong>Typical applications</strong>{esc(uses)}</p></div>{more_links}</section></div>
    {motor_catalogues.handling(EMAIL,icon) if k=='material-handling' else ''}
    {application_selector(k)}{tech_links}{field_note(k)}{related}
    <section class="wrap reviews">
    <div><h2>Engineering &amp; customisation</h2><p>{esc(design)}</p>{btn(paths['services'],'Engineering services','text')}</div>
    <div><h2>Manufacturing &amp; testing</h2><p>{esc(manufacturing)}</p><div class="detail-links">{''.join(link(t) for t in works.split())}</div></div>
    <div><h2>Quality &amp; certifications</h2><p>{esc(standards)}</p>{btn('/company/quality/','Review quality records','text')}</div>
    </section><section class="cta" id="discuss"><div class="wrap row"><div><h2>Discuss your requirements</h2>
    <p>{esc(p['inputs'])}</p></div>{btn('/rfq/?topic='+k,'Start an enquiry')}</div></section>'''

def service_scope(k):
    service=engineering[k]
    return f'''<div class="shade" id="scope">{split_list('Service scope',service['scope'])}</div>
    <section class="wrap deliverables"><div><div class="kicker">Project handover</div>
    <h2>What you can request</h2><p>{esc(service['output'])}</p></div>
    {preview_links([service['facility']])}</section>'''

def facility_page(k):
    p=pages[k]
    equipment,limits,capacity,checks,img,caption=programmes['facilities'][k]
    head=feature(k,btn('/rfq/?topic='+k,'Discuss capacity')+btn('/company/capabilities/#tour','Factory photo tour','text'))
    items=[('Processes',p['detail']),('Machinery & equipment',equipment),('Operating limits',limits),
           ('Manufacturing capacity',capacity),('Inspection & process controls',checks)]
    return head+f'''<div class="shade"><section class="wrap process-view">
    <dl>{''.join(f'<div><dt>{esc(title)}</dt><dd>{esc(text)}</dd></div>' for title,text in items)}</dl>
    <div><figure>{picture(img,caption)}<figcaption>{esc(caption)}</figcaption></figure>
    {btn('/company/capabilities/#tour','View the photo tour','text')}
    <h2>Plan a facility review</h2><p>{esc(p['inputs'])}</p>
    {btn(request(k,'Facility visit'),'Schedule a visit','text')}{workshop.related(k, ARROW)}</div></section></div>
    {specialist.facility_check(k)}{next_steps(p['related'])}{cta(k)}'''

def capabilities_page():
    head=feature('capabilities',btn('#tour','Take a virtual factory tour')+btn(request('capabilities','Facility visit'),'Schedule a facility visit','text')+btn('#workshop','Engineering stories','text'))
    facts=[('CNC & VMC','Precision machining'),('GDC & HPDC','Housing options'),('Winding','Automatic coil winding'),('Dynamometers','Motor performance tests')]
    return head+f'''<div class="metrics"><div class="wrap">{''.join(f'<div><strong>{esc(tag)}</strong>{esc(desc)}</div>' for tag,desc in facts)}</div></div>
    <section class="wrap section"><div class="row"><h2>Explore our manufacturing infrastructure</h2></div>
    {visual_grid('facilities')}<p>Review equipment, process limits and inspection plans by operation. Confirm capacity, casting sources and external laboratory work for your programme.</p></section>
    <section id="tour"><div class="wrap tour">
    <div><div class="kicker">Bengaluru, India</div><h2>Inside Mecwin</h2>
    <p>Follow a motor through the factory, from press tooling and shaft machining to assembly and electrical testing.</p>
    <p>63-second photo tour · No audio</p>
    <details><summary>Tour description</summary><p>Ten photographs show the manufacturing floor, high-speed press, CNC lathe, gear hobbing machine, machining centre, magnet assembly equipment, balancing machine, assembly line, dynamometer and motor test equipment.</p></details>
    {btn('/company/oem-manufacturing/#journey','Follow a custom motor project','text')}
    {btn(spec['capabilities'],'Browse facility photographs','text')}</div>
    <video controls playsinline preload="none" poster="/assets/plant.webp" aria-label="Mecwin facilities in Bengaluru, silent photograph sequence" src="/assets/works/bengaluru.mp4">
    <a href="/assets/works/bengaluru.mp4">Open the factory photo tour</a></video></div></section>
    {workshop.collection(ARROW)}
    {next_steps(['oem-manufacturing','engineering-records','quality'])}
    {technical_section('capabilities')}<section class="wrap deliverables"><div><h2>From concept to serial supply</h2>
    <p>{esc(pages['capabilities']['detail'])}</p>{document('aerospace-space-defence')}</div><div>
    <h2>Plan your supplier review</h2><p>{esc(pages['capabilities']['inputs'])}</p>{btn(paths['quality'],'Quality & certifications','text')}</div></section>{cta('capabilities')}'''

# Interactive example, built into the document so a connection never needs live telemetry.
def monitor_preview(i=0):
    series=[
        [29,31,30,33,34,30,29,31,32,31,29,30,31,33,31,32,34,32,31,32,31,33,34,32],
        [29,31,30,33,34,30,29,31,32,31,29,30,31,35,42,46,45,49,58,57,62,65,68,72],
        [29,31,30,33,34,30,29,31,32,31,29,30,31,35,42,46,45,49,58,57,62,65,68,72,58,43,38,33,34,31]]
    readings=series[i]
    status=['Normal','Review','Recovered'][i]
    curve=' '.join(f'{round(480*j/(len(readings)-1))},{160-2*y}' for j,y in enumerate(readings))
    return f'''<div class="monitor mode-{i}"><div class="monitor-top"><b>Pump station 04</b><span>Sample data</span></div>
    <div class="telemetry"><div><small>Motor current</small><strong>{readings[-1]} A</strong></div><span>{status}</span></div>
    <svg aria-hidden="true" viewBox="0 0 480 164" preserveAspectRatio="none">
    <path d="M0 40H480M0 80H480M0 120H480M0 160H480" stroke="#385875"/>
    <polygon fill="#2aace329" points="0,160 {curve} 480,160"/>
    <polyline fill="none" stroke="#5dd3ff" stroke-width="3" points="{curve}"/>
    <path d="M0 40H480" stroke="#f8be6a" stroke-dasharray="7 5" stroke-width="1.8"/></svg>
    <div class="monitor-foot"><span>Last 30 minutes</span><span>Alert at 60 A</span></div></div>'''

def monitor_demo():
    phases=[
        ('Normal operation','See motor current in context','A connected controller sends time-stamped readings. The dashboard shows the last half hour of current against an example alert threshold.'),
        ('High current','Turn a trend into a service ticket','A sustained reading above the example threshold flags the pump for review. A technician can see the asset, trend and time of the event together.'),
        ('After service','Verify recovery before closing','The current returns to its usual range. A supervisor can check the recovery trend, record the intervention and close the service ticket.')]
    items=''.join(f'''<details name="scenario"{' open' if i==0 else ''}>
       <summary>{label}</summary><div><h3>{title}</h3><p>{text}</p></div>
       {monitor_preview(i)}</details>''' for i,(label,title,text) in enumerate(phases))
    return f'''<section class="shade" id="demo"><div class="wrap demo">
    <div class="kicker">Interactive example · Industrial IoT</div>
    <h2>From a pump reading to a service call</h2>
    <div class="scenarios">{items}</div>
    {btn('/resources/monitoring-pilot/','Plan a monitoring pilot','text')}</div></section>'''

def digital_hub():
    lab_project=request('digital','Training platform and lab equipment')+'&scope=skill-development&scope=it-equipment'
    return f'''<div class="wrap engineering-hub"><div class="breadcrumbs">{link('home')} / {esc(names['digital'])}</div>
    <section class="feature lead"><div><div class="kicker">IT services &amp; infrastructure</div>
    <h1>{esc(names['digital'])}</h1><p>{esc(intro['digital'])}</p>
    <div class="actions">{btn('#services','Explore services')}{btn('/rfq/?topic=digital','Request a proposal','text')}</div>
    </div>{picture('digital','Monitoring factory equipment on a tablet',eager=True)}</section>
    <section class="service-directory section" id="services" aria-labelledby="digital-title">
        <div class="service-heading"><h2 id="digital-title">Software and IT services</h2>
        <a href="{paths['public-sector']}">Public sector procurement {ARROW}</a></div>
        <p class="service-lead">Choose one service or combine software, equipment and installation in a single enquiry.</p>
        {service_cards(digital,'h3')}
    </section>
    <section class="pair" id="demo">
        <div><h2>Monitor a fleet of pumps</h2>
        <p>Use sample readings to distinguish a pump fault from a lost connection. See which site needs a service visit and what the technician should check.</p>
        {btn('/digital/iot/#demo','Try the monitoring demo','text')}{link('monitoring-pilot','Plan a pilot')}</div>
        <div><h2>Set up a training centre</h2>
        <p>Start with a practical exercise and the number of learners per session. Include the course portal, lab workstations and instructor training in one proposal.</p>
        {btn(lab_project,'Request a training proposal','text')}<a href="/ProductCatagory/AIML/index.html">Explore AI and robotics labs</a></div>
    </section></div>
    <section class="cta"><div class="wrap row"><div><h2>Discuss your software or IT project</h2>
    <p>Describe the task, who will use the system and what you already have in place.</p></div>
    {btn('/rfq/?topic=digital','Request a proposal')}</div></section>'''

# Source scans were already public on the original Certifications & Awards page.
# Printed expiry is metadata only. No inference of current accreditation or site coverage.
def certificates():
    qro=('QRO Certification LLP','2 Apr 2029','https://www.qrocert.org/')
    issued=[
        ('iso-9001','ISO 9001:2015','Quality','Manufacturing scope includes BLDC motors, controllers and pumps.','KSRQM240617905','KSR Certification LLP','4 Jun 2027','https://www.ksrcertification.in/'),
        ('iso-27001','ISO/IEC 27001:2022','Information security','Engineering data, motor and harness design, SCADA and IoT systems.','305026040328IS',*qro),
        ('iso-14001','ISO 14001:2015','Environment','Environmental management in design, machining, winding and assembly.','305026040330E',*qro),
        ('iso-45001','ISO 45001:2018','Health & safety','Workplace safety for engineering and manufacturing activities.','305026040331HS',*qro),
        ('iso-50001','ISO 50001:2018','Energy','Energy management in machining, winding, assembly and testing.','305026040329EN',*qro),
        ('compliance-3','Level 3 compliance','Engineering processes','UK Global certificate for software, cloud, analytics and AI. Request separate evidence for a formal CMMI appraisal.','TN-2040116A2','UK Global Certification & Inspection Limited','25 May 2029','https://www.ukglobal.uk/searchresult.php')
    ]
    cards=''
    for slug,title,area,scope,number,authority,expiry,verify in issued:
        base='/assets/records/'+slug
        site='Machohalli' if slug=='compliance-3' else 'Yeshwanthpur'
        cards+=f'''<article id="{slug}"><a class="record" href="{base}.pdf" aria-label="View {esc(title)} certificate">
        <img src="{base}.webp" alt="" width="170" height="240" loading="lazy"><span>View certificate</span></a>
        <div><h3>{esc(title)}</h3><strong>{esc(area)}</strong><p>{esc(scope)}</p>
        <small>{esc(authority)}<br>{site} · Bengaluru<br>{number}<br>Printed expiry {expiry}</small>
        <a href="{base}.pdf" download>Download PDF</a><a href="{verify}" rel="external">Issuer website {ARROW}</a></div></article>'''
    for title,area,desc,action in [
        ('AS9100D','Aerospace','Ask for the applicable quality system evidence for your part, entity and manufacturing location.','Request scope'),
        ('Process maturity','Engineering processes','If a tender calls for a Level 5 appraisal, ask for the organisational unit, reference and appraisal dates.','Request evidence'),
        ('BIS · IS 12615','Induction motors','Specify motor rating and efficiency class to check the applicable edition and licence coverage.','Check applicability'),
        ('IPC/WHMA-A-620F','Harness workmanship','The harness catalogue references these acceptance criteria. Ask for operator or inspector records for your assembly.','Request records')]:
        cards+=f'''<article class="on-request"><div>{icon('file')}<small>On request</small><h3>{title}</h3><strong>{area}</strong>
        <p>{desc}</p><a href="{esc(request('quality',title+' documentation'))}">{action} {ARROW}</a></div></article>'''
    return f'''<section class="wrap section" id="certifications"><div class="kicker">Supplier qualification</div><h2>Certifications &amp; approvals</h2>
    <p class="intro">These PDF copies reproduce Mecwin’s published scans. Confirm the named entity, address, activity and current surveillance status with the issuer. Use the request links for programme-specific evidence.</p>
    <div class="records">{cards}</div>
    <aside id="approvals"><b>ATEX · In progress</b><b>PESO · In progress</b><span>Pending approvals. Obtain an issued certificate for the exact model and installation before specifying hazardous-area use.</span></aside>
    <div class="detail-links">{document('wiring-harnesses')}{link('oil-gas','Oil & gas requirements')}<a href="{spec['quality']}">Certificate archive</a></div></section>'''

def quality_page():
    buttons=btn('#certifications','Explore certifications')+btn(request('quality','Quality policy'),'Request quality policy','text')
    head=feature('quality',buttons,'Quality Engineered Into Every Product')
    plan=[
        ('management','Quality management','Before production, agree the design reviews, APQP milestones, design and process FMEA, supplier checks and incoming inspection plan. Identify in-process checks, release authority and how non-conformances, corrective actions and improvement reviews will be recorded.'),
        ('aerospace','Aerospace & defence quality','For an aerospace RFQ, identify the first article inspection (FAI) package, configuration baseline, change approvals and special processes. Specify product safety, counterfeit part and foreign object debris prevention, lot traceability, record retention and Certificate of Conformity requirements.'),
        ('inspection','Inspection & metrology','Mark critical dimensions, datum references, GD&T and surface finish on the drawing. Define material checks, measuring equipment calibration evidence, mechanical and electrical tests, sample size and the format of the final acceptance report.')]
    process=''.join(f'<div id="{anchor}"><h2>{esc(title)}</h2><p>{esc(text)}</p></div>' for anchor,title,text in plan)
    stages=[
        ('Incoming material','Match the purchase specification to the supplier lot, material record and receiving inspection.'),
        ('Component build','Link the work order to the approved drawing, material lot and recorded dimensions.'),
        ('Assembly','Record the component identifiers, assembly revision and any agreed deviations.'),
        ('Inspection','Match the serial or batch number to the measurements, test results and acceptance limits.'),
        ('Release','Collect the approved inspection record, conformity documents and shipment reference for the finished product.')]
    steps=''.join(f'<details name="trace"{" open" if i==1 else ""}><summary><b>0{i}</b>{title}</summary><p>{text}</p></details>' for i,(title,text) in enumerate(stages,1))
    environment=[
        ('14001','Environmental responsibility','Waste handling, resource conservation, pollution prevention and environmental compliance.'),
        ('45001','Health & safety','Workplace hazards, risk assessment, employee wellbeing and emergency preparedness.'),
        ('50001','Energy management','Consumption monitoring, energy efficiency targets and review of improvement measures.')]
    columns=''.join(f'<div><h3>{esc(title)}</h3><p>{text}</p><a href="#iso-{n}">ISO {n} record</a></div>' for n,title,text in environment)
    documents=['Quality policy','Environmental policy','Occupational health and safety policy','Energy management policy','Information security summary','Quality manual','Supplier qualification documents','Aerospace quality evidence','Product certification records']
    requests=''.join(f'<a href="{esc(request("quality",label))}">{label}{ARROW}</a>' for label in documents)
    return head+certificates()+f'''<div class="shade"><section class="wrap section">
    <div class="kicker">Project planning</div><h2>Define the acceptance plan</h2>
    <p>Use these questions to agree on controls and records for your order.</p><div class="reviews">{process}</div>
    </section></div><section class="wrap section" id="traceability"><div class="kicker">Traceability &amp; documentation</div>
    <h2>From raw material to finished product</h2><p>Choose a stage to review the records for an example traceability plan.</p>
    <div class="trace">{steps}</div></section>
    <section class="wrap section" id="environment"><h2>Environment, health, safety &amp; energy</h2><div class="regions">{columns}</div></section>
    <section class="ip" id="security"><div class="wrap">
    <div class="kicker">Information security</div><h2>Protecting your engineering intellectual property</h2>
    <p>Start with a non-confidential brief. Before exchanging drawings, firmware or datasets, agree an NDA, named access rights, secure transfer and storage, revision control, retention and deletion. Include any hosting restrictions and risk assessment requirements in the project review.</p>
    {btn('#iso-27001','Review ISO/IEC 27001 scope','text')}{btn(request('quality','NDA and secure data exchange'),'Discuss data protection','text')}</div></section>
    <section class="wrap section" id="documents"><div class="kicker">Quality documents</div>
    <h2>Request a policy or supplier document</h2><p>Select a document to prepare a request. Please include the site, product and standard revision you need.</p>
    <div class="document-links">{requests}</div></section>
    <section class="cta"><div class="wrap row"><div><h2>Plan a supplier audit</h2>
    <p>Discuss technical compliance, manufacturing audits and qualification records with Mecwin.</p></div>
    <div class="actions">{btn(paths[knowledge.SUPPLIER],'Supplier checklist','ghost')}{btn('#certifications','Download certificates','ghost')}{btn(request('quality','Supplier audit'),'Request a supplier audit')}</div></div></section>'''

def product_ancestors(k):
    parents = [family[k]] if k in family else []
    if k=='drone-motors' or family.get(k)=='drone-motors':
        parents.insert(0,'motors')
    return parents


def detail(k):
    if k in ('aerospace-motors','defence-motors','wiring-harnesses'):return application_guide(k)
    if k=='industrial-motors':return industrial_page()
    if k=='frameless-motors':
        crumbs=' / '.join(link(t) for t in ('home','products','motors'))
        related=study_link(k)+''.join(link(key) for key in pages[k]['related'])
        return evaluation.frameless_page(records[k][0],crumbs,picture,btn,icon,related,application_selector(k))
    if k=='application-examples':
        return (feature(k,btn('#examples','Explore examples')+btn(paths['engineering-records'],'Inspection plans','text'))+
                knowledge.study_list(picture,ARROW)+next_steps(['motor-selection','monitoring-pilot',knowledge.SUPPLIER])+cta(k))
    if k=='engineering-records':
        return (feature(k,btn('#drawings','Drawings and CAD')+btn(paths[knowledge.SUPPLIER],'Supplier checklist','text'))+
                buyer_guides.records()+knowledge.drawings(btn,request,evaluation.frameless_models(records['frameless-motors'][0]))+cta(k))
    if k=='oem-manufacturing':
        return (feature(k,btn('#journey','Follow a motor project')+btn('/rfq/?topic='+k,'Request a quote','text'))+
                buyer_guides.oem()+knowledge.journey()+next_steps(['capabilities',knowledge.SUPPLIER,'international'])+cta(k))
    if k=='international':
        return (feature(k,btn('#destinations','Choose a market')+btn('#locations','Regional contacts','text'))+
                knowledge.locations()+knowledge.market_links(link)+buyer_guides.international()+example_section(k)+
                next_steps(pages[k]['related'])+cta(k))
    if k=='quality':return quality_page()
    if k=='capabilities':return capabilities_page()
    if k in programmes['industries']:return industry_page(k)
    if k in groups['facilities']:return facility_page(k)

    if k in technologies:return technology_page(k)
    p=pages[k]
    group=p['group']
    if k in divisions:
        prefix=product_families(k)
    elif k in applications.CHOICES:
        prefix=application_selector(k)
    else:
        prefix=''
    extra=(example_section(k) if k in examples else '')+technical_section(k)+product_links(k)
    if k=='drone-motors':
        prefix+=applications.drone_examples()
    if k=='heavy-lift-drone-motors':
        extra+=next_steps(['prototyping','testing-validation'])
    if k=='control-panel-wiring':
        extra+=next_steps(['application-examples','engineering-records'])
    if k=='monitoring-pilot':
        extra+=buyer_guides.steps('Make a pilot decision',[
            ('Set a baseline','Select one pump and record representative operating conditions, normal service visits and existing alarms.'),
            ('Review each event','Ask a technician to record the observed cause, work performed and post-service reading. Track false alarms and missed events.'),
            ('Decide on rollout','Compare inspection frequency and missed faults against the baseline. Review the event log and agree changes before adding sites.')])
    if k=='controllers':
        prefix+=f'<div class="wrap buyer-links">{link("drive-development","Custom controller development")}{link("iot","Nethra monitoring")}<a href="/resources/#controllers">Controller catalogues</a></div>'
    if k=='ai-development':
        prefix=buyer_guides.steps('Example pilot for label inspection',[
            ('Select samples','Include accepted and rejected labels from several production lots. Reserve a separate set of images for evaluation.'),
            ('Compare decisions','Have an inspector review missed defects and incorrect rejections against the approved label specification.'),
            ('Define the handover','Route unreadable labels and uncertain matches to an inspector. Agree maximum missed defects and false rejects before any production trial.')])
    if k=='motor-selection':
        extra=selection_guide()

    if k=='public-sector':
        extra+=f'''<section class="wrap technical"><div class="row"><h2>Tender documents and eligibility</h2></div>
        <p>Use the enquiry form for technical clarifications and budgetary quotations. Submit formal bids through the procurement channel specified in the tender. Vendor registration, past performance, local content and certificate requirements need a separate review for each tender.</p>
        <div class="buyer-links"><a href="/ProductCatagory/AIML/index.html">AI and robotics training labs</a>
        <a href="/ProductCatagory/WiringHarness/Products/telecom.html">Fibre optic equipment</a>
        <a href="/ProductCatagory/IoT/products/Lighting%20Control%20(Platform%20and%20Street%20Lighting).html">Lighting tenders</a>
        {link('capabilities','Manufacturing & testing')}{link('quality','Quality planning')}{link('services','Engineering services')}{link('digital')}</div></section>'''
    if group=='services':
        extra+=next_steps(['engineering-records','oem-manufacturing'])

    resources=document(k) if k in docs else ''
    if k=='skill-development':resources+=btn(original['ai-development'],'Explore AI and robotics labs','text')
    if k=='defence-psu-software':resources+=btn(paths['public-sector']+'#scope','Plan a PSU enquiry','text')
    if k in spec and k in examples:
        resources+=btn(spec[k],'Training lab procurement' if k=='ai-development' else 'View monitoring applications','text')
    if k in download_sections:
        group_id=download_sections[k]
        resources+=btn('/resources/#'+group_id,downloads[group_id][0]+' PDFs','text')
    if k in family:resources=related_specs(k)
    secondary=''
    if k in examples:secondary=btn('#example','See an example enquiry','text')
    elif k in spec:secondary=btn(spec[k],{'about':'Locations & contacts','quality':'Certificate records','capabilities':'Facilities & testing','motors':'Product directory'}.get(k,'View technical details'),'text')
    actions=btn('/rfq/?topic='+k,'Request a quote')+secondary
    if group=='services':
        actions=btn('#enquiry','Discuss your project')+btn('#scope','Explore service','text')
        prefix=service_scope(k)
    if group=='digital':actions=btn('#enquiry','Start a project')+btn('#scope','Explore capabilities','text')
    if k=='iot':prefix=monitor_demo()+specialist.monitoring(monitoring_items)
    if k=='about':
        actions=btn(paths['capabilities'],'Explore manufacturing')+btn(spec[k],'Locations & contacts','text')
    if k=='monitoring-pilot':
        actions=btn(request(k,'Pump monitoring pilot'),'Discuss a pilot')+btn('/digital/iot/#demo','Try the sample dashboard','text')
    if k=='it-equipment':
        actions=btn('/rfq/?topic=it-equipment&scope=supply','Quote equipment only')+btn('/rfq/?topic=it-equipment&scope=integrated','Quote a complete system','text')
    if k=='public-sector':
        actions=btn('#scope','Select products & services')+btn('/rfq/?topic=public-sector','Start a PSU enquiry','text')
    if group=='equipment':
        if k=='conveyors':
            extra=next_steps(['bldc','motor-selection','industrial-motors'])
            actions=btn(spec['bldc'],'Compare conveyor motors')+btn('/rfq/?topic=conveyors','Request a quote','text')
        elif k=='auxiliary':
            extra=next_steps(['off-highway','hydraulic-pumps','custom-motors'])
        else:
            actions+=equipment_target(k)
            truck=specialist.truck_links(k,compare_family)
            extra+=truck or f'<section class="wrap section"><h2>Related equipment and functions</h2>{equipment_index()}</section>'
            if truck:
                extra+=next_steps(['equipment',*p['related']])
    if k in divisions:actions=btn('#families','View product range')+btn('/rfq/?topic='+k,'Request a quote','text')
    if k in applications.CHOICES and group!='equipment' and k not in ('motors','drone-motors'):
        actions+=btn('#application-guide','Match my application','text')
    if k=='motors' or family.get(k)=='motors':
        actions+=btn(paths['motors']+'#by-technology','Filter by technology','text')
    if k=='drone-motors':actions+=btn('#propellers','Compare propellers','text')
    if k=='motor-selection':actions=btn('#torque','Calculate torque')+btn('#compare','Compare motor types','text')
    if k in divisions and k in spec:resources+=btn(spec[k],'View technical details','text')
    if k=='motors':
        resources+=btn(paths['motor-selection'],'Motor selection guide & torque calculator','text')
    headings={
        'motor-selection':('Checking the duty cycle','What to include in a brief'),
        'public-sector':('Preparing a tender enquiry','Budgetary quotes and bid deadlines'),
        'it-equipment':('Sizing a GPU server','What to send'),
        'about':('Our manufacturing background','Working with Mecwin')
    }
    if group=='products':default=('Selection criteria','What to include in your enquiry')
    elif k in examples:default=('Project scope','What to send')
    else:default=('Engineering considerations','What to include in a brief')
    scope_heading,inputs_heading=headings.get(k,default)
    kicker=digital[k]['kicker'] if group=='digital' else names[family.get(k,group)]
    if group=='products':
        kicker={'motors':'Motor engineering','drone-motors':'UAV propulsion','actuators':'Motion control',
                'controllers':'Power electronics'}.get(k,kicker)
    if k in directories.families:
        prefix=portfolio.family_directory(k,directories)+prefix
        actions=btn('#by-industry','Browse by industry')+btn('/rfq/?topic='+k,'Request a quote','text')
        if k=='motors':actions+=btn('#by-technology','Filter by technology','text')
    crumbs=link('home')+' / '+link(group)+''.join(' / '+link(parent) for parent in product_ancestors(k))
    style='workshop'
    visual=picture(p['img'],eager=True)
    if k=='motors':
        visual=picture('motor-detail','Illustrative motor with exposed copper windings and rotor',True)
        style='scene'
    elif k=='motor-selection':
        visual=drawing(picture('sections/ac-induction','AC induction motor cutaway',True),
                       'Illustrative section · AC induction motor')
        style='instrument'
    elif family.get(k)=='wiring-harnesses':
        sample=next(row for row in motor_catalogues.HARNESSES if p['img']=='harnesses/'+row['slug'])
        visual=drawing(picture(p['img'],sample['alt'],True),'Catalogue example · '+sample['name'])
        style='instrument'
    elif k in family or p['img'] in cutouts or p['img'].startswith(('ranges/','sections/')):
        caption='Representative product · '+names[family.get(k,k)]
        if family.get(k)=='drone-motors':caption='Illustrative motor · Confirm the model drawing'
        visual=drawing(picture(p['img'],names[k]+' example',True),caption)
        style='instrument'
    elif group in ('industries','digital') or k in ('about','monitoring-pilot'):
        style='scene'
    cover=detail_cover(k,crumbs,kicker,names[k],p['description'],actions,visual,style)
    discussion=f'<h2>{scope_heading}</h2>'
    if k in inner.SELECTION:
        discussion=f'<div class="kicker">{scope_heading}</div><h2>{esc(inner.SELECTION[k])}</h2>'
    return f'''{cover}{prefix}{extra if k=='motor-selection' else solution_section(k)}
    <div class="wrap"><section class="pair"><div>{discussion}<p>{esc(p['detail'])}</p>{resources}</div>
    <div><h2>{inputs_heading}</h2><p>{esc(p['inputs'])}</p>

    {workshop.related(k, ARROW)}</div></section></div>
    {extra if k!='motor-selection' else ''}{next_steps(p['related']+([knowledge.READING[k]] if k in knowledge.READING else [])) if group!='equipment' else ''}{rfq(k) if group in ('services','digital') else cta(k)}'''
def hub(g):
    if g=='resources':return knowledge.hub(paths,link,btn,picture,detail_cover,library,ARROW)
    if g=='services':return engineering_hub()
    if g=='digital':return digital_hub()
    if g in ('products','technologies','industries'):return buying_directory(g)
    if g=='equipment':
        return f'''<div class="wrap catalog"><div class="breadcrumbs">{link('home')} / {link('material-handling')}</div>
        <h1>Material Handling Applications</h1><p class="intro">{intro[g]}</p>
        {btn(paths['material-handling'],'Compare drive wheels and motors')}{equipment_index()}
        <section class="pair"><div><h2>Warehouse trucks</h2><p>Separate travel, steering and lift requirements. For a stacker or reach truck, include the number of lifts at each height and any overlap with travel.</p></div>
        <div><h2>AGVs and mobile robots</h2><p>For guided travel include docking tolerance and route gradients. For variable routes add turning radius, wheel spacing and feedback requirements.</p></div></section>
        </div>{cta(g)}'''
    return f'''<section class="wrap catalog"><div class="breadcrumbs">{link('home')} / {esc(names[g])}</div><h1>{esc(names[g])}</h1>
    <p class="intro">{esc(intro[g])}</p>
    {tiles(groups[g],True)}</section>{cta(g)}'''
def topic_choices():
    hints={'digital':'Describe the task, number of users or sites, existing systems and target date. Use only non-sensitive information. For a tender, include the public reference and response deadline.'}
    options='<optgroup label="General enquiries">'+''.join(
        f'<option value="{key}" data-hint="{esc(hints.get(key,""))}">{esc(label)}</option>'
        for key,label in sections.items() if key!='facilities')+'</optgroup>'
    for category,keys in [*divisions.items(),*groups.items()]:
        options+=f'<optgroup label="{esc(names[category])}">'+''.join(
            f'<option value="{k}" data-hint="{esc(pages[k]["inputs"])}">{esc(names[k])}</option>' for k in keys)+'</optgroup>'
    return '<option value="">Select a product or service</option>'+options+'<option value="other">Other project</option>'

def rfq(focus=None):
    online=' data-online="true"' if os.getenv('MECWIN_RFQ_ONLINE')=='1' else ''
    if focus:
        label=esc(names[focus])
        heading='<h2>Discuss your project</h2>'
        options=f'<option selected value="{focus}" data-hint="{esc(pages[focus]["inputs"])}">{label}</option>'
    else:
        label='Sales and project enquiries'
        heading='<h1>Request a quotation</h1>'
        options=topic_choices()
    return f'''<div id="enquiry" class="wrap quote-layout section">
    <div class="quote-intro"><div class="label">{label}</div>{heading}
    <p>Tell us what you need to buy, build or integrate. <a class="psu-shortcut" href="/rfq/?topic=public-sector">Start a multi-item PSU enquiry</a></p>
    <p class="delivery-note">Review the draft in your email app, attach any non-confidential specifications and send it to Mecwin.</p>
    <div class="quote-contact"><strong>Contact sales directly</strong>
    <a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+916364592495">+91 63645 92495</a>
    <a href="/contact/company-contacts.html">Regional contacts</a></div></div>
    <form id="quote"{online} method="post" enctype="multipart/form-data" action="/api/rfq">
    <div class="wide"><h2>{label if focus else 'Project details'}</h2><p>Fields marked * are required.</p></div>
    <label class="wide"{" hidden" if focus else ""}>Product or service *<select name="topic" required>{options}</select></label>
    {selection_fields(focus)}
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
technical_links=technical_paths.build(catalog,paths,icon)

def render(k,title,description,body,img='factory',*,retained_path=None,topic=None):
    path=retained_path or paths[k]
    url=BASE+path
    photo=BASE+'/assets/'+img+'.webp'
    if k=='optical-component':
        photo=BASE+'/images/'+quote(specialist.FIBRE[Path(path).stem]['images'][0])
    group='resources' if k in knowledge.GUIDES else pages.get(k,{}).get('group')
    if retained_path is None:
        listing.append(dict(title=title,url=url,description=description,section='industries' if k in portfolio.MODELS else group or k))
    graph=[org,{'@type':'WebSite','@id':BASE+'/#site','url':BASE+'/','name':NAME,'publisher':{'@id':org['@id']}},
           {'@type':'WebPage','name':title,'description':description,'url':url,'inLanguage':'en','isPartOf':{'@id':BASE+'/#site'}}]
    entries=divisions.get(k) or groups.get(k)
    if k in ('home','industries'):entries=primary_markets
    if k=='products':entries=list(directories.families)
    if k=='motors':entries=directories.families['motors']
    if k=='capabilities':entries=groups['facilities']
    if k=='resources':entries=groups[k]+list(knowledge.GUIDES)
    if k=='application-examples':entries=list(knowledge.STUDIES)
    if entries:
        if k!='home':
            graph[2]['@type']='CollectionPage'
        graph[2]['mainEntity']={'@type':'ItemList','name':names['industries'] if k=='home' else names[k],
            'itemListElement':[{'@type':'ListItem','position':i,'name':names[key],'url':BASE+paths[key]}
                               for i,key in enumerate(entries,1)]}
    if k in ('products','technologies','industries'):
        descriptions={'products':discovery.RANGES, 'industries':discovery.APPLICATIONS,
                      'technologies':{key:t['tagline'] for key,t in technologies.items()}}[k]
        for name,item in zip(entries,graph[2]['mainEntity']['itemListElement'],strict=True):
            item.update(description=descriptions[name],image=BASE+'/assets/'+pages[name]['img']+'.webp')
    if k=='oem-manufacturing':
        graph.append({'@type':'Service','name':title,'url':url,'description':description,'provider':{'@id':org['@id']}})
    if k=='engineering-records':
        graph[2]['mainEntity']={'@type':'TechArticle','headline':title,'description':description,'author':{'@id':org['@id']},'url':url}
    if k in knowledge.GUIDES:
        graph[2]['mainEntity']=knowledge.article(k,BASE,org['@id'])
    if k in ('services','digital'):
        for entry,(key,service) in zip(graph[2]['mainEntity']['itemListElement'],programmes[k].items(),strict=True):
            entry.update(name=service['label'],description=service['summary'],image=BASE+f'/assets/{service_asset(key)}.webp')
    if k=='resources':
        graph.append({'@type':'ItemList','name':'Mecwin technical downloads','itemListElement':[
            {'@type':'ListItem','position':i,'item':{'@type':'DigitalDocument','name':label,
             'url':BASE+'/'+quote(files[0]),'encodingFormat':'application/pdf','publisher':{'@id':org['@id']},
             **library_records.metadata(files[0],BASE)}}
            for i,(label,files) in enumerate((entry for _,entries in downloads.values() for entry in entries),1)]})
    if k in programmes['industries']:
        graph[2]['about']=[{'@type':'Thing','name':names[t],'url':BASE+paths[t]}
                           for t in programmes['industries'][k][0].split()]
    if k in solutions:
        subjects=psu_options.values() if k=='public-sector' else [row[0] for row in solutions[k]]
        graph[2]['about']=[{'@type':'Thing','name':name} for name in subjects]
    if group:
        crumbs=['home',group]
        if k in knowledge.STUDIES:crumbs.append('application-examples')
        crumbs+=product_ancestors(k)+[k]
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':names[x],'item':BASE+paths[x]} for i,x in enumerate(crumbs,1)]})
        if k in family:
            graph[2].update({'about':{'@type':'Thing','name':title},'image':photo,'publisher':{'@id':org['@id']}})
        if group in ('services','digital'):
            topics=[row[0] for row in solutions[k]] if group=='digital' else engineering[k]['scope']
            graph.append({'@type':'Service','name':title,'description':description,'url':url,
                          'provider':{'@id':org['@id']},'serviceType':topics})
    guide_css=''
    if k in ('services','digital','home'):
        guide_css='\n<link rel="stylesheet" href="/assets/services.css?v=2">'
    if k=='home':
        guide_css+='\n<script defer src="/assets/home.js?v=2"></script>'
    if k in motor_catalogues.META:
        guide_css='\n<link rel="stylesheet" href="/assets/motor-catalogues.css?v=2">\n<script defer src="/assets/motor-catalogues.js?v=5"></script>'
        if k=='wiring-harnesses':
            graph[2]['hasPart']=[{'@type':'WebPage','name':names[sub],'url':BASE+paths[sub]} for sub in divisions[k]]
        graph[2].update({'@type':'CollectionPage','mainEntity':motor_catalogues.schema(k,url)})
    if k=='industrial-motors':
        guide_css='\n<link rel="stylesheet" href="/assets/industrial-motors.css?v=2">'
        graph[2].update({'@type':'CollectionPage', 'mainEntity':industrial_list()})
    if k in ('products','industries','technologies'):
        guide_css='\n<link rel="stylesheet" href="/assets/discovery.css?v=5">\n<script defer src="/assets/discovery.js?v=3"></script>'
        graph.append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'Home','item':BASE+'/'},
            {'@type':'ListItem','position':2,'name':title,'item':url}]})
    if k in technologies:
        guide_css='\n<link rel="stylesheet" href="/assets/technologies.css?v=3">'
    if k in technologies:
        title=pages[k]['browser_title']
        graph[2].update({
            'about':{'@type':'Thing','name':title,'alternateName':technologies[k]['menu']},
            'publisher':{'@id':org['@id']},'image':photo,
            'citation':[{'@type':'CreativeWork','name':label,'url':href}
                        for label,href in technologies[k]['sources']]
        })
    if k!='home':
        guide_css+='\n<link rel="stylesheet" href="/assets/inner.css?v=2">'
        if 'class="drawing"' in body:
            guide_css+='\n<script defer src="/assets/inner.js?v=2"></script>'
    if k=='capabilities':
        guide_css+='\n<link rel="stylesheet" href="/assets/workshop.css?v=1">\n<script defer src="/assets/workshop.js?v=2"></script>'
    if 'class="matrix"' in body:
        guide_css+='\n<link rel="stylesheet" href="/assets/compare.css?v=1">\n<script defer src="/assets/compare.js?v=1"></script>'
    if k=='frameless-motors':
        guide_css+='\n<link rel="stylesheet" href="/assets/fit.css?v=2">\n<script defer src="/assets/fit.js?v=3"></script>\n<script defer src="/assets/rotor.js?v=1"></script>'
    if k in knowledge.GUIDES or k in ('resources','motor-selection','application-examples','engineering-records','oem-manufacturing','international'):
        guide_css+='\n<link rel="stylesheet" href="/assets/knowledge.css?v=1">'
    if k=='oem-manufacturing':
        guide_css+='\n<script defer src="/assets/workshop.js?v=2"></script>'
    if k in (knowledge.SUPPLIER,'engineering-records'):
        guide_css+='\n<script defer src="/assets/knowledge.js?v=2"></script>'
    if k in applications.CHOICES:
        guide_css+='\n<link rel="stylesheet" href="/assets/applications.css?v=1">\n<script defer src="/assets/applications.js?v=1"></script>'
        applications.add_schema(graph,k,url,photo,org['@id'])
    if k in portfolio.FAMILIES or k in primary_markets or k in ('industries','products') or k in portfolio.MODELS:
        guide_css+='\n<link rel="stylesheet" href="/assets/portfolio.css?v=1">'
    if k in portfolio.MODELS:
        graph[2]['about']={'@type':'Product','name':portfolio.model_title(k),'model':k,'brand':{'@type':'Brand','name':'Mecwin'},
                           'manufacturer':{'@id':org['@id']},'description':description, 'url':url}
        graph.append({'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':i,'name':names[key],'item':BASE+paths[key]}
            for i,key in enumerate(('home','industries','drones-uavs',k),1)]})
    if retained_path:
        retained[path]=(title,description)
        source=Path(unquote(path.lstrip('/')))
        if source in technical_links:
            body+=technical_links[source]
            guide_css+='\n'+technical_paths.STYLES
        specialist.add_schema(graph,k,path,photo,BASE,catalog)
        if k=='technical-index':
            graph[2]['@type']='CollectionPage'
            graph[2]['mainEntity']={'@type':'ItemList','itemListElement':[
                {'@type':'ListItem','position':i,'name':item['name'],'url':item['url']}
                for i,item in enumerate(catalog,1)]}
        if topic:
            graph[2]['about']={'@type':'Thing','name':names[topic],'url':BASE+paths[topic]}
    quote_key=topic or (k if group or k in ('products','technologies','industries','digital','services') else None)
    page_header=header.replace('class="rfq" href="/rfq/"', f'class="rfq" href="/rfq/?topic={quote_key}"') if quote_key else header
    if k in knowledge.GUIDES or k in portfolio.MODELS or k in ('optical-component','optical-range','cutter','training-labs'):
        purpose = ('FTTH / ' if k.startswith('optical') else '') + title
        if k in portfolio.MODELS:purpose=k+' drone motor'
        if k==knowledge.SUPPLIER:purpose='Supplier qualification review'
        page_header=page_header.replace(f'class="rfq" href="/rfq/?topic={quote_key}"',
            f'class="rfq" href="/rfq/?topic={quote_key}&amp;product={quote(purpose, safe="")}"')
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
<link rel="preload" href="/assets/fonts/Manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/OpenSans-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/shell.css?v=19">
<link rel="stylesheet" href="/assets/explorer.css?v=9">
<link rel="stylesheet" href="/assets/{'home.css?v=17' if k=='home' else 'site.css?v=13'}">
<link rel="stylesheet" href="/assets/programmes.css?v=11">{guide_css}
<link rel="alternate" type="application/json" href="/capabilities.json">
<script type="application/ld+json">{schema}</script>
<script defer src="/assets/site.js?v=20"></script>
</head>
<body>
{page_header}
<main id="main">{body}</main>
{footer}
</body></html>
'''
    dest=Path(unquote(path.lstrip('/')))
    if path.endswith('/'):dest=dest/'index.html'
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(re.sub(r'^[ \t]+$', '', content, flags=re.M))
render('home','Electric Motors & Motion Systems for Equipment Manufacturers','Mecwin designs and manufactures electric motors, actuators, wiring harnesses and control systems in Bengaluru, India for OEMs worldwide.',home(),"motor-detail")
hub_title={'resources':'Engineering Knowledge Centre & Catalogues','products':'Products & Industries','industries':'Industries & Equipment Applications'}
for g in groups:
    if g=='facilities':continue
    render(g,hub_title.get(g,sections[g]),intro[g],hub(g),hub_photos.get(g,pages[groups[g][0]]['img']))
for k,p in pages.items():
    meta=industrial if k=='industrial-motors' else motor_catalogues.META.get(k,p)
    render(k,applications.TITLES.get(k,meta['title']),meta['description'],detail(k),p['img'])
for code,model in portfolio.MODELS.items():
    paths[code]=portfolio.model_path(code)
    names[code]=portfolio.model_title(code)
    kv,prop=portfolio.CONFIG[code]
    summary=f'Explore the Mecwin {code} brushless motor for {model.duty.lower()}. Review winding data ({kv} KV) and a {prop} propeller example, or request test data.'
    render(code,names[code],summary,portfolio.model_body(code,link,btn,picture),'ranges/drone',topic='drone-motors')
for k,(title,description,image,topic) in knowledge.GUIDES.items():
    body=knowledge.guide(k,paths,link,btn,picture,detail_cover,request)
    render(k,title,description,body,image,topic=topic)
render('rfq','Request a Quotation','Request a quote for equipment, manufacturing, engineering, software, AI or IT systems. Combine multiple items in one PSU enquiry.',rfq())
render('privacy','Website privacy','Information about handling project enquiries and technical documents.',f'''<section class="wrap section"><h1>Website privacy</h1>
<p class="intro">Mecwin uses the details you provide to assess your project, prepare a quotation and follow up on your request. Email drafts remain on your device until you send them. When online submission is enabled, enquiries go to the marketing team for review.</p>
<p class="intro">Do not submit confidential drawings, controlled technical information or unnecessary personal data. Request an NDA and secure transfer instructions first.</p>
<p class="intro">Optional analytics and marketing tags are disabled by default. If you opt in, Google Tag Manager may load third-party services that use cookies and process page and enquiry events. With your permission, we count guide and product views, catalogue clicks and enquiry actions. This includes whether you start an enquiry, request a draft or copy it. These events exclude your answers. Your browser may hold event names and page paths for the current tab until you leave the form. Your hosting provider may process request logs. For access, correction or deletion enquiries, contact <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<div id="preferences"><h2>Optional analytics and marketing</h2><p class="intro" id="preference" role="status"></p>
<div class="actions"><button type="button" class="btn" id="allow">Allow tags</button><button class="btn" type="button" id="deny">Keep off</button></div>
<p class="intro">You can change your choice here. Turning tags off prevents future loads. Clear previously set cookies in your browser.</p></div></section>''')
Path('capabilities.json').write_text(json.dumps(dict(organization=org,pages=listing),ensure_ascii=False,indent=2)+'\n')
# Search data is requested only after a visitor opens search. Every destination
# also has a static link in the site navigation, directory or download library.
def model_numbers(product):
    source=Path(unquote(product['url'].removeprefix(BASE+'/')))
    html=source.read_text()
    headings=re.findall(r'<h[23] id="([^"]*\d[^"]*)"',html)
    # PMDC and MT-RF series use a model code in the first cell of each row.
    codes=re.findall(r'<tr\b[^>]*>\s*<t[hd]\b[^>]*>\s*([\w.-]*[a-zA-Z][\w.-]*-\d[\w.-]*)\s*</t[hd]>',html)
    if product['url'].endswith('/'+records['frameless-motors'][0]):
        codes.extend(item['model'] for item in evaluation.frameless_models(records['frameless-motors'][0]))
    return list(dict.fromkeys(headings+codes))

def make_index():
    rows={}
    def entry(url,title,kind,summary=''):
        rows[url.removeprefix(BASE)] = [title,kind,summary]
    # Make buyer terminology searchable even when the page title uses an acronym.
    terms={
        'motor-selection':'motor sizing kW rpm Nm running torque comparison',
        'international':'USA United States UK Europe export supplier overseas sourcing NEMA IEC sample quotes',
        'engineering-records':'inspection checklist dimensional reports wiring first article FAI motor test plans',
        'oem-manufacturing':'contract manufacturing build to print outsourced assemblies Bengaluru India supplier production',
        'application-examples':'process pump T3A631-2 T3A632-4 project control panel layout',
        'public-sector':'Indian PSU PSUs PSU enquiries tender AI development software procurement India utility public sector undertaking government budgetary quotation GeM BOQ motors drives pumps harnesses engineering services prototyping machining controllers GPU servers equipment supply IoT SCADA',
        'it-equipment':'IT equipment supply GPU server hardware AI infrastructure workstation storage networking high performance computing HPC training inference BOQ',
        'digital':'IT services and solutions custom software development AI ML AIML IoT IT equipment supply system integration',
        'skill-development':'LMS learning management system e-learning training centre skill development software vocational training lab equipment AI robotics education institute',
        'defence-psu-software':'defense defence software PSU PSUs government public sector undertaking tender maintenance stores inventory India',
        'solution-integration':'IT services system integrator complete IT solution hardware software supply installation testing commissioning',
        'embedded-software':'custom software development company web mobile app Android iOS desktop cloud enterprise application ERP CRM APIs embedded firmware development services migration India USA',
        'scada':'supervisory control data acquisition PLC HMI',
        'ai-development':'AI ML AIML development services artificial intelligence machine learning predictive maintenance computer vision generative AI LLM document assistant RAG robotics labs India USA',
        'iot':'internet of things remote monitoring industrial IoT development services IIoT sensors gateways Nethra telemetry platforms pumps smart irrigation',
        'ac-induction':'squirrel cage ACI induction',
        'eesm':'EESM electrically excited synchronous motor wound rotor field excitation',
        'frameless-motors':'BLDC stator diameter core length '+ ' '.join(m['model'] for m in evaluation.frameless_models(records['frameless-motors'][0])),
        'material-handling':' '.join(item['model']+' '+item['name'] for item in motor_catalogues.PRODUCTS),
        'aerospace-motors':' '.join(item['name']+' '+item['application'] for item in motor_catalogues.APPLICATIONS),
        'industrial-motors':' '.join(f"{key} {item['name']} {item['power']} {item['supply']}" for key,item in industrial['ranges'].items()),
        'motors':'industrial electric motors BLDC PMSM PMDC AC induction axial flux EESM',
        'actuators':'motorized linear rotary electromechanical servo actuator',
        'drone-motors':'UAV propeller heavy lift multirotor fixed wing FPV',
        'defence-motors':'military standards MIL-STD-810 MIL-STD-461 MIL-STD-1275 STANAG 4370 JSS 55555 '+
            ' '.join(a['name']+' '+a['application'] for a in motor_catalogues.DEFENCE['applications']),
        'wiring-harnesses':'cable assemblies control panel wiring looms IPC/WHMA-A-620F MIL-DTL-38999 '+
            ' '.join(a['name']+' '+a['application']+' '+' '.join(a['features']) for a in motor_catalogues.HARNESSES),
        'quality':'quality certificates ISO 9001 27001 14001 45001 50001 qualification supplier audit documentation',
        'capabilities':'factory visit virtual tour dynamometer testing machining CNC winding',
        'pcb-build-test':'PCB build and test electronics manufacturing'
    }
    terms.update({slug:study.label+' '+study.verify for slug,study in knowledge.STUDIES.items()})
    terms.update({slug:market.region+' '+market.title for slug,market in knowledge.MARKETS.items()})
    terms[knowledge.SUPPLIER]='qualification audit vendor approval drawings CAD RFQ'
    terms['engineering-records']+=' CAD drawings interface models'
    terms['frameless-motors']+=' 3D rotor stator'
    for key,items in applications.CHOICES.items():
        terms[key]=' '.join([terms.get(key,''),*(item.label for item in items)])
    for sector in primary_markets:
        terms[sector]=' '.join([terms.get(sector,''),*(label for _,label,_ in portfolio.rows(sector))])
    for code,item in portfolio.MODELS.items():
        terms[code]='UAV drone propulsion '+item.duty+' '+item.inputs
    for slug,service in engineering.items():
        terms[slug]=' '.join([terms.get(slug,''),service['label'],service['summary'],*service['scope']])
    for item in listing:
        key=item['url'].rstrip('/').split('/')[-1]
        entry(item['url'],item['title'],sections.get(item['section'],'Mecwin'),
              (item['description']+' '+terms.get(key,'')).strip())
    for product in catalog:
        models=model_numbers(product)
        kind = 'Procurement' if '/AIML/' in product['url'] else 'Product'
        words = 'fiber optics fiber optic fibre ftth telecom' if product['category']=='Fibre optics and telecom' else ''
        entry(product['url'],product['name'],kind,' '.join([product.get('summary',''),*models,words]).strip())
    other={
        'About/Mecwin/Warranty.html':'Warranty terms',
        'About/Mecwin/facilities-and-testing.html':'Facilities and testing',
        'contact/company-contacts.html':'Contact sales and service offices',
    }
    for name,title in other.items():
        entry('/'+name,title,'Mecwin')
    for path,(title,description) in retained.items():
        if not path.startswith('/ProductCatagory/'):
            entry(path,title,'Mecwin',description)
    for _,(category,documents) in downloads.items():
        for label,files in documents:
            ref=library_records.REGISTER.get(files[0],{}).get('reference','')
            entry('/'+quote(files[0]),label,'PDF',f'{category} {Path(files[0]).stem} {ref}'.strip())
    Path('assets/search.json').write_text(json.dumps([dict(path=url,title=t,kind=k,text=s)
        for url,(t,k,s) in rows.items()],ensure_ascii=False,separators=(',',':'))+'\n')
# Reuse bookmarked file URLs. Their records remain in the original sitemap and
# product directory, with the same shell as the rest of the website.
retained={}
def retained_page(key,path,title,description,parent,body,img,topic=None):
    body=f'''<div class="wrap catalog" id="main-content"><div class="breadcrumbs">{link('home')} / {link(parent)}</div>
        <h1>{esc(title)}</h1><p class="intro">{esc(description)}</p>{body}</div>'''
    render(key,title,description,body,img,retained_path=path,topic=topic)

retained_page('technical-index','/products.html','Product technical index',
    'Find model tables, assembly options and application notes by part number, motor type or equipment.',
    'products',buyer_guides.technical_index(catalog,BASE,model_numbers,motor_catalogues.PRODUCTS,
        [(paths[code],names[code],model.duty) for code,model in portfolio.MODELS.items()]),'portfolio')
retained_page('locations','/About/index.html','Mecwin locations and contacts',
    'Find our Bengaluru manufacturing site, UK engineering and sales office and US representative.',
    'company',buyer_guides.locations(),'plant')
retained_page('community','/About/Mecwin/CsrActivities.html','Community projects',
    'Mecwin supports local schools and communities in Karnataka with equipment and facilities.',
    'company',buyer_guides.community(),'mecwin-team')
retained_page('careers','/WorkWithUs/professional-opportunities.html','Careers at Mecwin',
    'Contact our Bengaluru team about opportunities in engineering, manufacturing and operations.',
    'company',buyer_guides.careers(),'mecwin-team')
retained_page('certificate-archive','/About/Mecwin/CertificationsAwards.html','Certificate scans',
    'Find the original PDF scans and open the quality register for scope, expiry dates and requests for supplier evidence.',
    'quality',specialist.archive(),'plant')
retained_page('app-privacy',specialist.APPS+'index.html','App privacy',
    'Choose your application and version to read the relevant privacy policy and find its support contact.',
    'company',specialist.app_pages(render),'digital')
optics={Path(item['url']).stem:item for item in catalog if item['category']=='Fibre optics and telecom'}
assert set(optics)==set(specialist.FIBRE)|{'telecom'}
for slug,item in optics.items():
    path=item['url'].removeprefix(BASE)
    if slug=='telecom':
        retained_page('optical-range',path,item['name'],item['summary'],'products',specialist.fibre_index(optics),'plant','products')
    else:
        render('optical-component',item['name'],item['summary'],specialist.fibre_page(slug,item),
               'plant',retained_path=path,topic='products')

for path,key,topic,body,img in [
        ('AIML/index.html','training-labs','public-sector',specialist.labs(),'robotics'),
        ('Agriculture/Products.html/Grosscutters.html','cutter','agriculture',specialist.cutter(),'products/e87b277633d2'),
        ('IoT/index.html','monitoring','iot',specialist.monitoring(monitoring_items, directory=True),'digital')]:
    item=by_path[path]
    retained_page(key,item['url'].removeprefix(BASE),item['name'],item['summary'],topic,body,img,topic)

briefs=json.loads((SRC/'field-briefs.json').read_text())
for item in monitoring_items:
    key=Path(unquote(item['url'])).stem
    data=briefs.pop(key)
    utility=key.startswith('Lighting')
    body=buyer_guides.field_brief(data, utility)
    if key=='Energy Management System':
        body=specialist.shift_report()+body
    retained_page('field-brief',item['url'].removeprefix(BASE),item['name'],item['summary'],
        'public-sector' if utility else 'digital',body,'digital',topic='public-sector' if utility else data[0])
assert not briefs,briefs.keys()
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
       f'- [Contact Mecwin marketing]({BASE}/rfq/): {EMAIL}. Request a product, engineering review or manufacturing quotation.',
       f'- [Engineering knowledge centre]({BASE}/resources/)',
       f'- [Drawings and CAD requests]({BASE}/resources/engineering-records/#drawings)',
       f'- [International OEM sourcing]({BASE}{paths["international"]})',
       f'- [OEM and contract manufacturing]({BASE}{paths["oem-manufacturing"]})',
       f'- [Indian PSU procurement]({BASE}/company/public-sector/): '+', '.join(psu_options.values())+'.',
       f'- [PDF catalogues, data sheets and manuals]({BASE}/resources/#catalogues)',
       f'- [Website and PDF directory in JSON]({BASE}/assets/search.json)',
       f'- [Capabilities in JSON]({BASE}/capabilities.json)',f'- [Product specification tables and documents]({BASE}/products.json)',f'- [Technical catalogue]({BASE}/products.html)']
for g in groups:
    lines+=['','## '+sections[g],'']
    lines += [f"- [{p['title']}]({p['url']}): {p['description']}" for p in listing if p['section']==g]
lines+=['','## Specialist equipment and support','',
        f'- [Fibre optic component selection]({BASE}{specialist.OPTICS}telecom.html)',
        f'- [AI and robotics training labs]({BASE}/ProductCatagory/AIML/index.html)',
        f'- [App privacy and support contacts]({BASE}{specialist.APPS}index.html)',
        '', '## Technical PDFs by application']
for _,(heading,documents) in downloads.items():
    lines+=['','### '+heading,'']
    lines+=[f'- [{label}]({BASE}/{quote(files[0])})' for label,files in documents]
Path('llms.txt').write_text('\n'.join(lines)+'\n')
print('Generated',len(listing),'pages')

# Keep the original specification tables, downloads and interactive product content.
# The same navigation is emitted as HTML for readers without JavaScript.
# The header and footer stylesheet is shared by new and retained pages.
legacy_head='''<!-- shared navigation -->
<link rel="preload" href="/assets/fonts/Manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/OpenSans-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/shell.css?v=19">
<link rel="stylesheet" href="/assets/explorer.css?v=9">
<link rel="stylesheet" href="/assets/technical.css?v=12">
<script src="/assets/site.js?v=20" type="module"></script>
<div class="mw-shell mw-top" id="top">'''+header.replace('#main"', '#main-content"')+'</div>\n'
legacy_footer='<div class="mw-shell">'+footer+'</div>'
generated_paths={Path(unquote(path.lstrip('/'))) for path in retained}
legacy_files=[]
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
    if f in generated_paths or '<main' not in s or '<header' not in s:continue
    marker='<!-- shared navigation -->'
    start=s.index(marker if marker in s else '<header')
    end=s.index('<main')
    assert start<end
    quote_url=product_quote(f)
    page_head=legacy_head
    if f in technical_links:
        page_head=page_head.replace('<script',technical_paths.STYLES+'\n<script',1)
        s=technical_paths.refresh_legacy(s,technical_links[f])
    s=s[:start]+page_head.replace('class="rfq" href="/rfq/"',f'class="rfq" href="{quote_url}"')+s[end:]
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
