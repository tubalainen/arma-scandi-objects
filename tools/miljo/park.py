r"""Etapp 1, leverans 2: runstenar, gärdesgård. (Stång och rabatter: vaxter.py. Älgen: alg*.py, dalahästen: dala.py.)

    blender.exe -b --factory-startup --python tools\miljo\park.py -- <fbx-mapp> <mats.json> <ut_park.json> [delar]
Runsten och stång står lodrätt med djup grund. Gärdesgård och rabatter är korta delar som lutar med marken; skarvarna överlappar."""
import json, math, os, random, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
from torget import kula, lada  # noqa: E402
import lom_spel as LS  # noqa: E402
from form import Falt, brus3  # noqa: E402
from run_form import STEN, B as BAND, bage, jamn  # noqa: E402
E = lambda p: (-p[0], p[2], -p[1])                                          # framifrån sett ligger +X till vänster i spelet: texten får inte bli spegelvänd


# ---------------------------------------------------------------- runstenar
def runsten(k):
    s, sp = STEN[k], list(STEN).index(k)
    mo.coplanar = lambda *a, **q: []
    rg = np.random.default_rng(s["fro"])
    ytter = jamn(bage(s, BAND / 2 + .085, y0=.10), .07)
    v = np.arange(len(ytter)) / 7.
    knol = sum(rg.uniform(.010, .026) / (1 + .12 * f * f) ** .5 * np.sin(v * f + rg.uniform(0, 6)) for f in (.7, 1.6, 2.9, 5.3))
    T = np.gradient(ytter, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    ytter = ytter + np.stack([-T[:, 1], T[:, 0]], 1) * np.maximum(knol, -.045)[:, None]
    a = abs(ytter[0, 0])
    poly = np.concatenate([[(-a * .86, -1.0), (-a * 1.06, -.45)], ytter, [(a * 1.06, -.45), (a * .80, -1.0)]])
    f = Falt((-.80, -1.15, -.42), (.80, 2.45, .42), .020)
    t = s["tj"]
    f.skiva(poly.tolist(), [(1, 0, 0), (0, 1, 0), (0, 0, 1)], (0, 0, 0), lambda u, w: t * (1.06 - .16 * np.clip(w / 2, 0, 1)), .03, lambda u, w: .025 * np.sin(u * 2.4 + s["fro"]) - .02 * u * u)
    f.slata(3)
    i = np.argwhere(abs(f.d) < .12)
    X = f.lo + f.h * i.astype(np.float32)
    fram = np.clip((X[:, 2] - t * .45) / .06, 0, 1)                         # framsidan är jämnad för ristningen
    f.d[tuple(i.T)] += ((.024 * brus3(X, .9, s["fro"], 3) + .009 * brus3(X, 4.5, 2, 2)) * (1 - .86 * fram)).astype(np.float32)
    V, Q = f.nat()
    me = bpy.data.meshes.new("r")
    me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).tolist(), [], Q)
    m = M(f"Runsten_{k}")
    for l, tri in enumerate((4200, 1600, 500)):
        o = LS.ny(f"r{l}", me.copy())
        LS.gles(o, tri)
        o.data.shade_smooth()
        C, vs = o.data.corner_normals, o.data.vertices
        for p in o.data.polygons:
            if p.area < 1e-9:
                continue
            H = [E(vs[o.data.loops[j].vertex_index].co) for j in p.loop_indices]
            n = E(p.normal)
            if n[2] > .55:
                uv = [((sp + .5 - x / 1.25) / 4, (max(y, -.05) + .06) / 2.5) for x, y, z in H]
            else:                                                           # baksida och kanter i den rena spalten
                w = (lambda x, y, z: x) if abs(n[2]) > max(abs(n[0]), abs(n[1])) else (lambda x, y, z: z + .3) if abs(n[0]) >= abs(n[1]) else (lambda x, y, z: x)
                h = (lambda x, y, z: y) if abs(n[1]) <= max(abs(n[0]), abs(n[2])) else (lambda x, y, z: 2.1 + z)
                uv = [((3 + min(.98, max(.02, .5 + w(*q) / 1.35))) / 4, min(.985, (max(h(*q), -.05) + .06) / 2.5)) for q in H]
            m.f.append((H, uv, n, "Runsten", (l,), [E(C[j].vector) for j in p.loop_indices]))
    for lo, hi in ((-1.2, .02), (-.05, .9), (.85, 3)):
        q = V[(V[:, 1] > lo) & (V[:, 1] < hi)]
        H, c = LS.hull(q * [-1, 1, 1], 28)
        m.col.append((H, c, GM["concrete"]))
    m.build()


