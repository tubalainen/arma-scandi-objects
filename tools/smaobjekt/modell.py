r"""Byggsats för småobjekten: plana kroppar, svarvade kroppar, grafik, LOD, kollision, portaler, FBX.

Enfusion-koordinater (x öst, y upp, z norr, meter). Workbench speglar z vid import: (x, y, z) -> Blender (x, z, y).
"""
import collections, json, math, random, sys
from pathlib import Path
import bmesh, bpy
from mathutils import Vector
OUT, MATS, INFO = sys.argv[sys.argv.index("--") + 1:][:3]
MAT = json.load(open(MATS))
UVR = json.load(open(Path(__file__).with_name("grafik.json")))
GM = {"wood": "wood_EA270CE454C419FD", "metal": "metal_CE9253778DD8FBDE", "concrete": "concrete_1A05231C3FD1627A",
      "tiles": "tiles_0C63AA54AFA9CC2C", "glass": "glass_3DC7C8A918E3F4A5"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9"}
TILE, KAK = 2.0, .22 * 4            # meter per UV-enhet: delade texturer, kakel (4 plattor à 22 cm)
ALL, L0, L01 = (0, 1, 2), (0,), (0, 1)
info = {}
cos, sin, pi = math.cos, math.sin, math.pi
SIDES = {"-x": 0, "+x": 1, "-y": 2, "+y": 3, "-z": 4, "+z": 5, "*": "*"}


def B(p):
    return (p[0], p[2], p[1])


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def mid(P):
    return [sum(p[i] for p in P) / len(P) for i in range(3)]


def fiber(P):
    """Virkets längdriktning: längsta måttet, men en väggskiva har stående bräder. Trätexturernas fibrer går längs U."""
    d = [max(p[i] for p in P) - min(p[i] for p in P) for i in range(3)]
    k = 1 if d[1] > .6 and max(d[0], d[2]) > .4 else d.index(max(d))
    return Vector([float(i == k) for i in range(3)])


def tile(m):
    return KAK if m.startswith("Kakel") else TILE


class Plan:
    """Eget plan: yaw = kompassriktningen utåt (W), u åt höger sett utifrån, v uppåt."""
    def __init__(s, x, y, z, yaw):
        a = math.radians(yaw)
        s.O, s.W = (x, y, z), (round(sin(a), 6), 0.0, round(cos(a), 6))
        s.U, s.V = (-s.W[2], 0.0, s.W[0]), (0.0, 1.0, 0.0)

    def __call__(s, u, v, t):
        return tuple(s.O[i] + u * s.U[i] + v * s.V[i] + t * s.W[i] for i in range(3))


def rund(w, h, r, cu=0, cv=0, k=6):
    """Rundad rektangel moturs från övre högra hörnet, k + 1 punkter per hörn."""
    P = []
    for q, (su, sv) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(k + 1):
            a = pi / 2 * (q + i / k)
            p = (cu + su * (w / 2 - r) + r * cos(a), cv + sv * (h / 2 - r) + r * sin(a))
            if not P or math.dist(p, P[-1]) > 1e-6:                  # helt rund kortsida: ingen dubblett
                P.append(p)
    return P[:-1] if math.dist(P[0], P[-1]) < 1e-6 else P


class M:
    usage = (("", "Building"), ("_FireGeo", "FireGeo"))
    types = {"MESH", "EMPTY"}

    def __init__(s, name):
        s.name, s.f, s.col, s.kids, s.prt = name, [], [], [], []
        s.fardiga = []                        # ytor från en egen Blender-scen (egna normaler), kontrolleras inte mot varandra

    def face(s, P, uv, n, mat, lods=ALL, smooth=None):
        s.f.append((P, uv, n, mat, lods, smooth))

    def solid(s, faces, mat, lods=ALL, col="metal", langs=None):
        """Konvex kropp av plana ytor; normal bort från mitten, UV i meter längs ytans huvudaxlar."""
        c = mid([p for f in faces for p in f])
        langs = Vector(langs) if langs else fiber([p for f in faces for p in f])
        for i, P in enumerate(faces):
            m = mat if isinstance(mat, str) else mat.get(i, mat["*"])
            if m is None:                      # ytan kommer färdigbakad (fardiga), här behövs bara kollisionen
                continue
            a, b = Vector(sub(P[1], P[0])), Vector(sub(P[-1], P[0]))
            n = a.cross(b)
            if n.length < 1e-9:
                n = Vector(sub(P[2], P[1])).cross(a)
            if n.dot(Vector(sub(mid(P), c))) < 0:
                n = -n
            ax = max(range(3), key=lambda k: abs(n[k]))
            u, v = ((2, 1), (0, 2), (0, 1))[ax]
            t = tile(m)
            n = n.normalized()
            if m.startswith("Tra") and abs(n.dot(langs)) < .9:           # trä: fibrerna längs virket
                a = (langs - n * n.dot(langs)).normalized()
                b = n.cross(a)
                s.face(P, [(a.dot(Vector(p)) / t, b.dot(Vector(p)) / t) for p in P], tuple(n), m, lods)
                continue
            s.face(P, [(p[u] / t, p[v] / t) for p in P], tuple(n), m, lods)
        if col:
            s.col.append((faces, c, GM[col]))

    def box(s, x0, x1, y0, y1, z0, z1, mat, lods=ALL, col="metal"):
        """mat: namn, eller dict med '-x +x -y +y -z +z' och '*'."""
        if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
            return
        if isinstance(mat, dict):
            mat = {SIDES[q]: v for q, v in mat.items()}
        s.solid([[(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)],
                 [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
                 [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]],
                mat, lods, col)

    def prism(s, prof, x0, x1, mat, lods=ALL, col="metal", axis="x"):
        """Profil dras ut längs axis. Profilpunkter: axis x -> (z, y), axis z -> (x, y)."""
        q = (lambda a, y, t: (t, y, a)) if axis == "x" else (lambda a, y, t: (a, y, t))
        A, C = [q(a, y, x0) for a, y in prof], [q(a, y, x1) for a, y in prof]
        n = len(prof)
        s.solid([A, C] + [[A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]] for i in range(n)], mat, lods, col)

    def beam(s, a, b, w, h, mat, lods=ALL, col="wood"):
        """Regel mellan två punkter, w i sidled och h tvärs."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        r = d.cross(Vector((0, 1, 0)))
        r = Vector((1, 0, 0)) if r.length < 1e-3 else r.normalized()
        u = r.cross(d).normalized()
        P = [[tuple(o + r * (i * w / 2) + u * (j * h / 2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o in (a, b)]
        s.solid([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], mat, lods, col, d)

    def lathe(s, prof, mat, seg=(28, 16, 10), axis="y", at=(0, 0, 0), lods=ALL, col=None, uv=None, caps=True):
        """Svarvad kropp, prof = [(r, h)...] med stigande h: mjukt runt om, skarpt mellan profilbitarna.
        uv = (plattor runt om, h0, platthöjd) för kakel."""
        R = {"y": lambda r, a, h: (r * cos(a), h, r * sin(a)), "x": lambda r, a, h: (h, r * cos(a), r * sin(a)),
             "z": lambda r, a, h: (r * cos(a), r * sin(a), h)}[axis]
        T = lambda p: tuple(p[i] + at[i] for i in range(3))
        rm, t = max(p[0] for p in prof), tile(mat)
        for l in lods:
            n = seg[l]
            for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
                L = math.hypot(r1 - r0, h1 - h0)
                if L < 1e-5:
                    continue
                nr, nh = (h1 - h0) / L, -(r1 - r0) / L
                for i in range(n):
                    a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n
                    P = [(r0, a0, h0), (r0, a1, h0), (r1, a1, h1), (r1, a0, h1)]
                    if r0 < 1e-5:
                        P = P[1:]
                    elif r1 < 1e-5:
                        P = P[:3]
                    if uv:
                        U = [(a / (2 * pi) * uv[0] / 4, (h - uv[1]) / uv[2] / 4) for r, a, h in P]
                    else:
                        U = [(a * rm / t, (h + r) / t) for r, a, h in P]
                    s.face([T(R(*p)) for p in P], U, R(nr, (a0 + a1) / 2, nh), mat, (l,), [R(nr, a, nh) for r, a, h in P])
            for (r, h), sg in ((prof[0], -1), (prof[-1], 1)) if caps else ():
                if r > 1e-4:
                    P = [T(R(r, 2 * pi * i / n, h)) for i in range(n)]
                    o = [k for k in range(3) if k != "xyz".index(axis)]
                    s.face(P, [(p[o[0]] / t, p[o[1]] / t) for p in P], R(0, 0, sg), mat, (l,))
        if col:
            n = 12
            A, C = [[T(R(rm, 2 * pi * i / n, h)) for i in range(n)] for h in (prof[0][1], prof[-1][1])]
            s.col.append(([A, C] + [[A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]] for i in range(n)], mid(A + C), GM[col]))

    def capsule(s, x0, x1, y, z, r, mat, seg=(18, 12, 8), lods=ALL, flat=1.0, col=None):
        """Avrundad cylinder längs x (korv, bröd), mjuk även i ändarna."""
        k = 5
        E = r * flat
        pr = [(r * sin(pi / 2 * i / k), x0 + E * (1 - cos(pi / 2 * i / k))) for i in range(k + 1)]
        pr += [(r * sin(pi / 2 * i / k), x1 - E * (1 - cos(pi / 2 * i / k))) for i in range(k, -1, -1)]
        n0 = len(s.f)
        s.lathe(pr, mat, seg, "x", (0, y, z), lods, col, caps=False)
        for i in range(n0, len(s.f)):
            P, U, n, m, l, _ = s.f[i]
            N = []
            for p in P:
                xa = min(max(p[0], x0 + E), x1 - E)
                v = Vector(((p[0] - xa) / flat ** 2, p[1] - y, p[2] - z))
                N.append(tuple(v.normalized()) if v.length > 1e-6 else n)
            s.f[i] = (P, U, n, m, l, N)

    def bild(s, x, y, z, w, h, yaw, ruta, mat="Grafik", lods=ALL):
        """Platt grafik med mitten i (x, y, z), vänd åt kompassriktning yaw."""
        a = math.radians(yaw)
        n = (round(sin(a), 6), round(cos(a), 6))
        r = (-n[1], n[0])
        u0, v0, u1, v1 = UVR[ruta]
        s.face([(x + r[0] * p * w / 2, y + q * h / 2, z + r[1] * p * w / 2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
               [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (n[0], 0, n[1]), mat, lods)

    def valvd(s, x, z, prof, yaw, b0, b1, inn, mat, uvr=None, lods=ALL, n=12):
        """Skal som följer en rund kropp med axeln i (x, z). prof = [(r, y)...] nedifrån; b0..b1 = båglängd åt höger sett utifrån,
        räknad från kompassriktningen yaw. inn = djup inåt för kanterna (None = bara framsidan). uvr = ruta i grafikatlasen."""
        R = max(r for r, y in prof)
        A = [math.radians(yaw) - (b0 + (b1 - b0) * i / n) / R for i in range(n + 1)]
        q = lambda r, y, a: (x + r * sin(a), y, z + r * cos(a))
        y0, y1, t = prof[0][1], prof[-1][1], tile(mat)
        ua, va, uc, vc = UVR[uvr] if uvr else (0, 0, (b1 - b0) / t, (y1 - y0) / t)
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            L = math.hypot(r1 - r0, h1 - h0)
            N = lambda a: ((h1 - h0) / L * sin(a), (r0 - r1) / L, (h1 - h0) / L * cos(a))
            v0, v1 = (va + (vc - va) * (h - y0) / (y1 - y0) for h in (h0, h1))
            for i in range(n):
                a, b = A[i], A[i + 1]
                u0, u1 = (ua + (uc - ua) * k / n for k in (i, i + 1))
                s.face([q(r0, h0, a), q(r0, h0, b), q(r1, h1, b), q(r1, h1, a)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], N((a + b) / 2), mat, lods, [N(a), N(b), N(b), N(a)])
            if inn:
                for a, sg in ((A[0], 1), (A[-1], -1)):
                    s.face([q(r0 - inn, h0, a), q(r0, h0, a), q(r1, h1, a), q(r1 - inn, h1, a)], [(0, 0), (inn / t, 0), (inn / t, L / t), (0, L / t)], (sg * cos(a), 0, -sg * sin(a)), mat, lods)
        for (r, h), sg in ((prof[0], -1), (prof[-1], 1)) if inn else ():
            for i in range(n):
                P = [q(r - inn, h, A[i]), q(r, h, A[i]), q(r, h, A[i + 1]), q(r - inn, h, A[i + 1])]
                s.face(P, [(p[0] / t, p[2] / t) for p in P], (0, sg, 0), mat, lods)

    # ------------------------------------------------------------ rundade rutor i ett eget plan (O, U, V, W): u höger, v upp, w ut
    def ruta(s, pl, w, h, r, t0, t1, mat, uvr=None, lods=ALL, cu=0, cv=0):
        """Rundad platta (framsida vid t1, baksida vid t0 om t0 är satt)."""
        U = rund(w, h, r, cu, cv)
        if uvr:
            a, b, c, d = UVR[uvr]
            uv = [(a + (c - a) * ((u - cu) / w + .5), b + (d - b) * ((v - cv) / h + .5)) for u, v in U]
        else:
            uv = [(u / tile(mat), v / tile(mat)) for u, v in U]
        s.face([pl(u, v, t1) for u, v in U], uv, pl.W, mat, lods)
        if t0 is not None:
            s.face([pl(u, v, t0) for u, v in U], uv, tuple(-x for x in pl.W), mat, lods)
            s.kant(pl, U, t0, t1, mat, 1, lods, (cu, cv))

    def skarvor(s, pl, w, h, r, mat, uvr, lods=ALL, fro=3):
        """Skärvor som sitter kvar i listen när rutan är krossad: taggar längs kanten, sedda från båda håll."""
        a, b, c, d = UVR[uvr]
        s.skarvor_i(pl, rund(w, h, r), lambda u, v: (a + (c - a) * (u / w + .5), b + (d - b) * (v / h + .5)), mat, lods, fro)

    def skarvor_i(s, pl, K, uvf, mat, lods=ALL, fro=3, djup=.19):
        """Samma längs en fri form K [(u, v)] kring origo; uvf(u, v) ger texturens läge."""
        R = random.Random(fro)
        L = [math.dist(p, q) for p, q in zip(K, K[1:] + K[:1])]
        O = sum(L)

        def kant(t):
            t %= O
            for p, q, l in zip(K, K[1:] + K[:1], L):
                if t <= l and l > 0:
                    return tuple(p[i] + (q[i] - p[i]) * t / l for i in (0, 1))
                t -= l
            return K[0]

        t = 0
        while t < O - .05:
            bredd = min(R.uniform(.05, .16), O - t)
            if R.random() < .72:
                P = [kant(t + bredd * i / 3) for i in range(4)]
                mu, mv = kant(t + bredd * R.uniform(.25, .75))
                dj = R.uniform(.25, 1) * min(djup, bredd * 1.5) / max(math.hypot(mu, mv), .05)
                P.append((mu * (1 - dj), mv * (1 - dj)))
                uv = [uvf(u, v) for u, v in P]
                for sg in (1, -1):
                    s.face([pl(u, v, sg * .0015) for u, v in P], uv, tuple(sg * x for x in pl.W), mat, lods)
            t += bredd

    def kant(s, pl, U, t0, t1, mat, sg, lods, c):
        for a, b in zip(U, U[1:] + U[:1]):
            nu, nv = b[1] - a[1], a[0] - b[0]
            if nu * ((a[0] + b[0]) / 2 - c[0]) + nv * ((a[1] + b[1]) / 2 - c[1]) < 0:
                nu, nv = -nu, -nv
            L = math.hypot(nu, nv)
            if L < 1e-6:
                continue
            n = tuple(sg * (nu * pl.U[i] + nv * pl.V[i]) / L for i in range(3))
            s.face([pl(*a, t0), pl(*b, t0), pl(*b, t1), pl(*a, t1)], [(0, 0), (L / TILE, 0), (L / TILE, (t1 - t0) / TILE), (0, (t1 - t0) / TILE)], n, mat, lods)

    def ring(s, pl, w, h, r, b, t0, t1, mat, lods=ALL, cu=0, cv=0):
        """Gummilist: rundad ram med inre mått w x h och bredd b, från t0 till t1."""
        I, Y = rund(w, h, r, cu, cv), rund(w + 2 * b, h + 2 * b, r + b, cu, cv)
        for t, sg in ((t1, 1), (t0, -1)):
            for i in range(len(I)):
                k = (i + 1) % len(I)
                P = [I[i], I[k], Y[k], Y[i]]
                s.face([pl(*p, t) for p in P], [(p[0] / TILE, p[1] / TILE) for p in P], tuple(sg * x for x in pl.W), mat, lods)
        s.kant(pl, Y, t0, t1, mat, 1, lods, (cu, cv))
        s.kant(pl, I, t0, t1, mat, -1, lods, (cu, cv))

    def halskiva(s, pl, u0, u1, v0, v1, hal, t0, t1, mat, bak=None, lods=ALL, col="metal"):
        """Plåt med rundat hål (w, h, r, cu, cv); mat ute (t1), bak inne (t0). Kollision: fyra lådor runt hålet."""
        w, h, r, cu, cv = hal
        H = rund(w, h, r, cu, cv)
        n = len(H) // 4
        C = [(u1, v1), (u0, v1), (u0, v0), (u1, v0)]
        for t, sg, m in ((t1, 1, mat), (t0, -1, bak or mat)):
            N = tuple(sg * x for x in pl.W)
            for q in range(4):
                A = H[q * n:(q + 1) * n]
                for a, b in zip(A, A[1:]):
                    s.face([pl(*p, t) for p in (C[q], a, b)], [(p[0] / TILE, p[1] / TILE) for p in (C[q], a, b)], N, m, lods)
                P = (C[q], A[-1], H[(q + 1) * n % len(H)], C[(q + 1) % 4])
                s.face([pl(*p, t) for p in P], [(p[0] / TILE, p[1] / TILE) for p in P], N, m, lods)
        s.kant(pl, C, t0, t1, mat, 1, lods, ((u0 + u1) / 2, (v0 + v1) / 2))
        if col:
            for a, b, c, d in ((u0, u1, v0, cv - h / 2), (u0, u1, cv + h / 2, v1), (u0, cu - w / 2, cv - h / 2, cv + h / 2), (cu + w / 2, u1, cv - h / 2, cv + h / 2)):
                P = [[pl(*p, t) for p in ((a, c), (b, c), (b, d), (a, d))] for t in (t0, t1)]
                s.col.append((P + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], mid(P[0] + P[1]), GM[col]))

    # ------------------------------------------------------------ bygg och exportera
    def mesh(s, name, faces, mats):
        me = bpy.data.meshes.new(name)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for m in mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new("UVMap")
        nor = []
        for P, U, n, m, sm in faces:
            nb = Vector(B(n)).normalized()
            U, N = list(U), [Vector(B(q)).normalized() for q in sm] if sm else [nb] * len(P)
            V = [Vector(B(p)) for p in P]
            g = Vector((0, 0, 0))
            for i in range(len(V)):
                g += (V[i] - V[0]).cross(V[(i + 1) % len(V)] - V[0])
            if g.dot(nb) < 0:
                V, U, N = V[::-1], U[::-1], N[::-1]
            f = bm.faces.new([bm.verts.new(v) for v in V])
            f.material_index, f.smooth = mats.index(m), bool(sm)
            for l, q in zip(f.loops, U):
                l[uvl].uv = q
            nor += N
        bm.to_mesh(me)
        bm.free()
        me.normals_split_custom_set(nor)
        me.update()
        return ob

    def build(s):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        used = sorted({MAT[f[3]] for f in s.f + s.fardiga})
        rep, tris = [], []
        for l in ALL:
            ob = s.mesh(f"{s.name}_LOD{l}", [(f[0], f[1], f[2], MAT[f[3]], f[5]) for f in s.f + s.fardiga if l in f[4]], used)
            h = coplanar(ob, antal=sum(l in f[4] for f in s.f))
            rep.append(len(h))
            if l == 0:
                for q in h[:12]:
                    print("  CP", s.name, q)
            tris.append(sum(len(p.vertices) - 2 for p in ob.data.polygons))
            bad = sum(ob.data.corner_normals[i].vector.dot(p.normal) < .2 for p in ob.data.polygons for i in p.loop_indices)
            if bad:
                print("  NORMALFEL", s.name, l, bad, [(tuple(round(c, 3) for c in B(p.center)), round(p.area, 6), ob.data.materials[p.material_index].name[13:22]) for p in ob.data.polygons
                                                      if any(ob.data.corner_normals[i].vector.dot(p.normal) < .2 for i in p.loop_indices)][:4])
        cf = []
        for fs, c, gm in s.col:
            for P in fs:
                n = Vector(sub(P[1], P[0])).cross(Vector(sub(P[2], P[1])))
                n = -n if n.dot(Vector(sub(mid(P), c))) < 0 else n
                cf.append((P, [(0, 0)] * len(P), tuple(n), gm, None))
        gms = sorted({f[3] for f in cf})
        for nm, us in s.usage:
            s.mesh(f"UTM_{s.name}{nm}", cf, gms)["usage"] = us
        for n, (kind, P, nn) in enumerate(s.prt, 1):
            s.mesh(f"PRT_{n:02d}", [(P, [(0, 0), (1, 0), (1, 1), (0, 1)], nn, PRT[kind], None)], [PRT[kind]])
        for o in bpy.context.scene.objects:
            o.select_set(True)
        import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
        riktning.vrid_scen(f"{OUT}/SO_{s.name}.fbx")                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/SO_{s.name}.fbx", use_selection=True, object_types=s.types, use_custom_props=True,
                                 add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(INFO).resolve().parent / f"SO_{s.name}.blend"))
        pts = [p for f in s.f for p in f[0]]
        bb = [round(min(p[i] for p in pts), 3) for i in range(3)] + [round(max(p[i] for p in pts), 3) for i in range(3)]
        ext = lambda fs: [[f([p[i] for P in fs for p in P]) for i in range(3)] for f in (min, max)]
        info[s.name] = {"tris": tris, "bounds": bb, "coplanar": rep, "mats": used, "kids": s.kids, "col": [ext(fs) for fs, c, g in s.col]}
        print(f"MODELL {s.name}: tri {tris}, material {len(used)}, COPLANAR {rep}, mått {bb}")


def djup(A, Q, ij):
    """Minsta överlapp mellan två konvexa polygoner längs kanternas normaler (separerande axlar)."""
    i, j = ij
    A, Q, best = [(v[i], v[j]) for v in A], [(v[i], v[j]) for v in Q], 9.0
    for P in (A, Q):
        for a, b in zip(P, P[1:] + P[:1]):
            nx, ny = b[1] - a[1], a[0] - b[0]
            L = math.hypot(nx, ny)
            if L < 1e-6:
                continue
            pa, pq = [(p[0] * nx + p[1] * ny) / L for p in A], [(p[0] * nx + p[1] * ny) / L for p in Q]
            best = min(best, min(max(pa), max(pq)) - max(min(pa), min(pq)))
    return best


def coplanar(ob, tol=.0015, antal=None):
    """Ytor med samma normal i samma plan som överlappar (konvexa polygoner)."""
    me, g, hits = ob.data, collections.defaultdict(list), []
    for p in me.polygons[:antal]:
        if p.area > 1e-6:
            g[tuple(round(c, 2) + 0.0 for c in p.normal)].append((p.normal.dot(p.center), p))
    for it in g.values():
        it.sort(key=lambda t: t[0])
        for i, (d, a) in enumerate(it):
            A = [me.vertices[v].co for v in a.vertices]
            ax = max(range(3), key=lambda k: abs(a.normal[k]))
            for d2, b in it[i + 1:]:
                if d2 - d > tol:
                    break
                Q = [me.vertices[v].co for v in b.vertices]
                if all(min(max(v[k] for v in A), max(v[k] for v in Q)) - max(min(v[k] for v in A), min(v[k] for v in Q)) > .004
                       for k in range(3) if k != ax) and djup(A, Q, [k for k in range(3) if k != ax]) > .003:
                    hits.append((me.materials[a.material_index].name[:24], me.materials[b.material_index].name[:24],
                                 tuple(round(x, 3) for x in B(a.center)), tuple(round(x, 3) for x in B(b.center))))
    return hits


def spara():
    json.dump(info, open(INFO, "w"), indent=1)
    print("SMAOBJEKT OK", len(info), "modeller")
