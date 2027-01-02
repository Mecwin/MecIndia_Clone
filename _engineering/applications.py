"""Static application guidance for OEM buyers. Keep ratings in their existing records."""
from html import escape
from pathlib import Path
import re
from typing import NamedTuple
from urllib.parse import quote


class Choice(NamedTuple):
    label: str
    advice: str
    inputs: str
    reference: str

    @property
    def anchor(self):
        return 'use-' + re.sub('[^a-z0-9]+', '-', self.label.lower()).strip('-')


def read_guides():
    questions, choices = {}, {}
    for row in Path(__file__).with_suffix('.txt').read_text().splitlines():
        if not row or row.startswith('#'):
            continue
        if row.startswith('['):
            key, question = row[1:-1].split('|')
            assert key not in questions and question.endswith('?'), row
            questions[key] = question
            choices[key] = []
        else:
            entry = Choice(*row.split('|'))
            assert all(entry) and entry.reference != key, row
            choices[key].append(entry)
    for key, entries in choices.items():
        assert len(entries) == len({entry.anchor for entry in entries}) == 3, key
    return questions, choices


QUESTIONS, CHOICES = read_guides()

# Use the actual linked publication or an image of the relevant operation.
PHOTOS = {
    'electrical-design':'works/stator', 'mechanical-design':'works/engineering',
    'testing-validation':'works/testing', 'drive-development':'works/controls',
    'harness-manufacturing':'works/harness-set', 'actuator-manufacturing':'ranges/actuator',
    'oem-manufacturing':'works/production', 'quality':'works/testing',
    'geared-motors':'works/gear',
    'steering':'steering', 'industrial-motors':'ranges/electric',
}
REFERENCE_LABELS = {
    'pump-motor-speed':'Compare shaft torque at equal power',
    'pump-control-panel':'Trace a pump panel connection',
    'drive-wheel-speed':'Calculate wheel speed',
    'frameless-motor-fit':'Check a frameless motor fit',
    'uav-propeller-load':'Compare propeller test data',
    'instrument-cable':'Check a signal cable',
    'motor-selection':'Shaft torque calculator',
    'quality':'Quality records and approval status',
    'electrical-design':'Motor design',
    'oem-manufacturing':'From prototype to production',
    'engineering-records':'Drawings and inspection records',
    'iot':'Nethra remote monitoring',
}


def guide(key, pages, paths, names, studies, icon):
    """All advice and direct links work without scripting, including deep links."""
    controls, panels = [], []
    for n, item in enumerate(CHOICES[key], 1):
        label = escape(item.label)
        ref = item.reference
        photo = PHOTOS.get(ref) or (studies[ref][2] if ref in studies else pages[ref]['img'])
        assert Path('assets', photo+'.webp').is_file(), photo
        art = ' is-part' if photo.startswith(('ranges/', 'sections/')) or photo=='control' else ''
        target = paths[ref] + ('#approvals' if key=='oil-gas' and ref=='quality' else '')
        context = quote(item.label, safe='')
        controls.append(f'''<a href="#{item.anchor}" id="pick-{n}"><span>0{n}</span>{label}{icon("arrow")}</a>''')
        panels.append(f'''<article id="{item.anchor}" class="use-case">
            <div class="use-notes"><h3>{label}</h3><p>{escape(item.advice)}</p>
            <div class="use-inputs"><strong>What to specify</strong>{escape(item.inputs)}</div>
            <a class="use-enquire" href="/rfq/?topic={key}&amp;product={context}" aria-label="Discuss this application – {label}">Discuss this application {icon("ne")}</a></div>
            <a class="use-reference{art}" href="{target}"><img alt="" loading="lazy" src="/assets/{photo}.webp">
            <span>{escape(REFERENCE_LABELS.get(ref,names[ref]))}{icon("arrow")}</span></a>
        </article>''')
    return f'''<section class="use-guide" id="application-guide" aria-labelledby="application-question">
        <div class="use-picker"><div class="kicker">Application guide</div>
        <h2 id="application-question">{escape(QUESTIONS[key])}</h2>
        <div class="use-options">{''.join(controls)}</div></div>
        <div class="use-content">{''.join(panels)}</div></section>'''


def add_schema(graph, key, url, photo, org_id):
    page = graph[2]
    page.update(image=photo, publisher={'@id':org_id})
    parts = page.setdefault('hasPart', [])
    for item in CHOICES[key]:
        parts.append({'@type':'WebPageElement', 'name':item.label, 'url':url+'#'+item.anchor,
                      'description':item.advice})


# Company profile p.12. Examples identify configurations, not rated performance.
OUTRUNNERS = [('2807','1,300 / 1,500 / 1,700','7″'), ('3115','900','10″'),
              ('6215','160 / 170 / 200 / 320','20–22″'), ('8025','190','25″')]


