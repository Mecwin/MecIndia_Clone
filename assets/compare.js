// Compare two published options. The original catalogues remain independent of this control.
(() => {
  const panel = document.querySelector('.matrix');
  if (!panel) return;
  const picks = [...panel.querySelectorAll('select')];
  const photos = [new Image(), new Image()];
  for (const photo of photos) { photo.alt = ''; photo.loading = 'lazy'; }
  const rows = panel.querySelectorAll('dl div');
  const links = panel.querySelectorAll('.matrix-links a');
  const status = panel.querySelector('[role=status]');
  const shortcut = document.querySelector('[data-compare-options]');
  // Let long part names wrap while keeping the native picker, keyboard and touch behaviour.
  const labels = picks.map(pick => {
    const name = document.createElement('span');
    name.setAttribute('aria-hidden','true');
    pick.before(name);
    return name;
  });
  let records = [];

  function display() {
    const selected = picks.map(pick => records[pick.selectedIndex]);
    selected.forEach((record, index) => {
      const other = picks[1-index];
      for (const option of other.options) option.disabled = option.value === picks[index].value;
      labels[index].textContent = record.name || record.title;
      photos[index].src = record.photo;
      rows.forEach((row, n) => {
        row.children[index+1].textContent = record.values[n];
        row.children[index+1].setAttribute('aria-label', record.title + ' — ' + record.values[n]);
      });
      links[index].href = record.href;
      links[index].textContent = record.action || 'View details';
      links[index].setAttribute('aria-label', links[index].textContent + ' — ' + record.title);
    });
    status.textContent = 'Comparing ' + selected.map(item => item.title).join(' and ');
  }
  function populate(items) {
    const previous = picks.map(pick => pick.value);
    records = items;
    const unavailable = records.length < 2;
    panel.hidden = unavailable;
    if (shortcut) shortcut.hidden = unavailable;
    for (const pick of picks) pick.replaceChildren(...records.map(item => new Option(item.title, item.id || item.href)));
    if (unavailable) return;
    picks.forEach((pick,i) => {
      if (records.some(item => (item.id || item.href) === previous[i])) pick.value = previous[i];
      else pick.selectedIndex = i;
    });
    if (picks[0].value === picks[1].value) picks[1].selectedIndex = picks[0].selectedIndex === 0 ? 1 : 0;
    panel.querySelector('.matrix-photos').replaceChildren(...photos);
    display();
  }
  picks.forEach(pick => pick.addEventListener('change', display));
  if (shortcut) shortcut.addEventListener('click', () => {
    panel.querySelector('h2').focus({preventScroll:true});
    panel.scrollIntoView({block:'start'});
  });

  const catalogue = document.querySelector('.handling');
  if (catalogue) {
    function shortlist() {
      const selected = [...catalogue.querySelectorAll('.model-table tr.chosen')];
      populate(selected.map(row => {
        const text = selector => row.querySelector(selector).textContent.trim();
        return {
          id:row.id, name:text('strong'), title:text('strong') + ' · ' + text('.model'), photo:row.querySelector('img').src,
          href:row.querySelector('a').getAttribute('href'), action:text('a'),
          values:[text('.model'), text('.voltage'), text('.power'),
            [text('.specification'),row.querySelector('.verify')?.textContent].filter(Boolean).join(' · ')]
        };
      }));
    }
    const review = document.createElement('button');
    review.type = 'button';
    review.className = 'btn matrix-review';
    review.textContent = 'Review full shortlist';
    review.setAttribute('aria-haspopup','dialog');
    review.addEventListener('click', () => catalogue.querySelector('.review-models').click());
    panel.append(review);
    catalogue.addEventListener('mecwin:shortlist-change',shortlist);
    shortlist();
  } else {
    const options = panel.querySelector('template').content.children;
    populate([...options].map(option => ({
      ...option.dataset, values:[...option.children].map(cell => cell.textContent)
    })));
  }
})();
