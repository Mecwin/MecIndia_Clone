"""Buyer guidance shared by commercial, factory and engineering pages."""
from html import escape
from urllib.parse import quote


def steps(heading, rows):
    items = ''.join(f'<li><h3>{escape(title)}</h3><p>{escape(copy)}</p></li>' for title, copy in rows)
    return f'<section class="wrap milestones"><h2>{escape(heading)}</h2><ol>{items}</ol></section>'


def oem():
    return """
    <section class="wrap pair"><div><h2>Build to your drawing</h2>
    <p>Share the part reference, revision and intended quantities. Identify approved components,
    critical dimensions and any restrictions on substitutions. Arrange a secure exchange before sending drawings.</p>
    <a href="/rfq/?topic=oem-manufacturing&amp;product=Build%20to%20drawing">Request a drawing review</a></div>
    <div><h2>Develop a new assembly</h2>
    <p>Describe the job the assembly must do, the space it occupies and the connections to the rest of the machine.
    Agree on the prototype tests before committing to tooling.</p>
    <a href="/services/">Compare engineering services</a></div></section>
    """ + steps('From first article to repeat orders', [
        ('Review the specification', 'Define who owns the design and who can approve a change. Record the drawing revision, interfaces, expected annual demand and inspection plan.'),
        ('Build and assess samples', 'Agree the sample quantity and witness points. Check the agreed dimensions and performance against acceptance limits. Record any deviations for review.'),
        ('Release a pilot batch', 'Review assembly instructions, tooling, inspection sampling and traceability. Resolve changes before approving a repeat order.'),
        ('Plan serial supply', 'Confirm batch sizes, packaging, delivery terms and records to accompany the shipment. Agree how supplier or drawing changes will be reviewed.')
    ]) + """
    <div class="wrap buyer-links"><a href="/company/capabilities/#tour">See the Bengaluru factory</a>
    <a href="/resources/engineering-records/">Review inspection checklists</a>
    <a href="/company/international/">Source from overseas</a></div>"""


def records():
    # Planning aids only. No production measurements, certifications or implied test results.
    sections = [
        ('motor', 'Motor test plan', 'Motor performance review', [
            ('Identification', 'Part and serial number, winding variant, drawing revision, controller and test date.'),
            ('Test conditions', 'Supply, ambient temperature, cooling arrangement, mounting, load profile and duration at each point.'),
            ('Measurements', 'Record simultaneous shaft torque and speed, input power and temperature rise. Record transient limits separately.'),
            ('Decision', 'Compare each result with its agreed limit. Identify the test equipment, calibration reference, witness and sign-off.')
        ]),
        ('harness', 'Wiring harness inspection checklist', 'Harness inspection records', [
            ('Drawing review', 'Match the build to the wiring diagram, connector list, approved substitutions and drawing revision.'),
            ('Physical inspection', 'Check branch lengths, labels, strain relief, connector orientation and termination against the agreed drawing.'),
            ('Electrical checks', 'Compare each connector and cavity with the pin map. Verify continuity along each intended path and check for unintended connections.'),
            ('Release record', 'Identify the assembly, test fixture, inspection date, results and any corrective work. Agree how the shipment will be traced to the report.')
        ]),
        ('first-article', 'First article and shipment records', 'First article and batch documentation', [
            ('Part identification', 'Customer order, part reference, drawing revision, sample identifier and production location.'),
            ('Dimensional report', 'For each numbered characteristic, record the nominal value, tolerance, measured result, instrument and disposition.'),
            ('Supporting documents', 'List required material records, inspection reports, approved deviations and any external laboratory evidence.'),
            ('Shipment', 'Agree labels, serial or lot references, quantities and any certificate of conformity. Identify the person authorised to release the batch.')
        ])
    ]
    html = """<div class="wrap"><p>Use these planning examples to specify records with your enquiry.
    Actual tests, document availability and acceptance limits depend on the agreed order.</p>
    <nav class="quick-links" aria-label="Inspection checklists">"""
    html += ''.join(f'<a href="#{key}">{title}</a>' for key, title, *_ in sections)
    html += '</nav></div>'
    for key, title, purpose, rows in sections:
        fields = ''.join(f'<div><dt>{name}</dt><dd>{text}</dd></div>' for name, text in rows)
        html += f"""<section class="wrap record-plan" id="{key}"><div><h2>{title}</h2>
            <a class="btn text" href="/rfq/?topic=engineering-records&amp;product={quote(purpose)}">Request these records</a>
            </div><dl>{fields}</dl></section>"""
    return html + """<section class="wrap record-plan" id="example"><div>
    <div class="kicker">Illustrative inspection entry</div><h2>How to record a shaft measurement</h2>
    <p>These sample values explain the report format. They do not represent a tested Mecwin part.</p></div>
    <div><table><caption>Example dimensional check</caption>
    <tbody><tr><th scope="row">Drawing feature</th><td>Shaft diameter A</td></tr>
    <tr><th scope="row">Drawing limits</th><td>19.98–20.02 mm</td></tr>
    <tr><th scope="row">Example reading</th><td>20.01 mm</td></tr>
    <tr><th scope="row">Review</th><td>Within the stated limits</td></tr></tbody></table>
    <p>Record the instrument ID, calibration status and measurement conditions.
    Apply the agreed decision rule before releasing the part.</p></div></section>
    <div class="wrap buyer-links"><a href="/facilities/testing-validation/">Testing facilities</a>
    <a href="/company/quality/#documents">Supplier qualification documents</a>
    <a href="/resources/application-examples/">Engineering examples</a></div>"""


