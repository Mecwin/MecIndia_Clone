"""One catalogue. Menus, filters and application lists share the same destinations."""
from html import escape as esc
from urllib.parse import quote
from typing import NamedTuple

from applications import OUTRUNNERS

FAMILIES = {
    'motors':'Motors', 'controllers':'Controllers & Drives',
    'actuators':'Actuators', 'wiring-harnesses':'Wiring Harnesses',
}

INDUSTRIES = {
    'aerospace-space-defence':('Aerospace & Space','Air management, actuation and eVTOL'),
    'defence':('Ground Defence','Vehicle mobility and auxiliary systems'),
    'drones-uavs':('Drones & UAVs','FPV, agricultural and heavy-lift propulsion'),
    'industrial':('Industrial Automation','Induction, PMDC, BLDC and PMSM drives'),
    'material-handling':('Material Handling','Drive wheels, steering and automated vehicles'),
    'process-chemical':('Process & Chemical','Pump motors, drives and controls'),
    'oil-gas':('Oil & Gas','Low- and high-voltage flameproof motors'),
    'agriculture':('Agriculture','Electric traction and solar pumping'),
}


class Model(NamedTuple):
    duty: str
    advice: str
    inputs: str
    related: str


MODELS = {
    '3115':Model('FPV drones',
        'For a 10-inch FPV build, review the propeller load at the intended battery voltage. Check the electronic speed controller’s current limit through repeated acceleration.',
        'Battery voltage, propeller pitch, ESC current limit and flight duration.', 'fpv-drone-motors'),
    '2807':Model('FPV drones',
        'Start with frame clearance for a 7-inch propeller. Compare winding options at the same battery voltage and check the bolt pattern and shaft fit before committing to the airframe.',
        'Cell count, propeller, winding preference and motor mounting pattern.', 'fpv-drone-motors'),
    '6215':Model('Agricultural drones',
        'Check hover current with the tank full and again near the end of a spraying flight. Request measurements with your intended propeller and allow for the time between flights.',
        'Loaded take-off mass, rotor count, battery voltage, propeller pitch and hover time.', 'multirotor-motors'),
    '8025':Model('Heavy-lift propulsion',
        'Check clearance for a 25-inch propeller across the full airframe. Separate the short take-off peak from the thrust required during a sustained climb. Verify motor temperature over repeated flights.',
        'Loaded mass, rotor count, battery voltage, climb duration and time between flights.', 'heavy-lift-drone-motors'),
}
CONFIG = {code:(kv,prop) for code,kv,prop in OUTRUNNERS}
assert MODELS.keys() == CONFIG.keys()


def model_path(code):
    return f'/industries/drones-uavs/{code}/'


def model_title(code):
    return f'{code} Drone Motor | {MODELS[code].duty}'


def model_body(code, link, btn, picture):
    model = MODELS[code]
    kv, prop = CONFIG[code]
    return f'''<div class="wrap series-page">
    <div class="breadcrumbs">{link("home")} / {link("industries")} / {link("drones-uavs")} / {code}</div>
    <div class="series-layout"><section>
    <div class="kicker">{model.duty}</div><h1>{code} drone motor</h1>
    <p>{model.advice}</p>
    <dl><div><dt>KV options</dt><dd>{kv}</dd></div><div><dt>Propeller example</dt><dd>{prop}</dd></div></dl>
    <h2>For an engineering review</h2><p>{model.inputs}</p>
    <div class="actions">{btn('/rfq/?topic=drone-motors&product='+code+'%20motor%20test%20data','Request test data')}
    {btn('/resources/uav-propeller-load/','Compare propeller loads','text')}</div>
    <p class="series-note">KV describes no-load speed per volt. Confirm the winding, test voltage, propeller pitch, cooling and test duration before comparing thrust and current.</p></section>
    <aside><figure>{picture('ranges/drone','Brushless outrunner motor',True)}
    <figcaption>Representative outrunner · Confirm dimensions on the model drawing</figcaption></figure>
    <h2>Explore further</h2>{link(model.related)}
    <a href="/products/drone-motors/#propellers">Compare motor series</a>
    <a href="/rfq/?topic=drone-motors&amp;product={code}%20drone%20motor">Request a quote for {code}</a>
    </aside></div></div>'''


