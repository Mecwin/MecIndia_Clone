"""Static, interlinked product, technology and industry directories."""
from html import escape as esc

# Descriptions are selection guidance, not model ratings or approval claims.
RANGES = {
    'motors': 'Motors matched to your load, speed, power supply and available space.',
    'drone-motors': 'Propulsion motors matched to the airframe, battery and propeller.',
    'actuators': 'Linear and rotary motion with gearing, position sensing and controls.',
    'controllers': 'Motor drives, solar pump controllers and custom control electronics.',
    'wiring-harnesses': 'Power, signal and data assemblies made to your connection drawings.',
    'agriculture': 'Surface and submersible pumps, solar pump motors and controllers.',
    'material-handling': 'Traction, lifting and steering systems for warehouse equipment.',
}
SHORT = {'agriculture':'Solar pumping', 'material-handling':'Drive wheels & traction'}
COMPANIONS = {
    'controllers':['drive-development','pcb-build-test','iot'],
    'agriculture':['controllers','monitoring-pilot','iot'],
    'material-handling':['traction','lift-drives','steering','equipment'],
}

# One line for each market, including agriculture, which has its own pump catalogue.
APPLICATIONS = {
    'aerospace-space-defence':'Cabin ventilation, instrument positioning and avionics interconnects.',
    'defence':'Auxiliary drives, equipment cooling and rugged cable assemblies.',
    'drones-uavs':'Multirotor, heavy-lift and fixed-wing propulsion systems.',
    'industrial':'Conveyors, robot joints, packaging machinery and indexing tables.',
    'material-handling':'Forklifts, pallet trucks, automated guided vehicles and conveyors.',
    'off-highway':'Hydraulic power packs, tipping equipment and mobile machinery.',
    'process-chemical':'Transfer pumps, mixers, agitators and ventilation systems.',
    'oil-gas':'Refinery pumps, compressors and auxiliary equipment in process plants.',
    'agriculture':'Solar irrigation, pump monitoring, steering assistance and crop-spraying drones.',
}

# Short, parallel descriptions for side-by-side comparison with the full guides.
COMPARISON = {
    'bldc':('Electronic commutation, often six-step','DC source with an electronic speed controller','Check how the controller detects rotor position during a loaded start.'),
    'pmsm':('Synchronous permanent-magnet rotor','Three-phase inverter, often with field-oriented control','Match the feedback, current limits and voltage waveform to the drive.'),
    'pmdc':('Brushes and mechanical commutation','DC supply, with a reversing circuit if needed','Check brush life, access for service and current at stall.'),
    'ac-induction':('Rotor currents induced by the stator field','AC mains or a variable-frequency drive','Check starting torque, supply current and cooling at low speed.'),
    'axial-flux':('Disc geometry with flux parallel to the shaft','Depends on the design. A permanent-magnet version can use a synchronous drive.','Check diameter, cooling and the air gap under load.'),
    'eesm':('Synchronous rotor with a field winding','AC stator supply and a separate DC excitation system','Confirm the excitation method, rotor heat loss and starting arrangement.'),
}


