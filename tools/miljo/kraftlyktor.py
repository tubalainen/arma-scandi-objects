r"""Kräftskivelyktor (ärende 17): fem papperslyktor på lina mellan två stolpar, tre med ansikten och två randiga dragspel. TAND=1 = kväll. Fram -y, z upp."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as d  # noqa: E402
TAND, VAR = bool(os.environ.get("TAND")), os.environ.get("VARIANT", "")      # VARIANT = lina (bara lina, till hus och träd) eller los (en lykta)
t0 = time.time()
S = s.scen()
rng = random.Random(12)
if TAND:
    S.world.node_tree.nodes["Background"].inputs[1].default_value = .010
    bpy.data.objects["sol"].data.energy *= .004
    S.view_settings.exposure = 2.0


def papper(namn, bild):
    """Tunt papper: tryck, veck, lite blekt upptill och fläckigt, släpper igenom ljus."""
    m = s.Nod("papper_" + namn)
    i = m.n("TexImage")
    i.image = bpy.data.images.load(f"{s.UTB}/lykta_{bild}.png")
    uv = m.n("UVMap")
    m.l(uv.outputs[0], i.inputs[0])
    P, veck, tx = m.pos(), m.attr("veck"), m.attr("tax")
    g = i.outputs[0]
    blek = m.ma("ADD", m.ma("MULTIPLY", m.ramp(tx, .55, 1.), .22), m.ma("MULTIPLY", m.ramp(m.brus(P, 7, 5), .40, .75), .20), k=False)
    g = m.mix(blek, g, (.46, .40, .30))
    g = m.mix(1, g, (.86, .84, .82), "MULTIPLY")
    nx = m.n("SeparateXYZ")                                                 # solen har tagit mest på ena sidan
    m.l(m.n("NewGeometry").outputs["Normal"], nx.inputs[0])
    so = m.ramp(m.ma("ADD", m.ma("MULTIPLY", nx.outputs[0], -.8, k=False), m.ma("MULTIPLY", nx.outputs[1], -.35, k=False), k=False), -.10, .85)
    hsv = m.n("HueSaturation")
    hsv.inputs["Saturation"].default_value = .42
    m.l(g, hsv.inputs["Color"])
    g = m.mix(m.ma("MULTIPLY", so, .72), g, m.mix(.30, hsv.outputs[0], (.44, .40, .32)))
    vr = m.n("TexNoise")
    vr.inputs["Scale"].default_value = 14
    m.l(P, vr.inputs["Vector"])
    skr = m.cell(m.mix(.10, P, vr.outputs["Color"], "ADD"), 17, "DISTANCE_TO_EDGE")      # skrynklor: brutna linjer där papperet vikts
    skr = m.ma("MULTIPLY", m.ramp(skr, .10, .0), m.ramp(m.brus(P, 9, 4), .46, .68))
    g = m.mix(m.ma("MULTIPLY", skr, .16), g, m.mix(1, g, (.45, .40, .34), "MULTIPLY"))
    g = m.mix(m.ma("MULTIPLY", m.ramp(tx, .26, .0), m.ma("MULTIPLY", m.ramp(m.brus(P, 16, 5), .36, .62), .50)), g, (.115, .090, .055))      # smuts och fukt samlas nertill
    g = m.mix(m.ma("MULTIPLY", m.ma("SUBTRACT", 1., veck), .34), g, m.mix(1, g, (.42, .36, .30), "MULTIPLY"))
    ring = m.ma("MULTIPLY", m.ramp(m.brus(P, 5, 3), .600, .615), m.ramp(m.brus(P, 5, 3), .640, .622))      # torkade regnfläckar
    g = m.mix(m.ma("MULTIPLY", ring, .46), g, (.20, .135, .07))
    fib = m.brus(P, 240, 3)
    m.ut(g, .82, m.ma("ADD", fib, m.ma("SUBTRACT", m.ma("MULTIPLY", m.brus(P, 34, 5), 2.6, k=False), m.ma("MULTIPLY", skr, .9, k=False), k=False), k=False), .0013)
    t = m.n("BsdfTranslucent")
    m.l(m.mix(1, g, (1., .93, .80), "MULTIPLY"), t.inputs[0])
    mx = m.n("MixShader")
    mx.inputs[0].default_value = .42
    ut = next(n for n in m.t.nodes if n.type == "OUTPUT_MATERIAL")
    m.l(m.p.outputs[0], mx.inputs[1]), m.l(t.outputs[0], mx.inputs[2]), m.l(mx.outputs[0], ut.inputs[0])
    return m.m


m = s.Nod("trad")
STAL = m.ut((.10, .095, .088), .45, None, .01, .8)
m = s.Nod("papp")
P = m.pos()
PAPP = m.ut(m.mix(m.brus(P, 60, 5), (.075, .056, .038), (.21, .160, .11)), .9, m.brus(P, 200, 3), .0008)
m = s.Nod("rep")
P, A = m.pos(), m.attr("adra", True)
REP = m.ut(m.mix(m.brus(P, 90, 4), (.13, .105, .072), (.27, .225, .16)), .95, m.brus(P, 420, 2), .0012)
m = s.Nod("sladd")
SLADD = m.ut((.018, .022, .018), .55, m.brus(m.pos(), 60, 3), .0006)


def buckla(a, t, f, bukt, bucklor):
    """Radiens faktor vid vinkeln a och höjden t (0-1): ojämn rundning och intryckta partier (vinkel från framsidan, höjd, djup, bredd)."""
    q = 1 + bukt * (np.sin(2 * a + f[0] + 3 * t) * .5 + np.sin(3 * a + f[1] - 4 * t) * .3) * math.sin(math.pi * t)
    for va, vt, dj, br in bucklor:
        av = ((a - va + math.pi) % (2 * math.pi) - math.pi) / br
        q = q * (1 - dj * np.exp(-(av ** 2 + ((t - vt) / (br * .34)) ** 2) ** 1.5))
    return q


def skal(prof, veck, mat, n=128, bukt=0., fro=0, bucklor=()):
    """Vridkropp av papper. prof = [(r, z, vecktopp 0-1)]. veck(k) = radiens faktor runt om. Med uv för trycket."""
    rn = np.random.default_rng(fro)
    prof = np.array(prof, float)
    a = np.linspace(0, 2 * math.pi, n + 1)
    z0, z1 = prof[:, 1].min(), prof[:, 1].max()
    f = rn.uniform(0, 6.3, 3)
    V, VK, TX = [], [], []
    for r, z, vk in prof:
        t = (z - z0) / (z1 - z0)
        q = buckla(a, t, f, bukt, bucklor) * (1 + (veck(a) if veck else 0) * math.sin(math.pi * min(1, max(0, t))) ** .5)
        V += [(r * q[k] * math.sin(a[k]), -r * q[k] * math.cos(a[k]), z) for k in range(n + 1)]      # u = .5 rakt fram
        VK += [vk] * (n + 1)
        TX += [t] * (n + 1)
    m_ = n + 1
    F = [(j * m_ + k, j * m_ + k + 1, (j + 1) * m_ + k + 1, (j + 1) * m_ + k) for j in range(len(prof) - 1) for k in range(n)]
    o = s.objekt("papper", np.array(V), F, mat, {"veck": np.array(VK), "tax": np.array(TX)}, blender=True)
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(prof[:, 0] * 0), np.diff(prof[:, 1])))])
    L /= L[-1]
    uv = o.data.uv_layers.new(name="UVMap")
    idx = np.zeros(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", idx)
    u, v = (idx % m_) / n, L[idx // m_]
    uv.data.foreach_set("uv", np.stack([(u + .5) % 1.0 + (((u + .5) % 1.0 == 0) & (u >= .5)), v], -1).ravel().astype(np.float32))
    return o


def lykta(x, z, vrid, typ, bild, R, fro):
    """Ställer en lykta med ögla i linan vid (x, z). Ljuset hänger inuti."""
    fore = set(bpy.data.objects)
    mat = papper(str(fro), bild)
    BU = {1: ((.9, .40, .10, .55),), 2: ((1.55, .34, .13, .60), (-2.2, .66, .08, .5)), 3: ((-1.35, .62, .12, .55), (2.6, .30, .10, .6)), 4: ((1.45, .68, .10, .50), (-1.7, .28, .14, .62)), 5: ((-.8, .58, .12, .6),)}[fro]      # aldrig mitt i ansiktet
    if typ == "rund":                                                       # rund med ståltrådsribbor vågrätt, papperet buktar mellan dem
        n = 15
        th = np.linspace(math.radians(157), math.radians(23), n * 6 + 1)
        prof = []
        for i, v in enumerate(th):
            t = (i % 6) / 6
            b = abs(math.sin(math.pi * t))
            prof.append((R * math.sin(v) * (1 + .0 * b) - .010 * R / .16 * (b * .55), R * .97 * math.cos(v), 1 - .75 * b))
        skal(prof, None, mat, 160, .022, fro, BU)
        for i in range(0, n * 6 + 1, 6):
            r, h = R * math.sin(th[i]), R * .97 * math.cos(th[i])
            if i in (0, n * 6):
                continue
            a = np.linspace(0, 2 * math.pi, 65)                             # ståltråden följer papperets bucklor
            q = buckla(a, (h - prof[0][1]) / (prof[-1][1] - prof[0][1]), np.random.default_rng(fro).uniform(0, 6.3, 3), .022, BU)
            d.trad([(r * .997 * k * math.sin(v), -r * .997 * k * math.cos(v), h) for v, k in zip(a, q)], .0007, STAL, 5)
        zt, zb, r0 = R * .97 * math.cos(math.radians(23)), R * .97 * math.cos(math.radians(157)), R * math.sin(math.radians(23))
    else:                                                                   # dragspel: täta veck, tunnformad
        n, H = 26, R * 2.5
        prof = []
        for i in range(n * 4 + 1):
            t = i / (n * 4)
            topp = 1 - abs((i % 4) / 2 - 1)
            r = R * (.50 + .50 * math.sin(math.pi * (.06 + .88 * t)) ** .7)
            prof.append((r * (1 - .085 * topp), -H / 2 + H * t, 1 - topp))
        skal(prof, None, mat, 128, .030, fro, BU)
        zt, zb, r0 = H / 2, -H / 2, prof[0][0]
    for h, tj in ((zt, .012), (zb, .008)):                                  # pappringar upptill och nedtill
        d.svarvad([(r0 * 1.02, -tj / 2), (r0 * 1.035, -tj / 2), (r0 * 1.035, tj / 2), (r0 * 1.02, tj / 2), (r0 * .93, tj / 2), (r0 * .93, -tj / 2), (r0 * 1.02, -tj / 2)], 0, 0, h, PAPP, 48)
    d.svarvad([(.001, 0), (r0 * .96, 0), (r0 * .96, .002), (.001, .002)], 0, 0, zb, PAPP, 32)
    d.trad([(-r0 * .98, 0, zt), (-r0 * .80, 0, zt + .035), (0, 0, zt + .085), (r0 * .80, 0, zt + .035), (r0 * .98, 0, zt)], .0011, STAL, 8, mjuk=8)
    d.trad([(0, .004, zt + .080), (0, .006, zt + .098), (0, 0, zt + .110), (0, -.006, zt + .098), (0, -.004, zt + .080)], .0010, STAL, 6, mjuk=6)
    d.trad([(0, 0, zt + .11), (.004, .012, zt + .03), (.0, .0, zt - .05), (0, 0, zt - .08)], .0022, SLADD, 8, mjuk=6)
    m_ = s.Nod("lampa" + str(fro))
    if TAND:
        m_.p.inputs["Emission Color"].default_value, m_.p.inputs["Emission Strength"].default_value = (1, .60, .26, 1), 2.
        l = bpy.data.lights.new("l", "POINT")
        l.energy, l.color, l.shadow_soft_size = .62, (1, .60, .28), .03
        o = bpy.data.objects.new("ljus", l)
        o.location = (0, 0, zt - .125)
        o.visible_camera = False
        S.collection.objects.link(o)
    d.svarvad([(.001, -.040), (.012, -.036), (.017, -.024), (.016, -.010), (.010, .004), (.009, .022), (.001, .024)], 0, 0, zt - .10, m_.ut((.62, .58, .50), .3), 20)
    M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(rng.uniform(-.07, .07), 4, "Y") @ Matrix.Rotation(rng.uniform(-.06, .06), 4, "X") @ Matrix.Rotation(vrid, 4, "Z") @ Matrix.Translation((0, 0, -(zt + .110)))
    for o in set(bpy.data.objects) - fore:
        o.matrix_world = M @ o.matrix_basis


L, HO = 2.6, 2.42                                                           # halva avståndet mellan stolparna, linans fäste
SAG = .34
lina = lambda x: HO - SAG * (1 - (x / L) ** 2)
TR = d.tramat("stolpe", (.235, .228, .212), (.078, .074, .068), (.115, .088, .062), .12, 0., .42)
if not VAR:
    D = []
    for sx in (-1, 1):
        D.append(d.stock((sx * L, 0, -.55), (sx * (L + .045), .01, 2.62), .049, .039, 31 + sx, .008, 40, 20, 7, 0.))
    d.samla("stolpar", D, TR)
    for sx in (-1, 1):
        x = sx * (L + .040)
        for k in range(3):                                                      # linan lindad runt stolpen
            d.trad([(x + .0465 * math.cos(v), .0465 * math.sin(v), HO - .012 + k * .010 + .010 * v / 6.28) for v in np.linspace(0, 2 * math.pi, 25)], .0046, REP, 8)
        d.trad([(x, -.047, HO), (x + sx * .008, -.055, HO - .06), (x + sx * .002, -.050, HO - .17)], .0044, REP, 8, mjuk=6)
        d.trad([(x + .04 * sx, .0, 2.30), (x + sx * .28, .05, 1.25), (x + sx * .62, .10, -.02)], .0042, REP, 8, mjuk=10)      # stag ned till en pinne
        P_, F_, A_ = d.stock((x + sx * .66, .105, -.22), (x + sx * .60, .098, .13), .017, .015, 60 + sx, .01, 10, 12, 1, 0.)
        s.objekt("pinne", P_, F_, TR, {k: (np.broadcast_to(v, (len(P_),)) if np.ndim(v) == 0 else v) for k, v in A_.items()}, blender=True)
if VAR == "lina":                                                          # öglor i ändarna, att fästa i en vägg eller ett träd
    for sx in (-1, 1):
        d.trad([(sx * L, 0, HO), (sx * (L + .05), 0, HO + .022), (sx * (L + .10), 0, HO + .004), (sx * (L + .05), 0, HO - .016), (sx * (L - .01), 0, HO - .004)], .0046, REP, 8, mjuk=6)
        for k in range(4):
            d.trad([(sx * (L - .015 - k * .008), .0075 * math.cos(v), HO - .004 + .0085 * math.sin(v)) for v in np.linspace(0, 6.28, 13)], .0024, REP, 6)
        d.trad([(sx * (L + .085), -.03, HO + .004), (sx * (L + .092), .0, HO + .004), (sx * (L + .092), .06, HO + .004)], .0050, STAL, 8)      # kraftig krok
if VAR != "los":
    XS = np.linspace(-L - .012, L + .012, 61)
    d.trad([(x, .0, lina(x)) for x in XS], .0046, REP, 10)
    sl = [(x, .010 * math.sin(x * 4.4), lina(x) - .010 - .012 * abs(math.sin(x * 5.2))) for x in np.linspace(-L - .010, L + .010, 121)]
    d.trad(sl, .0030, SLADD, 8)
    for x in np.arange(-2.2, 2.3, .44):                                         # sladden är surrad vid linan med snöre
        d.trad([(x + .002 * v, .0095 * math.cos(v * 2.2), lina(x) - .009 + .0165 * math.sin(v * 2.2)) for v in np.linspace(0, 8, 31)], .0011, REP, 5)
    for x, vr, typ, bi, R, fro in ((-1.86, .20, "rand", "rand1", .098, 1), (-1.02, -.16, "rund", "farbror", .172, 2), (-.06, .10, "rund", "blink", .182, 3), (.92, .24, "rund", "gumma", .166, 4), (1.80, -.3, "rand", "rand2", .102, 5)):
        lykta(x, lina(x), vr, typ, bi, R, fro)
else:
    lykta(0, 2.10, .0, "rund", "farbror", .172, 2)
print("bygge", round(time.time() - t0), "s", flush=True)
B = ("_" + VAR if VAR else "") + ("_tand" if TAND else "")
d.kor("kraftlyktor" + B, "kraft" + B, {"fram": ((0, -9.6, 1.55), (0, 0, 1.55), 52), "snett": ((-5.6, -5.6, 1.6), (.0, 0, 1.62), 48), "ansikten": ((-.5, -2.4, 1.74), (-.5, 0, 1.86), 50), "nara": ((.95, -1.1, 1.80), (.93, 0, 1.86), 50), "los": ((-.5, -1.5, 1.95), (0, 0, 1.86), 60)})
print("KLAR", round(time.time() - t0), "s")
