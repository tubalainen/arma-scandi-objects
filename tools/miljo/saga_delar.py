r"""Etapp 3 (ärende 17): delar som flera av objekten använder. Stenar med brottytor, stockar, svarvade former, lådor och kantslitage. z upp, fram -y."""
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
from form import brus3  # noqa: E402


def kanter(m, r=.004, a=.02, b=.14):
    """1 vid utåtgående kanter (nötta), 0 på plana ytor."""
    bv, g = m.n("Bevel"), m.n("NewGeometry")
    bv.samples, bv.inputs["Radius"].default_value = 4, r
    d = m.n("VectorMath")
    d.operation = "DOT_PRODUCT"
    m.l(bv.outputs[0], d.inputs[0]), m.l(g.outputs["Normal"], d.inputs[1])
    return m.ramp(m.ma("SUBTRACT", 1., d.outputs["Value"]), a, b)


def tatt(m, avst=.12):
    """0 i skrymslen, 1 på fria ytor."""
    q = m.n("AmbientOcclusion")
    q.samples, q.inputs["Distance"].default_value = 6, avst
    return q.outputs["AO"]


def zled(m, P):
    q = m.n("SeparateXYZ")
    m.l(P, q.inputs[0])
    return q.outputs[2]


def sten(dim, fro, tal=26, brus=1., kant=.10, fin=1.):
    """fin < 1 = grövre nät, för småsten. En sten: konvext skal av slumpade punkter i en rundad låda, avfasad och med ojämn yta. Ger punkter och ytor kring origo."""
    rn = np.random.default_rng(fro)
    q = rn.normal(size=(tal, 3))
    q = np.sign(q) * np.abs(q / np.linalg.norm(q, axis=1, keepdims=True)) ** .55
    q /= np.abs(q).max(0)
    b = bmesh.new()
    for p in q:
        b.verts.new(p * np.array(dim) / 2)
    r = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=[g for g in r["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(14), verts=b.verts, edges=b.edges)
    bmesh.ops.bevel(b, geom=list(b.edges), offset=min(dim) * kant, segments=2, profile=.6, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new("t")
    b.to_mesh(me), b.free()
    o = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", max(min(dim) / 16, max(dim) / 44) / fin
    w = o.modifiers.new("s", "SMOOTH")
    w.iterations = 2
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    P = np.array([v.co[:] for v in e.vertices])
    N = np.array([v.normal[:] for v in e.vertices])
    F = [tuple(p.vertices) for p in e.polygons]
    bpy.data.objects.remove(o), bpy.data.meshes.remove(me)
    L = float(np.mean(dim))
    P = P + N * ((brus3(P / L, 2.2, fro % 97, 3) * .035 + brus3(P / L, 8., fro % 89, 4) * .009) * L * brus)[:, None]
    return P, F


def samla(namn, delar, mat):
    """Slår ihop [(P, F, {attribut})] till ett objekt."""
    V, Y, A, n = [], [], {}, 0
    for P, F, a in delar:
        V.append(P), Y.extend(tuple(i + n for i in f) for f in F)
        n += len(P)
        for k, v in a.items():
            v = np.asarray(v, float)
            A.setdefault(k, []).append(np.broadcast_to(v, (len(P),) if v.ndim == 0 else (len(P), 3)) if v.ndim == 0 or v.shape == (3,) else v)
    return s.objekt(namn, np.vstack(V), Y, mat, {k: np.concatenate(v) for k, v in A.items()}, blender=True)


def vrid(P, R, t=(0, 0, 0)):
    return P @ np.array(R.to_3x3()).T + np.array(t)


def stock(a, b, r0, r1, fro, krok=.03, n=26, m=14, kvist=4, brott=.6, huggen=0.):
    """Avbarkad stock från a till b: krokig, med kvistknölar, längsgående vågor och bruten eller sågad ände. Attribut adra = (runt, längs, frö), tax = plats längs stocken."""
    rn = np.random.default_rng(fro)
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    T = (b - a) / L
    u = np.cross(T, (.3, .5, .81))
    u /= np.linalg.norm(u)
    w = np.cross(T, u)
    t = np.linspace(0, 1, n)
    f1, f2 = rn.uniform(0, 6.3, 2)
    vag = min(1., krok / .02)
    C = a + np.outer(t * L, T) + np.outer(np.sin(t * math.pi) * krok * L * math.cos(f1) + np.sin(t * 7 + f2) * .006 * L * vag, u) + np.outer(np.sin(t * math.pi) * krok * L * math.sin(f1) + np.sin(t * 6 + f1) * .006 * L * vag, w)
    R = r0 + (r1 - r0) * t
    if huggen:                                                              # rotben: stammen är tjockare närmast roten
        R = R * (1 + .16 * np.exp(-t * L / .22))
    v = np.linspace(0, 2 * math.pi, m, endpoint=False)
    G = 1 + .07 * np.sin(2 * v[None] + f1 + t[:, None]) + .05 * np.sin(3 * v[None] + f2 - 2 * t[:, None]) + .03 * rn.normal(size=(1, m))
    knak = rn.normal(size=(3, 2)) * .010 * L * (krok / .03) ** .5              # mjuka böjar där grenarna satt
    for tk, (x_, y_) in zip(rn.uniform(.15, .85, 3), knak):
        g_ = np.exp(-((t - tk) / .16) ** 2)
        C += np.outer(g_ * x_, u) + np.outer(g_ * y_, w)
    for _ in range(kvist):
        tk, vk = rn.uniform(.1, .92), rn.uniform(0, 6.3)
        G += rn.uniform(.25, .6) * np.exp(-((t[:, None] - tk) * L / .05) ** 2 - ((v[None] - vk + math.pi) % (2 * math.pi) - math.pi) ** 2 / .16)
    P = C[:, None] + (np.cos(v)[None, :, None] * u + np.sin(v)[None, :, None] * w) * (R[:, None] * G)[..., None]
    bruten = rn.random() < brott
    if huggen:                                                              # sågad rakt eller huggen snett med yxa i två fall
        for e_, tecken in ((-1, 1), (0, -1)):
            o_ = P[e_] - C[e_]
            v_ = rn.uniform(0, 6.3)
            q_ = o_ @ (u * math.cos(v_) + w * math.sin(v_))
            hugg = rn.random() < huggen
            P[e_] += np.outer((-abs(q_) * rn.uniform(.9, 1.5) if hugg else q_ * rn.uniform(-.12, .12)) * tecken, T)
    if bruten:                                                              # avbruten topp: ojämna flisor
        P[-1] += np.outer(rn.uniform(-.02, .16, m), T)
        P[-1] = C[-1] + (P[-1] - C[-1]) * np.where(rn.random(m) < .5, .8, .45)[:, None]
    P = P.reshape(-1, 3)
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n - 1) for k in range(m)]
    P = np.vstack([P, C[0] - T * .004, C[-1] - T * (.03 if (bruten if huggen else brott) else 0)])
    F += [(n * m, (k + 1) % m, k) for k in range(m)] + [(n * m + 1, (n - 1) * m + k, (n - 1) * m + (k + 1) % m) for k in range(m)]
    vv = np.concatenate([np.tile(np.arange(m), n), [0, 0]])
    ll = np.concatenate([np.repeat(t * L, m), [0, L]])
    ad = np.stack([np.cos(vv * 2 * math.pi / m) * r0, np.sin(vv * 2 * math.pi / m) * r0, ll * .06], -1) + rn.uniform(-9, 9, 3)
    topp = np.zeros(len(P))
    topp[-2:] = 1
    return P, F, {"adra": ad, "fro": rn.random(), "tax": ll / L, "topp": topp}


def tramat(namn, ljus=(.30, .285, .26), mork=(.10, .092, .082), brun=(.17, .105, .055), bark=0., blandad=0., fot=0.):
    """Grånat avbarkat virke med ådring längs stocken, sprickor och brunare skrymslen."""
    m = s.Nod(namn)
    P, A = m.pos(), m.attr("adra", True)
    f = m.attr("fro")
    adra = m.brus(A, 90, 5, .6)
    g = m.mix(m.ramp(adra, .32, .68), mork, ljus)
    g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(A, 14, 4), .46, .66), .55), g, brun)
    g = m.mix(1, g, m.mix(f, (.66, .64, .62), (1.12, 1.08, 1.02)), "MULTIPLY")
    if blandad:                                                             # stockar av olika ålder: några nyare och gulbruna, några nästan svarta
        f2 = m.ma("FRACT", m.ma("MULTIPLY", f, 7.31, k=False))
        g = m.mix(m.ma("MULTIPLY", m.ramp(f2, .74, .78), blandad), g, m.mix(1, g, (1.45, 1.02, .62), "MULTIPLY"))
        g = m.mix(m.ma("MULTIPLY", m.ramp(f2, .24, .20), blandad), g, m.mix(1, g, (.48, .46, .43), "MULTIPLY"))
    if fot:                                                                 # mörk och fuktig fot, alger och lav på skuggsidan
        zf = zled(m, P)
        v_ = m.ramp(m.ma("ADD", zf, m.ma("MULTIPLY", m.brus(P, 7, 5), -fot * .8, k=False), k=False), fot * .55, -fot * .35)
        g = m.mix(m.ma("MULTIPLY", v_, .80), g, m.mix(m.brus(P, 26), (.030, .027, .018), (.062, .066, .030)))
        lv = m.ma("MULTIPLY", m.ramp(m.brus(P, 24, 6, .65), .585, .62), m.ramp(m.brus(P, 2.3, 3), .46, .58))
        g = m.mix(lv, g, m.mix(m.brus(P, 60), (.20, .23, .16), (.33, .36, .27)))
    spr = m.ramp(m.brus(A, 34, 2, .3), .60, .635)                           # torrsprickor
    g = m.mix(m.ma("MULTIPLY", spr, .85), g, (.018, .015, .012))
    h = m.ma("SUBTRACT", m.ma("MULTIPLY", adra, .6), m.ma("MULTIPLY", spr, .9), k=False)
    if bark:                                                                # rester av bark
        b = m.ma("MULTIPLY", m.ramp(m.brus(A, 7, 6, .62), .60 - .22 * bark, .63 - .22 * bark), m.ramp(f, .62, .66))
        g, h = m.mix(b, g, m.mix(m.brus(P, 38, 6), (.020, .015, .011), (.082, .060, .045))), m.mix(b, h, m.ma("ADD", m.brus(P, 34, 6), .8, k=False))
    ao = tatt(m, .16)
    g = m.mix(m.ma("MULTIPLY", m.ma("SUBTRACT", 1., ao), .75), g, (.035, .028, .020))
    return m.ut(g, .88, h, .006)


