/* Playing with the page background: a light follows the mouse, and two magma cubes jump around. A click on a cube
   makes it burst into rainbow pixels, 10 seconds later it is back. Everything is drawn behind the page in hard square pixels.
   Buttons, links and cards work as always: only clicks on the bare background count. */
(() => {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let top = document.querySelector('.glow'); const glow = top, rnd = (a, b) => a + Math.random() * (b - a);
  const layer = (css) => {
    const c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); c.className = 'bgplay';
    c.style.cssText = 'position:fixed;left:0;top:0;z-index:-1;pointer-events:none;image-rendering:pixelated;' + css;
    top.after(c); top = c; return c; // each one above the one before
  };

  /* ----- the light: rings of hard pixels, drawn once and then only moved ----- */
  if (matchMedia('(hover:hover)').matches) {
    const N = 88, PX = 4, BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
    const paint = (cv, colours) => {
      cv.width = cv.height = N; const x = cv.getContext('2d'), im = x.createImageData(N, N);
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const v = (1 - Math.hypot(i - N / 2 + .5, j - N / 2 + .5) / (N / 2)) * colours.length + (BAYER[(j & 3) * 4 + (i & 3)] / 16 - .5) * .5;
        const c = colours[Math.min(colours.length - 1, Math.floor(v))], k = (j * N + i) * 4;
        if (v >= 0 && c) { im.data[k] = c[0]; im.data[k + 1] = c[1]; im.data[k + 2] = c[2]; im.data[k + 3] = 255; }
      }
      x.putImageData(im, 0, 0);
    };
    const size = `width:${N * PX}px;height:${N * PX}px;opacity:0;transition:opacity .15s;will-change:transform;`;
    const lift = layer(size + 'mix-blend-mode:color-dodge'), warm = layer(size + 'mix-blend-mode:screen');
    paint(warm, [[18, 7, 2], [34, 13, 4], [54, 22, 7], [78, 36, 12]]);
    paint(lift, [[52, 32, 20], [96, 60, 36], [132, 86, 50], [160, 108, 64]]);
    let mx = 0, my = 0, due = false;
    addEventListener('pointermove', e => {
      if (e.pointerType === 'touch') return;
      mx = e.clientX; my = e.clientY;
      if (!due) { due = true; requestAnimationFrame(() => {
        due = false; const t = `translate(${Math.round(mx / PX) * PX - N * PX / 2}px,${Math.round(my / PX) * PX - N * PX / 2}px)`;
        for (const c of [warm, lift]) { c.style.transform = t; c.style.opacity = 1; }
      }); }
    }, { passive: true });
    document.documentElement.addEventListener('pointerleave', () => { warm.style.opacity = lift.style.opacity = 0; });
  }
  if (calm) return; // no moving things for visitors who asked their device for less motion

  /* ----- sparks, cubes and explosions share one small canvas that is scaled up ----- */
  const cv = layer('width:100vw;height:100vh'), g = cv.getContext('2d');
  let S = 3, W = 0, H = 0, floor = 0, sparks = [], cubes = [], bits = [], last = 0;
  const spark = any => ({ x: rnd(0, W), y: any ? rnd(0, H) : H, v: rnd(7, 22), w: rnd(0, 6), life: rnd(.35, 1) });
  const size = () => {
    S = innerWidth < 1000 ? 2 : 3; W = cv.width = Math.ceil(innerWidth / S); H = cv.height = Math.ceil(innerHeight / S);
    cv.style.width = W * S + 'px'; cv.style.height = H * S + 'px';
    floor = H - Math.round((parseFloat(getComputedStyle(glow).getPropertyValue('--floor')) || 9) / S);
    sparks = Array.from({ length: Math.round(Math.min(46, W / 9)) }, () => spark(true));
    for (const c of cubes) { c.x = Math.min(c.x, W - 12); c.y = Math.min(c.y, floor); }
  };
  addEventListener('resize', size); size(); addEventListener('load', size);

  // is this spot of the window bare background, with no card, bar or window over it?
  const bare = el => {
    for (; el && el !== document.body && el !== document.documentElement; el = el.parentElement) {
      if (el.matches('a,button,input,select,textarea,label,[role=button],[data-copy],[data-buy]')) return false;
      const s = getComputedStyle(el); if (s.backgroundImage !== 'none' || !/^(transparent|rgba\(.*, 0\))$/.test(s.backgroundColor)) return false;
    }
    return true;
  };
  const free = (x, y) => x > 11 && x < W - 11 && bare(document.elementFromPoint(x * S, Math.min(innerHeight - 1, y * S)));

  const BIG = 20; // a cube: five slabs, 20 wide and 4 high; in the air they come apart and the lava between them shows
  const jump = c => {
    let to = c.x;
    for (let i = 0; i < 6; i++) { const t = c.x + rnd(-46, 46); if (free(t, floor - 10)) { to = t; break; } }
    c.vy = -rnd(105, 165); c.vx = (to - c.x) / (2 * -c.vy / 300); c.air = true;
  };
  const drawCube = c => {
    const gap = c.air ? Math.min(2, Math.round(Math.abs(c.vy) / 60)) : 0, flat = c.squash > 0, h = flat ? 3 : 4, w = BIG + (flat ? 4 : 0);
    const x = Math.round(c.x - w / 2); let y = Math.round(c.y) - 5 * h - 4 * gap;
    if (gap) { g.fillStyle = '#ff8a1f'; g.fillRect(x + 2, y + 2, w - 4, 5 * h + 4 * gap - 4); g.fillStyle = '#ffd36b'; g.fillRect(x + 6, y + 3, w - 12, 5 * h + 4 * gap - 6); }
    for (let i = 0; i < 5; i++, y += h + gap) {
      g.fillStyle = i ? '#4a170e' : '#6b2413'; g.fillRect(x, y, w, h);
      g.fillStyle = '#2b0c08'; g.fillRect(x + w - 4, y, 4, h); g.fillRect(x, y + h - 1, w, 1);
      g.fillStyle = '#8a3216'; g.fillRect(x + (i * 7 + 2) % 13, y + 1, 2, 1);
      if (i === 1) for (const e of [3, w - 9]) { g.fillStyle = '#ff7a1a'; g.fillRect(x + e, y, 5, h - 1); g.fillStyle = '#ffe07a'; g.fillRect(x + e + (c.vx < 0 ? 0 : 3), y, 2, h - 1); }
      if (i === 3) { g.fillStyle = '#ff7a1a'; g.fillRect(x + 5, y + 1, w - 12, 1); }
    }
  };
  const burst = (x, y, n, power, colour) => {
    for (let i = 0; i < n; i++) {
      const a = Math.PI * 2 * i / n + rnd(-.12, .12), v = power * rnd(.35, 1);
      bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - power * .35, s: Math.random() < .5 ? 3 : 2, t: 0, end: rnd(.6, 1.25), c: colour(i / n) });
    }
  };
  const rainbow = k => `hsl(${Math.round(k * 12) * 30} 100% ${Math.random() < .3 ? 72 : 56}%)`, lava = () => Math.random() < .5 ? '#ff8a1f' : '#cf5614';
  // the two cubes: one starts in the left half, one in the right half, on a spot that no card covers if there is one
  const spawn = side => {
    let x = side ? W - 24 : 24;
    for (let i = 0; i < 12; i++) { const t = (side + Math.random()) * W / 2; if (free(t, floor - 10)) { x = t; break; } }
    cubes.push({ side, x, y: -4, vx: 0, vy: 0, air: true, wait: 0, squash: 0 }); // it falls in from above
  };
  const die = c => {
    cubes.splice(cubes.indexOf(c), 1); burst(c.x, c.y - 10, 60, 125, rainbow); burst(c.x, c.y - 10, 30, 60, rainbow);
    setTimeout(spawn, 10000, c.side);
  };
  const at = e => { const x = e.clientX / S, y = e.clientY / S; return cubes.find(c => Math.abs(c.x - x) < 14 && y > c.y - 31 && y < c.y + 5); };
  document.addEventListener('click', e => { const c = at(e); if (c && bare(e.target)) die(c); });
  addEventListener('pointermove', e => { const on = at(e) && bare(e.target) ? 'pointer' : ''; if (document.body.style.cursor !== on) document.body.style.cursor = on; }, { passive: true });
  setTimeout(spawn, 400, 0); setTimeout(spawn, 1100, 1);

  const tick = now => {
    requestAnimationFrame(tick);
    if (document.hidden || now - last < 30) return; // about 30 pictures a second, enough for pixel art
    const dt = Math.min(.05, (now - last) / 1000); last = now; g.clearRect(0, 0, W, H);
    for (let i = 0; i < sparks.length; i++) {
      const p = sparks[i]; p.y -= p.v * dt; p.w += dt; p.life -= dt * .09;
      if (p.y < 0 || p.life <= 0) { sparks[i] = spark(false); continue; }
      g.fillStyle = p.life > .55 ? '#ffb04a' : p.life > .25 ? '#e0651a' : '#7a2b0a'; g.fillRect(Math.round(p.x + Math.sin(p.w * 2) * 3), Math.round(p.y), 1, 1);
    }
    for (const c of cubes) {
      if (c.air) {
        c.vy += 300 * dt; c.y += c.vy * dt; c.x += c.vx * dt;
        if (c.x < 11 || c.x > W - 11) { c.x = Math.max(11, Math.min(W - 11, c.x)); c.vx *= -1; }
        if (c.y >= floor && c.vy > 0) { c.y = floor; c.air = false; c.squash = .12; c.wait = rnd(.18, .7); for (const d of [-1, 1]) bits.push({ x: c.x + d * 9, y: floor - 1, vx: d * rnd(14, 34), vy: -rnd(20, 48), s: 1, t: 0, end: .5, c: lava() }); }
      } else { c.squash -= dt; c.wait -= dt; if (c.wait <= 0) jump(c); }
      drawCube(c);
    }
    bits = bits.filter(b => (b.t += dt) < b.end);
    for (const b of bits) {
      b.vy += 170 * dt; b.x += b.vx * dt; b.y += b.vy * dt; if (b.y > floor && b.vy > 0) { b.y = floor; b.vy *= -.4; b.vx *= .6; }
      const s = b.t > b.end * .7 ? Math.max(1, b.s - 1) : b.s; g.fillStyle = b.c; g.fillRect(Math.round(b.x), Math.round(b.y), s, s);
    }
  };
  requestAnimationFrame(tick);
})();
