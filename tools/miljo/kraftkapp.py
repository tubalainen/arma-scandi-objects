r"""Etapp 3 (ärende 17): järnkrok att sticka i marken, så att en lös kräftskivelykta hänger i något. 12 mm rundjärn med trampjärn. Kroken är utsmidd till 6 mm, så att lyktans trådögla går runt den.

    blender -b --factory-startup -P tools\miljo\kraftkapp.py -- <ut-mapp> <mats.json> <ut.json>
Spelets koordinater. Kroken är lägst i KROK. Lyktans ögla ligger 4 mm högre, ovanpå järnet: KAPP i gen_e3.py är lyktans fäste."""
import math, sys
from pathlib import Path
from mathutils import Vector
ARG = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ARG[:3] + ["", ""]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
import modell as mo  # noqa: E402
mo.coplanar = lambda *a, **k: []
KROK, J = (.322, 1.463), "TorgJarn"


def tub(m, P, r, seg=(10, 7, 4), glesa=(1, 2, 3), smal=None):
    """Rör i planet z = 0 längs punkterna P, med mjuk skuggning och slutna ändar. smal = (från punkt, till punkt, radie där)"""
    def tj(i):
        return r if not smal else r + (smal[2] - r) * min(1, max(0, (i - smal[0]) / (smal[1] - smal[0])))
    for l in range(3):
        I = [i for i in range(len(P)) if i % glesa[l] == 0 or i == len(P) - 1]
        Q = [Vector((*P[i], 0)) for i in I]
        n, R, s = seg[l], [], 0
        for i, q in enumerate(Q):
            t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized()
            s += (q - Q[i - 1]).length if i else 0
            u = Vector((0, 0, 1)).cross(t)
            R.append(([(u * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n + 1))], q, s, tj(I[i])))
        for (A, a, sa, ra), (B, b, sb, rb) in zip(R, R[1:]):
            for k in range(n):
                N = [A[k], A[k + 1], B[k + 1], B[k]]
                X = [a + N[0] * ra, a + N[1] * ra, b + N[2] * rb, b + N[3] * rb]
                m.face([tuple(x) for x in X], [(k / n * .1, sa), ((k + 1) / n * .1, sa), ((k + 1) / n * .1, sb), (k / n * .1, sb)], tuple((N[0] + N[1]).normalized()), J, (l,), [tuple(x) for x in N])
        for (A, a, _, r_), t in ((R[0], Q[0] - Q[1]), (R[-1], Q[-1] - Q[-2])):
            m.face([tuple(a + x * r_) for x in A[:n]], [(x.x * .01, x.z * .01) for x in A[:n]], tuple(t.normalized()), J, (l,))


def bage(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


m = mo.M("Kraftkapp")
b = math.radians
skaft = [(.004 * math.sin(y * 3.1), y) for y in (-.28, 0, .4, .8, 1.2)]       # inte alldeles rakt: den har stuckits i marken förr
tub(m, skaft + bage(.15, 1.50, .15, 180, 12, 16) + bage(.322, 1.485, .022, 170, 395, 10), .006, smal=(14, 23, .003))
tub(m, [(.0, .16), (-.085, .158)] + bage(-.085, .138, .020, 90, 180, 4)[1:] + [(-.105, -.14)], .005)
for x0, x1, y0, y1 in ((-.02, .02, -.28, 1.5), (-.02, .33, 1.5, 1.66)):
    p = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (-.02, .02)]
    m.col.append(([[p[i] for i in f] for f in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))], mo.mid(p), mo.GM["metal"]))
m.build()
mo.spara()
