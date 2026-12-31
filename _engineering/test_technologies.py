"""Check the public motor guides without opening mail clients or sending enquiries."""
import json
import os
import shutil
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import expect, sync_playwright

SITE = "http://127.0.0.1:8160"
GUIDES = json.loads(Path(__file__).with_name("technologies.json").read_text())
DIAGRAMS = {
    "bldc": "Six-step switching",
    "pmsm": "Three-phase current",
    "pmdc": "Mechanical switching",
    "ac-induction": "Slip at a glance",
    "axial-flux": "Twin-rotor example",
    "eesm": "Two electrical inputs",
}


def check_layout(page, width):
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (page.url, width)
    # Phone layouts can put the last guide beyond the lazy-load threshold.
    # Request every cutaway before checking that Chromium can decode it.
    images = page.locator("main img")
    assert images.count(), page.url
    images.evaluate_all("""rows => Promise.all(rows.map(image => {
        image.loading = 'eager';
        return image.decode();
    }))""")
    assert images.evaluate_all("rows => rows.every(r => r.complete && r.naturalWidth > 0)"), page.url


def check_guides(page, width):
    page.set_viewport_size({"width": width, "height": 840})
    page.goto(SITE + "/technologies/")
    check_layout(page, width)
    links = page.locator("main ol a")
    paths = [f"/technologies/{key}/" for key in DIAGRAMS]
    assert links.evaluate_all("links => links.map(a => a.pathname)") == paths
    links.first.click()
    for key, name in DIAGRAMS.items():
        guide = GUIDES[key]
        path = f"/technologies/{key}/"
        nav = page.get_by_role("navigation", name="Motor technologies", exact=True)
        nav.get_by_role("link", name=guide["menu"], exact=True).click()
        expect(page).to_have_url(SITE + path)
        expect(nav.locator('[aria-current="page"]')).to_have_text(guide["menu"])
        check_layout(page, width)
        heading = page.locator("h1").inner_text().split(" (")[0]
        expect(page).to_have_title(heading + " | Mecwin")
        expect(page.locator('[rel="canonical"]')).to_have_attribute("href", "https://mecwinindia.com" + path)
        role = "table" if key == "bldc" else "img"
        expect(page.get_by_role(role, name=name, exact=True)).to_be_visible()
        parts = page.locator('.part-map button')
        expect(parts).to_have_count(3)
        parts.last.click()
        expect(page.locator('.part-note')).to_contain_text(parts.last.get_attribute('data-note'))
        expect(page.locator('.part-map [aria-pressed=true]')).to_have_count(1)
        controls = page.locator('.reading button')
        expect(controls).to_have_count(6 if key == 'bldc' else 3)
        expect(controls.first).to_have_attribute('aria-pressed', 'true')
        play = page.locator('.play-diagram')
        label = play.inner_text()
        play.click()
        expect(play).to_have_text('Stop walkthrough')
        controls.last.click()
        expect(play).to_have_text(label)
        expect(controls.last).to_have_attribute('aria-pressed', 'true')
        expect(controls.first).to_have_attribute('aria-pressed', 'false')
        status = page.locator('.reading [role=status]')
        if key == 'bldc':
            expect(status).to_have_text('Step 6. Current enters phase C and leaves phase B. Phase A is undriven.')
            expect(page.locator('.motor-diagram .selected-step')).to_have_count(4)
        else:
            expect(status).to_have_text(controls.last.get_attribute('data-note'))
            expect(page.locator('.motor-diagram .emphasis').first).to_have_attribute(
                'data-signal', controls.last.get_attribute('data-part'))
        if key == "bldc":
            rows = page.locator(".motor-diagram tbody tr").evaluate_all(
                "rows => rows.map(tr => tr.textContent)"
            )
            assert rows == ["A++·−−·", "B−·++·−", "C·−−·++"]
        expect(page.locator(".guide-benefits li")).to_have_count(3)
        expect(page.locator(".guide-duty li")).to_have_text(guide["applications"])
        refs = page.locator(".guide-sources a")
        assert refs.evaluate_all("links => links.map(a => [a.textContent, a.href])") == guide["sources"]
        graph = json.loads(page.locator('script[type="application/ld+json"]').text_content())["@graph"]
        citations = next(item for item in graph if item["@type"] == "WebPage")["citation"]
        assert [[x["name"], x["url"]] for x in citations] == guide["sources"]
        emails = page.get_by_role("link", name="Talk to an engineer", exact=True)
        expect(emails).to_have_count(2)
        for email in emails.all():
            subject = quote(f"Mecwin {key} enquiry")
            expect(email).to_have_attribute("href", f"mailto:marketing@mecwinindia.com?subject={subject}")
        page.locator('a[href="#ratings"]').click()
        expect(page.locator("#ratings h2").first).to_be_in_viewport()
        expect(page.locator("#ratings table")).to_have_count(0 if key in ("axial-flux", "eesm") else 1)
        page.locator(".guide-contact a[href^='/rfq/']").click()
        expect(page.locator("select[name=topic]")).to_have_value(key)
        page.go_back()
    print(f"Six guides, diagrams, citations, email links and RFQ selections passed at {width}px.")


if __name__ == "__main__":
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv("CHROMIUM") or shutil.which("chromium"))
        page = browser.new_page()
        page.set_default_timeout(8000)
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(SITE + "/") else r.abort())
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        for size in [1440, 768, 390, 320]:
            check_guides(page, size)
        assert not errors, errors
        browser.close()
