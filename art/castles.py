# Draws ten more castle backgrounds in the style of "castles" (art/backgrounds.py): castle1 to castle10.
# In every one the left and the right side are different places, nothing is mirrored.
#     py -3.12 art/castles.py assets/bg
# u = art pixels from the outer edge of the window, the fire is always towards the middle of the page.
# So both sides are drawn the same way, and the right one is turned around at the end.
import math, os, random, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import backgrounds as B
from backgrounds import F, D, RIM, RIM2, ROOF, ROOF2, new, put, rect, rgb
W, H = 176, 150
STONE, CLEAR = rgb('#1b1411'), (0, 0, 0, 0)

class Side:
    def __init__(s, seed):
        s.r = random.Random(seed); s.im = new(W, H); s.li = [new(W, H), new(W, H)]; s.flags = []
    def layer(s, im):                              # what stands in front also hides the lights behind it
        for l in s.li:
            for x in range(W):
                for y in range(H):
                    if im.getpixel((x, y))[3] and l.getpixel((x, y))[3]: l.putpixel((x, y), CLEAR)
        s.im.alpha_composite(im)
    def shape(s, px, stone=True, fill=F):          # any outline: warm light on the side of the fire and on top
        px = {(x, y) for x, y in px if 0 <= x < W and 0 <= y < H}; im = new(W, H)
        for x, y in px:
            if (x + 1, y) not in px and x < W - 1: c = RIM
            elif (x, y - 1) not in px: c = RIM2
            elif (x + 2, y) not in px and (y // 2) % 3 and x < W - 2: c = RIM2
            elif stone and y % 4 == 3 and s.r.random() < .16: c = STONE if s.r.random() < .5 else D
            else: c = fill
            im.putpixel((x, y), c)
        s.layer(im)
    def win(s, u, y, on=1, tall=4): B.window(s.im, s.li if on else None, u, y, s.r, tall)
    def tower(s, u, w, h, kind='flat', wins=(), base=0, tip=0):
        y = H - base - h; im = new(W, H); B.body(im, u, y, w, h, 1, s.r)
        if kind == 'roof': B.cone(im, u, y, w, tip or int(w * 1.25) + 3, 1); rect(im, u - 1, y, w + 2, 1, RIM2)
        elif kind == 'dome':
            rr = w / 2 + 1; m = u + (w - 1) / 2
            for j in range(int(rr) + 1):
                a, b = round(m - math.sqrt(rr * rr - j * j)), round(m + math.sqrt(rr * rr - j * j))
                for i in range(a, b + 1): put(im, i, y - 1 - j, RIM if i == b else ROOF2 if i > m else ROOF)
            for k in range(5): put(im, round(m), y - int(rr) - 2 - k, RIM2)
        elif kind == 'broken':                     # the top has fallen down
            e = 0; cut = []
            for i in range(w): e = max(0, min(18, e + s.r.choice([-3, -1, 0, 1, 2, 3]))); cut.append(e + round(i * tip / w))
            for i in range(w):
                for j in range(cut[i]): im.putpixel((u + i, y + j), CLEAR)
                put(im, u + i, y + cut[i], RIM)
                for j in range(cut[i], cut[i + 1] if i < w - 1 else 0): put(im, u + i, y + j, RIM)   # steps on the side of the fire
        elif kind != 'plain': B.merlons(im, u, y - 1, w, 1)
        if kind == 'flag':
            for k in range(13): put(im, u + w // 2, y - 5 - k, RIM2)
            s.flags.append((u + w // 2, H - (y - 17)))
        s.layer(im)
        for q in wins: s.win(u + q[0], y + q[1], *q[2:])
    def wall(s, u, w, h, base=0): s.tower(u, w, h, 'flat', (), base)
    def gate(s, u, w, h, base=0):
        y = H - 6 - base - h; im, li = s.im, s.li
        for i in range(w):
            top = int(abs(i - (w - 1) / 2) ** 2 / (w * .55))
            for j in range(top, h + 1): put(im, u + i, y + j, D if i in (0, w - 1) or j == top else rgb('#4a1c0a'))
            if 0 < i < w - 1:
                for j in range(top + 1, h + 1): put(li[0], u + i, y + j, rgb('#5a2109') if i % 3 == 0 or j % 4 == 0 else rgb('#e8792a') if j > h * .45 else rgb('#b9541a'))
    def house(s, u, w, h, roof, base=0, wins=(), chimney=None):
        y = H - base - h
        if chimney: s.shape({(u + chimney + i, y - roof + 1 + j) for i in range(4) for j in range(-3, roof)})
        s.shape({(x, yy) for x in range(u, u + w) for yy in range(y, H - base)})
        m = u + (w - 1) / 2; px = set()
        for j in range(roof):
            half = (w / 2 + 2) * (j + 1) / roof
            for i in range(round(m - half), round(m + half) + 1): px.add((i, y - roof + j))
        s.shape(px, False, ROOF)
        for q in wins: s.win(u + q[0], y + q[1], *q[2:])
    def hill(s, pts, seed=0):                      # rock, given as (u, height) corners
        r = random.Random(seed + 5); px = set(); n = 0
        for x in range(W):
            for (a, ha), (b, hb) in zip(pts, pts[1:]):
                if a <= x <= b: h = ha + (hb - ha) * (x - a) / max(1, b - a); break
            else: continue
            n = max(-2, min(2, n + r.choice([-1, 0, 0, 1])))
            for y in range(max(0, round(h) + n)): px.add((x, H - 1 - y))
        s.shape(px, False, D)
        for _ in range(len(px) // 70):             # a few cracks
            x, y = r.choice(sorted(px)); 
            for k in range(r.randint(2, 5)):
                if (x + k, y + k // 2) in px and (x + k, y + k // 2 - 2) in px: put(s.im, x + k, y + k // 2, STONE)
    def arches(s, u, w, h, span, pier, base=0, deck=6):   # bridge or aqueduct
        px = {(x, y) for x in range(u, u + w) for y in range(H - base - h, H - base)}
        k = u + pier
        while k + span <= u + w:
            for i in range(span):
                top = deck + round(span / 2 - math.sqrt(max(0, (span / 2) ** 2 - (i - (span - 1) / 2) ** 2)))
                for y in range(H - base - h + top, H - base): px.discard((k + i, y))
            k += span + pier
        s.shape(px)
        for x in range(u, u + w, 5): rect(s.im, x, H - base - h - 2, 3, 2, F); rect(s.im, x, H - base - h - 3, 3, 1, RIM2)
    def line(s, x0, y0, x1, y1, t=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1); return {(round(x0 + (x1 - x0) * k / n) + i, round(y0 + (y1 - y0) * k / n) + j) for k in range(n + 1) for i in range(t) for j in range(t)}
    def tree(s, u, h, base=0, dead=False):
        y = H - base; px = s.line(u, y - 1, u, y - h, 2 if dead else 1)
        if dead:
            for a, b, l in ((.45, -1, 9), (.6, 1, 11), (.78, -1, 7), (.9, 1, 6)): x0, y0 = u, y - round(h * a); px |= s.line(x0, y0, x0 + b * l, y0 - l); px |= s.line(x0 + b * l // 2, y0 - l // 2, x0 + b * l, y0 - l // 2 - 1)
        else:
            for j in range(h - 4):
                half = (j % 7) * .55 + j * .16
                for i in range(round(-half), round(half) + 1): px.add((u + i, y - h + j))
        s.shape(px, False, D)
    def tent(s, u, w, h, base=0):
        m = u + w / 2; s.shape({(x, H - base - 1 - j) for j in range(h) for x in range(round(m - w / 2 * (1 - j / h)), round(m + w / 2 * (1 - j / h)) + 1)}, False, ROOF)
        for j in range(h // 2):
            for i in range(-(h // 2 - j) // 3, (h // 2 - j) // 3 + 1): put(s.im, round(m) + i, H - base - 1 - j, rgb('#7a3110')); put(s.li[0], round(m) + i, H - base - 1 - j, rgb('#d9691f'))
    def ground(s, low=6):                          # rough rock in front, lower towards the middle of the page
        g = [low]
        for x in range(1, W): g.append(max(4, min(9, g[-1] + s.r.choice([-1, 0, 0, 0, 1]))))
        for x in range(W):
            lvl = g[x] if x < W - 40 else max(0, g[x] * (W - x) // 40)
            for j in range(lvl):
                put(s.im, x, H - 1 - j, RIM2 if j == lvl - 1 else D)
                for l in s.li: put(l, x, H - 1 - j, CLEAR)
    def done(s, name, right):
        s.ground(); s.im.alpha_composite(s.li[1]); a, b = s.im, s.li[0]
        if right: a, b = (q.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for q in (a, b))
        B.save(a, name); B.save(b, name + '-lit'); return s.flags

# ------------------------------------------------------------------------------------------------ the places
def keep(s):         # one huge keep with corner turrets
    s.tower(34, 12, 74, 'roof', [(4, 12), (4, 34, 0)]); s.wall(4, 34, 34); s.tower(6, 15, 50, 'flat', [(6, 12)])
    s.tower(50, 54, 92, 'flat', [(10, 16), (20, 16), (40, 16), (10, 36, 0), (25, 34), (40, 36), (18, 54), (34, 54, 0)])
    s.tower(45, 11, 108, 'roof', [(4, 10), (4, 34, 0)]); s.tower(99, 13, 114, 'flag', [(5, 12), (5, 38), (5, 62, 0)])
    s.wall(110, 40, 30); s.tower(144, 13, 44, 'roof', [(5, 10)]); s.gate(68, 18, 26)
def watch(s):        # a lonely watchtower, a guard house, a palisade
    s.tree(18, 34); s.tree(30, 26); s.tree(8, 24)
    s.tower(84, 16, 84, 'plain', [(7, 22), (7, 44, 0), (7, 58)]); s.tower(80, 24, 14, 'roof', [(5, 5, 1, 5), (11, 5, 1, 5), (17, 5, 1, 5)], 82, 20)
    s.house(42, 34, 18, 16, 0, [(6, 6), (15, 6, 0), (25, 6)], 25); s.wall(100, 36, 20); s.tree(146, 22); s.tree(156, 16)
def bridge_castle(s):  # castle on a rock, a long bridge leaves it
    s.arches(96, 80, 40, 18, 7); s.hill([(0, 30), (30, 44), (92, 46), (108, 22), (116, 0)], 2)
    s.wall(14, 82, 24, 42); s.tower(10, 17, 44, 'flat', [(7, 12), (7, 26, 0)], 40); s.tower(38, 14, 62, 'roof', [(6, 10), (6, 28), (6, 42, 0)], 42)
    s.tower(60, 20, 72, 'flag', [(5, 12), (13, 12), (9, 32), (9, 48, 0)], 42); s.tower(86, 14, 42, 'roof', [(6, 10), (6, 24, 0)], 40)
def bridge_gate(s):  # the gate house at the other end
    s.arches(110, 66, 30, 14, 6); s.wall(0, 40, 26); s.tower(36, 22, 64, 'flat', [(6, 14), (14, 14, 0), (10, 34)]); s.wall(56, 32, 48); s.tower(84, 24, 72, 'roof', [(6, 14), (15, 14), (10, 34, 0), (10, 50)], 0, 30)
    s.gate(62, 20, 30); s.win(66, H - 40); s.win(76, H - 40); s.tree(12, 44); s.tree(24, 36)
def ruin(s):         # fallen towers, a broken arch
    s.tower(6, 20, 56, 'broken', [(8, 28)], 0, 8); s.wall(24, 26, 24); s.tower(46, 24, 86, 'broken', [(6, 32, 0), (15, 30), (10, 52, 0)], 0, 16)
    s.tower(68, 34, 34, 'broken', (), 0, -4); s.tower(100, 18, 66, 'broken', [(8, 30, 0), (8, 44)], 0, 20); s.arches(118, 34, 34, 22, 6)
    s.hill([(60, 0), (76, 12), (96, 9), (112, 0)], 4); s.tree(140, 30, 0, True); s.hill([(126, 0), (140, 6), (156, 0)], 6)
def lone_tower(s):   # one very tall tower that still stands
    s.hill([(30, 0), (60, 14), (120, 18), (150, 0)], 7); s.tower(78, 26, 96, 'flag', [(6, 14), (16, 14), (11, 34), (6, 54, 0), (16, 54), (11, 74, 0)], 14)
    s.tower(66, 12, 58, 'roof', [(5, 10), (5, 30, 0)], 14); s.wall(104, 22, 22, 14); s.house(16, 30, 16, 14, 4, [(6, 5), (20, 5, 0)], 6); s.tree(52, 26); s.tree(140, 28, 4, True)
def cliff(s):        # castle high on a cliff
    s.hill([(0, 66), (40, 70), (96, 64), (112, 40), (122, 34), (136, 8), (146, 0)], 9)
    s.wall(4, 88, 20, 62); s.tower(20, 15, 44, 'roof', [(6, 10), (6, 26, 0)], 62); s.tower(46, 22, 52, 'flag', [(5, 12), (14, 12), (10, 30)], 62); s.tower(76, 15, 38, 'flat', [(6, 10), (6, 22, 0)], 60)
    s.tower(110, 10, 26, 'roof', [(4, 8)], 34); s.tree(130, 16, 8)
def village(s):      # small houses at the foot
    s.house(8, 32, 20, 17, 2, [(6, 7), (22, 7, 0)], 22); s.tower(48, 16, 48, 'roof', [(7, 8, 1, 5), (7, 26, 0)], 0, 30); s.house(62, 34, 17, 16, 3, [(6, 6), (15, 6), (25, 6, 0)], 7)
    s.house(100, 26, 22, 18, 0, [(6, 8, 0), (16, 8)], 17); s.house(130, 24, 15, 13, 4, [(10, 4)]); s.tree(42, 24); s.tree(98, 20); s.tree(160, 18)
def spires(s):       # a bundle of slim towers
    s.wall(0, 130, 28); s.tower(8, 13, 62, 'roof', [(5, 12), (5, 32, 0)], 0, 26); s.tower(28, 11, 84, 'roof', [(4, 12), (4, 34)], 0, 28); s.tower(46, 13, 70, 'roof', [(5, 12, 0), (5, 28)], 0, 24)
    s.tower(66, 16, 104, 'roof', [(7, 12), (7, 30), (7, 52, 0), (7, 70)], 0, 36); s.tower(90, 12, 78, 'roof', [(5, 12), (5, 36, 0)], 0, 26); s.tower(110, 14, 56, 'roof', [(6, 12), (6, 30)], 0, 28); s.arches(82, 10, 60, 8, 1, 0, 4); s.gate(50, 14, 20)
def observatory(s):  # round domes and a telescope
    s.wall(0, 60, 24); s.tower(16, 22, 40, 'dome', [(6, 12), (14, 12, 0)]); s.shape(s.line(94, H - 92, 116, H - 110, 5)); s.tower(62, 48, 66, 'dome', [(10, 14), (22, 14), (34, 14, 0), (10, 36, 0), (22, 36), (34, 36)])
    s.tower(118, 14, 44, 'dome', [(6, 12), (6, 28, 0)]); s.wall(108, 14, 24); s.wall(130, 24, 18); s.gate(78, 16, 20)
def mill(s):         # windmill and farm
    m, y = 92, H - 66
    s.shape({(x, H - 1 - j) for j in range(60) for x in range(round(78 + j * .09), round(107 - j * .09))}); s.tower(82, 21, 2, 'roof', (), 60, 16); s.win(88, H - 50); s.win(95, H - 34, 0); s.win(88, H - 22)
    for a in (.42, .42 + math.pi / 2, .42 + math.pi, .42 + 3 * math.pi / 2):
        c, q = math.cos(a), math.sin(a); s.shape(s.line(m, y, round(m + c * 34), round(y + q * 34)) | {(round(m + c * d - q * e), round(y + q * d + c * e)) for d in range(9, 34) for e in range(0, 8) if d % 4 != 0 and e % 4 != 3}, False, ROOF)
    s.house(14, 40, 18, 18, 0, [(7, 6), (18, 6), (30, 6, 0)], 29); s.house(120, 26, 15, 13, 5, [(7, 4), (17, 4, 0)]); s.tree(62, 28); s.tree(6, 30); s.tree(154, 18)
    for x in range(110, 122, 3): s.shape(s.line(x, H - 6, x, H - 13), False)
def broad(s):        # a wide castle in three steps
    s.tower(12, 22, 48, 'flat', [(6, 12), (14, 12, 0)]); s.wall(30, 40, 32); s.wall(56, 46, 60); s.tower(48, 16, 84, 'flat', [(7, 12), (7, 34), (7, 52, 0)]); s.tower(72, 18, 100, 'flag', [(4, 12), (11, 12), (8, 34)]); s.tower(98, 15, 74, 'roof', [(6, 10), (6, 32), (6, 50, 0)])
    s.wall(110, 44, 26); s.tower(146, 12, 36, 'flat', [(5, 10)]); s.gate(66, 22, 30)
def lighthouse(s):   # lighthouse on the rocks
    s.hill([(0, 10), (40, 16), (66, 26), (110, 28), (130, 10), (150, 4), (176, 0)], 11)
    s.shape({(x, H - 27 - j) for j in range(72) for x in range(round(80 + j * .07), round(103 - j * .07))}); s.win(90, H - 84); s.win(90, H - 62, 0); s.win(90, H - 44)
    s.shape({(x, H - 99 - j) for x in range(81, 102) for j in range(3)}); s.tower(86, 11, 9, 'roof', (), 101, 9)
    for l in (s.li[0], s.im): rect(l, 88, H - 109, 7, 7, rgb('#ffcf7d'))
    rect(s.im, 91, H - 109, 1, 7, D); rect(s.li[0], 91, H - 109, 1, 7, rgb('#f58a2a'))
    s.house(40, 32, 15, 14, 18, [(6, 5), (15, 5), (24, 5, 0)], 6); s.house(8, 22, 12, 11, 12, [(9, 4)])
def harbour(s):      # sea fort with a ship in front
    s.tower(8, 20, 56, 'flat', [(6, 14), (6, 32, 0)]); s.wall(26, 52, 36); s.tower(40, 14, 74, 'roof', [(6, 10), (6, 30), (6, 46, 0)]); s.tower(66, 20, 52, 'flag', [(5, 12), (13, 12, 0), (9, 30)]); s.gate(50, 12, 16)
    hull = {(x, H - 6 - j) for j in range(14) for x in range(98 - j // 2 + 4, 150 + j)}; hull |= {(x, H - 20 - j) for j in range(7) for x in range(95, 110)}; s.shape(hull, False)
    for x, t in ((112, 62), (134, 52)):
        px = s.line(x, H - 20, x, H - t - 18, 2)
        for y0, half, hh in ((t + 10, 9, 12), (t - 8, 12, 15)): px |= {(x + i, H - y0 + j) for j in range(hh) for i in range(-half + (j == 0) , half + 2 - (j == 0)) if y0 - j > 22}
        s.shape(px, False, ROOF)
    s.shape(s.line(162, H - 18, 174, H - 28), False)
    for x in (112, 122, 132, 142): s.win(x, H - 15, 1, 2)
def camp(s):         # army camp: tents, a siege tower, a catapult
    s.tent(4, 34, 30); s.tent(34, 28, 23)
    s.shape({(x, H - 6 - j) for j in range(78) for x in range(round(64 + j * .08), round(96 - j * .08))}); 
    for j in (20, 38, 56): rect(s.im, 65 + j // 10, H - 8 - j, 28 - j // 5, 1, RIM2)
    s.win(74, H - 76, 1, 5); s.win(84, H - 76, 1, 5); s.win(79, H - 54, 0); s.win(79, H - 36); B.merlons(s.im, 71, H - 86, 18, 1)
    for x in (64, 90): s.shape({(x + i, H - 8 + j) for i in range(-5, 6) for j in range(-5, 6) if i * i + j * j < 27}, False)
    for k in range(13): put(s.im, 80, H - 90 - k, RIM2)
    s.flags.append((80, 102)); s.tent(98, 28, 24)
    s.shape(s.line(130, H - 8, 142, H - 32, 2) | s.line(154, H - 8, 142, H - 32, 2) | s.line(128, H - 9, 158, H - 9, 2), False); s.shape(s.line(122, H - 20, 164, H - 48, 2) | {(120 + i, H - 21 + j) for i in range(7) for j in range(8)}, False)
def fortress(s):     # long walls against the army
    s.tower(4, 18, 72, 'flat', [(8, 14), (8, 34, 0)]); s.wall(20, 90, 46); s.tower(30, 20, 92, 'roof', [(5, 12), (13, 12), (9, 32), (9, 52, 0)], 0, 30); s.tower(62, 18, 66, 'flat', [(8, 12), (8, 30)]); s.tower(98, 24, 84, 'flat', [(6, 14), (16, 14), (11, 34, 0), (11, 52)])
    s.wall(120, 34, 38); s.tower(148, 14, 50, 'flat', [(6, 12)]); s.gate(80, 17, 28)
def cathedral(s):    # two unequal spires and a round window
    s.house(6, 44, 38, 20, 0, [(8, 10, 1, 9), (18, 10, 0, 9), (28, 10, 1, 9)])
    s.tower(48, 19, 84, 'roof', [(5, 14, 1, 8), (12, 14, 1, 8), (8, 40, 0, 8)], 0, 44); s.house(64, 32, 58, 20); s.tower(94, 19, 70, 'roof', [(5, 14, 1, 8), (12, 14, 0, 8), (8, 36, 1, 8)], 0, 34)
    c = rgb('#ffcf7d'), rgb('#f58a2a'), rgb('#7a3110')
    for i in range(-7, 8):
        for j in range(-7, 8):
            d = math.hypot(i, j)
            if d < 7.4:
                k = D if d > 6.2 else c[2] if i == 0 or j == 0 or abs(i) == abs(j) else c[0] if d < 4 else c[1]
                put(s.im, 80 + i, H - 46 + j, k)
                if d <= 6.2: put(s.li[1], 80 + i, H - 46 + j, k)
    s.gate(73, 15, 20); s.house(112, 22, 24, 12, 2, [(9, 8, 1, 6)])
def graves(s):       # a chapel and old graves
    s.house(64, 34, 26, 20, 0, [(7, 9, 1, 7), (24, 9, 0, 7)]); s.tower(74, 13, 58, 'roof', [(5, 10, 1, 6), (5, 30, 0)], 0, 26); s.gate(74, 13, 15)
    for x, h in ((106, 13), (118, 9), (130, 15), (143, 8), (34, 12), (48, 9)):
        s.shape({(x + i, H - 4 - j) for i in range(7) for j in range(h) if not (j == h - 1 and i in (0, 6))} | ({(x + 3, H - 4 - h - j) for j in range(5)} | {(x + i, H - 6 - h) for i in range(1, 6)} if h > 12 else set()), False)
    s.tree(20, 52, 0, True); s.tree(156, 30, 0, True)
    for x in range(0, 60, 4): s.shape(s.line(x, H - 5, x, H - 17), False)
    s.shape(s.line(0, H - 14, 60, H - 14), False)
def mountain(s):     # a citadel that climbs up a mountain
    s.hill([(0, 88), (18, 96), (34, 74), (62, 58), (84, 36), (112, 24), (136, 8), (160, 0)], 13)
    s.tower(10, 18, 34, 'flag', [(5, 10), (11, 10)], 88); s.wall(26, 24, 14, 74); s.tower(44, 15, 40, 'roof', [(6, 10), (6, 24, 0)], 62); s.wall(58, 22, 14, 48); s.tower(76, 18, 48, 'flat', [(8, 12), (8, 28)], 36); s.wall(92, 24, 14, 24); s.tower(112, 15, 40, 'roof', [(6, 10), (6, 24, 0)], 18); s.gate(96, 11, 9, 20)
def aqueduct(s):     # an old aqueduct in two storeys with a tower
    s.arches(0, 176, 32, 20, 7); s.arches(0, 150, 24, 13, 7, 32, 5); s.tower(70, 26, 92, 'flat', [(7, 14), (16, 14), (12, 34, 0), (12, 52), (12, 70, 0)]); s.tree(36, 22); s.tree(120, 18); s.tower(77, 12, 16, 'roof', [(5, 6)], 95, 16)

SCENES = [('castle1', keep, watch), ('castle2', bridge_castle, bridge_gate), ('castle3', ruin, lone_tower), ('castle4', cliff, village), ('castle5', spires, observatory),
          ('castle6', mill, broad), ('castle7', lighthouse, harbour), ('castle8', camp, fortress), ('castle9', cathedral, graves), ('castle10', mountain, aqueduct)]
TITLE = {keep: 'a huge keep', watch: 'a lonely watchtower', bridge_castle: 'a castle with a long bridge', bridge_gate: 'the gate house at the other end', ruin: 'a ruin', lone_tower: 'one tall tower', cliff: 'a castle on a cliff', village: 'a village',
         spires: 'slim towers', observatory: 'an observatory', mill: 'a windmill', broad: 'a wide castle', lighthouse: 'a lighthouse', harbour: 'a sea fort with a ship', camp: 'an army camp', fortress: 'a fortress', cathedral: 'a cathedral', graves: 'a chapel with graves', mountain: 'a citadel on a mountain', aqueduct: 'an aqueduct'}
BOX = 70                                           # height of the strip the flags wave in, also the distance of their four frames

CSS = '''/* Page background "%(name)s": %(left)s on the left, %(right)s on the right. Written by art/castles.py, change it there.
   .pattern = sky, fire, smoke, far skyline.  .glow = the two places, their lights, their flags. */
.pattern,.glow{--s:3; /* size of one art pixel */
  --l:min(0px,50vw - 815px); --r:min(0px,50vw - 825px)} /* the high towers stay beside the page, not behind it */
@media (max-width:999px){ .pattern,.glow{--s:2;--l:-190px;--r:-184px} }
@media (min-width:2200px){ .pattern,.glow{--s:4} }
.pattern{inset:0;background:
  radial-gradient(60%% 46%% at 50%% 104%%,rgba(255,96,28,.27),rgba(255,80,24,.10) 48%%,transparent 74%%),
  radial-gradient(38%% 32%% at 16%% 2%%,rgba(255,90,31,.10),transparent 70%%),var(--bg)}
.pattern::before{inset:0 0 0 calc(-256px*var(--s));background:url(castles-smoke.webp) 0 34%%/calc(256px*var(--s)) auto repeat-x;animation:bgSmoke 150s linear infinite}
.pattern::after{inset:auto 0 0;height:calc(70px*var(--s));background:url(castles-far.webp) %(far)s 100%%/calc(480px*var(--s)) auto repeat-x}
.glow{inset:auto 0 0;height:calc(150px*var(--s));
  background:url(%(name)s-left.webp) left var(--l) bottom/calc(176px*var(--s)) auto no-repeat,url(%(name)s-right.webp) right var(--r) bottom/calc(176px*var(--s)) auto no-repeat}
.glow::before{inset:0;background:url(%(name)s-left-lit.webp) left var(--l) bottom/calc(176px*var(--s)) auto no-repeat,url(%(name)s-right-lit.webp) right var(--r) bottom/calc(176px*var(--s)) auto no-repeat,
  radial-gradient(50%% 58%% at 50%% 110%%,rgba(255,110,34,.13),transparent 72%%);animation:bgPulse 5s ease-in-out infinite alternate}
%(flags)s@keyframes bgSmoke{to{transform:translateX(calc(256px*var(--s)))}}
@keyframes bgPulse{from{opacity:1}to{opacity:.6}}
'''
def css(name, left, right, lf, rf, k):
    fl = [('left', 'l', u + 1, t) for u, t in lf] + [('right', 'r', u - 16, t) for u, t in rf]; out = ''
    if fl:
        top = max(t for *_, t in fl); at = lambda y: ','.join(f'{e} calc(var(--{v}) + {u}px*var(--s)) top calc({top - t - y}px*var(--s))' for e, v, u, t in fl)
        assert all(top - t + 11 <= BOX for *_, t in fl), name
        out = f'''.glow::after{{left:0;right:0;bottom:calc({top - BOX}px*var(--s));height:calc({BOX}px*var(--s));
  background:url(castle-flags.webp) 0 0/calc(16px*var(--s)) auto no-repeat{',url(castle-flags.webp) 0 0/calc(16px*var(--s)) auto no-repeat' * (len(fl) - 1)};background-position:{at(0)};animation:bgFlag 1s steps(4) infinite}}
@keyframes bgFlag{{to{{background-position:{at(4 * BOX)}}}}}
'''
    with open(os.path.join(B.OUT, name + '.css'), 'w', encoding='utf-8', newline='\n') as f: f.write(CSS % dict(name=name, left=TITLE[left], right=TITLE[right], far=f'{(k * 37) % 100}%', flags=out))
if __name__ == '__main__':
    small = Image.open(os.path.join(B.OUT, 'castle-flag.webp')).convert('RGBA'); fl = new(16, 4 * BOX)
    for f in range(4): fl.paste(small.crop((0, f * 11, 16, f * 11 + 11)), (0, f * BOX))
    B.save(fl, 'castle-flags')
    for k, (name, left, right) in enumerate(SCENES, 1):
        sides = []
        for i, place in enumerate((left, right)): s = Side(k * 10 + i); place(s); sides.append(s.done(f'{name}-{"right" if i else "left"}', i == 1))
        css(name, left, right, *sides, k)
    print('all pictures', B.total, 'bytes')