def lada(x0, x1, y0, y1, z0, z1, mat, fas=.003, namn="d"):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    if fas:
        bmesh.ops.bevel(b, geom=list(b.edges), offset=fas, segments=2, profile=.6, affect="EDGES")
    return _ut(b, mat, namn)


def _ut(b, mat, namn="d", slat=True):
    me = bpy.data.meshes.new(namn)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me), b.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    if slat:
        me.shade_auto_smooth(angle=math.radians(38)) if hasattr(me, "shade_auto_smooth") else me.shade_smooth()
        if not hasattr(me, "shade_auto_smooth"):
            me.set_sharp_from_angle(angle=math.radians(38))
    return o


def svarvad(prof, x, y, z, mat, n=40, namn="d", form=None):
    """Profil [(r, z)] runt z-axeln. form(vinkel) = radiens faktor."""
    b = bmesh.new()
    R = [[b.verts.new((x + r * math.cos(2 * math.pi * k / n) * (form(k / n) if form else 1), y + r * math.sin(2 * math.pi * k / n) * (form(k / n) if form else 1), z + h)) for k in range(n)] for r, h in prof]
    for p, q in zip(R, R[1:]):
        for k in range(n):
            b.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
    return _ut(b, mat, namn)


def trad(P, r, mat, n=10, namn="d", mjuk=0):
    P = s.spline(P, mjuk) if mjuk else np.asarray(P, float)
    R = np.full(len(P), r) if np.ndim(r) == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
    V, F, _ = s.ror(P, R, n)
    V = np.array(V)
    F = list(F) + [tuple(range(n))[::-1], tuple(len(V) - n + k for k in range(n))]
    return s.objekt(namn, V, F, mat, blender=True)


