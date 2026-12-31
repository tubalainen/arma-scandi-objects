r"""Etapp 3 (ärende 17): gemensamt för sagofigurerna. Ljus som i spelet, marken, rör med varierande tjocklek och material för rot, sten och mossa.
Formerna byggs i form.Falt (y upp, fram +z) och vänds till Blender (z upp, fram -y) i objekt()."""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild  # noqa: E402
TMP = os.environ.get("MILJOTMP", "Q:/Claude/skandinaviska objekt/.tmp/miljo")
UTB = TMP + "/e3"
os.makedirs(UTB, exist_ok=True)


def scen(res=(1000, 1100), n=48, mark=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bild.scen(res, int(os.environ.get("PROV", n)), .8)
    w = S.world.node_tree
    sk = w.nodes.new("ShaderNodeTexSky")
    sk.sky_type, sk.sun_disc, sk.sun_elevation, sk.sun_rotation = "NISHITA", False, math.radians(42), math.radians(145)
    w.links.new(sk.outputs[0], w.nodes["Background"].inputs[0])
    w.nodes["Background"].inputs[1].default_value = .22
    S.view_settings.look, S.view_settings.exposure = "AgX - Medium High Contrast", 1.0
    bpy.data.objects["sol"].rotation_euler = (math.radians(48), 0, math.radians(35))      # snett framifrån, från vänster i bild
    S.render.image_settings.file_format = "PNG"
    if mark:
        m = Nod("mark")
        g = m.n("TexCoord").outputs["Object"]
        i = m.n("TexImage")
        i.image = bpy.data.images.load(f"{TMP}/spel/GrassLawn_01_BCR.png")
        mp = m.n("Mapping")
        mp.inputs["Scale"].default_value = (.35, .35, 1)
        m.l(g, mp.inputs[0]), m.l(mp.outputs[0], i.inputs[0])
        m.ut(m.mix(1, i.outputs[0], (1.5, 1.55, 1.3), "MULTIPLY"), .95)
        bpy.ops.mesh.primitive_plane_add(size=80)
        bpy.context.object.data.materials.append(m.m)
        bpy.context.object.name = "mark"
    return S


class Nod:
    """Kort skrivsätt för materialnoder."""
    def __init__(s, namn):
        s.m = bpy.data.materials.new(namn)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.p = s.t.nodes["Principled BSDF"]

    def n(s, typ):
        return s.t.nodes.new("ShaderNode" + typ)

    def l(s, a, b):
        s.t.links.new(a, b)

    def _in(s, x, inp):
        if isinstance(x, (int, float)):
            inp.default_value = x if not hasattr(inp.default_value, "__len__") else (x, x, x, 1)[:len(inp.default_value)]
        elif isinstance(x, tuple):
            inp.default_value = (*x, 1)[:len(inp.default_value)]
        else:
            s.l(x, inp)

    def ma(s, op, a, b=0., c=None, k=True):
        q = s.n("Math")
        q.operation, q.use_clamp = op, k
        s._in(a, q.inputs[0]), s._in(b, q.inputs[1])
        if c is not None:
            s._in(c, q.inputs[2])
        return q.outputs[0]

    def mix(s, f, a, b, typ="MIX"):
        q = s.n("MixRGB")
        q.blend_type = typ
        s._in(f, q.inputs[0]), s._in(a, q.inputs[1]), s._in(b, q.inputs[2])
        return q.outputs[0]

    def brus(s, v, sk, det=6, ro=.55):
        q = s.n("TexNoise")
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value, q.inputs["Roughness"].default_value = sk, det, ro
        s.l(v, q.inputs["Vector"])
        return q.outputs["Fac"]

    def cell(s, v, sk, typ="F1", ut="Distance"):
        q = s.n("TexVoronoi")
        q.feature, q.inputs["Scale"].default_value = typ, sk
        s.l(v, q.inputs["Vector"])
        return q.outputs[ut]

    def ramp(s, x, a, b):
        q = s.n("MapRange")
        q.interpolation_type = "SMOOTHSTEP"
        s._in(x, q.inputs[0])
        q.inputs[1].default_value, q.inputs[2].default_value = a, b
        return q.outputs[0]

    def pos(s):
        return s.n("NewGeometry").outputs["Position"]

    def upp(s):
        q = s.n("SeparateXYZ")
        s.l(s.n("NewGeometry").outputs["Normal"], q.inputs[0])
        return q.outputs[2]

    def attr(s, namn, vek=False):
        q = s.n("Attribute")
        q.attribute_name = namn
        return q.outputs["Vector" if vek else "Fac"]

    def ut(s, farg, strav=.8, hojd=None, d=.01, metall=0.):
        s._in(farg, s.p.inputs["Base Color"]), s._in(strav, s.p.inputs["Roughness"]), s._in(metall, s.p.inputs["Metallic"])
        if hojd is not None:
            b = s.n("Bump")
            b.inputs["Distance"].default_value = d
            s.l(hojd, b.inputs["Height"]), s.l(b.outputs[0], s.p.inputs["Normal"])
        return s.m


def mossa(m, farg, hojd, tack=.55, m0=.35):
    """Mossa där ytan vetter uppåt, med ojämn kant. Ger ny färg och höjd."""
    P = m.pos()
    k = m.ramp(m.ma("ADD", m.upp(), m.ma("MULTIPLY", m.ma("SUBTRACT", m.brus(P, 5, 5), .5, k=False), 1.7, k=False), k=False), m0, m0 + .16)
    k = m.ma("MULTIPLY", k, m.ramp(m.brus(P, 1.7, 3), .5 - tack * .35, .58 - tack * .2))
    lud = m.brus(P, 160, 3)
    gron = m.mix(m.brus(P, 9, 4), (.016, .024, .006), (.062, .075, .016))
    gron = m.mix(m.ma("MULTIPLY", lud, .6), gron, (.095, .105, .030))
    return m.mix(k, farg, gron), m.mix(k, hojd, m.ma("ADD", m.ma("MULTIPLY", lud, .5, k=False), .9, k=False)), k


def stenmat(namn="block", tack=.6, ton=1.):
    m = Nod(namn)
    P = m.pos()
    g = m.mix(m.ramp(m.brus(P, 60, 4), .38, .62), (.105, .100, .094), (.235, .225, .21))
    g = m.mix(m.ramp(m.brus(P, 2.2, 5), .35, .7), g, m.mix(1, g, (.72, .70, .64), "MULTIPLY"))
    lav = m.ma("MULTIPLY", m.ramp(m.brus(P, 7, 6, .62), .56, .60), m.ramp(m.brus(P, 1.6, 2), .42, .55))
    g = m.mix(lav, g, m.mix(m.brus(P, 40), (.28, .29, .24), (.44, .45, .38)))
    h = m.ma("ADD", m.ma("MULTIPLY", m.brus(P, 14, 8, .6), .8, k=False), m.ma("MULTIPLY", m.brus(P, 90, 3), .25, k=False), k=False)
    f, h, _ = mossa(m, m.mix(1, g, (ton, ton, ton), "MULTIPLY"), h, tack, .35 if tack < 1 else .18)
    return m.ut(f, .88, h, .02)


def objekt(namn, P, F, mat=None, attr=None, blender=False):
    """P i (x, y upp, z fram) om inte blender=True."""
    P = np.asarray(P, np.float32)
    if not blender:
        P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1)
    me = bpy.data.meshes.new(namn)
    me.from_pydata(P.tolist(), [], [list(f) for f in F])
    for k, v in (attr or {}).items():
        v = np.asarray(v, np.float32)
        a = me.attributes.new(k, "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT", "POINT")
        a.data.foreach_set("vector" if v.ndim == 2 else "value", v.ravel())
    if mat:
        me.materials.append(mat)
    me.shade_smooth()
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def vanda(P, F):
    """Vänder ytorna utåt om volymen är negativ."""
    v = sum(float(np.dot(P[f[0]], np.cross(P[f[i]], P[f[i + 1]]))) for f in F[::7] for i in range(1, len(f) - 1))
    return [f[::-1] for f in F] if v < 0 else F