def drone_examples():
    entries = ''.join(
        f'<tr><th scope="row"><a href="/industries/drones-uavs/{code}/">{code}</a></th><td>{kv}</td><td>{prop}</td>'
        f'<td><a href="/rfq/?topic=drone-motors&amp;product={code}%20motor%20test%20data" aria-label="Request data for the {code} motor">Request data</a></td></tr>'
        for code,kv,prop in OUTRUNNERS)
    return f'''<section class="propeller-guide wrap" id="propellers">
        <div class="kicker">Outrunner motors</div><h2>Start with propeller clearance</h2>
        <p>These combinations are examples from Mecwin’s range. KV indicates motor speed per volt at no load.
        Confirm the exact winding, battery voltage and propeller before comparing thrust, current and temperature.</p>
        <div tabindex="0" role="region" aria-label="Motor and propeller examples">
        <table><thead><tr><th scope="col">Motor</th><th scope="col">KV options</th>
        <th scope="col">Propeller</th><th scope="col">Enquiry</th></tr></thead><tbody>{entries}</tbody></table></div>
        <p>Other windings may be available. For sustained flight, ask for the duration and cooling conditions behind each test.
        <a href="/resources/uav-propeller-load/">See how propeller choice changes the load</a></p></section>'''


# Keep the short navigation names. Use the equipment and application in search titles.
TITLES = {
    'aerospace-space-defence':'Aerospace Motors, Actuators & Wiring Harnesses',
    'defence':'Defence Motors, Actuators & Cable Assemblies',
    'drones-uavs':'Drone & UAV Propulsion for Multirotor and Fixed-Wing Flight',
    'industrial':'Industrial Automation Motors, Drives & Actuators',
    'off-highway':'Off-Highway Motors for Hydraulic Pumps & Auxiliary Drives',
    'process-chemical':'Motors & Drives for Process Pumps and Chemical Mixers',
    'oil-gas':'Oil & Gas Motor Selection for Pumps and Compressors',
    'agriculture':'Electric Tractor Powertrains & Solar Irrigation Pumps',
    'motors':'Industrial, Geared & Custom Electric Motors for OEMs',
    'controllers':'Motor Controllers for Industrial Drives & Solar Pumps',
    'actuators':'Linear, Rotary & Integrated Servo Actuators',
    'drone-motors':'Brushless Drone Motors – Propeller Sizes & KV Options',
    'custom-motors':'Custom Electric Motor Design & OEM Manufacturing',
    'custom-actuators':'Custom Electric Actuators for OEM Equipment',
    'geared-motors':'Geared Motors for Wheel Drives, Lifts & Conveyors',
    'linear-actuators':'Electric Linear Actuators for Lifting & Positioning',
    'frameless-motors':'Frameless BLDC Motors – Torque, Dimensions & Fit',
    'multirotor-motors':'Brushless Multirotor Motors for UAVs & Spraying Drones',
    'heavy-lift-drone-motors':'Heavy-Lift Drone Motors for High-Payload UAVs',
    'fixed-wing-uav-motors':'Fixed-Wing UAV Motors for Climb & Cruise',
    'custom-uav-motors':'Custom UAV Motors for Airframe Integration',
    'fpv-drone-motors':'Brushless FPV Drone Motors – Frame, Propeller & KV',
    'rotary-actuators':'Electric Rotary Actuators for Positioning & Indexing',
    'integrated-servo-actuators':'Integrated Servo Actuators for Precision Motion',
    'electromechanical-actuators':'Electromechanical Actuators for Linear & Rotary Motion',
    'aerospace-wiring-harnesses':'Aerospace Wiring Harnesses for Aircraft Systems',
    'defence-wiring-harnesses':'Defence Wiring Harnesses for Power & Signal Connections',
    'industrial-wiring-harnesses':'Industrial Wiring Harnesses for Machines & Robotics',
    'control-panel-wiring':'Control Panel Wiring & Labelled Cable Assemblies',
    'custom-cable-assemblies':'Custom Cable Assemblies from Drawings or Samples',
    'agv':'AGV Drive Motors for Automated Guided Vehicles',
    'amr':'Drive Motors for Autonomous Mobile Robots (AMRs)',
    'steering':'Electric Steering Motors for Material Handling',
    'lift-drives':'Lift Motors for Scissor Lifts & Hydraulic Systems',
    'conveyors':'Conveyor Drive Motors for Belts, Rollers & Sorters',
    'traction':'Traction Motors for Electric Material Handling Equipment',
    'hydraulic-pumps':'Hydraulic Pump Motors for Lifts & Mobile Equipment',
}
OFFER = {
    'agriculture':'Electric traction and solar irrigation',
    'aerospace-space-defence':'Cooling, positioning and onboard connections',
    'defence':'Replacement drives and new assemblies',
    'drones-uavs':'Match the motor to the propeller and battery',
    'industrial':'From a conveyor roller to a positioning axis',
    'material-handling':'Travel, lift and steering drives',
    'off-highway':'Power for the hydraulic circuit and moving attachments',
    'process-chemical':'Will your pump start when the fluid is cold?',
    'oil-gas':'Check the installation before choosing a motor',
}
