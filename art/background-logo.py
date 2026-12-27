"""Draws assets/bg/logo-tile.webp for the page background "logo": the round Flame SMP logo, cut out of its black square,
twice on a 220 x 380 tile (staggered rows), saved at double size for sharp screens.
Run from the repository folder: py -3.12 art/background-logo.py   (needs Pillow, numpy, scipy)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from scipy.spatial import ConvexHull

W, H, SIZE = 220, 380, 62
im = Image.open('img/logo.webp').convert('RGB')
a = np.asarray(im).max(2) > 46
lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=2))
big = lab == np.argmax(ndimage.sum(a, lab, range(1, n + 1))) + 1   # the logo itself, without the small star in the corner
pts = np.argwhere(big & a)[:, ::-1]
hull = [tuple(int(v) * 4 for v in pts[i]) for i in ConvexHull(pts).vertices]
mask = Image.new('L', (im.width * 4, im.height * 4)); ImageDraw.Draw(mask).polygon(hull, fill=255)
mask = mask.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))
logo = im.convert('RGBA'); logo.putalpha(mask); logo = logo.crop(mask.getbbox())
k = SIZE * 2 / max(logo.size); logo = logo.resize((round(logo.width * k), round(logo.height * k)), Image.LANCZOS)
tile = Image.new('RGBA', (W * 2, H * 2))
for x, y in ((W / 4, H / 4), (W * 3 / 4, H * 3 / 4)):
    tile.alpha_composite(logo, (round(x * 2 - logo.width / 2), round(y * 2 - logo.height / 2)))
tile.save('assets/bg/logo-tile.webp', quality=88, method=6)
