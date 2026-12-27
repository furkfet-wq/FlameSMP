"""Cuts the round Flame SMP logo out of its black square for the page background "logos" (assets/bg/logo.webp).
Run from the repository folder: py -3.12 art/background-logos.py   (needs Pillow, numpy, scipy)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from scipy.spatial import ConvexHull

im = Image.open('img/logo.webp').convert('RGB')
a = np.asarray(im).max(2) > 46
lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=2))
big = lab == np.argmax(ndimage.sum(a, lab, range(1, n + 1))) + 1   # the logo itself, without the small star in the corner
pts = np.argwhere(big & a)[:, ::-1]
hull = [tuple(int(v) * 4 for v in pts[i]) for i in ConvexHull(pts).vertices]
mask = Image.new('L', (im.width * 4, im.height * 4)); ImageDraw.Draw(mask).polygon(hull, fill=255)
mask = mask.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))
out = im.convert('RGBA'); out.putalpha(mask); out = out.crop(mask.getbbox())
k = 208 / max(out.size)
out.resize((round(out.width * k), round(out.height * k)), Image.LANCZOS).save('assets/bg/logo.webp', quality=86, method=6)
print(Image.open('assets/bg/logo.webp').size)
