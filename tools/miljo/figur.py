"""Gemensam figurbyggare för statyerna: grundkropp (Blender Studio Human Base Meshes 1.4.1, CC0), leder även i fingrarna, armar och ben som når ett mål, tyg och hår.
Fram är -Y, vänster (V) är +X, meter. Allt utom grundkroppen är eget."""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector
import functools
print = functools.partial(print, flush=True)
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
HBM = "human_base_meshes_bundle.blend"
steg = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
enh = lambda v: Vector(v).normalized()


def bas(langs, sida):
    """Rätvinklig bas som kolumner: langs, sida (rätad), kryss."""
    a = enh(langs)
    b = Vector(sida)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


class Figur:
    def __init__(s, blend, kon="male", form=None):
        with bpy.data.libraries.load(blend) as (a, b):
            b.objects = [n for n in a.objects if n.startswith(f"GEO-body_{kon}_realistic")]
        S = bpy.context.scene
        kropp = next(o for o in b.objects if len(o.data.vertices) > 5000)
        ogon = [o for o in b.objects if o is not kropp]
        for o in b.objects:
            S.collection.objects.link(o)
        kropp.modifiers.clear()
        kropp.matrix_world = Matrix()
        bpy.context.view_layer.update()
        s.V = V = np.array([v.co for v in kropp.data.vertices])
        s.F = [tuple(p.vertices) for p in kropp.data.polygons]
        s.OV = [np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in ogon]
        s.OF = [[tuple(p.vertices) for p in o.data.polygons] for o in ogon]
        s.leder(kropp)
        if form:
            form(s)
        kropp.data.vertices.foreach_set("co", s.V.astype(np.float32).ravel())
        s.vikter(kropp)
        for o in b.objects:
            bpy.data.objects.remove(o)

    def mitt(s, z, x0, x1, dz=.02):
        q = s.V[(abs(s.V[:, 2] - z) < dz) & (s.V[:, 0] > x0) & (s.V[:, 0] < x1)]
        return (q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, z)

    def fingrar(s, o):
        """Fingrarnas riktning ur nätet: varje finger är en egen ö nedanför knogarna."""
        V, nb = s.V, [[] for _ in s.V]
        for e in o.data.edges:
            a, b = e.vertices
            nb[a].append(b), nb[b].append(a)
        topp = [i for i, p in enumerate(V) if p[0] > .25 and .6 < p[2] < .87 and all(V[j][2] >= p[2] for j in nb[i])]
        topp.sort(key=lambda i: V[i][1])
        tum = max(topp, key=lambda i: V[i][2])
        ut = {}
        rest = [i for i in topp if i != tum]
        for namn, i in [("t", tum)] + list(zip("abcd", rest)):              # a pekfinger ... d lillfinger
            hojd = .052 if namn == "t" else .075
            sedd, ko = {i}, [i]
            while ko:
                k = ko.pop()
                for j in nb[k]:
                    if j not in sedd and V[j][2] < V[i][2] + hojd and np.linalg.norm(V[j] - V[i]) < hojd * 1.15 and (namn == "t" or abs(V[j][1] - V[i][1]) < .016 + (V[j][2] - V[i][2]) * .25):
                        sedd.add(j), ko.append(j)
            P = V[list(sedd)]
            c0, c1 = P[P[:, 2] < V[i][2] + .016].mean(0), P[P[:, 2] > V[i][2] + hojd - .022].mean(0)
            r = (c1 - c0) / np.linalg.norm(c1 - c0)
            L = (.062, .092)[namn != "t"] if namn != "d" else .074
            ut[namn] = [V[i] + r * L * t for t in ((1, .56, .0) if namn == "t" else (1, .55, .26, .0))]
        return ut

    def leder(s, o):
        kna, ank = s.mitt(.47, .02, .3), s.mitt(.085, .02, .3)
        arm, hand = s.mitt(1.10, .225, .5), s.mitt(.875, .28, .5)
        hoft, axel = np.array([.09, 0., .90]), np.array([.142, .02, 1.355])
        s.F_ = s.fingrar(o)
        s.B = B = {"pelvis": ((0, .0, .90), (0, .0, 1.02)), "rygg": ((0, .0, 1.02), (0, .0, 1.20)), "brost": ((0, .0, 1.20), (0, .01, 1.40)), "hals": ((0, .01, 1.40), (0, -.02, 1.49)), "huvud": ((0, -.02, 1.49), (0, -.04, 1.68))}
        s.FAR = FAR = {"pelvis": None, "rygg": "pelvis", "brost": "rygg", "hals": "brost", "huvud": "hals"}
        for q, n in ((1, "V"), (-1, "H")):
            m = np.array([q, 1, 1])
            tan = np.array([ank[0] * 1.15, ank[1] - .17, .01])
            kn = (s.F_["a"][0] + s.F_["d"][0]) / 2
            for k, f, a, b in (("lar", "pelvis", hoft, kna), ("vad", "lar", kna, ank), ("fot", "vad", ank, tan), ("nyckel", "brost", np.array([.03, -.02, 1.38]), axel), ("over", "nyckel", axel, arm), ("under", "over", arm, hand), ("hand", "under", hand, kn)):
                B[k + n], FAR[k + n] = (a * m, b * m), f if f in ("pelvis", "brost") else f + n
            for g, L in s.F_.items():
                for i, (a, b) in enumerate(zip(L, L[1:])):
                    B[f"{g}{i}{n}"], FAR[f"{g}{i}{n}"] = (a * m, b * m), f"{g}{i - 1}{n}" if i else "hand" + n

    def vikter(s, kropp):
        S = bpy.context.scene
        a_ = bpy.data.armatures.new("a")
        A = bpy.data.objects.new("a", a_)
        S.collection.objects.link(A)
        bpy.context.view_layer.objects.active = A
        bpy.ops.object.mode_set(mode="EDIT")
        for n, (p, q) in s.B.items():
            e = a_.edit_bones.new(n)
            e.head, e.tail = p, q
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.select_all(action="DESELECT")
        kropp.select_set(True), A.select_set(True)
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
        s.NAMN = list(s.B)
        gi = {g.index: s.NAMN.index(g.name) for g in kropp.vertex_groups if g.name in s.NAMN}
        W = np.zeros((len(s.V), len(s.NAMN)))
        for i, v in enumerate(kropp.data.vertices):
            for g in v.groups:
                if g.group in gi:
                    W[i, gi[g.group]] = g.weight
        W[W.sum(1) < 1e-4, s.NAMN.index("brost")] = 1
        k = steg(s.V[:, 2], 1.435, 1.475)[:, None] * (abs(s.V[:, :1]) < .12)   # ansiktet är stelt
        W = W / W.sum(1, keepdims=True)
        s.W = W * (1 - k) + k * np.eye(len(s.NAMN))[s.NAMN.index("huvud")]
        bpy.data.objects.remove(A)

    # ------------------------------------------------------------------ ställningen
    def pose(s, rikt, grepp, vrid=None):
        """rikt[ben] = önskad riktning, eller (riktning, tummens riktning) för händer och underarmar, eller Matrix. grepp[V/H][finger] = böjning per led i grader (mot handflatan)."""
        s.rikt, s.grepp, s.R, s.T = rikt, grepp, {}, {}
        for n in s.NAMN:
            s._ben(n)

    def _ben(s, n):
        p, q = (Vector(x) for x in s.B[n])
        f = s.FAR[n]
        R0 = s.R[f] if f else Matrix.Identity(3)
        m = s.rikt.get(n)
        if m is None and n[0] in "tabcd" and n[1].isdigit():
            g = s.grepp.get(n[2], {}).get(n[0], (12, 12, 12))
            sg = 1 if n[2] == "V" else -1
            h = s.R["hand" + n[2]]
            v = sum(g[:int(n[1]) + 1])
            if n[0] == "t":                                                 # tummen: böjning, och hur långt den förs in över handflatan
                in_ = g[2] if len(g) > 2 else 0
                v = sum(g[:int(n[1]) + 1])
                R = h @ Matrix.Rotation(math.radians(in_ * sg), 3, "Z") @ Matrix.Rotation(math.radians(v * sg), 3, "Y")
            else:
                spr = {"a": -1, "b": -.3, "c": .3, "d": 1}[n[0]] * (g[3] if len(g) > 3 else 0)
                R = h @ Matrix.Rotation(math.radians(spr), 3, "X") @ Matrix.Rotation(math.radians(v * sg), 3, "Y")
        elif m is None:
            R = R0
        elif isinstance(m, Matrix):
            R = m
        elif isinstance(m[0], (tuple, Vector)):
            R = bas(m[0], m[1]) @ bas(q - p, (0, -1, 0)).transposed()
        else:                                                               # kortaste vridningen från förälderns läge
            d = R0 @ (q - p)
            R = d.rotation_difference(Vector(m)).to_matrix() @ R0
        if n[:-1] == "under" and isinstance(s.rikt.get("hand" + n[-1]), Matrix):   # underarmen vrids med handen: annars snörs handleden av
            ax = (R @ (q - p)).normalized()
            x, y = (M_ @ Vector((0, -1, 0)) for M_ in (R, s.rikt["hand" + n[-1]]))
            x, y = (x - ax * x.dot(ax)).normalized(), (y - ax * y.dot(ax)).normalized()
            R = Matrix.Rotation(.62 * math.atan2(x.cross(y).dot(ax), x.dot(y)), 3, ax) @ R
        s.R[n], s.T[n] = R, (R0 @ p + s.T[f] if f else p) - R @ p

    def led(s, n, slut=False):
        return s.R[n] @ Vector(s.B[n][slut]) + s.T[n]

    def na(s, over, under, mal, pol):
        """Tvåledat ben eller arm till målet: riktningar för över- och underdel. pol = åt vilket håll armbågen eller knät pekar."""
        a, l1, l2 = s.led(over), (Vector(s.B[over][1]) - Vector(s.B[over][0])).length, (Vector(s.B[under][1]) - Vector(s.B[under][0])).length
        d = Vector(mal) - a
        L = min(d.length, (l1 + l2) * .995)
        d.normalize()
        p = Vector(pol)
        p = (p - d * p.dot(d)).normalized()
        c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
        k = a + d * l1 * c + p * l1 * math.sqrt(max(0, 1 - c * c))
        if (Vector(mal) - a).length > l1 + l2:
            print("NÅR INTE", over, round((Vector(mal) - a).length - l1 - l2, 3))
        return (k - a), (a + d * L - k)

    def grepp_vid(s, hand, a, b, vila, mal):
        """Handens läge när vilopunkten (i grundställningen, vänster hand) ska ligga på målet: ger handleden och riktningarna."""
        p, q = (Vector(x) for x in s.B[hand])
        m = Vector((-1 if hand[-1] == "H" else 1, 1, 1))
        Rm = bas(a, b) @ bas(q - p, (0, -1, 0)).transposed()
        return Vector(mal) - Rm @ (Vector(vila) * m - p), Rm

    def tryck(s, finger, mal, grans=((-12, 85), (6, 95), (4, 62), (-14, 14)), varv=6, tyst=False):
        """Böjer ett finger så att spetsen når målet. finger = "aV" osv. Ändrar s.grepp."""
        g, h = finger
        B_ = [n for n in s.NAMN if n[0] == g and n[1].isdigit() and n[2] == h]
        G = s.grepp.setdefault(h, {})
        x = list(G.get(g, (30, 40, 25, 0)))[:4] + [0] * (4 - len(G.get(g, (30, 40, 25, 0))))
        x = x[:4]

        def fel(q):
            G[g] = tuple(q)
            for n in B_:
                s._ben(n)
            return (s.led(B_[-1], True) - Vector(mal)).length + .00002 * abs(q[0] - q[1]) + (.00002 * abs(q[1] * .62 - q[2]) if g != "t" else 0)
        b, st = fel(x), 24.
        for _ in range(varv * 3):
            for i in range(4 if g != "t" else 3):
                for d in (st, -st):
                    y = list(x)
                    y[i] = min(grans[i][1], max(grans[i][0], y[i] + d))
                    e = fel(y)
                    if e < b:
                        x, b = y, e
            st *= .72
        fel(x)
        if tyst:
            return b
        print("finger", finger, [round(v) for v in x], "rest", round(b * 1000, 1), "mm")

    def sok_hand(s, stall_, fingrar, grid):
        """Prövar små förflyttningar av handen tills alla fingrar når sina mål. stall_(d) ställer armen, fingrar = [(finger, mål, gränser eller None)]."""
        bast = None
        for steg_ in grid:
            mitt_ = bast[1] if bast else Vector((0, 0, 0))
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for k in (-1, 0, 1):
                        d = mitt_ + Vector((i, j, k)) * steg_
                        stall_(d)
                        e = sum(s.tryck(f, m, **({"grans": g} if g else {}), varv=3, tyst=True) ** 2 for f, m, g in fingrar) + .02 * d.length_squared
                        if bast is None or e < bast[0]:
                            bast = e, d
        stall_(bast[1])
        print("hand flyttad", [round(x * 1000) for x in bast[1]], "mm")
        for f, m, g in fingrar:
            s.tryck(f, m, **({"grans": g} if g else {}))

    def stall(s, v, w):
        RM, TM = np.array([np.array(s.R[n]) for n in s.NAMN]), np.array([np.array(s.T[n]) for n in s.NAMN])
        return np.einsum("vb,bij,vj->vi", w, RM, v) + w @ TM

    def vikt(s, *namn):
        return s.W[:, [i for i, n in enumerate(s.NAMN) if n in namn or n[:-1] in namn]].sum(1)


