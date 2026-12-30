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


def tramat(namn, ljus=(.30, .285, .26), mork=(.10, .092, .082), brun=(.17, .105, .055), bark=0.):
    """Grånat avbarkat virke med ådring längs stocken, sprickor och brunare skrymslen."""
    m = s.Nod(namn)
    P, A = m.pos(), m.attr("adra", True)
    f = m.attr("fro")
    adra = m.brus(A, 90, 5, .6)
    g = m.mix(m.ramp(adra, .32, .68), mork, ljus)
    g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(A, 14, 4), .46, .66), .55), g, brun)
    g = m.mix(1, g, m.mix(f, (.66, .64, .62), (1.12, 1.08, 1.02)), "MULTIPLY")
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
