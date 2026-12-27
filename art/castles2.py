# Draws castle11 to castle20: castles like the others (art/castles.py), but every one in a style of its own: another
# kind of building, other colours, another sky.      py -3.12 -X utf8 art/castles2.py assets/bg
import math, os, random, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import backgrounds as B, castles as C
from backgrounds import D, F, RIM, RIM2, ROOF, ROOF2, new, put, rect, rgb
from castles import CLEAR, STONE, Side
H = 150; W = 176

# ---------------------------------------------------------------- colours: what the usual ones turn into
KEYS = dict(stone=F, dark=D, spot=STONE, rim=RIM, rim2=RIM2, roof=ROOF, roof2=ROOF2, w1=rgb('#ffcf7d'), w2=rgb('#f58a2a'), w3=rgb('#7a3110'), g1=rgb('#e8792a'), g2=rgb('#b9541a'), g3=rgb('#5a2109'), g4=rgb('#4a1c0a'))
def paint(im, look):
    m = {KEYS[k]: rgb(v) for k, v in look.items()}; im = im.copy(); p = im.load()
    for x in range(im.width):
        for y in range(im.height):
            if p[x, y][3] and p[x, y] in m: p[x, y] = m[p[x, y]]
    return im
def snow(im, a, b, r):                             # lies on everything that faces up
    p = im.copy().load()
    for x in range(im.width):
        for y in range(im.height):
            if p[x, y][3] and (y == 0 or not p[x, y - 1][3]):
                put(im, x, y, a)
                if r.random() < .55 and y + 1 < im.height and p[x, y + 1][3]: put(im, x, y + 1, b)
def finish(s, name, right, look, ground=True, after=None):
    if ground: s.ground()
    s.im.alpha_composite(s.li[1]); a, b = paint(s.im, look), paint(s.li[0], look)
    if after: a, b = after(a, b)
    if right: a, b = (q.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for q in (a, b))
    B.save(a, name); B.save(b, name + '-lit'); return s.flags

