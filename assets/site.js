const menu = document.querySelector('header .menu');
const nav = document.querySelector('#nav');
const masthead = nav.closest('.masthead');
const resourceMenu = masthead.querySelector('.utility details');
const capabilityButtons = nav.querySelectorAll('.cap-title button');
// Keep the label links usable without scripts. Arrows reveal selection advice.
function initPortfolio(portfolio) {
  const choices = [...portfolio.querySelectorAll('[data-choice]')];
  const switches = [...portfolio.querySelectorAll('.portfolio-switch button')];
  const detail = portfolio.querySelector('.portfolio-preview');
  const phone = matchMedia('(max-width:700px)');
  const panels = choices.map(button => document.getElementById(button.getAttribute('aria-controls')));
  const remembered = [choices[0], portfolio.querySelector('[data-choice="process-chemical"]')];
  let active;
  function select(button) {
    const group = button.closest('.portfolio-list');
    const index = switches.findIndex(tab => tab.getAttribute('aria-controls') === group.id);
    remembered[index] = active = button;
    portfolio.dataset.browse = group.id;
    switches.forEach((tab,i) => tab.setAttribute('aria-pressed', String(i === index)));
    choices.forEach((choice,i) => {
      choice.setAttribute('aria-pressed', String(choice === button));
      panels[i].hidden = choice !== button;
    });
  }
  switches.forEach((tab,i) => tab.addEventListener('click', () => select(remembered[i])));
  for (const button of choices) {
    button.addEventListener('click', event => {
      select(button);
      if (phone.matches || event.detail === 0) {
        detail.focus({preventScroll:true});
        detail.scrollIntoView({block:'nearest'});
      }
    });
  }
  portfolio.querySelector('.portfolio-back').addEventListener('click', () => {
    active.focus({preventScroll:true});
    portfolio.scrollIntoView({block:'start'});
  });
  const current = choices.find(choice => choice.previousElementSibling.pathname === location.pathname);
  select(current || remembered[phone.matches ? 0 : 1]);
}
const portfolio = nav.querySelector('.portfolio');
if (portfolio) initPortfolio(portfolio);

function inMenus(target) {
  return nav.contains(target) || resourceMenu.contains(target);
}
function closePanelsExcept(target) {
  for (const item of masthead.querySelectorAll('details[open]')) {
    if (!item.contains(target)) item.open = false;
  }
}
function collapseCapabilities() {
  for (const button of capabilityButtons) button.setAttribute('aria-expanded', 'false');
}
for (const button of capabilityButtons) {
  button.addEventListener('click', () => {
    const expanded = button.getAttribute('aria-expanded') === 'true';
    collapseCapabilities();
    if (!expanded) button.setAttribute('aria-expanded', 'true');
  });
}
nav.querySelector('.capabilities').closest('details').addEventListener('toggle', event => {
  if (!event.target.open) collapseCapabilities();
});
function closeMenu() {
  cancelHover();
  preview = null;
  closePanelsExcept(null);
  collapseCapabilities();
  nav.classList.remove('open');
  menu.setAttribute('aria-expanded', 'false');
}
// Native details still work without scripts. Hover previews can be pinned by click.
const hoverMenu = matchMedia('(min-width:1200px) and (hover:hover) and (pointer:fine)');
let preview, openTimer, leaveTimer;
function cancelHover() {
  clearTimeout(openTimer);
  clearTimeout(leaveTimer);
}
for (const item of masthead.querySelectorAll('details')) {
  item.addEventListener('pointerenter', event => {
    if (!hoverMenu.matches || event.pointerType !== 'mouse') return;
    cancelHover();
    openTimer = setTimeout(() => {
      if (item.open || !item.matches(':hover')) return;
      closeMenu();
      item.open = true;
      preview = item;
    }, 140);
  });
  item.addEventListener('pointerleave', () => {
    if (!hoverMenu.matches) return;
    cancelHover();
    leaveTimer = setTimeout(() => {
      if (preview === item && !item.matches(':focus-within')) closeMenu();
    }, 240);
  });
  item.querySelector('summary').addEventListener('click',event => {
    cancelHover();
    if (item.open && preview === item) event.preventDefault();
    preview = null;
  });
}
hoverMenu.addEventListener('change',closeMenu);
matchMedia('(min-width:1200px)').addEventListener('change',closeMenu);

