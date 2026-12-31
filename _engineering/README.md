# Mecwin website handover

The website serves plain HTML at the domain root. Python 3.10+ builds the pages. No JavaScript framework, package registry or server is required for static deployment.

## Edit and verify

1. Edit the English records in `_engineering/pages.txt`. Each record contains slug, title, image basename, description, technical detail, quotation inputs and related topic keys. Keep slugs stable and omit vertical bars from the copy. Use approved WebP images in `assets`.
2. Edit the shared templates, related document paths and homepage in `_engineering/build.py`. Keep approved product specification data in `products.json` and the matching technical HTML. The generator refreshes shared navigation and footers on retained pages. The technical index, location directory, community and careers pages, and nine monitoring briefs now use the shared page renderer at their established filenames. The legacy URL inventory lives in `_engineering/legacy.xml`. When retiring pages, remove stale generated files and update referring links.
3. From the checkout root run `python _engineering/build.py`, `python _engineering/check.py` and `git diff --check`. Inspect changes and include both generated pages and source in the release. Run `python -m http.server 8160 --bind 127.0.0.1` for local QA. Check /, /industries/, /services/, /digital/ai-development/, /company/public-sector/ and /rfq/ on mobile and desktop. With the local static server, a 404 on the optional API status check is expected. Production static pages skip this check.
4. Deploy only public pages, documents and assets. Exclude dotfiles, development sources, server data, saved browser captures and unpublished legacy pages. Use HTTPS, preserve path case and serve directory index files. Keep existing technical URLs. For withdrawn products with no equivalent return 404 or 410 and purge old host/CDN files. Do not redirect every missing URL to the homepage. Keep verification HTML, CNAME, both sitemaps, robots.txt, llms.txt and JSON directories.
5. After deployment, submit sitemaps in Search Console and check rendered canonical URLs, Google-selected URLs, server logs and CDN bot rules. The general robots rule permits search crawlers including OAI-SearchBot and Claude-SearchBot. Check WAF access separately. The text and JSON directories aid discovery but do not control recommendations. Add reciprocal language alternates only once translated equivalents are published.

## Product navigation and technology pages

The Products & Industries menu, homepage and product directory share five families from `discovery.py`. Four families use the product categories in `divisions.txt`. Controllers & Drives uses existing development and monitoring pages as related routes. Keep the family order and the nine sectors aligned with the advice in `portfolio.py`. Each label is a direct link. Arrow buttons preview the relevant options, with Products and Industries switches below 1200 px. The main records live in `pages.txt`. Each group in `divisions.txt` lists its subcategories in menu order. The eight fields are slug, name, image basename in `assets/ranges`, overview, selection notes, enquiry inputs, related slugs and space-separated technical paths. Use the encoded paths following `/ProductCatagory/` in `products.json`. The builder checks these references when producing the category pages.

Motor guides use the headings, metadata, rating notes and RFQ hints in `pages.txt`. Edit the ordered menu, copy, related links and references in `technologies.json`. Each source file in `_engineering/technologies/<slug>.html` contains the corresponding accessible diagram and caption. The builder embeds it directly into `/technologies/<slug>/` so the existing canonical URLs, quick views and model links remain valid. Keep the visual labels, text alternatives and technical examples in sync. The section index and the guide navigation link directly to the guides. The site-wide menu retains the product finder with a link to the full guide. Run `python -B _engineering/test_technologies.py` with the same local server as the navigation tests. It checks links without opening an email application or contacting external sites.

Update `motor_records` in the builder for model references. Leave unverified ratings out of the public copy. Test the menu with hover, click and keyboard. On all screens the main photos open product pages directly. The plus controls on the homepage open quick views. The navigation, category cards and technology illustrations keep normal page URLs as a fallback. Check each motor filter at `/products/motors/#by-technology` through to RFQ.

The homepage and electric motor overview use the original AI-generated cutaway illustration in `assets/motor-detail.webp`. It does not identify a particular model. The product directory composition in `assets/portfolio.webp` is generated from Mecwin reference imagery. The product division photos come from the original site. The motor sections in `assets/sections` are conceptual 3D illustrations. Use approved model photographs and dimensional drawings for contractual specifications.

