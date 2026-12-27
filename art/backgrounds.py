# Draws the pictures for the page backgrounds of flamesmp-store.com as small pixel art. One pixel here is one art
# pixel, the stylesheets scale them up (image-rendering: pixelated). Everything is drawn by this script, nothing is
# taken from Minecraft.      py -3.12 art/backgrounds.py assets/bg
import math, os, random, sys
from PIL import Image
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
total = 0

def rgb(h, a=255): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)
def save(im, name):
    global total
    p = os.path.join(OUT, name + '.webp')
    im.save(p, lossless=True, quality=100, method=6, exact=False)
    total += os.path.getsize(p); print(f'{name}.webp {im.size} {os.path.getsize(p)} bytes')
def new(w, h): return Image.new('RGBA', (w, h))
def put(im, x, y, c, wrap=False):
    if wrap: x %= im.width
    if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((x, y), c)
def rect(im, x, y, w, h, c):
    for i in range(x, x + w):
        for j in range(y, y + h): put(im, i, j, c)

# ------------------------------------------------------------------------------------------------ 1. items
# . = nothing, 1 = edge, 2 = body, 3 = light
ITEMS = {
'sword': '............11\n...........131\n..........1321\n.........1321.\n........1321..\n.......1321...\n......1321....\n.1...1321.....\n.121.121......\n..12121.......\n...121........\n..12121.......\n.121.121......\n121...1.......\n11............',
'pickaxe': '...1111.......\n..122221......\n.1233211......\n..1111221.....\n.....12121....\n....121.121...\n...121..1231..\n..121...1231..\n.121....1231..\n121.....1221..\n11.......121..\n..........1...',
'shard': '....11....\n...1331...\n..133221..\n..132221..\n.1332221..\n.13222221.\n133222221.\n132222221.\n.13222211.\n.1222211..\n..122211..\n...1211...\n....11....',
'key': '...1111...\n..122221..\n.121..121.\n.121..121.\n.121..121.\n..122221..\n...1221...\n...1331...\n...1331...\n...13311..\n...133221.\n...13311..\n...1331...\n...133221.\n...13311..\n....11....',
'chest': '.11111111111.\n1333333333331\n1322222222221\n1322222222221\n1322211122221\n1111123211111\n1322113112221\n1322211122221\n1322222222221\n1322222222221\n1222222222221\n.11111111111.',
'flame': '.....1.....\n....121....\n....1221...\n.1.12221.1.\n12112322121\n12213332221\n12233333221\n12333333321\n.1333333321\n.1233333221\n..12333221.\n...111111..',
'potion': '....111....\n....121....\n....131....\n...12221...\n...11111...\n....1.1....\n...1...1...\n..1.....1..\n.1.33333.1.\n.133333331.\n.132223331.\n.122222231.\n..1222221..\n...11111...',
'shield': '.111111111.\n12222322221\n12223332221\n12233333221\n12233333221\n12223332221\n12222322221\n12222322221\n.122222221.\n.122222221.\n..1222221..\n...12221...\n....111....',
'axe': '....111.....\n...12221....\n..12332211..\n..1232212.1.\n.12322112121\n.1222111.121\n..11.121.11.\n....121.....\n...121......\n..121.......\n.121........\n.11.........',
'apple': '......11..\n.....12...\n..11112...\n.122212211\n1233222221\n1332222221\n1322222221\n1222222221\n1222222221\n.12222221.\n..122221..\n...1..1...',
'pearl': '...1111...\n.11222211.\n.12233221.\n1223332221\n1223322221\n1222222221\n1222222121\n.12222121.\n.11221211.\n...1111...',
'torch': '...1...\n..131..\n.13331.\n.13331.\n..121..\n..121..\n..121..\n..121..\n..121..\n..121..\n..111..',
}
def item(name, pal, flip=False):
    rows = ITEMS[name].split('\n'); im = new(max(map(len, rows)), len(rows))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in '123': im.putpixel((x, y), pal[int(c) - 1])
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im
def stamp(im, it, x, y):  # wraps around the edges, so the tile repeats without a seam
    for i in range(it.width):
        for j in range(it.height):
            c = it.getpixel((i, j))
            if c[3]: im.putpixel(((x + i) % im.width, (y + j) % im.height), c)