menu.addEventListener('click', () => {
  if (nav.classList.contains('open')) closeMenu();
  else {
    nav.classList.add('open');
    menu.setAttribute('aria-expanded', 'true');
    nav.scrollTop = 0;
    nav.querySelector('summary').focus({preventScroll:true});
  }
});
masthead.addEventListener('click', event => {
  const link = event.target.closest('a');
  if (link && link.pathname === location.pathname && link.hash) closeMenu();
  if (event.target.closest('summary')) closePanelsExcept(event.target);
});
document.addEventListener('focusin', event => {
  if (!inMenus(event.target) && event.target !== menu) closeMenu();
  else if (!nav.classList.contains('open')) closePanelsExcept(event.target);
});
document.addEventListener('click', event => {
  if (!inMenus(event.target) && !menu.contains(event.target)) closeMenu();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !document.querySelector('dialog[open]')) {
    const target = nav.classList.contains('open') ? menu : masthead.querySelector('details[open] summary');
    closeMenu();
    target?.focus();
  }
});

// Keep navigation usable through regular links, including when a search request fails.
const finder = document.querySelector('#finder');
const trigger = document.querySelector('.masthead .find');
if (finder && typeof finder.showModal === 'function') {
  const input = finder.querySelector('input');
  const results = finder.querySelector('.matches');
  const message = finder.querySelector('.match-count');
  const normalize = value => value.toLowerCase().replace(/&/g, ' and ')
    .replace(/defense/g, 'defence').replace(/catalogues?/g,'catalog')
    .replace(/[^a-z0-9]/g, '');
  let data;
  const popular = ['/products/','/technologies/','/industries/aerospace-space-defence/','/services/','/digital/','/resources/','/contact/company-contacts.html'];
  function update() {
    if (!data) return;
    const terms = input.value.trim().split(/\s+/).map(normalize).filter(Boolean);
    const scored = [];
    for (const item of data) {
      if (!terms.length) {
        const rank = popular.indexOf(item.path);
        if (rank !== -1) scored.push([100-rank,item]);
        continue;
      }
      let score = 0;
      for (const term of terms) {
        const word = term.length > 4 ? term.replace(/s$/, '') : term;
        // Short acronyms such as US and AI must not match inside unrelated words.
        if (/^[a-z]{2,3}$/.test(word) && !item.words.has(word)) { score = 0; break; }
        if (item.name.includes(word)) score += item.name.startsWith(word) ? 20 : 10;
        else if (item.extra.includes(word)) score++;
        else { score = 0; break; }
      }
      // Prefer a product page to an immediate download for a general search.
      if (score && item.kind === 'PDF') score *= 0.45;
      if (score && item.kind === 'Product') score += 1;
      if (score) scored.push([score,item]);
    }
    scored.sort((a,b) => b[0]-a[0]);
    results.replaceChildren();
    results.scrollTop = 0;
    message.textContent = !terms.length ? 'Popular destinations' : !scored.length ?
      'No matches. Try a model number or a shorter search.' :
      scored.length + (scored.length === 1 ? ' result' : ' results');
    const rows = document.createDocumentFragment();
    for (const [,item] of scored) {
      const link = document.createElement('a');
      link.href = item.path;
      if (item.kind === 'PDF') link.download = '';
      const kind = document.createElement('small');
      kind.textContent = item.kind === 'PDF' ? 'Download PDF' : item.kind;
      link.append(document.createTextNode(item.title),kind);
      rows.append(link);
    }
    results.append(rows);
  }
  trigger.addEventListener('click',async event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    closeMenu();
    finder.showModal();
    input.focus();
    input.select();
    if (data) return;
    message.textContent = 'Loading products and documents…';
    try {
      const response = await fetch('/assets/search.json?v=14');
      if (!response.ok) throw Error();
      const list = await response.json();
      data = list.map(item => ({
        ...item, name:normalize(item.title), extra:normalize(item.kind+' '+item.text+' '+decodeURIComponent(item.path)),
        words:new Set((item.title+' '+item.kind+' '+item.text+' '+decodeURIComponent(item.path))
          .toLowerCase().split(/[^a-z0-9]+/))
      }));
      update();
    } catch {
      message.textContent = 'Search is unavailable. Browse the product directory or PDF catalogues below.';
    }
  });
  input.addEventListener('input', update);
  finder.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      event.preventDefault();
      finder.close();
    } else if (event.key === 'ArrowDown' && event.target === input) {
      event.preventDefault();
      results.firstElementChild?.focus();
    } else if (results.contains(event.target)) {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        event.target.nextElementSibling?.focus();
      } else if (event.key === 'ArrowUp') {
        event.preventDefault();
        (event.target.previousElementSibling || input).focus();
      }
    }
  });
  finder.querySelector('form').addEventListener('submit',event => {
    event.preventDefault();
    results.querySelector('a')?.focus();
  });
  finder.querySelector('.dismiss').addEventListener('click', () => finder.close());
  finder.addEventListener('click',event => {
    if (event.target === finder) {
      const rect = finder.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) finder.close();
    }
    if (event.target.closest('a:not([download])')) finder.close();
  });
  finder.addEventListener('close', () => trigger.focus({preventScroll:true}));
}

