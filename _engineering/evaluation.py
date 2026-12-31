"""Product decisions use the same published specifications as the technical pages."""
import re
from html import escape as esc, unescape
from pathlib import Path
from urllib.parse import unquote, urlencode

SOURCE = Path(__file__).resolve().parent


def frameless_models(record):
    """Read both legacy label variants. A changed unit must be reviewed before drawing to scale."""
    html = (SOURCE.parent / 'ProductCatagory' / unquote(record)).read_text()
    pairs = re.findall(r'<div class="uk-child-width-1-2" uk-grid>\s*<div>([^<]+)</div>\s*<div>([^<]+)</div>', html)
    rows = []
    for label, value in pairs:
        if label == 'Model':
            rows.append({})
        if rows and label:
            rows[-1][label] = unescape(value).strip()
    if len(rows) != 2:
        raise ValueError('Frameless comparison requires two model records')
    models = []
    for row in rows:
        def number(key, pattern):
            match = re.fullmatch(pattern, row[key])
            if not match:
                raise ValueError(f"Review {row['Model']} {key} before publishing")
            return int(match[1])
        models.append(dict(
            model=row['Model'], voltage=number('Supply Voltage',r'(\d+) VDC'),
            torque=number('Rated Torque',r'(\d+) Nm'),
            peak=number('Peak Torque',r'(\d+) Nm \(4 sec\)'),
            speed=number('Rated Speed',r'> (\d+) rpm'),
            diameter=number('Stator OD' if 'Stator OD' in row else 'Stator Outer Diameter',r'(\d+) mm'),
            length=number('Core Length',r'(\d+) mm')))
    if len({m['model'] for m in models}) != 2 or any(
            not (0 < m['diameter'] <= 118 and 0 < m['length'] <= 132) for m in models):
        raise ValueError('Review the model codes and the scale of the dimensional comparison')
    return models


def frameless_page(record, crumbs, picture, button, icon, related, application_guide):
    models = frameless_models(record)
    choices, bands = [], []
    for index, m in enumerate(models):
        href = '/rfq/?' + urlencode(dict(topic='frameless-motors',product=m['model']))
        drawing = '/resources/engineering-records/?' + urlencode(dict(model=m['model'])) + '#drawings'
        choices.append(f'''<button type="button" aria-pressed="{str(not index).lower()}"
            data-drawing="{esc(drawing)}"
            data-diameter="{m['diameter']}" data-length="{m['length']}" data-enquiry="{esc(href)}">
            <strong>{m['torque']} N·m</strong><span>{m['voltage']} V DC</span></button>''')
        bands.append(f'''<dl class="wrap" {'hidden' if index else ''}>
            <div><dt>Selected model</dt><dd>{esc(m['model'])}</dd></div>
            <div><dt>Stator OD</dt><dd>{m['diameter']} mm</dd></div>
            <div><dt>Core length</dt><dd>{m['length']} mm</dd></div>
            <div><dt>Peak torque (4 s)</dt><dd>{m['peak']} N·m</dd></div>
            <div><dt>Rated speed</dt><dd>&gt; {m['speed']:,} rpm</dd></div></dl>''')
    diagram = (SOURCE/'frameless.svg').read_text()
    return f'''<div class="detail-cover instrument fit" data-page="frameless-motors">
    <div class="wrap"><div class="breadcrumbs">{crumbs}</div>
    <section class="feature lead"><div><div class="kicker">Brushless DC · Motor engineering</div>
    <h1>Frameless Motors</h1>
    <p>The rotor and stator fit directly into your assembly. Your machine provides the housing, shaft and bearings. Which motor fits the space you have?</p>
    <div class="fit-options" hidden><h2 id="fit-label">Compare by rated torque</h2>
    <div role="group" aria-labelledby="fit-label">{''.join(choices)}</div></div>
    <div class="actions">{button('/rfq/?topic=frameless-motors','Prepare enquiry')}
    <a class="btn text" href="#model-3d" hidden>Explore in 3D</a>
    {button('/ProductCatagory/'+record,'Full specifications','text')}</div></div>
    <figure class="drawing">
      <div class="fit-views" role="group" aria-label="Motor illustration" hidden>
      <button type="button" aria-pressed="true">Motor</button><button type="button" aria-pressed="false">Check dimensions</button></div>
      <div class="drawing-art">{picture('ranges/frameless','Frameless motor showing rotor and stator',True)}{diagram}</div>
      <figcaption><span>Representative assembly · Confirm fit on the model drawing</span>
      <button type="button" hidden aria-haspopup="dialog" class="inspect-art">{icon('plus')} Enlarge</button></figcaption>
    </figure></section></div>
    <div class="fit-data" aria-live="polite" aria-atomic="true" hidden>{''.join(bands)}</div></div>
    <section class="wrap rotor-view" id="model-3d">
      <div><div class="kicker">Inside the assembly</div><h2>How the rotor fits the stator</h2>
      <p>The inner rotor turns with the machine shaft. The stator and its copper windings stay fixed in the housing.</p>
      <div class="rotor-controls" hidden>
        <label>Motor<select>{''.join(f'<option>{m["torque"]} N·m · {esc(m["model"])}</option>' for m in models)}</select></label>
        <label>Viewing angle <span aria-hidden="true"></span>
          <input id="view-angle" type="range" min="0" max="90" value="54"></label>
        <label>Rotor separation <span aria-hidden="true"></span>
          <input id="separation" type="range" min="0" max="100" value="100"></label>
        <div><button type="button" class="btn">Assemble</button>
        <button type="button" class="btn text">Reset view</button></div>
      </div>
      <p class="rotor-note">Only the stator outside diameter and core length follow the published dimensions. Internal parts and clearances are illustrative. Use an approved drawing to check fit.</p>
      <a href="/resources/engineering-records/#drawings">Request an interface drawing</a></div>
      <figure>{picture('ranges/frameless','Representative frameless rotor and stator')}
        <canvas width="1000" height="660" role="img" hidden aria-label="Illustrative rotor and stator"></canvas>
        <figcaption><span>Frameless BLDC motor</span><span hidden>Drag to rotate</span></figcaption>
      </figure>
    </section>
    {application_guide}
    <section class="wrap fit-review">
      <figure><img src="/images/Our%20People.webp" alt="Mecwin colleagues reviewing a machined component" width="1024" height="500" loading="lazy">
      <figcaption>Design review · Bengaluru, India</figcaption></figure>
      <div><div class="kicker">Engineering review</div><h2>Before you release the drawing</h2>
      <details open><summary>What takes the place of the motor housing?</summary>
      <p>Your assembly locates the rotor and supports the bearings. Share the bore, outer diameter, available depth and cooling path. Allow space for the winding ends beyond the core.</p>
      <a href="/services/mechanical-design/">Review the mechanical design</a></details>
      <details><summary>How long can the motor carry peak torque?</summary>
      <p>Both published peak ratings apply for four seconds. Include the operating speed, starts per hour and time between peaks so we can agree on a test cycle.</p>
      <a href="/resources/engineering-records/#motor">Review the motor test plan</a></details>
      <details><summary>Which records can purchasing request?</summary>
      <p>Agree on inspection criteria, drawing revisions and first article records before ordering. Check the certificate scope for your programme.</p>
      <a href="/resources/engineering-records/#first-article">Inspection checklist</a>
      <a href="/company/quality/#certifications">Certificate scope</a></details></div>
    </section>
    <nav class="wrap buyer-links" aria-label="Motor selection resources">{related}
    <a href="/products/motors/#by-technology">Filter by technology</a>
    <a href="/resources/#motors">Catalogues and technical PDFs</a></nav>'''


