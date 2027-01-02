// The page contains every destination. Filtering never requires a fetch.
const directoryFilter = document.querySelector('#directory-filter');
if (directoryFilter) {
  const index = directoryFilter.closest('.range-index');
  const cards = [...index.querySelectorAll('.industry-cards article')];
  const links = [...index.querySelectorAll('.family-strip a')];
  const response = index.querySelector('.filter-response');
  const target = response.querySelector('a');
  const param = directoryFilter.name;
  // Retain shared links from the previous five-family, nine-industry directory.
  function restore() {
    const saved = new URLSearchParams(location.search).get(param);
    const legacy = {product:['drone-motors','agriculture','material-handling'],industry:['off-highway']};
    if (legacy[param].includes(saved)) {
      const label = { 'drone-motors':'Drone Motors', agriculture:'Solar pumping',
                      'material-handling':'Traction systems','off-highway':'Off-Highway Equipment' }[saved];
      const option = new Option(label, saved);
      option.hidden = true;
      option.dataset.page = (saved === 'drone-motors' ? '/products/' : '/industries/') + saved + '/';
      if (![...directoryFilter.options].some(o => o.value === saved)) directoryFilter.add(option);
    }
    directoryFilter.value = saved || '';
    applyFilter();
  }
  function applyFilter() {
    const key = directoryFilter.value;
    const match = key === 'off-highway' ? 'material-handling' : key;
    for (const card of cards) {
      card.hidden = !!match && !card.dataset.in.split(' ').includes(match)
        && card.querySelector('a').pathname !== '/industries/' + match + '/';
    }
    for (const link of links) link.hidden = !!match && !link.dataset.sectors.split(' ').includes(match);
    response.hidden = !key;
    if (key) {
      const option = directoryFilter.selectedOptions[0];
      const n = cards.filter(c => !c.hidden).length;
      response.querySelector('.filter-count').textContent = n + (n === 1 ? ' industry' : ' industries') + ' shown';
      target.href = option.dataset.page;
      target.replaceChildren('Explore ' + option.text, target.querySelector('svg'));
    }
  }
  function updateFilter() {
    applyFilter();
    const url = new URL(location.href);
    if (directoryFilter.value) url.searchParams.set(param, directoryFilter.value);
    else url.searchParams.delete(param);
    url.hash = index.id;
    history.replaceState(history.state, '', url);
  }
  directoryFilter.parentElement.hidden = false;
  directoryFilter.addEventListener('change', updateFilter);
  response.querySelector('button').addEventListener('click', () => {
    directoryFilter.value = '';
    updateFilter();
    directoryFilter.focus();
  });
  window.addEventListener('pageshow', restore);
  restore();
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
