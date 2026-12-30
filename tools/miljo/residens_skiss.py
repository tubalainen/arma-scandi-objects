r"""Skiss av Residensstadens torg i Blender: hela torget uppifrån och i ögonhöjd. Enkla former med rätt mått.

    blender.exe -b --factory-startup --python tools\miljo\residens_skiss.py -- <fbx-mapp> <ut-början> <res_-mapp> [vy ...]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv.index("--")
IN, UT, RES, *VAL = sys.argv[A + 1:]
sys.argv[A + 1:] = [IN, UT, "ingen"]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
import torget_bild as T, residens as R, bild  # noqa: E402,E401
S = bpy.context.scene
C = S.collection
S.render.resolution_x, S.render.resolution_y = 1600, 1000
rng = random.Random(8)
M = lambda n, f, me=0, ro=.6: bpy.data.materials.get(n) or bild.material(n, f, me, ro)
SVART, GRANIT, ROSTGR, VIT, TRA = M("svart", (.018, .020, .022), .2, .45), M("granit", (.155, .150, .145), 0, .75), M("rodgranit", (.15, .075, .058), 0, .55), M("vit", (.42, .41, .37), 0, .55), M("tra", (.24, .155, .09), 0, .7)
PLAT, BARK, BET = M("plat", (.20, .23, .23), .5, .45), M("bark", (.12, .095, .07), 0, .9), M("betong", (.25, .24, .22), 0, .7)
GLAS, VATT = M("glas", (.85, .92, .92), 0, .05), M("vatten", (.05, .075, .07), 0, .04)
for m, tr in ((GLAS, .9), (VATT, .55)):
    m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = tr


def sten(namn, vrid):
    m = bpy.data.materials.new(namn)
    m.use_nodes = True
    t = m.node_tree
    N, l, b = (lambda n: t.nodes.new("ShaderNode" + n)), t.links, t.nodes["Principled BSDF"]
    co, mp, a, h, bu, no, mx = N("TexCoord"), N("Mapping"), N("TexImage"), N("TexImage"), N("Bump"), N("TexNoise"), N("MixRGB")
    a.image, h.image = bpy.data.images.load(f"{RES}/res_{namn}_farg.png"), bpy.data.images.load(f"{RES}/res_{namn}_hojd.png")
    h.image.colorspace_settings.name = "Non-Color"
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (1 / 2.8,) * 3, (0, 0, math.radians(vrid))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .16, 6
    r = N("ValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.30, .285, .26, 1), (.56, .53, .49, 1)
    mx.blend_type, mx.inputs[0].default_value = "MULTIPLY", 1
    bu.inputs["Distance"].default_value, bu.inputs["Strength"].default_value = .012, .7
    b.inputs["Roughness"].default_value = .72
    for x, y in ((co.outputs["Object"], mp.inputs[0]), (mp.outputs[0], a.inputs[0]), (mp.outputs[0], h.inputs[0]), (co.outputs["Object"], no.inputs["Vector"]), (no.outputs[0], r.inputs[0]), (a.outputs[0], mx.inputs[1]), (r.outputs[0], mx.inputs[2]), (mx.outputs[0], b.inputs["Base Color"]), (h.outputs[0], bu.inputs["Height"]), (bu.outputs[0], b.inputs["Normal"])):
        l.new(x, y)
    return m


def yta(namn, P, mat, z):
    m = bpy.data.meshes.new(namn)
    m.from_pydata([(x, y, z) for x, y in P], [], [tuple(range(len(P)))])
    m.materials.append(mat)
    o = bpy.data.objects.new(namn, m)
    if m.polygons[0].normal.z < 0:
        m.flip_normals()
    C.objects.link(o)


class Bygg:
    """En enkel modell av lådor, rör och ytor i ett nät."""
    def __init__(s):
        s.v, s.f, s.m, s.mats = [], [], [], []

    def lagg(s, v, f, mat):
        n = len(s.v)
        if mat not in s.mats:
            s.mats.append(mat)
        s.v += [tuple(p) for p in v]
        s.f += [tuple(n + i for i in q) for q in f]
        s.m += [s.mats.index(mat)] * len(f)

    def lada(s, c, d, mat, vr=0):
        R_ = Matrix.Rotation(math.radians(vr), 3, "Z")
        s.lagg([Vector(c) + R_ @ Vector((x * d[0] / 2, y * d[1] / 2, z * d[2] / 2)) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    def svarv(s, prof, mat, n=16, c=(0, 0), vr=0.):
        s.lagg([(c[0] + math.cos(2 * math.pi * i / n + vr) * r, c[1] + math.sin(2 * math.pi * i / n + vr) * r, z) for r, z in prof for i in range(n)],
               [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], mat)

    def ror(s, P, r0, r1, mat, n=8):
        P, u, v = [Vector(p) for p in P], None, []
        for j, p in enumerate(P):
            d = (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized()
            u = (d.orthogonal() if u is None else u - d * u.dot(d)).normalized()
            r = r0 + (r1 - r0) * j / (len(P) - 1)
            v += [p + (u * math.cos(2 * math.pi * i / n) + d.cross(u) * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
        s.lagg(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)], mat)

    def klar(s, namn, slat=False):
        m = bpy.data.meshes.new(namn)
        m.from_pydata(s.v, [], s.f)
        for x in s.mats:
            m.materials.append(x)
        m.polygons.foreach_set("material_index", s.m)
        if slat:
            m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
            m.set_sharp_from_angle(angle=.7)
        return [(m, (0, 0, 0), 1.)]


def lov():
    m = bpy.data.materials.new("lov")
    m.use_nodes = True
    t = m.node_tree
    N, l = (lambda n: t.nodes.new("ShaderNode" + n)), t.links
    oi, r, d, tr, ad = N("TexCoord"), N("ValToRGB"), N("BsdfDiffuse"), N("BsdfTranslucent"), N("AddShader")
    no = N("TexNoise")
    no.inputs["Scale"].default_value = 5
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.022, .042, .010, 1), (.055, .088, .022, 1)
    l.new(oi.outputs["Object"], no.inputs[0]), l.new(no.outputs[0], r.inputs[0]), l.new(r.outputs[0], d.inputs[0]), l.new(r.outputs[0], tr.inputs[0])
    l.new(d.outputs[0], ad.inputs[0]), l.new(tr.outputs[0], ad.inputs[1]), l.new(ad.outputs[0], t.nodes["Material Output"].inputs[0])
    return m


LOV = lov()


def lind(fro):
    """Hamlad lind: rak stam och en klippt krona som når ihop med grannens."""
    b, g = Bygg(), random.Random(fro)
    b.ror([(0, 0, 0), (.02, .01, 1.2), (-.01, .02, 2.5), (.02, 0, 3.4)], .15, .11, BARK, 10)
    for i in range(7):
        a = 2 * math.pi * i / 7 + g.uniform(-.2, .2)
        b.ror([(0, 0, 2.3 + .12 * i), (math.cos(a) * .7, math.sin(a) * .7, 3.2), (math.cos(a) * 1.3, math.sin(a) * 1.6, 4.3)], .05, .02, BARK, 6)
    v, f = [], []
    HX, HY, Z0, Z1 = 1.75, 3.12, 2.45, 6.1                                  # halva djupet, halva längden i raden, underkant, överkant
    for i in range(24000):
        q = [g.uniform(-1, 1) for _ in range(3)]
        k = g.random()
        s = g.choice((-1, 1))
        if k < .40:
            q[0] = s
        elif k < .52:
            q[1] = s
        elif k < .74:
            q[2] = 1
        elif k < .84:
            q[2] = -1
        p = Vector((q[0] * HX, q[1] * HY, (Z0 + Z1) / 2 + q[2] * (Z1 - Z0) / 2))
        n = noise.noise(p * .9 + Vector((fro * 7.1, 0, 0))) * .30 + noise.noise(p * 2.7) * .14
        p += Vector((q[0], q[1] * .4, q[2])) * (n + g.uniform(-.13, .05))
        a = Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized()
        c = a.cross(Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1)))).normalized()
        r = g.uniform(.045, .075)
        n_ = len(v)
        v += [p - a * r, p + c * r * .8, p + a * r * 1.2, p - c * r * .8]
        f.append((n_, n_ + 1, n_ + 2, n_ + 3))
    b.lagg(v, f, LOV)
    v, f = [], []                                                           # stora mörka blad inuti: man ska inte se rakt igenom kronan
    for i in range(5000):
        p = Vector((g.uniform(-.80, .80) * HX, g.uniform(-.97, .97) * HY, (Z0 + Z1) / 2 + g.uniform(-.86, .86) * (Z1 - Z0) / 2))
        a, c = (Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized() * .15 for _ in range(2))
        n_ = len(v)
        v += [p - a, p + c, p + a, p - c]
        f.append((n_, n_ + 1, n_ + 2, n_ + 3))
    b.lagg(v, f, M("inne", (.012, .022, .006), 0, 1))
    return b.klar(f"lind{fro}")


def lykta():
    b = Bygg()
    b.svarv([(.0, .0), (.085, .0), (.085, .55), (.05, .62), (.048, 4.05), (.02, 4.06)], SVART)
    b.svarv([(.045, 4.05), (.06, 4.10), (.25, 4.46), (.24, 4.46), (.05, 4.10)], GLAS, 20)
    b.svarv([(.0, 4.56), (.20, 4.50), (.275, 4.46), (.255, 4.45), (.0, 4.52)], SVART, 20)
    b.svarv([(.0, 4.14), (.04, 4.16), (.045, 4.30), (.0, 4.33)], VIT, 10)
    return b.klar("lykta", True)


def flagga():
    b, H = Bygg(), 12.
    b.svarv([(.0, .0), (.16, .0), (.16, .25), (.075, .27), (.035, H), (.06, H + .02), (.06, H + .09), (.0, H + .12)], VIT, 14)
    bla, gul = M("bla", (.02, .10, .30), 0, .8), M("gul", (.72, .47, .04), 0, .8)
    nx, nz, L_, Hf = 40, 25, 3.0, 1.88
    P = lambda i, j: (.05 + L_ * i / nx, .22 * math.sin(i * .30 + j * .05) * (i / nx) ** .8, H - .15 - Hf * j / nz - .30 * (i / nx) ** 1.6)
    for fa, vill in ((bla, False), (gul, True)):
        F = [(i, j) for i in range(nx) for j in range(nz) if (12.5 <= i < 17.5 or 10 <= j < 15) == vill]
        b.lagg([P(i + a, j + c) for i, j in F for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))], [tuple(range(4 * k, 4 * k + 4)) for k in range(len(F))], fa)
    return b.klar("flagga", True)


def kiosk():
    b, R8 = Bygg(), math.pi / 8
    b.svarv([(2.0, 0), (2.0, .28), (1.93, .30)], GRANIT, 8, vr=R8)
    b.svarv([(1.92, .28), (1.92, 1.02), (1.97, 1.03), (1.97, 1.09), (1.90, 1.10)], VIT, 8, vr=R8)
    b.svarv([(1.86, 1.1), (1.86, 2.3)], M("ruta", (.03, .04, .045), .1, .12), 8, vr=R8)
    for i in range(8):
        a = R8 + 2 * math.pi * i / 8
        b.lada((math.cos(a) * 1.88, math.sin(a) * 1.88, 1.35), (.14, .14, 2.1), VIT, math.degrees(a))
        a = 2 * math.pi * i / 8
        b.lada((math.cos(a) * 1.75, math.sin(a) * 1.75, 1.7), (.05, .05, 1.2), VIT, math.degrees(a))
    b.svarv([(1.88, 2.28), (1.98, 2.32), (1.98, 2.52), (2.30, 2.60), (2.30, 2.68)], VIT, 8, vr=R8)
    b.svarv([(2.33, 2.67), (1.9, 2.86), (1.55, 3.10), (1.0, 3.36), (.45, 3.50), (.14, 3.54), (.10, 3.72), (.0, 3.80)], PLAT, 8, vr=R8)
    return b.klar("kiosk")


def kur():
    b = Bygg()
    for x in (-2.1, -.7, .7, 2.1):
        b.lada((x, -.68, 1.15), (.06, .06, 2.3), SVART)
    for x in (-2.1, 2.1):
        b.lada((x, .45, 1.15), (.06, .06, 2.3), SVART)
        b.lada((x, -.12, 1.25), (.012, 1.0, 1.7), GLAS)
    b.lada((0, -.68, 1.25), (4.1, .012, 1.7), GLAS)
    n = 12
    tak = [(x, -.85 + 1.7 * i / n, 2.30 + .30 * math.sin(math.pi * i / n) + d) for d in (0, .03) for x in (-2.25, 2.25) for i in range(n + 1)]
    b.lagg(tak, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [(2 * n + 2 + i, 3 * n + 3 + i, 3 * n + 4 + i, 2 * n + 3 + i) for i in range(n)], PLAT)
    b.lada((0, -.42, .46), (2.4, .36, .05), TRA)
    for x in (-1, 1):
        b.lada((x, -.42, .22), (.05, .3, .44), SVART)
    return b.klar("kur")


def blomtrad(fro):
    """Svart stolpe med korgar i tre höjder."""
    b, g = Bygg(), random.Random(fro)
    b.svarv([(.0, 0), (.13, 0), (.13, .05), (.07, .09), (.06, .7)], SVART, 12)
    b.ror([(0, 0, .6), (.02, 0, 1.0), (.18, 0, 1.4), (.20, 0, 2.0), (.02, 0, 2.5), (0, 0, 2.65)], .06, .045, SVART, 10)
    bl = [M(f"blom{i}", f_, 0, .8) for i, f_ in enumerate(((.62, .42, .05), (.52, .50, .40), (.36, .07, .12), (.07, .13, .03), (.05, .095, .025)))]
    for x, y, z, r in ((0, 0, 2.68, .40), (-.46, .10, 1.62, .36), (.52, -.10, 1.25, .36)):
        if z < 2.5:
            b.ror([(.05 if x < 0 else .18, 0, z - .35), (x * .6, y, z - .30), (x, y, z - .02)], .035, .03, SVART, 8)
        b.svarv([(.05, z), (r * .7, z + .02), (r, z + .22), (r * .96, z + .22), (r * .6, z + .18)], TRA, 16, (x, y))
        for i in range(420):
            a, q = g.uniform(0, 6.283), math.sqrt(g.random()) * r * 1.12
            c = Vector((x + math.cos(a) * q, y + math.sin(a) * q, z + .20 + .24 * (1 - (q / r) ** 2 * .75) * g.uniform(.5, 1.1) - (.18 * g.random() if q > r else 0)))
            u, w = Vector((g.gauss(0, 1), g.gauss(0, 1), .4)).normalized(), Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized()
            w = u.cross(w).normalized()
            k = g.uniform(.022, .042)
            b.lagg([c - u * k, c + w * k, c + u * k, c - w * k], [(0, 1, 2, 3)], bl[g.choice((0, 0, 1, 2, 3, 3, 4, 4))])
    return b.klar(f"blomtrad{fro}")


def fontanen():
    """Låg avlång granitbassäng med bred kant att sitta på, tre stenar med vatten."""
    b, L_, B_ = Bygg(), 11.9, 3.4
    k = .45
    b.lada((0, B_ / 2 - k / 2, .22), (L_, k, .44), GRANIT), b.lada((0, -B_ / 2 + k / 2, .22), (L_, k, .44), GRANIT)
    b.lada((L_ / 2 - k / 2, 0, .22), (k, B_ - 2 * k, .44), GRANIT), b.lada((-L_ / 2 + k / 2, 0, .22), (k, B_ - 2 * k, .44), GRANIT)
    b.lada((0, 0, .05), (L_ - .5, B_ - .5, .1), M("morkgranit", (.10, .10, .10), 0, .6))
    b.lada((0, 0, .27), (L_ - .85, B_ - .85, .06), VATT)
    for x, h in ((-3.6, .85), (.3, 1.25), (3.9, .65)):
        b.svarv([(.42, .1), (.40, h * .7), (.36, h), (.30, h + .02), (.0, h - .02)], ROSTGR, 9, (x, .1 * h))
        for i in range(17):
            a = 2 * math.pi * i / 17 + .3 * math.sin(i * 5)
            b.ror([(x + math.cos(a) * r, .1 * h + math.sin(a) * r, z) for r, z in ((.30, h + .02), (.40, h + .0), (.46, h * .7), (.50, .30))], .005, .010, M("strale", (.45, .52, .54), 0, .1), 4)
    return b.klar("fontan")


def vagbank():
    """Egen bänk: ett mjukt böljande band i ljus betong."""
    b, n, m_ = Bygg(), 70, 10
    v = []
    for sida in (0, 1):
        for i in range(n + 1):
            s_ = i / n
            y = -3.4 + 6.8 * s_
            for j in range(m_ + 1):
                t = 2 * j / m_ - 1
                w = .52 + .10 * math.sin(s_ * 9 + 1)
                h = .43 + .17 * math.sin(s_ * 2 * math.pi * 1.5 + .4) * (1 - .35 * t) + .05 * t * math.sin(s_ * 12)
                v.append((.55 * math.sin(s_ * 5.2) + t * w, y, h - (0 if sida == 0 else (h - .02) * (1 - .25 * abs(t)))))
    N_ = (n + 1) * (m_ + 1)
    q = lambda o, i, j: o + i * (m_ + 1) + j
    f = [(q(0, i, j), q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j)) for i in range(n) for j in range(m_)]
    f += [(q(0, i, j), q(0, i + 1, j), q(N_, i + 1, j), q(N_, i, j)) for i in range(n) for j in (0, m_)] + [(q(0, i, j), q(0, i, j + 1), q(N_, i, j + 1), q(N_, i, j)) for i in (0, n) for j in range(m_)]
    b.lagg(v, f, BET)
    return b.klar("vagbank", True)


def bank(mat, L_, trad=False):
    b = Bygg()
    if trad:
        for i in range(5):
            b.lada((0, -.20 + .10 * i, .45), (L_, .085, .05), mat)
        for x in (-L_ / 2 + .3, L_ / 2 - .3):
            b.lada((x, 0, .21), (.08, .42, .42), SVART)
    else:
        b.lada((0, 0, .39), (L_, .55, .16), mat)
        for x in (-L_ / 2 + .35, L_ / 2 - .35):
            b.lada((x, 0, .155), (.35, .42, .31), mat)
    return b.klar("bank")


def korg():
    b = Bygg()
    b.svarv([(.0, .02), (.21, .02), (.22, .78), (.24, .79), (.24, .84), (.15, .92), (.0, .94)], M("gronplat", (.03, .055, .045), .1, .5), 18)
    return b.klar("korg", True)


def statyn():
    """Svärdsbryterskan i ungefär 1,3 gånger naturlig storlek på sitt block, på två låga granitsteg."""
    ut = []
    fil = os.environ.get("STATY")
    if fil and os.path.exists(fil):
        with bpy.data.libraries.load(fil) as (a, c):
            c.objects = [n for n in a.objects if n not in ("mark", "kam", "sol")]
        for o in c.objects:
            C.objects.link(o)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        z0 = .335 - (.452 - .004 - float(os.environ.get("HJ", ".62"))) * 1.3
        for o in list(c.objects):
            if o.type == "MESH":
                m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
                m.transform(Matrix.Translation((0, 0, z0)) @ Matrix.Scale(1.3, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ o.matrix_world)
                ut.append((m, (0, 0, 0), 1.))
            bpy.data.objects.remove(o)
    return ut


FORM = {"Torglykta": [lykta()], "Torgflagga": [flagga()], "Busskur": [kur()], "Blomtrad": [blomtrad(1), blomtrad(2)], "Trabank": [bank(TRA, 2.6, True)], "Papperskorg": [korg()], "Svardsbryterskan": [statyn()]}
SPEL = {"Torgkiosk": ("Torgkiosk",), "Torgfontan": ("Torgfontan", "Torgfontan_Vatten"), "Vagbank": ("Vagbank",), "Stenbank": ("Stenbank",), "Svardsbryterskan": ("Residens_Steg",)}      # de riktiga spelmodellerna


def spel(n, x, z, v):
    o = T.hamta(n, 0).copy()
    o.location, o.rotation_euler = (x, z, 0), (0, 0, -math.radians(v))
    C.objects.link(o)


forra = 0
rakna = 0
for n, x, z, v in R.DELAR:
    v = {"Lind_Klippt": 90, "Torgflagga": 200, "Torgfontan": 90}.get(n, v)
    if n == "Lind_Klippt":
        forra = rng.choice([k for k in (1, 2, 3) if k != forra])             # aldrig två lika bredvid varandra
        spel(f"Lind_Klippt_0{forra}", x, z, (0 if z > 60 else 90) + rng.choice((0, 180)))
        rakna += 1
        continue
    for k in SPEL.get(n, ()):
        spel(k, x, z, v - (90 if n == "Vagbank" else 0))
    if n in FORM:
        for m, d, s in rng.choice(FORM[n]):
            o = bpy.data.objects.new(n, m)
            o.location, o.rotation_euler = (x, z, 0), (0, 0, -math.radians(v))
            C.objects.link(o)
    elif n not in SPEL:
        o = T.hamta(n, 0).copy()
        o.location, o.rotation_euler = (x, z, 0), (0, 0, -math.radians(v))
        C.objects.link(o)
    rakna += 1
# ------------------------------------------------------------------ stenläggningen
bpy.data.objects.remove(bpy.data.objects["mark"])
BAGE, ROD, MORK = sten("bage", 0), sten("rod", 0), sten("mork", 0)
X, Z, ZS = R.BRED / 2, R.LANG / 2, -R.MITT                                  # ZS = statyns läge längs torget
yta("bage", [(-X, -Z), (X, -Z), (X, Z), (-X, Z)], BAGE, 0)
ram = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
rand = lambda x0, z0, x1, z1, lag: (yta("mork", ram(x0, z0, x1, z1), MORK, .002 + lag), yta("rod", ram(x0 + (.35 if x1 - x0 < z1 - z0 else 0), z0 + (0 if x1 - x0 < z1 - z0 else .35), x1 - (.35 if x1 - x0 < z1 - z0 else 0), z1 - (0 if x1 - x0 < z1 - z0 else .35)), ROD, .004 + lag))
rand(-1.35, -Z, 1.35, 26.0, 0)                                              # mittaxeln, från rådhuset till fontänen
rand(-1.35, 40.5, 1.35, Z, 0)
for z in (-12.0, 12.0):                                                     # två tvärband delar golvet i fält
    rand(-X, z - 1.1, X, z + 1.1, .001)
rund = lambda r, n=72: [(math.cos(2 * math.pi * i / n) * r, ZS + math.sin(2 * math.pi * i / n) * r) for i in range(n)]
yta("ringm", rund(8.3), MORK, .008), yta("ring", rund(7.95), BAGE, .010), yta("ring2", rund(4.4), MORK, .012), yta("ring3", rund(4.05), ROD, .014)
K = M("kantsten", (.17, .165, .155), 0, .7)
b = Bygg()
for x in (-X - .15, X + .15):
    b.lada((x, 0, -.04), (.3, R.LANG + .6, .10), K)
for z in (-Z - .15, Z + .15):
    b.lada((0, z, -.04), (R.BRED, .3, .10), K)
C.objects.link(bpy.data.objects.new("kant", b.klar("kant")[0][0]))
yta("mark", ram(-300, -300, 300, 300), M("asfalt", (.062, .062, .060), 0, .92), -.09)
print("delar", rakna)
k = S.camera.data
k.clip_end = 900
VY = {"uppe": ((70, 84, 88), (1, 9, 0), 36), "plan": ((0, .01, 200), (0, 0, 0), 50), "oga": ((3.0, -1.5, 1.7), (-.6, -40, 2.6), 27), "staty": ((5.6, -20.5, 1.65), (-.2, -32.5, 1.9), 30), "skola": ((-2.8, 11.5, 1.7), (.8, 44, 1.6), 27),
      "rad": ((13.8, -48, 1.7), (17.5, -8, 2.3), 28),
      "vatten": ((-3.4, 24.5, 1.7), (.8, 34, .5), 28), "golv": ((1.2, -18.5, 1.7), (.4, -23.5, 0), 30), "kiosk": ((3.5, 45.5, 1.7), (8.5, 55.5, 1.7), 30)}
for n, (fr, ti, li) in VY.items():
    if VAL and n not in VAL:
        continue
    k.type = "ORTHO" if n == "plan" else "PERSP"
    k.ortho_scale = 140
    if n == "plan":
        S.render.resolution_x, S.render.resolution_y = 1600, 700
        S.camera.location, S.camera.rotation_euler = (0, 0, 200), (0, 0, math.pi / 2)
        S.render.filepath = f"{UT}{n}.png"
        bpy.ops.render.render(write_still=True)
        S.render.resolution_x, S.render.resolution_y = 1600, 1000
        continue
    bild.ta(f"{UT}{n}.png", fr, ti, li)
print("SKISS KLAR")
