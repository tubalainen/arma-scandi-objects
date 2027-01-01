r"""Kummel (ärende 17): kallmurat stenröse som sjömärke, vitkalkat och väderbitet. Fram -y, z upp, ca 2,3 m högt."""
import math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as d  # noqa: E402
t0 = time.time()
S = s.scen()
rng = random.Random(23)
H, R0, R1 = 2.05, 1.02, .40


def kalk(namn, vit):
    m = s.Nod(namn)
    P = m.pos()
    f = m.attr("fro")
    z = d.zled(m, P)
    g = m.mix(m.ramp(m.brus(P, 120, 4), .38, .62), (.085, .080, .076), (.225, .212, .198))
    g = m.mix(m.ramp(f, .55, .62), g, m.mix(m.brus(P, 90, 4), (.125, .088, .076), (.215, .165, .148)))      # några stenar av röd granit
    h = m.ma("ADD", m.ma("MULTIPLY", m.brus(P, 22, 7, .6), .8, k=False), m.ma("MULTIPLY", m.brus(P, 150, 3), .2, k=False), k=False)
    if vit:
        ao = d.tatt(m, .10)
        slit = m.ma("ADD", m.ma("MULTIPLY", m.brus(P, 5.5, 8, .68), 1., k=False), m.ma("MULTIPLY", m.ramp(z, .62, .05), .17, k=False), k=False)      # mest avnött nertill
        slit = m.ma("ADD", slit, m.ma("MULTIPLY", d.kanter(m, .02, .01, .16), .11, k=False), k=False)
        kvar = m.ramp(slit, .585, .55)
        k = m.mix(m.brus(P, 3.2, 5), (.205, .197, .170), (.310, .300, .265))
        k = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(P, 11, 6), .44, .70), .55), k, (.165, .158, .128))
        k = m.mix(m.ma("MULTIPLY", m.ma("SUBTRACT", 1., ao), .8), k, (.20, .19, .15))
        k = m.mix(m.ma("MULTIPLY", d.drag(m, P, (15, 15, .95), .44, .62), .72), k, (.108, .102, .074))      # rinnmärken
        g = m.mix(kvar, g, k)
        fog = m.ma("MULTIPLY", m.ma("SUBTRACT", 1., d.tatt(m, .17)), m.ramp(m.brus(P, 4.2, 5), .36, .56))      # mossa och jord i fogarna
        g = m.mix(m.ma("MULTIPLY", m.ramp(fog, .28, .52), .88), g, m.mix(m.brus(P, 70, 4), (.026, .034, .012), (.082, .094, .028)))
        g = m.mix(m.ma("MULTIPLY", d.spillning(m, P, 5.5, .15, .15), .8), g, (.37, .365, .33))
        h = m.ma("ADD", h, m.ma("MULTIPLY", kvar, .35, k=False), k=False)
    alg = m.ma("MULTIPLY", m.ramp(m.ma("ADD", z, m.ma("MULTIPLY", m.brus(P, 5, 5), -.7, k=False), k=False), .40, -.16), .85)
    g = m.mix(alg, g, m.mix(m.brus(P, 30), (.030, .036, .014), (.085, .092, .038)))
    lav = m.ma("MULTIPLY", m.ramp(m.brus(P, 24, 7, .66), .565, .60), m.ma("MULTIPLY", m.ramp(m.brus(P, 2.4, 3), .45, .57), m.ramp(m.upp(), -.3, .3)))
    g = m.mix(lav, g, m.mix(m.ramp(m.brus(P, 1.6, 2), .47, .53), (.27, .29, .23), (.36, .22, .035)))
    return m.ut(g, .92, h, .012)