# Each entry has one destination. Existing catalogues own specifications and PDFs.
# A custom project goes to a scoped enquiry when no released record exists.
M, C, A, W = FAMILIES
PUMPS = '/ProductCatagory/Agriculture/Products.html/'
INDUSTRIAL = '/ProductCatagory/IndustrialAutomation/Products/'
HANDLING = '/industries/material-handling/?family='
def drive(group):
    return HANDLING+quote(group)+'#model-finder'


GROUPS = {
    'aerospace-space-defence': {
        'Air management': [
            (M,'Scavenge fan motors','aerospace-motors#scavenge-fan-motors'),
            (M,'Equipment cooling motors','aerospace-motors#cooling-motors')],
        'Actuation & positioning': [
            (M,'Door operation motors','rfq'),
            (M,'Frameless BLDC motors','frameless-motors'),
            (M,'Frameless bipolar stepper motors','aerospace-motors#stepper-motors'),
            (A,'Electromechanical actuators','electromechanical-actuators')],
        'Propulsion & interconnects': [
            (M,'eVTOL motors','aerospace-motors#evtol-motors'),
            (W,'Aircraft wiring harnesses','aerospace-wiring-harnesses')]},
    'defence': {
        'Traction & mobility': [
            (M,'UGV traction motors','rfq'),
            (M,'Wheel hub motors','defence-motors#in-wheel-hubs'),
            (M,'Traction drive motors','defence-motors#traction-drives')],
        'Auxiliary & support systems': [
            (M,'Electro-hydraulic pump motors','rfq'),
            (M,'Electric steering motors','defence-motors#steering-actuators'),
            (M,'Cooling fan motors','rfq')],
        'Related assemblies': [
            (A,'Custom actuators','custom-actuators'),(W,'Rugged wiring harnesses','defence-wiring-harnesses')]},
    'drones-uavs': {
        'FPV drones': [(M,code+' drone motor',model_path(code)) for code in ('3115','2807')],
        'Agricultural drones': [(M,'6215 drone motor',model_path('6215'))],
        'Heavy-lift propulsion': [(M,'8025 drone motor',model_path('8025'))],
        'Other propulsion requirements': [
            (M,'Custom drone motors','custom-uav-motors'),(M,'Fixed-wing UAV motors','fixed-wing-uav-motors'),
            (C,'Motor controller integration','controllers#use-bldc-or-pmsm-drive')]},
    'industrial': {
        'Induction motors': [
            (M,'Low-voltage induction motors','industrial-motors#LV'),
            (M,'High-voltage induction motors','industrial-motors#HV'),
            (M,'Slip-ring induction motors','industrial-motors#MEC60')],
        'DC & permanent magnet motors': [
            (M,'PMDC motors','industrial-motors#PMDC'),(M,'Standard BLDC motors','industrial-motors#BLDC'),
            (M,'Custom PMSM motors','rfq')],
        'Machine integration': [
            (C,'Motor controllers & drives','controllers'),(A,'Linear & rotary actuators','actuators'),
            (W,'Industrial wiring harnesses','industrial-wiring-harnesses')]},
    'material-handling': {
        'Travel & steering': [
            (M,'Traction drive wheels',drive('Drive wheels')),(M,'Power steering motors',drive('Steering motors')),
            (M,'AGV drive and steering units',drive('AGV & hub drives'))],
        'Cleaning & lifting': [
            (M,'Floor scrubber motors',drive('Floor scrubbers')),(A,'Lift actuators',drive('Actuators & other'))],
        'Off-highway equipment': [
            (M,'Hydraulic pump and auxiliary drives','off-highway'),
            (W,'Mobile equipment wiring harnesses','industrial-wiring-harnesses')]},
    'process-chemical': {
        'Induction & PMSM drives by pump type': [
            (M,'Diaphragm pump motors','rfq'),(M,'Metering & dosing pump motors','process-chemical#use-metering-or-dosing'),
            (M,'Gear pump motors','process-chemical#use-gear-or-progressive-cavity-pump'),
            (M,'Progressive cavity (screw) pump motors','process-chemical#use-gear-or-progressive-cavity-pump'),
            (M,'Lobe pump motors','rfq'),(M,'Peristaltic pump motors','rfq')],
        'Drive electronics': [(C,'Pump motor controllers','controllers')]},
    'oil-gas': {
        'Flameproof motor enquiries': [
            (M,'Low-voltage flameproof motors',INDUSTRIAL+'LowVoltageFlameproofInductionMotors.html'),
            (M,'High-voltage flameproof motors',INDUSTRIAL+'HighVoltageFlameproofMotors.html')]},
    'agriculture': {
        'Electric traction': [
            (M,'45 hp electric tractor powertrain','rfq'),(M,'Agricultural steering motors',PUMPS+'Steernig%20motor.html')],
        'Solar irrigation': [
            (None,'Solar DC submersible pumps',PUMPS+'solarDC/DCsubmersible.html'),
            (None,'Solar AC submersible pumps',PUMPS+'solarDC/DCsubmersible.html'),
            (None,'Solar DC surface pumps',PUMPS+'solarDC/DCsurface.html'),
            (None,'Solar AC surface pumps',PUMPS+'SolarAcPumps/solarAcSurface.html'),
            (C,'Solar pump controllers',PUMPS+'pumpController.html')],
        'Crop spraying & monitoring': [
            (M,'6215 agricultural drone motor',model_path('6215')),(None,'Nethra pump monitoring','iot')]},
}
assert list(INDUSTRIES)==list(GROUPS)
NOTES = {
    'oil-gas':'ATEX and PESO approvals are pending. Request a certificate covering the exact motor and installation before specifying it.',
    'defence':'Start with non-sensitive requirements. Arrange an approved channel before sharing controlled documents.',
    'agriculture':'For a 45 hp tractor project, tell us which parts of the powertrain you need and who will integrate them into the vehicle.',
    'process-chemical':'Mecwin supplies the motor and controls. Include the pump curve, starting load and fluid temperature for a drive review.',
}


