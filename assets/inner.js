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
    const zoom = document.createElement('button');
    zoom.className = 'zoom';
    zoom.type = 'button';
    zoom.textContent = 'Zoom 2×';
    zoom.setAttribute('aria-pressed', 'false');
    const stage = document.createElement('div');
    stage.className = 'art-stage';
    stage.setAttribute('role', 'group');
    stage.setAttribute('aria-label', 'Enlarged image. Scroll or use arrow keys to inspect.');
    const img = drawing.querySelector('img').cloneNode();
    stage.append(img);
    function magnify(active) {
      stage.classList.toggle('magnified', active);
      stage.tabIndex = active ? 0 : -1;
      zoom.setAttribute('aria-pressed', String(active));
      zoom.textContent = active ? 'Fit image' : 'Zoom 2×';
      if (active) {
        stage.scrollLeft = (stage.scrollWidth - stage.clientWidth) / 2;
        stage.scrollTop = (stage.scrollHeight - stage.clientHeight) / 2;
        stage.focus({preventScroll:true});
      }
    }
    zoom.addEventListener('click', () => magnify(!stage.classList.contains('magnified')));
    viewer.addEventListener('close', () => magnify(false));
    header.append(title, zoom, close);
    caption.textContent = drawing.querySelector('figcaption').firstChild.textContent.trim();
    figure.append(stage, caption);
    viewer.append(header, figure);
    document.body.append(viewer);
    open.hidden = false;
    open.addEventListener('click', () => viewer.showModal());
    close.addEventListener('click', () => viewer.close());
    viewer.addEventListener('click', event => {
      if (event.target === viewer) viewer.close();
    });
  }

  const parts = drawing?.querySelectorAll('.part-map button');
  if (parts?.length) {
    const note = document.createElement('div');
    note.className = 'part-note';
    note.setAttribute('role','status');
    note.textContent = 'Select a numbered part to explore the cutaway.';
    drawing.append(note);
    for (const part of parts) {
      part.hidden = false;
      part.addEventListener('click', () => {
        for (const marker of parts) marker.setAttribute('aria-pressed', String(marker === part));
        const label = document.createElement('strong');
        label.textContent = part.dataset.name + '. ';
        note.replaceChildren(label, part.dataset.note);
      });
    }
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
  // One guided pass, never an unattended loop. Manual selection always takes priority.
  const play = document.createElement('button');
  const playLabel = table ? 'Play six steps' : 'Walk through diagram';
  play.className = 'play-diagram';
  play.type = 'button';
  play.textContent = playLabel;
  controls.after(play);
  let timer;
  function stop() {
    clearTimeout(timer);
    timer = null;
    play.textContent = playLabel;
  }
  function playFrom(step) {
    show(buttons[step]);
    if (step === buttons.length - 1) return stop();
    play.textContent = 'Stop walkthrough';
    timer = setTimeout(() => playFrom(step + 1), table ? 3100 : 6000);
  }
  play.addEventListener('click', () => timer ? stop() : playFrom(0));
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
  for (const button of buttons) button.addEventListener('click', () => {
    stop();
    show(button);
  });
  show(buttons[0]);
  controls.hidden = false;
})();
