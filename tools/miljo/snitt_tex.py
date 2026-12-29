"""Ändträ till gärdesgårdens sågade ändar: årsringar, sprickor och sågmärken, lite grånat. python snitt_tex.py <fbx/Data>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
N, rg = 512, np.random.default_rng(41)
y, x = np.mgrid[0:N, 0:N] / N - .5
b = lambda f, s: sum(np.sin(2 * np.pi * (f * k * (x * np.cos(a) + y * np.sin(a))) + p) / k for k, a, p in zip(range(1, 7), rg.uniform(0, 6.3, 6), rg.uniform(0, 6.3, 6))) * s
r, v = np.hypot(x, y) + b(2.2, .006), np.arctan2(y, x)
ringar = r * 34 + b(3, .10) + .8 * np.sin(r * 21)                            # olika breda år
t = ringar % 1
sen = np.clip((t - .55) / .35, 0, 1) * np.clip((1 - t) / .08, 0, 1)          # mörkt sommarträ mot årets slut
spr = np.zeros_like(r)
for a, l, b0 in ((.4, .42, .010), (2.3, .30, .007), (3.7, .46, .012), (5.2, .25, .006)):
    d = np.abs((v - a - .15 * np.sin(r * 30) + np.pi) % (2 * np.pi) - np.pi) * r
    spr = np.maximum(spr, np.clip(1 - d / (b0 * np.clip(r / .3, .15, 1)), 0, 1) * (r < l))
sag = .5 + .5 * np.sin((x * .96 + y * .28) * 260 + b(1.5, 1.2))              # sågtändernas ränder
fin = rg.normal(0, 1, (N, N))
gra = np.clip(.5 + b(1.4, .22), 0, 1)[..., None]                             # ojämn grånad
f = np.array([.37, .285, .185]) * (1 - gra * .55) + np.array([.255, .24, .21]) * gra * .55
f = f * (1 - .40 * sen + .05 * sag - .02 + .035 * fin)[..., None] * (1 - .78 * spr)[..., None] * (1 - .28 * np.clip((r - .30) / .12, 0, 1))[..., None]
h = -.6 * sen + .35 * sag - 3.2 * spr
dy, dx = np.gradient(h * 1.6)
l = np.sqrt(dx * dx + dy * dy + 1)
sr = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
b8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
ut = Path(sys.argv[1])
Image.fromarray(b8(np.dstack([sr(np.clip(f, 0, 1)), np.full_like(r, .88)])), "RGBA").save(ut / "SO_Miljo_GardSnitt_BCR.tif", compression=None)
Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, np.zeros_like(r), 1 - .5 * spr])), "RGBA").save(ut / "SO_Miljo_GardSnitt_NMO.tif", compression=None)
