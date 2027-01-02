r"""Byggsats för förskolan: mjukt fasade kroppar med ytviktade normaler, tyg, rör, figurer, egna LOD och kollision.

Lokalt: x åt sidan, y = djup (framsidan mot +y), z = upp. Ut: Enfusion (x, z, y). Modellerna byggs en gång per LOD (form.LOD).
Material: 'farg:rod', 'tyg:svamp' (rutor i en gemensam karta), 'bjork', 'tra', 'malat_rod' ... (upprepas, ådring längs delen)."""
import json, math, random, sys
from contextlib import contextmanager
from pathlib import Path
import math
import bmesh
from mathutils import Matrix, Vector, noise
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "smaobjekt"))
import modell  # noqa: E402
from modell import GM, M  # noqa: E402
pi, sin, cos = math.pi, math.sin, math.cos
R = json.loads((HERE / "rutor.json").read_text())
T, LOD, MOD = [Matrix()], 0, None
LEK = []                                                                          # slitna leksaker, se slitet()


@contextmanager
def slitet(sort, niva=0, zoner=(), kant=1, bar=True):
    """Färgerna inuti blir använda leksaker. sort = tra (färg över trä), plat (färg över plåt) eller plast.
    zoner = [(x, y, z, r, nivå)]: där barn håller, sitter och biter. kant = hur mycket mer kanterna är nötta. bar: björk blir omålat, fingrat trä."""
    X = T[-1]
    LEK.append((sort, niva, [(X @ Vector(q[:3]), q[3] * X.to_scale()[0], q[4]) for q in zoner], kant, bar))
    yield
    LEK.pop()


def sliten(sort, niva=0, **k):
    """Dekorator: allt som funktionen bygger är använt."""
    def d(f):
        def g(*a, **b):
            with slitet(sort, niva, **k):
                f(*a, **b)
        return g
    return d


def lekruta(mat):
    """-> (sort och färg, högsta nivå) för ett slitet material, annars None"""
    if not LEK:
        return None
    if mat == "bjork":
        return ("bar", 1) if LEK[-1][4] else None
    if not mat.startswith("farg:") or LEK[-1][0] is None:
        return None
    f = "ljusgra" if mat[5:] == "nalle" else mat[5:]
    return next(((s + f, n) for s, n in ((LEK[-1][0], {"tra": 2, "tyg": 0}.get(LEK[-1][0], 1)), ("plast", 1)) if f"lek_{s}{f}{n}" in R), None)
STORLEK = {"farg": (1., 1.), "tyg": (.6, .6), "bjork": (1., 1.), "malat": (1.2, .6), "tra": (1.2, .6), "bilmatta": (2.4, 1.8), "slit": (.5, .5), "plysch": (.25, .25), "lek": (.30, .30), "larm": (.5, .5), "tegel": (2., 2.), "puts": (2., 2.), "platrod": (1., 1.), "platsvart": (1., 1.), "ntegel": (2., 2.), "ntegel_mork": (2., 2.), "ntegel_gul": (2., 2.)}       # meter per ruta eller upprepning
KANTVINKEL = 50