def objekt(namn, v, f, mat=None, slat=True):
    m = bpy.data.meshes.new(namn)
    m.from_pydata([tuple(map(float, p)) for p in v], [], [[int(i) for i in q if i >= 0] for q in f])
    if mat:
        m.materials.append(mat)
    if slat:
        m.shade_smooth()
    o = bpy.data.objects.new(namn, m)
    bpy.context.scene.collection.objects.link(o)
    return o


def mod(o, typ, **k):
    m = o.modifiers.new(typ, typ)
    for a, b in k.items():
        setattr(m, a, b)
    return m


def farvat(o):
    bpy.context.view_layer.update()
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    return np.array([o.matrix_world @ v.co for v in m.vertices]), [tuple(p.vertices) for p in m.polygons]


def normaler(v, f):
    m = bpy.data.meshes.new("n")
    m.from_pydata(v.tolist(), [], [list(q) for q in f])
    n = np.array([x.normal for x in m.vertices])
    bpy.data.meshes.remove(m)
    return n


def slata(V, F, vikt, n, k=.6):
    gr = [[] for _ in V]
    for f in F:
        for i in range(len(f)):
            gr[f[i]].append(f[i - 1]), gr[f[i - 1]].append(f[i])
    nb = np.array([(g * 4)[:8] if g else [i] * 8 for i, g in enumerate(gr)])
    V = V.copy()
    for _ in range(n):
        V += (V[nb].mean(1) - V) * (k * vikt)[:, None]
    return V