// Use mechanical shaft output, never the electrical input rating.
const hpToKw = 0.74569987158227;
function shaftTorque(power, speed, imperial = false) {
  const kw = imperial ? power * hpToKw : power;
  const torque = kw * 60000 / (2 * Math.PI * speed);
  if (!(power > 0 && speed > 0 && torque > 0 && Number.isFinite(torque))) return '';
  const display = value => value.toLocaleString('en-US', {maximumSignificantDigits:3});
  const metric = display(torque) + ' N·m';
  return imperial ? display(torque / 1.35581794833) + ' lb·ft / ' + metric : metric;
}
const calculator = document.querySelector('.torque-tool');
if (calculator) {
  const unit = document.querySelector('#power-unit');
  const power = calculator.querySelector('#shaft-power');
  const speed = calculator.querySelector('#shaft-speed');
  const result = calculator.querySelector('output');
  const request = calculator.querySelector('a');
  const destination = request.getAttribute('href');
  const update = () => {
    const imperial = unit.value === 'hp';
    power.previousElementSibling.textContent = imperial ? 'Output power (hp)' : 'Output power (kW)';
    power.placeholder = imperial ? '5' : '3';
    const output = power.valueAsNumber;
    const rpm = speed.valueAsNumber;
    const estimate = shaftTorque(output, rpm, imperial);
    result.value = estimate || (power.validity.badInput || speed.validity.badInput || output <= 0 || rpm <= 0 ?
      'Use positive numbers' : 'Enter power and speed');
    request.textContent = estimate ? 'Enquire with estimate' : 'Request a motor quote';
    // Preserve the chosen units in the fragment, outside the HTTP request.
    request.href = destination + (estimate ? '#' + new URLSearchParams({[unit.value]:output, rpm}) : '');
  };
  unit.parentElement.hidden = false;
  unit.addEventListener('change', () => {
    const previous = power.valueAsNumber;
    if (Number.isFinite(previous)) {
      const converted = unit.value === 'hp' ? previous / hpToKw : previous * hpToKw;
      power.value = Number(converted.toPrecision(8));
    }
    update();
  });
  calculator.hidden = false;
  calculator.addEventListener('input', update);
  window.addEventListener('pageshow', update);
  update();
}

const procurement = document.querySelector('#psu-request');
if (procurement) {
  const count = procurement.querySelector('[role=status]');
  const updateSelection = () => {
    const n = procurement.querySelectorAll('input:checked').length;
    count.textContent = n ? n + (n === 1 ? ' area selected' : ' areas selected') : 'All categories are optional.';
    // Keep the same selection when a visitor uses a second RFQ link.
    const query = new URLSearchParams(new FormData(procurement));
    document.querySelectorAll('a[href^="/rfq/?topic=public-sector"]').forEach(a => {
      a.href = '/rfq/?' + query;
    });
  };
  procurement.addEventListener('change', updateSelection);
  window.addEventListener('pageshow', updateSelection);
  updateSelection();
}

