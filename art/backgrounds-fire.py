# Draws the pictures for the fiery page backgrounds (fire, magma, volcano, forest, swords) as small pixel art, the same
# way as backgrounds.py: own drawings, one pixel here is one art pixel.      py -3.12 art/backgrounds-fire.py assets/bg
import os, sys
import numpy as np
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def rgb(h): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
def save(a, name):
    p = os.path.join(OUT, name + '.webp'); im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    im.save(p, lossless=True, quality=100, method=6); print(name, im.size, os.path.getsize(p), 'bytes')
def noise(u, v, cu, cv, seed):
    """smooth noise 0..1 that repeats every 1 in u and in v"""
    g = np.random.default_rng(seed).random((cv, cu)); x, y = (u % 1) * cu, (v % 1) * cv
    i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a, b = a*a*(3-2*a), b*b*(3-2*b)
    f = lambda q, w: g[w % cv, q % cu]
    return (f(i, j)*(1-a) + f(i+1, j)*a)*(1-b) + (f(i, j+1)*(1-a) + f(i+1, j+1)*a)*b
# fire colours from the edge of a flame to its heart; dark enough to read text on
PAL = [rgb(c) for c in ('#30110a', '#581b0a', '#93330d', '#cf5614', '#f58a2a', '#ffc46a')]
STEPS = (.20, .30, .41, .53, .67, .82)
def paint(heat, pal=PAL, steps=STEPS):
    out = np.zeros(heat.shape + (4,), int)
    for c, s in zip(pal, steps): out[heat > s] = c
    return out
def flames(W, H, F, tall, seed, cells, reach=None, pal=PAL, steps=STEPS):
    """F frames of fire below each other, each W x H; repeats sideways, and the last frame leads into the first"""
    x, y = np.meshgrid(np.arange(W), np.arange(H)); u = (x + .5) / W; h = (H - 1 - y) / tall; sheets = []
    for f in range(F):
        t = f / F; w = u + .012 * np.sin(2*np.pi*(y / 34 + t)) * (h > .08)
        top = .42 + .58 * noise(u + .02*np.sin(2*np.pi*t), t * np.ones_like(u), cells, 3, seed)
        if reach is not None: top = top * reach
        n = .62 * noise(w, y / 64 + t, cells * 2, 4, seed + 1) + .38 * noise(w, y / 64 + 2 * t, cells * 5, 8, seed + 2)
        sheets.append(paint(np.clip(1 - h / np.maximum(top, .01), 0, 1) ** .85 * (.30 + 1.25 * n), pal, steps))
    return np.concatenate(sheets)
def dim(a, k):
    a = a.copy(); a[..., :3] = (a[..., :3] * k).astype(int); return a

# -------------------------------------------------------------------------------------------- fire: a wall of flames
def fire():
    save(flames(320, 72, 12, 70, 3, 9, pal=[rgb(c) for c in ('#1e0f0b', '#2c120b', '#40180c', '#571f0d', '#6e2a10', '#8a3812')]), 'fire-back')
    save(flames(288, 72, 12, 56, 8, 21, steps=(.26, .36, .49, .64, .80, .96)), 'fire-front')

