// Manual controls keep a story in place while someone reads it.
const highlights = document.querySelector('.story-controls');
if (highlights) {
  const slides = [...document.querySelectorAll('[data-story]')];
  const chapters = highlights.querySelectorAll('.chapters button');
  let active = 0;
  function showHighlight(index) {
    active = (index + slides.length) % slides.length;
    slides.forEach((slide, index) => { slide.hidden = index !== active; });
    chapters.forEach((button, i) => button.setAttribute('aria-pressed', String(i === active)));
    const heading = slides[active].querySelector('h1,h2').innerText.replaceAll('\n', ' ');
    highlights.querySelector('.story-status').textContent = (active + 1) + ' of ' + slides.length + '. ' + heading;
  }
  chapters.forEach((button, i) => button.addEventListener('click', () => showHighlight(i)));
  highlights.querySelector('.prev-story').addEventListener('click', () => showHighlight(active - 1));
  highlights.querySelector('.next-story').addEventListener('click', () => showHighlight(active + 1));
  highlights.hidden = false;
}

// Leave the link to the facilities page intact for new tabs and unsupported video.
const tour = document.querySelector('.tour-viewer');
const film = tour?.querySelector('video');
const tourLink = document.querySelector('.tour-link');
if (tourLink && typeof tour?.showModal === 'function' && film.canPlayType('video/mp4')) {
  tourLink.setAttribute('aria-haspopup', 'dialog');
  tourLink.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
    event.preventDefault();
    tour.showModal();
    film.play().catch(() => { /* Keep native controls for browsers that require a second tap. */ });
  });
  tour.addEventListener('close', () => film.pause());
  tour.addEventListener('click', event => {
    if (event.target === tour) tour.close();
  });
}

const steps = document.querySelector('.people .steps');
if (steps) {
  const controls = steps.querySelectorAll('button');
  function showStep(button) {
    for (const control of controls) {
      control.setAttribute('aria-pressed', String(control === button));
      document.getElementById(control.getAttribute('aria-controls')).hidden = control !== button;
    }
  }
  controls.forEach(control => control.addEventListener('click', () => showStep(control)));
  showStep(controls[0]);
  steps.hidden = false;
}

// Keep the illustration uncropped here so each marker follows its component.
const cutaway = document.querySelector('#cutaway');
if (cutaway && typeof cutaway.showModal === 'function') {
  const inspect = document.querySelector('.inspect button');
  const points = cutaway.querySelectorAll('.point');
  inspect.hidden = false;
  inspect.addEventListener('click', () => cutaway.showModal());
  for (const point of points) {
    point.addEventListener('click', () => {
      for (const item of points) {
        item.setAttribute('aria-pressed', String(item === point));
        document.getElementById(item.getAttribute('aria-controls')).hidden = item !== point;
      }
    });
  }
  cutaway.addEventListener('click', event => {
    if (event.target !== cutaway) return;
    const box = cutaway.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) cutaway.close();
  });
}

// The industry list remains direct links on touch, keyboard and without JavaScript.
const markets = [...document.querySelectorAll('.market')];
const photos = document.querySelectorAll('.sector-photo');
function showMarket(index) {
  markets.forEach((market, i) => {
    market.classList.toggle('selected', i === index);
    photos[i].classList.toggle('selected', i === index);
  });
}
markets.forEach((market, i) => {
  // A keyboard focus change can scroll another row under a stationary pointer.
  market.addEventListener('pointermove', event => {
    if (event.pointerType === 'mouse' && (event.movementX || event.movementY) &&
        !market.classList.contains('selected')) showMarket(i);
  });
  market.addEventListener('focus', () => showMarket(i));
});
showMarket(0);

// Bring the selected wire above both crossings. Without scripts the complete
// example stays visible, with the same connections in the SVG description.
const trace = document.querySelector('.pin-map [role=group]');
if (trace) {
  const buttons = trace.querySelectorAll('button');
  function followWire(selected) {
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button === selected));
      const wire = document.getElementById(button.getAttribute('aria-controls'));
      wire.classList.toggle('traced', button === selected);
      if (button === selected) wire.parentElement.append(wire);
    }
  }
  buttons.forEach(button => button.addEventListener('click', () => followWire(button)));
  trace.hidden = false;
  followWire(buttons[0]);
}