const quote = document.querySelector('#quote');
if (quote) initForm(quote);
function initForm(form) {
  const submit = form.querySelector('[type=submit]');
  const status = form.querySelector('#status');
  const topic = form.elements.topic;
  const selected = topic.options.length === 1 ? topic.value : new URLSearchParams(location.search).get('topic');
  if ([...topic.options].some(opt => opt.value === selected)) topic.value = selected;
  const hint = form.querySelector('#brief-hint');
  const shortcut = document.querySelector('.psu-shortcut');
  if (topic.options.length > 1) shortcut.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    topic.value = 'public-sector';
    showHint();
    topic.focus();
  });
  const scopes = [...form.querySelectorAll('.scope-options')];
  const requested = new URLSearchParams(location.search).getAll('scope');
  for (const group of scopes) {
    if (group.dataset.topic !== selected) continue;
    group.querySelectorAll('input').forEach(input => {
      input.checked = requested.includes(input.value);
    });
  }
  function selectedScope() {
    return [...form.querySelectorAll('.scope-options:enabled input:checked')]
      .map(input => input.labels[0].textContent.trim()).join(', ');
  }
  function showHint() {
    for (const group of scopes) {
      group.disabled = group.hidden = group.dataset.topic !== topic.value;
    }
    shortcut.hidden = topic.value === 'public-sector';
    hint.textContent = topic.selectedOptions[0]?.dataset.hint || '';
    hint.hidden = !hint.textContent;
  }
  showHint();
  topic.addEventListener('change', showHint);
  window.addEventListener('pageshow', showHint);
  form.addEventListener('reset', () => queueMicrotask(showHint));
  if (topic.value === 'motors' && !form.elements.requirements.value) {
    const params = new URLSearchParams(location.hash.slice(1));
    const imperial = params.has('hp');
    const output = Number(params.get(imperial ? 'hp' : 'kw'));
    const rpm = Number(params.get('rpm'));
    const estimate = shaftTorque(output, rpm, imperial);
    if (estimate && !(imperial && params.has('kw'))) {
      form.elements.requirements.value = `Shaft output: ${output} ${imperial ? 'hp' : 'kW'} at ${rpm} rpm. Estimated running torque: ${estimate}.`;
      form.querySelector('.more-fields').open = true;
    }
  }
  const product = new URLSearchParams(location.search).get('product');
  if (product && !form.elements.application.value) {
    form.elements.application.value = product.slice(0,120).replace(/[\r\n]/g,' ') + ' — ';
  }
  form.addEventListener('invalid', event => {
    const panel = event.target.closest('details');
    if (panel) panel.open = true;
  },true);
  let online = false;
  submit.disabled = false;
  // A static host has no inbox. Only offer uploads after a positive API handshake.
  if (form.dataset.online === 'true' || ['localhost','127.0.0.1'].includes(location.hostname)) fetch('/api/rfq/status', {cache:'no-store'}).then(res => res.ok ? res.json() : null)
    .then(result => {
      if (result?.accepting !== true || result?.service !== 'mecwin-rfq') return;
      online = true;
      document.querySelector('.delivery-note').textContent = 'Your enquiry goes to the Mecwin marketing team. Save the reference after submitting.';
      submit.textContent = 'Submit RFQ';
      status.textContent = 'Your request will be recorded for the Mecwin marketing team.';
      form.querySelector('#upload').hidden = false;
      form.elements.drawing.disabled = false;
    }).catch(() => {});
  function plain() {
    return [...form.elements].filter(el => el.name && el.value && !['website','drawing','delivery_scope'].includes(el.name))
      .map(el => el.labels[0].firstChild.textContent.replace(/\s*\*$/, '') + ': ' +
        (el === topic ? topic.selectedOptions[0].text + (selectedScope() ? '\nScope: ' + selectedScope() : '') : el.value)).join('\n');
  }
  form.querySelector('#copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(plain());
      emitIntent('rfq_copy');
      status.textContent = 'Copied. Paste into your email to marketing@mecwinindia.com.';
    } catch {
      status.textContent = plain();
      status.style.whiteSpace = 'pre-line';
    }
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!online) {
      status.textContent = 'Send the draft from your email app. If it did not open, copy your enquiry and email marketing@mecwinindia.com.';
      emitIntent('rfq_draft');
      location.href = 'mailto:marketing@mecwinindia.com?subject=' +
        encodeURIComponent('RFQ | ' + topic.selectedOptions[0].text) + '&body=' + encodeURIComponent(plain());
      return;
    }
    const file = form.elements.drawing.files[0];
    if (file && (file.size > 5000000 || file.type !== 'application/pdf')) {
      status.textContent = 'Choose a PDF of at most 5 MB.';
      return;
    }
    submit.disabled = true;
    status.textContent = 'Submitting your request…';
    try {
      const body = new FormData(form);
      body.delete('delivery_scope');
      if (selectedScope()) body.set('scope', selectedScope());
      const res = await fetch('/api/rfq', {method:'POST',body});
      const result = await res.json();
      if (!res.ok || !result.reference) throw new Error();
      status.textContent = 'Request recorded. Your reference is ' + result.reference + '.';
      const category = topic.value;
      form.reset();
      if (trackingChoice()) {
        try {
          loadTags();
          flushIntent();
          window.dataLayer.push({event:'rfq_recorded',topic:category});
        } catch { /* A recorded receipt stands even if tags are blocked. */ }
      }
    } catch {
      status.textContent = 'Submission could not be confirmed. Please copy your enquiry and contact marketing@mecwinindia.com.';
    } finally {
      submit.disabled = false;
    }
  });
}