def spline(P, n=8):
    """Mjuk kurva genom punkterna (Catmull-Rom), n steg per bit."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    ut = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n:
            ut.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(ut + [P[-1]])


def ror(P, R, n=7):
    """Rör utan lock längs P med radierna R. Ger punkter, ytor och riktning per punkt."""
    P, V, F, D = np.asarray(P, float), [], [], []
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    u = np.cross(T[0], (.3, .9, .2))
    for i, (p, t, r) in enumerate(zip(P, T, R)):
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        for k in range(n):
            a = 2 * math.pi * k / n
            V.append(p + (u * math.cos(a) + w * math.sin(a)) * r), D.append(t)
        if i:
            b = (i - 1) * n
            F += [(b + k, b + (k + 1) % n, b + n + (k + 1) % n, b + n + k) for k in range(n)]
    return V, F, D


def ihop(delar):
    V, F, D = [], [], []
    for v, f, d in delar:
        F += [tuple(i + len(V) for i in q) for q in f]
        V += v
        D += d
    return np.array(V), F, np.array(D)


def ark(filer, ut, kol=3):
    """Lägger ihop bilderna till ett ark (i Blender finns inte Pillow)."""
    A = []
    for f in filer:
        i = bpy.data.images.load(f)
        A.append(np.array(i.pixels[:], np.float32).reshape(i.size[1], i.size[0], 4))
    h, w = A[0].shape[:2]
    rad = -(-len(A) // kol)
    B = np.zeros((h * rad, w * kol, 4), np.float32)
    for k, a in enumerate(A):
        y = rad - 1 - k // kol
        B[y * h:(y + 1) * h, (k % kol) * w:(k % kol + 1) * w] = a
    i = bpy.data.images.new("ark", w * kol, h * rad)
    i.pixels.foreach_set(B.ravel())
    i.filepath_raw, i.file_format = ut, "JPEG"
    i.save()
