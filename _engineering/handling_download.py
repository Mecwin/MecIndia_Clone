"""Regenerate the illustrated selection guide and numbered thumbnails with Playwright."""
from base64 import b64encode
from collections import defaultdict
from html import escape as esc
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright
from motor_catalogues import HANDLING, PRODUCTS, PDF

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'industries/material-handling'
SITE = 'https://mecwinindia.com/industries/material-handling/'
EMAIL = 'marketing@mecwinindia.com'

# Schematic family illustrations, deliberately without model-specific dimensions.
WHEEL = """
<g stroke="#123c64" stroke-width="2.5">
<rect x="47" y="49" height="104" width="43" rx="17" fill="#234b70"/>
<ellipse cx="58" cy="101" rx="33" ry="52" fill="#24476c"/>
<ellipse cx="58" cy="101" rx="26" ry="42" fill="#cce4f5"/>
<ellipse cx="58" cy="101" rx="18" ry="30" fill="#438cc8"/>
<ellipse cx="58" cy="101" rx="9" ry="15" fill="#eef9ff"/>
<path d="M89 61v80" stroke="#7699ba"/>
</g>"""
MOTOR = """
<g stroke="#103e6b" stroke-width="2.4" stroke-linejoin="round">
<path d="M93 68h91q21 0 21 33t-21 33H93Z" fill="#1677bf"/>
<path d="M104 76h85M104 85h90M104 94h92" stroke="#94d2fd"/>
<path d="M104 110h90m-90 10h85" stroke="#06538a"/>
<path d="M181 68q21 33 0 66" fill="none"/>
<ellipse cx="93" cy="101" rx="20" ry="33" fill="#abd3ef"/>
<ellipse cx="93" cy="101" rx="13" ry="23" fill="#e1f1ff"/>
<path d="M93 93H50v16h43q8-8 0-16Z" fill="#9ebbd5"/>
<ellipse cx="50" cy="101" rx="4" ry="8" fill="white"/>
</g>"""
PLATE = """<g stroke="#153d64" stroke-width="2.4" fill="#b0d7f1">
<rect x="66" y="32" width="106" height="20" rx="6"/><ellipse cx="119" cy="32" rx="53" ry="10" fill="#e0f2ff"/>
<ellipse cx="119" cy="32" rx="25" ry="5" fill="#5e8bb5"/><rect x="95" y="52" width="48" height="18"/></g>"""
ACTUATOR = """
<g stroke="#143f68" stroke-width="2.5" transform="rotate(-22 120 90)">
<rect x="24" y="75" width="126" height="32" rx="10" fill="#2586ce"/>
<path d="M37 83h104" stroke="#a2e1ff"/>
<rect x="70" y="42" width="72" height="32" rx="10" fill="#d5ebf9"/>
<rect x="138" y="73" width="14" height="36" rx="3" fill="#224c74"/>
<rect x="152" y="84" width="65" height="14" fill="#bcd8ea"/>
<circle cx="218" cy="91" r="11" fill="#deeffc"/><circle cx="218" cy="91" r="5" fill="#fff"/>
<circle cx="29" cy="91" r="11" fill="#deeffc"/><circle cx="29" cy="91" r="5" fill="#fff"/>
</g>"""
BRUSH = """<g stroke="#183c59" stroke-width="2.4" fill="#90bcd9">
<path d="M43 125h154v24H43Z"/><ellipse cx="120" cy="125" rx="77" ry="13" fill="#deefff"/>
<path d="M64 130v19m13-17v17m13-15v15m13-14v14m13-14v14m13-14v14m13-15v15m13-16v16m13-17v17m13-19v19"/></g>"""

def illustration(p):
    name = p['name']
    upright = 'vertical' in name or 'servo steering' in name
    shape = MOTOR + WHEEL
    if name.startswith('Linear actuator'):
        shape = ACTUATOR
    elif name.startswith('Wheel assembly'):
        shape = '<g transform="translate(50 -18) scale(1.12)">'+WHEEL+'</g>'
    elif 'brush drive' in name:
        shape = BRUSH + '<g transform="translate(206 179) rotate(-90) scale(.85)">'+MOTOR+'</g>'
    elif p['family'] == 'Steering motors' or 'Hub motor' in name:
        shape = MOTOR + '<rect x="60" y="66" width="36" height="70" rx="8" fill="#98bddb" stroke="#123c64" stroke-width="3"/><ellipse cx="63" cy="101" rx="16" ry="33" stroke="#123c64" stroke-width="3" fill="#d4e8f4"/><path d="M63 101H20" stroke="#244669" stroke-width="12"/>'
    elif upright:
        shape = '<g transform="translate(211 204) rotate(-90) scale(.9)">'+MOTOR+'</g><g transform="translate(31 27) scale(.9)">'+WHEEL+'</g>'
    elif p['family'] in ('Steering wheels','AGV & hub drives'):
        shape = PLATE + shape
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">{shape}</svg>'