// Optional tag loading, default off. No field values are pushed to the data layer.
function trackingChoice() {
  try { return localStorage.getItem('mw-tags') === 'yes'; }
  catch { return false; }
}
const preference = document.querySelector('#preference');
if (preference) {
  preference.textContent = trackingChoice() ? 'Optional tags are on.' : 'Optional tags are off.';
  for (const [id, value] of [['allow','yes'],['deny','no']]) {
    document.getElementById(id).onclick = () => {
      try { localStorage.setItem('mw-tags',value); location.reload(); }
      catch { preference.textContent = 'Preferences are unavailable. Tags stay off.'; }
    };
  }
}
// Never expose a live form to tags to count a draft or copy. If the visitor
// opts in, defer those signals until the next non-form page in the same tab.
const eventQueue = 'mw-intent-v1';
const canonicalLink = document.querySelector('link[rel=canonical]');
const pagePath = canonicalLink ? new URL(canonicalLink.href).pathname : '';
const intentEvents = new Set(['guide_view','model_view','model_select','pdf_click',
  'rfq_start','rfq_draft','rfq_copy','rfq_link']);
function clearIntent() {
  try { sessionStorage.removeItem(eventQueue); } catch { /* storage disabled */ }
}
function emitIntent(event) {
  if (!intentEvents.has(event) || !trackingChoice() || !pagePath) return;
  try {
    if (quote) {
      const prior = JSON.parse(sessionStorage.getItem(eventQueue) || '[]');
      const next = prior.slice(-19);
      next.push([event, pagePath]);
      sessionStorage.setItem(eventQueue, JSON.stringify(next));
    } else {
      window.dataLayer?.push({event, source_page:pagePath});
    }
  } catch { /* Analytics must never interrupt a quote or download. */ }
}
function flushIntent() {
  try {
    const entries = JSON.parse(sessionStorage.getItem(eventQueue) || '[]');
    clearIntent();
    for (const [event,source] of entries) {
      if (intentEvents.has(event) && /^\/(?:rfq|(?:services|digital)\/[a-z-]+)\/$/.test(source)) {
        window.dataLayer.push({event, source_page:source});
      }
    }
  } catch { clearIntent(); }
}
if (!trackingChoice()) clearIntent();
else {
  if (!quote) {
    loadTags();
    flushIntent();
  }
  if (/^\/(?:technologies|resources|equipment)\/[^/]+\/|^\/ProductCatagory\/IoT\/products\//.test(pagePath)) {
    emitIntent('guide_view');
  } else if (/^\/ProductCatagory\/[^/]+\/Products(?:\.html)?\//.test(pagePath)) {
    emitIntent('model_view');
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (link?.protocol === 'mailto:' && link.search) emitIntent('rfq_draft');
    else if (link?.origin === location.origin && /\.pdf$/i.test(link.pathname)) emitIntent('pdf_click');
    else if (link?.origin === location.origin && link.pathname === '/rfq/') emitIntent('rfq_link');
    else if (event.target.closest('.review-models')) emitIntent('rfq_start');
    else if (event.target.closest('.model-table button[aria-pressed=true]')) emitIntent('model_select');
  });
  document.addEventListener('mecwin:shortlist-copied', () => emitIntent('rfq_copy'));
  quote?.addEventListener('input', () => emitIntent('rfq_start'), {once:true});
}
window.addEventListener('storage', event => {
  if (event.key === 'mw-tags' && !trackingChoice()) clearIntent();
});

function loadTags() {
  if (document.querySelector('#mw-tag')) return;
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push({'gtm.start':Date.now(),event:'gtm.js'});
  const tag = document.createElement('script');
  tag.id = 'mw-tag';
  tag.async = true;
  tag.src = 'https://www.googletagmanager.com/gtm.js?id=GTM-MFZN8MT';
  document.head.append(tag);
}