@contextmanager
def at(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1):
    T.append(T[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Scale(s, 4))
    yield
    T.pop()


def nn(n, m=4):
    """Antal sidor i den här LOD:en."""
    return n if LOD == 0 else max(m, round(n * (.6 if LOD == 1 else .36)))


def MN(mat):
    """Materialets namn: 'farg:rod' -> 'farg'."""
    return mat.partition(":")[0]


def E(v):
    return (v[0], v[2], v[1])


def obj(bm, mat, vinkel=KANTVINKEL, adr=None, plan=False, uv=None):
    """Lägger kroppen i modellen. adr = ådringens axel (0 1 2), annars längsta. plan = kontrolleras mot ytor i samma plan."""
    bm.normal_update()                                                             # annars delas inbuktande ytor fel
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="EAR_CLIP")
    bm.normal_update()
    bm.verts.index_update(), bm.faces.index_update()
    V = [v.co.copy() for v in bm.verts]
    lo, hi = [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]
    d = [hi[i] - lo[i] for i in range(3)]
    g = adr if adr is not None else max(range(3), key=lambda i: d[i])
    lek = lekruta(mat)
    if lek:
        sort_, hogst = lek
        grund = LEK[-1][1] + (MOD.rnd.random() < .35) - (MOD.rnd.random() < .25)
        mat = f"lek:{sort_}0"
    fam, _, sort = mat.partition(":")
    fam = fam.partition("_")[0]
    su, sv = STORLEK.get(fam, (1., 1.))
    if lek:                                                                        # flagorna är lika stora också på uppskalade leksaker
        su, sv = (q / T[-1].to_scale()[0] for q in (su, sv))
    ruta = R[mat.replace(":", "_")] if sort else None
    rnd = MOD.rnd
    ou, ov = rnd.random(), rnd.random()
    X = T[-1]
    N3 = X.to_3x3().normalized()
    cosv = cos(math.radians(vinkel))
    for f in bm.faces:
        n = f.normal
        if lek:                                                                    # nivån per yta: kanter och där barn tar i är mest nötta
            niva = grund
            if LEK[-1][3] and LOD == 0 and sum(abs(q) > .2 for q in n) > 1 and plan:
                niva += LEK[-1][3] * (1 + ((MOD.nr * 7 + f.index * 5) % 3 == 0))
            if LEK[-1][2]:
                c_ = X @ f.calc_center_median()
                for z_, r_, n_ in LEK[-1][2]:
                    if (c_ - z_).length < r_:
                        niva = max(niva, n_ - ((c_ - z_).length > r_ * .7))
            ruta = R[f"lek_{sort_}{max(0, min(hogst, niva))}"]
        a = max(range(3), key=lambda i: abs(n[i]))
        k = [i for i in range(3) if i != a]
        if g in k:
            k = [g, k[0] if k[1] == g else k[1]]
        P = [l.vert.co for l in f.loops]
        if uv:
            U = [uv(p) for p in P]
        else:
            U = [((p[k[0]] - lo[k[0]]) / su, (p[k[1]] - lo[k[1]]) / sv) for p in P]
            if ruta:                                                     # in i rutan: hela varv bort, för stora ytor krymps
                for j in (0, 1):
                    q = [u[j] for u in U]
                    b, w = min(q), max(q) - min(q)
                    if max(d[k[0]] / su, d[k[1]] / sv) <= .96:
                        s_, o = 1., .02 + (.96 - d[k[j]] / (su, sv)[j]) * (ou, ov)[j]
                    elif w > .98:
                        s_, o = .96 / w, .02 - b * .96 / w
                    else:
                        s_, o = 1., -math.floor(b + 1e-3)
                        o -= max(0, max(q) + o - .995)
                        o = max(o, .005 - b)
                    U = [tuple(u[i] * s_ + o if i == j else u[i] for i in (0, 1)) for u in U]
            else:
                U = [(u + ou, v + ov) for u, v in U]
        if ruta:
            U = [(ruta[0] + u * (ruta[2] - ruta[0]), ruta[1] + v * (ruta[3] - ruta[1])) for u, v in U]
        N = []
        for l in f.loops:
            s = Vector()
            for h in l.vert.link_faces:
                if h.normal.dot(n) > cosv:
                    s += h.normal * h.calc_area()
            s = s.normalized() if s.length > 1e-12 else n
            N.append(E(N3 @ (s if s.dot(n) > .3 else n)))
        (MOD.f if plan else MOD.fardiga).append(([E(X @ p) for p in P], U, E(N3 @ n), MN(mat), (LOD,), N))
    bm.free()