def items():
    dark = [rgb('#211814'), rgb('#2d1e18'), rgb('#42291d')]
    hot = [rgb('#5a2a14'), rgb('#b4501a'), rgb('#ffa04a')]
    order = ['sword', 'shard', 'chest', 'torch', 'key', 'pickaxe', 'flame', 'potion', 'shield', 'pearl', 'axe', 'apple', 'flame', 'chest', 'shard', 'sword']
    r = random.Random(7); im = new(160, 160); lit = [new(160, 160), new(160, 160)]
    for i, n in enumerate(order):
        it = item(n, dark, i in (7, 11, 15)); cx = (i % 4) * 40 + 20 + (20 if (i // 4) % 2 else 0); cy = (i // 4) * 40 + 20
        x = cx - it.width // 2 + r.randint(-4, 4); y = cy - it.height // 2 + r.randint(-4, 4)
        stamp(im, it, x, y)
        if i in (0, 6, 14): stamp(lit[0], item(n, hot, i in (7, 11, 15)), x, y)
        if i in (3, 9, 12): stamp(lit[1], item(n, hot), x, y)
    save(im, 'items'); save(lit[0], 'items-lit-1'); save(lit[1], 'items-lit-2')

# ------------------------------------------------------------------------------------------------ 2. block wall
def wall():
    N, B = 10, 16; r = random.Random(11); im = Image.new('RGB', (N * B, N * B)); lit = [new(N * B, N * B), new(N * B, N * B)]
    ores = {(1, 2): 'e', (6, 1): 's', (8, 5): 'e', (3, 6): 's', (5, 8): 'e', (0, 8): 's', (9, 9): 'e', (4, 3): 'e'}
    veins = [[(3, 3), (4, 3), (4, 4), (9, 4), (10, 4), (10, 5), (11, 5), (5, 9), (6, 9), (6, 10), (12, 11), (11, 12), (12, 12), (3, 12), (8, 7)],
             [(5, 3), (6, 3), (6, 4), (11, 3), (12, 4), (3, 7), (4, 7), (4, 8), (9, 8), (10, 8), (10, 9), (6, 12), (7, 12), (12, 11), (12, 12)]]
    for by in range(N):
        for bx in range(N):
            kind = r.choice(['stone', 'stone', 'cobble', 'brick', 'stone', 'tile']); base = r.randint(22, 28)
            for y in range(B):
                for x in range(B):
                    v = base + r.choice([-2, 0, 0, 0, 2])
                    if kind == 'cobble' and ((x // 5 + y // 4) % 2): v += 3
                    if kind == 'brick' and (y % 5 == 4 or (x + (8 if (y // 5) % 2 else 0)) % 16 == 7): v -= 6
                    if kind == 'tile' and (x in (7, 8) or y in (7, 8)): v -= 4
                    if x == 0 or y == 0: v += 4
                    if x == B - 1 or y == B - 1: v -= 9
                    v = max(10, v // 2 * 2); im.putpixel((bx * B + x, by * B + y), (v + 2, v, v - 1))
            o = ores.get((bx, by))
            if o:
                hi, lo = (rgb('#ffb04a'), rgb('#c4501a')) if o == 'e' else (rgb('#d977ff'), rgb('#7d2aa8'))
                for i, (x, y) in enumerate(veins[(bx + by) % 2]):
                    c = hi if i % 3 == 0 else lo
                    im.putpixel((bx * B + x, by * B + y), tuple(int(k * .3 + 20 * .7) for k in c[:3]))
                    lit[(bx + by // 2) % 2].putpixel((bx * B + x, by * B + y), c)
    save(im, 'wall'); save(lit[0], 'wall-lit-1'); save(lit[1], 'wall-lit-2')
    # wall torch, four flame shapes side by side
    st = new(9, 4 * 20)
    shapes = ['....1....|...131...|...131...|..13331..|..13431..|..13431..|...131...', '.........|....1....|...131...|...1331..|..13431..|..13431..|...131...',
              '...1.....|...131...|..1331...|..13331..|..13431..|..13431..|...131...', '.........|...1.1...|...131...|..13331..|..13431..|..13431..|...131...']
    col = {'1': rgb('#8f2f0c'), '3': rgb('#f07a1e'), '4': rgb('#ffd98a')}
    for f, s in enumerate(shapes):
        for y, row in enumerate(s.split('|')):
            for x, c in enumerate(row):
                if c != '.': st.putpixel((x, f * 20 + y), col[c])
        o = f * 20
        rect(st, 4, o + 7, 1, 9, rgb('#4a2e1c')); rect(st, 3, o + 7, 1, 9, rgb('#5f3c24')); rect(st, 5, o + 7, 1, 9, rgb('#33201a'))
        rect(st, 2, o + 12, 5, 2, rgb('#2b2624')); rect(st, 3, o + 16, 3, 1, rgb('#241712'))
    save(st, 'wall-torch')

# ------------------------------------------------------------------------------------------------ 3. lava cave
def roof(w, h, seed, base, drops, fill, edge, spot):
    r = random.Random(seed); im = new(w, h); d = [base] * w
    for x in range(1, w): d[x] = max(base - 5, min(base + 6, d[x - 1] + r.choice([-1, 0, 0, 0, 1])))
    for x in range(w - 10, w): d[x] += (d[0] - d[x]) * (x - w + 11) // 11
    for cx, ln, half in drops:
        for k in range(-half, half + 1):
            x = (cx + k) % w; d[x] = max(d[x], int(d[x] + ln * (1 - abs(k) / (half + .5)) ** 1.8))
    for x in range(w):
        for y in range(d[x]):
            deep = d[x] - y
            im.putpixel((x, y), edge if deep <= 1 or (deep <= 3 and d[(x + 1) % w] < d[x] - 2) else spot if (x * 5 + y * 11 + (x * y) % 7) % 23 == 0 else fill)
    return im
def lava():
    save(roof(224, 46, 5, 8, ((14, 12, 4), (47, 22, 6), (80, 9, 4), (112, 16, 5), (139, 10, 3), (171, 26, 6), (205, 13, 4)), rgb('#181413'), rgb('#201714'), rgb('#1b1615')), 'lava-roof-far')
    save(roof(256, 64, 9, 9, ((10, 20, 6), (36, 34, 7), (61, 14, 4), (91, 24, 6), (128, 11, 4), (158, 19, 5), (192, 40, 8), (219, 15, 4), (243, 27, 6)), rgb('#120f0e'), rgb('#38190f'), rgb('#171211')), 'lava-roof')
    # the lake: two rows of waves with a crust; the back row is darker
    for n, (seed, h, crust, crack, hot, f) in enumerate(((3, 26, '#1f0e0a', '#48190b', '#7c2f0d', 3), (9, 16, '#260f09', '#652309', '#b9500f', 4)), 1):
        W = 192; im = new(W, h); r = random.Random(seed)
        for x in range(W):
            a = 2 * math.pi * x / W; s = int(round(2.4 + 1.3 * math.sin(a * f) + .9 * math.sin(a * 7 + n)))
            for y in range(s, h):
                v = math.sin(a * 9 + y * .9 + n) + math.sin(a * 5 - y * 1.3) + math.sin(a * 14 + math.sin(y * .7) * 2) - y * .012
                im.putpixel((x, y), rgb(hot) if y == s or v > 2.42 else rgb(crack) if y == s + 1 or v > 1.7 else rgb(crust))
        save(im, f'lava-lake-{n}')
    # one piece of falling lava, repeats downwards
    W, H = 12, 48; im = new(W, H)
    for y in range(H):
        for x in range(1, W - 1):
            v = math.sin(2 * math.pi * y / H * 2 + x * 1.9) + math.sin(2 * math.pi * y / H * 3 - x * 1.1) * .8
            out = min(x - 1, W - 2 - x)
            if out < 1 + round(math.sin(2 * math.pi * y / H * 2 + (x > 5) * 2)): continue
            im.putpixel((x, y), rgb('#431508') if out < 3 else rgb('#a8480f') if v > 1.25 else rgb('#7a2b0a') if v > .2 else rgb('#571c08'))
    save(im, 'lava-fall')

# ------------------------------------------------------------------------------------------------ 4. castles
# Dark towers in front of a fire far away. side = where the fire is: +1 right, -1 left (that edge gets the warm light)
F, D, RIM, RIM2 = rgb('#15100e'), rgb('#110d0c'), rgb('#6b2c11'), rgb('#2f1a13')
ROOF, ROOF2 = rgb('#1c0f0d'), rgb('#160c0b')
def body(im, x, y, w, h, side, r):
    for j in range(h):
        for i in range(w):
            near = i if side < 0 else w - 1 - i
            c = RIM if near == 0 else RIM2 if near == 1 and (j // 2) % 3 else F
            put(im, x + i, y + j, c)
    for j in range(3, h, 4):                      # a few stones
        for _ in range(max(1, w // 6)):
            if r.random() < .6:
                i = r.randint(2, max(2, w - 5))
                for k in range(3): put(im, x + i + k, y + j, D if r.random() < .5 else rgb('#1b1411'))
def merlons(im, x, y, w, side):
    rect(im, x - 1, y, w + 2, 2, F)
    for i in range(-1, w + 1): put(im, x + i, y, RIM2)
    n = (w + 2 + 2) // 5; gap = (w + 2 - n * 3) / max(1, n - 1)
    for k in range(n):
        mx = x - 1 + round(k * (3 + gap)); rect(im, mx, y - 3, 3, 3, F)
        for i in range(3): put(im, mx + i, y - 3, RIM if (i == 2) == (side > 0) and i != 1 else RIM2)
        put(im, mx + (2 if side > 0 else 0), y - 2, RIM)
    put(im, x + w if side > 0 else x - 1, y, RIM); put(im, x + w if side > 0 else x - 1, y + 1, RIM)
def cone(im, x, y, w, h, side):
    m = x + (w - 1) / 2
    for j in range(h):                            # j rows down from the tip
        half = (w / 2 + 1.5) * (j + 1) / h; a, b = round(m - half), round(m + half)
        for i in range(a, b + 1): put(im, i, y - h + j, ROOF if (i < m) == (side < 0) else ROOF2)
        put(im, b if side > 0 else a, y - h + j, RIM)
        if j % 4 == 3:
            for i in range(a + 1, b): put(im, i, y - h + j, ROOF2)
    for k in range(4): put(im, round(m), y - h - 1 - k, RIM2)
def window(im, li, x, y, r, tall=4):
    rect(im, x - 1, y - 1, 4, tall + 2, D)
    if li is None: return rect(im, x, y, 2, tall, rgb('#0c0908'))
    rect(im, x, y, 2, tall, rgb('#7a3110')); l = li[r.randrange(2)]
    for j in range(tall):
        for i in range(2): put(l, x + i, y + j, rgb('#ffcf7d') if j < tall - 1 and i == 0 else rgb('#f58a2a'))
def castle(name, w, h, side, towers, walls, gate, seed):
    r = random.Random(seed); im = new(w, h); li = [new(w, h), new(w, h)]; flags = []
    for (x, tw, th, kind, wins) in towers:
        y = h - th; body(im, x, y, tw, th, side, r)
        if kind == 'roof': cone(im, x, y, tw, int(tw * 1.25) + 3, side); rect(im, x - 1, y, tw + 2, 1, RIM2)
        else: merlons(im, x, y - 1, tw, side)
        if kind == 'flag':
            for k in range(13): put(im, x + tw // 2, y - 5 - k, RIM2)
            flags.append((x + tw // 2 + 1, y - 17))
        for (wx, wy, on) in wins: window(im, li if on else None, x + wx, y + wy, r)
    for (x, ww, wh) in walls:
        y = h - wh; body(im, x, y, ww, wh, side, r); merlons(im, x, y - 1, ww, side)
    if gate:
        gx, gw, gh = gate; y = h - 6 - gh
        for i in range(gw):
            top = int(abs(i - (gw - 1) / 2) ** 2 / (gw * .55))
            for j in range(top, gh + 1): put(im, gx + i, y + j, D if i in (0, gw - 1) or j == top else rgb('#4a1c0a')); 
            if 0 < i < gw - 1:
                for j in range(top + 1, gh + 1): put(li[0], gx + i, y + j, rgb('#5a2109') if i % 3 == 0 or (j % 4 == 0) else rgb('#e8792a') if j > gh * .45 else rgb('#b9541a'))
    # ground in front: rough rock with a warm upper edge
    g = [6] * w
    for x in range(1, w): g[x] = max(4, min(9, g[x - 1] + r.choice([-1, 0, 0, 0, 1])))
    for x in range(w):
        k = x if side > 0 else w - 1 - x           # the ground gets lower towards the middle of the page
        lvl = g[x] if k < w - 40 else max(0, g[x] * (w - k) // 40)
        for j in range(lvl): put(im, x, h - 1 - j, RIM2 if j == lvl - 1 else D)
        for l in li:
            for j in range(lvl): put(l, x, h - 1 - j, (0, 0, 0, 0))
    im.alpha_composite(li[1]); save(im, name); save(li[0], name + '-lit')
    return flags
def castles():
    # far away: a skyline in the haze, repeats
    W, H = 480, 70; r = random.Random(21); im = new(W, H); c, e = rgb('#1e1512'), rgb('#291a14'); y = 12; g = []
    for x in range(W): y = max(9, min(17, y + r.choice([-1, 0, 0, 0, 0, 1]))); g.append(y)
    for x in range(W - 14, W): g[x] += (g[0] - g[x]) * (x - W + 15) // 15
    for x in range(W):
        for j in range(g[x]): put(im, x, H - 1 - j, e if j == g[x] - 1 else c)
    for cx, w, h, k in ((18, 10, 30, 't'), (28, 22, 20, 't'), (50, 9, 38, 'r'), (110, 8, 25, 'r'), (118, 18, 17, 't'), (160, 11, 34, 't'), (171, 26, 22, 't'), (197, 9, 44, 'r'), (246, 12, 26, 't'), (262, 8, 33, 'r'), (300, 26, 21, 't'), (326, 10, 40, 't'), (362, 9, 29, 'r'), (371, 20, 19, 't'), (420, 11, 36, 't'), (431, 24, 21, 't'), (455, 8, 31, 'r')):
        for x in range(cx, cx + w):
            for j in range(h): put(im, x, H - 1 - j, e if j == h - 1 and k == 't' else c)
        if k == 't':
            for x in range(cx - 1, cx + w + 1):
                if (x - cx + 1) % 4 < 2: rect(im, x, H - h - 2, 1, 2, c)
        else:
            m = cx + (w - 1) / 2
            for j in range(w):
                half = (w / 2 + 1) * (w - j) / w
                for x in range(round(m - half), round(m + half) + 1): put(im, x, H - h - j, c)
    save(im, 'castles-far')
    W, H = 256, 128; r = random.Random(12); f = [[0.0] * W for _ in range(H)]
    for _ in range(26):
        cx, cy, rx = r.randrange(W), r.randint(24, H - 24), r.randint(16, 44); ry = rx * r.uniform(.28, .42)
        for y in range(H):
            for x in range(W):
                dx = min(abs(x - cx), W - abs(x - cx)); f[y][x] += max(0, 1 - (dx / rx) ** 2 - ((y - cy) / ry) ** 2)
    im = new(W, H)
    for y in range(H):
        for x in range(W):
            v = f[y][x] + .10 * math.sin(x * .9) * math.sin(y * 1.1)
            if v > .30: im.putpixel((x, y), rgb('#1d1816') if v > .85 else rgb('#1a1615') if v > .55 else rgb('#171515'))
    save(im, 'castles-smoke')
    a = castle('castle-left', 170, 124, 1, [(8, 20, 62, 'flat', [(6, 12, 1), (12, 28, 0), (6, 40, 1)]), (40, 15, 78, 'roof', [(6, 10, 1), (6, 30, 1), (6, 48, 0)]), (98, 22, 92, 'flag', [(5, 12, 1), (14, 12, 1), (10, 31, 0), (5, 50, 1)]), (132, 13, 52, 'roof', [(5, 9, 1), (5, 24, 0)])],
               [(26, 16, 38), (54, 46, 44), (119, 15, 34)], (68, 17, 24), 3)
    b = castle('castle-right', 180, 124, -1, [(148, 24, 70, 'flat', [(5, 12, 1), (15, 12, 0), (10, 34, 1)]), (118, 14, 84, 'roof', [(5, 10, 1), (5, 30, 0), (5, 50, 1)]), (62, 24, 92, 'flag', [(5, 12, 1), (15, 12, 1), (5, 34, 1), (15, 50, 0)]), (28, 13, 58, 'roof', [(5, 10, 1), (5, 28, 1)])],
               [(40, 24, 36), (85, 34, 46), (131, 18, 40)], (94, 17, 25), 8)
    print('flags (art pixels, x from the outer edge):', a, b)
    # a flag in four frames
    fl = new(16, 4 * 11)
    for f in range(4):
        for x in range(15):
            dy = round(1.3 * math.sin(x * .55 - f * math.pi / 2) * min(1, x / 5)); tip = x >= 11
            for y in range(7):
                if tip and abs(y - 3) < (x - 10) * .9: continue
                put(fl, x, f * 11 + 2 + y + dy, rgb('#a8361a') if y == 0 else rgb('#5c1a10') if y == 6 or (x + f * 4) % 8 in (3, 4) else rgb('#7d2614'))
    save(fl, 'castle-flag')

# ------------------------------------------------------------------------------------------------ 5. blocks from above (lines and faces, an SVG)
def cubes():
    w, h, cols, rows = 56, 32, 6, 6; W, H = cols * w, rows * 48
    def cube(x, y, top, left, right, line):
        a, b = w // 2, h // 2
        return (f'<path stroke="{line}" fill="{top}" d="M{x} {y}l{a} {b}-{a} {b}-{a}-{b}z"/><path stroke="{line}" fill="{left}" d="M{x-a} {y+b}l{a} {b}v{h}l-{a}-{b}z"/>'
                f'<path stroke="{line}" fill="{right}" d="M{x+a} {y+b}l-{a} {b}v{h}l{a}-{b}z"/>')
    shades = [('#201b19', '#191615', '#131111'), ('#1c1917', '#171514', '#121111'), ('#241c18', '#1b1614', '#141212')]
    hot = {(1, 1): 0, (4, 2): 1, (2, 4): 0, (5, 5): 1, (0, 3): 1}; base, lit = '', ['', '']
    for j in range(-1, rows + 1):
        for i in range(-1, cols + 1):
            k = (i % cols, j % rows); x = i * w + (w // 2 if j % 2 else 0); y = j * 48
            base += cube(x, y, *shades[random.Random(k[0] * 31 + k[1] * 17).randrange(3)], '#0f0e0e')
            if k in hot: lit[hot[k]] += cube(x, y, '#d9671a', '#7d2e0d', '#4d1b0a', '#ff9d45')
    for n, p in (('cubes', base), ('cubes-lit-1', lit[0]), ('cubes-lit-2', lit[1])):
        with open(os.path.join(OUT, n + '.svg'), 'w', encoding='utf-8', newline='\n') as f: f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{p}</svg>\n')
        print(n + '.svg', (W, H), os.path.getsize(os.path.join(OUT, n + '.svg')), 'bytes')

if __name__ == '__main__':
    items(); wall(); lava(); castles(); cubes(); print('all pictures', total, 'bytes')
