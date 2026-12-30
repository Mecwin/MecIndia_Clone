"""Consent and anonymous action tests. All remote requests and API calls are intercepted."""
import json
import os
import shutil

from playwright.sync_api import expect, sync_playwright

SITE = 'http://127.0.0.1:8160'
SAMPLE = 'private-input'
tag_loads = []
receipts = []


def local(route):
    url = route.request.url
    if url.startswith('https://www.googletagmanager.com/'):
        tag_loads.append(url)
        route.fulfill(body='', content_type='application/javascript')
    elif url == SITE+'/api/rfq/status':
        route.fulfill(json=dict(service='mecwin-rfq', accepting=bool(receipts)))
    elif url == SITE+'/api/rfq':
        assert receipts
        route.fulfill(json=receipts.pop(0))
    elif url.startswith(SITE+'/'):
        route.continue_()
    else:
        route.abort()


def events(page):
    data = page.evaluate("(window.dataLayer||[]).filter(entry => entry.event!=='gtm.js')")
    assert SAMPLE not in json.dumps(data)
    assert all(set(row) == {'event', 'topic' if row['event']=='rfq_recorded' else 'source_page'} for row in data)
    return [row['event'] for row in data]


def fill(page):
    for name, value in dict(name=SAMPLE, email=SAMPLE+'@example.com', company=SAMPLE,
                            application=SAMPLE, country=SAMPLE).items():
        page.locator(f'#quote [name={name}]').fill(value)


def check(page):
    page.route('**/*', local)
    page.goto(SITE+'/technologies/bldc/')
    assert not events(page) and not tag_loads
    page.goto(SITE+'/privacy/')
    with page.expect_navigation():
        page.locator('#allow').click()
    page.goto(SITE+'/technologies/bldc/?test='+SAMPLE)
    assert events(page) == ['guide_view']
    page.goto(SITE+'/resources/')
    page.locator('.pdf').first.evaluate("a => {a.addEventListener('click', e=>e.preventDefault()); a.click()}")
    assert events(page) == ['pdf_click']
    page.goto(SITE+'/ProductCatagory/WiringHarness/Products/plc.html')
    assert events(page) == ['model_view']
    page.locator('main .lead a.btn').first.click()
    expect(page.locator('[name=topic]')).to_have_value('products')
    assert page.input_value('[name=application]').startswith('FTTH / PLC')
    fill(page)
    page.click('#copy')
    expect(page.locator('#quote #status')).to_contain_text('Copied.')
    assert not events(page) and page.locator('#mw-tag').count() == 0
    assert SAMPLE not in page.evaluate('JSON.stringify(sessionStorage)')
    page.goto(SITE+'/company/')
    assert events(page) == ['rfq_start','rfq_copy']
    page.reload()
    assert not events(page)
    page.goto(SITE+'/products/industrial-motors/')
    page.locator('main a[href^="mailto:"][href*="subject="]').first.evaluate(
        "a => {a.addEventListener('click', e=>e.preventDefault()); a.click()}")
    assert events(page) == ['rfq_draft']
    receipts.extend([{}, {'reference': SAMPLE}])
    page.goto(SITE+'/rfq/?topic=motors&product='+SAMPLE)
    submit = page.locator('#quote [type=submit]')
    expect(submit).to_have_text('Submit RFQ')
    fill(page)
    submit.click()
    expect(page.locator('#quote #status')).to_contain_text('could not be confirmed')
    assert not events(page)
    submit.click()
    expect(page.locator('#quote #status')).to_contain_text('Request recorded')
    assert events(page) == ['rfq_start','rfq_recorded']
    assert page.evaluate('window.dataLayer.at(-1).topic') == 'motors'
    page.goto(SITE+'/privacy/')
    with page.expect_navigation():
        page.locator('#deny').click()
    previous = len(tag_loads)
    page.goto(SITE+'/technologies/bldc/')
    assert not events(page) and len(tag_loads) == previous and previous > 0
    print('Consent, view, copy, draft, anonymous payload and confirmed receipt checks passed.')


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        page = browser.new_page(permissions=['clipboard-write'], reduced_motion='reduce')
        page.set_default_timeout(15000)
        check(page)
        browser.close()