def kol(x0, x1, y0, y1, z0, z1, typ="wood"):
    if LOD:
        return
    q = [E(T[-1] @ Vector((x, y, z))) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    MOD.col.append(([[q[i] for i in f] for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], [sum(p[i] for p in q) / 8 for i in range(3)], GM[typ]))


def ruta(P, U, mat, n):
    """En fyrkant i eget material; n = normalen i lokala koordinater."""
    n = Vector(n)
    if (Vector(P[1]) - Vector(P[0])).cross(Vector(P[2]) - Vector(P[0])).dot(n) < 0:
        P, U = P[::-1], U[::-1]
    X = T[-1]
    N = E(X.to_3x3().normalized() @ n)
    MOD.fardiga.append(([E(X @ Vector(p)) for p in P], U, N, MN(mat), (LOD,), [N] * len(P)))


def slitruta(namn, P, n, u0=0., u1=1., v0=0., v1=1.):
    """Dekal ur slitageatlasen; P = nere vänster, nere höger, uppe höger, uppe vänster."""
    a, b, c, d = R["slit_" + namn]
    ruta(P, [(a + u * (c - a), b + v * (d - b)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], "slit", n)


def slitkant(lo, hi, f, sort):
    """Nötta långkanter på en låda: bara några av dem, och aldrig lika."""
    d = [hi[i] - lo[i] for i in range(3)]
    g = max(range(3), key=lambda i: d[i])
    i, j = [k for k in range(3) if k != g]
    if d[g] < .2 or min(d[i], d[j]) < .010:
        return
    q, e = MOD.rnd, .0006
    for si in (0, 1):
        for sj in (0, 1):
            if q.random() > .72:
                continue
            L = min(d[g] - 2 * f, 3.6)
            u = q.random() * (1 - L / 4)
            ci, cj, di, dj = (hi if si else lo)[i], (hi if sj else lo)[j], 1 if si else -1, 1 if sj else -1
            wi, wj = min(.022, d[i] * .45), min(.022, d[j] * .45)

            def pt(s, a, b):
                p = [0, 0, 0]
                p[g], p[i], p[j] = lo[g] + f + s * L, a, b
                return p

            def band(a0, b0, a1, b1, n, v0, v1):
                nn_ = [0, 0, 0]
                nn_[i], nn_[j] = n
                slitruta(sort, [pt(0, a0, b0), pt(1, a0, b0), pt(1, a1, b1), pt(0, a1, b1)], nn_, u, u + L / 4, v0, v1)
            band(ci + di * e, cj - dj * f, ci + di * e, cj - dj * wj, (di, 0), .5, .5 + wj / .05)
            band(ci - di * f, cj + dj * e, ci - di * wi, cj + dj * e, (0, dj), .5, .5 - wi / .05)
            if f > 0:
                band(ci + di * e, cj - dj * f, ci - di * f, cj + dj * e, (di * .7071, dj * .7071), .46, .54)


def lada(x0, x1, y0, y1, z0, z1, mat, f=.004, adr=None, k=None, uv=None):
    """Fasad låda; k = kollisionens yta."""
    if k:
        kol(x0, x1, y0, y1, z0, z1, k)
    MOD.nr = getattr(MOD, "nr", 0) + 1                                      # var tredje låda är 1,6 mm mindre runt om: inga ytor i samma plan vid skarvarna
    q = MOD.nr % 4 * .0016
    a, b_, c = (min(q, (v1 - v0) * .12) for v0, v1 in ((x0, x1), (y0, y1), (z0, z1)))
    x0, x1, y0, y1, z0, z1 = x0 + a, x1 - a, y0 + b_, y1 - b_, z0 + c, z1 - c
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if mat == "bjork" and f >= .002 and min(x1 - x0, y1 - y0, z1 - z0) >= .014:
        f = max(f, .005)                                                     # möbler: tydligt rundade kanter
    f = min(f, min(x1 - x0, y1 - y0, z1 - z0) * .4)
    if f > 5e-4 and (LOD == 0 or LOD == 1 and f > .012):
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=f, segments=(1 if f < .005 else 2 if f < .012 else 3) if LOD == 0 else 1, profile=.5, affect="EDGES")
    obj(bm, mat, adr=adr, plan=True, uv=uv)
    if LOD == 0 and getattr(MOD, "slit", True) and mat.startswith(("bjork", "tra", "malat_", "farg:")) and not lekruta(mat):
        slitkant((x0, y0, z0), (x1, y1, z1), max(0, f) if f > 5e-4 else 0, "kanttra" if mat.startswith("malat_") else "kantsmuts")


def runda(w, h, r, cx=0, cy=0, k=5):
    k = max(1, nn(k, 1))
    return [(cx + a * (w / 2 - r) + r * cos(pi / 2 * (q + i / k)), cy + b * (h / 2 - r) + r * sin(pi / 2 * (q + i / k))) for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for i in range(k + 1)]


def rund(r, cx=0, cy=0, n=28):
    n = nn(n, 8)
    return [(cx + r * cos(2 * pi * i / n), cy + r * sin(2 * pi * i / n)) for i in range(n)]


def platta(P, z0, z1, mat, f=.004, adr=None, uv=None):
    """Kontur i xy, utdragen från z0 till z1, fasad runt om."""
    n = len(P)
    ar = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    P = P if ar > 0 else P[::-1]
    bm = bmesh.new()
    f = f if LOD == 0 or f > .012 and LOD == 1 else 0
    f = min(f, (z1 - z0) * .4)
    L = [(0, z0), (0, z1)] if not f else [(-f, z0), (0, z0 + f), (0, z1 - f), (-f, z1)] if f < .006 or LOD else [(-f, z0), (-f * .29, z0 + f * .29), (0, z0 + f), (0, z1 - f), (-f * .29, z1 - f * .29), (-f, z1)]
    ring = []
    for o, z in L:
        q = []
        for i in range(n):
            a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n])
            u, v = (b - a).normalized(), (c - b).normalized()
            m = Vector((u.y + v.y, -u.x - v.x))
            m = m / max(m.length_squared / 2, .2) if m.length > 1e-6 else m
            q.append(bm.verts.new((b.x + m.x * o, b.y + m.y * o, z)))
        ring.append(q)
    for a, b in zip(ring, ring[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(ring[0][::-1]), bm.faces.new(ring[-1])
    obj(bm, mat, adr=adr, plan=len(P) < 40, uv=uv)


def profil(P, x0, x1, mat, f=.004, adr=0):
    """Kontur i (y, z), utdragen längs x."""
    M_ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))       # lokalt (a, b, h) -> (h, a, b)
    T.append(T[-1] @ M_)
    platta(P, x0, x1, mat, f, adr={0: 2, 1: 0, 2: 1}[adr])
    T.pop()