D = []
z, varv = -.30, 0
while z < H:                                                                # varv för varv, stenarna lutar inåt
    t = max(0, z) / H
    hv = rng.uniform(.17, .24) * (1.18 - .35 * t)
    r = R0 + (R1 - R0) * t ** .92
    a = rng.uniform(0, 6.3)
    slut = a + 2 * math.pi
    while a < slut - .06:
        b = rng.uniform(.17, .50) * (1.12 - .38 * t)
        v = min(b / r, slut - a)
        if slut - a - v < .12:
            v = slut - a
        dj = rng.uniform(.30, .42)
        hh = hv * rng.choice((.80, .95, 1.05, 1.25, 1.45))
        P, F = d.sten((v * r * 1.12, dj, hh * 1.12), rng.randrange(10 ** 6), 24, 1., .09)
        M = Matrix.Rotation(a + v / 2 + math.pi / 2, 4, "Z") @ Matrix.Rotation(rng.gauss(0, .11), 4, "Y") @ Matrix.Rotation(-.16 + rng.uniform(-.07, .07), 4, "X")
        rr = r - dj * .42 + rng.gauss(0, .030)
        D.append((d.vrid(P, M, (rr * math.cos(a + v / 2), rr * math.sin(a + v / 2), z + hh / 2 + rng.gauss(0, .022))), F, {"fro": rng.random()}))
        a += v
    for i in range(max(3, int(r * 12))):                                    # inre stenar, så att det aldrig blir hål rakt in
        v = rng.uniform(0, 6.3)
        P, F = d.sten((.42, .34, hv * 1.7), rng.randrange(10 ** 6), 22)
        q = max(.0, r - .36)
        D.append((d.vrid(P, Matrix.Rotation(v + math.pi / 2, 4, 'Z'), (q * math.cos(v), q * math.sin(v), z + hv / 2)), F, {'fro': .3}))
    z += hv * .97
    varv += 1
for i in range(60):                                                         # skolstenar i skarvarna
    t = rng.random()
    a, r = rng.uniform(0, 6.3), R0 + (R1 - R0) * t ** .92 - .075
    P, F = d.sten((rng.uniform(.07, .14), .12, rng.uniform(.04, .07)), rng.randrange(10 ** 6), 16)
    D.append((d.vrid(P, Matrix.Rotation(a + math.pi / 2, 4, "Z"), (r * math.cos(a), r * math.sin(a), t * H)), F, {"fro": rng.random()}))
for x, y, zz, w in ((-.13, -.04, H + .05, .46), (.17, .06, H + .04, .40), (.0, .0, H + .21, .40)):      # toppen
    P, F = d.sten((w, w * .9, .22), rng.randrange(10 ** 6), 26)
    D.append((d.vrid(P, Matrix.Rotation(rng.uniform(0, 6), 4, "Z"), (x, y, zz)), F, {"fro": rng.random()}))
fyll = [(p, f, {"fro": .1}) for p, f in [d.sten((1.25, 1.25, 1.2), 5, 40)]]
fyll[0][0][:, 2] += .35
d.samla("kummel", D, kalk("kalk", True))
L = []
for i in range(34):                                                         # lösa stenar vid foten, nedsjunkna i marken
    a, w = rng.uniform(0, 6.3), rng.uniform(.12, .42)
    r = R0 + rng.uniform(-.05, .42) + w * .2
    P, F = d.sten((w, w * rng.uniform(.65, .95), w * rng.uniform(.5, .75)), rng.randrange(10 ** 6), 24)
    L.append((d.vrid(P, Matrix.Rotation(rng.uniform(0, 6), 4, "Z") @ Matrix.Rotation(rng.uniform(-.3, .3), 4, "X"), (r * math.cos(a), r * math.sin(a), w * .10)), F, {"fro": rng.random()}))
d.samla("fot", L, kalk("gra", False))
print("stenar", len(D), "varv", varv, round(time.time() - t0), "s", flush=True)
G = []
for i in range(80):                                                         # gräs mellan stenarna vid foten, några strån uppe i fogarna
    a = rng.uniform(0, 6.3)
    r = R0 + rng.uniform(-.02, .34)
    G.append((r * math.cos(a), r * math.sin(a), -.01))
d.gras("gras", G, 8, d.grasmat(), (.09, .26))
d.kor("kummel", "kummel", {"snett": ((-3.0, -5.6, 1.7), (0, 0, 1.12), 55), "nara": ((.9, -2.6, 1.5), (.05, 0, 1.25), 60), "fram": ((0, -6.6, 1.5), (0, 0, 1.12), 55), "fot": ((1.9, -2.4, .9), (.25, -.3, .35), 50)})
print("KLAR", round(time.time() - t0), "s")