The homepage uses Mecwin’s team session photograph from `images/Our People.webp` and the production floor photograph in `assets/works/production.webp`. The motor illustration, manual highlights and industry previews use `assets/home.js`. If the illustration changes, review the three marker positions in `assets/home.css` against the windings, rotor and shaft. The notes are in `motor_cutaway()` in the builder. Keep part names in the same order as the markers.

### Product, technology and industry directories

Edit the product summaries, market applications and comparison facts in `_engineering/discovery.py`. Cross-filters use the first field of each industry record in `programmes.json` to connect that industry with specific families from `divisions.txt`. Referencing a parent makes the entire family visible for that industry. Agriculture has its own pump and controller routes, with crop-spraying motors mapped in `Directories.destinations` and linked on the agriculture page. Keep these associations consistent with each equipment guide.

The directories render server-independent HTML and direct links. `assets/discovery.js` adds filters and the side-by-side comparison. Use `/technologies/?motor=pmdc&other=ac-induction#compare` to check a saved pair. Verify that the two designs reach the enquiry and that the selection guide remains available without JavaScript. The homepage highlights change only on request. The sequence, menus, model lookup, technical guides and RFQ paths are covered by the browser tests.

Check saved selections at `/products/?industry=industrial#ranges` and `/industries/?product=drone-motors#applications`. The query must match an existing option. Clearing a filter shows all entries and returns focus to the selector. The buyer journey tests also cover moving between industry previews with the keyboard and pointer, changing motor parts and returning focus after closing the illustration.

## Industrial motor range

The menu and the motor finder use the `industrial-motors` entry in `divisions.txt`. Edit the five cards, the page heading and search description in `industrial-motors.json`. The generator uses each range key for the case-sensitive image filename, card anchor, email subject and accessible enquiry label. Range records must match the paths in `products.json`. MEC60 reuses the technical page image via its explicit `image` path. The model pages open in a new tab. The five enquiry buttons prepare email drafts and the shared quote form is also available.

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

The eight ordered records under `digital` in `programmes.json` supply the menu, directory, structured data and combined enquiry form. Keep the keys and order aligned with `pages.txt`. Preserve the established URL `/digital/embedded-software/` for custom software development. Test the training proposal on `/digital/` with both software and equipment selected.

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

The application links, service deliverables and plant details come from `programmes.json`. Its order determines the eight primary markets. Keep agriculture as the ninth sector in the combined menu, with links from the product shortcuts and footer. Retain the original aerospace URL for incoming links. The facility pages use the existing `/company/capabilities/` landing page. Each software and engineering page embeds a quotation form with a fixed service topic. Run `python -B _engineering/test_programmes.py` against the same local server as the navigation test. It uses sample input and reads a temporary browser clipboard. It sends no messages.

The factory photo tour is a silent, 63-second sequence of original photographs, with a text description in the page. Facility evidence includes the supplied company profile, the aerospace portfolio (pages 2, 10, 11 and 13), the harness catalogue (pages 3 and 13), and original machinery images. The housing methods in the profile do not establish which site performs casting. Obtain current confirmation before publishing specific site areas, machine ratings or output commitments. Photography for the tour and facility pages is separate from the illustrative application scenes in `assets/markets/scene-*` and the conceptual engineering graphics in `assets/design/`. The defence image comes from the Mecwin aerospace and defence presentation. The simulated current trends in the IoT example are sample data only.

## Quality evidence

The five ISO records and the UK Global compliance record are PDF facsimiles of existing public scans. The issuer, printed expiry and site are transcribed in `certificates()`. The quoted years do not establish surveillance or current certification. Obtain Quality Head confirmation for updated scopes, policies, product approvals or replacement documents. Keep the two other-entity registrations separate. The older Level 5 scan also refers to Level 3 in its assessment paragraph. Keep that scan out of the gallery pending clarification. Refer buyers to documentation requests for any outstanding evidence. The IPC reference applies to workmanship. Treat ATEX and PESO as pending until the exact model approvals are supplied.

## Buyer journeys and content ownership

Products is the commercial entry point and /products.html is the model index. The index joins the rows in products.json to model identifiers in technical tables and the material handling selector. Keep the original URL and model identifier when editing a technical sheet. The five main menus are Products & Industries, Motor Technologies, Capabilities, Software, IoT & AI/ML and Company. Capabilities groups the six engineering services, eight manufacturing facilities and quality topics. On mobile the heading opens the section page and its adjacent button expands the list. Software, IoT & AI/ML has its own menu and directory at /digital/. Technologies links to the six motor guides. Resources opens from the desktop utility bar with PDF catalogues first. The mobile drawer has direct resources, catalogue and calculator links. The main and utility navigation share keyboard and pointer behaviour across current and legacy pages.

