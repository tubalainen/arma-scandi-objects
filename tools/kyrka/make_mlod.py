r"""Kyrkan: fjärr-LOD-texturen (bakad) omfärgad: ockragul puts -> vit puts, rött tegeltak -> mörk skiffer.

    python tools\kyrka\make_mlod.py <vanilla EXT_MLOD_BCR.png> <ut.png> [--preview <bild.png>]

Indata är vanilla-texturen avkodad med tools\tavlor\edds2png.py. Alfa (roughness) behålls.
Mjuka vikter (inga hårda masker: de gav prickar i övergångarna).
"""
from __future__ import annotations

import sys

import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
a = np.asarray(im).astype(np.float32) / 255.0
rgb, alpha = a[..., :3], a[..., 3:]
hsv = np.asarray(im.convert("RGB").convert("HSV")).astype(np.float32) / 255.0
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)


def ramp(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1)


# puts: gul-ockra (hue ca 30-55). Dörrens brunt (hue < 34, mörkt, mättat) skyddas.
w_wall = ramp(s, 0.06, 0.22) * ramp(h, 16, 26) * (1 - ramp(h, 60, 72)) * ramp(v, 0.28, 0.42)
door = (1 - ramp(h, 30, 36)) * ramp(s, 0.28, 0.38) * (1 - ramp(v, 0.45, 0.55))
w_wall *= 1 - door
# tak: rött/brunrött tegel
w_roof = ramp(s, 0.15, 0.28) * np.maximum(1 - ramp(h, 18, 28), ramp(h, 335, 345)) * ramp(v, 0.08, 0.15)
w_wall *= 1 - w_roof

white = np.clip(lum / 0.58 * 0.92, 0, 0.96)[..., None] * np.array([1.0, 1.0, 0.975])
slate = np.clip(lum / 0.45 * 0.20, 0, 0.5)[..., None] * np.array([0.95, 1.0, 1.1])
out = rgb * (1 - w_wall - w_roof)[..., None] + white * w_wall[..., None] + slate * w_roof[..., None]
res = np.concatenate([np.clip(out, 0, 1), alpha], axis=-1)
Image.fromarray((res * 255 + 0.5).astype(np.uint8), "RGBA").save(dst, **({"compression": "tiff_lzw"} if dst.lower().endswith((".tif", ".tiff")) else {}))
print("puts", round(float(w_wall.mean()), 3), "tak", round(float(w_roof.mean()), 3))
if "--preview" in sys.argv:
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(sys.argv[sys.argv.index("--preview") + 1])
