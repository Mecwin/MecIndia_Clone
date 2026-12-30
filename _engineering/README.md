# Mecwin website handover

The website serves plain HTML at the domain root. Python 3.10+ builds the pages. No JavaScript framework, package registry or server is required for static deployment.

## Edit and verify

1. Edit the English records in `_engineering/pages.txt`. Each record contains slug, title, image basename, description, technical detail, quotation inputs and related topic keys. Keep slugs stable and omit vertical bars from the copy. Use approved WebP images in `assets`.
2. Edit the shared templates, related document paths and homepage in `_engineering/build.py`. Keep approved product specification data in `products.json` and the matching technical HTML. The generator refreshes shared navigation and footers on retained pages. The technical index, location directory, community and careers pages, and nine monitoring briefs now use the shared page renderer at their established filenames. The legacy URL inventory lives in `_engineering/legacy.xml`. When retiring pages, remove stale generated files and update referring links.
3. From the checkout root run `python _engineering/build.py`, `python _engineering/check.py` and `git diff --check`. Inspect changes and include both generated pages and source in the release. Run `python -m http.server 8160 --bind 127.0.0.1` for local QA. Check /, /industries/, /services/, /digital/ai-development/, /company/public-sector/ and /rfq/ on mobile and desktop. With the local static server, a 404 on the optional API status check is expected. Production static pages skip this check.
4. Deploy only public pages, documents and assets. Exclude dotfiles, development sources, server data, saved browser captures and unpublished legacy pages. Use HTTPS, preserve path case and serve directory index files. Keep existing technical URLs. For withdrawn products with no equivalent return 404 or 410 and purge old host/CDN files. Do not redirect every missing URL to the homepage. Keep verification HTML, CNAME, both sitemaps, robots.txt, llms.txt and JSON directories.
5. After deployment, submit sitemaps in Search Console and check rendered canonical URLs, Google-selected URLs, server logs and CDN bot rules. The general robots rule permits search crawlers including OAI-SearchBot and Claude-SearchBot. Check WAF access separately. The text and JSON directories aid discovery but do not control recommendations. Add reciprocal language alternates only once translated equivalents are published.

## Product navigation and technology pages

The four product divisions use the main records in `pages.txt`. Each group in `divisions.txt` lists its subcategories in menu order. The eight fields are slug, name, image basename in `assets/ranges`, overview, selection notes, enquiry inputs, related slugs and space-separated technical paths. Use the encoded paths following `/ProductCatagory/` in `products.json`. The builder checks these references when producing the category pages.

Motor guides use the headings, metadata, rating notes and RFQ hints in `pages.txt`. Edit the ordered menu, copy, related links and references in `technologies.json`. Each source file in `_engineering/technologies/<slug>.html` contains the corresponding accessible diagram and caption. The builder embeds it directly into `/technologies/<slug>/` so the existing canonical URLs, quick views and model links remain valid. Keep the visual labels, text alternatives and technical examples in sync. The section index and the guide navigation link directly to the guides. The site-wide menu retains the product finder with a link to the full guide. Run `python -B _engineering/test_technologies.py` with the same local server as the navigation tests. It checks links without opening an email application or contacting external sites.

Update `motor_records` in the builder for model references. Leave unverified ratings out of the public copy. Test the menu with hover, click and keyboard. On phones the division photos open the product finder. The navigation, category cards and technology illustrations keep normal page URLs as a fallback. Check each motor filter at `/products/motors/#by-technology` through to RFQ.

The homepage group composition in `assets/portfolio.webp` is generated from Mecwin reference imagery. The product division photos come from the original site. The motor sections in `assets/sections` are conceptual 3D illustrations. Use approved model photographs and dimensional drawings for contractual specifications.

## Industrial motor range

The menu and the motor finder use the `industrial-motors` entry in `divisions.txt`. Edit the four cards, the page heading and search description in `industrial-motors.json`. The generator uses each range key for the case-sensitive image filename, card anchor, email subject and accessible enquiry label. Range records must match the paths in `products.json`. The model pages open in a new tab. The four enquiry buttons prepare email drafts and the shared quote form is also available.

