// Orthographic projection of two coaxial solids. The stator OD and stack length
// come from the selected drawing. All smaller dimensions are illustrative.
(() => {
  const root = document.querySelector('#model-3d');
  const canvas = root.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const controls = root.querySelector('.rotor-controls');
  const angle = root.querySelector('#view-angle');
  const gap = root.querySelector('#separation');
  const select = controls.querySelector('select');
  const [toggle, reset] = controls.querySelectorAll('button');
  const fit = document.querySelector('.fit');
  const choices = fit.querySelectorAll('.fit-options button');
  const initial = choices[select.selectedIndex].dataset;
  let diameter = Number(initial.diameter);
  let length = Number(initial.length);
  const tau = Math.PI * 2;
  const steel = ['#687e95','#d6e6ef','#8399ac','#415975','#172e46','#55728d','#9cb1c6'];
  const bronze = ['#6c260f','#f08a3b','#ffcd87','#cc571b','#79290b','#ee9751','#a34416'];
  const alloy = ['#96bbce','#ffffff','#adc4d4','#69849b','#38536b','#172d41','#869db0'];

  function paint() {
    const view = angle.valueAsNumber * Math.PI / 180;
    const axial = Math.sin(view);
    const face = Math.cos(view);
    const radius = diameter / 2;
    const extension = (length + radius * 1.25) * gap.valueAsNumber / 100;
    const span = (length + extension)*axial + diameter*face;
    const zoom = Math.min(870/span, 505/(diameter + span*.16));
    const stator = (extension-length)*axial/2;
    const rotor = stator-extension*axial;
    ctx.resetTransform();
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.translate(500,318);
    ctx.rotate(-.16);
    ctx.scale(zoom,zoom);

    function metal(r, colours, tilt=0) {
      const g = ctx.createLinearGradient(-tilt,-r,tilt,r);
      colours.forEach((colour,i) => g.addColorStop(i/(colours.length-1),colour));
      return g;
    }
    function disk(x, r, paint, edge) {
      ctx.beginPath();
      ctx.ellipse(x,0,r*face,r,0,0,tau);
      ctx.fillStyle = paint;
      ctx.fill();
      if (edge) {
        ctx.strokeStyle=edge;
        ctx.lineWidth=.18;
        ctx.stroke();
      }
    }
    // The visible half of the cylindrical wall between two projected circles.
    function wall(x, width, r, fill, start=-Math.PI/2, end=Math.PI/2) {
      ctx.beginPath();
      ctx.ellipse(x,0,r*face,r,0,start,end);
      ctx.ellipse(x+width*axial,0,r*face,r,0,end,start,true);
      ctx.closePath();
      ctx.fillStyle=fill;
      ctx.fill();
    }
    function tube(x, r, colours, width = length) {
      const fill = metal(r,colours);
      disk(x+width*axial,r,fill,'#19364a');
      wall(x,width,r,fill);
      disk(x,r,metal(r,alloy,r*.45),'#314c67');
    }
    function sectors(x,r1,r2,count,space,fill) {
      for(let i=0;i<count;i++) {
        const a = i*tau/count+space;
        const b = (i+1)*tau/count-space;
        ctx.beginPath();
        ctx.ellipse(x,0,r2*face,r2,0,a,b);
        ctx.ellipse(x,0,r1*face,r1,0,b,a,true);
        ctx.closePath();
        ctx.fillStyle=fill;
        ctx.fill();
      }
    }

    // Centre line and soft contact shade sit behind the whole assembly.
    ctx.save();
    ctx.translate(0,radius*.98);
    ctx.scale(span*.5,radius*.22);
    const shadow = ctx.createRadialGradient(0,0,0,0,0,1);
    shadow.addColorStop(0,'#28476938');
    shadow.addColorStop(1,'#28476900');
    ctx.fillStyle=shadow;
    ctx.fillRect(-1,-1,2,2);
    ctx.restore();
    ctx.setLineDash([5,1.5,.7,1.5]);
    ctx.lineWidth=.24;
    ctx.strokeStyle='#3e698a';
    ctx.beginPath();
    ctx.moveTo(-460/zoom,0);
    ctx.lineTo(460/zoom,0);
    ctx.stroke();
    ctx.setLineDash([]);

    tube(stator,radius,steel);
    for(let z=1;z<length;z+=1.6) wall(stator+z*axial,.23,radius,'#031c3240');
    for (const z of [0,length-1]) wall(stator+z*axial,1,radius,metal(radius,alloy));
    disk(stator,.9*radius,'#102d42','#f3fcff');
    sectors(stator,radius*.57,radius*.88,12,.047,metal(radius,bronze));
    for(let r=.61;r<.88;r+=.045) sectors(stator,r*radius,(r+.01)*radius,12,.048,'#ffe5b78f');
    sectors(stator,radius*.535,radius*.905,12,.217,metal(radius,alloy));
    disk(stator,.55*radius,'#0a2132','#c4d2dd');
    // Clip the back opening and the inner surface to the stator bore.
    ctx.save();
    ctx.clip();
    disk(stator,.55*radius,metal(radius*.55,['#102231','#33495d','#0b1a2d','#455f79']));
    disk(stator+length*axial,.55*radius,'#e9f0f6');
    ctx.restore();

    const r = radius*.49;
    // The part inside the bore is occluded by the front of the core.
    const visible = Math.min(extension, length);
    tube(rotor,r,alloy,visible);
    const inset = length*.07;
    const segment = tau/10;
    for(let i=-2;i<=2;i++) {
      const colour = i%2 ? ['#015084','#5fbeed','#195d90','#072846'] : alloy;
      wall(rotor+inset*axial,Math.max(0,Math.min(visible-inset,length-inset*2)),r,metal(r,colour),(i-.48)*segment,(i+.48)*segment);
    }
    disk(rotor,r*.89,metal(r,steel,r*.48),'#bfd4e5');
    disk(rotor,r*.63,metal(r,alloy),'#162e43');
    disk(rotor,r*.47,'#0f2337','#cddce8');
    ctx.save();
    ctx.clip();
    disk(rotor+length*axial,r*.47,'#edf3f8');
    ctx.restore();
  }

  let frame;
  function refresh() {
    const separation = gap.valueAsNumber;
    for (const [input,unit] of [[angle,'°'],[gap,'%']]) {
      const value = input.value+unit;
      input.previousElementSibling.textContent = value;
      input.setAttribute('aria-valuetext', value);
    }
    toggle.textContent = separation ? 'Assemble' : 'Separate';
    const size = diameter+' mm OD · '+length+' mm core';
    root.querySelector('figcaption span').textContent = size;
    canvas.setAttribute('aria-label', 'Illustrative frameless motor, '+size+', '+
      angle.value+' degrees, '+separation+'% rotor separation.');
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(paint);
  }
  let motion;
  function stop() { cancelAnimationFrame(motion); }
  toggle.addEventListener('click', () => {
    stop();
    const start = performance.now();
    const from = gap.valueAsNumber;
    const to = from ? 0 : 100;
    function step(time) {
      const t = Math.max(0,Math.min(1,(time-start)/410));
      gap.value = from+(to-from)*(1-Math.cos(Math.PI*t))/2;
      refresh();
      if(t<1) motion=requestAnimationFrame(step);
    }
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) step(start+410);
    else motion=requestAnimationFrame(step);
  });
  reset.addEventListener('click', () => {
    stop();
    gap.value=gap.defaultValue;
    angle.value=angle.defaultValue;
    refresh();
  });
  for(const input of [angle,gap]) input.addEventListener('input', () => {stop();refresh();});
  select.addEventListener('change', () => choices[select.selectedIndex].click());
  fit.addEventListener('motorchange', ({detail}) => {
    diameter=detail.d;
    length=detail.l;
    refresh();
  });
  let origin;
  canvas.addEventListener('pointerdown', e => {
    if (!e.isPrimary || e.button!==0) return;
    canvas.setPointerCapture(e.pointerId);
    origin = {x:e.clientX, angle:angle.valueAsNumber};
  });
  canvas.addEventListener('pointermove', e => {
    if (!canvas.hasPointerCapture(e.pointerId)) return;
    angle.value = origin.angle + 140*(e.clientX-origin.x)/canvas.clientWidth;
    refresh();
  });
  controls.hidden=false;
  root.querySelector('img').hidden=true;
  root.querySelector('figcaption span:last-child').hidden=false;
  fit.querySelector('[href="#model-3d"]').hidden=false;
  canvas.hidden=false;
  refresh();
})();
