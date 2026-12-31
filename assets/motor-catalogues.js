(() => {
  const root = document.querySelector('.buyer-catalogue');
  if (!root || typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;

  for (const link of root.querySelectorAll('.application-tile')) {
    const sheet = document.getElementById(link.getAttribute('aria-controls'));
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      sheet.showModal();
    });
  }

  const marketSelector = root.querySelector('.market-choices');
  if (marketSelector) {
    const buttons = [...marketSelector.querySelectorAll('button')];
    function chooseMarket(current) {
      for (const button of buttons) {
        const active = button === current;
        button.setAttribute('aria-pressed', String(active));
        document.getElementById(button.getAttribute('aria-controls')).hidden = !active;
      }
    }
    for (const button of buttons) button.addEventListener('click', () => chooseMarket(button));
    chooseMarket(buttons[0]);
    marketSelector.hidden = false;
  }

  if (!root.classList.contains('handling')) return;
  const get = selector => root.querySelector(selector);
  const search = get('input[type=search]');
  const voltage = get('select');
  const families = [...root.querySelectorAll('.family-tabs button')];
  const bar = get('.model-bar');
  const sheet = get('dialog');
  const text = get('textarea');
  const link = get('.draft');
  const mailto = link.getAttribute('href') + '&body=';
  const message = get('.copy-message');
  const selected = new Set();
  const rows = [...root.querySelectorAll('tbody tr')].map(row => {
    const read = selector => row.querySelector(selector).textContent;
    const volts = read('.voltage');
    const name = read('strong');
    const model = read('.model');
    const power = read('.power');
    const details = [name, model, power, volts === 'Confirm' ? 'Confirm voltage' : volts, 'PDF p. ' + row.dataset.page];
    const terms = [name, model, read('.specification'), power, row.dataset.family, volts].join(' ').toLowerCase();
    return {row, button: row.querySelector('button'), terms, details: details.join(' | '), volts: volts.split(' / ')};
  });

  // Keep all families accessible on narrow screens without pushing the results below the fold.
  const familySelect = document.createElement('select');
  for (const button of families) {
    familySelect.add(new Option(button.textContent.trim().replace(/ (\d+)$/, ' ($1)'), button.value));
  }
  const label = document.createElement('label');
  label.className = 'family-select';
  label.append('Product family', familySelect);
  get('.model-fields').prepend(label);
  const requestedFamily = new URLSearchParams(location.search).get('family');
  let family = families.find(button => button.value === requestedFamily) || families[0];
  familySelect.addEventListener('change', () => {
    family = families[familySelect.selectedIndex];
    filter();
  });
  function filter() {
    const words = search.value.trim().toLowerCase().split(/\s+/);
    let count = 0;
    for (const item of rows) {
      const match = (!family.value || item.row.dataset.family === family.value) &&
        (!voltage.value || item.volts.includes(voltage.value)) &&
        words.every(word => item.terms.includes(word));
      item.row.hidden = !match;
      if (match) count++;
    }
    familySelect.value = family.value;
    families.forEach(button => button.setAttribute('aria-pressed', String(button === family)));
    get('.family-guidance').textContent = family.dataset.guidance;
    get('.model-count').textContent = count + ' of ' + rows.length + ' products';
    get('.no-products').hidden = count !== 0;
  }
  for (const button of families) {
    button.addEventListener('click', () => {
      family = button;
      filter();
    });
  }
  search.addEventListener('input', filter);
  voltage.addEventListener('change', filter);
  get('.reset-models').addEventListener('click', () => {
    family = families[0];
    search.value = voltage.value = '';
    filter();
  });

  function updateSelection() {
    for (const item of rows) {
      const added = selected.has(item);
      item.button.setAttribute('aria-pressed', String(added));
      item.button.textContent = added ? '✓ Added' : '+ Select';
      item.row.classList.toggle('chosen', added);
    }
    root.dispatchEvent(new Event('mecwin:shortlist-change'));
    bar.hidden = selected.size === 0;
    get('.model-bar strong').textContent = selected.size + ' selected';
  }
  for (const item of rows) {
    item.button.addEventListener('click', () => {
      if (!selected.delete(item)) selected.add(item);
      updateSelection();
    });
  }
  get('.clear-models').addEventListener('click', () => {
    lastSelection = '';
    text.value = '';
    updateDraft();
    selected.clear();
    updateSelection();
    search.focus();
  });
  function updateDraft() {
    const url = mailto + encodeURIComponent(text.value);
    link.setAttribute('href', url);
    get('.length-warning').hidden = url.length <= 1900;
    message.textContent = '';
  }
  let lastSelection = '';
  get('.review-models').addEventListener('click', () => {
    const items = [...selected].map(item => item.details + '\nQuantity: ').join('\n\n');
    if (items !== lastSelection) {
      text.value = 'Dear Mecwin team,\n\nPlease confirm suitability, price and delivery for the following items.\n\n' +
        items + '\n\nApplication and load: \nOperating hours and speed: \nDelivery location: \nName and company: ';
      lastSelection = items;
    }
    updateDraft();
    sheet.showModal();
  });
  text.addEventListener('input', updateDraft);
  get('.copy-models').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(text.value);
      document.dispatchEvent(new Event('mecwin:shortlist-copied'));
      message.textContent = 'Copied.';
    } catch {
      text.focus();
      text.select();
      message.textContent = 'Use your keyboard to copy the selected text.';
    }
  });
  filter();
  root.classList.add('interactive');
  get('.model-controls').hidden = false;
})();