Keep `LV.webp`, `HV.webp`, `PMDC.webp`, `BLDC.webp` and `Mecwin-Standard-BLDC.pdf` beside the generated `products/industrial-motors/index.html`. The LV image already has an alpha channel. The download matches `Documents/standard BLDC MOTOR CATALOGUE.pdf`, the 22-page catalogue. The 59-page edition in the resources library covers a different range. Update both copies of the 22-page edition together and recheck the card summary against any new edition.

Confirm the following with engineering before revising or republishing the catalogue. These details are excluded from the card specifications.

- Page 6 has a broken volume unit.
- Page 10 shows overlapping no-load current entries for MEC-65BL-01.
- Page 11 lists 48 mm for MEC-BI38 but the drawing shows 47.5 mm.
- Page 16 shows “450O” for the MEC-90BL03 no-load speed.

Run `python -B _engineering/test_industrial_motors.py` with the local server on port 8160. It checks the email drafts, opens the production links using local HTML, compares the downloaded file, checks responsive alignment and follows the RFQ route. No email is sent.

## Product guides and enquiries

Aerospace, ground defence and wiring harnesses share the application cards, accessible dialogs and mobile layouts in `motor_catalogues.py` and `assets/motor-catalogues.*`. Edit the data and rebuild the pages. Keep a usable HTML link to the details when a browser cannot open dialogs. The Material Handling comparison uses the same assets.

Edit the eight applications in `aerospace.json` and the matching decorative icons in `aerospace/`. The first three applications point to existing technical pages. Keep maximum and continuous ratings distinct. The product guide quotes a scavenge fan maximum of 8.58 kW. The separate detail page lists a nominal 1,650 W. Confirm the duty and variant with engineering before comparing these values.

`defence.json` contains the motor applications and market references. The corresponding icons are in `defence/`. Check contract editions and acceptance limits with the buyer. These market references do not establish product qualification.

`harnesses.json` maps each family to an illustration in `assets/harnesses/` and a PDF page. The images come from pages 9–12 of `Documents/mecwin wiring harness Catalogue.pdf` in reading order, two per page, counting the cover. Use PDF viewer page numbers for links. Recheck illustrations, document anchors and test coverage when replacing the catalogue. Keep contract-specific acceptance criteria separate from the pin mapping and continuity checks on every unit.

`material-handling.json` contains the ordered model list, family guidance, warnings and catalogue page numbers. Keep missing ratings as “Confirm”. The PDF and numbered PNGs are a selection guide and representative family illustrations created from the supplied content. They do not establish model dimensions. Run `python -B _engineering/handling_download.py` with Playwright and Chromium when the data or illustrations change. This rewrites the PDF and numbered images, so retire that generation step if approved photographs and a factory catalogue replace them. Check model order and every page reference when changing editions.

Run the regular build, then `python -B _engineering/test_motor_catalogues.py` with the local server on port 8160. The test checks the four guides, market selection, catalogue downloads, search, form preselection and email drafts with a temporary browser clipboard. The visitor sends the enquiry through their email app.

## Visual components and testing

The generator in `_engineering/build.py` renders the home sections, product image markers, shared header and footer. The interactive finder uses `assets/explorer.json`, generated from the same category records, catalogue paths and published operating points as the corresponding pages. Keep sample ratings in `operating_points` aligned with the technical table for each model. Update the download references in `explorer()` if the order of the PDF library changes. Never insert visitor input into generated HTML fragments.

The shared navigation and type are in `assets/shell.css`. The homepage, finder, engineering pages and original technical pages use `home.css`, `explorer.css`, `site.css` and `technical.css` respectively. Manrope ships locally with the license in `assets/fonts/Manrope-LICENSE.txt`. Bump the CSS, script and finder data versions together when releasing incompatible changes.

Run `python _engineering/check.py` after each build. For browser checks install Python Playwright and Chromium, start the local server on port 8160 and run `python -B _engineering/test_navigation.py`. Set `CHROMIUM` if your browser executable is outside PATH. The tests use the local server only. They exercise keyboard access, the product finder, filters, service images, search and RFQ preselection without sending enquiries.

