"""The shared product and industry menu, rendered with native links on every page."""
from html import escape as esc


# Selection advice is separate from the model specifications and sector associations.
ADVICE = {
    'motors': (
        'Size the motor around the machine',
        'Start with the speed and torque at the shaft. Check the supply, starting load, mounting and cooling before choosing a frame.'),
    'drone-motors': (
        'Match the motor to the propeller',
        'Compare thrust, current and temperature at the operating point your aircraft needs. Include battery voltage and the flight cycle.'),
    'actuators': (
        'Define the movement first',
        'Specify stroke or angle, load, travel time and position accuracy. Include what the mechanism must do if power is lost.'),
    'controllers': (
        'Control the motor through its duty cycle',
        'Match the controller to the motor, supply, feedback and peak current. Check what happens at start-up, under load and during a stop.'),
    'wiring-harnesses': (
        'Build from a controlled drawing',
        'Define the connector, pin map, cable route and inspection limits. Agree on a secure transfer before sharing controlled drawings.'),
    'aerospace-space-defence': (
        'Cooling, positioning and connections',
        'Start with what must move or stay cool. Define the space, environment and qualification records the programme requires.'),
    'defence': (
        'Review the existing interfaces',
        'For replacement assemblies, identify the mounting, supply, environment and acceptance process. Arrange secure transfer before sharing sensitive details.'),
    'drones-uavs': (
        'What must the aircraft lift?',
        'Use take-off mass and flight time to define the propulsion duty. Check the motor and controller together at the required thrust.'),
    'industrial': (
        'Can the line restart fully loaded?',
        'Describe the hardest start and the normal running cycle. Check torque, positioning, feedback and controller limits together.'),
    'material-handling': (
        'Which part of the truck needs a drive?',
        'Travel, lift and steering place different demands on the battery and motor. Start with the loaded truck, route, ramp and number of starts.'),
    'off-highway': (
        'Starting a hydraulic pump under load',
        'Share the pressure at start-up and the time spent lifting, holding and returning. Include temperature, dust and washdown conditions.'),
    'process-chemical': (
        'A pump drive starts with the fluid',
        'A cold start can demand more torque than normal running. Share the pump curve, fluid viscosity, operating speed and supply so Mecwin can review the motor and controller together.'),
    'oil-gas': (
        'Start with the installation requirements',
        'Identify the driven equipment, supply and site classification. Confirm the exact model, marking and issued approvals with engineering before selection.'),
    'agriculture': (
        'How much water must reach the field?',
        'Compare surface and submersible options using daily water demand, pumping head and available solar input. Plan how the operator will respond to a fault.'),
}


def menu(directory, link, icon):
    """Reuse the product catalogue and the sector filters for menu destinations."""
    families, sectors = directory.families, directory.sectors
    assert list(ADVICE) == [*families, *sectors]
    labels = {**directory.names, 'agriculture':'Agriculture & Solar Pumping'}
    arrow = icon('arrow')
    extras = {
        'drones-uavs': link('uav-propeller-load','Propeller test data'),
        'industrial': link('oem-manufacturing','Conveyor example'),
        'material-handling': link('traction','Traction drives') + link('drive-wheel-speed','Wheel speed example'),
        'off-highway': link('hydraulic-pumps','Hydraulic pump motors'),
        'process-chemical': link('pump-motor-speed','Compare two pump motors'),
        'oil-gas': '<a href="/company/quality/#approvals">Approval status</a>',
        'agriculture': link('iot','Nethra monitoring') + link('steering','Steering motors'),
        'controllers': '<a href="/ProductCatagory/Agriculture/Products.html/pumpController.html">Solar pump controllers</a>',
    }
    tools = ('<div class="portfolio-tools"><b>Engineering tools</b>'
             '<a href="/technologies/#compare">Compare motor technologies</a>'
             '<a href="/resources/supplier-qualification/">Review supplier documents</a></div>')
    columns = panels = ''
    for index, (group, entries, heading) in enumerate([
            ('products',families,'By product'), ('industries',sectors,'By industry')], 1):
        rows = ''
        for key, children in entries.items():
            title = esc(labels[key])
            photo = f'/assets/{directory.pages[key]["img"]}.webp'
            thumb = f'<img src="{photo}" loading="lazy" alt="" width="52" height="42">' if group=='products' else ''
            rows += f'''<div class="portfolio-row"><a href="{directory.paths[key]}">{thumb}{title}</a>
            <button type="button" data-choice="{key}" aria-label="Preview {title}" aria-pressed="false" aria-controls="choices-{key}">{arrow}</button></div>'''
            question, copy = ADVICE[key]
            options = ''.join(link(child) for child in children if child != key)
            quick = (f'<a class="view-all" data-family="{key}" href="{directory.paths[key]}">Quick view {icon("plus")}</a>'
                     if group=='products' else '')
            panels += f'''<div class="portfolio-panel {group}-panel" id="choices-{key}" hidden>
            <img src="{photo}" loading="lazy" alt="">
            <div><b>{title}</b><strong>{esc(question)}</strong><p>{esc(copy)}</p>
            <div class="portfolio-links">{options}{extras.get(key,'')}</div>
            <div class="portfolio-actions"><a href="{directory.paths[key]}">View {title} {arrow}</a>{quick}</div>
            </div></div>'''
        columns += f'''<div class="portfolio-list" id="browse-{group}">
        <strong><span>0{index}</span>{heading}</strong>{rows}
        <a href="/{group}/">All {group} {arrow}</a>{tools if index==1 else ''}</div>'''
    return f'''<div class="portfolio-hint">Choose a name to visit its page, or use the arrow to preview options.</div>
    <div class="portfolio-switch" role="group" aria-label="Browse by">
    <button type="button" aria-controls="browse-products" aria-pressed="true">Products</button>
    <button type="button" aria-controls="browse-industries" aria-pressed="false">Industries</button></div>
    {columns}<div class="portfolio-preview" tabindex="-1" aria-live="polite">{panels}
    <button class="portfolio-back" type="button">↑ Back to choices</button></div>'''