def svarv(prof, mat, n=20, vinkel=40, x=0, y=0, z=0, tat=True):
    """prof = [(r, z)...]. Svarvas runt z."""
    n = nn(n, 6)
    bm = bmesh.new()
    Q = [[bm.verts.new((x, y, z + h))] if r < 1e-5 else [bm.verts.new((x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z + h)) for i in range(n)] for r, h in prof]
    for a, b in zip(Q, Q[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) > 1 or len(b) > 1:
                bm.faces.new([a[0], b[j], b[i]][::1] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]])
    if tat:
        for q, s in ((Q[0], -1), (Q[-1], 1)):
            if len(q) > 1:
                bm.faces.new(q[::s])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj(bm, mat, vinkel, adr=2)


def cyl(x, y, z0, z1, r, mat, n=16, f=.003):
    f = min(f, r * .3)
    svarv([(r - f, z0), (r, z0 + f), (r, z1 - f), (r - f, z1)] if LOD == 0 else [(r, z0), (r, z1)], mat, n, 50, x, y)


def hjul(x, y, z, r, b, dack, falg, axel="x", rr=.62):
    """Hjul med rundat däck och fälg, axeln längs x eller y."""
    t = b / 2
    with at(x, y, z, ry=90 if axel == "x" else 0, rx=90 if axel == "y" else 0):
        svarv([(r * rr, -t * .8), (r * .88, -t), (r * .97, -t * .6), (r, 0), (r * .97, t * .6), (r * .88, t), (r * rr, t * .8), (r * rr, -t * .8)], dack, 26, 60, tat=False)
        svarv([(r * rr, -t * .5), (r * rr * .5, -t * .35), (r * .14, -t * .9), (r * .14, t * .9), (r * rr * .5, t * .35), (r * rr, t * .5)], falg, 18, 35)