## Procurement and digital content

Edit the scope descriptions in `_engineering/solutions.json`. Each public-sector entry supplies a stable scope key, label, description and links to existing capability pages. The same entries populate the PSU enquiry form. Keep keys stable so bookmarked requests retain their selections. Other entries contain the heading and body for each digital capability.

After rebuilding, start a request at `/company/public-sector/` with products, engineering and IT selected. Verify that the RFQ and copied email retain all three and that switching topics excludes those selections. Test both supply options at `/digital/it-equipment/`. Update the optional receiver together with the site when enabling online submissions. The receiver saves the scope with the other enquiry details.

## Maintaining downloads

The download library in `_engineering/downloads.txt` groups entries by section. Use `[anchor|Heading]` for each section and `Title|primary/path.pdf|other/path.pdf` for each document. The first path is the main download. Further paths keep other editions and copies accessible. Use the filename on disk and let the generator encode the URL. Preserve existing paths when revising a catalogue, and update matching records in `products.json` and individual product pages. The build uses this library for the resource page, its structured data and the PDF directory in `llms.txt`. Run the build and check commands above.

## Enquiries

Static mode opens an email draft to marketing@mecwinindia.com. Visitors send it from their email app. Attachments are added manually. No automatic delivery or CRM connection is implied.

Optional server mode requires a separate trusted deployment. Use a dedicated service account and encrypted persistent storage outside the web root. Install the versions in `_engineering/requirements.txt` in an isolated Python environment. For development with synthetic data only, run the following from the root.

```sh
export MECWIN_INBOX="$(mktemp -d)"
export MECWIN_ORIGIN=http://127.0.0.1:8160
python -B -m uvicorn inbox:app --app-dir _engineering --host 127.0.0.1 --port 8161
```

The static build opens an email draft. For a deployment with a receiver, build with `MECWIN_RFQ_ONLINE=1 python _engineering/build.py` to enable the availability check. Localhost checks automatically. Proxy only /api/rfq and /api/rfq/status on the site origin to this receiver. Disable caching on both. For production configure MECWIN_ORIGIN as the exact HTTPS origin and MECWIN_INBOX as a dedicated persistent directory with mode 0700. Require TLS, per-client rate limits, a 5050000-byte body cap, request timeouts, anti-spam controls and restricted administrator access at the edge. Run `python -B _engineering/test_inbox.py` with httpx installed for isolated tests.

The receiver records a marketing queue in marketing.sqlite3 with reference, created time, recipient, details JSON, quarantined PDF bytes and state. It does not send mail. Assign an owner for the queue or connect an approved worker to import new rows using reference as the CRM deduplication key. Mark delivered only after acknowledgement. Never expose the database to browsers. File signature checks are not malware scanning. Quarantine all documents, scan before staff access and keep uploads disabled until scanning and data handling are approved. Confirm retention, lawful basis, deletion, privacy wording and transfer arrangements with responsible staff before go-live. Use approved channels for controlled data. Make encrypted backups daily, restrict keys, and test restoration before launch and quarterly.

## Analytics and release checks

Optional Google Tag Manager uses the common existing GTM-MFZN8MT container on opt-in. A second historical container and independent social tracking scripts are not loaded by the shared pages. Verify container ownership, tags, consent settings and GA4 destination before launch. The receiver success event is rfq_recorded with topic only. An email draft is not a submitted lead. Check analytics in a test property and exclude all form data. Retained standalone tools outside the sitemap need a separate privacy review if deployed.

Review engineering ratings and certifications with the product owner before publication. Approve photography and rights, confirm regional contacts, test download crops, and verify the quotation queue with synthetic leads. Confirm keyboard navigation, zoom, screen reader use, real-device layouts, mobile LCP/CLS/INP and security headers on the deployment. No compliance or field-performance certification is asserted.

