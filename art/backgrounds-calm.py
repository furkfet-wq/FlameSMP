# Draws the quiet page backgrounds (emblem, icons, map, dots, tiles) as small repeating SVG pictures, each one twice: the
# dark pattern and the same pattern lit, which hover.js shows around the mouse.      py -3.12 art/backgrounds-calm.py assets/bg
# The line icons come from Lucide (ISC licence), everything else is drawn here.
import os, sys
import numpy as np
OUT = sys.argv[1]
def save(name, w, h, body, attr=''):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {attr}>{body}</svg>\n'
    with open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8', newline='\n') as f: f.write(s)
    print(name, (w, h), len(s), 'bytes')

# emblem: the shield with the sword, in staggered rows
def crest(x, y, fill, edge, blade):
    return (f'<g transform="translate({x} {y})"><path d="M0-34 27-25V3C27 19 15 29 0 36-15 29-27 19-27 3V-25z" fill="{fill}" stroke="{edge}" stroke-width="1.6"/>'
            f'<path d="M-3.5-13h7V13L0 20l-3.500-7zM-12-17h24v4.500h-24zM-2.300-26h4.600v9h-4.600z" fill="{blade}"/></g>')
for n, c in (('emblem', ('#1a1918', '#23201f', '#282422')), ('emblem-lit', ('#241812', '#ff8a3c', '#ffb57a'))):
    save(n, 240, 240, crest(60, 60, *c) + crest(180, 180, *c))

# icons: things from the game as thin lines
IC = {
 'sword': '<path d="M14.500 17.500 3 6V3h3l11.500 11.500M13 19l6-6M16 16l4 4M19 21l2-2"/>',
 'pick': '<path d="M14.531 12.469 6.619 20.380a1 1 0 1 1-3-3l7.912-7.912M15.686 4.314A12.500 12.500 0 0 0 5.461 2.958 1 1 0 0 0 5.580 4.710a22 22 0 0 1 6.318 3.393M17.700 3.700a1 1 0 0 0-1.400 0l-4.600 4.600a1 1 0 0 0 0 1.400l2.600 2.600a1 1 0 0 0 1.400 0l4.600-4.600a1 1 0 0 0 0-1.400zM19.686 8.314a12.501 12.501 0 0 1 1.356 10.225 1 1 0 0 1-1.751-.119 22 22 0 0 0-3.393-6.319"/>',
 'key': '<path d="m15.500 7.500 2.300 2.300a1 1 0 0 0 1.400 0l2.100-2.100a1 1 0 0 0 0-1.400L19 4M21 2l-9.600 9.600"/><circle cx="7.500" cy="15.500" r="5.500"/>',
 'gem': '<path d="M6 3h12l4 6-10 13L2 9zM11 3 8 9l4 13 4-13-3-6M2 9h20"/>',
 'shield': '<path d="M20 13c0 5-3.500 7.500-7.660 8.950a1 1 0 0 1-.670-.010C7.500 20.500 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.500-1.200 6.240-2.720a1.170 1.170 0 0 1 1.520 0C14.510 3.810 17 5 19 5a1 1 0 0 1 1 1z"/>',
 'box': '<path d="M21 8a2 2 0 0 0-1-1.730l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.730l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16zM3.300 7 12 12l8.700-5M12 22V12"/>',
 'crown': '<path d="M11.562 3.266a.5.5 0 0 1 .876 0L15.390 8.870a1 1 0 0 0 1.516.294L21.183 5.500a.5.5 0 0 1 .798.519l-2.834 10.246a1 1 0 0 1-.956.734H5.810a1 1 0 0 1-.957-.734L2.020 6.020a.5.5 0 0 1 .798-.519l4.276 3.664a1 1 0 0 0 1.516-.294zM5 21h14"/>',
 'heart': '<path d="M19 14c1.490-1.460 3-3.210 3-5.500A5.500 5.500 0 0 0 16.500 3c-1.760 0-3 .5-4.500 2-1.500-1.500-2.740-2-4.500-2A5.500 5.500 0 0 0 2 8.500c0 2.300 1.500 4.050 3 5.500l7 7z"/>'}