def rows(industry):
    return [item for group in GROUPS[industry].values() for item in group]


def destination(paths, sector, name, ref):
    if ref=='rfq':
        return '/rfq/?topic='+sector+'&product='+quote(name,safe='')
    if ref.startswith('/'):
        return ref
    key, mark, anchor=ref.partition('#')
    return paths[key]+mark+anchor


def menu(directory, link, icon):
    def column(group, title, entries):
        links=''.join(f'<a class="catalogue-destination" href="{directory.paths[k]}">{esc(label)}{icon("arrow")}</a>'
                      for k,label in entries)
        return f'<div id="browse-{group}"><strong>{title}</strong><div>{links}</div></div>'
    sectors=column('industries','Browse industries',((k,label) for k,(label,_) in INDUSTRIES.items()))
    families=column('products','Find by product',FAMILIES.items())
    return sectors+families+f'''<div class="catalogue-tools"><strong>Quick access</strong>
        {link('products','Products & industries')}{link('industries','All industries')}
        <a href="/products.html">Find a model</a><a href="/resources/#catalogues">Technical documents</a>
        {link('quality','Quality & approvals')}{link('off-highway','Off-highway equipment')}</div>'''


def industry_list(sector, paths, arrow):
    groups=''
    for title,items in GROUPS[sector].items():
        links=''
        for _,name,ref in items:
            target=destination(paths,sector,name,ref)
            info='Enquire' if ref=='rfq' else ''
            if sector=='drones-uavs' and name.split()[0] in CONFIG:
                info=CONFIG[name.split()[0]][1]+' propeller'
            hint=f'<small>{esc(info)}</small>' if info else ''
            links+=f'<a href="{esc(target)}">{esc(name)}{hint}{arrow}</a>'
        groups+=f'<div class="sector-group"><h3>{esc(title)}</h3>{links}</div>'
    return f'<div class="sector-list">{groups}</div>'


def family_directory(key, directory):
    entries=''
    for sector in directory.markets[key]:
        links=''
        for family,label,ref in rows(sector):
            if family!=key:
                continue
            path=destination(directory.paths,sector,label,ref)
            links+=f'<a href="{esc(path)}">{esc(label)}{directory.arrow}</a>'
        name=esc(INDUSTRIES[sector][0])
        image=directory.pages[sector]['img']
        entries+=f'''<article><h3><a href="{directory.paths[sector]}">
        <img src="/assets/{image}.webp" alt="" loading="lazy">{name}{directory.arrow}</a></h3>{links}</article>'''
    return f'''<section class="family-directory" id="by-industry">
        <h2>{esc(FAMILIES[key])} by industry</h2><div>{entries}</div></section>'''