def vanda_in(o, M):
    o.matrix_world = M @ o.matrix_world
    return o


# ---------------------------------------------------------------- vardagens spår (ägaren 2026-12-31: "alldeles för sterila och rena. Det ska vara fräscht men inte nymålat")
def drag(m, P, sk=(26, 26, 1.1), a=.48, b=.72):
    """Rinnmärken: smala ränder på höjden, 0-1."""
    q = m.n("Mapping")
    q.inputs["Scale"].default_value = sk
    m.l(P, q.inputs[0])
    return m.ramp(m.brus(q.outputs[0], 1., 5), a, b)


def stank(m, P, topp, sk=70, z=None):
    """Jordstänk nertill: tät smuts längst ned, glesare prickar upp till höjden topp (meter)."""
    z = zled(m, P) if z is None else z
    upp = m.ramp(m.ma("ADD", z, m.ma("MULTIPLY", m.ma("SUBTRACT", m.brus(P, 3 / topp, 4), .5, k=False), topp * .9, k=False), k=False), topp, 0.)
    prick = m.ramp(m.ma("ADD", m.brus(P, sk, 3, .6), m.ma("MULTIPLY", upp, .22), k=False), .66, .72)
    tat_ = m.ramp(upp, .52, .95)
    return m.ma("MAXIMUM", tat_, m.ma("MULTIPLY", prick, m.ramp(upp, .02, .30)))


