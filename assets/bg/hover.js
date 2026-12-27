/* The page background lights up around the mouse: a round window with the lit pattern glides after the pointer.
   Only two transforms change while it moves, nothing is painted again. Without a mouse nothing is loaded or drawn. */
(() => {
  if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return;
  const R = 230, base = document.querySelector('.pattern'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const win = document.createElement('div'), page = document.createElement('div'), lit = document.createElement('div');
  win.setAttribute('aria-hidden', 'true'); lit.className = 'pattern-lit';
  const mask = 'radial-gradient(closest-side,#000 20%,rgba(0,0,0,.6) 45%,rgba(0,0,0,.18) 75%,transparent)';
  win.style.cssText = `position:fixed;left:0;top:0;width:${2 * R}px;height:${2 * R}px;z-index:-1;pointer-events:none;overflow:hidden;opacity:0;transition:opacity .35s;will-change:transform;-webkit-mask-image:${mask};mask-image:${mask}`;
  page.style.cssText = 'position:absolute;left:0;top:0;width:100vw;height:100vh;will-change:transform'; lit.style.position = 'absolute';
  page.append(lit); win.append(page); document.querySelector('.glow').after(win);
  // the lit pattern drifts in step with the dark one
  const inStep = () => { const a = base.getAnimations()[0], b = lit.getAnimations()[0]; if (a && b && a.startTime !== null) b.startTime = a.startTime; };
  let x = 0, y = 0, tx = 0, ty = 0, on = false, moving = false;
  const step = () => {
    const k = calm ? 1 : .2; x += (tx - x) * k; y += (ty - y) * k;
    if (Math.abs(tx - x) + Math.abs(ty - y) < .3) { x = tx; y = ty; moving = false; } else requestAnimationFrame(step);
    win.style.transform = `translate3d(${x - R}px,${y - R}px,0)`; page.style.transform = `translate3d(${R - x}px,${R - y}px,0)`;
  };
  addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    tx = e.clientX; ty = e.clientY;
    if (!on) { on = true; x = tx; y = ty; inStep(); win.style.opacity = 1; }
    if (!moving) { moving = true; requestAnimationFrame(step); }
  }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { on = false; win.style.opacity = 0; });
})();
