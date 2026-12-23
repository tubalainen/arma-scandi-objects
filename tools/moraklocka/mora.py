r"""Moraklocka i Blender: svängd kropp, runt huvud, solfjäderskrön, visare på egna ben (HourHand, MinuteHand) för vanillas Clock_hands.pap.

    blender.exe -b --factory-startup --python tools\moraklocka\mora.py -- <fbx-mapp> <mats.json> <ut.json>
"""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "smaobjekt")]
import bpy  # noqa: E402
from form import BAS, CY, H, HR, HY, K, LUCKA_B, LUCKA_M, MAGE, R, RD, TW, falt, hw, krona  # noqa: E402
from modell import ALL, L0, L01, M, cos, pi, sin, spara  # noqa: E402
RYGG, ZT, ZM = -.20, .0480, .0515                           # ryggen, timvisarens och minutvisarens plan
F = "Mora"
KX = K / TW
fram = lambda p: (.25 - p[0] * KX, p[1] / H)
sida = lambda p: (.51 + (p[2] - RYGG) * KX, p[1] / H)
slat = lambda p: (.765 + (p[0] + .25) * .44, .30 + (p[2] - RYGG) * .47)
tavla = lambda p: (.75 - p[0] / RD * .234, .875 + (p[1] - CY) / RD * .117)


class Klocka(M):
    types = {"MESH", "EMPTY", "ARMATURE"}

    def mesh(s, name, faces, mats):
        if "Moraklocka" not in bpy.data.objects:
            a = bpy.data.objects.new("Moraklocka", bpy.data.armatures.new("Moraklocka"))
            bpy.context.scene.collection.objects.link(a)
            bpy.context.view_layer.objects.active = a
            bpy.ops.object.mode_set(mode="EDIT")
            for n, y, z in (("Stomme", 0, 0), ("HourHand", CY, ZT), ("MinuteHand", CY, ZM)):
                b = a.data.edit_bones.new(n)                 # Workbench byter benets Y- och Z-axel: uppåt här blir rakt fram (+Z) i spelet, som i ClockFloor_01.xob
                b.head, b.tail = (0, z, y), (0, z, y + .1)
                b.align_roll((0, 1, 0))
            bpy.ops.object.mode_set(mode="OBJECT")
        o = super().mesh(name, faces, mats)
        if "_LOD" in name:
            o.parent = bpy.data.objects["Moraklocka"]
            o.modifiers.new("Armature", "ARMATURE").object = o.parent
            G = {n: o.vertex_groups.new(name=n) for n in ("Stomme", "HourHand", "MinuteHand")}
            for n, t in (("HourHand", ZT), ("MinuteHand", ZM)):
                G[n].add([v.index for v in o.data.vertices if abs(v.co.y - t) < 1e-5], 1, "REPLACE")
            G["Stomme"].add([v.index for v in o.data.vertices if min(abs(v.co.y - ZT), abs(v.co.y - ZM)) >= 1e-5], 1, "REPLACE")
        return o


m = Klocka("Moraklocka")
yta = lambda P, uv, n, lods=ALL, sm=None, mat=F: m.face(P, [uv(p) for p in P], n, mat, lods, sm)


def lada(x, y0, y1, z0, z1, lods=ALL):
    for sx in (-1, 1):
        yta([(sx * x, y0, z0), (sx * x, y0, z1), (sx * x, y1, z1), (sx * x, y1, z0)], sida, (sx, 0, 0), lods)
    yta([(-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)], fram, (0, 0, 1), lods)
    yta([(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0)], slatb, (0, 0, -1), lods)
    for y, s in ((y0, -1), (y1, 1)):
        yta([(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)], slat, (0, s, 0), lods)


slatb = lambda p: (.765 + (p[0] + .25) * .44, p[1] / H * .98)


