/* Page background "logos": builds the rows of logos (movement: logos.css). Near the mouse a logo lights up, moves aside
   and turns a little, then floats back. Clicking does nothing. Without a mouse this only builds the rows. */
(() => {
  const GX = 230, GY = 180, HALF = 42, DIM = .13, NEAR = 270, PUSH = 1200;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const box = document.createElement('div'), field = document.createElement('div');
  box.className = 'logos'; box.setAttribute('aria-hidden', 'true'); box.append(field); document.querySelector('.glow').after(box);
  let cols = 0, rows = 0, logos = [];

  function build(){
    const nc = Math.ceil(innerWidth / GX) + 2, nr = Math.ceil(innerHeight / GY) + 3;
    if (nc <= cols && nr <= rows) return;
    cols = Math.max(cols, nc); rows = Math.max(rows, nr); logos = []; field.textContent = '';
    for (let r = 0; r < rows; r++) for (let q = 0; q < cols; q++){
      const i = document.createElement('i'), el = document.createElement('b'), x = (q + (r % 2) / 2) * GX, y = r * GY;
      // The field starts over after one column and two rows. Logos that take each other's place then sway alike, so nobody sees it.
      const k = ((q - (r >> 1) + 50) * 2 + r % 2) * 7919 % 97 / 97;
      i.style.cssText = `left:${x}px;top:${y}px;animation-duration:${(7 + k * 5).toFixed(2)}s;animation-delay:-${(k * 31).toFixed(2)}s`;
      i.append(el); field.append(i); logos.push({ el, q, r, x: x - GX + HALF, y: y - 2 * GY + HALF, dx: 0, dy: 0, vx: 0, vy: 0, lit: 0 });
    }
  }
  build(); addEventListener('resize', build);
  if (!matchMedia('(hover:hover) and (pointer:fine)').matches) return;

  let mx = 0, my = 0, mouse = false, frame = 0, last = 0, round = 0;
  const drift = field.getAnimations()[0];
  function step(now){
    frame = 0;
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    const p = drift ? drift.effect.getComputedTiming() : { progress: 0, currentIteration: 0 };
    if (p.currentIteration !== round){   // the field started over: hand light and movement on to the logo that is there now
      round = p.currentIteration;
      const old = new Map(logos.map(l => [l.q + ',' + l.r, [l.dx, l.dy, l.vx, l.vy, l.lit]]));
      for (const l of logos) [l.dx, l.dy, l.vx, l.vy, l.lit] = old.get((l.q - 1) + ',' + (l.r - 2)) || [0, 0, 0, 0, 0];
      for (const l of logos) l.el.style.cssText = '';
    }
    let busy = mouse;
    for (const l of logos){
      const ax = l.x + p.progress * GX + l.dx - mx, ay = l.y + p.progress * 2 * GY + l.dy - my, far = Math.hypot(ax, ay) || 1;
      const near = mouse ? Math.max(0, 1 - far / NEAR) : 0;
      // the light counts from where the logo belongs, so it stays bright although it moved aside
      const w = mouse ? Math.max(0, 1 - Math.hypot(ax - l.dx, ay - l.dy) / NEAR) : 0, want = Math.min(1, w * w * (3 - 2 * w) * 1.25);
      if (!want && l.lit < .004 && Math.abs(l.dx) + Math.abs(l.dy) < .1){ if (l.lit){ l.lit = l.dx = l.dy = l.vx = l.vy = 0; l.el.style.cssText = ''; } continue; }
      busy = true;
      l.lit += (want - l.lit) * Math.min(1, dt * (want > l.lit ? 9 : 2.5));
      if (!still){
        l.vx += (ax / far * near * PUSH - l.dx * 20 - l.vx * 6) * dt; l.vy += (ay / far * near * PUSH - l.dy * 20 - l.vy * 6) * dt;
        l.dx += l.vx * dt; l.dy += l.vy * dt;
      }
      l.el.style.opacity = (DIM + (1 - DIM) * l.lit).toFixed(3);
      l.el.style.transform = `translate(${l.dx.toFixed(1)}px,${l.dy.toFixed(1)}px) rotate(${(l.dx * .25).toFixed(2)}deg) scale(${(1 + l.lit * .16).toFixed(3)})`;
    }
    if (busy) next();
  }
  const next = () => { if (!frame) frame = requestAnimationFrame(step); };
  const wake = () => { if (!frame) last = performance.now(); next(); };
  addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; mx = e.clientX; my = e.clientY; mouse = true; wake(); }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { mouse = false; });
})();
