// Progressive enhancements for the individual engineering pages.
(() => {
  const drawing = document.querySelector('main .drawing');
  if (drawing && typeof HTMLDialogElement !== 'undefined' && HTMLDialogElement.prototype.showModal) {
    const open = drawing.querySelector('.inspect-art');
    const viewer = document.createElement('dialog');
    const header = document.createElement('div');
    const title = document.createElement('h2');
    const close = document.createElement('button');
    const figure = document.createElement('figure');
    const caption = document.createElement('figcaption');
    viewer.className = 'art-viewer';
    viewer.setAttribute('aria-labelledby', 'art-heading');
    title.id = 'art-heading';
    title.textContent = document.querySelector('main h1').textContent;
    close.type = 'button';
    close.textContent = '×';
    close.setAttribute('aria-label', 'Close enlarged view');
    header.append(title, close);
    caption.textContent = drawing.querySelector('figcaption').firstChild.textContent.trim();
    figure.append(drawing.querySelector('img').cloneNode(), caption);
    viewer.append(header, figure);
    document.body.append(viewer);
    open.hidden = false;
    open.addEventListener('click', () => viewer.showModal());
    close.addEventListener('click', () => viewer.close());
    viewer.addEventListener('click', event => {
      if (event.target === viewer) viewer.close();
    });
  }

  const controls = document.querySelector('.reading');
  if (!controls) return;
  const buttons = controls.querySelectorAll('button');
  const diagram = document.querySelector('.motor-diagram');
  const table = diagram.querySelector('table');

  // Read each phase from the published table so the explanation stays in sync.
  function switching(step) {
    const phases = {};
    for (const row of table.rows) {
      for (const cell of row.cells) cell.classList.toggle('selected-step', cell.cellIndex === step);
      if (row.rowIndex) phases[row.cells[step].textContent.trim()] = row.cells[0].textContent;
    }
    return 'Step ' + step + '. Current enters phase ' + phases['+'] + ' and leaves phase ' +
      phases['−'] + '. Phase ' + phases['·'] + ' is undriven.';
  }

  function show(button) {
    for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
    const part = button.dataset.part;
    for (const component of diagram.querySelectorAll('[data-signal]')) {
      component.classList.toggle('emphasis', component.dataset.signal === part);
    }
    controls.querySelector('[role=status]').textContent = table ? switching(Number(part)) : button.dataset.note;
  }
  for (const button of buttons) button.addEventListener('click', () => show(button));
  show(buttons[0]);
  controls.hidden = false;
})();
