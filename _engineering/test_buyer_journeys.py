"""Exercise the local buyer journeys without sending enquiries or loading remote pages."""
import json
import os
from pathlib import Path
import shutil
from playwright.sync_api import expect, sync_playwright

SITE = 'http://127.0.0.1:8160'
CATALOG = json.loads(Path('products.json').read_text())['entries']


def open_local(page, path):
    result = page.goto(SITE + path, wait_until='domcontentloaded')
    assert result.status == 200, path
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), path
    expect(page.locator('#nav summary')).to_have_text([
        'Products', 'Technologies', 'Industries', 'Capabilities', 'Software, IoT & AI/ML', 'Company'
    ])


def check_index(page):
    open_local(page, '/products.html')
    search = page.locator('#model-query')
    entries = page.locator('.model-directory a:visible')
    expect(entries).to_have_count(len(CATALOG) + 2)
    for code, target in [('31MET046-2460', 'PMDCMotors.html'), ('mt-rf-1.5', 'PMSMMotors.html'),
                         ('MTBLDC15N270V5200R', 'Frameless%20BLDC%20Motor.html'),
                         ('MTH180-25-001', '/industries/material-handling/')]:
        search.fill(code)
        expect(entries).to_have_count(1)
        assert entries.first.get_attribute('href').endswith(target)
    search.fill('not-an-existing-model')
    expect(entries).to_have_count(0)
    expect(page.locator('#model-count')).to_contain_text('No matches')
    search.fill('')
    expect(entries).to_have_count(len(CATALOG) + 2)


def check_quote(page, link, topic, context):
    link.click()
    expect(page.locator('[name=topic]')).to_have_value(topic)
    assert page.input_value('[name=application]').startswith(context)
    expect(page.locator('#quote [type=submit]')).to_have_text('Prepare email')


def check_directories(page):
    open_local(page, '/')
    expect(page.locator('#nav .current-section')).to_have_count(0)
    # Highlights stay under the visitor's control and restore focus on close.
    chapters=page.locator('.chapters button')
    chapters.nth(1).click()
    expect(page.locator('.story:visible')).to_contain_text('Motion systems')
    expect(chapters.nth(1)).to_have_attribute('aria-pressed','true')
    chapters.first.click()
    tour=page.locator('.tour-link')
    tour.click()
    video=page.locator('.tour-viewer video')
    expect(video).to_be_visible()
    page.wait_for_function("document.querySelector('.tour-viewer video').currentTime > 0")
    page.keyboard.press('Escape')
    expect(tour).to_be_focused()
    page.wait_for_function("document.querySelector('.tour-viewer video').paused")
    for idx in (1,2,0):
        page.locator('.steps button').nth(idx).click()
        expect(page.locator('.people article:visible')).to_have_id(f'build-{idx+1}')
        page.locator('.pin-map button').nth(idx).click()
        expect(page.locator('.wire.traced')).to_have_id(f'wire-{idx+1}')
    inspect = page.get_by_role('button', name='Inside the motor')
    inspect.click()
    viewer = page.get_by_role('dialog', name='Inside the motor')
    for i, part in enumerate(['Stator windings', 'Rotor', 'Output shaft']):
        marker = viewer.get_by_role('button', name=f'{i+1}. {part}')
        marker.focus()
        page.keyboard.press('Enter')
        expect(marker).to_have_attribute('aria-pressed','true')
        expect(viewer.locator('h3:visible')).to_have_text(part)
        assert viewer.evaluate('v=>v.scrollWidth<=v.clientWidth')
    page.keyboard.press('Escape')
    expect(inspect).to_be_focused()
    for entry in page.locator('.markets a').all():
        entry.focus()
        expect(page.locator('.sector-photo.selected strong')).to_have_text(entry.inner_text())
    page.locator('.market').nth(1).hover()
    expect(page.locator('.sector-photo.selected strong')).to_have_text('Industrial Automation')
    page.get_by_role('button',name='Previous highlight').click()
    expect(page.locator('[data-story]:visible')).to_contain_text('Software, IoT & AI/ML')
    page.get_by_role('button',name='Next highlight').click()
    page.locator('.hero a[href="/products/"]').click()
    expect(page).to_have_url(SITE+'/products/')
    select = page.locator('#directory-filter')
    cards = page.locator('article[data-in]:visible')
    expect(page.locator('#nav .current-section summary')).to_have_text('Products')
    expect(cards).to_have_count(7)
    for option in select.locator('option').all():
        select.select_option(option.get_attribute('value'))
        assert cards.count() and cards.evaluate_all('rows=>rows.every(item=>item.scrollWidth<=item.clientWidth)')
    select.select_option('aerospace-space-defence')
    expect(cards).to_have_count(3)
    expect(page.locator('.product-grid .range-links a:visible')).to_have_text([
        'Aerospace Motors','Frameless Motors','Electromechanical Actuators','Aerospace Wiring Harnesses'])
    expect(page).to_have_url(SITE+'/products/?industry=aerospace-space-defence#ranges')
    page.reload()
    expect(cards).to_have_count(3)
    expect(page.locator('.filter-target')).to_have_attribute('href','/industries/aerospace-space-defence/')
    page.get_by_role('button', name='Clear filter').click()
    expect(select).to_be_focused()
    expect(select).to_have_value('')
    expect(page.locator('.product-grid .range-links a:visible')).to_have_count(21)
    open_local(page, '/industries/')
    expect(cards).to_have_count(9)
    select.select_option('drone-motors')
    expect(page).to_have_url(SITE+'/industries/?product=drone-motors#applications')
    page.reload()
    expect(page.locator('.filter-target')).to_have_attribute('href','/products/drone-motors/')
    expect(cards).to_have_count(1)
    cards.locator('.range-link').click()
    expect(page).to_have_url(SITE+'/industries/drones-uavs/')
    open_local(page, '/technologies/?motor=pmdc#compare')
    pair = page.locator('.compare-tool select')
    expect(pair.first).to_have_value('pmdc')
    for key in ['eesm','axial-flux','bldc','ac-induction']:
        pair.last.select_option(key)
        expect(page.locator('tbody tr:last-child td:last-child a')).to_have_attribute('href',f'/technologies/{key}/')
        expect(pair.first.locator('option:disabled')).to_have_attribute('value',key)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.reload()
    expect(pair.first).to_have_value('pmdc')
    expect(pair.last).to_have_value('ac-induction')
    check_quote(page,page.locator('.compare-tool .btn'),'motors','Compare PMDC and Induction motors')