def kropp(P, y0, y1, z0, z1, f=None, fas=.008, bak=True, ends=True):
    """Kropp med svängd kontur; fasad framkant. f = halva bredden som funktion av y."""
    f = f or (lambda y: hw(P, y))
    for l, n in ((0, max(8, round((y1 - y0) / .03))), (1, max(5, round((y1 - y0) / .08))), (2, max(3, round((y1 - y0) / .17)))):
        Y = [y0 + (y1 - y0) * (.5 - .5 * cos(pi * i / n) if ends == "tat" else i / n) for i in range(n + 1)]
        W = [f(y) for y in Y]
        N = []
        for i in range(n + 1):
            a, b = max(i - 1, 0), min(i + 1, n)
            dy, dw = Y[b] - Y[a], W[b] - W[a]
            q = math.hypot(dy, dw)
            N.append((dy / q, -dw / q))
        for i in range(n):
            a, b, u, v, p, q = Y[i], Y[i + 1], W[i], W[i + 1], N[i], N[i + 1]
            yta([(-u + fas, a, z1), (u - fas, a, z1), (v - fas, b, z1), (-v + fas, b, z1)], fram, (0, 0, 1), (l,))
            if bak:
                yta([(-u, a, z0), (u, a, z0), (v, b, z0), (-v, b, z0)], slatb, (0, 0, -1), (l,))
            for sx in (-1, 1):
                nn = (sx * (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0)
                yta([(sx * u, a, z0), (sx * u, a, z1 - fas), (sx * v, b, z1 - fas), (sx * v, b, z0)], sida, nn, (l,), [(sx * p[0], p[1], 0), (sx * p[0], p[1], 0), (sx * q[0], q[1], 0), (sx * q[0], q[1], 0)])
                yta([(sx * u, a, z1 - fas), (sx * (u - fas), a, z1), (sx * (v - fas), b, z1), (sx * v, b, z1 - fas)], fram, (sx * .707, 0, .707), (l,))
        for y, w, s in ((Y[0], W[0], -1), (Y[-1], W[-1], 1)):
            yta([(-w, y, z0), (w, y, z0), (w, y, z1 - fas), (w - fas, y, z1), (-w + fas, y, z1), (-w, y, z1 - fas)], slat, (0, s, 0), (l,))


lada(.245, 0, .0595, RYGG + .002, .036)
kropp(BAS, .06, .585, RYGG, .020)
kropp(None, *LUCKA_B[:2], .010, .031, lambda y: falt(BAS, LUCKA_B, y), .006, False, "tat")
lada(.194, .5855, .604, RYGG + .003, .030)
lada(.203, .6045, .636, RYGG + .002, .040)
lada(.194, .6365, .6545, RYGG + .003, .030)
kropp(MAGE, .655, 1.495, RYGG, .020)
kropp(None, *LUCKA_M[:2], .010, .031, lambda y: falt(MAGE, LUCKA_M, y), .006, False, "tat")
lada(.150, 1.4955, 1.516, RYGG + .003, .028)
lada(.172, 1.5165, 1.549, RYGG + .002, .042)
lada(.150, 1.5495, 1.575, RYGG + .003, .030, L01)

# ------------------------------------------------------------ huvudet: rund låda, målad ram, urtavla, glas
SEG = (48, 28, 16)
for l in ALL:
    n = SEG[l]
    A = [2 * pi * i / n for i in range(n + 1)]
    c = lambda r, a, z: (r * cos(a), CY + r * sin(a), z)
    for a, b in zip(A, A[1:]):
        nr = lambda q, k=1, z=0: (k * cos(q), k * sin(q), z)
        mant = lambda p: (.765 + (p[2] - RYGG) * KX, .03 + (math.atan2(p[1] - CY, p[0]) % (2 * pi)) * R / H)
        P = [c(R, a, RYGG), c(R, a, .030), c(R, b, .030), c(R, b, RYGG)]
        U = [(.765 + (z - RYGG) * KX, .03 + q * R / H) for q, z in ((a, RYGG), (a, .030), (b, .030), (b, RYGG))]
        m.face(P, U, nr((a + b) / 2), F, (l,), [nr(a), nr(a), nr(b), nr(b)])
        # målad ram: rundstav från r .205 in till urtavlan
        prof = ((R, .030), (.198, .049), (.186, .058), (.172, .057), (.160, .050), (RD, .038))
        prof = prof if l == 0 else (prof[0], prof[2], prof[3], prof[5]) if l == 1 else (prof[0], prof[2], prof[5])
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            q = math.hypot(r1 - r0, z1 - z0)
            nn = lambda t: nr(t, (z1 - z0) / q, (r0 - r1) / q)
            yta([c(r0, a, z0), c(r0, b, z0), c(r1, b, z1), c(r1, a, z1)], fram, nn((a + b) / 2), (l,), [nn(a), nn(b), nn(b), nn(a)])
    yta([c(RD + .004, t, .0405) for t in A[:-1]], tavla, (0, 0, 1), (l,))
    yta([c(R, t, RYGG) for t in A[:-1]], lambda p: (.88 + p[0] * .5, .4 + (p[1] - CY) * .5), (0, 0, -1), (l,))

# visare: smidda, med hjärtformad tim- och slank minutvisare; pekar mot 12, vrids av Clock_hands.pap
def visare(z, P, lods=ALL):
    for a, b, wa, wb in P:
        yta([(-wa, CY + a, z), (wa, CY + a, z), (wb, CY + b, z), (-wb, CY + b, z)], lambda p: (p[0], p[1]), (0, 0, 1), lods, None, "Svart")


visare(ZT, [(-.022, .0, .0045, .0035), (.0, .046, .0035, .0030), (.046, .060, .0030, .0110), (.060, .072, .0110, .0035), (.072, .092, .0035, .0006)])
visare(ZM, [(-.030, .0, .0040, .0030), (.0, .088, .0030, .0024), (.088, .098, .0024, .0065), (.098, .108, .0065, .0024), (.108, .136, .0024, .0005)])
m.lathe([(.008, .0520), (.008, .0550), (.004, .0565)], "Massing", (12, 8, 6), "z", (0, CY, 0), L01)

# ------------------------------------------------------------ tittglas på magen: mässingsring, mörkt hål och pendelns lins
m.lathe([(HR - .002, .0325), (HR - .0015, .0326)], "Svart", (24, 16, 10), "z", (0, HY, 0), ALL)
m.lathe([(.033, .0345), (.033, .0350), (.027, .0375), (.012, .0390)], "Massing", (20, 14, 8), "z", (.006, HY - .003, 0), L01)
for l in ALL:
    n = (28, 18, 12)[l]
    prof = ((HR + .010, .0312), (HR + .008, .0400), (HR + .002, .0440), (HR - .003, .0410), (HR - .004, .0330))
    prof = prof if l == 0 else (prof[0], prof[2], prof[4])
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            q = math.hypot(r1 - r0, z1 - z0)
            nn = lambda t: ((z1 - z0) / q * cos(t), (z1 - z0) / q * sin(t), (r0 - r1) / q)
            P = [(r * cos(t), HY + r * sin(t), z) for r, t, z in ((r0, a, z0), (r0, b, z0), (r1, b, z1), (r1, a, z1))]
            m.face(P, [(p[0] / 2, p[1] / 2) for p in P], nn((a + b) / 2), "Massing", (l,), [nn(a), nn(b), nn(b), nn(a)])
for x, y in ((-.098, 1.03),):                                # nyckelskylt på luckan
    m.lathe([(.011, .0312), (.010, .0335)], "Massing", (12, 8, 6), "z", (x, y, 0), L01)
    m.box(x - .0018, x + .0018, y - .006, y + .004, .0336, .0342, "Svart", L0, None)

# ------------------------------------------------------------ krön
for l, n in ((0, 60), (1, 30), (2, 20)):
    P = krona(n)
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        yta([(0, 1.935, .024), (x0, y0, .024), (x1, y1, .024)], fram, (0, 0, 1), (l,))
        yta([(0, 1.935, -.020), (x0, y0, -.020), (x1, y1, -.020)], slatb, (0, 0, -1), (l,))
        q = math.hypot(x1 - x0, y1 - y0)
        yta([(x0, y0, -.020), (x0, y0, .024), (x1, y1, .024), (x1, y1, -.020)], lambda p: (.78 + p[0], .5 + p[2]), ((y1 - y0) / q, (x0 - x1) / q, 0), (l,))

for x, y0, y1, z1 in ((.236, 0, .62, .036), (.20, .6205, 1.50, .030), (.205, 1.5005, 1.95, .055), (.10, 1.9505, 2.09, .024)):
    m.box(-x, x, y0, y1, RYGG if y1 < 2 else -.020, z1, "Mork", (), "wood")
m.build()
spara()