# ---------------------------------------------------------------- gärdesgård
PAR = .066                                                                  # halva avståndet mellan störarna i ett par: 13 cm (ärende 53: staketet var för brett)
TUNN, ZS = (.50, .72), (-.010, .010, .001)                                  # slanorna är kluvna och ligger tätt mellan störarna
GRA = ("GardTra", "GardTra", "GardTraMork", "GardTraLjus")


def stor(m, x, z, h, rng, r=.030, luta=1.):
    lx, lz, mt = rng.uniform(-.06, .06), rng.uniform(-.018, .018), rng.choice(GRA)
    lx *= luta
    r *= rng.uniform(.82, 1.18)
    P = [(x + lx * t, -.55 + (h + .55) * t, z + lz * t) for t in (0, .35, .7, 1)]
    ror(m, P, lambda t: r * (1.12 - .35 * t), mt, kant=(9, 6, 4))
    kula(m, P[-1][0], P[-1][1], P[-1][2], r * .77, mt, L01, .45)


def par(m, x, rng, z0=0., vrid=0., luta=1.):
    """Två störar och tre vidjeband. vrid 90 = paret står tvärs."""
    c, s = cos(vrid), sin(vrid)
    n0 = len(m.f)
    stor(m, 0, PAR, 1.40 + rng.uniform(-.10, .20), rng, luta=luta), stor(m, 0, -PAR, 1.36 + rng.uniform(-.12, .16), rng, luta=luta)
    for h in (.36, .70, 1.04):
        y0, lu = h + rng.uniform(-.03, .03), rng.uniform(-.03, .03)
        for k in range(2):
            V = [((.040 + .004 * k) * cos(w) * (1 if abs(sin(w)) > .5 else 1.25), y0 + .022 * k + lu * sin(w), (PAR + .041) * sin(w)) for w in (2 * pi * i / 18 + .3 for i in range(19))]
            ror(m, V, lambda t: .0095, "GardVidja", ALL if k == 0 else L0, (6, 4, 3))
    for i in range(n0, len(m.f)):
        P, uv, n, mt, l, *r = m.f[i]
        vr = lambda p: (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)
        m.f[i] = ([(vr(p)[0] + x, p[1], vr(p)[2] + z0) for p in P], uv, vr(n), mt, l, *[[vr(q) for q in w] if w else w for w in r])


def slana(m, a, b, rng, r, platt=(.55, .95)):
    """Kluven slana: halvrund, lite krokig. platt: tjockleken tvärs staketet mot höjden."""
    a, b = Vector(a), Vector(b)
    k = rng.uniform(-.040, .040)
    v0, pl, mt = rng.uniform(0, 6.28), rng.uniform(*platt), rng.choice(GRA)
    d = (b - a).normalized()
    w0 = Vector((-d.z, 0, d.x))                                             # vågrät tvärled, vinkelrät mot slanan åt vilket håll den än går
    w0 = w0.normalized() if w0.length > .05 else Vector((0, 0, 1))
    u0 = d.cross(w0)
    for l, n, st in ((0, 9, 6), (1, 6, 3), (2, 4, 1)):
        G = []
        for j in range(st + 1):
            t = j / st
            p = a.lerp(b, t) + u0 * (k * sin(pi * t)) + w0 * (.35 * k * sin(2 * pi * t))
            rr = r * (1.14 - .36 * t) * (1 + .07 * sin(9 * t + v0))
            G.append([tuple(p + (u0 * (cos(q) * rr) + w0 * (sin(q) * rr * pl)) * (1 if sin(q + v0) > -.35 else .66) * (1 + .07 * sin(3 * q + 5 * t + v0))) for q in (2 * pi * i / n for i in range(n))])
        yta(m, G, mt, l, 1)                                                 # varvet går åt andra hållet än i ror(): fel tecken ger slanor som är ut och in
        for g, dd in ((G[0], -d), (G[-1], d)):
            m.face([tuple(p) for p in g], [(i / 20 % 1, .1 * cos(i)) for i in range(n)], tuple(dd), mt, (l,))


LUT, RUN = math.tan(math.radians(33)), .78                                  # slanans lutning och halva längd i x


def slanor(m, s0, s1, delar, pt, rng, stopp=-9.):
    """Slanor med jämn delning längs s. pt(s, y, z) -> punkt. stopp: slanorna börjar inte före detta s (hörnet)."""
    for i in range(delar):
        c = s0 + (s1 - s0) * (i + .5) / delar + rng.uniform(-.045, .045)
        a, b = c - RUN, c + RUN
        y = lambda s: .09 + (s - (c - RUN)) * LUT
        z = ZS[i % 3] + rng.uniform(-.008, .008) / 3
        a2 = max(a, stopp)
        if b - a2 < .30:
            continue
        slana(m, pt(a2, y(a2), z), pt(b, y(b) + rng.uniform(-.06, .09), z), rng, rng.uniform(.026, .044), TUNN)


