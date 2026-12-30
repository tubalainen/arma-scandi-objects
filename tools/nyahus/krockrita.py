"""python krockrita.py <krock.json> <rum.json> <ut-prefix>   Ritar möbelplanen per rum och listar möbler som går in i varandra, i väggar eller lämnar smala passager."""
import json, sys, itertools
from PIL import Image, ImageDraw, ImageFont
import numpy as np
D, R = (json.load(open(a, encoding="utf-8")) for a in sys.argv[1:3]); LUGN = ("Rummen", "Trasmatta", "Matta", "Gardin", "Lampa", "Meny", "Klocka", "Pratare", "Vimplar", "Teckningar", "Golvlek", "Pelargon", "Ampel", "Saint")
f = ImageFont.truetype("arial.ttf", 15); K = 90
def horn(p, b): x, z, yaw = p; a = np.radians(yaw); return [(x + u * np.cos(a) + v * np.sin(a), z - u * np.sin(a) + v * np.cos(a)) for u, v in ((b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4]))]
def skar(P, Q):
    m = 9
    for A in (P, Q):
        for i in range(4):
            n = np.array((A[(i + 1) % 4][1] - A[i][1], A[i][0] - A[(i + 1) % 4][0])); n = n / (np.linalg.norm(n) + 1e-9); p, q = [n @ v for v in P], [n @ v for v in Q]; m = min(m, max(p) - min(q), max(q) - min(p))
    return m
for h, L in D.items():
    for vi, y0 in (("0", .2), ("1", 4.3)):
        S = [(n, b, horn(p, l)) for n, b, p, l in L if y0 - .15 < b[1] < y0 + 1.7 and not any(k in n for k in LUGN)]; im = Image.new("RGB", (12 * K, 11 * K), "white"); d = ImageDraw.Draw(im); q = lambda x, z: ((x + 6) * K, (7.6 - z) * K)
        for rn, (a, b_, V) in R.items():
            if rn[0] != h or abs(a - y0) > .1: continue
            for ax, c, s, u0, u1, H in V:
                d.line([q(c, u0), q(c, u1)] if ax == 0 else [q(u0, c), q(u1, c)], fill="black", width=3)
                for w in H: d.line([q(c, w[0]), q(c, w[1])] if ax == 0 else [q(w[0], c), q(w[1], c)], fill=(60, 140, 255) if w[2] > a + .3 else (255, 60, 60), width=6)
        for n, b, P in S: d.polygon([q(*p) for p in P], outline=(200, 110, 20)); d.text(q(min(p[0] for p in P) + .03, max(p[1] for p in P) - .03), n.replace("SO_Fsk_", "").replace(".blend", "")[:15], fill=(120, 60, 0), font=f)
        im.save(f"{sys.argv[3]}{h}{vi}.png")
        for (n, b, P), (m, c, Q) in itertools.combinations(S, 2):
            o = skar(P, Q)
            if o > .015 and min(b[4], c[4]) - max(b[1], c[1]) > .02: print(h, vi, n, "x", m, round(o, 3))
