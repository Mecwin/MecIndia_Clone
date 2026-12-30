// The page contains every destination. Filtering never requires a fetch.
const directoryFilter = document.querySelector('#directory-filter');
if (directoryFilter) {
  const cards = [...document.querySelectorAll('.range-cards [data-in]')];
  const count = document.querySelector('.filter-count');
  function applyFilter() {
    const key = directoryFilter.value;
    directoryFilter.closest('.range-index').classList.toggle('filtered', Boolean(key));
    let matches = 0;
    for (const card of cards) {
      card.hidden = key !== '' && !card.dataset.in.split(' ').includes(key);
      if (!card.hidden) matches++;
      for (const link of card.querySelectorAll('[data-sectors]')) {
        link.hidden = key !== '' && !link.dataset.sectors.split(' ').includes(key);
      }
    }
    count.textContent = key ? matches + (matches === 1 ? ' result' : ' results') + ' for ' +
      directoryFilter.selectedOptions[0].text : '';
  }
  directoryFilter.parentElement.hidden = false;
  directoryFilter.addEventListener('change', applyFilter);
  window.addEventListener('pageshow', applyFilter);
  applyFilter();
}

const compareTool = document.querySelector('.compare-tool');
if (compareTool) {
  const selects = [...compareTool.querySelectorAll('select')];
  const rows = [...compareTool.querySelectorAll('tbody tr')];
  const query = new URLSearchParams(location.search);
  const keys = [...selects[0].options].map(option => option.value);
  function initComparison() {
    const first = query.get('motor');
    const second = query.get('other');
    selects[0].value = keys.includes(first) ? first : 'bldc';
    selects[1].value = keys.includes(second) && second !== selects[0].value ?
      second : (selects[0].value === 'pmsm' ? 'bldc' : 'pmsm');
  }
  function compare() {
    const pair = selects.map(select => select.value);
    const labels = selects.map(select => select.selectedOptions[0].text);
    selects.forEach((select, index) => {
      for (const option of select.options) option.disabled = option.value === pair[1-index];
      const facts = document.getElementById('facts-' + select.value).content.children;
      select.nextElementSibling.replaceChildren(facts[0].cloneNode(true));
      rows.forEach((row, i) => row.cells[index + 1].replaceChildren(facts[i + 1].cloneNode(true)));
    });
    const summary = 'Compare ' + labels.join(' and ') + ' motors';
    compareTool.querySelector('.comparison-status').textContent = summary;
    compareTool.querySelector('.btn').href = '/rfq/?' + new URLSearchParams({topic:'motors', product:summary});
  }
  for (const select of selects) select.addEventListener('change', () => {
    compare();
    const params = new URLSearchParams({motor:selects[0].value, other:selects[1].value});
    history.replaceState(history.state, '', location.pathname + '?' + params + '#compare');
  });
  initComparison();
  compare();
  compareTool.hidden = false;
  window.addEventListener('pageshow', compare);
}