order = ['sword', 'gem', 'shield', 'key', 'box', 'pick', 'heart', 'crown']
for n, c, w in (('icons', '#292625', 1.5), ('icons-lit', '#ff9a52', 1.7)):
    b = ''
    for i, k in enumerate(order):
        x, y = (i % 2) * 180 + (90 if (i // 2) % 2 else 0) + 45, (i // 2) * 90 + 45
        b += f'<g transform="translate({x} {y}) rotate({(-14, 10, -8, 12)[i % 4]}) scale(1.550) translate(-12 -12)">{IC[k]}</g>'
    save(n, 360, 360, b, f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"')

# map: height lines, like on a map of the world
def field(N, seed):
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N + 1, 0:N + 1] / N; f = np.zeros_like(x)
    for kx in range(-3, 4):
        for ky in range(-3, 4):
            k = np.hypot(kx, ky)
            if 0 < k <= 3.200: f += r.normal() / k ** 1.500 * np.cos(2 * np.pi * (kx * x + ky * y) + r.uniform(0, 6.283))
    return f
def lines(f, lv):
    """marching squares, joined to long lines"""
    N = f.shape[0] - 1; seg = {}
    def pt(a, b):
        (i, j), (k, l) = a, b; t = (lv - f[j, i]) / (f[l, k] - f[j, i]); return (round(i + (k - i) * t, 3), round(j + (l - j) * t, 3))
    for j in range(N):
        for i in range(N):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; p = [pt(c[q], c[(q + 1) % 4]) for q in range(4) if (f[c[q][1], c[q][0]] > lv) != (f[c[(q + 1) % 4][1], c[(q + 1) % 4][0]] > lv)]
            for a, b in zip(p[::2], p[1::2]): seg.setdefault(a, []).append(b); seg.setdefault(b, []).append(a)
    out = []
    def walk(s):
        l = [s]
        while seg.get(l[-1]):
            n = seg[l[-1]].pop(); seg[n].remove(l[-1]); l.append(n)
        return l
    for s in [k for k, v in seg.items() if len(v) == 1] + list(seg):
        while seg.get(s): out.append(walk(s))
    return out
N, T = 64, 720; f = field(N, 12); d = {0: '', 1: ''}
for q, lv in enumerate(np.linspace(f.min(), f.max(), 15)[1:-1]):
    for l in lines(f, lv): d[q % 4 == 0] += 'M' + 'L'.join(f'{x * T / N:.1f} {y * T / N:.1f}' for x, y in l)
for n, a, b in (('map', '#1f1d1c', '#2a2624'), ('map-lit', '#b8602c', '#ff9a52')):
    save(n, T, T, f'<path d="{d[0]}" stroke="{a}" stroke-width="1.2"/><path d="{d[1]}" stroke="{b}" stroke-width="1.7"/>', 'fill="none" stroke-linejoin="round"')

# dots: a fine, even grid
save('dots', 30, 30, '<circle cx="15" cy="15" r="1.400" fill="#2b2827"/>'); save('dots-lit', 30, 30, '<circle cx="15" cy="15" r="2.600" fill="#ff9a52"/>')

# tiles: big calm plates, a few of them a little lighter
r = np.random.default_rng(8)
for n, lit in (('tiles', 0), ('tiles-lit', 1)):
    b = ''; r = np.random.default_rng(8)
    for j in range(5):
        for i in range(5):
            c = ('#171616', '#181717', '#1b1a19')[r.integers(0, 3)]
            b += f'<rect x="{i * 104 + 4.5}" y="{j * 104 + 4.5}" width="95" height="95" rx="16" fill="{"#231913" if lit else c}" stroke="{"#e07a38" if lit else "#201e1d"}"/>'
    save(n, 520, 520, b)