def check_knowledge(page):
    open_local(page, '/resources/')
    expect(page.locator('.guide-shelf a')).to_have_count(9)
    page.locator('.guide-shelf a[href$="#model-3d"]').click()
    view = page.locator('#model-3d')
    expect(view.locator('canvas')).to_be_visible()
    view.locator('select').select_option(index=1)
    expect(view.locator('figcaption')).to_contain_text('100 mm OD · 110 mm core')
    expect(page.locator('.fit-options button').last).to_have_attribute('aria-pressed','true')
    expect(page.locator('.fit .actions a').first).to_have_attribute(
        'href','/rfq/?topic=frameless-motors&product=MTBLDC15N270V5200R')
    view.locator('button').first.click()
    expect(view.locator('#separation')).to_have_value('0')
    view.locator('#view-angle').press('Home')
    expect(view.locator('canvas')).to_have_attribute('aria-label',
        'Illustrative frameless motor, 100 mm OD · 110 mm core, 0 degrees, 0% rotor separation.')
    view.locator('#view-angle').press('End')
    expect(view.locator('#view-angle')).to_have_value('90')
    view.locator('button').last.click()
    expect(view.locator('#view-angle')).to_have_value('54')
    expect(view.locator('#separation')).to_have_value('100')
    view.locator('a').click()
    expect(page.locator('#drawings li')).to_have_count(4)
    expect(page.locator('#drawings [data-drawing-for]:visible')).to_contain_text('MTBLDC15N270V5200R')
    request = page.locator('#drawings .btn')
    expect(page.locator('.masthead .rfq')).to_have_attribute('href',request.get_attribute('href'))
    check_quote(page, request, 'engineering-records', 'Interface drawing or CAD file for MTBLDC15N270V5200R')
    open_local(page, '/resources/engineering-records/?model=MTBLDC3N100V5800R#drawings')
    selection = page.locator('#drawings [data-drawing-for]:visible')
    expect(selection).to_contain_text('MTBLDC3N100V5800R')
    selection.locator('a').click()
    expect(selection).to_have_count(0)
    open_local(page, '/resources/engineering-records/?model=unlisted#drawings')
    expect(selection).to_have_count(0)
    assert 'unlisted' not in request.get_attribute('href')

    open_local(page, '/resources/motor-selection/#torque')
    unit = page.locator('#power-unit')
    result = page.locator('.torque-tool output')
    unit.select_option('hp')
    page.fill('#shaft-power','5')
    page.fill('#shaft-speed','1750')
    expect(result).to_have_text('15 lb·ft / 20.3 N·m')
    unit.select_option('kw')
    expect(result).to_have_text('20.3 N·m')
    page.fill('#shaft-speed','0')
    expect(result).to_have_text('Use positive numbers')
    expect(page.locator('.torque-tool a')).to_have_attribute('href','/rfq/?topic=motors')
    page.fill('#shaft-speed','1750')
    page.locator('.torque-tool a').click()
    requirements = page.locator('[name=requirements]')
    expect(requirements).to_have_value('Shaft output: 3.7284994 kW at 1750 rpm. Estimated running torque: 20.3 N·m.')
    open_local(page, '/resources/motor-selection/#torque')
    unit.select_option('hp')
    page.fill('#shaft-power','5')
    page.fill('#shaft-speed','1750')
    expect(page.locator('.torque-tool a')).to_have_attribute('href','/rfq/?topic=motors#hp=5&rpm=1750')
    page.locator('.torque-tool a').click()
    expect(requirements).to_have_value('Shaft output: 5 hp at 1750 rpm. Estimated running torque: 15 lb·ft / 20.3 N·m.')

    open_local(page, '/resources/supplier-qualification/')
    review = page.locator('.qualification')
    review.locator('input').first.uncheck()
    expect(review.locator('[role=status]')).to_have_text('5 of 6 items selected')
    with page.expect_download() as export:
        review.locator('button').click()
    text = export.value.path().read_text()
    assert 'Site and scope' not in text and text.count('[ ]') == 5
    assert 'Drawing and CAD' in text and '/resources/engineering-records/#drawings' in text
    for item in review.locator('input').all():
        item.uncheck()
    expect(review.locator('button')).to_be_disabled()

    open_local(page, '/rfq/?topic=motors#kw=3&hp=5&rpm=1750')
    expect(requirements).to_have_value('')

    open_local(page, '/company/oem-manufacturing/#stage-3')
    active = page.locator('#journey article:visible')
    expect(active).to_have_id('stage-3')
    page.locator('#journey button').click()
    expect(active).to_have_id('stage-4')
    page.reload()
    expect(active).to_have_id('stage-4')
    page.locator('#journey nav a').last.click()
    page.locator('#journey button').click()
    expect(active).to_have_id('stage-1')
    open_local(page, '/company/international/')
    page.locator('#locations nav a').first.click()
    expect(page.locator('#houston')).to_be_focused()
    page.locator('main a[href="/resources/us-motor-sourcing/"]').click()
    check_quote(page,page.locator('main .example .btn'),'international','Sourcing a motor for US equipment')
    open_local(page, '/resources/uk-drive-retrofit/')
    check_quote(page, page.locator('.masthead .rfq'),'international','Specifying a UK drive retrofit')
    open_local(page, '/industries/drones-uavs/')
    page.locator('.field-note a[href="/resources/uav-propeller-load/"]').click()
    expect(page.locator('.study-report table')).to_contain_text('2,801 gf')
    check_quote(page,page.locator('.study-report .btn'),'drone-motors','Propeller load on the P60 UAV motor')


