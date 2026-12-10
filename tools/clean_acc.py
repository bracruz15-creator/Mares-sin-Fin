#!/usr/bin/env python3
"""Limpieza de sprites: elimina pared trasera de cinturones/fajines/cuerda, recorta correas a la altura del hombro,
vacía el interior del cuello de la capa y aplana el borde superior (interior oscuro) de botas/zapatos.
Escribe PNGs *_c.png en acc3/."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
def cut(name, out, mode, **k):
    im = Image.open(name).convert('RGBA'); W, H = im.size; a = np.asarray(im).copy()
    m = Image.new('L', (W, H), 255); d = ImageDraw.Draw(m)
    if mode == 'ring':   # borra por encima de una curva "sonrisa": centro mas bajo, lados mas altos
        yc, dr, x0, x1 = k['yc'], k['d'], k.get('x0', 0), k.get('x1', 1)
        pts = [(x0*W, 0)] + [(u*W, (yc-dr*(2*u-1)**2)*H) for u in np.linspace(x0, x1, 60)] + [(x1*W, 0)]
        d.polygon(pts, fill=0)
    elif mode == 'top':  # corta franja superior
        d.rectangle([0, 0, W, k['y']*H], fill=0)
    elif mode == 'ellipse':
        cx, cy, rx, ry = k['e']; d.ellipse([(cx-rx)*W, (cy-ry)*H, (cx+rx)*W, (cy+ry)*H], fill=0)
    elif mode == 'boots':  # aplana el borde superior de cada bota (pares: 2 mitades)
        n = k.get('n', 2); c0, b = k['c'], k.get('b', .03)
        for j in range(n):
            xa, xb = j/n, (j+1)/n
            pts = [(xa*W, 0)] + [((xa+(xb-xa)*u)*W, (c0+b*(1-(2*u-1)**2))*H) for u in np.linspace(0, 1, 40)] + [(xb*W, 0)]
            d.polygon(pts, fill=0)
    m = m.filter(ImageFilter.GaussianBlur(.8)); a[..., 3] = (a[..., 3].astype(float)*np.asarray(m)/255).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(out)
B = 'acc3/body_0%d.png'; O = 'acc3/body_%d_c.png'
cut(B%1, O%1, 'ring', yc=.27, d=.13)
cut(B%2, O%2, 'ring', yc=.26, d=.10)
cut(B%3, O%3, 'top', y=.10)
cut(B%4, O%4, 'ring', yc=.27, d=.10, x0=.2, x1=.82)
cut(B%5, O%5, 'ring', yc=.25, d=.12)
cut(B%6, O%6, 'top', y=.10)
cut(B%7, O%7, 'ring', yc=.37, d=.17)
cut(B%8, O%8, 'ellipse', e=(.47,.17,.17,.09))
S = 'acc3/shoe_0%d.png'; SO = 'acc3/shoe_%d_c.png'
for i, c in zip(range(1, 9), [.12, .08, .06, 0, .13, .06, 0, 0]):
    cut(S%i, SO%i, 'boots', c=c, b=.03) if c else Image.open(S%i).save(SO%i)