Edit `_engineering/buyer_guides.py` for inspection checklists and the regional overview. Use `_engineering/knowledge.py` for the engineering centre, application examples, manufacturing stages, regional sourcing guides and supplier worksheet. Add new guide URLs to `sitemap-oem.xml` and keep original PDF page numbers and bookmarks stable. Check source files against `document-register.json` when reviewing a change. The frameless PDF filename and internal title disagree on revision. Confirm the current issue with engineering before assigning a revision.

The frameless assembly in `assets/rotor.js` projects an illustrative model onto a canvas. Only the stator outside diameter and core length use product dimensions, sourced by `evaluation.frameless_models`. Review both model selections, the end and side views, and the assembled view at phone and desktop widths. The separate dimensional sketch and the quotation must follow the same selected model. With scripts disabled a product image and link to the specifications remain available.

Use _engineering/field-briefs.json for the monitoring application questions, site inputs and review notes. Each key is the decoded filename without its .html extension. Keep the matching headline and page summary in products.json. The pump examples use pages 2 and 3 of the process motor catalogue and pages 2 through 5 of the 300 hp control panel drawings. Verify those references when issuing revised documents. They describe published design information and provide no customer commissioning or acceptance results.

For a release, run python -B _engineering/test_buyer_journeys.py in addition to the other browser suites. It exercises technical lookup, a no-script fallback, the OEM drawing request, regional and inspection quote context, and the material handling filter. The catalogue supports a family query parameter using an existing family label from material-handling.json. Invalid values show all models.

The inspection checklists are planning aids. Only publish signed customer case studies, measured data and site-specific capacities with supporting records and publication rights. Before retiring bookmarked URLs, check organic queries, referral traffic and qualified leads, then map exact equivalents and test redirects at the hosting layer. Existing document aliases remain on disk even when byte-identical alternatives are omitted from downloads.txt.

## Individual product, industry and technology pages

Use `_engineering/inner.py` for the selection questions, application notes and motor diagram explanations. Each application note links to a facility and uses a photograph of a process at Mecwin. The scale marks in `assets/detail-dial.svg` are decorative. Keep captions clear about which images are illustrative.

For a new diagram control, match its key to `data-signal` on the relevant SVG parts in `_engineering/technologies/`. The BLDC controls read the phase table directly. Keep the figure, caption and ratings accessible without scripts. Check `node --check assets/inner.js`, then run the technologies and buyer journeys suites to verify the controls and image viewer. Bump the asset versions in `build.py` when releasing changes to `inner.css` or `inner.js`.

## Visual system and buyer tools

Use the shared variables at the top of `assets/shell.css` for type, spacing, colour and motion. The same rules load on technical records, the homepage and catalogue pages. Navy carries headings and specification bands, blue marks actions, and copper marks dimensions, active stories and engineering details. Pair colour changes with a label, shape or visible selection. New motion must respect reduced motion. Keep buying actions and core specifications reachable without scripts.

- The frameless product code, supply, torque, speed and dimensions come from the retained technical sheet referenced in `divisions.txt`. The builder reads both published models via `evaluation.frameless_models` and feeds search, the technical directory and the product selector. It fails on unexpected units, changed model count or values outside the diagram. The dimensioned graphic uses two SVG units per millimetre. It compares outer diameter and core length only. Verify both operating points and model codes after any sheet revision.
- `evaluation.py` also builds comparison views from the range and division records. `assets/compare.js` reads the current shortlist for material handling. Identify rows by product ID because one PDF page can cover several items. Check filters, alternate selections, verification warnings, mobile names and the quotation handoff.
- In `inner.py`, place each motor marker as a percentage of its published cutaway. Recheck the marker positions after replacing an illustration. The manual diagram controls must interrupt playback. The enlarged viewer has a separate scrollable area for keyboard and touch inspection.
- `workshop.py` contains the factory stories and their related pages. Keep the story keys stable for bookmarked links. Use accurate captions, distinguish illustrative examples from customer work, and link to the matching record or demonstration. Check direct links and the script-free reading order.
- Increment the asset versions in `build.py` when changing a stylesheet or script. A search update also needs a fresh search URL in `assets/site.js`. Run `node --check` for every changed script and the browser suites below before release.