def tyg(fig, valj, namn, ut, pinna, krymp=0., styv=.6, massa=.35, kropp=None, bilder=70, vind=None, extra=None, sten=None, vila=14):
    """Plagg ur kroppens ytor som faller på den ställda kroppen. valj = mask per hörn, pinna(p, vikter) = 0..1, extra(bm-lista) kan lägga till ringar (kjol)."""
    V, W, F = fig.V, fig.W, fig.F
    S = bpy.context.scene
    ix = -np.ones(len(V), int)
    N = normaler(V, F)
    fs = [f for f in F if valj[list(f)].all()]
    an = sorted({i for f in fs for i in f})
    ix[an] = np.arange(len(an))
    v, w, f = V[an] + N[an] * ut, W[an], [tuple(int(ix[i]) for i in q) for q in fs]
    if extra:
        v, w, f = extra(v, w, f)
    m = bpy.data.meshes.new(namn)
    m.from_pydata(v.tolist(), [], f)
    t = bpy.data.objects.new(namn, m)
    S.collection.objects.link(t)
    t.modifiers.new("s", "SUBSURF").levels = 1
    v2, f2 = farvat(t)
    bpy.data.objects.remove(t)
    kd = KDTree(len(v))
    for i, p in enumerate(v):
        kd.insert(p, i)
    kd.balance()
    w2 = []
    for p in v2:
        n = kd.find_n(p, 4)
        k = np.array([1 / (d + 1e-5) ** 2 for _, _, d in n])
        w2.append((w[[i for _, i, _ in n]] * k[:, None]).sum(0) / k.sum())
    w2 = np.array(w2)

    def ror(o, v, w):
        """Kroppen går från grundställning till ställningen genom att varje led vrids (inte raka linjer: då krymper armar och ben)."""
        o.shape_key_add(name="Basis")
        n = 6
        for k in range(1, n + 1):
            sk = o.shape_key_add(name=str(k))
            sk.data.foreach_set("co", mellan(fig, v, w, k / n).astype(np.float32).ravel())
            for b, x in ((2 + (k - 1) * 7, 0), (2 + k * 7, 1), (2 + (k + 1) * 7, 0 if k < n else 1)):
                sk.value = x
                sk.keyframe_insert("value", frame=b)
        for fc in o.data.shape_keys.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    if kropp is None:
        kropp = V
    kol = objekt("kollision", kropp, F)
    ror(kol, kropp, W)
    kol.modifiers.new("c", "COLLISION")
    kol.collision.thickness_outer, kol.collision.cloth_friction = .004, 12
    if sten:                                                                # stenen kommer upp underifrån när han sätter sig
        sten.modifiers.new("c", "COLLISION")
        sten.collision.thickness_outer, sten.collision.cloth_friction = .006, 25
        for b, z in ((1, -1.2), (46, -1.2), (68, 0)):
            sten.location.z = z
            sten.keyframe_insert("location", frame=b)
    o = objekt(namn, v2, f2)
    ror(o, v2, w2)
    g = o.vertex_groups.new(name="pin")
    for i, p in enumerate(v2):
        k = pinna(p, w2[i])
        if k > 0:
            g.add([i], float(k), "REPLACE")
    c = o.modifiers.new("t", "CLOTH")
    q = c.settings
    q.quality, q.mass, q.air_damping, q.vertex_group_mass, q.pin_stiffness = 8, massa, 1., "pin", 1
    q.tension_stiffness, q.compression_stiffness = 15, 10
    q.shear_stiffness, q.bending_stiffness, q.shrink_min = 5, styv, krymp
    c.collision_settings.distance_min, c.collision_settings.collision_quality = .004, 4
    c.collision_settings.use_self_collision, c.collision_settings.self_distance_min = True, .004
    c.point_cache.frame_start, c.point_cache.frame_end = 1, bilder
    if vind:
        bpy.ops.object.effector_add(type="WIND")
        x = bpy.context.object
        x.rotation_euler, x.field.strength, x.field.noise = [math.radians(a) for a in vind[0]], vind[1], 2
    import time as _t; _t0 = _t.time()
    for b in range(1, bilder + 1):
        S.frame_set(b)
        if b % 6 == 0 and __import__("os").environ.get("TYGSPAR"):            # mellanstegen, för att se var tyget släpper
            np.savez(f'{__import__("os").environ["TYGSPAR"]}_{b:03d}.npz', v=farvat(o)[0], k=farvat(kol)[0], q=[len(o.data.vertices)])
        if b % 20 == 0:
            print("bild", b, round(_t.time() - _t0), "s")
    ut_ = farvat(o)
    for x in (kol, o):
        bpy.data.objects.remove(x)
    if sten:
        sten.animation_data_clear()
        sten.modifiers.clear()
        sten.location.z = 0
    S.frame_set(1)
    return ut_


