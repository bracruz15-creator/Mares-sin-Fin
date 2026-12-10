#!/usr/bin/env python3
"""Trocea hojas 4x2 de accesorios -> PNG individuales con alfa limpio (fondo crema -> transparente).
Detecta cada pieza por componentes conexas (no por celdas fijas, para no cortar plumas/alas).
uso: python3 sheets.py hoja.jpg prefijo salida_dir [indices_solidos] [link] [tol] [soft]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
def process(path, prefix, out, pad=4, tol=14, soft=22, solid=(), link=14):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32); H, W, _ = a.shape
    bd = np.concatenate([a[:8].reshape(-1,3), a[-8:].reshape(-1,3), a[:,:8].reshape(-1,3), a[:,-8:].reshape(-1,3)])
    bg = np.median(bd, 0); d = np.sqrt(((a-bg)**2).sum(2))
    fg = d > tol
    lab, n = ndi.label(ndi.binary_dilation(fg, iterations=link))
    sizes = ndi.sum(fg, lab, range(1, n+1)); top = np.argsort(sizes)[::-1][:8]+1
    cm = {i+1: np.array(ndi.center_of_mass(fg, lab, i+1)) for i in range(n) if sizes[i] > 30}
    for l in range(1, n+1):
        if l in top or l not in cm: continue
        near = min(top, key=lambda t: np.linalg.norm(cm[t]-cm[l]))
        if np.linalg.norm(cm[near]-cm[l]) < 170: lab[lab == l] = near
    objs = []
    for l in top:
        ys, xs = np.where((lab == l) & fg); objs.append((ys.mean(), xs.mean(), l))
    objs.sort(key=lambda o: o[0]); order = sorted(objs[:4], key=lambda o: o[1]) + sorted(objs[4:], key=lambda o: o[1])
    res = []
    for k, (_, _, l) in enumerate(order):
        m = (lab == l) & fg
        if (k+1) in solid: m = ndi.binary_erosion(ndi.binary_fill_holes(ndi.binary_dilation(m, iterations=5)), iterations=5) | m
        alpha = np.clip((d - tol*0.6)/soft, 0, 1)
        alpha = np.where(ndi.binary_dilation(m, iterations=2), alpha, 0)
        alpha = np.where(ndi.binary_erosion(m, iterations=1), np.maximum(alpha, .98) if (k+1) not in solid else 1.0, alpha)
        al = np.maximum(alpha[..., None], .05); e = (alpha > 0) & (alpha < 1)
        rgb = np.where(e[..., None], np.clip((a - bg*(1-al))/al, 0, 255), a)
        ys, xs = np.where(alpha > .04)
        ya, yb, xa, xb = max(ys.min()-pad,0), min(ys.max()+pad+1,H), max(xs.min()-pad,0), min(xs.max()+pad+1,W)
        o = np.dstack([rgb, alpha*255])[ya:yb, xa:xb].astype(np.uint8)
        f = f'{out}/{prefix}_{k+1:02d}.png'; Image.fromarray(o, 'RGBA').save(f); res.append(f)
    return res
if __name__ == '__main__':
    A = sys.argv; solid = tuple(int(x) for x in A[4].split(',')) if len(A) > 4 and A[4] else ()
    print(process(A[1], A[2], A[3], solid=solid, link=int(A[5]) if len(A)>5 else 14, tol=int(A[6]) if len(A)>6 else 14, soft=int(A[7]) if len(A)>7 else 22))