def applications():
    return """
    <section class="wrap record-plan" id="pump"><div><div class="kicker">Catalogue comparison</div>
    <h2>Two 0.18 kW motors for different pump speeds</h2>
    <p>A replacement pump motor has to match the driven speed as well as shaft power. These two 50 Hz models share a frame size and output.</p></div>
    <div><table><caption>Process pump motors · Frame 63</caption>
    <thead><tr><th scope="col">Model</th><th scope="col">Poles</th><th scope="col">Speed</th></tr></thead>
    <tbody><tr><th scope="row">T3A631-2</th><td>2</td><td>2,850 rpm</td></tr>
    <tr><th scope="row">T3A632-4</th><td>4</td><td>1,400 rpm</td></tr></tbody></table>
    <p>At the same shaft power the slower motor supplies roughly twice the torque. Check the pump curve,
    coupling dimensions and starting load before choosing either model.</p>
    <a href="/Documents/Mecwin%20Induction%20Motors%20for%20Process%20Industry.pdf#page=2">Process pump catalogue, pages 2–3</a>
    </div></section>
    <section class="wrap record-plan" id="panel"><div><div class="kicker">Drawing review</div>
    <h2>Control panel for a 300 hp submersible pump</h2>
    <p>The published project drawing set for a refinery pump shows how the mechanical layout relates to the electrical design.</p></div>
    <div><h3>What to check before ordering</h3>
    <p>Compare the external views on page 2 with available access and cable entry space. Use the internal layout on page 3 to identify which components need maintenance access.</p>
    <p>Pages 4–5 show supply and auxiliary circuits. Confirm the incoming supply and the boundary between panel wiring and site installation with the project engineer.</p>
    <a href="/Documents/agriculture/Download%20300hp%20controller%20details.pdf#page=2">View the project drawings</a>
    <p>These drawings illustrate the design scope. Commissioning results and site acceptance are outside this document.</p></div></section>
    <div class="wrap buyer-links"><a href="/resources/motor-selection/#torque">Calculate shaft torque</a>
    <a href="/products/control-panel-wiring/">Control panel wiring</a>
    <a href="/resources/engineering-records/">Plan inspection records</a></div>"""


