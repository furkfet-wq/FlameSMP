# Draws the ten patterns for the store page, store1 to store10 (made after the very first background "flames": small faint
# flames that drift over the page), and writes their stylesheets.      py -3.12 -X utf8 art/store.py assets/bg
import os, random, sys
from PIL import Image, ImageDraw
from backgrounds import OUT, new, rgb, save, stamp

# the flame of the first background, as points; x -12 to 12, y -18 to 14
def curve(a, b, c, d, n=24):
    return [tuple((1-t)**3*a[i] + 3*(1-t)**2*t*b[i] + 3*(1-t)*t*t*c[i] + t**3*d[i] for i in (0, 1)) for t in (k/n for k in range(n + 1))]
SHAPE = (curve((0, -18), (7, -11), (12, -6), (12, 2)) + curve((12, 2), (12, 8.6), (6.6, 14), (0, 14)) + curve((0, 14), (-6.6, 14), (-12, 8.6), (-12, 2))
         + curve((-12, 2), (-12, -4), (-9, -7), (-6, -9)) + curve((-6, -9), (-6, -5), (-4, -2), (-2, -2)) + curve((-2, -2), (-2, -9), (-1, -13), (0, -18)))
SMALL = curve((2, -18), (3, -11), (10, -5), (10, 4)) + curve((10, 4), (10, 10), (6, 14), (0, 14)) + curve((0, 14), (-6, 14), (-10, 10), (-10, 4)) + curve((-10, 4), (-10, -4), (-1, -8), (2, -18)) # too small for the notch
def flame(h, pal, flip=False):
    """a flame h art pixels high: pal = outside, middle, heart"""
    k = 8; w = round(h * .75) | 1; big = Image.new('L', (w * k, h * k)); im = new(w, h)
    for part, (size, c) in enumerate(((1, pal[0]), (.66, pal[1]), (.36, pal[2]))):
        if h < 9 and part == 2: break
        m = big.copy(); s = h / 32 * size
        ImageDraw.Draw(m).polygon([((w / 2 + x * s) * k, (h - (.0 if part == 0 else h * .07) + (y - 14) * s) * k) for x, y in (SHAPE if h > 12 else SMALL)], fill=255)
        m = m.resize((w, h), Image.Resampling.BOX)
        for y in range(h):
            for x in range(w):
                if m.getpixel((x, y)) > 127: im.putpixel((x, y), c)
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else im
def pal(*c): return [rgb(x) for x in c]
def middle(im, it, cx, cy): stamp(im, it, cx - it.width // 2, cy - it.height // 2)

def calm(cs):
    """darker until grey text on top of it stays readable (contrast 4.5)"""
    def light(c): return sum(w * ((v / 255 + .055) / 1.055) ** 2.4 for w, v in zip((.2126, .7152, .0722), c))
    fire = len(cs) == 3 and light(cs[0]) < light(cs[1]) < light(cs[2]) # a flame: keep the heart the brightest, and orange instead of olive
    if fire: cs = [cs[0], cs[1], tuple(round(p * .8 + q * .2) for p, q in zip(cs[1], cs[2]))]
    out = []
    for c, most in zip(cs, (.0135, .021, .031) if fire else (.029,) * 3):
        while light(c) > most: c = tuple(int(v * .97) for v in c[:3]) + (255,)
        out.append(c)
    return out
HOT = pal('#9c3d14', '#dd7424', '#ffc46a')

# ---------------------------------------------------------------- store1: coins with a flame, big and small, some light up
def coins():
    W, H = 160, 160; r = random.Random(4); im = new(W, H); lit = [new(W, H), new(W, H)]
    spots = [(22, 24, 12), (74, 14, 8), (120, 34, 15), (48, 62, 15), (98, 74, 9), (146, 82, 11), (18, 100, 8), (70, 112, 12), (118, 122, 13), (28, 142, 10), (152, 138, 7)]
    for i, (cx, cy, rad) in enumerate(spots):
        coin = new(rad * 2 + 1, rad * 2 + 1)
        for y in range(rad * 2 + 1):
            for x in range(rad * 2 + 1):
                d = ((x - rad) ** 2 + (y - rad) ** 2) ** .5
                if d <= rad + .3: coin.putpixel((x, y), rgb('#33201a') if d > rad - .8 else rgb('#1d1614') if d > rad - 1.9 else rgb('#241a17'))
        middle(im, coin, cx, cy); h = round(rad * 1.25); flip = r.random() < .5
        middle(im, flame(h, calm(pal('#3c231a', '#54301f', '#6e3a1e')), flip), cx, cy)
        if i in (0, 4, 8): middle(lit[0], flame(h, HOT, flip), cx, cy)
        if i in (3, 5, 9): middle(lit[1], flame(h, HOT, flip), cx, cy)
    save(im, 'store1'); save(lit[0], 'store1-lit-1'); save(lit[1], 'store1-lit-2')

# ---------------------------------------------------------------- store2: loose flames that rise, bright below, gone at the top
def rising():
    r = random.Random(9)
    for name, (W, H), n, (lo, hi), gap, colours in (
            ('store2-far', (128, 128), 13, (7, 10), 26, [pal('#33201a', '#45291d', '#45291d'), pal('#2c1c18', '#3b241b', '#3b241b')]),
            ('store2-near', (192, 160), 9, (15, 24), 48, [pal('#4d2417', '#77381a', '#a65522'), pal('#452118', '#69301a', '#8f471e'), pal('#4a1d1a', '#702a1e', '#9a4424')])):
        im = new(W, H); at = []; tries = 0
        while len(at) < n and tries < 20000:
            tries += 1; x, y = r.randrange(W), r.randrange(H)
            if all(min(abs(x-a), W-abs(x-a)) ** 2 + min(abs(y-b), H-abs(y-b)) ** 2 > gap ** 2 for a, b in at): at.append((x, y))
        for x, y in at: middle(im, flame(r.randint(lo, hi), r.choice(colours), r.random() < .5), x, y)
        print(name, len(at), 'flames'); save(im, name)

# ---------------------------------------------------------------- store3: the shields of the four ranks, each with its flame
def shields():
    def shield(h, edge, face, fl):
        w = round(h * .8) | 1; im = new(w, h); mid = w // 2
        def half(y): return mid - (y == 0) if y < h * .45 else round(mid * max(0, 1 - ((y - h * .45) / (h * .55)) ** 1.8))
        for y in range(h):
            a = half(y); b = half(y + 1) if y + 1 < h else -1
            for x in range(-a, a + 1): im.putpixel((mid + x, y), edge if abs(x) >= a or y == 0 or abs(x) > b else face)
        f = flame(round(h * .55), fl); stamp(im, f, mid - f.width // 2, round(h * .15)); return im
    dim = [(pal('#4a3420', '#1f1814'), pal('#4d331d', '#66451f', '#7d5826')), (pal('#4a2a1a', '#1f1613'), pal('#4f2817', '#6b371b', '#854a20')),
           (pal('#47202a', '#1e1416'), pal('#4c1f2a', '#672a34', '#823a3c')), (pal('#37224a', '#19141e'), pal('#3a2350', '#4f306b', '#674186'))]
    hot = [(pal('#ffbf5a', '#33220f'), pal('#d98a24', '#ffbf4a', '#fff0b8')), (pal('#ff8a3a', '#331a0d'), pal('#d9561a', '#ff8a30', '#ffd890')),
           (pal('#f0527a', '#330f1a'), pal('#c42a52', '#f0527a', '#ffc0c8')), (pal('#a865e8', '#1f1030'), pal('#7a3ac4', '#a865e8', '#e4c8ff'))]
    W, H = 176, 176; im = new(W, H); lit = [new(W, H), new(W, H)]; order = [0, 2, 1, 3, 3, 1, 2, 0, 1, 3, 0, 2, 2, 0, 3, 1]
    for i, k in enumerate(order):
        row = i // 4; cx = (i % 4) * 44 + 22 + (22 if row % 2 else 0); cy = row * 44 + 22; h = (22, 17)[(i + row) % 2]
        middle(im, shield(h, *calm(dim[k][0]), calm(dim[k][1])), cx, cy)
        if i in (0, 5, 10, 15): middle(lit[0], shield(h, *hot[k][0], hot[k][1]), cx, cy)
        if i in (2, 7, 8, 13): middle(lit[1], shield(h, *hot[k][0], hot[k][1]), cx, cy)
    save(im, 'store3'); save(lit[0], 'store3-lit-1'); save(lit[1], 'store3-lit-2')

# ---------------------------------------------------------------- the other seven: one tile, some things on it light up in turn
def tile(name, W, H, things):
    """things = (draw, x, y, 0 or 1 = lights up with that group, None = never); draw(colours) gives the picture, colours is calm or as it is"""
    im = new(W, H); lit = [new(W, H), new(W, H)]
    for draw, x, y, g in things:
        middle(im, draw(calm), x, y)
        if g is not None: middle(lit[g], draw(lambda c: c), x, y)
    save(im, name); save(lit[0], name + '-lit-1'); save(lit[1], name + '-lit-2')
def sprite(rows, colours, fl=None, at=None, h=0):
    """a small picture from letters, with a flame h high set into it, its foot on the point at"""
    rows = rows.split(); im = new(max(map(len, rows)), len(rows))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.': im.putpixel((x, y), colours['abcd'.index(c)])
    if fl: f = flame(h, fl); im.alpha_composite(f, (at[0] - f.width // 2, at[1] - h + 1))
    return im
FIRE = pal('#a8431a', '#e07a28', '#ffd07a'); SOUL = pal('#14707a', '#2ab4b8', '#b0fff0'); PURPLE = pal('#6a2aa8', '#a860f0', '#ecd0ff'); PINK = pal('#a82450', '#f0527a', '#ffc8d4')
def spread(W, H, n, gap, seed):
    r = random.Random(seed); at = []
    for _ in range(40000):
        if len(at) == n: break
        x, y = r.randrange(W), r.randrange(H)
        if all(min(abs(x-a), W-abs(x-a)) ** 2 + min(abs(y-b), H-abs(y-b)) ** 2 > gap ** 2 for a, b in at): at.append((x, y))
    return at, r

def lanterns():
    rows = '....bbb.... ...b...b... ...b...b... ....bbb.... ..aaaaaaa.. .aaaaaaaaa. aaaaaaaaaaa .a.......a. .a.......a. .a.......a. .a.......a. .a.......a. .a.......a. .a.......a. .a.......a. .a.......a. aaaaaaaaaaa .bbbbbbbbb.'
    draw = lambda f: sprite(rows, f(pal('#5a4030', '#3c2c24')), f(FIRE), (5, 15), 9)
    at, r = spread(160, 160, 13, 34, 5); tile('store4', 160, 160, [(draw, x, y, (0, None, 1, None)[i % 4]) for i, (x, y) in enumerate(at)])
def souls():
    at, r = spread(176, 160, 15, 31, 21)
    def one(h, c, flip): return lambda f: flame(h, f(c), flip)
    tile('store5', 176, 160, [(one(r.randint(13, 22), SOUL if i % 2 else FIRE, r.random() < .5), x, y, (0, 1, None, None, 1, 0)[i % 6]) for i, (x, y) in enumerate(at)])
def honeycomb():
    W, H = 168, 144; things = []; cell = 28; side = 24 # 6 x 6 cells
    def hexa(f, fl):
        im = new(29, 33); c = f(pal('#4a2a1c'))[0]; d = ImageDraw.Draw(im); d.polygon([(14, 0), (28, 8), (28, 24), (14, 32), (0, 24), (0, 8)], outline=c)
        if fl: x = flame(17, f(fl)); im.alpha_composite(x, (14 - x.width // 2, 7))
        return im
    r = random.Random(3)
    for j in range(6):
        for i in range(6):
            fl = FIRE if (i * 2 + j * 3) % 5 in (0, 2) else None
            things.append(((lambda fl: lambda f: hexa(f, fl))(fl), i * cell + (cell // 2 if j % 2 else 0), j * side, r.choice((0, 1, None)) if fl else None))
    tile('store6', W, H, things)
def shards():
    gem = '....aaa.... ...abbca... ..abbbcca.. ..abbbcca.. .abbbbccca. .abbbbccca. abbbbbcccca abbbbbcccca abbbbbcccca abbbbbcccca .abbbbccca. .abbbbccca. ..abbbcca.. ..abbbcca.. ...abbca... ....aba.... .....a.....'
    a = lambda f: sprite(gem, f(pal('#7a3cc0', '#3a1c5c', '#2a1444')), f(PURPLE), (5, 12), 9)
    b = lambda f: flame(17, f(FIRE))
    W = H = 168; tile('store7', W, H, [(a if (i + j) % 2 else b, i * 42 + (21 if j % 2 else 0) + 10, j * 42 + 20, {0: 0, 3: 1}.get((i * 3 + j * 2) % 6)) for j in range(4) for i in range(4)])
def bricks():
    W, H = 192, 144; r = random.Random(8); things = []
    def brick(fl, tone):
        def draw(f):
            im = new(47, 23); face, light, dark = f(pal(*tone)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 46, 22), fill=face); d.line((0, 0, 46, 0), fill=light); d.line((0, 0, 0, 22), fill=light); d.line((0, 22, 46, 22), fill=dark); d.line((46, 0, 46, 22), fill=dark)
            if fl: x = flame(16, f(fl)); im.alpha_composite(x, (23 - x.width // 2, 3))
            return im
        return draw
    for j in range(6):
        for i in range(4):
            fl = FIRE if (i + j * 2) % 4 == 0 or (i, j) in ((3, 2), (1, 5)) else None
            things.append((brick(fl, r.choice((('#1b1716', '#221c1a', '#121111'), ('#1d1816', '#251e1b', '#131111'), ('#191615', '#201b19', '#111010')))), i * 48 + 24 + (24 if j % 2 else 0), j * 24 + 12, r.choice((0, 1)) if fl else None))
    tile('store8', W, H, things)
def torches():
    rows = '..aaa.. ..abb.. ..aab.. ..aab.. ..aab.. ..aab.. ..aab.. ..aab.. ..aab.. ..aab..'
    def one(c):
        def draw(f):
            im = new(13, 26); im.alpha_composite(sprite(rows, f(pal('#4a3220', '#33241a'))), (3, 15)); x = flame(15, f(c)); im.alpha_composite(x, (6 - x.width // 2, 1)); return im
        return draw
    W, H = 180, 168; tile('store9', W, H, [(one((FIRE, FIRE, SOUL, FIRE, PINK)[(i + j * 2) % 5]), i * 36 + 18 + (18 if j % 2 else 0), j * 42 + 21, {0: 0, 2: 1, 5: 0, 7: 1}.get((i * 2 + j * 3) % 8)) for j in range(4) for i in range(5)])
def strings():
    """flames on strings: every second string goes up, the others go down"""
    r = random.Random(6)
    for name, off in (('store10-up', 0), ('store10-down', 48)):
        im = new(96, 160); line = calm(pal('#33221b'))[0]
        for y in range(160): im.putpixel((off + 24, y), line) if y % 4 < 2 else None
        for k in range(4): middle(im, flame((21, 14, 17, 11)[k], calm((FIRE, PINK, FIRE, FIRE)[k]), k % 2 == 1), off + 24, k * 40 + 20)
        save(im, name)

PHONE = '@media (max-width:999px){ .pattern,.glow{--s:%s} }\n@media (min-width:2200px){ .pattern,.glow{--s:%s} }\n'
def lit_css(name, text, w, h, dx, dy, secs, glow, phone='2', wide='4'):
    """one drifting layer and two layers on top of it that light up in turn"""
    x, y = f'calc({w}px*var(--s))', f'calc({h}px*var(--s))'
    return (f'/* Page background "{name}": {text} Written by art/store.py, change it there. */\n'
            f'.pattern,.glow{{--s:3; /* size of one art pixel */ --w:{x};--h:{y}}}\n' + PHONE % (phone, wide) +
            f'.pattern{{inset:0;overflow:hidden;background:{glow},var(--bg)}}\n'
            '/* the lit ones only beside the page: behind the grey text they would be too bright */\n'
            '.glow{inset:0;overflow:hidden;-webkit-mask:var(--m);mask:var(--m);--m:linear-gradient(90deg,#000 calc(50% - 470px),transparent calc(50% - 400px) calc(50% + 400px),#000 calc(50% + 470px))}\n@media (max-width:999px){ .glow{display:none} }\n'
            f'.pattern::before,.glow::before,.glow::after{{inset:calc(-1*var(--h)) calc(-1*var(--w));background:url({name}.webp) 0 0/var(--w) var(--h);animation:flDrift {secs}s linear infinite}}\n'
            f'.glow::before,.glow::after{{opacity:0;background-image:url({name}-lit-1.webp);animation:flDrift {secs}s linear infinite,flLit 11s ease-in-out infinite}}\n'
            f'.glow::after{{background-image:url({name}-lit-2.webp);animation-delay:0s,-5.5s}}\n'
            f'@keyframes flDrift{{to{{transform:translate({dx},{dy})}}}}\n@keyframes flLit{{0%,50%,100%{{opacity:0}}20%,30%{{opacity:.6}}}}\n')
def write(name, css):
    with open(os.path.join(OUT, name + '.css'), 'w', encoding='utf-8', newline='\n') as f: f.write(css)

if __name__ == '__main__':
    coins(); rising(); shields(); lanterns(); souls(); honeycomb(); shards(); bricks(); torches(); strings()
    warm = 'radial-gradient(38% 32% at 18% 6%,rgba(255,90,31,.13),transparent 70%),radial-gradient(36% 32% at 88% 80%,rgba(220,36,88,.09),transparent 70%)'
    write('store1', lit_css('store1', 'coins with a flame in many sizes, drifting up, some of them light up.', 160, 160, 'var(--w)', 'calc(-1*var(--h))', 130, warm))
    write('store3', lit_css('store3', 'the shields of the four ranks, drifting sideways, some of them light up.', 176, 176, 'calc(-1*var(--w))', '0', 110, warm))
    write('store2', '/* Page background "store2": loose flames that rise, bright below and gone at the top. Written by art/store.py, change it there. */\n'
        '.pattern,.glow{--s:3} /* size of one art pixel */\n' + PHONE % ('2', '4') +
        '.pattern{inset:0;overflow:hidden;background:radial-gradient(38% 32% at 88% 84%,rgba(220,36,88,.10),transparent 70%),var(--bg)}\n'
        '.pattern::before{inset:0 0 calc(-128px*var(--s));background:url(store2-far.webp) 0 0/calc(128px*var(--s)) auto;animation:flFar 60s linear infinite}\n'
        '.pattern::after{inset:0 0 calc(-160px*var(--s));background:url(store2-near.webp) 50% 0/calc(192px*var(--s)) auto;animation:flNear 42s linear infinite}\n'
        '.glow{inset:0;background:linear-gradient(var(--bg) 10%,transparent 130%)}\n'
        '.glow::before{inset:0;background:radial-gradient(70% 42% at 50% 106%,rgba(255,96,28,.24),rgba(255,80,24,.08) 52%,transparent 76%);animation:flWarm 7s ease-in-out infinite alternate}\n'
        '@keyframes flFar{to{transform:translateY(calc(-128px*var(--s)))}}\n@keyframes flNear{to{transform:translateY(calc(-160px*var(--s)))}}\n@keyframes flWarm{from{opacity:.65}to{opacity:1}}\n')
    up, down, left, right = 'calc(-1*var(--h))', 'var(--h)', 'calc(-1*var(--w))', 'var(--w)'
    for name, text, w, h, dx, dy, secs in (
            ('store4', 'lanterns with a flame inside, floating up, some of them light up.', 160, 160, '0', up, 90),
            ('store5', 'orange and blue flames, drifting up to the left.', 176, 160, left, up, 130),
            ('store6', 'a honeycomb with a flame in some cells.', 168, 144, right, down, 140),
            ('store7', 'purple shards and flames in turn, drifting.', 168, 168, left, down, 130),
            ('store8', 'a dark brick wall with flames in some bricks, sliding slowly to the side.', 192, 144, left, '0', 130),
            ('store9', 'torches in orange, blue and pink, drifting to the side.', 180, 168, right, '0', 120)):
        write(name, lit_css(name, text, w, h, dx, dy, secs, warm))
    write('store10', '/* Page background "store10": flames on strings, every second string goes up and the others go down. Written by art/store.py, change it there. */\n'
        '.pattern,.glow{--s:3;--h:calc(160px*var(--s))} /* size of one art pixel */\n' + PHONE % ('2', '4') +
        '.pattern{inset:0;overflow:hidden;background:' + warm + ',var(--bg)}\n'
        '.pattern::before,.pattern::after{inset:calc(-1*var(--h)) 0;background:url(store10-up.webp) 50% 0/calc(96px*var(--s)) var(--h);animation:stUp 60s linear infinite}\n'
        '.pattern::after{background-image:url(store10-down.webp);animation:stDown 80s linear infinite}\n'
        '.glow{inset:0;background:radial-gradient(70% 42% at 50% 108%,rgba(255,96,28,.20),transparent 74%);animation:stWarm 7s ease-in-out infinite alternate}\n'
        '@keyframes stUp{to{transform:translateY(calc(-1*var(--h)))}}\n@keyframes stDown{to{transform:translateY(var(--h))}}\n@keyframes stWarm{from{opacity:.6}to{opacity:1}}\n')
