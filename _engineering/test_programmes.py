"""Smoke test the application menus, project briefs, traceability and factory tour."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

SITE = os.getenv("MECWIN_TEST_SITE", "http://127.0.0.1:8160").rstrip("/")
MENUS = {"industries":9, "services":6, "digital":8}


def check_menus(page, width):
    page.set_viewport_size(dict(width=width, height=880))
    page.goto(SITE + "/")
    if width < 1200:
        page.click(".menu")
    for group in ('industries', 'digital'):
        count = MENUS[group]
        selector = '#browse-industries' if group=='industries' else '.digital.visual-grid'
        panel = page.locator('#nav '+selector)
        panel.locator("xpath=ancestor::details/summary").click()
        if group=='industries' and width < 1200:
            page.click('[aria-controls=browse-industries]')
        expect(panel).to_be_visible()
        expect(panel.locator('.portfolio-row a' if group=='industries' else 'a')).to_have_count(count)
        assert panel.evaluate("el=>el.scrollWidth<=el.clientWidth"), (group, width)
        if group=='industries':
            expect(panel.locator('a[href="/industries/agriculture/"]')).to_be_visible()
        expect(page.locator("#nav details[open]")).to_have_count(1)
    page.locator('#nav summary',has_text='Capabilities').click()
    panel=page.locator('#nav details[open]')
    expect(panel.locator('.cap-title a')).to_have_text([
        'Engineering Services', 'Manufacturing Facilities', 'Quality & Certifications'])
    for group, count in [('services',6), ('capabilities',8), ('quality',8)]:
        if width < 1200:
            toggle=panel.locator(f'[aria-controls="cap-{group}"]')
            toggle.click()
            expect(toggle).to_have_attribute('aria-expanded','true')
            expect(panel.locator('.cap-list:visible')).to_have_count(1)
        links=panel.locator(f'#cap-{group}')
        expect(links).to_be_visible()
        expect(links.locator('a')).to_have_count(count)
        assert links.evaluate('el=>el.scrollWidth<=el.clientWidth')
    expect(page.locator('#nav details[open]')).to_have_count(1)
    expect(panel.locator('a[href^="/facilities/"]')).to_have_count(8)
    expect(panel.locator('a[href^="/company/quality/#"]')).to_have_count(8)
    panel.locator('a[href$="#traceability"]').click()
    page.wait_for_url(SITE + "/company/quality/#traceability")
    expect(page.locator("#nav details[open]")).to_have_count(0)
    for index in [1, 2, 3, 4, 0]:
        page.locator(".trace summary").nth(index).click()
        expect(page.locator(".trace details[open] p")).to_have_count(1)
    expect(page.locator(".records .record")).to_have_count(6)
    expect(page.locator(".records .on-request")).to_have_count(4)
    page.locator('#documents a').first.click()
    expect(page.locator('[name=topic]')).to_have_value("quality")
    assert page.input_value('[name=application]').startswith("Quality policy")
    page.goto(SITE + "/digital/")
    page.locator('main a[href="/digital/iot/#demo"]').click()
    page.wait_for_url(SITE + "/digital/iot/#demo")
    for index, value in [(1, '72 A'), (2, '31 A'), (0, '32 A')]:
        page.locator(".scenarios summary").nth(index).click()
        expect(page.locator(".scenarios [open] .telemetry strong")).to_have_text(value)
    print("Menus, document request and examples passed", width)


def check_engineering(page, width):
    page.set_viewport_size(dict(width=width, height=880))
    page.goto(SITE + "/#engineering")
    page.locator(".service-heading a").click()
    expect(page).to_have_url(SITE + "/services/")
    expect(page.locator("h1")).to_have_text("Engineering Services")
    menu = page.locator("#cap-services a")
    services = page.locator(".service-list a")
    assert services.evaluate_all("rows=>rows.map(r=>r.href)") == menu.evaluate_all("rows=>rows.map(r=>r.href)")
    services.locator("img").evaluate_all("images=>Promise.all(images.map(i=>i.decode()))")
    assert services.evaluate_all("rows=>rows.every(r=>r.clientWidth>=r.scrollWidth)")
    page.locator(".service-heading .btn").click()
    expect(page.locator("select[name=topic]")).to_have_value("services")
    choice = page.locator('.scope-options[data-topic=services]')
    expect(choice).to_be_visible()
    expect(choice.locator("input")).to_have_count(6)
    expect(page.locator(".scope-options:visible")).to_have_count(1)
    page.locator('textarea[name=application]').fill('Test engineering project')
    for service in ['mechanical-design', 'prototyping', 'pcb-build-test']:
        choice.locator(f'input[value="{service}"]').check()
    page.locator('#copy').click()
    expect(page.locator('#status')).to_contain_text('Copied')
    draft = page.evaluate('navigator.clipboard.readText()')
    assert 'Scope: Mechanical design, Rapid prototyping, PCB design and development' in draft
    assert 'Motor design' not in draft and 'Test engineering project' in draft
    page.select_option('select[name=topic]', 'precision-machining')
    expect(choice).to_be_hidden()
    expect(page.locator('#brief-hint')).to_be_visible()
    page.locator('#copy').click()
    page.wait_for_function("async () => !(await navigator.clipboard.readText()).includes('Scope:')")
    assert 'Precision Machining' in page.evaluate('navigator.clipboard.readText()')
    print('Engineering service links and combined quotes passed', width)


def check_digital(page, width):
    # Enter from the older technical template and follow a combined project into the RFQ.
    page.set_viewport_size(dict(width=width, height=800))
    page.goto(SITE + '/ProductCatagory/AIML/index.html')
    if width < 1200:
        page.click('.menu')
    page.locator('#nav summary',has_text='Software, IoT & AI/ML').click()
    page.locator('#nav details[open] .area-title').click()
    expect(page).to_have_url(SITE + '/digital/')
    expect(page.locator('h1')).to_have_text('Software, IoT & AI/ML')
    expect(page.locator('.masthead .rfq')).to_have_attribute('href','/rfq/?topic=digital')
    cards = page.locator('main .service-list a')
    assert cards.evaluate_all('a=>a.map(e=>e.href)') == page.locator('#nav .digital a').evaluate_all('a=>a.map(e=>e.href)')
    cards.locator('img').evaluate_all("images=>Promise.all(images.map(i=>{i.loading='eager';return i.decode()}))")
    page.locator('#demo a[href^="/rfq/"]').click()
    expect(page.locator('select[name=topic]')).to_have_value('digital')
    expect(page.locator('textarea[name=application]')).to_have_value('Training platform and lab equipment — ')
    choice = page.locator('.scope-options[data-topic=digital]')
    expect(choice.locator('input')).to_have_count(8)
    expect(choice.locator('input:checked')).to_have_count(2)
    choice.locator('input[value=solution-integration]').check()
    page.click('#copy')
    expect(page.locator('#status')).to_contain_text('Copied')
    draft = page.evaluate('navigator.clipboard.readText()')
    assert 'Scope: IT equipment & GPU servers, Systems integration, Skill development & training' in draft
    assert 'Defence & PSU software' not in draft
    page.select_option('select[name=topic]', 'defence-psu-software')
    expect(choice).to_be_hidden()
    expect(page.locator('#brief-hint')).to_contain_text('Do not send restricted documents')
    page.click('#copy')
    page.wait_for_function("async () => !(await navigator.clipboard.readText()).includes('Scope:')")
    print('Digital menu, training proposal and topic switch passed', width)


def check_projects(page):
    for area in ("services", "digital"):
        page.goto(SITE + "/" + area + "/")
        urls = page.locator('main .service-list a').evaluate_all('links=>links.map(a=>a.pathname)')
        assert len(set(urls)) == MENUS[area]
        for path in urls:
            page.goto(SITE + path)
            key = path.strip("/").split("/")[-1]
            expect(page.locator('#quote [name=topic]')).to_have_value(key)
            expect(page.locator("#brief-hint")).to_be_visible()
            page.fill('#quote [name=application]', 'Example application')
            page.click('#copy')
            expect(page.locator('#status')).to_contain_text('Copied')
            copy = page.evaluate("navigator.clipboard.readText()")
            assert page.inner_text('h1') in copy and 'Example application' in copy, path
    print("All 14 service forms passed. No messages sent.")


def check_media(page):
    page.goto(SITE + "/company/capabilities/#tour")
    page.locator("video").evaluate("v=>{v.muted=true;return v.play()}")
    page.wait_for_function("document.querySelector('video').currentTime > 0")
    assert 60 <= page.locator('video').evaluate('v=>v.duration') <= 90
    page.goto(SITE + "/company/quality/")
    for link in page.locator(".records a[download]").all():
        with page.expect_download() as result:
            link.click()
        file = Path(link.get_attribute("href").lstrip("/"))
        assert result.value.path().read_bytes() == file.read_bytes()
    print("Photo tour playback and six PDF copies passed")


if __name__ == "__main__":
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.environ.get("CHROMIUM") or shutil.which("chromium"))
        page = browser.new_page(permissions=["clipboard-read", "clipboard-write"])
        page.set_default_timeout(18000)
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(SITE+"/") else r.abort())
        errors = []
        page.on("pageerror",lambda error:errors.append(str(error)))
        for width in [390, 1440]:
            check_menus(page, width)
            check_engineering(page, width)
            check_digital(page, width)
        check_projects(page)
        check_media(page)
        assert not errors, errors
