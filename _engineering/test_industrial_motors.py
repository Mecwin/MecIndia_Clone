"""Run from the checkout root against the local site on port 8160. No mail is sent."""
import json
import os
import shutil
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

SITE = 'http://127.0.0.1:8160'
ROUTE = '/products/industrial-motors/'
ORIGIN = 'https://mecwinindia.com'
EMAIL = 'mailto:marketing@mecwinindia.com'
PDF = 'Mecwin-Standard-BLDC.pdf'
RANGES = {
    'LV': 'LowVoltageInductionMotors.html',
    'HV': 'HighVoltageInductionMotors.html',
    'MEC60': 'SlipRingInductionMotors.html',
    'PMDC': 'PMDCMotors.html',
}
TARGETS = {k: ORIGIN + '/ProductCatagory/IndustrialAutomation/Products/' + v for k,v in RANGES.items()}
FIELDS = ['Application:', 'Supply voltage and frequency:', 'Power:', 'Speed and torque:',
          'Duty cycle:', 'Mounting:', 'Quantity:', 'Delivery location:']


def local_only(route):
    url = route.request.url
    if url.startswith(SITE + '/'):
        route.continue_()
    elif url in TARGETS.values():
        # Exercise the absolute production URLs with the matching checked-in HTML.
        route.fulfill(path=Path(urlsplit(url).path.lstrip('/')), content_type='text/html')
    else:
        route.abort()


def check_cards(page):
    expect(page).to_have_title('Industrial motors | Mecwin')
    expect(page.locator('h1')).to_have_text('Industrial motors')
    expect(page.locator('[rel="canonical"]')).to_have_attribute('href', ORIGIN + ROUTE)
    for selector in ['.industrial-heading a', '.industrial-note a']:
        expect(page.locator(selector)).to_have_attribute('href', EMAIL)
    cards = page.locator('.industrial-grid article')
    assert cards.evaluate_all('els => els.map(e => e.id)') == [*RANGES, 'BLDC']
    data = json.loads(Path('_engineering/industrial-motors.json').read_text())
    graph = json.loads(page.locator('script[type="application/ld+json"]').text_content())['@graph']
    entries = next(x for x in graph if x['@type'] == 'CollectionPage')['mainEntity']['itemListElement']
    assert [entry['url'] for entry in entries] == [*TARGETS.values(), ORIGIN + ROUTE + PDF]
    for code, item in data['ranges'].items():
        card = page.locator('#'+code)
        expect(card.locator('h2')).to_have_text(item['name'])
        expect(card.locator('.range-power')).to_have_text(item['power'])
        expect(card.locator('.range-supply')).to_have_text(item['supply'])
        expect(card.locator('li')).to_have_text(item['features'])
        expect(card.locator('.range-duty')).to_have_text(item['applications'])
        image = card.get_by_role('img', name=item['name'], exact=True)
        expect(image).to_have_attribute('src', item.get('image',code+'.webp'))
        assert image.evaluate('img => img.complete && img.naturalWidth > 0')
        link = card.get_by_role('link', name=f'Enquire about {code} motors', exact=True)
        draft = urlsplit(link.get_attribute('href'))
        assert draft.geturl().split('?')[0] == EMAIL
        params = parse_qs(draft.query)
        assert params['subject'] == [f'{code} motor enquiry']
        assert [line.rstrip() for line in params['body'][0].splitlines()] == [
            'Dear Mecwin team,', f"Please recommend a model and quote for {item['name']}.", '', *FIELDS]
        if code in TARGETS:
            view = card.get_by_role('link', name=f'View {code} range', exact=True)
            expect(view).to_have_attribute('href', TARGETS[code])
            with page.expect_popup() as popup:
                view.click()
            child = popup.value
            expect(child).to_have_url(TARGETS[code])
            expect(child.locator('main h1')).to_be_visible()
            assert child.evaluate('window.opener === null')
            child.close()
    pdf = page.locator('#BLDC [download]')
    expect(pdf).to_have_attribute('href', PDF)
    expect(pdf).to_have_attribute('download', PDF)
    with page.expect_download() as result:
        pdf.click()
    assert result.value.suggested_filename == PDF
    assert result.value.path().read_bytes() == Path('Documents/standard BLDC MOTOR CATALOGUE.pdf').read_bytes()


def check_layout(page):
    page.evaluate('document.fonts.ready')
    for width in [1440, 1366, 1120, 1024, 768, 620, 390, 320]:
        page.set_viewport_size(dict(width=width, height=768))
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth'), width
        assert page.locator('.industrial-grid article').evaluate_all(
            'cards => cards.every(c => c.scrollWidth <= c.clientWidth)'), width
        positions = page.locator('.range-actions .btn').evaluate_all(
            'links => links.map(l => l.getBoundingClientRect().top)')
        assert len(set(positions)) == (1 if width >= 1120 else 3 if width >= 620 else 5), width


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        context = browser.new_context()
        context.route('**/*', local_only)
        page = context.new_page()
        page.set_default_timeout(10000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(SITE + '/products/motors/')
        page.locator(f'main a[href="{ROUTE}"]').first.click()
        expect(page).to_have_url(SITE + ROUTE)
        check_cards(page)
        check_layout(page)
        page.locator('.find').click()
        page.fill('#finder input', 'YXKK')
        expect(page.locator(f'.matches a[href="{ROUTE}"]')).to_be_visible()
        page.keyboard.press('Escape')
        page.locator('.industrial-support a[href^="/rfq/"]').click()
        expect(page.locator('select[name=topic]')).to_have_value('industrial-motors')
        assert not errors, errors
        context.close()
        browser.close()
        print('Industrial motor ranges, five drafts, BLDC download, eight layouts and RFQ passed.')