def ror(P, r, mat, n=8, mjukt=0., k=5, ovalt=1., r1=None, stangd=False):
    """Rör genom punkterna, mjukt = böjradie, r1 = radien i slutet."""
    P = [Vector(p) for p in P]
    if mjukt and len(P) > 2:
        kk, Q = max(2, nn(k, 2)), [P[0]]
        for a, b, c in zip(P, P[1:], P[2:]):
            u, v = a - b, c - b
            d = min(mjukt, u.length * .49, v.length * .49)
            p, q = b + u.normalized() * d, b + v.normalized() * d
            Q += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in (i / kk for i in range(kk + 1))]
        P = Q + [P[-1]]
    n, bm = nn(n, 3 if r < .008 else 4), bmesh.new()
    d0 = (P[1] - P[0]).normalized()
    s = d0.cross(Vector((0, 0, 1)) if abs(d0.z) < .9 else Vector((1, 0, 0))).normalized()
    Q = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        s = (s - d * s.dot(d)).normalized()
        t = d.cross(s)
        q = r + ((r1 if r1 is not None else r) - r) * i / (len(P) - 1)
        Q.append([bm.verts.new(p + s * (q * cos(2 * pi * j / n)) + t * (q * ovalt * sin(2 * pi * j / n))) for j in range(n)])
    for a, b in zip(Q, Q[1:]):
        for j in range(n):
            bm.faces.new([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    bm.faces.new(Q[0][::-1]), bm.faces.new(Q[-1])
    obj(bm, mat, 60)


def loft(S, mat, n=14, topp=True, vinkel=80):
    """Mjuk kropp av ovaler staplade i z: S = [(x, y, z, rx, ry)...]"""
    n, bm = nn(n, 6), bmesh.new()
    Q = [[bm.verts.new((x + a * cos(2 * pi * i / n), y + b * sin(2 * pi * i / n), z)) for i in range(n)] for x, y, z, a, b in S]
    for a, b in zip(Q, Q[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(Q[0][::-1]), bm.faces.new(Q[-1])
    if S[-1][2] < S[0][2]:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    obj(bm, mat, vinkel, adr=2)


def klump(x, y, z, rx, ry, rz, mat, brus=0., n=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=max(1, n - (LOD > 0)), radius=1)
    f = MOD.rnd.random() * 50
    for v in bm.verts:
        k = 1 + brus * noise.noise(v.co * 1.7 + Vector((f, 0, 0)))
        v.co = Vector((x + v.co.x * rx * k, y + v.co.y * ry * k, z + v.co.z * rz * k))
    obj(bm, mat, 85)


def mjuk(D, mat, fin=.0095, som=False):
    """Sammansmält mjuk kropp av ellipsoider [(x, y, z, rx, ry, rz)], byggd med Blenders metabollar. fin = maskvidd i LOD0."""
    import bpy
    S_ = 20.                                                                  # metabollar tål inte små mått: byggs i 20 gånger storleken
    mb = bpy.data.metaballs.new("mjuk")
    m_ = S_ * min(fin * (1, 1.7, 3.)[LOD], 1.1 * min(min(d[3:]) for d in D))
    mb.threshold, mb.resolution, mb.render_resolution = .6, m_, m_
    for x, y, z, rx, ry, rz in D:
        q = mb.elements.new(type="ELLIPSOID")
        q.co, q.radius, q.stiffness = (x * S_, y * S_, z * S_), 1.74, 2.
        q.size_x, q.size_y, q.size_z = rx * S_, ry * S_, rz * S_
    o = bpy.data.objects.new("mjuk", mb)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new()
    bm.from_mesh(me)
    for v in bm.verts:
        v.co /= S_
    bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if som and LOD == 0:                                                          # sydd söm mitt på kroppen: en smal fåra
        for x in (-.0022, .0022, 0):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            u = bmesh.ops.bisect_plane(bm, geom=g, dist=1e-6, plane_co=(x, 0, 0), plane_no=(1, 0, 0))["geom_cut"]
        bm.normal_update()
        for v, n in [(v, v.normal.copy()) for v in u if isinstance(v, bmesh.types.BMVert)]:
            v.co -= n * .0019
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    print("   mjuk", LOD, len(bm.faces), "ytor")
    bpy.data.objects.remove(o), bpy.data.meshes.remove(me), bpy.data.metaballs.remove(mb)
    assert bm.faces
    obj(bm, mat, 180)


def duk(F_, mat, n=12, m=8, tjock=.004, uv=None):
    """Tygstycke: F_(u, v) -> (x, y, z)."""
    n, m, bm = nn(n, 2), nn(m, 1), bmesh.new()
    V = [[bm.verts.new(F_(i / n, j / m)) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            bm.faces.new([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]])
    if tjock:
        bm.normal_update()
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=tjock)
    obj(bm, mat, 85, adr=0, uv=uv)


def bild(ruta, x, y, z, w, h, mat="grafik", rygg=False):
    """Grafik i xz-planet, framsidan mot +y, mitten i (x, y, z)."""
    a, b, c, d = R[ruta]
    X = T[-1]
    N = X.to_3x3().normalized() @ Vector((0, 1, 0))
    P = [E(X @ Vector((x + s * w / 2, y, z + t * h / 2))) for s, t in ((1, -1), (-1, -1), (-1, 1), (1, 1))]          # sett framifrån (+y mot betraktaren) ligger +x till vänster
    MOD.f.append((P, [(a, b), (c, b), (c, d), (a, d)], E(N), mat, (LOD,), None))
    if rygg:
        MOD.f.append(([p for p in P], [(a, b)] * 2 + [(a, b + .001)] * 2, tuple(-q for q in E(N)), mat, (LOD,), None))


def tavla(ruta, x, y, z, w, h, t=.004, kant="farg:creme"):
    """Blad eller skylt med tjocklek, baksidan i y."""
    lada(x - w / 2, x + w / 2, y, y + t, z - h / 2, z + h / 2, kant, .0)
    bild(ruta, x, y + t + .0018, z, w, h)


HELA = ("Fasad", "Slit", "Rum", "Fonster", "Tillbygge", "Smygar", "Hallsaker", "Gavel", "Ruin_")                      # huset och gräset har bara sina tre LOD


def glesa(F, namn):
    """LOD3 för lösa saker, långt bort: smådelar bort och resten hopslaget ur LOD2, ungefär en fjärdedel kvar, högst 420 trianglar."""
    import bpy
    mats = sorted({f[3] for f in F})
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    n0 = 0
    for P, U, n, m, *_ in F:
        V, U = [Vector(p) for p in P], list(U)
        g = sum(((V[i] - V[0]).cross(V[(i + 1) % len(V)] - V[0]) for i in range(len(V))), Vector())
        if g.dot(Vector(n)) < 0:
            V, U = V[::-1], U[::-1]
        q = bm.faces.new([bm.verts.new(v) for v in V])
        q.material_index = mats.index(m)
        n0 += len(P) - 2
        for l, u in zip(q.loops, U):
            l[uv].uv = u
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    kvar, delar = set(bm.faces), []
    while kvar:
        o, d = [kvar.pop()], []
        while o:
            y = o.pop()
            d.append(y)
            for e in y.edges:
                for z in e.link_faces:
                    if z in kvar:
                        kvar.discard(z), o.append(z)
        P = [v.co for y in d for v in y.verts]
        L = sorted(max(p[i] for p in P) - min(p[i] for p in P) for i in range(3))
        delar.append((L[2] * L[1] + .1 * L[2] ** 2, sum(y.calc_area() for y in d), d))
    delar.sort(key=lambda q: -q[0])
    tot, sum_, bort, antal = sum(q[0] for q in delar), 0, [], 0
    for i, (v, _, d) in enumerate(delar):                                            # de delar som syns mest, tills 96 % av storleken är med
        if i and (sum_ > .96 * tot or antal > 60):
            bort += d
        else:
            sum_ += v
            antal += 1
    bmesh.ops.delete(bm, geom=bort, context="FACES")
    mal = max(90, min(420, round(n0 * .25)))
    me = bpy.data.meshes.new("gles")
    bm.to_mesh(me)
    n1 = len(bm.faces)
    bm.free()
    o = bpy.data.objects.new("gles", me)
    bpy.context.scene.collection.objects.link(o)
    if n1 > mal:
        q = o.modifiers.new("d", "DECIMATE")
        q.ratio, q.use_collapse_triangulate = mal / n1, True
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    bm.normal_update()
    ut = []
    for y in bm.faces:
        if y.calc_area() < 1e-7:
            continue
        N = []
        for l in y.loops:
            z = sum((h.normal * h.calc_area() for h in l.vert.link_faces if h.normal.dot(y.normal) > .6), Vector())
            z = z.normalized() if z.length > 1e-12 else y.normal
            N.append(tuple(z if z.dot(y.normal) > .3 else y.normal))
        ut.append(([tuple(v.co) for v in y.verts], [tuple(l[uv].uv) for l in y.loops], tuple(y.normal), mats[y.material_index], (3,), N))
    bm.free()
    bpy.data.objects.remove(o)
    print("   LOD3", namn, n0, "->", len(ut), flush=True)
    return ut


RENT = ("hembok", "barnplagg", "p", "s_", "glas", "spegel", "sgraf", "grafik", "ngraf", "hgraf", "fgraf", "tyg", "larm", "vaxt", "gummi", "lyse", "lek", "slit", "tapet", "golv", "guld", "nnat")      # tyg, bilder, glas, växter och annat som har eget slitage


def bruk(alla, namn):
    """Bruksspår på stora släta ytor: gulnad ton, smuts längs kanter och nertill (0,9 mm utanför), och nötning runt handtagen där händerna tar (1,3 mm utanför)."""
    rnd, ut = random.Random(namn + "bruk"), []; blank = {MN(m) for m in ("rostfri", "stal", "guld")}; gr = {}
    for f in alla:
        if f[3] in blank and 0 in f[4]: gr.setdefault(0, []).append(sum((Vector(p) for p in f[0]), Vector()) / len(f[0]))
    gr = gr.get(0, [])
    for P, U, n, m, L, N in ((*f[:5], None) for f in alla):
        if L[0] > 1 or len(P) != 4 or n[1] < -.5 or m.startswith(RENT) and not m.startswith("platsvart") and not m.startswith("port_"): continue
        q = [Vector(p) for p in P]; a, b = (q[1] - q[0]), (q[3] - q[0]); A, B = a.length, b.length
        if min(A, B) < (.12 if L[0] == 0 else .3) or A * B < .03 or abs(a.dot(b)) > .15 * A * B or (q[2] - q[1] - b).length > .1 * max(A, B): continue
        st = abs(n[1]) < .5
        if abs(a[1]) > abs(b[1]) if st else B > A: q = [q[3], q[0], q[1], q[2]]; a, b = (q[1] - q[0]), (q[3] - q[0]); A, B = B, A
        if st and b[1] < 0: q = [q[3], q[2], q[1], q[0]]; b = -b
        k = R["lang0" if A > 2.1 * B else f"hog{rnd.randrange(4)}" if B > 1.45 * A else f"kv{rnd.randrange(3)}"] if st else R["langb0" if A > 2.1 * B else "kvb0"]; u, v = (k[0], k[2]), (k[1], k[3])
        if rnd.random() < .5: u = u[::-1]
        nv = Vector(n); lagt = lambda Q, uv, mat: ut.append((Q, uv, n, mat, L, [n] * 4) if (Q[1] - Q[0]).cross(Q[2] - Q[0]).dot(nv) * (q_ := (Vector(P[1]) - Vector(P[0])).cross(Vector(P[2]) - Vector(P[0])).dot(nv)) >= 0 else (Q[::-1], uv[::-1], n, mat, L, [n] * 4))
        lagt([p + nv * .0009 for p in q], [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])], "pmobel")
        if not st or L[0]: continue
        ax, ay = a / A, b / B; H_ = [((g - q[0]).dot(ax), (g - q[0]).dot(ay)) for g in gr if .003 < (g - q[0]).dot(nv) < .075]; H_ = [h for h in H_ if -.01 < h[0] < A + .01 and -.01 < h[1] < B + .01]
        kl = []
        for h in sorted(H_):                                                                     # ett märke per handtag
            v = [c for c in kl if any(math.dist(h, o) < .13 for o in c)]; kl = [c for c in kl if c not in v] + [sum(v, []) + [h]]
        for c in kl:
            x0, x1, y0, y1 = min(h[0] for h in c), max(h[0] for h in c), min(h[1] for h in c), max(h[1] for h in c)
            if not .05 < max(x1 - x0, y1 - y0) < .5: continue
            r = R[f"nott{rnd.randrange(2)}"]; m_ = .06; X0, X1, Y0, Y1 = x0 - m_, x1 + m_, y0 - m_ * 1.2, y1 + m_; c0, c1, d0, d1 = max(.004, X0), min(A - .004, X1), max(.004, Y0), min(B - .004, Y1); w = lambda x, y: (r[0] + (r[2] - r[0]) * (x - X0) / (X1 - X0), r[1] + (r[3] - r[1]) * (y - Y0) / (Y1 - Y0))
            V = ((c0, d0), (c1, d0), (c1, d1), (c0, d1)); lagt([q[0] + ax * x + ay * y + nv * .0013 for x, y in V], [w(*t) for t in V], "pdekal")
    return ut


def bygg(namn, fn, *a, **k):
    global LOD, MOD
    MOD = M(namn)
    MOD.slit = not namn[4:].startswith(HELA)
    MOD.rnd = random.Random(namn)
    for LOD in (0, 1, 2):
        MOD.nr = 0
        MOD.rnd.seed(namn)
        random.seed(namn)
        fn(*a, **k)
    LOD = 0
    if MOD.slit and "kv0" in R: MOD.fardiga += bruk(MOD.f + MOD.fardiga, namn)
    if "_Slit" in namn:                                                          # LOD0 som förr, LOD1 och LOD2 hopslagna
        import slitlod
        H = [(*f[:5], f[5] if len(f) > 5 else None) for f in MOD.f + MOD.fardiga]; MOD.f = [f for f in MOD.f if f[4] == (0,)]; MOD.fardiga = [f for f in MOD.fardiga if f[4] == (0,)] + [q for l in (1, 2) for q in slitlod.glesa([f for f in H if f[4] == (l,)], l, namn)]
    alla = MOD.f + MOD.fardiga
    modell.ALL = (0, 1, 2)
    if not namn[4:].startswith(HELA):
        modell.ALL = (0, 1, 2, 3)
        MOD.fardiga += glesa([f for f in alla if 2 in f[4]], namn)
    if not MOD.f:
        MOD.f.append(MOD.fardiga.pop())
    yta = sorted({c[2].rsplit("_", 1)[0] for c in MOD.col})
    MOD.build()
    modell.info[namn]["yta"] = yta
    P = [p for f in alla for p in f[0]]
    modell.info[namn]["bounds"] = [round(min(p[i] for p in P), 3) for i in range(3)] + [round(max(p[i] for p in P), 3) for i in range(3)]
    print("   mått", modell.info[namn]["bounds"], flush=True)