def international():
    markets = [
        ('United States', 'Identify the NEMA frame or customer drawing and 60 Hz supply where applicable. Include the delivery ZIP code and any required product documentation.', 'US sourcing'),
        ('United Kingdom', 'Include the duty cycle, mounting arrangement, postcode and documentation requirements. The Rugby engineering and sales office can help review project requirements.', 'UK sourcing'),
        ('European Union', 'Specify the destination country, IEC frame where applicable, supply and conformity documents needed for the intended use. Confirm availability for the proposed model.', 'EU sourcing'),
        ('Other destinations', 'Include your country, operating environment, supply and local requirements. Ask the Bengaluru team to confirm the documentation and delivery arrangements.', 'Export sourcing')
    ]
    cards = ''.join(f'<div><h3>{market}</h3><p>{body}</p><a href="/rfq/?topic=international&amp;product={quote(label)}">Request a quote for this market</a></div>'
                    for market, body, label in markets)
    return f'<section class="wrap section" id="destinations"><h2>Where will the equipment be delivered?</h2><div class="markets-list">{cards}</div></section>' + steps('Planning an international order', [
        ('Separate costs', 'Request a breakdown for tooling, engineering, sample builds and production volumes. Confirm the quoting entity, currency, lead time and minimum order for the part.'),
        ('Agree on samples', 'Identify the dimensions and operating points for inspection. Set witness requirements, the acceptance process and who approves serial production.'),
        ('Define delivery', 'Agree on export packing, labels, required shipping documents, freight responsibilities and the named delivery point before placing the order.'),
        ('Plan service', 'Confirm the support contact, applicable written warranty and return process. Keep the purchase order, serial number and inspection records with the equipment.')
    ])


def technical_index(catalog, base, models, handling):
    """Preserve legacy links and provide a static directory when filtering is unavailable."""
    groups = {}
    for product in catalog:
        category = product['category'].replace('defense', 'defence').replace('fiber optics', 'fibre optics')
        terms = ' '.join([product.get('summary', ''), *models(product)])
        if category == 'Fibre optics and telecom':
            terms += ' fiber optics ftth telecom'
        url = product['url'].removeprefix(base)
        anchor = f'<a href="{escape(url)}" data-terms="{escape(terms)}">{escape(product["name"])}</a>'
        groups.setdefault(category, []).append(anchor)
    grouped = ''.join(f'<section><h2>{escape(category)}</h2>{"".join(items)}</section>'
                      for category, items in groups.items())
    wheels = ' '.join(item['model']+' '+item['name'] for item in handling)
    return f"""
    <nav class="buyer-links" id="select-product" aria-label="Selection tools">
    <a href="/products/">Browse product families</a><a href="/resources/motor-selection/">Select a motor</a>
    <a href="/resources/#catalogues">PDF catalogues</a></nav>
    <div class="doc-search" hidden><label for="model-query">Find a technical page</label>
    <input type="search" id="model-query" placeholder="Try 31MET, steering or pump">
    <span id="model-count" role="status"></span></div>
    <div class="model-directory" id="applications">{grouped}
    <section><h2>Model comparison</h2>
    <a href="/industries/material-handling/" data-terms="{escape(wheels)}">Drive wheels, motors &amp; actuators</a>
    <a href="/products/industrial-motors/" data-terms="BLDC PMDC LV HV">Industrial motor ranges</a></section>
    </div>
    <div class="buyer-links" id="sourcing"><a href="/company/international/">International sourcing</a>
    <a id="it-supply" href="/company/public-sector/">Public sector &amp; IT procurement</a>
    <a href="/products.json">Product data (JSON)</a></div>"""


