// The HTML is compiled from the specification sheet. Keep both views at 2 SVG units per mm.
(() => {
  const root = document.querySelector('.fit');
  const choices = [...root.querySelectorAll('.fit-options button')];
  const views = [...root.querySelectorAll('.fit-views button')];
  const bands = root.querySelectorAll('.fit-data dl');
  const art = root.querySelector('.drawing-art');
  const sketch = root.querySelector('#sketch');
  const note = root.querySelector('figcaption span');
  const original = note.textContent;
  const zoom = root.querySelector('.inspect-art');
  const canEnlarge = !zoom.hidden;
  const part = id => sketch.querySelector('#' + id);
  const sizes = choices.map(({dataset}) => ({d:Number(dataset.diameter), l:Number(dataset.length)}));

  function envelope(face, side, {d, l}) {
    part(face).setAttribute('r', d);
    const bounds = {x:464-l, y:206-d, width:2*l, height:2*d};
    for (const [key, value] of Object.entries(bounds)) part(side).setAttribute(key, value);
  }
  function select(index) {
    const {d,l} = sizes[index];
    document.querySelector('.rotor-controls select').selectedIndex = index;
    document.querySelector('#model-3d a').href = choices[index].dataset.drawing;
    const other = sizes[1-index];
    choices.forEach((button,i) => {
      button.setAttribute('aria-pressed', String(i===index));
      bands[i].hidden = i!==index;
    });
    for (const link of document.querySelectorAll('.fit .actions a:first-child,.masthead .rfq')) {
      link.href = choices[index].dataset.enquiry;
    }
    root.dispatchEvent(new CustomEvent('motorchange', {detail:sizes[index]}));
    envelope('face', 'side', sizes[index]);
    envelope('otherFace', 'otherSide', other);
    part('od1').textContent = d + ' mm';
    part('len1').textContent = l + ' mm';
    part('leaders').setAttribute('d', `M${148-d} 50V206M${148+d} 50V206M${464-l} 50V${206-d}M${464+l} 50V${206-d}`);
    part('span1').setAttribute('d', `M${149-d} 65H${147+d}`);
    part('span2').setAttribute('d', `M${465-l} 65H${463+l}`);
    sketch.setAttribute('aria-label', `Stator diameter ${d} mm and core length ${l} mm. Dashed outline ${other.d} mm diameter and ${other.l} mm length.`);
    if (!sketch.hasAttribute('hidden') && sketch.animate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      sketch.animate([{opacity:0.45},{opacity:1}], {duration:200});
    }
  }
  function show(index) {
    views.forEach((button,i) => button.setAttribute('aria-pressed', String(i===index)));
    const measuring = index === 1;
    sketch.toggleAttribute('hidden', !measuring);
    art.classList.toggle('measuring', measuring);
    art.querySelector('img').hidden = measuring;
    zoom.hidden = measuring || !canEnlarge;
    note.textContent = measuring ? 'Dashed lines show the other model. Core length excludes winding ends.' : original;
  }
  choices.forEach((button,i) => button.addEventListener('click', () => select(i)));
  views.forEach((button,i) => button.addEventListener('click', () => show(i)));
  select(0);
  for (const element of root.querySelectorAll('.fit-options,.fit-data,.fit-views')) element.hidden = false;
})();