def product_card(p):
    check = 'Verify configuration' if p.get('verify') else ''
    return f"""<article><div class="picture">{illustration(p)}</div>
    <div><h2>{esc(p['name'])}</h2><strong>{esc(p['model'])}</strong>
    <p>Voltage {esc(p['voltage'])} &nbsp; · &nbsp; Power {esc(p['power'])}</p>
    <p>{esc(p['spec'])}</p><b>{check}</b></div></article>"""


def booklet():
    groups = defaultdict(list)
    for p in PRODUCTS:
        groups[p['page']].append(p)
    assert set(groups)==set(range(4,33))-{11,16,24}
    dividers = {
        3: ('Selecting a drive', 'Record the supply, wheel diameter, loaded travel speed, grade and starts per hour. Send a mounting drawing after arranging a secure transfer.'),
        11: ('Wheel mounting', 'Check vertical clearance, steering travel and access to fasteners. Include the installed wheel diameter and the available steering supply.'),
        16: ('Steering torque', 'Measure the torque needed to start turning with a loaded axle. Identify the gearbox output speed, steering angle and operating cycle.'),
        24: ('Load per wheel', 'Share the load distribution when stationary, travelling and braking. Check the floor surface and confirm steering clearances at full lock.')
    }
    index = ''.join(f'<a href="#page{n}"><b>{n:02}</b> {esc(items[0]["name"] if len(items)==1 else "Wheel assembly, geared hub and actuator")}</a>' for n,items in groups.items())
    pages = []
    for n in range(1,33):
        if n==1:
            content = f'''<h1>Drive wheels, motors<br>&amp; actuators</h1><p>Material handling selection catalogue</p>
            <div class="cover">{illustration(PRODUCTS[17])}{illustration(PRODUCTS[26])}</div>
            <h2>28 products for equipment designers</h2><p>{esc(HANDLING["intro"])}</p>'''
        elif n==2:
            content = '<h1>Product index</h1><nav>'+index+'</nav>'
        elif n in dividers:
            title, text = dividers[n]
            content = f'<h1>{title}</h1><p>{text}</p><h2>Ratings and selection</h2><p>{esc(HANDLING["ratings"])}</p><h2>Request a quotation</h2><p>Include the model, quantity, application and load, operating hours and speed, delivery location, name and company.</p>'
        else:
            items = groups[n]
            if len(items)>1:
                content = '<h1>Assemblies &amp; drives</h1>'+''.join(map(product_card,items))
            else:
                p = items[0]
                fields = [('Reference',p['model']), ('Motor voltage',p['voltage']),('Main motor power',p['power']),('Key specification',p['spec'])]
                rows = ''.join(f'<tr><th>{label}</th><td>{esc(value)}</td></tr>' for label,value in fields)
                warning = '<b>Verify configuration with Mecwin before specifying this model.</b>' if p.get('verify') else ''
                content = f'''<h1>{esc(p["name"])}</h1><div class="picture">{illustration(p)}</div><table>{rows}</table>
                    {warning}<h2>{esc(p["family"])}</h2><p>{esc(HANDLING['guidance'][p['family']])}</p>'''
        pages.append(f'''<section id="page{n}"><header><img src="images/logoC.png">MATERIAL HANDLING &nbsp; / &nbsp; SELECTION GUIDE</header>
            {content}<footer>Family illustrations are representative. Confirm ratings and dimensions before ordering.
            <div><a href="{SITE}">Compare products</a><a href="mailto:{EMAIL}">{EMAIL}</a>
            <a href="#page2">Index</a><strong>{n:02} / 32</strong></div></footer></section>''')
    return ''.join(pages)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    images = OUT/'images'
    images.mkdir(exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        page = browser.new_page(viewport={'width':240,'height':180})
        thumbnails = {}
        for i,p in enumerate(PRODUCTS,1):
            drawing = illustration(p)
            if drawing not in thumbnails:
                page.set_content('<style>body{margin:0}</style>'+illustration(p))
                thumbnails[drawing] = page.screenshot(omit_background=True)
            (images/f'{i}.png').write_bytes(thumbnails[drawing])
        page.set_viewport_size({"width":794,"height":1123})
        css=(Path(__file__).parent/'handling-print.css').read_text()
        font = b64encode((ROOT/'assets/fonts/Manrope.woff2').read_bytes()).decode()
        logo = b64encode((ROOT/'images/logoC.png').read_bytes()).decode()
        css = css.replace('assets/fonts/Manrope.woff2', 'data:font/woff2;base64,' + font)
        content = booklet().replace('images/logoC.png', 'data:image/png;base64,' + logo)
        page.set_content(f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
            <title>Mecwin | Material handling selection catalogue</title><style>{css}</style></head><body>{content}</body></html>''')
        page.evaluate('document.fonts.ready')
        assert page.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
        margins = page.evaluate('[...document.querySelectorAll("footer")].map(f=>f.offsetTop-f.previousElementSibling.offsetTop-f.previousElementSibling.offsetHeight)')
        assert min(margins)>0, margins
        page.pdf(path=OUT/PDF,prefer_css_page_size=True,print_background=True,tagged=True)
        browser.close()


if __name__=='__main__':
    main()