# -------------------------------------------------------------------------------------------- magma: cracked ground
def magma():
    N = 224; r = np.random.default_rng(5); k = 7; q = N / k
    pts = np.array([((i + .5 + r.uniform(-.38, .38)) * q, (j + .5 + r.uniform(-.38, .38)) * q) for j in range(k) for i in range(k)])
    x, y = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5); u, v = x / N, y / N
    x = x + 7 * (noise(u, v, 14, 14, 1) - .5) + 3 * (noise(u, v, 40, 40, 2) - .5); y = y + 7 * (noise(u, v, 14, 14, 3) - .5) + 3 * (noise(u, v, 40, 40, 4) - .5)
    d = np.stack([np.hypot(np.minimum(abs(x - px) % N, N - abs(x - px) % N), np.minimum(abs(y - py) % N, N - abs(y - py) % N)) for px, py in pts])
    o = np.argsort(d, 0); s = np.sort(d, 0); gap = s[1] - s[0]; plate = o[0]
    tone = r.integers(0, 4, len(pts))[plate]; grain = r.random((N, N))
    base = np.zeros((N, N, 4), int); cols = [rgb(c) for c in ('#1a1514', '#1d1715', '#17120f', '#1f1815')]
    for i, c in enumerate(cols): base[tone == i] = c
    base[(grain > .93)] = rgb('#241b17'); base[(grain < .06)] = rgb('#120e0d')
    base[gap < 9] = rgb('#241410'); base[gap < 5.5] = rgb('#3a160c'); base[gap < 3.2] = rgb('#5e210c'); base[gap < 1.5] = rgb('#8a350f')
    save(base, 'magma')
    heat = noise(u, v, 5, 5, 9)
    for n, m in ((1, heat), (2, 1 - heat)):
        lit = np.zeros((N, N, 4), int); on = m > .50; hot = m > .62
        lit[on & (gap < 5.5)] = rgb('#6a260d'); lit[on & (gap < 3.2)] = rgb('#c2500f'); lit[on & (gap < 1.5)] = rgb('#f58a2a'); lit[hot & (gap < .9)] = rgb('#ffcf7d')
        save(lit, f'magma-lit-{n}')

# -------------------------------------------------------------------------------------------- volcano
def volcano():
    W, H, cx, top = 230, 120, 62, 34; r = np.random.default_rng(17)
    img = np.zeros((H, W, 4), int); lit = np.zeros((H, W, 4), int)
    jag = np.cumsum(r.choice([-1, 0, 0, 1], (2, H)), 1); jag = np.clip(jag, -2, 2)
    L = lambda y: cx - 11 - ((y - top) / (H - top)) ** 1.35 * 118 + jag[0][y]
    R = lambda y: cx + 11 + ((y - top) / (H - top)) ** 1.35 * 146 + jag[1][y]
    for y in range(top, H):
        a, b = L(y), R(y)
        for x in range(W):
            if a <= x <= b:
                e = min(x - a, b - x); g = r.random()
                img[y, x] = rgb('#6b2c11') if e < 1 else rgb('#2f1a13') if e < 2 else rgb('#1d1412') if g > .93 else rgb('#0f0b0a') if g < .07 else rgb('#15100e')
    for x in range(cx - 11, cx + 12):                      # the crater
        dy = 3 - int(((x - cx) / 11) ** 2 * 3)
        for y in range(top, top + dy + 1): img[y, x] = rgb('#a8480f') if y == top + dy else rgb('#4a1c0a'); lit[y, x] = rgb('#ffb04a') if y == top + dy else rgb('#d9671a')
    def stream(x, y, drift, wide, end):                    # lava running down
        while y < min(end, H):
            w = wide * (.7 + .5 * (y - top) / (H - top))
            for i in range(-int(w), int(w) + 1):
                xi = int(round(x)) + i
                if 0 <= xi < W and L(y) + 1 < xi < R(y) - 1:
                    img[y, xi] = rgb('#5e210c') if abs(i) >= w - .6 else rgb('#93330d')
                    lit[y, xi] = rgb('#a8420f') if abs(i) >= w - .6 else rgb('#ffb04a') if r.random() > .72 else rgb('#f07a1e')
            x += drift * (.4 + (y - top) / 60) + r.choice([-1, -.5, 0, .5, 1]) * .8; y += 1
    for a in ((cx - 5, top + 3, -.55, 1.6, H), (cx + 2, top + 3, .12, 2.2, H), (cx + 8, top + 2, .95, 1.4, H), (cx - 14, top + 30, -.95, 1.1, H), (cx + 22, top + 34, .35, 1.0, H - 8)): stream(*a)
    
    for a, n in ((img, 'volcano'), (lit, 'volcano-lit')): save(a, n + '-left'); save(a[:, ::-1], n + '-right')
    F, w, h = 12, 96, 72; r = np.random.default_rng(4); sheet = np.zeros((F * h, w, 4), int)     # the eruption, 12 frames
    P = [(r.uniform(-1, 1), r.uniform(.55, 1), r.random(), r.integers(1, 3)) for _ in range(90)]
    for f in range(F):
        for vx, vy, ph, size in P:
            t = (f / F + ph) % 1; x = w / 2 + vx * 40 * t * (1.2 - .3 * vy); y = h - 2 - (vy * 62 * 4 * t * (1 - t) if t < .5 else vy * 62 - (vy * 62 + 8) * (2 * t - 1) ** 2)
            c = rgb('#ffcf7d') if t < .22 else rgb('#f58a2a') if t < .5 else rgb('#cf5614') if t < .75 else rgb('#7a2b0a')
            for i in range(size):
                for j in range(size):
                    X, Y = int(x) + i, int(y) + j
                    if 0 <= X < w and 0 <= Y < h: sheet[f * h + Y, X] = c
        for y in range(26):                                # the column of fire in the middle
            half = 6.5 * (1 - y / 26) ** .6 + 1.2 * np.sin(2 * np.pi * (y / 13 + f / F))
            for x in range(int(w / 2 - half), int(w / 2 + half) + 1):
                e = half - abs(x - w / 2); sheet[f * h + h - 1 - y, x] = rgb('#ffcf7d') if e > 3.6 else rgb('#f58a2a') if e > 1.8 else rgb('#cf5614')
    save(sheet, 'volcano-burst')

