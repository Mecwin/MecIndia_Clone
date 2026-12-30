// Manual controls keep a story in place while someone reads it.
const highlights = document.querySelector('.story-controls');
if (highlights) {
  const slides = [...document.querySelectorAll('[data-story]')];
  let active = 0;
  function showHighlight(step) {
    active = (active + step + slides.length) % slides.length;
    slides.forEach((slide, index) => { slide.hidden = index !== active; });
    highlights.querySelector('b').textContent = String(active + 1).padStart(2, '0');
    highlights.style.setProperty('--offset', active * 100 + '%');
    const heading = slides[active].querySelector('h1,h2').innerText.replaceAll('\n', ' ');
    highlights.querySelector('.story-status').textContent = (active + 1) + ' of ' + slides.length + '. ' + heading;
  }
  const [previous, next] = highlights.querySelectorAll('button');
  previous.addEventListener('click', () => showHighlight(-1));
  next.addEventListener('click', () => showHighlight(1));
  highlights.hidden = false;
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