def check_buyer_paths(page):
    open_local(page, '/products/frameless-motors/')
    enlarge = page.get_by_role('button', name='Enlarge', exact=True)
    enlarge.click()
    viewer = page.get_by_role('dialog', name='Frameless Motors')
    expect(viewer).to_be_visible()
    expect(viewer.locator('img')).to_have_attribute('src', page.locator('.drawing img').get_attribute('src'))
    viewer.locator('.zoom').click()
    expect(viewer.locator('.magnified')).to_be_focused()
    assert viewer.locator('.magnified').evaluate('el => el.scrollWidth > el.clientWidth')
    page.keyboard.press('Escape')
    expect(viewer).to_be_hidden()
    expect(enlarge).to_be_focused()
    page.locator('.fit-views button').last.click()
    expect(page.locator('#sketch')).to_be_visible()
    expect(page.locator('#od1')).to_have_text('70 mm')
    expect(page.locator('#len1')).to_have_text('60 mm')
    page.locator('.fit-options button').last.click()
    expect(page.locator('#od1')).to_have_text('100 mm')
    expect(page.locator('#len1')).to_have_text('110 mm')
    expect(page.locator('#otherFace')).to_have_attribute('r','70')
    expect(page.locator('.fit-data dl:visible')).to_contain_text('20 N·m')
    check_quote(page, page.locator('.fit .actions a').first, 'frameless-motors','MTBLDC15N270V5200R')

    open_local(page, '/company/capabilities/#floor-machining')
    expect(page.locator('#floor-machining')).to_be_visible()
    page.locator('#workshop nav a').last.click()
    expect(page.locator('#workshop article:visible')).to_have_id('floor-monitoring')
    page.reload()
    expect(page.locator('#workshop article:visible')).to_have_id('floor-monitoring')
    page.locator('#floor-monitoring a').click()
    expect(page.locator('.scenarios')).to_be_visible()
    for family in ['motors','drone-motors','actuators','wiring-harnesses','industrial-motors']:
        open_local(page, '/products/'+family+'/')
        select = page.locator('.matrix select').first
        select.select_option(index=2)
        expect(page.locator('.matrix-links a').first).to_have_attribute('href',select.input_value())
        expect(page.locator('.matrix select').last.locator('option').nth(2)).to_have_js_property('disabled',True)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),family

    open_local(page, '/')
    page.locator('.factory-story a[href="/company/oem-manufacturing/"]').click()
    check_quote(page, page.get_by_text('Request a drawing review', exact=True),
                'oem-manufacturing', 'Build to drawing')
    open_local(page, '/resources/engineering-records/#harness')
    check_quote(page, page.locator('#harness a'), 'engineering-records', 'Harness inspection records')
    open_local(page, '/company/international/')
    markets = page.locator('#destinations a')
    expect(markets).to_have_count(4)
    check_quote(page, markets.nth(2), 'international', 'EU sourcing')
    open_local(page, '/equipment/agv/')
    page.locator('main a[href*="?family="]').click()
    expect(page.locator('.family-tabs [aria-pressed=true]')).to_contain_text('AGV & hub drives')
    visible = page.locator('.model-table tbody tr:visible')
    assert visible.count() and visible.evaluate_all("rows=>rows.every(r=>r.dataset.family==='AGV & hub drives')")
    page.locator('.reset-models').click()
    expect(visible).to_have_count(28)
    open_local(page, '/ProductCatagory/AIML/index.html')
    check_quote(page, page.get_by_text('Request a lab proposal', exact=True), 'public-sector', 'AI and robotics training lab')
    scopes = page.locator('.scope-options:enabled input:checked')
    assert scopes.evaluate_all('items => items.map(item=>item.value)') == ['software','infrastructure']
    open_local(page, '/resources/#controllers')
    page.fill('#find-pdf', 'TS8102124R0A')
    check_quote(page, page.locator('.doc-note a:visible').last, 'controllers', 'Document revision and destination requirements for Pump controller · 12 HP')
    open_local(page, '/industries/material-handling/#warehouse')
    page.locator('#warehouse a',has_text='Compare drive wheels').click()
    expect(page.locator('.family-tabs [aria-pressed=true]')).to_contain_text('Drive wheels')
    assert visible.count() and visible.evaluate_all("rows=>rows.every(r=>r.dataset.family==='Drive wheels')")
    open_local(page, '/About/Mecwin/Privacy/index.html')
    page.get_by_text('Mecwin Nethra (4G)', exact=True).click()
    expect(page.locator('h1')).to_have_text('Privacy Policy for Mecwin Nethra (4G)')


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        errors = []
        for scripted in (True, False):
            page = browser.new_page(java_script_enabled=scripted, reduced_motion='reduce')
            page.set_default_timeout(18000)
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(SITE + '/') else route.abort())
            if scripted:
                for width in (390, 1440):
                    page.set_viewport_size({'width': width, 'height': 880})
                    check_knowledge(page)
                    print("Engineering guides, manufacturing journey and model tools passed at", width)
                    check_directories(page)
                    check_index(page)
                    check_buyer_paths(page)
                    print('Technical search, contextual quotes and equipment selector passed at', width)
            else:
                page.goto(SITE + '/')
                expect(page.locator('.tour-link')).to_have_attribute('href','/company/capabilities/#tour')
                expect(page.locator('.people article:visible')).to_have_count(3)
                expect(page.locator('.pin-map .wire')).to_have_count(3)
                expect(page.locator('.chapters button, .steps button, .pin-map button').filter(visible=True)).to_have_count(0)
                page.goto(SITE + '/products.html')
                expect(page.locator('#model-query')).to_be_hidden()
                expect(page.locator('.model-directory a:visible')).to_have_count(len(CATALOG) + 2)
                for path,selector,count in [('/products/','.product-grid .range-links a',21),
                                            ('/industries/','.range-link',9),
                                            ('/technologies/','.range-link',6)]:
                    page.goto(SITE + path)
                    expect(page.locator(selector+':visible')).to_have_count(count)
                page.set_viewport_size({'width':390, 'height':840})
                page.locator('#nav summary',has_text='Capabilities').click()
                expect(page.locator('#nav .cap-list:visible')).to_have_count(3)
                expect(page.locator('.mobile-links a[href="/resources/"]')).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.goto(SITE+'/company/capabilities/')
                expect(page.locator('#workshop article:visible')).to_have_count(6)
                page.goto(SITE+'/products/frameless-motors/')
                expect(page.locator('.fit-options')).to_be_hidden()
                expect(page.locator('.fit .actions a').last).to_be_visible()
                expect(page.locator('#model-3d img')).to_be_visible()
                expect(page.locator('#model-3d canvas')).to_be_hidden()
                page.goto(SITE+'/company/oem-manufacturing/')
                expect(page.locator('#journey article:visible')).to_have_count(5)
                page.goto(SITE+'/resources/application-examples/')
                expect(page.locator('.study-list article:visible')).to_have_count(6)
                print('Technical links, catalogues, factory stories and mobile navigation work without scripts.')
            page.close()
        browser.close()
        assert not errors, errors