const filtersByMotor = document.querySelector('.motor-browser .choices');
if (filtersByMotor) {
  filtersByMotor.hidden = false;
  const results = document.querySelector('.motor-results');
  const links = results.querySelectorAll('.technology-grid a');
  const specs = results.querySelectorAll('[data-matches]');
  filtersByMotor.addEventListener('click', event => {
    const choice = event.target.closest('button');
    if (!choice) return;
    const key = choice.dataset.motor;
    filtersByMotor.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === choice)));
    results.classList.toggle('filtered', key !== 'all');
    specs.forEach(section => section.hidden = section.dataset.matches !== key);
    links.forEach(link => link.hidden = key !== 'all' && link.pathname !== '/technologies/' + key + '/');
  });
}

const pdfSearch = document.getElementById('find-pdf');
if (pdfSearch) {
  const count = document.getElementById('doc-count');
  const categories = [...document.querySelectorAll('.download-groups section')];
  const normalize = value => value.toLowerCase().replace(/[^a-z0-9]/g, '');
  const groups = categories.map(section => ({
    section,
    rows: [...section.querySelectorAll('li')].map(row => ({
      row, keywords: normalize(section.querySelector('h3').textContent + ' ' +
        row.textContent + ' ' + decodeURIComponent(row.querySelector('a').pathname))
    }))
  }));
  function filterDocuments() {
    const words = pdfSearch.value.split(/\s+/).map(normalize).filter(Boolean);
    let matches = 0;
    groups.forEach(({section, rows}) => {
      let active = 0;
      rows.forEach(({row, keywords}) => {
        row.hidden = !words.every(word => keywords.includes(word));
        if (!row.hidden) active++;
      });
      section.hidden = active === 0;
      matches += active;
    });
    count.textContent = matches ? matches + (matches === 1 ? ' entry' : ' entries') : 'No results. Try another model or product.';
  }
  pdfSearch.closest('.doc-search').hidden = false;
  pdfSearch.addEventListener('input', filterDocuments);
  function clearDocumentFilter() {
    pdfSearch.value = '';
    filterDocuments();
  }
  document.querySelector('.library nav').addEventListener('click', clearDocumentFilter);
  window.addEventListener('hashchange', clearDocumentFilter);
  filterDocuments();
}

// Expose the current catalogue filter to keyboard and screen reader users.
const filters = [...document.querySelectorAll('#range-products button[id^="filter-"]')];
function selectFilter(selected) {
  filters.forEach(button => button.setAttribute('aria-pressed', String(button === selected)));
}
selectFilter(document.getElementById('filter-all'));
filters.forEach(button => button.addEventListener('click', () => selectFilter(button)));

// Keep the current example visible until a different stage is selected.
for (const group of document.querySelectorAll('.scenarios, .trace')) {
  const stages = [...group.querySelectorAll('details')];
  const select = current => {
    for (const stage of stages) {
      const active = stage === current;
      stage.open = active;
      stage.querySelector('summary').setAttribute('aria-disabled', String(active));
    }
  };
  select(stages.find(stage => stage.open) || stages[0]);
  for (const stage of stages) {
    stage.querySelector('summary').addEventListener('click', event => {
      event.preventDefault();
      select(stage);
    });
  }
}