Monthly, run the crawl, review failed searches and compare qualified enquiries by market. Quarterly, refresh catalogues, validate credentials and contact details, and check backups. Use a reviewed release tag for rollback. Keep customer evidence, leader biographies, project case studies and company news unpublished until approved.

## Industry, service and facility pages

The homepage, Engineering Services page, shared navigation and combined enquiry form use the six ordered service records in `programmes.json`. Edit each record’s `label` and `summary` there. Keep its key and position aligned with the service route in `pages.txt`. The service detail page uses the scope, output and facility fields. The square WebP files in `assets/services/` are generated illustrations named after the six service routes. Use the original facility photographs for evidence of installed equipment.

The services overview and its contact links use `/rfq/?topic=services`. The form supports one or more services under this topic. Individual service pages still prepare an enquiry for their own topic. Check both flows and the mobile menu after each change. A menu edit regenerates the shared header on all current and legacy pages.

The application links, service deliverables and plant details come from `programmes.json`. Its order determines the eight primary markets. Keep agriculture linked from the Industries menu, product shortcuts and footer. Retain the original aerospace URL for incoming links. The facility pages use the existing `/company/capabilities/` landing page. Each software and engineering page embeds a quotation form with a fixed service topic. Run `python -B _engineering/test_programmes.py` against the same local server as the navigation test. It uses sample input and reads a temporary browser clipboard. It sends no messages.

The factory photo tour is a silent, 63-second sequence of original photographs, with a text description in the page. Facility evidence includes the supplied company profile, the aerospace portfolio (pages 2, 10, 11 and 13), the harness catalogue (pages 3 and 13), and original machinery images. The housing methods in the profile do not establish which site performs casting. Obtain current confirmation before publishing specific site areas, machine ratings or output commitments. Photography for the tour and facility pages is separate from the illustrative application scenes in `assets/markets/scene-*` and the conceptual engineering graphics in `assets/design/`. The defence image comes from the Mecwin aerospace and defence presentation. The simulated current trends in the IoT example are sample data only.

## Quality evidence

The five ISO records and the UK Global compliance record are PDF facsimiles of existing public scans. The issuer, printed expiry and site are transcribed in `certificates()`. The quoted years do not establish surveillance or current certification. Obtain Quality Head confirmation for updated scopes, policies, product approvals or replacement documents. Keep the two other-entity registrations separate. The older Level 5 scan also refers to Level 3 in its assessment paragraph. Keep that scan out of the gallery pending clarification. Refer buyers to documentation requests for any outstanding evidence. The IPC reference applies to workmanship. Treat ATEX and PESO as pending until the exact model approvals are supplied.

## Buyer journeys and content ownership

Products is the commercial entry point and /products.html is the model index. The index joins the rows in products.json to model identifiers in technical tables and the material handling selector. Keep the original URL and model identifier when editing a technical sheet. Navigation has six groups. Engineering includes Connected Equipment. Resources includes the six motor technologies. Procurement specialists can still reach IT supply and integration from the public-sector and connected equipment pages.

Edit _engineering/buyer_guides.py for the manufacturing stages, inspection checklists, source-linked pump examples and regional sourcing guidance. Use _engineering/field-briefs.json for the monitoring application questions, site inputs and review notes. Each key is the decoded filename without its .html extension. Keep the matching headline and page summary in products.json. The pump examples use pages 2 and 3 of the process motor catalogue and pages 2 through 5 of the 300 hp control panel drawings. Verify those references when issuing revised documents. They describe published design information and provide no customer commissioning or acceptance results.

For a release, run python -B _engineering/test_buyer_journeys.py in addition to the other browser suites. It exercises technical lookup, a no-script fallback, the OEM drawing request, regional and inspection quote context, and the material handling filter. The catalogue supports a family query parameter using an existing family label from material-handling.json. Invalid values show all models.

The inspection checklists are planning aids. Only publish signed customer case studies, measured data and site-specific capacities with supporting records and publication rights. Before retiring bookmarked URLs, check organic queries, referral traffic and qualified leads, then map exact equivalents and test redirects at the hosting layer. Existing document aliases remain on disk even when byte-identical alternatives are omitted from downloads.txt.
