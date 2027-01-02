"""Static, interlinked product, technology and industry directories."""
from html import escape as esc

import portfolio

# Descriptions are selection guidance, not model ratings or approval claims.
RANGES = {
    'motors': 'Motors matched to your load, speed, power supply and available space.',
    'actuators': 'Linear and rotary motion with gearing, position sensing and controls.',
    'controllers': 'Motor drives, solar pump controllers and custom control electronics.',
    'wiring-harnesses': 'Power, signal and data assemblies made to your connection drawings.',
}

# One line for each market, including agriculture, which has its own pump catalogue.
APPLICATIONS = {
    'aerospace-space-defence':'Cabin ventilation, instrument positioning and avionics interconnects.',
    'defence':'Vehicle traction, steering, auxiliary drives and rugged cable assemblies.',
    'drones-uavs':'FPV, crop-spraying and heavy-lift drones, plus custom propulsion.',
    'industrial':'Conveyors, robot joints, packaging machinery and indexing tables.',
    'material-handling':'Forklifts, pallet trucks, automated guided vehicles and conveyors.',
    'off-highway':'Hydraulic power packs, tipping equipment and mobile machinery.',
    'process-chemical':'Drives for diaphragm, metering, gear, progressive cavity and lobe pumps.',
    'oil-gas':'Refinery pumps, compressors and auxiliary equipment in process plants.',
    'agriculture':'Electric tractor powertrains, solar irrigation and crop-spraying drones.',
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
        routes = {**divisions, 'controllers':['drive-development','pcb-build-test','iot']}
        self.families = {key:routes[key] for key in portfolio.FAMILIES}
        self.families['motors'] = [*divisions['motors'], 'drone-motors']
        assert self.families.keys() == RANGES.keys()
        assert list(technologies) == list(COMPARISON)
        assert set(portfolio.INDUSTRIES) | {'off-highway'} == set(markets) == set(APPLICATIONS)
        self.sectors = {}
        for sector in portfolio.INDUSTRIES:
            kinds = {family for family,_,_ in portfolio.rows(sector) if family}
            assert kinds and kinds <= self.families.keys(), sector
            self.sectors[sector] = [k for k in self.families if k in kinds]
        self.markets = {key:[sector for sector, keys in self.sectors.items() if key in keys] for key in self.families}
        assert all(self.markets.values())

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

    def catalogue(self, products, search_icon):
        cards = shortcuts = ''
        for key,label in portfolio.FAMILIES.items():
            shortcuts += f"""<a class="family-link" href="{self.paths[key]}" data-sectors="{' '.join(self.markets[key])}">
                <img src="/assets/{self.pages[key]['img']}.webp" alt="">{esc(label)}{self.arrow}</a>"""
        for sector,(label,summary) in portfolio.INDUSTRIES.items():
            memberships = [sector] if products else self.sectors[sector]
            if not products and sector in ('agriculture','drones-uavs'):
                memberships = [*memberships,'drone-motors']
            further = '' if products else '<div class="family-tags">'+''.join(
                self.link(k,portfolio.FAMILIES[k]) for k in self.sectors[sector])+'</div>'
            cards+=f"""<article data-in="{' '.join(memberships)}">
                <a class="range-link" href="{self.paths[sector]}">
                <img src="/assets/{self.pages[sector]['img']}.webp" alt="">
                <h3>{esc(label)}{self.arrow}</h3></a>
                <p>{esc(summary if products else APPLICATIONS[sector])}</p>{further}</article>"""
        if products:
            title,anchor='Products & Industries','ranges'
            desc='Choose your industry or find the component you need.'
            choices={k:label for k,(label,_) in portfolio.INDUSTRIES.items()}
            controls=self.filter_bar('Browse by industry','industry',choices)
            intro=f'<nav class="family-strip" aria-label="Find by product">{shortcuts}</nav>'
        else:
            title,anchor='Industries','applications'
            desc='Explore equipment, drive systems and engineering examples by industry.'
            controls=self.filter_bar('Industry applications','product family',portfolio.FAMILIES)
            intro=''
        return f"""<section class="wrap range-index catalogue-index" id="{anchor}">
            <div class="catalogue-title"><div><h1>{esc(title)}</h1><p>{desc}</p></div>
            <a class="catalogue-find" href="/products.html">{search_icon}Find a model or application</a></div>
            {intro}{controls}<div class="industry-cards">{cards}</div></section>"""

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