if (typeof HTMLDialogElement !== 'undefined' && HTMLDialogElement.prototype.showModal) {
  const selector = 'a[data-family],a[data-tech]';
  const viewer = document.createElement('dialog');
  viewer.id = 'explorer';
  viewer.setAttribute('aria-labelledby', 'explorer-label');
  viewer.innerHTML = `<div class="bar">
    <button type="button" class="text prev"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 12h17m-7-7 7 7-7 7"/></svg>Back</button>
    <span id="explorer-label"></span>
    <button type="button" class="icon close" aria-label="Close product finder"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 5l14 14M19 5 5 19"/></svg></button>
  </div><div class="panel"></div>`;
  document.body.append(viewer);
  const panel = viewer.querySelector('.panel');
  const back = viewer.querySelector('.prev');
  const dismiss = viewer.querySelector('.close');
  let content, request, origin, previous, pending = 0;

  // Load the small build-generated collection only for interested visitors.
  function loadViews() {
    if (!request) {
      request = fetch('/assets/explorer.json?v=9').then(response => {
        if (!response.ok) throw new Error('Quick view unavailable');
        return response.json();
      }).then(views => content = views).catch(() => { request = null; });
    }
    return request;
  }
  function warmUp(event) {
    if (event.target.closest(selector)) loadViews();
  }
  document.addEventListener('focusin', warmUp);
  document.addEventListener('pointerover', warmUp);
  function selectMode(mode) {
    for (const option of panel.querySelectorAll('[data-mode]')) {
      option.setAttribute('aria-pressed', String(mode === option.dataset.mode));
    }
    for (const choices of panel.querySelectorAll('[data-options]')) {
      choices.hidden = choices.dataset.options !== mode;
    }
  }
  function show(key, isTech) {
    // HTML comes exclusively from the static site generator, never from a query or form.
    panel.innerHTML = content[key];
    back.hidden = !isTech;
    viewer.querySelector('#explorer-label').textContent = isTech ? 'Motor technologies' : 'Product finder';
    if (!viewer.open) viewer.showModal();
    viewer.scrollTop = 0;
    dismiss.focus({preventScroll:true});
  }
  document.addEventListener('click', async event => {
    const link = event.target.closest(selector);
    if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const key = link.dataset.family || link.dataset.tech;
    const token = ++pending;
    if (!content) await loadViews();
    if (token !== pending) return;
    if (!content?.[key]) {
      window.location.assign(link.href);
      return;
    }
    if (!viewer.open) {
      origin = nav.contains(link) ? (nav.classList.contains('open') ? menu : link.closest('details').querySelector('summary')) : link;
      closeMenu();
      previous = null;
    } else {
      previous = {key, scroll:viewer.scrollTop};
    }
    show(key, Boolean(link.dataset.tech));
  });
  panel.addEventListener('click', event => {
    const button = event.target.closest('[data-mode]');
    if (button) selectMode(button.dataset.mode);
  });
  back.addEventListener('click', () => {
    show('motors', false);
    selectMode('technology');
    if (previous) {
      viewer.scrollTop = previous.scroll;
      panel.querySelector('[data-tech="' + previous.key + '"]')?.focus({preventScroll:true});
    }
  });
  dismiss.addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', event => {
    if (event.target !== viewer) return;
    const box = viewer.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) viewer.close();
  });
  viewer.addEventListener('close', () => {
    panel.replaceChildren();
    origin?.focus({preventScroll:true});
  });
}

// The technical index stays a complete list of links without JavaScript.
const modelQuery = document.querySelector('#model-query');
if (modelQuery) {
  const normalize = value => value.toLowerCase().replace(/[^a-z0-9]/g, '');
  const groups = [...document.querySelectorAll('.model-directory section')];
  const entries = groups.flatMap(section => {
    const heading = section.querySelector('h2').textContent;
    return [...section.querySelectorAll('a')].map(link => ({
      link, terms: normalize(heading + ' ' + link.textContent + ' ' + link.dataset.terms)
    }));
  });
  const filterIndex = () => {
    const terms = modelQuery.value.trim().split(/\s+/).map(normalize);
    let count = 0;
    for (const entry of entries) {
      const matches = terms.every(term => entry.terms.includes(term));
      entry.link.hidden = !matches;
      if (matches) count++;
    }
    for (const group of groups) group.hidden = !group.querySelector('a:not([hidden])');
    document.querySelector('#model-count').textContent = count ?
      count + (count === 1 ? ' result' : ' results') : 'No matches. Try a series or equipment name.';
  };
  modelQuery.closest('.doc-search').hidden = false;
  modelQuery.addEventListener('input', filterIndex);
  window.addEventListener('pageshow', filterIndex);
  filterIndex();
}

// Use canonical page links first. Use the section root for deeper product pages.
const navPages = [...nav.querySelectorAll('details .mega-inner a'),
  ...resourceMenu.querySelectorAll('.mega-inner a')].filter(a =>
  a.origin === location.origin && !a.hash && !a.search && !a.closest('.portfolio-preview, .portfolio-tools'));
const currentPage = navPages.find(a => a.pathname === location.pathname);
const currentSection = currentPage || navPages.find(a =>
  a.pathname !== '/' && a.pathname.endsWith('/') && location.pathname.startsWith(a.pathname));
currentPage?.setAttribute('aria-current', 'page');
currentSection?.closest('details').classList.add('current-section');
