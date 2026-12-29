"""Compile the public pages using Python 3.10+ and no external dependencies."""
import json
import os
import re
import xml.etree.ElementTree as ET
from html import escape as esc
from pathlib import Path
from urllib.parse import quote

SRC = Path(__file__).resolve().parent
os.chdir(SRC.parent)
BASE = 'https://mecwinindia.com'
EMAIL = 'marketing@mecwinindia.com'
NAME = 'Mecwin Technologies India Pvt. Ltd.'
ARROW = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>'
sections = {
    'industries':'Industries', 'products':'Products', 'technologies':'Motor Technologies',
    'services':'Engineering Services', 'digital':'Digital Solutions', 'company':'Company',
    'equipment':'Material Handling Applications', 'resources':'Engineering Resources'
}
intro = {
    'industries':'Explore the operating conditions, equipment and documentation that shape each engineering programme.',
    'products':'Select a product family to review integration options, technical information and quotation requirements.',
    'technologies':'Compare motor designs by duty cycle, space, supply voltage, speed and torque.',
    'services':'Engage Mecwin for an individual engineering task or take a design through simulation, prototyping and production.',
    'digital':'Industrial software, IoT, SCADA and AI development for existing equipment or new electromechanical systems.',
    'company':'Meet Mecwin and find engineering, manufacturing and sourcing contacts for your project.',
    'equipment':'Choose the machine or function to review drive sizing and prepare an application-specific enquiry.',
    'resources':'Download technical catalogues, review motor selection guidance and plan a monitoring pilot.'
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
paths = {k:f"/{v['group']}/{k}/" for k,v in pages.items()}
paths.update({g:f'/{g}/' for g in sections})
paths.update(home='/',rfq='/rfq/',privacy='/privacy/')
names = {k:v['title'] for k,v in pages.items()} | sections | dict(home='Home',rfq='Submit RFQ',privacy='Website privacy')
org = {'@type':'Organization','@id':BASE+'/#company','name':NAME,'alternateName':'Mecwin',
       'url':BASE+'/', 'email':EMAIL,'telephone':'+916364592495','logo':BASE+'/images/logoC.png',
       'address':{'@type':'PostalAddress','addressLocality':'Bengaluru','addressCountry':'IN'}}
def link(k,label=None):
    return f'<a href="{paths[k]}">{esc(label or names[k])}</a>'
def btn(url,label,style=''):
    return f'<a class="btn {style}" href="{esc(url)}">{esc(label)} {ARROW}</a>'
def menu_group(group, title=None):
    links=''.join(link(key) for key in groups[group])
    return f'<div class="menu-group">{link(group,title)}{links}</div>'

contact_links='<a href="/contact/company-contacts.html">Contact us</a><a href="/WorkWithUs/professional-opportunities.html">Work with us</a>'
shop='''<a href="https://www.mecwinstore.com/" class="shop"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M1 3h3l3 13h13l2-9H6M9 20a1 1 0 1 0 0 .1M19 20a1 1 0 1 0 0 .1"/></svg>Shop Here</a>'''
header=f'''<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <div class="utility"><div>{contact_links}</div></div>
  <div class="mast-row">
    <a href="/" class="brand"><img class="logo" src="/images/logoC.png" width="150" height="60" alt="Mecwin home"></a>
    <nav aria-label="Main navigation" id="nav">
      <details><summary>Products &amp; Solutions</summary>
        <div class="mega">{menu_group('industries','Markets')}{menu_group('products')}{menu_group('technologies')}
          <div class="menu-group"><a href="/products.html">Product directory</a>{link('equipment')}{link('resources')}{link('international')}{link('public-sector')}</div>
        </div>
      </details>
      <details><summary>Services</summary>
        <div class="mega services">{menu_group('services')}{menu_group('digital','Software & Digital')}</div>
      </details>
      <details><summary>Company</summary>
        <div class="mega company">{menu_group('company')}<div class="menu-group"><a href="/About/index.html">Mecwin Group</a><a href="/About/Mecwin/CsrActivities.html">Community</a>{contact_links}{link('resources')}</div></div>
      </details>
      <a href="/About/Mecwin/facilities-and-testing.html">Facilities &amp; Testing</a>
      <a href="/About/Mecwin/CertificationsAwards.html">Certifications &amp; Awards</a>
      <form class="store" action="https://www.mecwinstore.com/search-products" method="get" role="search" target="_blank" rel="noopener">
        <input type="search" name="q" aria-label="Search Mecwin store" placeholder="Search products" required>
        <button aria-label="Search store"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg></button>
      </form>
      {shop}<div class="mobile-links">{contact_links}</div>
    </nav>
    <a class="rfq" href="/rfq/">Submit RFQ</a>
    <button type="button" class="menu" aria-expanded="false" aria-controls="nav" aria-label="Toggle menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 5h20M2 12h20M2 19h20"/></svg></button>
  </div>
</header>'''
footer=f'''<footer class="directory"><div class="wrap">
<div class="columns">
<div><strong>Corporate Office</strong><p>2/106, 3rd Floor, Kassia Udyog Bhawan, 17th Cross, Service Road, Vijayanagar, Magadi, Bengaluru 560040, India</p><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><strong>Manufacturing</strong><p>Mecwin Infinity Tech Park, #42/2, opposite Machohalli Lake, K.G. Lakkenahalli Road, Bengaluru North 560091, India</p><a href="/company/capabilities/">Facilities &amp; capabilities</a></div>
<div><strong>United Kingdom</strong><p>12 Amber Close, Rugby CV22 5GE, United Kingdom</p><a href="tel:+447404031886">+44 74040 31886</a><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div><strong>US Representative</strong><p>Indus USA Inc, 18510 Green Land Way, Ste E, Houston, TX 77084, USA</p><a href="tel:+12814590111">+1 281 459 0111</a><a href="mailto:info@indus-usa.com">info@indus-usa.com</a></div>
<div><strong>Sales &amp; Service</strong><a href="tel:+916364592495">Sales +91 6364592495</a><a href="tel:+919741229797">Service +91 9741229797</a><a href="https://wa.me/919606485937">WhatsApp</a>{link('rfq')}{link('public-sector','PSU enquiries')}</div></div>
<div class="foot-links">{link('industries')}{link('products')}{link('technologies')}{link('services')}{link('digital')}{link('resources')}<a href="/products.html">Technical catalogue</a><a href="/About/Mecwin/Warranty.html">Warranty terms</a></div>
<div class="legal">© {NAME} <span>{link('privacy','Privacy')} · <a href="/About/Mecwin/Privacy/index.html">App privacy</a> · <a href="/privacy/#preferences">Cookie settings</a> · <a href="https://www.linkedin.com/company/102040230/">LinkedIn</a> · <a href="/sitemap.xml">Sitemap</a></span></div></div></footer>'''
cutouts = 'actuator motors control harness drone pmsm flame cut motor solar pmdc bldc'.split()
def picture(img,alt='',eager=False):
    return f'<img class="{"studio" if img in cutouts else "photo"}" src="/assets/{img}.webp" alt="{esc(alt)}" loading="{"eager" if eager else "lazy"}">'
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
    # One still banner at a time. Content stays in the HTML for keyboard and non-script access.
    banners=[
        ('wire','Engineering Motion. Enabling Innovation.','Custom motors, actuators, wiring harnesses and control systems for OEMs','Products & solutions','/products/'),
        ('jet','Aerospace, Space & Defence','Frameless motors, precision actuators and cable assemblies','Explore aerospace',paths['aerospace-space-defence']),
        ('lift','Material Handling & Off-Highway','Drives for warehouse equipment, conveyors and industrial machinery','Find an application',paths['equipment']),
        ('lathe','Engineering & Manufacturing','Electrical and mechanical design, prototyping, CNC machining and PCB testing','Engineering services',paths['services']),
        ('digital','Industrial Software Development','Embedded software, IoT, SCADA and AI for connected equipment','Digital solutions',paths['digital'])]
    panels=''
    controls=''
    for n,(img,title,subtitle,label,url) in enumerate(banners,1):
        tag='h1' if n==1 else 'h2'
        panels+=f'''<div class="banner" id="banner-{n}" {'hidden' if n!=1 else ''}>
        {picture(img,eager=n==1)}<div class="wrap"><{tag}>{esc(title)}</{tag}><p>{esc(subtitle)}</p>
        {btn(url,label)}</div></div>'''
        controls+=f'<button type="button" aria-controls="banner-{n}" aria-label="{esc(title)}" aria-pressed="{str(n==1).lower()}">{n}</button>'
    def links(keys):
        return '<div class="quick-links">'+''.join(link(k,label) for k,label in keys)+'</div>'
    markets=[('aerospace-space-defence','aero','Aerospace, Space & Defence'),('industrial','motors','Industrial Motors'),
             ('material-handling','handling','Material Handling & Off-Highway'),('wiring-harnesses','cables','Wiring Harnesses'),
             ('process-chemical','pump','Process & Chemical'),('oil-gas','flame','Oil & Gas')]
    grid=''.join(f'<a href="{paths[k]}">{picture(img)}<span>{esc(label)}</span></a>' for k,img,label in markets)
    return f'''<section class="banners" aria-label="Mecwin capabilities">{panels}
    <div class="wrap banner-index" role="group" aria-label="Select a banner" hidden>{controls}</div></section>
    <section class="wrap guide"><h2>Electric motors and wiring harnesses for OEMs</h2>
    <p>Mecwin Technologies India Pvt. Ltd. designs and manufactures electromechanical systems in Bengaluru, India. Browse the <a href="/products.html">product directory</a> or select a motor technology below.</p>
    {links([('bldc','BLDC motors'),('pmsm','PMSM motors'),('pmdc','PMDC motors'),('ac-induction','AC induction motors'),('axial-flux','Axial flux motors'),('wiring-harnesses','Wiring harnesses')])}
    <h3>Explore by industry</h3>
    {links([('aerospace-space-defence','Aerospace & defence'),('material-handling','Material handling & off-highway'),('industrial','Industrial automation'),('process-chemical','Process & chemical'),('oil-gas','Oil & gas')])}</section>
    <section class="wrap markets"><div class="row"><h2>Our Markets</h2>{link('industries','All industries')}</div><div class="market-grid">{grid}</div></section>
    <section class="group"><div><h2>MECWIN GROUP</h2><p>Our teams bring motor design, electronics, software and manufacturing together, from the first prototype to serial production.</p>
    <div class="actions">{btn('/About/index.html','About us')}{btn('/WorkWithUs/professional-opportunities.html','Work with us','outline')}</div></div>
    <img src="/images/Our%20People.webp" alt="Mecwin team in a technical training session" loading="lazy"></section>
    <section class="wrap disciplines">
    <div><h2>Engineering Services</h2><p>Develop a new assembly or refine an existing design for production.</p>{''.join(link(k) for k in groups['services'])}</div>
    <div><h2>Software &amp; Digital</h2><p>Connect machines, monitor plant operations and analyse equipment data.</p>{''.join(link(k) for k in groups['digital'])}</div>
    <div><h2>Technical Resources</h2><p>Compare product specifications and prepare an engineering enquiry.</p>{link('resources','Catalogues & datasheets')}{link('motor-selection')}{link('monitoring-pilot')}{link('capabilities')}{link('quality')}</div></section>
    <section class="wrap global"><h2>Global sales &amp; support</h2>{contact()}<div class="actions">{btn('/contact/company-contacts.html','Find your contact','outline')}{btn('/rfq/','Submit RFQ')}</div></section>'''
docs={
 'aerospace-space-defence':('Defence and aerospace portfolio','Mecwin_Defence_Aerospace_Portfolio.pdf'),
 'material-handling':('Material handling motors','Mecwin Material Handling.pdf'),
 'bldc':('Standard BLDC motor catalogue','Mecwin_Standard_BLDC_Motor_Catalogue 11_compressed.pdf'),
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
def library():
    return '<section class="library"><h2>Technical downloads</h2>'+''.join(document(k) for k in docs)+btn('/products.html','All specification pages','text')+'</section>'
catalog=json.loads(Path('products.json').read_text())['entries']
spec={k:catalog[i]['url'].removeprefix(BASE) for i,k in enumerate(['industrial','bldc','pmsm','pmdc','ac-induction'])}
spec.update(quality='/About/Mecwin/CertificationsAwards.html',capabilities='/About/Mecwin/facilities-and-testing.html',
            agv='/ProductCatagory/MaterialHandling/Products/AGVs.html',steering='/ProductCatagory/MaterialHandling/Products/Steering%20Motor.html',
            agriculture='/ProductCatagory/Agriculture/index.html',iot='/ProductCatagory/IoT/index.html',
            **{'oil-gas':'/ProductCatagory/IndustrialAutomation/Products/HighVoltageFlameproofMotors.html'})
def diagram(k):
    if k not in groups["technologies"]:return ""
    # Generic topology sketches, not Mecwin manufacturing drawings.
    axial=k=="axial-flux"
    labels={
        "bldc":("Stator winding","Magnet rotor"),
        "pmsm":("Stator winding","Synchronous rotor"),
        "ac-induction":("Stator winding","Cage rotor"),
        "pmdc":("Field magnet","Wound armature"),
        "axial-flux":("Stator disc","Rotor disc")
    }
    outside,inside=labels[k]
    shapes = ('<rect x="65" y="18" width="38" height="144" rx="4" fill="#1865bd"/><rect x="115" y="23" width="28" height="134" rx="4" fill="#596b81"/><path d="M143 90h36" stroke="#596b81" stroke-width="14"/>' if axial else
        '<circle cx="96" cy="90" r="67" fill="none" stroke="#1865bd" stroke-width="19"/><circle cx="96" cy="90" r="49" fill="#596b81"/><circle cx="96" cy="90" r="13" fill="white"/>')
    return f'''<figure><svg role="img" aria-label="{outside} and {inside} schematic" viewBox="0 0 440 180">{shapes}
    <path d="M85 35h130m-84 80h84" stroke="#081e3b" stroke-width="2"/>
    <text x="225" y="41">{outside}</text><text x="225" y="121">{inside}</text></svg>
    <figcaption>Motor principle · schematic section, not to scale</figcaption></figure>'''
def detail(k):
    p=pages[k]
    group=p['group']
    extra=''
    if k=='material-handling':extra=section('equipment','12 equipment applications',True)
    if k=='motors':extra=section('technologies',shade=True)
    if k=='international':extra='<div class="wrap">'+contact()+'</div>'
    if k=='capabilities':
        stages=['Customer requirement','Concept','Engineering design','Simulation','Prototyping','Testing','Qualification','Manufacturing','Lifecycle support']
        extra='<ol class="flow wrap">'+''.join('<li>'+s+'</li>' for s in stages)+'</ol>'
    extra+=diagram(k)
    resources=document(k) if k in docs else ''
    if k in spec:resources+=btn(spec[k],{'quality':'View certificate records','capabilities':'View facilities'}.get(k,'View technical details'),'text')
    if k=='axial-flux':resources=btn('/rfq/?topic=axial-flux','Request a project datasheet','text')
    return f'''<div class="wrap"><div class="breadcrumbs">{link('home')} / {link(group)}</div>
    <section class="feature lead"><div><h1>{esc(names[k])}</h1><p>{esc(p['description'])}</p>{btn('/rfq/?topic='+k,'Submit RFQ')}</div>
    {picture(p['img'],eager=True)}</section>
    <section class="pair"><div><h2>Engineering considerations</h2><p>{esc(p['detail'])}</p>{resources}</div>
    <div><h2>What to include in a brief</h2><p>{esc(p['inputs'])}</p>{btn('/rfq/?topic='+k,'Prepare a quotation request','text')}</div></section></div>
    {extra}<section class="section wrap"><div class="row"><h2>Related capabilities</h2></div>{tiles(p['related'])}</section>{cta(k)}'''
def hub(g):
    return f'''<section class="wrap catalog"><div class="breadcrumbs">{link('home')} / {esc(names[g])}</div><h1>{esc(names[g])}</h1>
    <p class="intro">{esc(intro[g])}</p>{tiles(groups[g],g!='equipment')}
    {library() if g=='resources' else ''}</section>{cta(g)}'''
def rfq():
    options=''.join(f'<option value="{k}">{esc(v["title"])}</option>' for k,v in pages.items())
    fields=[('name','Customer name','text'),('company','Company name','text'),('country','Country','text'),('email','Official email','email'),('phone','Contact number','tel'),('industry','Industry','text'),('prototype','Prototype quantity','number'),('annual','Estimated annual volume','number'),('delivery','Target delivery date','date')]
    controls=''.join(f'<label>{title}{" *" if i<4 else ""}<input type="{typ}" name="{key}" maxlength="140" min="0" {"required" if i<4 else ""}></label>' for i,(key,title,typ) in enumerate(fields))
    return f'''<div class="wrap section"><div class="label">Engineering enquiries</div><h1>Request a quotation</h1>
    <p class="intro">Share your requirements with <a href="mailto:{EMAIL}">{EMAIL}</a>. Fields marked * are required.</p>
    <form id="quote" method="post" enctype="multipart/form-data" action="/api/rfq">
    <label>Product or service *<select name="topic" required><option value="">Select a requirement</option>{options}<option value="other">Other project</option></select></label>
    {controls}<label class="wide">Application details *<textarea name="application" maxlength="1500" required></textarea></label>
    <label class="wide">Technical requirements<textarea name="requirements" maxlength="1500"></textarea></label>
    <label>NDA required?<select name="nda"><option>No</option><option>Yes</option></select></label>
    <label id="upload" hidden>Non-confidential drawing or specification (PDF, up to 5 MB)<input name="drawing" type="file" accept=".pdf,application/pdf" disabled></label>
    <input hidden name="website" tabindex="-1" autocomplete="off">
    <p class="wide">Do not include restricted or confidential information. Ask for an agreed transfer channel for sensitive files. {link('privacy','How we use your information')}</p>
    <p class="wide" id="status" role="status">Email mode opens a draft for you to review and send. Attach non-confidential specifications in your email app.</p>
    <button class="btn" type="submit" disabled>Prepare email</button><button type="button" id="copy">Copy enquiry</button>
    </form><noscript>Send your request directly to {EMAIL}.</noscript>{contact()}</div>'''
listing=[]
def render(k,title,description,body,img='factory'):
    path=paths[k]
    url=BASE+path
    photo=BASE+'/assets/'+img+'.webp'
    group=pages.get(k,{}).get('group')
    listing.append(dict(title=title,url=url,description=description,section=group or k))
    graph=[org,{'@type':'WebSite','@id':BASE+'/#site','url':BASE+'/','name':NAME,'publisher':{'@id':org['@id']}},
           {'@type':'WebPage','name':title,'description':description,'url':url,'inLanguage':'en','isPartOf':{'@id':BASE+'/#site'}}]
    if group:
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':names[x],'item':BASE+paths[x]} for i,x in enumerate(['home',group,k],1)]})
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
<link rel="stylesheet" href="/assets/shell.css?v=classic1">
<link rel="stylesheet" href="/assets/site.css?v=classic1">
<link rel="alternate" type="application/json" href="/capabilities.json">
<script type="application/ld+json">{schema}</script>
<script defer src="/assets/site.js?v=classic1"></script>
</head>
<body>
{header}
<main id="main">{body}</main>
{footer}
</body></html>
'''
    dest=Path(path.lstrip('/'))/'index.html'
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(content)
render('home','Custom Motors, Engineering Services & Industrial Software','Mecwin designs and manufactures motors, actuators, electronics and wiring harnesses and develops industrial software, IoT, SCADA and AI in Bengaluru, India.',home(),"wire")
for g in groups:
    render(g,sections[g],intro[g],hub(g),pages[groups[g][0]]['img'])
for k,p in pages.items():
    render(k,p['title'],p['description'],detail(k),p['img'])
render('rfq','Request a Quotation','Contact Mecwin marketing about industrial equipment, engineering services, custom motor design or digital solutions.',rfq())
render('privacy','Website privacy','Information about handling project enquiries and technical documents.',f'''<section class="wrap section"><h1>Website privacy</h1>
<p class="intro">Mecwin uses the details you provide to assess your project, prepare a quotation and follow up on your request. Email drafts remain on your device until you send them. When online submission is enabled, enquiries go to the marketing team for review.</p>
<p class="intro">Do not submit confidential drawings, controlled technical information or unnecessary personal data. Request an NDA and secure transfer instructions first.</p>
<p class="intro">Optional analytics and marketing tags are disabled by default. If you opt in, Google Tag Manager may load third-party services that use cookies and process page and enquiry events. Your hosting provider may process request logs. For access, correction or deletion enquiries, contact <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<div id="preferences"><h2>Optional analytics and marketing</h2><p class="intro" id="preference" role="status"></p>
<div class="actions"><button type="button" class="btn" id="allow">Allow tags</button><button class="btn" type="button" id="deny">Keep off</button></div>
<p class="intro">You can change your choice here. Turning tags off prevents future loads. Clear previously set cookies in your browser.</p></div></section>''')
Path('capabilities.json').write_text(json.dumps(dict(organization=org,pages=listing),ensure_ascii=False,indent=2)+'\n')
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
       f'- [Contact Mecwin marketing]({BASE}/rfq/): {EMAIL}. International OEMs and Indian public sector undertakings can request an engineering review.',
       f'- [Capabilities in JSON]({BASE}/capabilities.json)',f'- [Product specification tables and documents]({BASE}/products.json)',f'- [Technical catalogue]({BASE}/products.html)']
for g in groups:
    lines+=['','## '+sections[g],'']
    lines += [f"- [{p['title']}]({p['url']}): {p['description']}" for p in listing if p['section']==g]
Path('llms.txt').write_text('\n'.join(lines)+'\n')
print('Generated',len(listing),'pages')

# Keep the original specification tables, downloads and interactive product content.
# The same navigation is emitted as HTML for readers without JavaScript.
# The header and footer stylesheet is shared by new and retained pages.
legacy_head='''<!-- shared navigation -->
<link rel="stylesheet" href="/assets/shell.css?v=classic1">
<script src="/assets/site.js?v=classic1" type="module"></script>
<div class="mw-shell mw-top" id="top">'''+header.replace('#main"', '#main-content"')+'</div>\n'
legacy_footer='<div class="mw-shell">'+footer+'</div>'
legacy_files=[Path('products.html')]
for folder in ['ProductCatagory','About','WorkWithUs','contact']:
    legacy_files.extend(f for f in Path(folder).rglob('*.html') if f.is_file())
count=0
for f in legacy_files:
    s=f.read_text()
    if '<main' not in s or '<header' not in s:continue
    marker='<!-- shared navigation -->'
    start=s.index(marker if marker in s else '<header')
    end=s.index('<main')
    assert start<end
    s=s[:start]+legacy_head+s[end:]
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
