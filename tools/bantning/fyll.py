r"""Fyller de tomma delarna av en texturbild med enfärgade rutor. Ingen yta visar dem, men de packas till nästan ingenting.

Ytornas egna pixlar och en kant på MARG pixlar runt dem ändras inte. Rutorna får färgen hos närmaste ytor, så att de små
bildnivåerna (på håll) inte får främmande färg i kanten.
"""
from __future__ import annotations
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation
Image.MAX_IMAGE_PIXELS = None
MARG, RUTA = 8, 16


def karta(poster, w, h):
    """True där någon yta ligger, i block om 4 x 4 pixlar. None om bilden upprepas över en yta."""
    bw, bh = w // 4, h // 4; im = Image.new("L", (bw, bh), 0); d = ImageDraw.Draw(im)
    for u, til, *_ in poster:
        if til is None: return None
        u = u.astype("f8").copy(); u[..., 1] = 1 - u[..., 1]; u = u * til
        if not np.isfinite(u).all() or (np.ptp(u, axis=1) > 1.01).any(): return None
        u -= np.floor(u.min(1, keepdims=True) + 1e-5); q = u * [bw, bh]
        for dx in (0, -bw):
            for dy in (0, -bh):
                v = q + [dx, dy]; v = v[(v.max(1) >= 0).all(1)] if dx or dy else v
                for t in v.reshape(-1, 6).tolist(): d.polygon(t, fill=255, outline=255)
    return np.asarray(im) > 0


def fyll(a, m):
    """a = (h, w, kanaler) uint8, m = karta() -> (ny bild, andel utfylld)"""
    h, w = m.shape[0] * 4, m.shape[1] * 4; r = RUTA // 4
    k = np.pad(m, MARG // 4 + 1, mode="wrap"); k = binary_dilation(k, iterations=MARG // 4 + 1, structure=np.ones((3, 3)))[MARG // 4 + 1:-(MARG // 4 + 1), MARG // 4 + 1:-(MARG // 4 + 1)]
    b = a.reshape(h // 4, 4, w // 4, 4, -1).mean((1, 3)); c, n = b * m[..., None], m.astype("f8")[..., None]
    ner = lambda x, s: x.reshape(x.shape[0] // s, s, x.shape[1] // s, s, -1).sum((1, 3))
    niv = [(ner(c, r), ner(n, r))]
    while min(niv[-1][0].shape[:2]) > 1: niv.append((ner(niv[-1][0], 2), ner(niv[-1][1], 2)))
    f = None
    for s, v in reversed(niv):
        upp = np.repeat(np.repeat(f, s.shape[0] // f.shape[0], 0), s.shape[1] // f.shape[1], 1) if f is not None else s.sum((0, 1), keepdims=True) / max(v.sum(), 1) * np.ones_like(v)
        f = np.where(v > 0, s / np.maximum(v, 1e-9), upp)
    bak = np.repeat(np.repeat(np.round(f).astype("u1"), RUTA, 0), RUTA, 1); ut = np.repeat(np.repeat(k, 4, 0), 4, 1)
    return np.where(ut[..., None], a, bak), 1 - k.mean()
