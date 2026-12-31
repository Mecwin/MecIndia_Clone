"""Application notes and diagram keys for the individual engineering pages."""
from html import escape


# Questions introduce the existing selection notes. No extra product ratings.
SELECTION = {
    'motors': 'How long does the motor carry its peak load?',
    'controllers': 'Where will the controller sit in the machine?',
    'actuators': 'Does the load move in a straight line or around a joint?',
    'drone-motors': 'How much thrust must each motor sustain?',
    'frameless-motors': 'What takes the place of the motor housing?',
    'geared-motors': 'What happens at the output shaft when the load reverses?',
    'custom-motors': 'How will you know the prototype is ready?',
    'multirotor-motors': 'How does the motor perform at hover?',
    'heavy-lift-drone-motors': 'How long does the aircraft carry its heaviest load?',
    'fpv-drone-motors': 'Will the motor fit the frame and propeller?',
    'fixed-wing-uav-motors': 'What changes between climb and cruise?',
    'custom-uav-motors': 'What should the propulsion test measure?',
    'linear-actuators': 'What holds the load when power is off?',
    'rotary-actuators': 'How precisely must the joint stop and hold?',
    'electromechanical-actuators': 'How will the motor move the load?',
    'integrated-servo-actuators': 'Where does the position loop close?',
    'custom-actuators': 'What needs clearance through the full stroke?',
    'aerospace-wiring-harnesses': 'Where will each branch run?',
    'defence-wiring-harnesses': 'Which components and records need approval?',
    'industrial-wiring-harnesses': 'Which sections move with the machine?',
    'custom-cable-assemblies': 'What can we learn from your sample?',
    'control-panel-wiring': 'Can a technician reach every terminal?',
    'agriculture': 'Surface or submersible pump?',
}

# A design decision for each market. The linked photographs show Mecwin's
# own processes, independently of the illustrative industry scenes above.
FIELD_NOTES = {
    'aerospace-space-defence': (
        'How much space does a 60 mm core need?',
        'In a joint with 100 mm of axial space, a 60 mm stator core leaves 40 mm for the winding ends and other components. Put the bearings, encoder and cable exit on the same section drawing before committing to the housing.',
        'works/turning', 'CNC turning', 'mechanical-design'),
    'defence': (
        'Can a cable pass continuity and still need rework?',
        'The MWH-PC-2601 instrument lead has a screened pair and a separate shield termination. A continuity test can confirm the signal path while missing an open shield. Specify the bond check as a separate acceptance step.',
        'works/harness-set', 'Cable assembly', 'harness-manufacturing'),
    'drones-uavs': (
        'What does an extra 1.2 A buy?',
        'At 48 V and 50% throttle, the P60 Pin KV170 produces 685 gf more static thrust with a 22 × 6.6 propeller than with a 20 × 6. Current rises from 5.4 A to 6.6 A. For an endurance comparison, measure both at the same hover thrust.',
        'works/balance', 'Rotor balancing', 'testing-validation'),
    'industrial': (
        'Will the joint tolerate a four-second peak?',
        'Mecwin’s 3 N·m frameless motor has a 4 N·m peak rating for four seconds. A positioning cycle with repeated peaks also needs a thermal check. Include the dwell time, holding torque and cooling path in the test plan.',
        'works/testing', 'Motor test equipment', 'testing-validation'),
    'material-handling': (
        'What turns a 3,000 rpm motor into a 1.5 m/s drive?',
        'For a 180 mm wheel rolling without slip, 1.5 m/s works out to about 159 rpm. A motor running at 3,000 rpm would need an overall reduction of about 18.85 to 1. Check the loaded tyre diameter and ramp torque before choosing the gearbox.',
        'works/gear', 'Gear cutting', 'cnc-machining'),
    'off-highway': (
        'Can the harness follow the machine through full travel?',
        'On a moving attachment, the shortest cable route can pull on a connector at full extension. Mark the clamps and measure the service loop at both stops. On a screened signal pair, include a shield bond check after the movement test.',
        'works/harness-set', 'Cable assembly', 'harness-manufacturing'),
    'process-chemical': (
        'Can two 0.18 kW motors drive the same pump?',
        'At 50 Hz, two frame 63 motors deliver about 0.60 N·m at 2,850 rpm and 1.23 N·m at 1,400 rpm respectively. The slower motor supplies roughly twice the torque. A directly coupled impeller also runs at about half the speed, changing the flow and head.',
        'works/testing', 'Motor test equipment', 'testing-validation'),
    'oil-gas': (
        'Will the pump panel fit through the door?',
        'On a 300 hp refinery pump panel drawing, the cabinet stands 2,000 mm high. The canopy adds another 200 mm. Verify access, floor openings and cable entry against the released drawing before preparing the site.',
        'works/engineering', 'Engineering workshop', 'mechanical-design'),
    'agriculture': (
        'How much water must the pump deliver each hour?',
        'For example, a farm needing 60 m³ a day over six effective pumping hours needs an average flow of 10 m³/h. Check the pump curve at the total head and allow for changes in sunlight and water level through the season.',
        'works/testing', 'Motor test equipment', 'testing-validation'),
}