# ---------------------------------------------------------------- new places
def tiers(s, m, base, widths, hh=13, r=6):         # a tower of many roofs, the corners turn up
    y = H - base
    for n, w in enumerate(widths):
        s.shape({(x, yy) for x in range(m - w // 2, m + w // 2 + 1) for yy in range(y - hh, y)})
        for x in range(m - w // 2 + 4, m + w // 2 - 3, 8): s.win(x, y - hh + 4, 1 if (x + n) % 3 else 0, 5)
        y -= hh; px = set()
        for j in range(r):
            half = w / 2 + 7 - j * 1.7
            for x in range(round(m - half), round(m + half) + 1): px.add((x, y - j))
        for q in (-1, 1): px |= {(m + q * (w // 2 + 8), y - 1), (m + q * (w // 2 + 8), y - 2), (m + q * (w // 2 + 9), y - 3)}
        s.shape(px, False, ROOF); y -= r - 1
    s.shape({(m, y - k) for k in range(9)} | {(m + i, y - k) for i in (-1, 1) for k in (3, 6)}, False)
def blossom(s, u, h, base=0):
    y = H - base; s.shape(s.line(u, y, u + 3, y - h, 3) | s.line(u + 2, y - h // 2, u + 13, y - h), False, D); px = set()
    for a, b, q in ((3, h + 4, 10), (13, h + 1, 8), (-6, h - 2, 8), (6, h + 11, 7)):
        px |= {(u + a + i, y - b + j) for i in range(-q, q + 1) for j in range(-q, q + 1) if i * i + j * j * 1.7 < q * q + s.r.randint(-9, 3)}
    s.shape(px, False, ROOF2)
def japan(s): s.hill([(0, 18), (30, 24), (112, 22), (130, 6), (140, 0)], 3); s.shape({(x, H - 20 - j) for j in range(16) for x in range(round(22 + j * .6), round(116 - j * .6))}); tiers(s, 68, 36, (62, 50, 38, 26)); s.house(4, 20, 12, 10, 18, [(8, 4)]); blossom(s, 138, 26)
def torii(s):
    blossom(s, 12, 40); tiers(s, 58, 4, (26, 21, 16, 12, 9), 12, 5); blossom(s, 86, 22)
    for x in (112, 144): s.shape({(x + i, H - 5 - j) for i in range(4) for j in range(48)}, False, ROOF)
    s.shape({(x, H - 44 - j) for x in range(110, 150) for j in range(3)}, False, ROOF); s.shape({(x, H - 53 - j - (abs(x - 130) > 22) - (abs(x - 130) > 25)) for x in range(103, 158) for j in range(5)}, False, ROOF); s.shape({(x, H - 50 - j) for x in (129, 130, 131) for j in range(4)}, False)
def onion(s, m, y, rr):                            # the round roof with a point
    px = set(); h = int(rr * 2.5)
    for j in range(h):
        t = j / h; half = rr * (.82 + .33 * math.sin(math.pi * t / .6)) if t < .3 else rr * 1.15 * (1 - ((t - .3) / .7)) ** 1.25
        for i in range(round(-half), round(half) + 1): px.add((m + i, y - 1 - j))
    s.shape(px | {(m, y - h - k) for k in range(6)}, False, ROOF)
def palace(s):
    for u, h in ((10, 86), (118, 74)): s.tower(u, 9, h, 'plain', [(3, 14), (3, 40, 0)]); s.shape({(u - 2 + i, H - h + 24 + j) for i in range(13) for j in range(2)}); onion(s, u + 4, H - h, 6)
    s.wall(18, 102, 34); s.tower(30, 22, 48, 'plain', [(6, 10, 1, 7), (14, 10, 1, 7)]); onion(s, 40, H - 48, 11); s.tower(86, 22, 46, 'plain', [(6, 10, 1, 7), (14, 10, 0, 7)]); onion(s, 96, H - 46, 11)
    s.tower(52, 34, 60, 'plain', [(6, 12, 1, 8), (26, 12, 1, 8), (6, 34, 0, 8), (26, 34, 1, 8)]); onion(s, 68, H - 60, 18); s.gate(60, 17, 30)
def pyramids(s):
    for m, h, k in ((44, 84, 0), (104, 52, 1)):
        s.shape({(x, H - 1 - j) for j in range(h) for x in range(round(m - (h - j) * .82), round(m + (h - j) * .82) + 1)}, True)
        for j in range(8, h - 4, 7): rect(s.im, round(m - (h - j) * .82) + 1, H - 1 - j, round((h - j) * 1.64) - 2, 1, RIM2)
    s.gate(38, 13, 18); s.win(43, H - 62)
    for u, h in ((140, 30), (154, 22)): s.shape(s.line(u, H - 4, u + 2, H - h, 2) | {p for a in (-9, -5, 5, 10) for p in s.line(u + 2, H - h, u + 2 + a, H - h + abs(a) // 2 - 3, 2)}, False, ROOF2)
def crystal(s, u, w, h, base=0, lean=.5):          # a pointed block of ice
    tip = int(w * 1.7); s.shape({(u + i, y) for i in range(w) for y in range(H - base - h + round(abs(i - w * lean) / (w * max(lean, 1 - lean)) * tip), H - base)}, False)
    for y in range(H - base - h + tip // 2, H - base, 1): put(s.im, u + int(w * lean), y, RIM2) if y % 5 else None
def ice(s):
    for q in ((4, 13, 58), (18, 15, 80), (96, 15, 70), (110, 12, 50), (122, 10, 30)): crystal(s, *q)
    s.wall(30, 74, 38); crystal(s, 36, 15, 96); crystal(s, 80, 15, 88, 0, .4); crystal(s, 52, 28, 124); s.win(64, H - 80, 1, 8); s.win(68, H - 80, 1, 8); s.win(42, H - 60, 1, 6); s.win(86, H - 58, 1, 6); s.win(24, H - 44, 1, 5); s.win(102, H - 40, 1, 5); s.gate(57, 18, 26)
def frozen(s): s.hill([(0, 24), (40, 30), (90, 16), (130, 8), (150, 0)], 6); s.tower(10, 18, 58, 'flat', [(8, 12), (8, 30, 0)], 24); s.wall(26, 34, 26, 24); s.tower(44, 20, 74, 'roof', [(5, 12), (13, 12), (9, 34)], 22, 30); s.house(74, 30, 17, 16, 14, [(6, 6), (20, 6)], 21); s.tree(118, 34, 6); s.tree(134, 26, 4); s.tree(152, 18)
def vampire(s):                                    # thin crooked towers on a peak, bats
    s.hill([(0, 26), (30, 36), (64, 60), (92, 46), (120, 14), (150, 0)], 8); s.wall(20, 80, 22, 40)
    s.tower(14, 11, 50, 'roof', [(5, 10)], 32, 24); s.tower(34, 13, 58, 'roof', [(5, 12), (5, 32, 0)], 40, 28); s.tower(56, 15, 62, 'roof', [(6, 12), (6, 30), (6, 46, 0)], 54, 32); s.tower(52, 7, 26, 'roof', [(2, 8)], 84, 14); s.tower(82, 12, 44, 'roof', [(5, 10), (5, 26, 0)], 44, 26); s.arches(94, 40, 28, 14, 5, 10)
def crypt(s): s.tree(20, 58, 0, True); s.tower(46, 20, 78, 'broken', [(8, 28), (8, 48, 0)], 0, 14); s.house(64, 34, 34, 26, 0, [(7, 12, 1, 8), (24, 12, 1, 8)]); s.gate(73, 15, 18); s.tree(116, 40, 0, True); s.shape({(x + i, H - 4 - j) for x, h in ((130, 14), (144, 10), (157, 12)) for i in range(7) for j in range(h) if not (j == h - 1 and i in (0, 6))}, False)
def rock_below(s, a, b, top, depth):               # the underside of an island
    r = random.Random(depth); m = (a + b) / 2; half = (b - a) / 2; px = set(); n = 0
    for x in range(a, b + 1):
        n = max(-5, min(5, n + r.choice([-2, -1, 0, 1, 2]))); d = depth * (1 - abs((x - m) / half) ** 1.6) + n * (1 - abs((x - m) / half))
        for j in range(max(2, round(d))): px.add((x, H - top + j))
    s.shape(px, False, D)
    for _ in range(26):
        x, y = r.choice(sorted(px))
        for k in range(r.randint(2, 6)):
            if (x + k, y - k) in px: put(s.im, x + k, y - k, RIM2)
def isle_castle(s): rock_below(s, 6, 122, 52, 46); s.wall(18, 90, 20, 52); s.tower(14, 15, 40, 'flat', [(6, 10), (6, 24, 0)], 52); s.tower(38, 16, 62, 'roof', [(7, 12), (7, 32), (7, 46, 0)], 52); s.tower(60, 20, 50, 'flag', [(5, 12), (13, 12), (9, 28)], 52); s.tower(92, 14, 36, 'roof', [(6, 10)], 52); s.gate(80, 11, 9, 46)
def isle_tower(s): rock_below(s, 14, 82, 66, 40); s.tower(34, 18, 52, 'roof', [(8, 12), (8, 32)], 66, 26); s.house(54, 20, 12, 12, 66, [(5, 4), (13, 4)]); s.tree(24, 20, 66); rock_below(s, 100, 138, 26, 20); s.house(108, 20, 12, 12, 26, [(9, 4)]); s.tree(134, 14, 26)
def nether(s):                                     # a fortress on pillars over the lava
    for u in (16, 62, 108): s.shape({(u + i, y) for i in range(16) for y in range(H - 62, H)})
    s.shape({(x, y) for x in range(0, 150) for y in range(H - 76, H - 60)} - {(x, y) for a in (32, 78) for x in range(a, a + 30) for y in range(H - 66, H - 60) if abs(x - a - 14.5) < 15 - (H - 60 - y)})
    for x in range(0, 150, 6): rect(s.im, x, H - 80, 3, 4, F); rect(s.im, x, H - 81, 3, 1, RIM2)
    s.tower(20, 34, 46, 'flat', [(8, 12), (16, 12), (24, 12), (12, 30, 0), (22, 30)], 76); s.tower(70, 14, 30, 'flat', [(6, 10)], 76)
    for x, y0 in ((52, H - 60), (130, H - 60)):
        for i in range(4):
            for y in range(y0, H): put(s.im, x + i, y, rgb('#b9541a')); put(s.li[0], x + i, y, rgb('#ffcf7d') if (y * 3 + i * 5) % 11 < 3 else rgb('#f58a2a'))
def nether_end(s): s.shape({(x, y) for x in range(0, 74) for y in range(H - 66, H - 50)}); s.tower(26, 22, 96, 'flat', [(6, 14), (14, 14), (10, 34), (10, 56, 0)]); s.shape({(8 + i, y) for i in range(12) for y in range(H - 52, H)}); s.shape({(60 + i, y) for i in range(13) for y in range(H - 52, H)}); s.tower(76, 20, 40, 'broken', [(8, 20)], 0, 12); s.hill([(96, 0), (112, 16), (130, 12), (150, 0)], 3)
def in_lava(a, b):                                 # everything stands in the lava and is mirrored in it
    out = []
    for im in (a, b):
        q = new(W, H); q.paste(im.crop((0, 24, W, H - 4)), (0, 0)); p = q.load()
        for y in range(H - 28, H):
            k = 2 * (H - 28) - y - 1; dx = round(1.6 * math.sin(y * 1.7))
            for x in range(W):
                c = p[max(0, min(W - 1, x + dx)), k]
                if c[3] and (y - (H - 28)) % 5 != 4: p[x, y] = tuple(v * 6 // 10 for v in c[:3]) + (255,)
        out.append(q)
    return out

# ---------------------------------------------------------------- skies
def moon(name, d, light, shade, seed, bite=0):
    r = random.Random(seed); im = new(d, d); c = (d - 1) / 2; holes = [(r.randrange(d), r.randrange(d), r.uniform(.05, .13) * d) for _ in range(9)]
    for x in range(d):
        for y in range(d):
            if math.hypot(x - c, y - c) > c + .2 or (bite and math.hypot(x - c + d * bite, y - c + d * .12) < c * .95): continue
            im.putpixel((x, y), shade if any(math.hypot(x - a, y - b) < q for a, b, q in holes) or (math.hypot(x - c, y - c) > c - 1.2 and x < c) else light)
    B.save(im, name)
def dots(name, w, h, n, colours, seed):
    r = random.Random(seed); im = new(w, h)
    for _ in range(n): im.putpixel((r.randrange(w), r.randrange(h)), r.choice(colours))
    B.save(im, name)

# ---------------------------------------------------------------- the list
night = dict(stone='#0f1219', dark='#0c0e14', spot='#141926', rim='#2f4a74', rim2='#1b2740', roof='#111a2c', roof2='#0d1420')
end = dict(stone='#15101c', dark='#110d17', spot='#1d1528', rim='#5c2f86', rim2='#2c1b40', roof='#21123a', roof2='#170d28', w1='#f0c8ff', w2='#b45cf0', w3='#4a2070', g1='#b45cf0', g2='#8a3cc8', g3='#3a1858', g4='#2c1244')
frost = dict(stone='#111820', dark='#0e141a', spot='#18222c', rim='#3a6484', rim2='#1f3444', roof='#16242f', roof2='#101a23')
sand = dict(stone='#1c1610', dark='#17120d', spot='#261d13', rim='#8a5f22', rim2='#3f2c16', roof='#2a1c0c', roof2='#1f150a')
black = dict(stone='#0a0808', dark='#080606', spot='#0f0b0a', rim='#4d140e', rim2='#220d0a', roof='#0c0707', roof2='#090505')
brick = dict(stone='#1d0c0c', dark='#170a0a', spot='#2a1010', rim='#8c2a14', rim2='#421510', roof='#240d0c', roof2='#1a0a0a')
lines = dict(stone='#131110', dark='#131110', spot='#131110', rim='#d9661f', rim2='#6e3416', roof='#171210', roof2='#171210')
sakura = dict(stone='#17100f', dark='#120d0d', rim='#8a2f2c', rim2='#3a1b1a', roof='#2c0f10', roof2='#3d1a24')
FIRES = ('255,96,28', '255,80,24', '255,90,31', '255,110,34')
#  name, left, right, words for them, colours, glow, extra
LIST = [
    ('castle11', japan, torii, 'a Japanese castle', 'a pagoda and a gate', sakura, '255,70,60', dict(moon=(40, '#8c6a66', '#735552', 0), at='right 5vw top 17%')),
    ('castle12', palace, pyramids, 'a desert palace', 'two pyramids', sand, '175,100,22', dict(moon=(46, '#a5621a', '#935614', 0), at='right 7vw top 22%')),
    ('castle13', ice, frozen, 'an ice castle', 'a fortress in the snow', frost, '55,110,175', dict(snow=True)),
    ('castle14', vampire, crypt, "a vampire's castle", 'a crypt', black, '210,30,20', dict(moon=(104, '#6a1a12', '#54130d', 0), at='left 2vw bottom calc(52px*var(--s))')),
    ('castle15', isle_castle, isle_tower, 'a castle on a floating island', 'two small floating islands', end, '160,80,255', dict(float=True, stars=True)),
    ('castle18', C.bridge_castle, C.observatory, 'a castle drawn in glowing lines', 'an observatory in glowing lines', lines, '255,96,28', dict(plain=True)),
    ('castle19', C.cliff, C.bridge_gate, 'a castle on a cliff in a blue night', 'a gate house in a blue night', night, '70,110,220', dict(moon=(40, '#7f93b0', '#677b98', .34), at='right 6vw top 18%', stars=True)),
    ('castle20', nether, nether_end, 'a fortress on pillars in the lava', 'its broken end', brick, '255,70,16', dict(lava=True)),
]
def edit(name, look, fire, x):
    p = os.path.join(B.OUT, name + '.css'); css = open(p, encoding='utf-8').read().replace('art/castles.py', 'art/castles2.py'); fl = look.get('rim')
    def sub(a, b, n=1):
        nonlocal css; assert css.count(a) >= n, (name, a); css = css.replace(a, b)
    for f in FIRES: sub(f'rgba({f}', f'rgba({fire}')
    for part in ('far', 'smoke'): B.save(paint_all(Image.open(os.path.join(B.OUT, f'castles-{part}.webp')).convert('RGBA'), look), f'{name}-{part}'); sub(f'castles-{part}.webp', f'{name}-{part}.webp')
    if 'castle-flags.webp' in css:
        i = Image.open(os.path.join(B.OUT, 'castle-flags.webp')).convert('RGBA'); B.save(paint(i, {}) if name not in ('castle15', 'castle19') else tint(i, look), name + '-flags'); sub('castle-flags.webp', name + '-flags.webp')
    sky = ''
    if 'moon' in x: d, a, b, bite = x['moon']; moon(name + '-moon', d, rgb(a), rgb(b), 4, bite); sky += f'url({name}-moon.webp) {x["at"]}/calc({d}px*var(--s)*var(--pc,1)) auto no-repeat,'
    if x.get('stars'): dots(name + '-stars', 230, 170, 60, [rgb('#3a4058'), rgb('#2a2e40'), rgb('#565c74')], 5); sky += f'url({name}-stars.webp) 0 0/calc(230px*var(--s)) auto,'
    if sky: sub('.pattern{inset:0;background:', '.pattern{inset:0;background:' + sky); sub('@media (max-width:999px){ .pattern,.glow{--s:2;', '@media (max-width:999px){ .pattern,.glow{--pc:0;--s:2;')
    if x.get('snow'):
        dots(name + '-snow', 170, 150, 46, [rgb('#4e6b82'), rgb('#3b566b'), rgb('#63829a')], 9); q = css.index('.pattern::before'); e = css.index('\n', q)
        css = css[:q] + f'.pattern::before{{inset:calc(-150px*var(--s)) 0 0 calc(-170px*var(--s));background:url({name}-snow.webp) 0 0/calc(170px*var(--s)) auto;animation:bgSnow 26s linear infinite}}\ncanvas.embers{{display:none}} /* no sparks in the snow */' + css[e:]
        sub('@keyframes bgSmoke{to{transform:translateX(calc(256px*var(--s)))}}', '@keyframes bgSnow{to{transform:translate(calc(170px*var(--s)),calc(150px*var(--s)))}}'); os.remove(os.path.join(B.OUT, name + '-smoke.webp'))
    if x.get('float'): sub('.glow{inset:auto 0 0;', '.glow{inset:auto 0 calc(16px*var(--s));animation:bgFloat 9s ease-in-out infinite alternate;'); css += '@keyframes bgFloat{to{transform:translateY(calc(-7px*var(--s)))}}\n'
    if look in (lines, frost, sand): css += '@media (max-width:999px){ .glow{opacity:.7} } /* here text can stand in front of it */\n'
    open(p, 'w', encoding='utf-8', newline='\n').write(css)
def paint_all(im, look):                           # far skyline and smoke: by brightness into the colours of the look
    lo, hi = rgb(look['dark']), rgb(look['rim2']); p = im.load(); v = [sum(p[x, y][:3]) for x in range(im.width) for y in range(im.height) if p[x, y][3]]; a, b = min(v), max(v)
    for x in range(im.width):
        for y in range(im.height):
            if p[x, y][3]:
                if sum(p[x, y][:3]) > 260: continue  # a far window
                t = min(1, (sum(p[x, y][:3]) - a) / max(1, min(b, 200) - a)) * (.2 if look is lines else .24 if look is sand else .42) + .10; p[x, y] = tuple(round(q + (w - q) * t) for q, w in zip(lo[:3], hi[:3])) + (255,)
    return im
def tint(im, look):
    c = rgb(look['rim']); p = im.load()
    for x in range(im.width):
        for y in range(im.height):
            if p[x, y][3]: k = p[x, y][0] / 125; p[x, y] = tuple(min(255, round(v * k)) for v in c[:3]) + (255,)
    return im

# ---------------------------------------------------------------- castle16: inside, a hall with columns up to the ceiling
def hall():
    r = random.Random(16); LOW, WD = 430, 122
    def column(im, u, w):
        for y in range(LOW - 8):
            for i in range(w): put(im, u + i, y, RIM if i == w - 1 else RIM2 if i == w - 2 and (y // 2) % 3 or i in (w // 3, 2 * w // 3) else D if i < 2 or y % 24 == 23 else F)
        for k in range(10): rect(im, u - k // 3 - 1, LOW - 18 + k, w + 2 * (k // 3) + 2, 1, RIM2 if k in (0, 4) else F); put(im, u + w + k // 3, LOW - 18 + k, RIM)
    def torch(im, li, u, y):
        rect(im, u, y, 3, 9, rgb('#3a2214')); rect(im, u - 1, y - 1, 5, 2, RIM)
        for j in range(9):
            for i in range(-(9 - j) // 3, (9 - j) // 3 + 1): put(im, u + 1 + i, y - 2 - j, rgb('#7a3110')); put(li, u + 1 + i, y - 2 - j, rgb('#ffcf7d') if abs(i) < 1 and j < 5 else rgb('#f58a2a'))
    def back(im, a, b):                            # the wall between the columns
        for y in range(LOW - 8):
            for x in range(a, b): put(im, x, y, rgb('#121010') if y % 12 == 11 or (x + (y // 12 % 2) * 9) % 18 == 0 else rgb('#151211'))
    def arch_window(im, li, u, y, w, h):
        for i in range(w):
            top = round(abs(i - (w - 1) / 2) ** 2 / (w * .34))
            for j in range(top, h):
                e = i in (0, w - 1) or j <= top + 1 or j == h - 1; bar = i == w // 2 or j % 16 == 15
                put(im, u + i, y + j, RIM2 if e else D if bar else rgb('#4a1c0a'))
                if not e and not bar: put(li, u + i, y + j, rgb('#5a2109') if j < h * .3 else rgb('#7a3110') if j < h * .66 or (i + j) % 7 == 0 else rgb('#b9541a'))
    for side in ('left', 'right'):
        im, li = new(WD, LOW), new(WD, LOW); back(im, 0, 104)
        if side == 'left':
            for y in (70, 210): arch_window(im, li, 38, y, 32, 92)
            f = LOW - 74                           # fireplace
            rect(im, 32, f, 46, 66, F); rect(im, 29, f - 4, 52, 5, F); rect(im, 29, f - 5, 52, 1, RIM2); put(im, 80, f - 4, RIM); arch_window(im, li, 38, f + 16, 34, 50)
            for x in range(40, 70):
                h = 12 + round(9 * math.sin(x * .9) + 6 * math.sin(x * 2.3))
                for j in range(max(4, h)): put(li, x, LOW - 10 - j, rgb('#ffcf7d') if j < h * .35 else rgb('#f58a2a') if j < h * .75 else rgb('#e8792a')); put(im, x, LOW - 10 - j, rgb('#7a3110'))
        else:
            for y in (60, 132, 204): arch_window(im, li, 32, y, 16, 54); arch_window(im, li, 60, y, 16, 54)
            q = LOW - 9                            # a stone knight on his block
            def box(x, y, w, h, c=F):
                rect(im, x, y, w, h, c); rect(im, x, y, w, 1, RIM2); rect(im, x + w - 1, y, 1, h, RIM)
            box(36, q - 24, 36, 24); box(40, q - 28, 28, 4); box(45, q - 62, 7, 34); box(56, q - 62, 7, 34); box(43, q - 92, 22, 32); box(37, q - 92, 6, 26); box(65, q - 92, 6, 26); box(47, q - 109, 14, 16); rect(im, 50, q - 103, 10, 2, rgb('#7a3110')); rect(li, 50, q - 103, 10, 2, rgb('#f58a2a')); box(53, q - 78, 3, 50, D); box(46, q - 74, 17, 3)
        column(im, 4, 26); column(im, 82, 19)
        for y in (LOW - 130, LOW - 290): torch(im, li, 90, y); torch(im, li, 15, y + 26)
        for x in range(WD):
            for j in range(8): put(im, x, LOW - 1 - j, RIM2 if j == 7 else D if (x + j) % 15 == 0 else F) if x < WD - j else None
        top = new(WD, 96)                          # arches at the ceiling, a banner on the thick column
        for x in range(WD):
            for a, b in ((29, 82), (100, 176)):
                m, half = (a + b) / 2, (b - a) / 2; edge = 34 - math.sqrt(max(0, half * half - (x - m) ** 2)) * 26 / half if a < x < b else 40
                if a <= x <= b or not any(q <= x <= w for q, w in ((29, 82), (100, 176))):
                    for y in range(max(0, round(edge))): put(top, x, y, RIM2 if y >= edge - 1.6 else F if (x * 7 + y * 3) % 31 else D)
        for y in range(18, 92):
            for x in range(7, 27):
                if y > 80 and abs(x - 16.5) < (y - 80) * .8: continue
                put(top, x, y, rgb('#7d2614') if x in (7, 26) or y == 18 else rgb('#3c130c') if (x + y // 9) % 7 else rgb('#4a180f'))
        for x, y in ((16, 38), (16, 39), (15, 41), (17, 40), (15, 42), (16, 42), (17, 42), (18, 43), (14, 44), (15, 44), (16, 44), (17, 44), (18, 44), (14, 46), (15, 46), (16, 46), (17, 46), (18, 46), (19, 46), (14, 48), (15, 48), (17, 48), (18, 48), (15, 50), (16, 50), (17, 50)): rect(top, x, y, 1, 2, rgb('#b9541a'))
        if side == 'right': im, li, top = (z.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for z in (im, li, top))
        B.save(im, f'castle16-{side}'); B.save(li, f'castle16-{side}-lit'); B.save(top, f'castle16-{side}-top')
    side = lambda s: ','.join(f'url(castle16-{e}{s}.webp) {e} var(--{e[0]}) {"top" if s == "-top" else "bottom"}/calc({WD}px*var(--s)) auto no-repeat' for e in ('left', 'right'))
    open(os.path.join(B.OUT, 'castle16.css'), 'w', encoding='utf-8', newline='\n').write(f'''/* Page background "castle16": inside the castle, a hall with a fireplace on the left and a stone knight on the right. Written by art/castles2.py, change it there. */
.pattern,.glow{{--s:3; /* size of one art pixel */ --l:min(0px,50vw - 810px);--r:min(0px,50vw - 810px)}}
@media (max-width:999px){{ .pattern,.glow{{--s:2;--l:-176px;--r:-176px}} }}
@media (min-width:2200px){{ .pattern,.glow{{--s:4}} }}
.pattern{{inset:0;background:{side('-top')},{side('')},
  radial-gradient(60% 46% at 50% 104%,rgba(255,96,28,.22),rgba(255,80,24,.08) 48%,transparent 74%),var(--bg)}}
.glow{{inset:0}}
.glow::before{{inset:0;background:{side('-lit')},
  radial-gradient(26% 40% at 8% 88%,rgba(255,110,34,.16),transparent 72%),radial-gradient(22% 36% at 94% 60%,rgba(255,110,34,.10),transparent 72%);animation:bgPulse 4s ease-in-out infinite alternate}}
@keyframes bgPulse{{from{{opacity:1}}to{{opacity:.62}}}}
''')

# ---------------------------------------------------------------- castle17: one long town of castles that slowly passes by
def town():
    def strip(name, places, look, step, shift=0):
        w = step * len(places); im, li = new(w, H), new(w, H)
        for n, place in enumerate(places):
            s = Side(300 + n + shift); place(s); s.im.alpha_composite(s.li[1])
            for q, z in ((im, s.im), (li, s.li[0])):
                z = z.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if n % 2 else z
                for x in range(W):
                    for y in range(H):
                        c = z.getpixel((x, y)); X = (n * step + x) % w
                        if c[3]: q.putpixel((X, y), c)
                        elif q is li and s.im.getpixel((W - 1 - x if n % 2 else x, y))[3]: q.putpixel((X, y), CLEAR)
        g = 6; r = random.Random(17)
        for x in range(w):
            g = max(4, min(9, g + r.choice([-1, 0, 0, 1]))) if x < w - 6 else 6
            for j in range(g): put(im, x, H - 1 - j, RIM2 if j == g - 1 else D); put(li, x, H - 1 - j, CLEAR)
        B.save(paint(im, look), name); B.save(paint(li, look), name + '-lit') if 'near' in name else None; return w
    a = strip('castle17-near', [C.keep, C.village, C.spires, C.fortress, C.cathedral, C.broad], {}, 142)
    b = strip('castle17-back', [C.observatory, C.lone_tower, C.bridge_castle, C.cliff], dict(stone='#120f0e', dark='#100e0d', spot='#14110f', rim='#30180e', rim2='#1d130f', roof='#150f0e', roof2='#120e0d', w1='#9a5a2a', w2='#7a3f18', w3='#42200f'), 150, 40)
    open(os.path.join(B.OUT, 'castle17.css'), 'w', encoding='utf-8', newline='\n').write(f'''/* Page background "castle17": a long town of castles in two rows that slowly passes by. Written by art/castles2.py, change it there. */
.pattern,.glow{{--s:3;--a:calc({a}px*var(--s));--b:calc({b}px*var(--s))}} /* --s = size of one art pixel */
@media (max-width:999px){{ .pattern,.glow{{--s:2}} }}
@media (min-width:2200px){{ .pattern,.glow{{--s:4}} }}
.pattern{{inset:0;overflow:hidden;background:
  radial-gradient(60% 46% at 50% 104%,rgba(255,96,28,.27),rgba(255,80,24,.10) 48%,transparent 74%),
  radial-gradient(38% 32% at 16% 2%,rgba(255,90,31,.10),transparent 70%),var(--bg)}}
.pattern::before{{inset:auto calc(-1*var(--b)) calc(26px*var(--s)) 0;height:calc({H}px*var(--s));background:url(castle17-back.webp) 0 100%/var(--b) auto repeat-x;animation:bgBack 300s linear infinite}}
.pattern::after{{inset:auto 0 0;height:calc(40px*var(--s));background:linear-gradient(transparent,#110d0c 70%)}}
.glow{{inset:auto 0 0;height:calc({H}px*var(--s));overflow:hidden;-webkit-mask:var(--m);mask:var(--m);--m:linear-gradient(90deg,#000 calc(50% - 480px),rgba(0,0,0,.4) calc(50% - 400px) calc(50% + 400px),#000 calc(50% + 480px))}} /* darker behind the text */
@media (max-width:999px){{ .glow{{-webkit-mask:none;mask:none;opacity:.6}} .pattern::before{{opacity:.6}} }}
.glow::before,.glow::after{{inset:0 calc(-1*var(--a)) 0 0;background:url(castle17-near.webp) 0 100%/var(--a) auto repeat-x;animation:bgNear 190s linear infinite}}
.glow::after{{background-image:url(castle17-near-lit.webp);animation:bgNear 190s linear infinite,bgPulse 5s ease-in-out infinite alternate}}
@keyframes bgBack{{to{{transform:translateX(calc(-1*var(--b)))}}}}
@keyframes bgNear{{to{{transform:translateX(calc(-1*var(--a)))}}}}
@keyframes bgPulse{{from{{opacity:1}}to{{opacity:.6}}}}
''')

if __name__ == '__main__':
    for name, left, right, tl, tr, look, fire, x in LIST:
        C.TITLE[left], C.TITLE[right] = tl, tr; k = int(name[6:]); sides = []
        for i, place in enumerate((left, right)):
            s = Side(k * 10 + i); place(s); r = random.Random(k)
            after = in_lava if x.get('lava') else (lambda a, b: (snow(a, rgb('#7f9fb8'), rgb('#4a6880'), r), (a, b))[1]) if x.get('snow') else None
            fl = finish(s, f'{name}-{"right" if i else "left"}', i == 1, look, not x.get('float'), after); sides.append(fl)
        C.css(name, left, right, *sides, k); edit(name, look, fire, x)
    hall(); town(); print('all pictures', B.total, 'bytes')
