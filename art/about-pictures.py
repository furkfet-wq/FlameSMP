# Draws the four pixel pictures of the page "About the server" (server.html). Own drawings, nothing from Minecraft.
#   py -3.12 art/about-pictures.py <output folder>   (the pictures belong in img/)
import math, os, random, sys
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def rgb(h, a=255): return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)
def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)
def save(im, name):
    im = im.crop(im.getbbox()); p = os.path.join(OUT, name + '.webp'); im.save(p, lossless=True, quality=100, method=6); print(name, im.size, os.path.getsize(p), 'bytes'); return im

BW, HB = 20, 11                                # a block: 20 wide, top 10 high, sides 11 high
def block(im, ox, oy, mat, r, seed):
    n = random.Random(seed)
    noise = [[n.random() for _ in range(12)] for _ in range(12)]
    for j in range(BW // 2 + HB):
        for i in range(BW):
            x, y = i + .5 - BW / 2, j + .5
            if abs(x) / (BW / 2) + abs(y - BW / 4) / (BW / 4) <= 1.001:
                u = (x / (BW / 2) + (y - BW / 4) / (BW / 4) + 1) / 2; v = ((y - BW / 4) / (BW / 4) - x / (BW / 2) + 1) / 2
                f, a, b = 'top', int(u * 9.99), int(v * 9.99)
            elif x < 0 and BW / 4 + (i + .5) * .5 <= y <= BW / 4 + (i + .5) * .5 + HB: f, a, b = 'left', i, int(y - BW / 4 - (i + .5) * .5)
            elif x > 0 and BW / 2 - x * .5 <= y <= BW / 2 - x * .5 + HB: f, a, b = 'right', i - BW // 2, int(y - BW / 2 + x * .5)
            else: continue
            c = mat(f, a, min(b, HB - 1), noise)
            if c: 
                px, py = ox + i, oy + j
                if 0 <= px < im.width and 0 <= py < im.height: im.putpixel((px, py), c)
LIGHT = {'top': 1.0, 'left': .70, 'right': .50}
def plain(base, spread=.10, edge=.12):
    b = rgb(base)
    def m(f, a, v, n):
        k = LIGHT[f] * (1 + (round(n[a][v % 12] * 3) / 3 - .5) * 2 * spread)
        if f != 'top' and v == 0: k *= 1 + edge
        if f != 'top' and v == HB - 1: k *= .8
        return shade(b, k)
    return m
def bricks(base):
    b = rgb(base)
    def m(f, a, v, n):
        k = LIGHT[f] * (1 + (round(n[a][v % 12] * 2) / 2 - .5) * .12)
        if f == 'top': joint = a in (0,) or v in (0, 5)
        else: joint = v in (5, 10) or (a == (4 if v < 5 else 9))
        return shade(b, k * (.62 if joint else 1.0))
    return m
def grass(f, a, v, n):
    g, d = rgb('#6f9a3f'), rgb('#7a5636')
    if f == 'top': return shade(g, .92 + round(n[a][v] * 3) / 3 * .2)
    if v < 2 + (n[a][0] > .55): return shade(g, LIGHT[f] * 1.05)
    return shade(d, LIGHT[f] * (.9 + round(n[a][v % 12] * 2) / 2 * .25))
def log(f, a, v, n):
    if f == 'top': return shade(rgb('#b08a55'), 1 if min(a, v, 9 - a, 9 - v) % 2 else .8)
    return shade(rgb('#6d4a2c'), LIGHT[f] * (1.15 if a % 3 else .8))
def planks(f, a, v, n):
    k = LIGHT[f] * (.95 + round(n[a // 3][v % 12] * 2) / 2 * .1)
    return shade(rgb('#b98a52'), k * (.72 if (v if f != 'top' else a) % 4 == 3 else 1))
def leaves(f, a, v, n): return shade(rgb('#4f7a31'), LIGHT[f] * (.8 + round(n[a][v % 12] * 3) / 3 * .5))
def water(f, a, v, n): return shade(rgb('#3f6fb5'), LIGHT[f] * (1.18 if n[a][v % 12] > .82 else 1))
def window(f, a, v, n):
    if f == 'top': return planks(f, a, v, n)
    if 2 <= a <= 7 and 2 <= v <= 7: return shade(rgb('#ffc45e'), (1 if f == 'left' else .86) * (.7 if a in (4,) or v == 5 else 1))
    return planks(f, a, v, n)
def door(f, a, v, n):
    if f != 'top' and 2 <= a <= 7: return shade(rgb('#5a3a22'), LIGHT[f] * (1.5 if v > 0 else 1.0) * (.8 if a in (2, 7) else 1)) if not (a == 6 and v == 5) else rgb('#ffb04a')
    return planks(f, a, v, n)
def draw(blocks, pad=6):
    pos = lambda x, y, z: ((x - y) * BW // 2, (x + y) * BW // 4 - z * HB)
    xs = [pos(*p)[0] for p in blocks]; ys = [pos(*p)[1] for p in blocks]
    im = Image.new('RGBA', (max(xs) - min(xs) + BW + 2 * pad, max(ys) - min(ys) + BW // 2 + HB + 2 * pad)); ox, oy = pad - min(xs), pad - min(ys)
    for p in sorted(blocks, key=lambda q: (q[0] + q[1] + q[2], q[2])):
        x, y = pos(*p); block(im, x + ox, y + oy, blocks[p], None, hash(p) & 0xffff)
    return im, (ox, oy), pos
def dots(im, x, y, rows, pal):
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c in pal: im.putpixel((x + i, y + j), rgb(pal[c]))

STONE, BRICK, DIRT, DARK = plain('#8d8783', .09), bricks('#8f8782'), plain('#7a5636', .16), plain('#3a2a52', .22, .3)

def world():                                    # a small island with a house: the world that stays
    r = random.Random(4); b = {}
    for x in range(5):
        for y in range(5):
            b[(x, y, 0)] = water if (x, y) in ((4, 0), (4, 1), (3, 0)) else grass
            if (x, y) not in ((0, 0), (4, 4), (4, 0), (0, 4)) : b[(x, y, -1)] = DIRT if r.random() < .55 else STONE
            if 1 <= x <= 3 and 1 <= y <= 3: b[(x, y, -2)] = STONE
    b[(2, 2, -3)] = STONE; b[(3, 2, -3)] = STONE
    for x in range(0, 3):
        for y in range(0, 2): b[(x, y, 1)] = planks; b[(x, y, 2)] = planks
    b[(1, 1, 1)] = door; b[(0, 1, 2)] = planks; b[(2, 1, 2)] = window; b[(2, 0, 2)] = window; b[(1, 1, 2)] = planks; b[(0, 1, 1)] = window
    for x in range(0, 3):
        for y in range(0, 2): b[(x, y, 3)] = bricks('#8f3a28')
    b[(1, 0, 4)] = bricks('#8f3a28'); b[(1, 1, 4)] = bricks('#8f3a28')
    for z in (1, 2, 3): b[(1, 4, z)] = log
    for x in range(0, 3):
        for y in range(3, 6):
            for z in (4, 5):
                if z == 4 or (x == 1 or y == 4): b[(x, y, z)] = leaves
    b[(1, 4, 6)] = leaves
    im, (ox, oy), pos = draw(b)
    return save(im, 'about-world')

def raid():                                     # a stone vault with a hole in its wall: the chests are open to everybody
    b = {(x, y, 0): STONE if (x * 3 + y * 5) % 7 else DIRT for x in range(5) for y in range(5)}
    gone = {('y', 2, 1), ('y', 3, 1), ('y', 3, 2), ('y', 2, 2), ('y', 4, 3), ('y', 3, 3), ('x', 4, 3), ('x', 4, 2), ('x', 3, 3)}
    for z in range(1, 4):
        for k in range(5):
            if ('y', k, z) not in gone: b[(k, 0, z)] = BRICK
            if k and ('x', k, z) not in gone: b[(0, k, z)] = BRICK
    def chest(side):
        def m(f, a, v, n):
            if f == 'top': return shade(rgb('#c8893c'), .72 if min(a, v, 9 - a, 9 - v) == 0 else 1.05)
            if f == 'right' and a in (4, 5) and 3 <= v <= 6: return rgb('#ffe9a8') if v == 4 else rgb('#e0b050')
            if v in (0, HB - 1) or a in (0, 9): return shade(rgb('#7a4a1c'), LIGHT[f] * 1.25)
            if v == 4: return shade(rgb('#5a3514'), LIGHT[f] * 1.15)
            return shade(rgb('#c8893c'), LIGHT[f] * (1.2 + (a % 3 == 0) * .1))
        return m
    b[(1, 1, 1)] = b[(1, 3, 1)] = chest(1); b[(1, 1, 2)] = chest(1)
    for q in ((3, 1, 1), (4, 2, 1)): b[q] = BRICK
    im, (ox, oy), pos = draw(b)
    x, y = pos(0, 2, 3); x, y = x + ox + 13, y + oy + 9            # a torch on the wall
    dots(im, x, y, ['.1..', '131.', '141.', '131.', '.2..', '.2..', '.2..', '.2..'], {'1': '#f07a1e', '3': '#ffb347', '4': '#fff0b8', '2': '#6d4a2c'})
    return save(im, 'about-raid')

def crystal():                                  # a crystal on a dark block with a no sign over it
    b = {(x, y, 0): DARK for x in range(3) for y in range(3)}; b[(1, 1, 1)] = plain('#4a3566', .2, .3)
    im, (ox, oy), pos = draw(b, 50); x, y = pos(1, 1, 1); cx, cy = x + ox + BW // 2, y + oy - 15
    for j in range(-19, 20):                    # the crystal: a long eight sided stone with facets
        for i in range(-10, 11):
            if abs(i) / 9.5 + max(0, abs(j) - 6) / 13 <= 1:
                k = '#ffd9f4' if i < -3 and j < 0 and i + j * .3 > -9 else '#e873c8' if i < 0 and j < 3 else '#b43f9c' if i < 0 else '#c653ad' if j < 4 and i < 5 else '#7d2570'
                e = abs(i) / 9.5 + max(0, abs(j) - 6) / 13 > .86
                im.putpixel((cx + i, cy + j), rgb('#5a1650') if e else rgb(k))
    R = 27
    for j in range(-R - 1, R + 2):
        for i in range(-R - 1, R + 2):
            d = math.hypot(i, j); inring = R - 5 <= d <= R + .3; bar = d < R - 4 and abs(i - j) <= 4
            if inring or bar:
                e = d > R - .8 or (inring and d < R - 4.1 and abs(i - j) > 5) or (bar and abs(i - j) == 4)
                im.putpixel((cx + i, cy + j), rgb('#6d0f0f') if e else rgb('#ff6a55') if (i + j < -6 and (d > R - 3 or i - j == 3)) else rgb('#e02a22'))
    return save(im, 'about-crystal')

def shield():                                   # a steel shield with the flame
    W, H = 52, 62; im = Image.new('RGBA', (W, H)); c = (W - 1) / 2
    def half(y): return 24 - .9 * max(0, 3 - y) if y < 27 else 24 * math.sqrt(max(0, 1 - ((y - 27) / 32) ** 2.1))
    for y in range(1, 60):
        for x in range(W):
            d = abs(x - c); h = half(y)
            if d > h: continue
            inner = min(h - d, y - 1 if y < 27 else 99, (59 - y) * 1.1)
            left = x < c
            if inner < 1.2: k = '#2b2523'
            elif inner < 5: k = '#e3dcd6' if left and y < 30 else '#b9b0a9' if left else '#8b827c' if y < 34 else '#6f6762'
            elif inner < 6: k = '#241b18'
            else: k = '#7a2412' if left else '#5c190d'
            if inner >= 6 and (x * 3 + y * 5) % 17 == 0: k = '#8a2c17' if left else '#691e10'
            im.putpixel((x, y), rgb(k))
    for x, y in ((8, 7), (43, 7), (6, 24), (45, 24), (25, 54), (26, 54)):
        for i in range(2):
            for j in range(2): im.putpixel((x + i - (1 if x > 25 else 0), y + j), rgb('#fff6ea') if i + j == 0 else rgb('#5b534e'))
    fl = ['......1.......', '.....11.......', '.....122......', '....1222......', '....12221.....', '...122221..1..', '.1.1222221.11.', '.111222222112.', '.122222222222.', '12223322222221', '12223332222221', '12233333222221', '12233443322221', '12234444332221', '12234444432221', '.123444443221.', '.122344443221.', '..1223443221..', '...11222211...', '.....1111.....']
    pal = {'1': '#c4400f', '2': '#ff7a1f', '3': '#ffb347', '4': '#ffe9a8'}
    ox, oy = 12, 12
    for y, row in enumerate(fl):
        for x, ch in enumerate(row):
            if ch in pal:
                for i in range(2):
                    for j in range(2 if y % 2 or True else 1):
                        im.putpixel((ox + x * 2 + i, oy + int(y * 1.7) + j), rgb(pal[ch]))
    return save(im, 'about-shield')

world(); raid(); crystal(); shield()