# Keys match the marked parts in the accessible source diagrams. The static
# figure and original caption are always present, including without JavaScript.
READINGS = {
    'pmsm': [
        ('a','Phase A','The solid blue trace crosses zero upwards at 0°. Use it as the reference for one electrical cycle.'),
        ('b','Phase B','Follow the dashed line to its rising zero crossing at 120°. That is one third of an electrical cycle after phase A.'),
        ('c','Phase C','The dotted line crosses zero upwards at 240°. Another 120° brings the sequence back to phase A.'),
    ],
    'pmdc': [
        ('brush','Brushes','The brushes stay in place while the copper segments turn beneath them. This sliding contact is where wear occurs.'),
        ('contact','Commutator','Each copper segment connects to one end of the winding. The contacts exchange sides as the rotor turns.'),
        ('coil','Rotor coil','The coil turns between the magnet poles. Reversing the current at the right point keeps torque acting in the same direction.'),
    ],
    'ac-induction': [
        ('field','Field speed','A four-pole field at 50 Hz rotates at 120 × 50 ÷ 4 = 1,500 rpm. This is the synchronous speed.'),
        ('load','Rotor speed','The rotor runs at 1,455 rpm in this example. Its speed is 45 rpm below that of the rotating field.'),
        ('slip','Slip','Divide the 45 rpm difference by the field speed. At this operating point, 45 ÷ 1,500 = 0.03, or 3%.'),
    ],
    'axial-flux': [
        ('rotors','Rotors','The two outer discs turn together. Each carries magnets facing the stationary coils.'),
        ('stator','Stator','The coils sit between the rotor discs. This central section stays still as the shaft rotates.'),
        ('flux','Flux path','Follow the arrows across both air gaps. The local flux runs parallel to the shaft and reverses at the next pole.'),
    ],
    'eesm': [
        ('ac','AC supply','Alternating current in the stator coils creates a rotating magnetic field.'),
        ('dc','DC excitation','The rotor winding has its own DC supply. Changing the excitation current changes the strength of its magnetic field.'),
        ('torque','Shaft torque','Once the rotor synchronises, both fields turn at the same speed. Their interaction produces torque at the shaft.'),
    ],
}


def diagram_controls(key):
    if key == 'bldc':
        choices=[(str(i),str(i),'') for i in range(1,7)]
        label='Switching step'
    else:
        choices=READINGS[key]
        label='Explore the diagram'
    items=''.join(f'<button type="button" data-part="{code}" data-note="{escape(note)}" aria-pressed="false">{name}</button>'
                  for code,name,note in choices)
    return f'''<div class="reading" hidden><div class="reading-label">{label}</div>
        <div role="group" aria-label="{label}">{items}</div><p role="status"></p></div>'''


# Percentages locate parts on the published 760 x 550 cutaways, independent of page width.
SHAFT = (21, 58, 'Output shaft', 'The shaft carries torque to the load. Check the coupling and the radial load on the bearings.')
COIL = (48, 30, 'Stator windings', 'Current in the fixed copper windings creates the field that drives the rotor.')
PARTS = {
    'bldc': [COIL, (56, 46, 'Permanent magnets', 'The rotor follows the sequence of fields produced by the electronic controller.'), SHAFT],
    'pmsm': [COIL, (57, 48, 'Rotor', 'The magnets turn with the rotating stator field. A drive can control torque by adjusting the phase currents.'), SHAFT],
    'pmdc': [(57, 47, 'Armature', 'The winding turns with the armature inside the stationary magnetic field.'),
             (42, 52, 'Commutator end', 'At this end the rotating contacts switch the current carried by the armature.'), SHAFT],
    'ac-induction': [COIL, (56, 47, 'Cage rotor', 'The speed difference between the rotor and field induces current in the bars.'), SHAFT],
    'axial-flux': [(63, 29, 'Magnet poles', 'The coloured sectors mark alternate poles across the face of the disc.'),
                   (47, 48, 'Rotor disc', 'The wide disc places the active region farther from the shaft. Flux crosses the air gap along the shaft axis.'),
                   (30, 56, 'Shaft', 'Allow room for the shaft support and check the axial load on the bearings.')],
    'eesm': [COIL, (56, 46, 'Wound rotor', 'DC excitation sets the rotor field strength. The winding also adds heat that must be removed.'), SHAFT],
}


def annotated_motor(key, image):
    markers = ''.join(
        f'<button type="button" style="left:{x}%;top:{y}%" aria-label="{i}. {escape(name)}" '
        f'data-name="{escape(name)}" data-note="{escape(note)}" aria-pressed="false" hidden>{i}</button>'
        for i,(x,y,name,note) in enumerate(PARTS[key],1))
    return f'<div class="part-map" role="group" aria-label="Motor components">{image}{markers}</div>'
