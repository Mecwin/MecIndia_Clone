"""Local viewport sweep, keyboard review, axe checks and compact screenshot comparisons."""
import argparse
import base64
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
from xml.etree import ElementTree

from PIL import Image
from playwright.sync_api import expect, sync_playwright

SITE = 'http://127.0.0.1:8160'
BASELINE = Path(__file__).with_name('visual-baseline.json')
WIDTHS = (320, 390, 768, 1440)
VISUAL = ['/', '/products/', '/technologies/', '/industries/', '/products.html', '/resources/', '/industries/material-handling/',
          '/ProductCatagory/WiringHarness/Products/plc.html', '/digital/', '/digital/iot/', '/rfq/',
          '/products/frameless-motors/', '/technologies/bldc/', '/industries/industrial/',
          '/resources/uav-propeller-load/', '/company/oem-manufacturing/', '/company/international/']
AUDIT = VISUAL + ['/industries/drones-uavs/6215/', '/industries/agriculture/', '/resources/engineering-records/', '/resources/supplier-qualification/',
                  '/resources/application-examples/', '/resources/us-motor-sourcing/', '/resources/motor-selection/',
                  '/digital/skill-development/', '/digital/defence-psu-software/',
                  '/ProductCatagory/IndustrialAutomation/Products/BLDCMotors.html',
                  '/ProductCatagory/AIML/index.html', '/About/Mecwin/Privacy/index.html',
                  '/About/Mecwin/Privacy/Nethra4G.html', '/equipment/stackers/',
                  '/ProductCatagory/WiringHarness/Products/telecom.html',
                  '/facilities/electronics-assembly/', '/products/industrial-motors/',
                  '/products/motors/', '/technologies/pmsm/', '/company/capabilities/', '/products/wiring-harnesses/']


def check_width(page, route, width):
    page.set_viewport_size({'width':width, 'height':860})
    issues = page.evaluate("""async () => {
        await document.fonts.ready;
        const issues = [];
        if (document.documentElement.scrollWidth > innerWidth) issues.push('page overflow');
        if (document.querySelectorAll('main h1').length !== 1) issues.push('main heading');
        if (document.querySelectorAll('#nav summary').length !== 5) issues.push('navigation');
        let right = 0;
        for (const link of document.querySelectorAll('.masthead .menu, .masthead .rfq, .masthead .brand, #nav>details>summary')) {
            const rect = link.getBoundingClientRect();
            if (innerWidth >= 1200 && rect.width) {
                if (rect.left < right) issues.push('header overlap');
                right = rect.right;
            }
            if (rect.width && (rect.right > innerWidth + 0.25 || rect.left < -0.25)) issues.push('header overflow');
        }
        return issues;
    }""")
    assert not issues, (route,width,issues)


def screenshot(page, key, baseline, update, failures):
    # Compare mean RGB in 24 x 16 tiles. The tolerance permits glyph rasterisation
    # differences between Linux builds. Only test fingerprints go into the repo.
    raw = page.screenshot(animations='disabled')
    with Image.open(BytesIO(raw)) as image:
        current = image.convert('RGB').resize((24,16),Image.Resampling.BOX).tobytes()
    if update:
        baseline[key] = base64.b64encode(current).decode()
        return
    reference = base64.b64decode(baseline[key])
    diff = [abs(a-b) for a,b in zip(reference,current,strict=True)]
    if sum(diff)/len(diff)>6 or sum(v>35 for v in diff)>60:
        failures.append(('screenshot changed', key, round(sum(diff)/len(diff),1)))
        out = Path(os.environ.get('MECWIN_TEST_OUTPUT', '../mecwin-test-output'))
        out.mkdir(parents=True,exist_ok=True)
        (out/(key.replace('/', '-')+'.png')).write_bytes(raw)


def run(page, args):
    baseline = {} if args.update else json.loads(BASELINE.read_text())
    failures = []
    page.on('pageerror',lambda error: failures.append((page.url,str(error))))
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(SITE+'/') else r.abort())
    routes = [node.text.split('.com',1)[1] for node in ElementTree.parse('sitemap.xml').findall('.//{*}loc')]
    assert set(AUDIT)<=set(routes)
    other = [] if args.sample else sorted(set(routes)-set(AUDIT))
    for i,path in enumerate(AUDIT + other,1):
        response=page.goto(SITE+path,wait_until='domcontentloaded')
        assert response.ok, path
        if path in VISUAL:
            page.evaluate("""async () => {
                const images = [...document.querySelectorAll('main img')];
                images.forEach(img => img.loading='eager');
                await Promise.all(images.map(img => img.decode()));
            }""")
        if path in ('/', '/digital/', '/products.html'):
            for width in (1200, 1291, 1400):
                check_width(page,path,width)
        for width in WIDTHS:
            check_width(page,path,width)
            if path in VISUAL:
                screenshot(page,f'{path}@{width}',baseline,args.update,failures)
        if path in AUDIT:
            page.add_script_tag(path=args.axe)
            violations = page.evaluate("""async () => (await axe.run(document, {
                 runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}
            })).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])""")
            if violations:
                failures.append((path,violations))
            print('Accessibility',path,violations or 'passed',flush=True)
        if path=='/':
            for menu in page.locator('.masthead summary').all():
                menu.focus()
                page.keyboard.press('Enter')
                expect(page.locator('.masthead details[open]')).to_have_count(1)
                page.keyboard.press('Escape')
                expect(menu).to_be_focused()
                expect(page.locator('.masthead details[open]')).to_have_count(0)
        if i%25==0:
            print('Checked',i,'pages',flush=True)
    if args.update:
        BASELINE.write_text(json.dumps(baseline,indent=2)+'\n')
    assert not failures,failures
    print(f'{i} responsive pages, {len(AUDIT)} accessibility checks and {len(baseline)} viewport captures passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--update',action='store_true',help='Record new fingerprints after visual review')
    parser.add_argument('--sample',action='store_true',help='Skip pages outside the representative audit')
    parser.add_argument('--axe',default=os.getenv('AXE_PATH','node_modules/axe-core/axe.min.js'))
    options=parser.parse_args()
    with sync_playwright() as driver:
        browser=driver.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        run(browser.new_page(reduced_motion='reduce'),options)
        browser.close()
