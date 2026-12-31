// Generate a local working document. Only the printed prompts are included.
(() => {
  const review = document.querySelector('.qualification');
  const save = review.querySelector('.save-plan');
  const button = save.querySelector('button');
  const items = [...review.querySelectorAll('li')];
  function selected() {
    return items.filter(item => item.querySelector('input').checked);
  }
  function update() {
    const count = selected().length;
    button.disabled = count === 0;
    save.querySelector('[role=status]').textContent = count ?
      count + ' of ' + items.length + ' items selected' : 'Select an item to save a checklist.';
  }
  button.addEventListener('click', () => {
    const text = selected().map(item => [
      '[ ] ' + item.querySelector('strong').textContent,
      item.querySelector('span span').textContent,
      item.querySelector('a').href,
      'Reviewer __________   Due __________   Decision __________'
    ].join('\r\n')).join('\r\n\r\n');
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob(['Mecwin | Supplier qualification\r\n\r\n' + text],
      {type:'text/plain;charset=utf-8'}));
    link.download = 'Mecwin-supplier-checklist.txt';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  });
  review.addEventListener('change', update);
  window.addEventListener('pageshow', update);
  save.hidden = false;
  update();
})();
