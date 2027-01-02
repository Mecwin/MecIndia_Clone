"""Check the product catalogues against localhost. Never open a mail client."""
import json
import os
from pathlib import Path
import shutil
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import sync_playwright, expect

from motor_catalogues import APPLICATIONS, DEFENCE, HARNESSES, HANDLING, PRODUCTS, PDF

SITE = 'http://127.0.0.1:8160'
PUBLIC = 'https://mecwinindia.com'
AIR = '/products/aerospace-motors/'
HAND = '/industries/material-handling/'
DEF = '/products/defence-motors/'
WIRE = '/products/wiring-harnesses/'


def local_only(route):
    url = route.request.url
    if url.startswith(SITE + '/'):
        route.continue_()
    elif url in [app.get('details') for app in APPLICATIONS]:
        path = Path(urlsplit(url).path.lstrip('/'))
        route.fulfill(path=path/'index.html' if path.is_dir() else path, content_type='text/html')
    else:
        route.abort()


def check_page(page, path, title, count):
    expect(page).to_have_url(SITE + path)
    expect(page).to_have_title(title + ' | Mecwin')
    expect(page.locator('link[rel=canonical]')).to_have_attribute('href', PUBLIC + path)
    expect(page.locator('h1')).to_have_count(1)
    graph = json.loads(page.locator('[type="application/ld+json"]').text_content())['@graph']
    listing = next(item['mainEntity'] for item in graph if item['@type'] == 'CollectionPage')
    assert listing['numberOfItems'] == len(listing['itemListElement']) == count
    for item in listing['itemListElement']:
        assert item['url'].startswith(PUBLIC + path + '#')
        expect(page.locator('#' + urlsplit(item['url']).fragment)).to_have_count(1)
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')


def draft_body(link, subject):
    url = urlsplit(link.get_attribute('href'))
    assert url.scheme == 'mailto' and url.path == 'marketing@mecwinindia.com'
    params = parse_qs(url.query)
    assert params['subject'] == [subject]
    return params['body'][0]


def aerospace(page, desktop):
    page.goto(SITE + '/industries/aerospace-space-defence/')
    page.locator(f'main a[href="{AIR}"]').first.click()
    check_page(page, AIR, 'Aerospace Motors', 8)
    expect(page.locator('.application-tile')).to_have_count(8)
    expect(page.locator('.buyer-sheet a[target=_blank]')).to_have_count(3)
    for i, app in enumerate(APPLICATIONS):
        tile = page.locator('.application-tile').nth(i)
        expect(tile.locator('h2')).to_have_text(app['name'])
        expect(tile.locator('svg').first).to_have_attribute('aria-hidden', 'true')
        tile.click()
        sheet = page.locator(f'#m{i}')
        expect(sheet).to_be_visible()
        expect(sheet).to_have_accessible_name(app['name'])
        expect(sheet.locator('.enquiry-inputs p')).to_have_text(app['include'])
        assert sheet.evaluate('el => el.scrollWidth <= el.clientWidth')
        draft = sheet.locator('.btn')
        expect(page.locator('.application-email').nth(i)).to_have_attribute('href', draft.get_attribute('href'))
        body = draft_body(draft, 'Aerospace | ' + app['name'])
        assert body.splitlines()[4:] == [k + ': ' for k in app['fields'] + ['Quantity', 'Company']]
        if desktop and 'details' in app:
            with page.expect_popup() as popup:
                sheet.locator('[target=_blank]').click()
            expect(popup.value).to_have_url(app['details'])
            expect(popup.value.locator('h1').first).to_be_visible()
            assert popup.value.evaluate('window.opener === null')
            popup.value.close()
        if i % 2:
            sheet.locator('.close-sheet').click()
        else:
            page.keyboard.press('Escape')
        expect(sheet).to_be_hidden()
        expect(tile).to_be_focused()


def check_markets(sheet):
    buttons = sheet.locator('.market-choices button')
    panels = sheet.locator('.market-panels article:visible')
    expect(buttons).to_have_text(['USA', 'Europe', 'Israel', 'India'])
    expect(sheet).to_contain_text('do not establish qualification')
    for i, market in enumerate(DEFENCE['markets']):
        if i:
            buttons.nth(i).click()
        expect(buttons.nth(i)).to_have_attribute('aria-pressed', 'true')
        expect(panels).to_have_count(1)
        expect(panels.locator('h3')).to_have_text(market['market'])
        expect(panels.locator('dt')).to_have_text([entry[0] for entry in market['requirements']])
        assert panels.locator('a').evaluate_all('links => links.map(a => [a.href, a.target, a.rel])') == [
            [url, '_blank', 'noopener'] for _,url in market['references']]
        assert sheet.evaluate('el => el.scrollWidth <= el.clientWidth')