def mellan(fig, v, w, t):
    """Ställningen till andelen t: varje bens vridning (relativt föräldern) tas till andelen t."""
    R, T = {}, {}
    for n in fig.NAMN:
        f = fig.FAR[n]
        rel = (fig.R[f].transposed() @ fig.R[n] if f else fig.R[n]).to_quaternion()
        r = Matrix.Identity(3).to_quaternion().slerp(rel, t).to_matrix()
        p = Vector(fig.B[n][0])
        R[n] = R[f] @ r if f else r
        T[n] = (R[f] @ p + T[f] if f else p) - R[n] @ p
    RM, TM = np.array([np.array(R[n]) for n in fig.NAMN]), np.array([np.array(T[n]) for n in fig.NAMN])
    return np.einsum("vb,bij,vj->vi", w, RM, v) + w @ TM


def slinga(namn, vagar, rad, kant=7, mat=None, platt=1.):
    """Trådar (hår, strängar, band) som ett nät: vagar = punktlistor, rad(t, nr) = radie."""
    V, F = [], []
    for nr, P in enumerate(vagar):
        P = [Vector(p) for p in P]
        u, b0 = None, len(V)
        for j, p in enumerate(P):
            d = (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized()
            if u is None:
                u = d.orthogonal().normalized()
            u = (u - d * u.dot(d)).normalized()
            x, r = d.cross(u), rad(j / (len(P) - 1), nr)
            V += [p + u * math.cos(2 * math.pi * i / kant) * r * platt + x * math.sin(2 * math.pi * i / kant) * r for i in range(kant)]
        for j in range(len(P) - 1):
            F += [(b0 + j * kant + i, b0 + j * kant + (i + 1) % kant, b0 + (j + 1) * kant + (i + 1) % kant, b0 + (j + 1) * kant + i) for i in range(kant)]
        F += [tuple(range(b0, b0 + kant))[::-1], tuple(range(len(V) - kant, len(V)))]
    return objekt(namn, V, F, mat)


def har(bvh, rotter, langd, rng, steg_=.011, avst=.006, falla=1., lock=.0, bort=None):
    """Hårslingor: från roten längs hjässan och ned, alltid strax utanför kroppen. rotter = [(punkt, startriktning)]."""
    ut = []
    for k, (p, d) in enumerate(rotter):
        p, d = Vector(p), Vector(d).normalized()
        P, L = [p.copy()], langd(p, k)
        fas, am = rng.uniform(0, 6.28), rng.uniform(.5, 1.3) * lock
        n = max(3, int(L / steg_))
        for i in range(n):
            d = (d + Vector((0, 0, -1)) * .16 * falla).normalized()
            q = p + d * steg_
            h, no, _, a = bvh.find_nearest(q)
            if h is not None:
                ute = (q - h).dot(no)
                if ute < avst:
                    q = h + no * avst
                elif a < .05 and falla > .5:
                    q -= no * min(.0016, (a - avst) * .3)
            if bort:
                q = bort(q)
            d = (q - p).normalized()
            p = q
            t = i / n
            s = d.orthogonal().normalized()
            P.append(p + (s * math.sin(fas + 11 * t) + d.cross(s) * math.cos(fas + 9 * t)) * am * t)
        if max(bvh.find_nearest(q)[3] for q in P) < .055:                   # slingor som står rakt ut i luften tas bort
            m = len(P)
            while m > 6 and bvh.find_nearest(P[m - 1])[3] > avst + .010:    # spetsen ska vila mot kroppen
                m -= 1
            ut.append(P[:m])
    return ut


def lockar(H, antal, rng, samla=.86, tj=.0045):
    """Samlar slingorna i lockar: varje slinga dras mot sin lockledare, mest i spetsen."""
    L = rng.sample(range(len(H)), min(antal, len(H)))
    ut = []
    for k, P in enumerate(H):
        g = min(L, key=lambda i: (H[i][0] - P[0]).length + .6 * (H[i][min(len(H[i]), len(P)) - 1] - P[min(len(H[i]), len(P)) - 1]).length)
        Q, a, r = H[g], rng.uniform(0, 6.28), tj * rng.uniform(.3, 1.)
        n = len(P) - 1
        ny = []
        for i, p in enumerate(P):
            t = i / n
            q = Q[min(len(Q) - 1, round(t * (len(Q) - 1)))]
            d = (Q[min(len(Q) - 1, round(t * (len(Q) - 1)) + 1)] - Q[max(0, round(t * (len(Q) - 1)) - 1)])
            u = d.orthogonal().normalized() if d.length else Vector((1, 0, 0))
            w = d.normalized().cross(u) if d.length else Vector((0, 1, 0))
            v = a + 5 * t
            k_ = samla * float(steg(t, .10, .80)) * (k != g)
            ny.append(p.lerp(q + (u * math.cos(v) + w * math.sin(v)) * r * (1.15 - t), k_))
        for _ in range(2):
            ny = [ny[0]] + [(ny[i - 1] + ny[i] * 2 + ny[i + 1]) / 4 for i in range(1, n)] + [ny[-1]]
        ut.append(ny)
    return ut


def kurva(P, n=5):
    """Mjuk kurva genom punkterna (Catmull-Rom)."""
    Q, ut = [np.array(p, float) for p in [P[0], *P, P[-1]]], []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.arange(n) / n:
            ut.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p) for p in ut] + [tuple(P[-1])]