# -------------------------------------------------------------------------------------------- forest: burning trees
def tree(a, x, base, tall, r, fill, rim, bare):
    H, W = a.shape[:2]
    def p(X, Y, c):
        if 0 <= Y < H: a[int(Y), int(X) % W] = c
    th = max(1, tall // 34)
    for j in range(tall):
        k = th if j < tall * .6 else max(0, th - 1)
        for i in range(-k, k + 1): p(x + i, base - j, rim if i == k and j % 5 else fill)
    if bare:                                               # burnt: only branches
        for j in range(int(tall * .3), tall - 3, 5):
            s = 1 if r.random() < .5 else -1; ln = int((tall - j) * .34) + 2
            for i in range(ln): p(x + s * (i + th), base - j - i * .7, fill); p(x + s * (i + th), base - j - i * .7 - 1, rim if i % 3 == 0 else fill)
        return
    y0 = int(tall * .20)                                   # fir tree: rows of branches with a jagged lower edge
    for j in range(y0, tall + 1):
        t = (j - y0) / (tall - y0); row = (j - y0) % 9; half = (1 - t) * tall * .145 * (1.12 - row * .055) + .6
        for i in range(-int(half), int(half) + 1):
            if abs(i) > half - 1.5 and r.random() < .35: continue
            p(x + i, base - j, rim if (i > half - 1.6 and r.random() < .6) else fill)
def forest():
    r = np.random.default_rng(23)
    far = np.zeros((92, 320, 4), int); x = 0
    while x < 316: tree(far, x, 91, int(r.integers(44, 86)), r, rgb('#2a1610'), rgb('#5a2410'), r.random() < .15); x += int(r.integers(9, 19))
    save(far, 'forest-far')
    save(flames(288, 118, 12, 108, 31, 15, steps=(.24, .33, .45, .60, .76, .95)), 'forest-fire')
    near = np.zeros((118, 400, 4), int)
    for x, t, b in ((4, 96, 1), (30, 114, 0), (62, 78, 1), (84, 56, 0), (118, 90, 0), (152, 58, 1), (188, 46, 0), (226, 54, 0), (258, 80, 1), (290, 96, 0), (318, 52, 0), (340, 84, 1), (368, 116, 0)): tree(near, x, 117, t, r, rgb('#0d0a09'), rgb('#4a1f10'), b)
    g = 5 + np.round(2.2 * noise(np.arange(400) / 400, np.zeros(400), 18, 1, 6) * 2)
    for x in range(400):
        for j in range(int(g[x])): near[117 - j, x] = rgb('#5a2410') if j == g[x] - 1 else rgb('#0d0a09')
    save(near, 'forest-near')

# -------------------------------------------------------------------------------------------- swords: like the one in the logo
def swords():
    W, H = 64, 124; a = np.zeros((H, W, 4), int); lit = np.zeros((H, W, 4), int); cx = 32
    def p(x, y, c, both=True):
        if 0 <= x < W and 0 <= y < H:
            a[y, x] = rgb(c)
            if both and x != 2 * cx - x: a[y, 2 * cx - x] = rgb(c)
    dk, md, lt, hi = '#120e10', '#2a2126', '#4b3b42', '#7d6168'
    for j in range(8):                                     # pommel with a red stone
        half = (2, 4, 5, 5, 5, 5, 4, 2)[j]
        for i in range(half + 1): p(cx + i, 8 + j, dk if i == half or j in (0, 7) else lt if j < 3 else md)
    for j in range(2, 6):
        for i in range(3 - abs(j - 3)): p(cx + i, 8 + j, '#b3261a'); lit[8 + j, cx + i] = lit[8 + j, cx - i] = rgb('#ff5a36')
    for j in range(18):                                    # grip
        for i in range(4): p(cx + i, 16 + j, dk if i == 3 else '#4a1a14' if (i + j) % 4 < 2 else '#2c1210')
    for i in range(23):                                    # guard, its ends bend down
        y = 34 + max(0, i - 13) // 2; t = 7 if i < 6 else 6 if i < 14 else 5 if i < 20 else 3
        for j in range(t): p(cx + i, y + j, dk if j in (0, t - 1) or i == 22 else hi if j == 1 else lt if j == 2 else md)
    for j in range(5):
        for i in range(4 - abs(j - 2)): p(cx + i, 35 + j, '#b3261a'); lit[35 + j, cx + i] = lit[35 + j, cx - i] = rgb('#ff7a3c')
    for y in range(41, H):                                 # blade with a glowing groove
        half = 9 if y < 100 else 9 - (y - 100) * .28; half = int(round(half + (1 if 44 < y < 50 else 0)))
        for i in range(half + 1): p(cx + i, y, dk if i == half else hi if i == half - 1 else lt if i > 4 else md if i > 2 else '#6b1c10')
        for i in range(half - 3, half): a[y, cx + i] = rgb(md if i < half - 1 else '#a8480f')      # the right side is in the light of the fire
        v = (y * 7 + (y // 5) * 3) % 11
        for i in range(3): c = '#ffcf7d' if i == 0 and v > 2 else '#f58a2a' if i < 2 else '#c2440f'; lit[y, cx + i] = lit[y, cx - i] = rgb(c)
    for (x, y) in ((25, 58), (26, 59), (26, 60), (38, 72), (37, 73), (38, 74), (26, 88), (25, 89)): a[y, x] = rgb(dk)     # notches
    a[lit[..., 3] > 0] = lit[lit[..., 3] > 0]; save(a, 'sword')
    # the fire around it: high at the blade, low at the sides
    WF, HF = 128, 124; x = np.arange(WF); reach = np.clip(1.12 - (abs(x - 64) / 40) ** 1.7, 0, 1.1) + .34 * np.clip(1.25 - (abs(x - 64) / 58) ** 4, 0, 1) * (abs(x - 64) > 18)
    save(flames(WF, HF, 12, 104, 44, 7, reach=np.clip(reach, 0, 1.05)[None, :]), 'sword-fire')
    g = np.zeros((18, 256, 4), int); r = np.random.default_rng(3); lv = 5 + np.round(7 * noise(np.arange(256) / 256, np.zeros(256), 20, 1, 12))
    for x in range(256):
        for j in range(int(lv[x])): g[17 - j, x] = rgb('#6b2c11') if j == lv[x] - 1 else rgb('#2f1a13') if j == lv[x] - 2 else rgb('#1b1411') if r.random() > .9 else rgb('#110d0c')
    save(g, 'sword-ground')

fire(); magma(); volcano(); forest(); swords()
