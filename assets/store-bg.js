// The look of the store and support pages, decided before the page is drawn. The visitor's choices come from the gear in the top bar (store-settings.js):
// background off (the start) = "flames", the first background; on = one of three castles, picked at random on every visit (only the picked one is loaded).
{
  const read = k => { try { return localStorage.getItem(k); } catch { return null; } };
  // another page names its own castle: <script data-castles="6">, without the soft layer that belongs to the store's three
  const own = document.currentScript.dataset.castles, castles = own ? own.split(',') : [14, 15, 19], castle = castles[Math.floor(Math.random() * castles.length)];
  const root = document.documentElement, link = id => {
    const l = document.createElement('link');
    l.id = id; l.rel = 'stylesheet';
    l.setAttribute('blocking', 'render'); // no moment without a background
    return l;
  };
  const bg = link('bg'), soft = link('bgSoft');
  window.storeLook = {
    background(on){
      root.dataset.bg = on ? 'on' : 'off';
      bg.href = on ? `assets/bg/castle${castle}.css?v=20261227a` : 'assets/bg/flames.css?v=20261227a';
      if (on && !own){ soft.href = 'assets/bg/store-soft.css?v=1'; bg.after(soft); } else soft.remove();
    },
    particles(on){ root.dataset.fx = on ? 'on' : 'off'; }, // the yellow embers, on every background
    theme(name){ root.dataset.theme = name === 'light' ? 'light' : 'dark'; }
  };
  document.head.append(bg);
  storeLook.background(read('flame-bg') === 'on');
  storeLook.particles(read('flame-fx') !== 'off');
  storeLook.theme(read('flame-theme'));
}