def kapa(m, i0, x, s):
    """Sågar av slanan (ytorna från i0) lodrätt vid x och stänger snittet med ändträ. s = +1: det som sticker ut åt +X tas bort."""
    ut, kant = [], {}
    for P, uv, n, mt, l, *r in m.f[i0:]:
        N = r[0] if r and r[0] else None
        d = [s * (p[0] - x) for p in P]
        if max(d) <= 0:
            ut.append((P, uv, n, mt, l, *r))
            continue
        Q, U, S = [], [], []
        for i in range(len(P)):
            j = (i + 1) % len(P)
            if d[i] <= 0:
                Q.append(tuple(P[i])), U.append(tuple(uv[i])), S.append(N[i] if N else None)
            if (d[i] <= 0) != (d[j] <= 0):
                t = d[i] / (d[i] - d[j])
                ln = lambda a, b: tuple(a[k] + (b[k] - a[k]) * t for k in range(len(a)))
                q = (x, *ln(P[i], P[j])[1:])
                Q.append(q), U.append(ln(uv[i], uv[j])), S.append(tuple(Vector(ln(N[i], N[j])).normalized()) if N else None)
                kant.setdefault(l, []).append(q)
        if len(Q) > 2:
            ut.append((Q, U, n, mt, l, *([S] if N else r)))
    m.f[i0:] = ut
    for l, K in kant.items():                                               # ändträet: en yta per avståndsnivå, årsringarna dras ut på höjden som i ett snett snitt
        y0, z0 = sum(k[1] for k in K) / len(K), sum(k[2] for k in K) / len(K)
        V = []
        for k in sorted(K, key=lambda k: math.atan2(k[1] - y0, k[2] - z0)):
            if not V or (Vector(k) - Vector(V[-1])).length > 1e-4:
                V.append(k)
        if len(V) > 1 and (Vector(V[0]) - Vector(V[-1])).length <= 1e-4:
            V.pop()
        if len(V) < 3:
            continue
        v, w = i0 % 7 * .9, .055 * (.9 + i0 % 5 * .08)                      # varje slana sin egen vridning
        g = lambda k: ((k[2] - z0) / w * .42, (k[1] - y0) * cos(math.atan(LUT)) / w * .42)
        m.face(V, [(.5 + a * cos(v) - b * sin(v), .5 + a * sin(v) + b * cos(v)) for a, b in map(g, V)], (s, 0, 0), "GardSnitt", l)


def gard_ande(namn, stolpar, vanster, hoger, fro):
    """2 m gärdesgård där en eller båda ändar är sågade lodrätt strax utanför ändstolparna. vanster = +X (till vänster framifrån)."""
    m, rng = M(namn), random.Random(fro)
    for x in stolpar:
        par(m, x, rng, luta=.25 if abs(x) > .9 else 1.)
    for i in range(18):                                                  # samma täthet som i raka delar: en slana var 20 cm
        c = -1.7 + (i + .5) * .2 + rng.uniform(-.045, .045)
        a, b = c - RUN, c + RUN
        if not hoger and c < -1 or not vanster and c > 1 or a > .60 or b < (-.40 if hoger else -9):      # ska nå minst två par eller ligga på marken mot ändparet
            continue
        z = ZS[i % 3] + rng.uniform(-.008, .008) / 3
        i0 = len(m.f)
        slana(m, (a, .09, z), (b, .09 + 2 * RUN * LUT + rng.uniform(-.06, .09), z), rng, rng.uniform(.026, .044), TUNN)
        if vanster and b > .9:
            kapa(m, i0, 1., 1)
        if hoger and a < -.9:
            kapa(m, i0, -1., -1)
    lada(m, -1.0, 1.0, -.3, 1.12, -.07, .07, "wood")
    m.build()


def gardandar():
    gard_ande("Gardesgard_Ande_V", (-.5, .42, .945), True, False, 21)
    gard_ande("Gardesgard_Ande_H", (-.945, -.42, .5), False, True, 15)
    gard_ande("Gardesgard_Kort", (-.945, -.36, .36, .945), True, True, 17)


