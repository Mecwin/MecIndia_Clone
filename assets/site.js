const menu = document.querySelector('header .menu');
const nav = document.querySelector('#nav');
function closeMenu() {
  nav.querySelectorAll('details[open]').forEach(item => item.open = false);
  nav.classList.remove('open');
  menu.setAttribute('aria-expanded', 'false');
}
menu.addEventListener('click', () => {
  if (nav.classList.contains('open')) closeMenu();
  else {
    nav.classList.add('open');
    menu.setAttribute('aria-expanded', 'true');
  }
});
nav.addEventListener('click', event => {
  if (event.target.matches('summary')) {
    nav.querySelectorAll('details[open]').forEach(item => {
      if (!item.contains(event.target)) item.open = false;
    });
  }
});
document.addEventListener('focusin', event => {
  if (!nav.contains(event.target) && event.target !== menu) closeMenu();
  else nav.querySelectorAll('details[open]').forEach(item => {
    if (!item.contains(event.target)) item.open = false;
  });
});
document.addEventListener('click', event => {
  if (!nav.contains(event.target) && !menu.contains(event.target)) closeMenu();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    const target = nav.classList.contains('open') ? menu : nav.querySelector('details[open] summary');
    closeMenu();
    target?.focus();
  }
});

const quote = document.querySelector('#quote');
if (quote) initForm(quote);
function initForm(form) {
  const submit = form.querySelector('[type=submit]');
  const status = form.querySelector('#status');
  const topic = form.elements.topic;
  const selected = new URLSearchParams(location.search).get('topic');
  if ([...topic.options].some(opt => opt.value === selected)) topic.value = selected;
  let online = false;
  submit.disabled = false;
  // A static host has no inbox. Only offer uploads after a positive API handshake.
  fetch('/api/rfq/status', {cache:'no-store'}).then(res => res.ok ? res.json() : null)
    .then(result => {
      if (result?.accepting !== true || result?.service !== 'mecwin-rfq') return;
      online = true;
      submit.textContent = 'Submit RFQ';
      status.textContent = 'Your request will be recorded for the Mecwin marketing team.';
      form.querySelector('#upload').hidden = false;
      form.elements.drawing.disabled = false;
    }).catch(() => {});
  function plain() {
    return [...form.elements].filter(el => el.name && !['website','drawing'].includes(el.name))
      .map(el => el.labels[0].firstChild.textContent.replace(/\s*\*$/, '') + ': ' +
        (el === topic ? topic.selectedOptions[0].text : el.value)).join('\n');
  }
  form.querySelector('#copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(plain());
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
      const res = await fetch('/api/rfq', {method:'POST',body:new FormData(form)});
      const result = await res.json();
      if (!res.ok || !result.reference) throw new Error();
      status.textContent = 'Request recorded. Your reference is ' + result.reference + '.';
      const category = topic.value;
      form.reset();
      if (trackingChoice()) {
        loadTags();
        window.dataLayer.push({event:'rfq_recorded',topic:category});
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
if (trackingChoice() && !quote) loadTags();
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

const bannerIndex = document.querySelector('.banner-index');
if (bannerIndex) {
  const choices = [...bannerIndex.querySelectorAll('button')];
  bannerIndex.hidden = false;
  choices.forEach(button => {
    button.addEventListener('click', () => {
      choices.forEach(choice => {
        const selected = button === choice;
        choice.setAttribute('aria-pressed', String(selected));
        document.getElementById(choice.getAttribute('aria-controls')).hidden = !selected;
      });
    });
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