## P2 publishing checks

Run the commands in `.github/workflows/site-quality.yml` on a clean checkout. The workflow runs for pull requests and main pushes. GitHub Pages still publishes from main independently, so run the checks locally before a direct push. No workflow needs access to a live form, analytics property or customer data.

- Use `_engineering/requirements-test.txt` with Python 3.12 and Playwright Chromium. Install axe-core 4.10.3 in a test directory outside the site and set `AXE_PATH` to its axe.min.js. Run the local server on 127.0.0.1 port 8160.
- `python -B _engineering/test_layout.py` checks every listed page at 320, 390, 768 and 1440 pixels. It also exercises keyboard navigation, runs axe on 36 pages and compares 68 header and first-screen screenshots against compact RGB fingerprints. Inspect any changed captures alongside the original design before recording new ones with `--update --sample`. The tolerance catches major changes, not every rendering difference. Include manual checks for focus visibility, table scrolling and screen reader behaviour during release review.
- `python -B _engineering/test_publishing.py` verifies original route destinations, four representative legacy page fixtures, relevant PDF digests, privacy articles, fibre tables and metadata. Review affected products with Engineering before replacing a fixture digest. Keep app notices in `_engineering/policies/` and preserve the app store addresses. An app owner must supply the actual revision, entity and date when policy text changes.
- Use `_engineering/fibre.json` for optical tables and `specialist.py` for selection guidance, application examples and policy metadata. Keep drawings, rack dimensions and supplied accessories specific to the order. The warehouse selector offers family comparisons. A family link does not establish fit for a specific vehicle.
- The P2 download subset is in `document-register.json`. Its issue references come from the published files. Check the file, applicable market, usage rights, released revision and matching product with the listed team each quarter and on any revision. Record the sign-off and actual date privately. Change the fingerprint only after reviewing replacement bytes. Check document notes, structured data, search, older links and any directly referenced PDF page numbers together.
- `bookmarks.json` records the seven P2 overlap decisions and the eleven utility paths that stay out of search. For a proposed retirement, compare a full year of search landings, referring pages and qualified sales for each address. Review equivalence with the product owner and check bookmarks, PDF links, canonicals, internal links and both sitemaps. Test the public HTTP response and return path before removing a working route. Recheck visits, qualified requests, quotes and broken links after 30 and 90 days. No new permanent redirects were introduced here.

## Measuring commercial outcomes

On opt-in only, the site emits `guide_view`, `model_view`, `model_select`, `pdf_click`, `rfq_link`, `rfq_start`, `rfq_draft` and `rfq_copy` to the existing tag manager data layer. Each has only a canonical source path alongside the event name. A PDF click does not confirm a download. A draft event records an attempt to open an email client. The quote form defers anonymous signals in tab storage (up to 20) until a non-form page or a confirmed receipt. Closing a tab can lose signals. Do not enable third-party form capture, link URL capture, raw query strings or text logging. Keep form responses and any receipt identifiers out of analytics. Validate tag mappings in the approved reporting property separately. No changes to the optional receiver are needed.

For a weekly sales review, copy `sales-template.csv` to a private location outside the checkout and export one anonymous row per deduplicated received request. Exclude form contents, names, contact details, query strings and drafts. Use an opaque unique ID, ISO dates, country code, product family, canonical landing path and one stage from `spam`, `received`, `unqualified`, `qualified`, `quoted`, `won` or `lost`. Won and lost describe closed quotations. Include business hours to first human reply when known, one common currency for signed order values, the close date for closed quotes and a reason category for losses. Use a blank for unknown reply time. Keep unsolicited enquiries that never qualified separate from lost quotations.

Run `python -B _engineering/scorecard.py ../private/sales.csv --currency USD --group country` from the checkout, substituting your export and actual reporting currency. Omit the grouping for totals or use `family` or `landing`. Keep all output private. Weeks start Monday and group by receipt date. Bookings in the report belong to the original enquiry cohort. Win rate uses all quoted opportunities in that cohort, including open quotes which are shown separately. Review again as cohorts mature. A missing denominator produces a null rate. Record a pre-campaign baseline and compare qualification, response time, losses, orders and value alongside traffic.