def comparison(title, headings, records=()):
    """Use a single comparison view. The handling catalogue supplies its own selected rows."""
    options = []
    for label, image, target, values in records:
        if len(values) != len(headings):
            raise ValueError(label)
        cells = ''.join(f'<span>{esc(text)}</span>' for text in values)
        options.append(f'<div data-title="{esc(label)}" data-photo="{esc(image)}" data-href="{esc(target)}">{cells}</div>')
    rows = ''.join(f'<div><dt>{esc(heading)}</dt><dd></dd><dd></dd></div>' for heading in headings)
    return f'''<section class="matrix" id="compare-options" hidden aria-labelledby="matrix-heading">
        <div class="kicker">Side by side</div><h2 id="matrix-heading" tabindex="-1">{esc(title)}</h2>
        <template>{''.join(options)}</template>
        <div class="matrix-controls">
        <label>First option<select></select></label><label>Second option<select></select></label>
        </div><div class="matrix-output"><div class="matrix-photos"></div>
        <dl>{rows}</dl><div class="matrix-links"><a></a><a></a></div></div>
        <span class="matrix-status" role="status"></span></section>'''


def families(key, items, pages, paths):
    titles = {'motors':'Compare motor families','actuators':'Compare actuator types',
              'drone-motors':'Compare UAV motor applications','wiring-harnesses':'Compare wiring requirements'}
    entries = [(pages[k]['title'],'/assets/'+pages[k]['img']+'.webp',paths[k],
                [pages[k][field] for field in ('description','inputs')]) for k in items]
    return comparison(titles[key], ['Application','For a quotation'], entries)


def ranges(items):
    entries = [(item['name'], item.get('image',code+'.webp'), '#'+code, [item['power'], item['supply'],
                item['applications'], ' · '.join(item['features'])]) for code, item in items.items()]
    return comparison('Compare industrial motor ranges', ['Power','Supply','Typical use','Design notes'], entries)