def check_guide(page, route, desktop):
    motors = route == DEF
    items = DEFENCE['applications'] if motors else HARNESSES
    topic = route.split('/')[-2]
    if motors:
        page.goto(SITE + '/industries/defence/')
        page.locator(f'#options a[href="{DEF}"]').click()
    else:
        page.goto(SITE + route)
    check_page(page, route, 'Ground Defence Motors' if motors else 'Wiring Harnesses', 8)
    expect(page.locator('.application-tile')).to_have_count(8)
    if not motors:
        page.locator('.application-tile img').evaluate_all('imgs => Promise.all(imgs.map(i => i.decode()))')
        page.locator('.harness-actions a[href="#quality"]').click()
        expect(page.locator('#quality h2')).to_be_in_viewport()
        expect(page.locator('#quality li')).to_have_count(4)
        expect(page.locator('#quality a')).to_have_attribute('href',
            'mailto:marketing@mecwinindia.com?subject=Harness%20quality%20documentation')
        if desktop:
            with page.expect_download() as download:
                page.locator('.harness-actions [download]').click()
            assert download.value.suggested_filename == 'Mecwin-Wiring-Harness.pdf'
            assert download.value.path().read_bytes() == Path('Documents/mecwin wiring harness Catalogue.pdf').read_bytes()
    for i, item in enumerate(items):
        tile = page.locator('.application-tile').nth(i)
        expect(tile.locator('h2')).to_have_text(item['name'])
        tile.click()
        sheet = page.locator('.buyer-sheet[open]')
        expect(sheet).to_have_accessible_name(item['name'])
        expect(sheet).to_have_attribute('id', tile.get_attribute('aria-controls'))
        assert sheet.evaluate('el => el.scrollWidth <= el.clientWidth')
        if item.get('icon') == 'military-standards':
            check_markets(sheet)
        else:
            expect(sheet.locator('.enquiry-inputs p')).to_have_text(item['include'])
            expect(sheet).to_contain_text(item['purpose'])
            subject = ('Ground defence | ' if motors else 'Harness RFQ | ') + item['name']
            draft = sheet.locator('.btn')
            expect(tile.locator('xpath=following-sibling::a')).to_have_attribute('href', draft.get_attribute('href'))
            body = draft_body(draft, subject)
            assert 'Delivery location: ' in body
            if motors:
                assert 'Category: ' + (item['name'] if i != 7 else '') + '\n' in body
                assert 'Applicable standards and revisions:' in body
            else:
                expect(sheet.locator('li')).to_have_text(item['features'])
                expect(sheet.locator('img')).to_have_attribute('src', tile.locator('img').get_attribute('src'))
                expect(sheet.locator('img')).to_have_attribute('alt', item['alt'])
                expect(sheet.locator('.sheet-photo')).to_have_attribute('href',
                    '/Documents/mecwin%20wiring%20harness%20Catalogue.pdf#page=' + str(9 + i//2))
                for field in [item['include'][:-1], 'Prototype quantity', 'Batch quantity', 'NDA required']:
                    assert field+': ' in body
            form = sheet.locator('.sheet-actions a:last-child')
            url = urlsplit(form.get_attribute('href'))
            params = parse_qs(url.query)
            assert url.path == '/rfq/' and params['topic'] == [topic]
            assert params['product'] == ['Ground defence motors' if motors and i==7 else item['name']]
        if i == 7:
            form.click()
            expect(page.locator('select[name=topic]')).to_have_value(topic)
            expect(page.locator('textarea[name=application]')).to_have_value(params['product'][0] + ' — ')
        else:
            if i % 2:
                page.keyboard.press('Escape')
            else:
                sheet.locator('.close-sheet').click()
            expect(tile).to_be_focused()


def check_table(page):
    table = page.locator('.model-table')
    expect(table.locator('tbody tr')).to_have_count(28)
    expect(table.locator('.verify')).to_have_count(3)
    assert table.locator('.model').first.bounding_box()['width'] > 115
    table.locator('img').evaluate_all('items => Promise.all(items.map(img => {img.loading="eager"; return img.decode()}))')
    for i, item in enumerate(PRODUCTS, 1):
        row = table.locator(f'#product-{i}')
        assert row.get_attribute('data-family') == item['family']
        expect(row.locator('.verify')).to_have_count(int(i in [20, 25, 27]))
        expect(row.locator('img')).to_have_attribute('src', f'images/{i}.png')
        expect(row.locator('a')).to_have_attribute('href', PDF + '#page=' + str(item['page']))
        assert row.locator('strong,.model,.voltage,.power,.specification').all_text_contents() == [
            item[k] for k in ['name', 'model', 'voltage', 'power', 'spec']]


def filters(page, desktop):
    rows = page.locator('.model-table tbody tr:visible')
    for i, (label, guidance) in enumerate(HANDLING['guidance'].items()):
        if desktop:
            page.locator('.family-tabs button').nth(i).click()
        else:
            page.locator('.family-select select').select_option(index=i)
        count = [28, 8, 7, 5, 3, 2, 3][i]
        expect(rows).to_have_count(count)
        expect(page.locator('.model-count')).to_have_text(f'{count} of 28 products')
        expect(page.locator('.family-guidance')).to_have_text(guidance)
        if i:
            assert rows.evaluate_all('rows => rows.every(r => r.dataset.family === rows[0].dataset.family)')
            assert rows.first.get_attribute('data-family') == label
    page.locator('.reset-models').click()
    voltage = page.get_by_role('combobox', name='Rated voltage', exact=True)
    values = ['15 V AC', '16 V AC', '24 V DC', '33 V AC', '36 V DC', '48 V DC']
    expect(voltage.locator('option')).to_have_text(['All voltages', *values])
    for value in values:
        voltage.select_option(value)
        assert rows.evaluate_all('rows => rows.map(r => r.id)') == [
            f'product-{n}' for n,p in enumerate(PRODUCTS, 1) if value in p['voltage'].split(' / ')]
    search = page.locator('.model-fields input')
    search.fill('  GeArBoX   hub 1:32  ')
    expect(rows).to_have_count(1)
    expect(rows).to_have_attribute('id', 'product-26')
    search.fill('MT100D550')
    expect(page.locator('.no-products')).to_be_visible()
    expect(rows).to_have_count(0)
    page.locator('.reset-models').click()
    expect(rows).to_have_count(28)
    expect(page.locator('.no-products')).to_be_hidden()


def handling(page, desktop):
    page.goto(SITE + HAND)
    check_page(page, HAND, 'Material handling', 28)
    if desktop:
        with page.expect_download() as download:
            page.locator('.handling-heading a[download]').click()
        assert download.value.suggested_filename == PDF
        assert download.value.path().read_bytes() == (Path(HAND.strip('/')) / PDF).read_bytes()
    check_table(page)
    page.locator('#product-1 button').click()
    filters(page, desktop)
    expect(page.locator('#product-1 button')).to_have_attribute('aria-pressed', 'true')
    page.locator('#product-25 button').click()
    expect(page.locator('.model-bar strong')).to_have_text('2 selected')
    page.locator('[data-compare-options]').click()
    expect(page.locator('.matrix')).to_be_visible()
    expect(page.locator('.matrix dd').first).to_contain_text('MT100D550')
    # Two assemblies on the same PDF page must remain individually selectable.
    page.locator('#product-26 button').click()
    page.locator('.matrix select').first.select_option(value='product-26')
    expect(page.locator('.matrix select').last).to_have_value('product-25')
    expect(page.locator('.matrix dd').first).to_have_text(page.locator('#product-26 .model').inner_text())
    page.locator('#product-26 button').click()
    page.locator('.review-models').click()
    sheet = page.locator('.handling dialog')
    expect(sheet).to_have_accessible_name('Request a quotation')
    assert sheet.evaluate('el => el.scrollWidth <= el.clientWidth')
    text = sheet.locator('textarea')
    link = sheet.locator('.draft')
    body = draft_body(link, 'Material handling RFQ')
    assert body == text.input_value() == (
        'Dear Mecwin team,\n\nPlease confirm suitability, price and delivery for the following items.\n\n'
        '180 mm brushed drive wheel | MT100D550-24A1-30S / MTH180-25-001 | 550 W | 24 V DC | PDF p. 4\nQuantity: \n\n'
        'Wheel assembly · 250 × 80 mm | PDF p. 31 · Upper assembly | Confirm | Confirm voltage | PDF p. 31\nQuantity: \n\n'
        'Application and load: \nOperating hours and speed: \nDelivery location: \nName and company: ')
    edited = body.replace('Quantity: ', 'Quantity: 10', 1) + 'A & B / Zürich'
    text.fill(edited)
    assert draft_body(link, 'Material handling RFQ') == edited
    sheet.locator('.copy-models').click()
    expect(sheet.locator('.copy-message')).to_have_text('Copied.')
    assert page.evaluate('navigator.clipboard.readText()') == edited
    if desktop:
        page.evaluate("() => {navigator.clipboard.writeText = () => Promise.reject(new Error('denied'))}")
        sheet.locator('.copy-models').click()
        expect(sheet.locator('.copy-message')).to_have_text('Use your keyboard to copy the selected text.')
        assert text.evaluate('e => e.selectionStart === 0 && e.selectionEnd === e.value.length')
    page.keyboard.press('Escape')
    page.locator('.review-models').click()
    expect(text).to_have_value(edited)
    expect(sheet.locator('.length-warning')).to_be_hidden()
    text.fill(edited + 'x' * 1901)
    expect(sheet.locator('.length-warning')).to_be_visible()
    sheet.locator('.close-sheet').click()
    page.locator('#product-1 button').click()
    page.locator('#product-1 button').click()
    page.locator('.review-models').click()
    body = text.input_value()
    assert body.index('Wheel assembly') < body.index('180 mm')
    page.keyboard.press('Escape')
    page.locator('.clear-models').click()
    expect(page.locator('.model-bar')).to_be_hidden()
    expect(page.locator('.pick [aria-pressed=true]')).to_have_count(0)
    expect(text).to_have_value('')


def check_static_pages(browser):
    page = browser.new_page(java_script_enabled=False)
    page.route('**/*', local_only)
    page.goto(SITE + AIR)
    page.locator('.application-tile').first.click()
    expect(page.locator('#m0')).to_be_visible()
    expect(page.locator('#m0 .btn')).to_be_visible()
    page.goto(SITE + HAND)
    expect(page.locator('.model-table tbody tr:visible')).to_have_count(28)
    expect(page.locator('.model-controls')).to_be_hidden()
    expect(page.locator('.pick:visible')).to_have_count(0)
    expect(page.locator('.handling-heading [download]')).to_be_visible()
    page.goto(SITE + DEF)
    page.locator('#military-standards .application-tile').click()
    expect(page.locator('.market-panels article:visible')).to_have_count(4)
    page.goto(SITE + WIRE)
    page.locator('.application-tile').first.click()
    expect(page.locator('#f1 .btn')).to_be_visible()
    page.close()


if __name__ == '__main__':
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        context = browser.new_context(permissions=['clipboard-read', 'clipboard-write'])
        context.route('**/*', local_only)
        page = context.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        for width in [1440, 320]:
            page.set_viewport_size(dict(width=width, height=840))
            for route in [DEF, WIRE]:
                check_guide(page, route, width > 640)
                print('Guide, email drafts and RFQ passed', route, width)
            aerospace(page, width > 640)
            print('Aerospace tiles, focus and drafts passed', width)
            handling(page, width > 640)
            print('Product data, filters, shortlist and drafts passed', width)
        page.locator('.find').click()
        for query, route in [('MIL-STD-1275', DEF), ('track tensioner', DEF), ('RS-485', WIRE)]:
            page.fill('#finder input', query)
            expect(page.locator(f'.matches a[href="{route}"]')).to_be_visible()
        page.fill('#finder input', 'MT100D550')
        expect(page.locator(f'.matches a[href="{HAND}"]')).to_be_visible()
        page.fill('#finder input', 'material handling selection guide')
        expect(page.locator(f'.matches a[href="{HAND}{PDF}"]')).to_be_visible()
        page.goto(SITE + '/resources/#handling')
        page.fill('#find-pdf', 'drive wheels')
        expect(page.locator(f'#handling a[href="{HAND}{PDF}"]')).to_be_visible()
        assert not errors, errors
        context.close()
        check_static_pages(browser)
        print('Model search, library and JavaScript-free pages passed')
        browser.close()
