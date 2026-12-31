// Each story has a bookmark. With scripts off all six stay in reading order.
(() => {
  const section = document.querySelector('#workshop');
  const links = [...section.querySelectorAll('nav a')];
  const stories = links.map(link => document.getElementById(link.hash.slice(1)));
  const title = section.querySelector('h2');
  function render() {
    const active = Math.max(0, links.findIndex(link => link.hash === location.hash));
    stories.forEach((story,i) => {
      story.hidden = i !== active;
      story.classList.toggle('mw-enter', i === active);
      if (i === active) links[i].setAttribute('aria-current','location');
      else links[i].removeAttribute('aria-current');
    });
  }
  function navigate() {
    render();
    if (links.some(link => link.hash === location.hash)) title.scrollIntoView({block:'start'});
  }
  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      history.replaceState(history.state, '', link.hash);
      render();
    });
  }
  addEventListener('hashchange',navigate);
  render();
  // Native fragment scrolling after load otherwise puts the story selector above the viewport.
  addEventListener('load',navigate,{once:true});
})();