class Directories:
    def __init__(self, pages, divisions, markets, technologies, paths, names, arrow):
        self.pages, self.divisions, self.technologies = pages, divisions, technologies
        self.paths, self.names, self.arrow = paths, names, arrow
        routes = {**divisions, **COMPANIONS}
        assert routes.keys() == RANGES.keys()
        self.products = {k:routes[k] for k in RANGES}
        self.families = {k:v for k,v in self.products.items() if k not in SHORT}
        assert list(technologies) == list(COMPARISON)
        assert list(markets) + ['agriculture'] == list(APPLICATIONS)
        # Derive both filters from the actual product links on the industry pages.
        self.sectors = {}
        self.destinations = {k:set(v[0].split()) for k,v in markets.items()}
        self.destinations['agriculture'] = {'controllers','multirotor-motors','heavy-lift-drone-motors'}
        for market, products in self.destinations.items():
            destinations = products | {market}
            self.sectors[market] = [key for key, children in self.products.items()
                                    if key in destinations or (key in divisions and destinations.intersection(children))]
        self.markets = {key:[sector for sector, keys in self.sectors.items() if key in keys] for key in RANGES}
        assert all(self.markets.values()) and all(self.sectors.values())

    def link(self, key, label=None, match=None):
        attr='' if match is None else f' data-sectors="{esc(" ".join(match))}"'
        return f'<a{attr} href="{self.paths[key]}">{esc(label or self.names[key])}{self.arrow}</a>'

    def banner(self, key, summary, image, actions):
        return f'''<header class="range-banner range-{key}">
        <img src="/assets/{image}.webp" alt="" fetchpriority="high">
        <div class="wrap"><nav aria-label="Breadcrumb"><a href="/">Home</a> / {esc(self.names[key])}</nav>
        <h1>{esc(self.names[key])}</h1><p>{esc(summary)}</p>
        <div class="actions">{actions}</div></div></header>'''

    def filter_bar(self, title, label, choices):
        all_label='All industries' if label=='industry' else 'All product families'
        query='industry' if label=='industry' else 'product'
        options=''.join(f'<option value="{k}" data-page="{self.paths[k]}">{esc(v)}</option>' for k,v in choices.items())
        return f'''<div class="range-bar"><h2>{title}</h2>
        <div class="range-filter" hidden><label for="directory-filter">Filter by {label}</label>
        <select id="directory-filter" name="{query}"><option value="">{all_label}</option>{options}</select></div></div>
        <div class="filter-response" hidden><p class="filter-count" role="status"></p>
        <a class="filter-target">{self.arrow}</a><button type="button">Clear filter</button></div>'''

    def products_html(self):
        entries=systems=''
        for key,children in self.products.items():
            links=''
            for child in children:
                matches=None
                if key in self.divisions:
                    matches=[industry for industry,items in self.destinations.items() if child in items or key in items]
                links+=self.link(child,match=matches)
            title=SHORT.get(key,self.names[key])
            card=f'''<article data-in="{' '.join(self.markets[key])}">
            <a class="range-link" href="{self.paths[key]}">
            <div class="range-image"><img src="/assets/{self.pages[key]['img']}.webp" alt="" loading="lazy"></div>
            <h3>{esc(title)}{self.arrow}</h3></a><p>{esc(RANGES[key])}</p>
            <div class="range-links">{links}</div></article>'''
            if key in self.families:entries+=card
            else:systems+=card
        return f'''<section class="wrap range-index" id="ranges">
        {self.filter_bar('Product families','industry',{k:self.names[k] for k in self.sectors})}
        <div class="range-cards product-grid">{entries}</div>
        <h2 class="systems-title">Solar pumping &amp; traction systems</h2>
        <div class="range-cards system-grid">{systems}</div></section>'''

    def industries_html(self):
        entries=''
        for key,groups in self.sectors.items():
            links=''.join(self.link(k,SHORT.get(k)) for k in groups if k!=key)
            if key=='material-handling':
                links=self.link('traction')+links
            if key=='agriculture':
                links+=self.link('steering','Steering motors')+self.link('iot','Nethra monitoring')
            image='hangar' if key=='aerospace-space-defence' else self.pages[key]['img']
            entries+=f'''<article data-in="{' '.join(groups)}">
            <a class="range-link" href="{self.paths[key]}"><div class="range-image">
            <img src="/assets/{image}.webp" alt="" loading="lazy">
            <h3>{esc(self.names[key])}{self.arrow}</h3></div></a><p>{esc(APPLICATIONS[key])}</p>
            <div class="range-links">{links}</div></article>'''
        choices={k:SHORT.get(k,self.names[k]) for k in RANGES}
        return f'''<section class="wrap range-index" id="applications">
        {self.filter_bar('Industry applications','product family',choices)}
        <div class="range-cards sector-grid">{entries}</div></section>'''

    def technologies_html(self):
        cards=options=data=''
        for key,item in self.technologies.items():
            title=esc(self.names[key])
            cards+=f'''<li><a class="range-link" href="{self.paths[key]}">
            <div class="range-image"><img src="/assets/sections/{key}.webp" alt="" width="760" height="550" loading="lazy"></div>
            <h3>{title}{self.arrow}</h3><p>{esc(item['tagline'])}</p></a></li>'''
            options+=f'<option value="{key}">{esc(item["menu"])}</option>'
            principle,control,check=COMPARISON[key]
            facts=[principle,control,' · '.join(item['applications']),check]
            data+=f'''<template id="facts-{key}"><strong>{title}</strong>
            {''.join('<span>'+esc(fact)+'</span>' for fact in facts)}
            {self.link(key,'Read guide')}</template>'''
        fields=['Operating principle','Supply & control','Typical uses','Selection check']
        rows=''.join(f'<tr><th scope="row">{field}</th><td></td><td></td></tr>' for field in fields)
        return f'''<section class="wrap range-index"><div class="range-bar"><h2>Motor design guides</h2>
        {self.link('motors','View motor families')}</div>
        <ol class="range-cards guide-grid">{cards}</ol></section>
        <section class="compare-band" id="compare"><div class="wrap">
        <h2>Compare motor technologies</h2>
        <p>These terms can overlap. For example, an axial flux motor can also be a PMSM. Confirm the motor and controller together at your required operating point.</p>
        {data}<div class="compare-tool" hidden>
        <table aria-label="Side-by-side motor comparison"><thead>
        <tr><th scope="col">Technology</th>
        <th scope="col"><select aria-label="First motor technology">{options}</select><div></div></th>
        <th scope="col"><select aria-label="Second motor technology">{options}</select><div></div></th></tr></thead>
        <tbody>{rows}<tr><th scope="row">Details</th><td></td><td></td></tr></tbody></table>
        <span class="comparison-status" role="status"></span>
        <a class="btn" href="/rfq/?topic=motors">Discuss this comparison {self.arrow}</a></div>
        <noscript>{self.link('motor-selection','View the selection guide and compare all six designs')}</noscript>
        </div></section>'''
