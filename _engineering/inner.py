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
    'agriculture': 'How much water must reach the field each day?',
}

# A design decision for each market. The linked photographs show Mecwin's
# own processes, independently of the illustrative industry scenes above.
FIELD_NOTES = {
    'aerospace-space-defence': (
        'How much air must the fan move at altitude?',
        'Give us the airflow and pressure drop at each operating altitude. A fan selected from a sea-level test alone may move too little air through a crowded equipment rack.',
        'works/testing', 'Motor test equipment', 'testing-validation'),
    'defence': (
        'Which interfaces must stay unchanged?',
        'For a replacement drive, start with the mounting points, available space and supply. Agree on a secure exchange with our team before sharing any controlled drawings.',
        'works/turning', 'CNC turning', 'cnc-machining'),
    'drones-uavs': (
        'How long will the aircraft hover?',
        'A thrust reading at take-off tells only part of the story. Give us the hover time and propeller limits so we can discuss current draw and temperature over the flight.',
        'works/balance', 'Rotor balancing', 'motor-manufacturing'),
    'industrial': (
        'Can the conveyor restart fully loaded?',
        'A line can stop with every station occupied. Tell us the load on the belt and how quickly it must get moving again. We can then check starting torque alongside the normal running duty.',
        'works/testing', 'Motor test equipment', 'testing-validation'),
    'material-handling': (
        'What happens on the steepest ramp?',
        'Tell us the loaded truck mass, wheel diameter, gradient and restart conditions. The torque needed to pull away on a ramp can determine which drive wheel fits the job.',
        'works/gear', 'Gear cutting', 'cnc-machining'),
    'off-highway': (
        'How often does the pump start under pressure?',
        'Two machines with the same pump can put different demands on a motor. Share the pressure at start-up, the time spent lifting and the wait between cycles.',
        'works/testing', 'Motor test equipment', 'testing-validation'),
    'process-chemical': (
        'What changes as the process warms up?',
        'A mixer may need its highest torque when the contents are cold. Describe the material at start-up and at working temperature so both conditions enter the drive review.',
        'works/turning', 'CNC turning', 'cnc-machining'),
    'oil-gas': (
        'Does the nameplate match the installation?',
        'Bring the site classification and ambient temperature limits to the first review. Match the exact motor, its markings and certificate scope to the equipment specification.',
        'works/stator', 'Stator assembly equipment', 'motor-manufacturing'),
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