def locations():
    return """
    <section class="record-plan"><div><h2>Bengaluru, India</h2>
    <p>Mecwin Technologies India Pvt. Ltd.</p></div>
    <dl><dt>Sales and administration</dt><dd>2/106, 3rd Floor, Kassia Udyog Bhawan, 17th Cross,
    Service Road, Vijayanagar, Magadi, Bengaluru 560040, India</dd>
    <dt>Manufacturing, assembly and testing</dt><dd>Mecwin Infinity Tech Park, #42/2, opposite Machohalli Lake,
    K.G. Lakkenahalli Road, Bengaluru North 560091, India</dd></dl></section>
    <section class="pair"><div><h2>Rugby, United Kingdom</h2>
    <p>Engineering and sales office<br>12 Amber Close, Rugby CV22 5GE</p>
    <a href="mailto:sales@mecwinindia.com">sales@mecwinindia.com</a></div>
    <div><h2>Houston, United States</h2><p>US representative<br>Indus USA Inc, 18510 Green Land Way, Ste E, Houston, TX 77084</p>
    <a href="mailto:info@indus-usa.com">info@indus-usa.com</a></div></section>
    <div class="buyer-links"><a href="/company/about/">Company history</a><a href="/company/capabilities/#tour">Factory tour</a>
    <a href="/contact/company-contacts.html">Sales and service contacts</a><a href="/company/international/">International sourcing</a></div>"""


def community():
    activities = [
        (3, '5 July 2025', 'Drinking water system', 'Haalenahalli village, Muttigehirahalli, Hassan'),
        (2, '20 March 2025', 'School sanitation facilities', 'Government school in Yadehalli, Sakleshpur'),
        (1, '13 August 2024', 'Speaker and amplifier', 'Government school in Tindlu, Vidyaranyapura, Bengaluru')
    ]
    return '<div class="community-list">' + ''.join(
        f'<article><img src="/images/CSR%20Activities_{photo}.webp" alt=""><div><small>{date}</small>'
        f'<h2>{name}</h2><p>{location}</p></div></article>'
        for photo, date, name, location in activities) + '</div>'


def careers():
    return """
    <section class="pair" id="switcher_6892f3dcc5125"><div><h2 id="professional-opportunities-heading">Open positions</h2>
    <p>There are currently no vacancies listed. To be considered for future openings, send your CV and area of interest to our people team.</p>
    <a href="mailto:hr@mecwinindia.com">hr@mecwinindia.com</a></div>
    <div><h2>Working at Mecwin</h2><p>Explore the design, manufacturing and validation work carried out by our teams in Bengaluru.</p>
    <a href="/company/capabilities/#tour">See the factory</a></div></section>
    <section><h2>Candidate privacy</h2>
    <p>Share only the experience and contact details relevant to your application. Leave out identity documents,
    bank details and confidential work samples. For questions about storage or deletion of a CV, contact
    <a href="mailto:hr@mecwinindia.com">the people team</a>.</p></section>"""


def field_brief(item, utility=False):
    topic, question, inputs, review = item
    if utility:
        return f'''<section class="pair"><div><h2>{escape(question)}</h2><p>{escape(review)}</p></div>
        <div><h2>Utility tender brief</h2><p>{escape(inputs)}</p>
        <a href="/rfq/?topic=public-sector&amp;scope=automation&amp;product=Lighting%20circuit%20monitoring">Discuss tender scope</a></div></section>'''
    target = '/digital/' + topic + '/'
    label = 'SCADA engineering' if topic == 'scada' else 'Industrial IoT'
    return f"""
    <section class="pair"><div><h2>{escape(question)}</h2><p>{escape(review)}</p></div>
    <div><h2>What to include in the brief</h2><p>{escape(inputs)}</p>
    <a href="{target}#enquiry">Discuss the installation</a></div></section>
    <div class="buyer-links"><a href="{target}">{label}</a>
    <a href="/digital/iot/#applications">Compare monitoring needs</a>
    <a href="/ProductCatagory/IoT/index.html">All monitoring applications</a>
    <a href="/Documents/MECWIN%20-%20IOT.pdf">IoT brochure (PDF)</a></div>"""