def spillning(m, P, tal=8, andel=.10, storlek=.16):
    """Lite fågelspillning på ytor som vetter uppåt: några få fläckar med ojämn kant."""
    v = m.n("VectorMath")
    v.operation = "ADD"
    n = m.n("TexNoise")
    n.inputs["Scale"].default_value = 45
    m.l(P, n.inputs["Vector"])
    k = m.n("VectorMath")
    k.operation, k.inputs[3].default_value = "SCALE", .022
    m.l(n.outputs["Color"], k.inputs[0]), m.l(P, v.inputs[0]), m.l(k.outputs[0], v.inputs[1])
    c = m.n("TexVoronoi")
    c.inputs["Scale"].default_value = tal
    m.l(v.outputs[0], c.inputs["Vector"])
    sp = m.n("SeparateColor")
    m.l(c.outputs["Color"], sp.inputs[0])
    fl = m.ma("MULTIPLY", m.ramp(c.outputs["Distance"], storlek, storlek * .8), m.ramp(sp.outputs[0], andel, andel - .01))
    return m.ma("MULTIPLY", fl, m.ramp(m.upp(), .45, .75))


def lovmat(namn="skrap"):
    """Vissna löv, barr och flisor: färgen följer attributet fro."""
    m = s.Nod(namn)
    P, f = m.pos(), m.attr("fro")
    g = m.mix(m.ramp(f, .30, .34), (.150, .085, .030), (.185, .125, .038))
    g = m.mix(m.ramp(f, .62, .66), g, (.082, .046, .024))
    g = m.mix(m.ramp(f, .86, .88), g, (.105, .118, .036))
    return m.ut(m.mix(m.ma("MULTIPLY", m.brus(P, 90, 4), .5), g, (.045, .030, .016)), .82, m.brus(P, 160, 3), .0006)


def skrap(namn, platser, fro, mat, barr=.5, sk=1.):
    """Löv och barr på platserna [(punkt, normal)]. Varje löv 6 trianglar, varje barr en liten tresidig sticka. Ovansidan vänd ut från ytan."""
    rn = np.random.default_rng(fro)
    D = []
    for p, n in platser:
        n = Vector(n).normalized()
        n = (n + Vector(rn.normal(size=3) * .13)).normalized()
        u = n.cross(Vector((rn.normal(), rn.normal(), rn.normal()))).normalized()
        w = n.cross(u)
        if rn.random() < barr:                                              # ett par barr som hänger ihop
            L, F, V = rn.uniform(.018, .034) * sk, [], []
            for q in (-.22, .22):
                r = (u + w * q * rn.uniform(.6, 1.3)).normalized()
                b = len(V)
                for t in (0, L):
                    V += [Vector(p) + n * .0016 + r * t + w * .0008, Vector(p) + n * .0032 + r * t, Vector(p) + n * .0016 + r * t - w * .0008]
                F += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4), (b + 3, b + 4, b + 5), (b + 2, b + 1, b)]
        else:
            L = rn.uniform(.032, .062) * sk
            K = [(0, 0), (.22, -.24), (.55, -.29), (1, 0), (.55, .29), (.22, .24)]
            kup = rn.uniform(.06, .24)
            V = [Vector(p) + n * (.003 + L * kup * (abs(b) * 2.2 + max(0, a - .6) * .8)) + u * (a - .5) * L + w * b * L for a, b in K] + [Vector(p) + n * .0032]
            F = [(k, (k + 1) % 6, 6) for k in range(6)]
        V = np.array([tuple(q) for q in V])
        a, b, c = (V[i] for i in F[0][:3])
        if len(V) == 7 and np.dot(np.cross(b - a, c - a), np.array(n)) < 0:
            F = [f[::-1] for f in F]
        D.append((V, F, {"fro": rn.random()}))
    return samla(namn, D, mat) if D else None


