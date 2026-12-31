// The server sends ordinary fragment links and all three readable sections.
for (const guide of document.querySelectorAll('.use-guide')) {
  const choices = guide.querySelector('.use-options');
  const tabs = [...choices.querySelectorAll('a')];
  const panels = tabs.map(link => document.getElementById(link.hash.slice(1)));
  if (panels.some(panel => !panel)) continue;
  choices.setAttribute('role', 'tablist');
  choices.setAttribute('aria-orientation', 'vertical');
  choices.setAttribute('aria-labelledby', 'application-question');
  function select(index) {
    tabs.forEach((tab,i) => {
      tab.tabIndex = i === index ? 0 : -1;
      tab.setAttribute('aria-selected', String(i === index));
      panels[i].hidden = i !== index;
    });
  }
  function followLink() {
    const index = tabs.findIndex(tab => tab.hash === location.hash);
    if (index < 0) return;
    select(index);
    guide.scrollIntoView({block:'start'});
  }
  for (const [i,tab] of tabs.entries()) {
    const panel = panels[i];
    panel.tabIndex = 0;
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', tab.id);
    tab.setAttribute('role','tab');
    tab.setAttribute('aria-controls',panel.id);
    tab.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      select(i);
      history.replaceState(history.state, '', tab.hash);
      if (matchMedia('(max-width:760px)').matches) {
        panel.scrollIntoView({block:'nearest'});
      }
    });
    tab.addEventListener('keydown', event => {
      const next = {ArrowDown:(i+1)%tabs.length, ArrowUp:(i+tabs.length-1)%tabs.length,
                    Home:0, End:tabs.length-1, ' ':i}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      tabs[next].focus();
      tabs[next].click();
    });
  }
  select(0);
  guide.classList.add('ready');
  followLink();
  window.addEventListener('hashchange',followLink);
}
