r"""Planritning ur skanningen (.tmp\skola\run\skola_out.txt): golvnivåer och en PNG per nivå med
väggträffarna (HX/HZ) och möblerna i tools\..\SO_Skola_Tegel_furniture.et inritade.

    python tools\skola\plan.py [höjd över golv, standard 1.3]
"""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".tmp" / "skola" / "run"
txt = (OUT / "skola_out.txt").read_text(encoding="utf-8", errors="replace").splitlines()
above = float(sys.argv[1]) if len(sys.argv) > 1 else 1.3
LABELS = len(sys.argv) > 2 and sys.argv[2] == "labels"
ONLY = [0.9, 4.3, 7.8, -2.3]

floors = collections.Counter()
hx, hz = [], []
bmin = bmax = None
for l in txt:
    if l.startswith("SCAN"):
        p = l.split("|")
        bmin = [float(v) for v in p[2].split()]
        bmax = [float(v) for v in p[3].split()]
    elif l.startswith("FLOOR"):
        for v in l.split("|")[1].split():
            floors[round(float(v), 1)] += 1
    elif l.startswith("HX"):
        a, b = l.split("|")
        _, ly, lz = a.split()
        hx += [(float(ly), float(v), float(lz)) for v in b.split()]
    elif l.startswith("HZ"):
        a, b = l.split("|")
        _, ly, lx = a.split()
        hz += [(float(ly), float(lx), float(v)) for v in b.split()]

levels = sorted(y for y, n in floors.items() if n > 40)
levels_all = levels
levels = [l for l in levels if l in ONLY]
print("golv/tak-nivåer (antal träffar):", [(y, floors[y]) for y in levels])
furn = []
fp = ROOT / "mod/SkandinaviskaObjekt/Prefabs/Structures/Houses/Nordic/Furniture/SO_Skola_Tegel_furniture.et"
cur = None
for l in fp.read_text(encoding="utf-8").splitlines():
    m = re.match(r'  \w+ : "\{[0-9A-F]+\}\S*/([^/]+)\.et"', l)
    if m:
        cur = m.group(1)
    m = re.match(r"   coords (\S+) (\S+) (\S+)", l)
    if m and cur:
        furn.append((cur, *map(float, m.groups())))

S = 24  # px per m
x0, x1, z0, z1 = bmin[0] - 1, bmax[0] + 1, bmin[2] - 1, bmax[2] + 1
W, H = int((x1 - x0) * S), int((z1 - z0) * S)
ys = sorted({p[0] for p in hx})
for fl in levels:
    y = fl + above
    yy = min(ys, key=lambda v: abs(v - y))
    im = Image.new("RGB", (W, H + 20), "white")
    d = ImageDraw.Draw(im)
    def P(x, z):
        return (x - x0) * S, (z1 - z) * S     # +z uppåt i bilden
    for gx in range(int(x0), int(x1) + 1):
        d.line([P(gx, z0), P(gx, z1)], fill=(235, 235, 235) if gx % 5 else (200, 200, 200))
    for gz in range(int(z0), int(z1) + 1):
        d.line([P(x0, gz), P(x1, gz)], fill=(235, 235, 235) if gz % 5 else (200, 200, 200))
    for (ly, x, z) in hx + hz:
        if abs(ly - yy) < 0.01:
            px, pz = P(x, z)
            d.rectangle([px - 1, pz - 1, px + 1, pz + 1], fill="black")
    for (n, x, fy, z) in furn:
        if fl - 0.3 <= fy <= fl + 2.5:
            px, pz = P(x, z)
            d.ellipse([px - 3, pz - 3, px + 3, pz + 3], outline="red")
            if LABELS:
                d.text((px + 4, pz - 6), n[:14], fill=(200, 0, 0))
    for gx in range(int(x0), int(x1) + 1):
        if gx % 2 == 0:
            d.text((P(gx, z1)[0] + 1, 1), str(gx), fill=(0, 0, 255))
    for gz in range(int(z0), int(z1) + 1):
        d.text((1, P(x0, gz)[1] - 10), str(gz), fill=(0, 0, 255))
    d.text((5, H + 4), f"golv {fl} skärning y={yy}  x {x0:.0f}..{x1:.0f} (5 m-linjer)  +z uppåt", fill="blue")
    f = OUT / f"plan_{fl:+.1f}.png"
    im.save(f)
    print(f)
