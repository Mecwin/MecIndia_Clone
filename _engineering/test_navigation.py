"""Browser smoke tests for the local build. Run with Python Playwright and Chromium."""
import os
import shutil
from playwright.sync_api import sync_playwright, expect

SITE='http://127.0.0.1:8160'
TECHNOLOGIES=['bldc','pmsm','pmdc','ac-induction','axial-flux','eesm']
FAMILIES=['motors','drone-motors','actuators','controllers','wiring-harnesses']

def resources(page, width):
    toggle = page.locator('.utility summary')
    if width >= 1200:
        toggle.hover()
        expect(page.locator('.utility .resources')).to_be_visible()
        toggle.click()
        page.keyboard.press('Tab')
        first = page.locator('.utility .resources a').first
        expect(first).to_be_focused()
        expect(first).to_have_attribute('href','/resources/#catalogues')
        page.keyboard.press('Escape')
        expect(toggle).to_be_focused()
        expect(page.locator('.utility .resources')).not_to_be_visible()
        page.keyboard.press('Enter')
        page.locator('#nav summary').first.click()
        expect(page.locator('.utility .resources')).not_to_be_visible()
        page.keyboard.press('Escape')
    else:
        expect(toggle).not_to_be_visible()
        page.click('.menu')
        for url in ['/resources/', '/resources/#catalogues', '/resources/motor-selection/#torque']:
            expect(page.locator(f'.mobile-links a[href="{url}"]')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('.menu')).to_be_focused()


def exercise(page, width):
    page.set_viewport_size(dict(width=width,height=860))
    page.goto(SITE+'/')
    resources(page, width)
    panel=page.locator('#explorer')
    for n,k in enumerate(FAMILIES):
        page.locator('.pin').nth(n).click()
        expect(panel).to_be_visible()
        expect(panel.locator('.child')).to_have_count({'motors':6,'controllers':3}.get(k,5))
        expect(panel.locator('.bottom .btn')).to_have_attribute('href',f'/rfq/?topic={k}')
        page.keyboard.press('Escape')
        expect(panel).not_to_be_visible()
        expect(page.locator('.pin').nth(n)).to_be_focused()

    if width<1200:
        page.click('.menu')
    first=page.locator('#nav summary').first
    if width>=1200:
        first.hover()
        expect(page.locator('.portfolio')).to_be_visible()
    first.click()
    expect(page.locator('#browse-products .portfolio-row a').first).to_have_attribute('href','/products/motors/')
    expect(page.locator('.portfolio-row')).to_have_count(14)
    if width < 1200:
        page.click('[aria-controls=browse-industries]')
    page.click('[data-choice=process-chemical]')
    preview = page.locator('.portfolio-panel:visible')
    expect(preview.locator('a[href="/products/controllers/"]')).to_be_visible()
    expect(preview.locator('a[href="/resources/pump-motor-speed/"]')).to_be_visible()
    if width <= 700:
        page.click('.portfolio-back')
        expect(page.locator('[data-choice=process-chemical]')).to_be_focused()
    if width < 1200:
        page.click('[aria-controls=browse-products]')
    page.locator('[data-choice=motors]').press('Enter')
    expect(page.locator('.portfolio-preview')).to_be_focused()
    preview.locator('.view-all').click()
    panel.locator('[data-mode=technology]').click()
    for i,k in enumerate(TECHNOLOGIES):
        panel.locator(f'[data-tech="{k}"]').click()
        expect(panel.locator('.bottom .btn')).to_have_attribute('href',f'/rfq/?topic={k}')
        expect(panel.locator('.operating-points')).to_have_count(1 if i<4 else 0)
        assert panel.evaluate('dialog => dialog.scrollWidth <= dialog.clientWidth'),(width,k)
        panel.locator('.prev').click()
        expect(panel.locator(f'[data-tech="{k}"]')).to_be_focused()
    panel.locator('.close').click()

    page.locator('.product-paths a[href="#engineering"]').click()
    directory=page.locator('#engineering .service-list')
    expect(directory).to_be_in_viewport()
    expect(directory.locator('a')).to_have_count(6)
    assert directory.evaluate('e=>e.scrollWidth<=e.clientWidth')
    cards=directory.locator('a').evaluate_all('links=>links.map(a=>a.getBoundingClientRect().left)')
    assert len(set(cards))==(2 if width>850 else 1),width
    expect(directory.locator('h3')).to_have_text(['Motor design','Mechanical design','Rapid prototyping',
        'Controller development','Precision machining','PCB design and development'])
    page.click('.find')
    for term,slug in [('GPU server','it-equipment'),('IoT','iot'),('EESM','eesm'),('AI','ai-development'),
                      ('LMS','skill-development'),('defense software','defence-psu-software'),
                      ('custom software','embedded-software'),('AIML','ai-development')]:
        page.fill('#finder input',term)
        expect(page.locator(f'.matches a[href$="/{slug}/"]').first).to_be_visible()
    page.keyboard.press('Escape')

    page.click('.products [data-family=motors]')
    panel.locator('[data-mode=technology]').click()
    panel.locator('[data-tech=bldc]').click()
    panel.locator('.bottom .btn').click()
    expect(page.locator('select[name=topic]')).to_have_value('bldc')

    page.goto(SITE+'/products/motors/')
    for k in TECHNOLOGIES+['all']:
        page.click(f'.choices [data-motor="{k}"]')
        expect(page.locator('.motor-results .technology-grid a:visible')).to_have_count(6 if k=='all' else 1)
        if k!='all':
            expect(page.locator('[data-matches]:visible .actions a')).to_have_attribute('href',f'/rfq/?topic={k}')
    page.goto(SITE+'/ProductCatagory/IndustrialAutomation/Products/BLDCMotors.html')
    if width<1200:
        page.click('.menu')
    summary=page.locator('#nav summary',has_text='Technologies')
    summary.focus()
    page.keyboard.press('Enter')
    page.keyboard.press('Tab')
    expect(page.locator('#nav .tech .area-title')).to_be_focused()
    page.keyboard.press('Tab')
    page.keyboard.press('Enter')
    page.wait_for_url(SITE+'/technologies/bldc/')
    expect(page.get_by_role('table',name='Six-step switching')).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
    print(f'Navigation, search, services, technology filters and RFQ passed at {width}px.')

def main():
    with sync_playwright() as driver:
        browser=driver.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium'))
        page=browser.new_page()
        page.set_default_timeout(12000)
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(SITE+'/') else r.abort())
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        for width in [1440,390,320,1200,768]:
            exercise(page,width)
        page.route('**/assets/explorer.json*',lambda r:r.abort())
        page.goto(SITE+'/')
        page.locator('.pin').first.click()
        page.wait_for_url(SITE+'/products/motors/')
        page.locator('.motor-results [data-tech=bldc]').click()
        page.wait_for_url(SITE+'/technologies/bldc/')
        expect(page.get_by_role('table',name='Six-step switching')).to_be_visible()
        page.unroute_all(behavior='wait')
        browser.close()
        assert not errors,errors
        print('Direct product and technology navigation work if the quick view fails to load.')

if __name__=='__main__':
    main()