def gardesgard():
    m, rng = M("Gardesgard_Rak"), random.Random(3)
    par(m, -.5, rng), par(m, .5, rng)
    slanor(m, -1, 1, 10, lambda s, y, z: (s, y, z), rng)
    lada(m, -1.0, 1.0, -.3, 1.12, -.07, .07, "wood")
    m.build()
    # hörnet: ena armen mot -X, andra mot +Z, 1 m var; slanorna stiger åt samma håll som i raka delar
    m, rng = M("Gardesgard_Horn"), random.Random(8)
    par(m, -.5, rng), par(m, 0, rng, .5, pi / 2)
    for x, z, r, h in ((0.0, 0.0, .052, 1.42),):                            # kraftigare hörnstolpe
        ror(m, [(x, -.6, z), (x, .4, z), (x + .01, h, z)], lambda t: r * (1.1 - .2 * t), "GardTra", kant=(11, 7, 5))
        kula(m, x + .01, h, z, r * .88, "GardTra", L01, .4)
    slanor(m, 1, 0, 5, lambda s, y, z: (-s, y, z), rng) if 0 else None
    for i in range(5):                                                      # armen mot -X: stiger mot hörnet och slutar där
        c = -1 + (i + .5) / 4.5
        a, b = c - RUN, min(c + RUN, .10)
        if b - a > .3:
            z = ZS[i % 3]
            slana(m, (a, .09, z), (b, .09 + (b - a) * LUT, z), rng, rng.uniform(.032, .042), TUNN)
    for i in range(-2, 5):                                                  # armen mot +Z: stiger från hörnet
        c = (i + .5) / 4.5
        a, b = max(c - RUN, -.10), c + RUN
        if b - a > .3:
            x = ZS[i % 3]
            slana(m, (x, .09 + (a - (c - RUN)) * LUT, a), (x, .09 + 2 * RUN * LUT, b), rng, rng.uniform(.032, .042), TUNN)
    lada(m, -1.0, .06, -.3, 1.12, -.07, .07, "wood"), lada(m, -.07, .07, -.3, 1.12, .07, 1.0, "wood")
    m.build()
    # grinden: två stolpar, bladet är en egen dörr
    m, rng = M("Gardesgard_Grind"), random.Random(5)
    for sx in (-1, 1):
        x = 1.30 * sx
        ror(m, [(x, -.75, 0), (x, .3, 0), (x, 1.0, 0), (x + .008, 1.46, 0)], lambda t: .072 - .012 * t, "GardTra", kant=(12, 8, 5))
        kula(m, x + .008, 1.46, 0, .060, "GardTra", ALL, .4)
        q = cylkol
        P = [[(x + r * sin(2 * pi * i / 8), y, r * cos(2 * pi * i / 8)) for i in range(8)] for r, y in ((.075, -.75), (.062, 1.46))]
        m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 8], P[1][(i + 1) % 8], P[1][i]] for i in range(8)], mid(P[0] + P[1]), GM["wood"]))
    for y in (.34, 1.02):                                                   # vidjegångjärn på vänster stolpe
        for k in range(2):
            ror(m, [(-1.30 + .082 * cos(w), y + .02 * k, .082 * sin(w)) for w in (2 * pi * i / 18 for i in range(19))], lambda t: .010, "GardVidja", L01, (6, 4, 3))
    ror(m, [(1.30 + .10 * cos(w) - .035, 1.12, .10 * sin(w)) for w in (2 * pi * i / 18 for i in range(19))], lambda t: .009, "GardVidja", L01, (6, 4, 3))      # ögla att stänga med
    m.build()
    m, rng = M("Gardesgard_Grindblad"), random.Random(6)                    # origo vid gångjärnet, bladet åt +X
    L = 2.36
    ror(m, [(.02, .12, 0), (.02, .7, 0), (.02, 1.26, 0)], lambda t: .036, "GardTra", kant=(10, 7, 4))
    ror(m, [(L, .16, 0), (L, .7, 0), (L, 1.20, 0)], lambda t: .031, "GardTra", kant=(10, 7, 4))
    for x, y in ((.02, 1.26), (L, 1.20)):
        kula(m, x, y, 0, .034, "GardTra", L01, .4)
    for y in (.24, .47, .70, .92, 1.12):
        slana(m, (-.015, y, .034), (L + .02, y + rng.uniform(-.012, .012), .034), rng, .030)
    slana(m, (.06, .20, -.034), (L - .05, 1.10, -.034), rng, .031)
    slana(m, (L * .5, .20, -.026), (L * .5, 1.17, -.026), rng, .026)
    lada(m, 0, L, .18, 1.16, -.05, .05, "wood")
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    JOBB = [(f"run{k}", lambda k=k: runsten(k)) for k in STEN] + [("gard", gardesgard), ("ande", gardandar)]
    for n, f in JOBB:
        if not VAL or n in VAL:
            f()
    mo.spara()
