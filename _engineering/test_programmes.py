"""Smoke test the application menus, project briefs, traceability and factory tour."""
import os
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

SITE = os.getenv("MECWIN_TEST_SITE", "http://127.0.0.1:8160").rstrip("/")
MENUS = {"industries":8, "services":6, "digital":6, "facilities":8, "standards":6}


def check_menus(page, width):
    page.set_viewport_size(dict(width=width, height=880))
    page.goto(SITE + "/")
    if width < 1200:
        page.click(".menu")
    for group, count in MENUS.items():
        panel = page.locator(f"#nav .{group}.visual-grid")
        summary = panel.locator("xpath=ancestor::details/summary")
        summary.click()
        expect(panel).to_be_visible()
        expect(panel.locator("a")).to_have_count(count)
        assert panel.evaluate("el=>el.scrollWidth<=el.clientWidth"), (group, width)
        assert not panel.locator('a[href*="/agriculture/"]').count()
        expect(page.locator("#nav details[open]")).to_have_count(1)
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
    page.goto(SITE + "/digital/#demo")
    for index, value in [(1, '72 A'), (2, '31 A'), (0, '32 A')]:
        page.locator(".scenarios summary").nth(index).click()
        expect(page.locator(".scenarios [open] .telemetry strong")).to_have_text(value)
    print("Menus, document request and examples passed", width)


def check_projects(page):
    for area in ("services", "digital"):
        page.goto(SITE + "/" + area + "/")
        urls = page.locator(".offer-index a").evaluate_all("links=>links.map(a=>a.pathname)")
        assert len(set(urls)) == 6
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
    print("All 12 service forms passed. No messages sent.")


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
        check_projects(page)
        check_media(page)
        assert not errors, errors