def fiol(mat, mork, strang):
    """Fiol med lockets ovansida mot +Z och halsen mot +X. Nollpunkten är änden vid hakan. Längd 0,60 m."""
    H = [(0, .0), (.004, .035), (.018, .066), (.045, .088), (.078, .101), (.108, .102), (.132, .094), (.147, .082), (.151, .070), (.163, .059), (.186, .054), (.210, .056), (.224, .064), (.230, .074), (.246, .083), (.272, .085), (.300, .080), (.326, .064), (.345, .040), (.355, .018), (.356, .0)]
    K = kurva(H, 3)
    ring = [Vector((x, y)) for x, y in K] + [Vector((x, -y)) for x, y in K[-2:0:-1]]
    c, n, V, F = Vector((.178, 0)), len(ring), [], []
    prof = [(1.0, .0), (1.025, .003), (1.022, .007), (.97, .0072), (.90, .0085), (.72, .0145), (.45, .0195), (.2, .021), (.0, .0215)]
    nd = len(prof)
    for sg in (1, -1):
        for k, h in prof:
            for p in ring:
                q = c + (p - c) * k if k < .99 else p + (p - c).normalized() * (k - 1) * .13
                V.append((q.x, q.y, sg * (.016 + h)))
    for a in range(2):
        for j in range(nd - 1):
            for i in range(n):
                q = [a * nd * n + j * n + i, a * nd * n + j * n + (i + 1) % n, a * nd * n + (j + 1) * n + (i + 1) % n, a * nd * n + (j + 1) * n + i]
                F.append(q if a == 0 else q[::-1])
    F += [(i, nd * n + i, nd * n + (i + 1) % n, (i + 1) % n) for i in range(n)]      # sargen
    ut = [objekt("fiol", V, F, mat)]

    def lada(namn, P, m, b=.002):
        """Kropp av tvärsnitt längs x: (x, halvbredd, z0, z1)."""
        v = [(x, s * w, z) for x, w, z0, z1 in P for s, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
        f = [(0, 1, 2, 3)[::-1], tuple(range(len(v) - 4, len(v)))] + [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(len(P) - 1) for i in range(4)]
        o = objekt(namn, v, f, m)
        mod(o, "BEVEL", width=b, segments=2)
        ut.append(o)
    lada("hals", [(.345, .013, -.018, .025), (.365, .0115, .006, .027), (.40, .011, .010, .028), (.47, .0105, .012, .029), (.482, .012, .004, .029), (.545, .009, .006, .022)], mat)
    lada("greppbrada", [(.245, .021, .036, .041), (.36, .0165, .029, .036), (.480, .012, .028, .034)], mork, .001)
    lada("strangfaste", [(.012, .008, .024, .028), (.06, .015, .036, .041), (.118, .022, .040, .045)], mork, .001)
    lada("stall", [(.193, .021, .034, .056), (.197, .021, .034, .056)], mork, .0008)
    lada("hakstod", [(.0, .055, .026, .031), (.03, .075, .034, .039), (.062, .06, .037, .041)], mork, .002)
    bpy.context.view_layer.update()
    ut[-1].location.y = .035
    P = [(.552 + math.cos(a) * r, 0, .010 + math.sin(a) * r) for a, r in ((-.5 * math.pi + 2 * math.pi * 1.6 * t, .020 * (1 - .75 * t)) for t in (i / 40 for i in range(41)))]
    ut.append(slinga("snacka", [P], lambda t, _: .0075 - .002 * t, 8, mat, 1.25))
    for i, x in enumerate((.495, .508, .521, .534)):
        s = 1 if i % 2 else -1
        ut.append(slinga(f"skruv{i}", [[(x, -s * .010, .014), (x, s * .022, .014), (x, s * .026, .014), (x, s * .038, .014)]], lambda t, _: .003 if t < .5 else .0065, 8, mork, .6))
    ut.append(slinga("strangar", [[(.115, (i - 1.5) * .0068, .0445), (.195, (i - 1.5) * .0095, .0580), (.482, (i - 1.5) * .0045, .0352)] for i in range(4)], lambda t, _: .0011, 4, strang))
    f = [[(.178 + .036 * math.sin(a) + .004 * a, s * (.034 + .006 * a + .004 * math.cos(a * 1.4)), .0362 - .0012 * abs(a)) for a in (-1.5 + 3 * i / 14 for i in range(15))] for s in (1, -1)]
    ut.append(slinga("fhal", f, lambda t, _: .0028 * (.6 + .8 * abs(2 * t - 1)), 5, mork, .5))
    return ut


def strake(mat, mork):
    """Stråke längs +X, froschen (handen) vid 0, spetsen vid 0,74. Taglet ligger på -Z."""
    a = slinga("strakpinne", [[(x, 0, .016 - .013 * math.sin(math.pi * x / .74)) for x in (.74 * i / 24 for i in range(25))]], lambda t, _: .0050 - .0014 * t, 8, mat)
    b = slinga("tagel", [[(.05, 0, -.004), (.4, 0, -.005), (.728, 0, -.004)]], lambda t, _: .0050, 6, mat, .25)
    v = [(x, s * .0068, z) for x, z0, z1 in ((.002, -.009, .013), (.058, -.009, .013)) for s, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
    c = objekt("frosch", v, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], mork)
    mod(c, "BEVEL", width=.002, segments=2)
    e = slinga("skruv", [[(-.016, 0, .016), (-.004, 0, .016), (.0, 0, .016)]], lambda t, _: .0052, 8, mork)
    d = slinga("spets", [[(.735, 0, .016), (.744, 0, .004), (.728, 0, -.006)]], lambda t, _: .005 - .002 * t, 6, mat)
    return [a, b, c, d, e]
