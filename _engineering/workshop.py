"""Illustrated engineering notes. Use existing photographs and examples, never client testimonials."""
from html import escape as esc
from typing import NamedTuple


class Story(NamedTuple):
    label: str
    image: str
    caption: str
    title: str
    scene: str
    decision: str
    evidence: str
    action: str
    href: str
    pages: str


STORIES = {
    'design': Story(
        'Design', '/images/Our%20People.webp', 'Component review · Bengaluru',
        'Where will the heat go?',
        'Remove the housing from a motor and the joint can be shorter. The designer now has to find a route for heat to leave the windings. On a frameless motor that route runs through the surrounding machine.',
        'At the drawing review, put a section through the joint beside the load cycle. Mark where the stator touches the housing, how the bearings are located and how long the motor holds torque at rest.',
        'A section drawing, a duty cycle and an agreed temperature measurement point.',
        'Check frameless motor dimensions', '/products/frameless-motors/',
        'custom-motors actuators linear-actuators custom-actuators mechanical-design prototyping research-development actuator-manufacturing casting-foundry'),
    'machining': Story(
        'Machining', '/assets/works/turning.webp', 'CNC turning equipment · Bengaluru',
        'Two shafts can look identical',
        'A bearing can feel loose on one shaft and tight on another. The difference may be too small to see. The machinist needs the seat diameter, tolerance and surface finish from the same revision of the drawing.',
        'For an inspection record, identify the bearing seat and the datum first. Record the actual reading next to its limits. A second measurement at another position can help the inspector decide where to look for taper.',
        'The drawing revision, measurement position, instrument ID and actual readings.',
        'See a shaft measurement example', '/resources/engineering-records/#example',
        'geared-motors rotary-actuators precision-machining cnc-machining'),
    'balance': Story(
        'Balancing', '/assets/works/balance.webp', 'Rotor balancing equipment · Bengaluru',
        'What turns with the rotor?',
        'A bare rotor and a rotor carrying a hub are different assemblies. A technician preparing the balancing machine needs to know which parts rotate together when the motor is in service.',
        'Identify the hub, key and other rotating parts on the drawing. Agree which items are fitted for the check, where correction is allowed and what residual unbalance the assembly can accept.',
        'An assembly reference, the agreed balancing condition and an acceptance limit.',
        'Explore motor manufacturing', '/facilities/motor-manufacturing/',
        'drone-motors multirotor-motors fixed-wing-uav-motors heavy-lift-drone-motors custom-uav-motors fpv-drone-motors motor-manufacturing'),
    'testing': Story(
        'Testing', '/assets/testbench.webp', 'Motor test equipment · Bengaluru',
        'A second start on a warm motor',
        'A drive can run comfortably through a shift and still struggle to restart a loaded conveyor. A short peak torque rating tells the engineer how long that particular rating applies. It leaves another question open. How soon must the motor do it again?',
        'Plot the start, run, stop and waiting periods. The test engineer can use that sequence to agree on the shaft load, supply conditions, speed and temperature readings for a representative trial.',
        'A time history of the load, the starting conditions and agreed pass criteria.',
        'Review the motor test plan', '/resources/engineering-records/#motor',
        'motors controllers integrated-servo-actuators electromechanical-actuators testing-validation drive-development electrical-design'),
    'harness': Story(
        'Wiring', '/assets/works/harness-set.webp', 'Branched cable assembly · Product example',
        'Which end of the connector are you looking at?',
        'A connector drawing can show the mating face or the wire entry side. Read it from the opposite side and the cavity positions can appear reversed. A technician needs that view identified before terminating the first wire.',
        'Trace one circuit from the connector reference and cavity number to the far end. Check the label, branch length and orientation against the released wire list, then agree on the continuity test.',
        'A marked connector view, wire list revision and inspection record for the assembly.',
        'Open the harness inspection checklist', '/resources/engineering-records/#harness',
        'aerospace-wiring-harnesses defence-wiring-harnesses industrial-wiring-harnesses custom-cable-assemblies control-panel-wiring harness-manufacturing electronics-assembly pcb-build-test'),
    'monitoring': Story(
        'Software', '/assets/plant.webp', 'Mecwin factory floor · Bengaluru',
        'When does a reading need a service call?',
        'A brief rise in motor current during start-up can be normal. The same reading after the pump reaches running speed deserves a closer look. A useful alert tells a technician what the pump was doing at the time.',
        'In the sample monitoring screen, compare normal operation, a sustained high reading and the recovery after service. Decide who should check the equipment, what they need to see and how to close the service record.',
        'A signal list, an alert rule and the service team’s response to a sample event.',
        'Try the pump monitoring example', '/digital/iot/#demo',
        'iot embedded-software scada solution-integration ai-development monitoring-pilot')
}
BY_PAGE = {page:key for key,story in STORIES.items() for page in story.pages.split()}


def related(page, arrow):
    if page not in BY_PAGE:
        return ''
    key = BY_PAGE[page]
    story = STORIES[key]
    return f'''<a class="workshop-link" href="/company/capabilities/#floor-{key}">
        <img loading="lazy" width="86" height="72" src="{story.image}" alt="">
        <span><small>Inside Mecwin · {esc(story.label)}</small>{esc(story.title)}</span>{arrow}</a>'''


def collection(arrow):
    navigation = []
    content = []
    for i,(key,story) in enumerate(STORIES.items(),1):
        navigation.append(f'<a href="#floor-{key}"><span>{i:02}</span>{esc(story.label)}</a>')
        content.append(f'''<article id="floor-{key}" aria-labelledby="story-{key}">
        <figure><img src="{story.image}" alt="" loading="lazy">
        <figcaption>{esc(story.caption)}</figcaption></figure>
        <div><div class="kicker">{esc(story.label)} · {i:02} / {len(STORIES):02}</div>
        <h3 id="story-{key}">{esc(story.title)}</h3>
        <p>{esc(story.scene)}</p><p>{esc(story.decision)}</p>
        <p class="deliverable"><strong>What to agree on</strong>{esc(story.evidence)}</p>
        <a class="btn text" href="{esc(story.href)}">{esc(story.action)} {arrow}</a></div>
        </article>''')
    return f'''<section class="floor-stories wrap" id="workshop">
      <div class="kicker">Inside Mecwin · Bengaluru</div><h2>Decisions on the factory floor</h2>
      <nav aria-label="Engineering stories">{''.join(navigation)}</nav>
      {''.join(content)}</section>'''