def gras(namn, platser, fro, mat, hojd=(.05, .14), stran=(5, 10)):
    """Grästuvor i fogar och vid foten: tresidiga strån som böjer sig utåt. Attribut fro och tax (0 vid roten, 1 i toppen, till vinden)."""
    rn = np.random.default_rng(fro)
    D = []
    for p in platser:
        for _ in range(rn.integers(*stran)):
            v, h, r = rn.uniform(0, 6.3), rn.uniform(*hojd), rn.uniform(.0013, .0026)
            ut_, si = np.array((math.cos(v), math.sin(v), 0)), np.array((-math.sin(v), math.cos(v), 0))
            bas = np.array(p) + ut_ * rn.uniform(0, .018)
            lut = rn.uniform(.15, .75)
            V, T = [], []
            for t, b in ((0, 1), (.45, .8), (.8, .45), (1, .06)):
                c = bas + np.array((0, 0, h * t)) + ut_ * h * lut * t * t
                V += [c + si * r * b, c - si * r * b, c - ut_ * r * .5 * b]
                T += [t] * 3
            F = [(j * 3 + k, j * 3 + (k + 1) % 3, j * 3 + 3 + (k + 1) % 3, j * 3 + 3 + k) for j in range(3) for k in range(3)]
            V = np.array(V)
            D.append((V, s.vanda(V, F), {"fro": rn.random(), "tax": np.array(T)}))
    o = samla(namn, D, mat)
    o["rot"], o["hojd"] = [float(q) for p in platser for q in p], list(hojd)      # saga_spel.py ställer spelets eget gräs här, det vajar i vinden
    return o


def grasmat(namn="gras"):
    m = s.Nod(namn)
    P, f, t = m.pos(), m.attr("fro"), m.attr("tax")
    g = m.mix(t, (.026, .040, .010), (.105, .135, .036))
    g = m.mix(m.ramp(f, .70, .74), g, (.165, .145, .065))                   # några torra strån
    return m.ut(g, .8, m.brus(P, 200, 2), .0004)


def landa(obj, xy, topp=6., brant=.72, slump=None):
    """Släpper punkterna xy rakt ned på objekten. Ger [(punkt, normal)] där ytan är tillräckligt plan."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    T = []
    for o in obj:
        me = o.evaluated_get(dg).to_mesh()
        T.append(BVHTree.FromPolygons([tuple(o.matrix_world @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
        o.evaluated_get(dg).to_mesh_clear()
    ut_ = []
    for x, y in xy:
        b = None
        for t in T:
            q, n, _, _ = t.ray_cast(Vector((x, y, topp)), Vector((0, 0, -1)))
            if q is not None and (b is None or q.z > b[0].z):
                b = (q, n if n.z > 0 else -n)
        if b and b[1].z > brant:
            ut_.append(b)
    return ut_


def kor(namn, prefix, K):
    """Tar bilderna som står efter -- (eller alla) och lägger dem på ett ark."""
    a = sys.argv[sys.argv.index("--") + 1:]
    v = a[0].split(",") if a else list(K)
    bpy.ops.wm.save_as_mainfile(filepath=f"{s.UTB}/{namn}.blend", compress=True)
    for x in v:
        k = K[x]
        if len(k) > 3:
            k[3]()
        s.bild.ta(f"{s.UTB}/{prefix}_{x}.png", *k[:3])
    s.ark([f"{s.UTB}/{prefix}_{x}.png" for x in v], f"{s.UTB}/{namn}.jpg", 2)
