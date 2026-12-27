// the store shows one of three castles, picked at random on every visit; only the picked one is loaded
{
  const castles = [14, 15, 19], bg = document.createElement('link');
  bg.id = 'bg'; bg.rel = 'stylesheet';
  bg.setAttribute('blocking', 'render'); // no moment without a background
  bg.href = `assets/bg/castle${castles[Math.floor(Math.random() * castles.length)]}.css?v=20261227a`;
  document.head.append(bg);
}
