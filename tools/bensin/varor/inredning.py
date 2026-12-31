r"""Bensinmackens inredning med riktiga varor i 3D: kylvägg, gondoler, lösgodis, bilvård, tidningar, tobak, disk, fikabänk, glassbox, varor utomhus.

    blender.exe -b --factory-startup --python tools\bensin\varor\inredning.py -- <fbx-mapp> <mats.json> [namn,namn]

Lokala axlar: lx = höger för den som står framför, ly = upp, lz = ut mot kunden; origo på golvet mitt på baksidan (gondolerna: mitten).
I motorn blir det framsidan mot +Z. Platserna står i plats.py. Varornas rutor, mått, profiler och konturer kommer från atlas.py (varor.json).
LOD0 full form, LOD1 enklare, LOD2 platta bilder i samma lägen: hyllorna ser aldrig tomma ut på håll.
"""
import json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plats  # noqa: E402
import godis  # noqa: E402
from former import C, GM, GR, S, TILE, U, V, Former, ribbor, rundel, rundrekt  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]
OUT, MAT, BARA = A[0], json.load(open(A[1])), A[2].split(",") if len(A) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)


class Mobel(Former):
    def __init__(s, namn, fro):
        super().__init__()
        s.namn, s.R, s.bak = namn, random.Random(fro), 0

    # ---- varor: (x, y, z) = mitt i botten
    def vara(s, n, x, y, z, yaw=0, pitch=0, mat="Varor", hel=False, roll=0, d=None):
        i = V[n]
        w, h = i["m"]
        k = n[:2]
        if "prof" in i:
            f = lambda l: svarv(i, w, h, ((7, 5)[s.bak], 3, 0)[l], hel)
        elif "kont" in i:
            f = lambda l: kanna(i, w, h, d or {"o_10w40": .11, "o_5w30": .11, "spolar": .13, "doft": .003, "skrapa": .012}.get(n, .062), l, n, hel)
        elif n.startswith("ch_") or k == "g_":
            f = lambda l: kudde(i, w, h, d or (.075 if k == "ch" else .035), ((4, 5), (2, 2), None)[l], 2.2, hel)
        elif k in ("k_", "x_", "t_", "i_") and n != "i_puck":
            f = lambda l: kudde(i, w, h, d or min(w, h) * .55, ((4, 3), (2, 2), None)[l], 3, hel)
        elif n in ("grillkol", "brikett", "ved"):
            f = lambda l: kudde(i, w, h, d or .15, ((5, 6), (3, 3), None)[l], 4, hel)
        elif k in ("n_", "m_") and n not in ("m_macka", "m_bag_ost", "m_bag_rak", "m_korv", "m_brat", "m_brod", "m_dammsug", "m_tunn") or n == "i_puck":
            hj = {"n": .022, "i": .018}.get(n[0], {"m_boll": .055, "m_muffin": .055, "m_sallad": .05}.get(n, .035))
            f = lambda l: skiva(i, w, h, hj, (14, 8, 6)[l], n[0] == "m" and n != "m_sallad")
        elif n in ("mellan", "latt", "juice"):
            f = lambda l: lada(i, w, h, .07, l, .05)
        elif k == "c_":
            f = lambda l: lada(i, w, h, .022, l)
        elif n in ("m_macka",):
            f = lambda l: lada(i, w, h, .06, l)
        elif n in ("m_korv", "m_brat", "m_brod", "m_bag_ost", "m_bag_rak", "m_dammsug", "m_tunn"):
            f = lambda l: kudde(i, w, h, h * .8, ((6, 4), (3, 2), None)[l], 2.5, hel)
        elif k == "s_":
            f = lambda l: strut(i, w, h, (7, 4, 0)[l])
        else:                                                                 # tidningar, kort på krok, lotter
            f = lambda l: lada(i, w, h, d or .006, l if l else 0, hel=hel)
        for l in s.lods:
            p, fa, uv = f(l)
            s.lagg((x, y, z), p, fa, uv, mat, (l,), pitch, yaw, roll)

    def lapp(s, x, y, z, n, mat="Varor"):
        s.bild(x, y, z, .052, .030, f"p{n}", mat, lods=(0, 1))

    def rad(s, x0, x1, y, z, ids, mat="Varor", rader=1, dz=.07, lucka=.06, glapp=.006, hog=1, lappar=None, vrid=5, pitch=0, hel=False, hojd=None, ly=None):
        """Fyller ett hyllplan: varje sort får lika många ansikten bredvid varandra, luckor och små vridningar, prislapp per sort på framkanten."""
        R, br = s.R, x1 - x0
        W = [V[n]["m"][0] + glapp for n in ids]
        per = max(1, int(br / sum(W)))
        rest = br - per * sum(W)
        ant = [per] * len(ids)
        for k in range(len(ids)):
            if W[k] <= rest:
                ant[k] += 1
                rest -= W[k]
        g = rest / sum(ant)
        x = x0
        for k, n in enumerate(ids):
            w0 = ant[k] * (W[k] + g)
            for j in range(ant[k]):
                xm = x + (j + .5) * (W[k] + g)
                slut = R.random() < lucka
                for r in range(rader):
                    if r == 0 and slut or r == rader - 1 and rader > 1 and R.random() < .15:
                        continue                                              # någon har tagit den främsta
                    ho = hog if r else max(1, hog - (R.random() < .35) - (R.random() < .1))
                    lager, s.bak = s.lods, int(r > 0)
                    if r > 0:
                        s.lods = tuple(l for l in lager if l < 2)             # bakre raden behövs inte på håll
                    for q in range(ho):
                        s.vara(n, xm + R.uniform(-.003, .003), y + q * (hojd or V[n]["m"][1]), z - r * dz + R.uniform(-.006, .004), R.uniform(-vrid, vrid), pitch, mat, hel and r == 0)
                    s.lods, s.bak = lager, 0
            if lappar is not None:
                s.lapp(x + w0 / 2, ly if ly is not None else y - .018, lappar, s.pris(n))
            x += w0

    def pris(s, n):
        for k, p in (("ch_", 6), ("g_", 5), ("k_", 0), ("x_", 3), ("o_1", 13), ("o_5", 13), ("o_", 12), ("spolar", 11), ("sp_", 11), ("glykol", 12), ("c_", 9), ("n_", 8), ("m_", 7), ("varg", 3), ("blixt", 3), ("alg", 3),
                     ("norr", 2), ("tall", 2), ("mellan", 1), ("latt", 1), ("juice", 5), ("grill", 9), ("brik", 11), ("ved", 11), ("tandv", 8), ("lampa", 12), ("batteri", 10), ("doft", 7), ("skrapa", 8), ("cola", 14), ("solfall", 14)):
            if n.startswith(k):
                return p
        return (2, 3, 5)[sum(map(ord, n)) % 3]

    # ---- hyllplan
    def plan(s, x0, x1, y, z0, z1, mat="Hylla", rail=.035, tj=.018):
        s.box(x0, x1, y - tj, y, z0, z1, mat, utan="-z")
        if rail:
            s.box(x0, x1, y - rail, y + .004, z1, z1 + .008, mat, lods=(0, 1), utan="-z")

    def rubrik(s, x, y, z, w, h, n, mat="VarorLjus"):
        a = V["h_" + n]["uv"]
        t = min(w, h * 8)
        s.bild(x, y, z, t, h, "", mat, uv=a)
        if w > t + .01:                                                       # samma färg ut till kanterna
            e = (a[2] - a[0]) * .006
            for sg, u in ((-1, (a[0], a[1], a[0] + e, a[3])), (1, (a[2] - e, a[1], a[2], a[3]))):
                s.bild(x + sg * (t / 2 + (w - t) / 4), y, z, (w - t) / 2, h, "", mat, uv=u)

    def bygg(s):
        for o in list(bpy.context.scene.objects):
            bpy.data.objects.remove(o)
        s.isar()
        tri = []
        for l in range(3):
            v, f, u, no, mi, namn = [], [], [], [], [], sorted(s.g[l])
            for k, m in enumerate(namn):
                p, q, t, nn = s.g[l][m]
                no += [(-a, c, b) for a, b, c in nn]
                n = len(v)
                v += [(-x, z, y) for x, y, z in p]                           # höger för betraktaren = -X i motorn
                u += t
                f += [tuple(n + i for i in e) for e in q]
                mi += [k] * len(q)
            me = bpy.data.meshes.new(f"{s.namn}_LOD{l}")
            me.from_pydata(v, [], f)
            for m in namn:
                me.materials.append(bpy.data.materials.get(MAT[m]) or bpy.data.materials.new(MAT[m]))
            me.polygons.foreach_set("material_index", mi)
            me.polygons.foreach_set("use_smooth", [True] * len(f))
            ul = me.uv_layers.new(name="UVMap")
            ul.data.foreach_set("uv", [c for lo in me.loops for c in u[lo.vertex_index]])
            me.set_sharp_from_angle(angle=math.radians((50, 68, 20)[l]))
            me.update()
            assert not me.validate(verbose=False), (s.namn, l)
            if any(any(e) for e in no):
                me.normals_split_custom_set([no[lo.vertex_index] for lo in me.loops])        # nollor = Blenders egna normaler
            ob = bpy.data.objects.new(me.name, me)
            bpy.context.scene.collection.objects.link(ob)
            tri.append(sum(len(p.vertices) - 2 for p in me.polygons))
        for nm, us in ((f"UTM_{s.namn}", "BuildingFireView"),):
            v, f, mi = [], [], []
            namn = sorted({c[6] for c in s.col})
            for x0, y0, z0, x1, y1, z1, g in s.col:
                n = len(v)
                v += [(-x, z, y) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
                f += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
                mi += [namn.index(g)] * 6
            me = bpy.data.meshes.new(nm)
            me.from_pydata(v, [], f)
            for g in namn:
                me.materials.append(bpy.data.materials.get(g) or bpy.data.materials.new(g))
            me.polygons.foreach_set("material_index", mi)
            me.uv_layers.new(name="UVMap")
            ob = bpy.data.objects.new(nm, me)
            bpy.context.scene.collection.objects.link(ob)
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
            ob["usage"] = us
        for o in bpy.context.scene.objects:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/SO_Bensin_I_{s.namn}.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True,
                                 add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        P = [s_ for k in s.g[0].values() for s_ in k[0]]
        mm = [round(f_(p[i] for p in P), 3) for f_ in (min, max) for i in range(3)]
        x, z, yaw, w, d, h = (plats.INNE | plats.UTE | plats.PYNT)[s.namn]
        zb = (-d / 2, d / 2) if s.namn in plats.MITT else (0, d)
        ok = mm[0] >= -w / 2 - .011 and mm[3] <= w / 2 + .011 and mm[2] >= zb[0] - .011 and mm[5] <= zb[1] + .011 and mm[1] >= -.001
        print(f"INREDNING {s.namn}: tri {tri}, material {len(s.g[0])}, mått {mm} {'OK' if ok else 'FEL: utanför ytan i plats.py'}")


# ------------------------------------------------------------------ former: (punkter, ytor, uv), mitt i botten, framsida +z
def ruta(i, w, h, z=0.):
    return [(-w / 2, 0, z), (w / 2, 0, z), (w / 2, h, z), (-w / 2, h, z)], [(0, 1, 2, 3)], [U(i, 0, 0), U(i, 1, 0), U(i, 1, 1), U(i, 0, 1)]


def svarv(i, w, h, seg, hel):
    pr = [list(p) for p in i["prof"]]
    if seg <= 3:                                                              # färre ringar på håll, men samma siluett: minsta triangeln bort först
        pr[0][1] = max(p[1] for p in pr if p[0] < .06)
        while len(pr) > (7 if seg else 6):
            a = [abs((pr[k][0] - pr[k - 1][0]) * h * (pr[k + 1][1] - pr[k - 1][1]) - (pr[k + 1][0] - pr[k - 1][0]) * h * (pr[k][1] - pr[k - 1][1])) for k in range(1, len(pr) - 1)]
            pr.pop(1 + a.index(min(a)))
    if seg == 0:
        a = [(r * w, t * h, 0) for t, r in pr] + [(-r * w, t * h, 0) for t, r in reversed(pr)]
        return a, [tuple(range(len(a)))], [U(i, .5 + p[0] / w, p[1] / h) for p in a]
    n = seg
    P, F, T = [], [], []
    for t, r in pr:
        for k in range(n + 1):
            a = -math.pi / 2 + math.pi * k / seg
            P.append((r * w * S(a), t * h, r * w * C(a)))
            T.append(U(i, .5 + r * S(a) * .985, t))
    m = n + 1
    for j in range(len(pr) - 1):
        for k in range(n):
            a, b = j * m + k, j * m + k + 1
            F.append((a, b, b + m, a + m))
    if hel:                                                                    # baksidan: kantens färg fortsätter runt, utan spegelvänd text
        c = len(P)
        for t, r in pr:
            for k in range(m):
                a = math.pi / 2 + math.pi * k / seg
                P.append((r * w * S(a), t * h, r * w * C(a)))
                T.append(U(i, .5 + r * (.86 + .125 * abs(S(a))) * (1 if k * 2 <= seg else -1), t))
        F += [tuple(c + e for e in f) for f in F[:]]
    c = len(P)                                                                 # locket: hela varvet, även på varor utan baksida
    t, r = pr[-1]
    for k in range(2 * seg):
        a = -math.pi / 2 + math.pi * k / seg
        P.append((r * w * S(a), t * h, r * w * C(a)))
        T.append(U(i, .5 + r * .8 * S(a), .985))
    F.append(tuple(range(c, c + 2 * seg)))
    return P, F, T


def strut(i, w, h, seg):
    if not seg:
        return ruta(i, w, h)
    return svarv({**i, "prof": [[0, .02], [.93, .47], [1, .5]]}, w, h, seg, False)


def kudde(i, w, h, d, nät, p, hel=False):
    if nät is None:
        a, f, u = ruta(i, w, h, d * .4)
        return (a + a, f + [(7, 6, 5, 4)], u + [u[1], u[0], u[3], u[2]]) if hel else (a, f, u)
    a, b = nät
    P, F, T = [], [], []
    for j in range(b + 1):
        for k in range(a + 1):
            x, y = 2 * k / a - 1, 2 * j / b - 1
            z = d / 2 * (1 - abs(x) ** p) * (1 - abs(y) ** (p + .6)) + .002
            kn = 1 - .035 * (1 - abs(y) ** 3) * abs(x)                           # påsen smalnar när den fylls
            P.append((x * w / 2 * kn, (y + 1) / 2 * h, z))
            T.append(U(i, (x + 1) / 2 * .98 + .01, (y + 1) / 2 * .99 + .005))
    m = a + 1
    F = [(j * m + k, j * m + k + 1, (j + 1) * m + k + 1, (j + 1) * m + k) for j in range(b) for k in range(a)]
    n = len(P)                                                                 # baksidan: plattare, samma tryck men rättvänt sett bakifrån
    if a > 2 or hel:
        P += [(q[0], q[1], -q[2] * .8) for q in P]
        T += [T[j * m + a - k] for j in range(b + 1) for k in range(m)]
        F += [tuple(n + e for e in reversed(f)) for f in F]
    return P, F, T


def skiva(i, w, h, d, seg, kupol):
    P, T = [], []
    ring = ((1, 0), (.96, .55), (.72, .9)) if kupol and seg > 8 else ((1, 0), (.95, .8)) if kupol else ((1, 0), (1, 1))
    for r, t in ring:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            P.append((r * w / 2 * C(a), h / 2 + r * h / 2 * S(a), t * d))
            q = min(r, .97) if kupol else (.985 if t else .93)
            T.append(U(i, .5 + q / 2 * C(a), .5 + q / 2 * S(a)))
    F = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(len(ring) - 1) for k in range(seg)]
    n = len(P)
    P += [(p[0], p[1], p[2] if not kupol else d) for p in P[-seg:]] if not kupol else [(0, h / 2, d)]
    if kupol:
        T.append(U(i, .5, .5))
        F += [(n - seg + k, n - seg + (k + 1) % seg, n) for k in range(seg)]
    else:
        T += [U(i, .5 + .49 * C(2 * math.pi * k / seg), .5 + .49 * S(2 * math.pi * k / seg)) for k in range(seg)]
        F.append(tuple(range(n, n + seg)))
    return P, F, T


def lada(i, w, h, d, l, nock=0., hel=False):
    if l == 2:
        a, f, u = ruta(i, w, h, d)
        return (a + a, f + [(7, 6, 5, 4)], u + [u[1], u[0], u[3], u[2]]) if hel else (a, f, u)
    P, F, T = [], [], []
    e = .03

    def y4(q, uv):
        n = len(P)
        P.extend(q)
        T.extend(U(i, *t) for t in uv)
        F.append((n, n + 1, n + 2, n + 3))
    a, hk = w / 2, h - nock
    v = hk / h
    y4([(-a, 0, d), (a, 0, d), (a, hk, d), (-a, hk, d)], [(0, 0), (1, 0), (1, v), (0, v)])
    y4([(a, 0, d), (a, 0, 0), (a, hk, 0), (a, hk, d)], [(1 - e, .0), (1, 0), (1, v), (1 - e, v)])
    y4([(-a, 0, 0), (-a, 0, d), (-a, hk, d), (-a, hk, 0)], [(0, 0), (e, 0), (e, v), (0, v)])
    if hel:                                                                    # baksidan, rättvänt tryck
        y4([(a, 0, 0), (-a, 0, 0), (-a, hk, 0), (a, hk, 0)], [(0, 0), (1, 0), (1, v), (0, v)])
    if nock:                                                                   # mjölkpaketets lutande topp
        y4([(-a, hk, d), (a, hk, d), (a, h, d / 2), (-a, h, d / 2)], [(0, v), (1, v), (1, 1), (0, 1)])
    else:
        y4([(-a, h, d), (a, h, d), (a, h, 0), (-a, h, 0)], [(0, .985), (1, .985), (1, 1), (0, 1)])
    return P, F, T


# dunkar med rund kork: korkens bredd (x0, x1), höjden där den börjar, och hur djupet avtar uppåt [(höjd, andel av djupet)]
DUNK = {"spolar": ((.062, .258), .916, [(.757, 1), (.846, .36), (1, .30)]),
        **dict.fromkeys(("o_10w40", "o_5w30"), ((.045, .245), .903, [(.66, 1), (1, .46)])),
        **dict.fromkeys(("o_2takt", "o_15w40"), ((.062, .440), .892, [(.60, 1), (1, .62)]))}


def dunk(i, w, h, d, l, namn):
    """Dunk där skuldran smalnar mot handtaget, korken är rund och baksidan finns."""
    (c0, c1), yc, djup = DUNK[namn]
    K = [([(x * w - w / 2, y * h) for x, y in c["p"] if c["hal"] or not (x < c1 + .02 and y > yc + .003)], c["hal"]) for c in i["kont"]]
    if l:
        K = [(glesa(p, 5 if hal else 14), hal) for p, hal in K if not hal or w > .15]
    P, F, T = [], [], []
    uv = lambda x, y: U(i, x / w + .5, y / h)
    G = [(0, 1), *djup]
    Y = [y * h for y, _ in djup[:-1]]

    def dj(y):                                                                 # halva djupet på höjden y
        for (a, p), (b, q) in zip(G, G[1:]):
            if y <= b * h + 1e-9:
                return d / 2 * (p + (q - p) * (y / h - a) / (b - a))
        return d / 2 * G[-1][1]

    def dela(p):                                                               # nya hörn där djupet bryter
        ut = []
        for a, b in zip(p, p[1:] + p[:1]):
            ut.append(a)
            for y in sorted((y for y in Y if min(a[1], b[1]) + 1e-6 < y < max(a[1], b[1]) - 1e-6), reverse=a[1] > b[1]):
                ut.append((a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y))
        return ut

    def band(p, lo, hi):                                                       # delen av konturen mellan två höjder
        for y, s in ((lo, 1), (hi, -1)):
            q = []
            for a, b in zip(p, p[1:] + p[:1]):
                da, db = s * (a[1] - y), s * (b[1] - y)
                if da >= -1e-7:
                    q.append(a)
                if da * db < 0 and min(abs(da), abs(db)) > 1e-7:
                    q.append((a[0] + (b[0] - a[0]) * da / (da - db), y))
            p = q
        return p
    f = .009 if l == 0 else 0
    fram = []
    for p, hal in K:
        o = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
        p = dela(p[::-1] if (o < 0) != hal else p)
        n, inn = len(p), []
        for k in range(n):
            (ax, ay), (bx, by), (cx, cy) = p[k - 1], p[k], p[(k + 1) % n]
            d1, d2 = math.hypot(bx - ax, by - ay) or 1, math.hypot(cx - bx, cy - by) or 1
            nx, ny = -(by - ay) / d1 - (cy - by) / d2, (bx - ax) / d1 + (cx - bx) / d2
            q = max(.6, (nx * nx + ny * ny) / 2) or 1
            g = f * (.45 if hal else 1)
            inn.append((bx + nx / q * g, by if any(abs(by - y) < 1e-6 for y in Y) else by + ny / q * g))
        s0 = len(P)
        lager = [(inn, -1, 0), (p, -1, f), (p, 1, f), (inn, 1, 0)] if f else [(p, -1, 0), (p, 1, 0)]
        for q, sg, inne in lager:
            for (x, y), (_, y0) in zip(q, p):
                P.append((x, y, d / 2 + sg * (dj(y) - inne)))
                T.append(uv(x, y))
        for j in range(len(lager) - 1):
            for k in range(n):
                a, b = s0 + j * n + k, s0 + j * n + (k + 1) % n
                F.append((a, b, b + n, a + n))
        fram.append((inn if f else p, hal))
    G2 = [0, *Y, h]
    for lo, hi in zip(G2, G2[1:]):
        pl = [q if not hal else q for q, hal in ((band(p, lo, hi) if not hal else p, hal) for p, hal in fram if not hal or lo < p[0][1] < hi) if len(q) > 2]
        for sg in (1, -1):
            n = len(P)
            for q in pl:
                for x, y in q:
                    P.append((x, y, d / 2 + sg * dj(y)))
                    T.append(uv(x, y) if sg > 0 else uv(-x if lo == 0 else x, y))                       # baksidan: samma etikett, rättvänd
            for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in q] for q in pl]):
                a, b, c = (P[n + k] for k in t)
                o = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
                if abs(o) > 1e-9:
                    F.append(tuple(n + k for k in (t if (o > 0) == (sg > 0) else t[::-1])))
    seg, xm, r = (14, 7)[l], ((c0 + c1) / 2 - .5) * w, (c1 - c0) / 2 * w      # korken
    ring = [(yc * h - .012, 1.10), (yc * h - .001, 1.10), (yc * h, 1.0), (h - .004, 1.0), (h - .0005, .90)][0 if l == 0 else 2:]
    s0 = len(P)
    for y, q in ring:
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            P.append((xm + r * q * S(a), y, d / 2 + r * q * C(a)))
            T.append(uv(xm + r * .92 * S(a), max(y, (yc + .012) * h) if q <= 1 else (yc - .008) * h))
    for j in range(len(ring) - 1):
        F += [(s0 + j * (seg + 1) + k, s0 + j * (seg + 1) + k + 1, s0 + (j + 1) * (seg + 1) + k + 1, s0 + (j + 1) * (seg + 1) + k) for k in range(seg)]
    n = len(P)
    for k in range(seg):
        P.append(P[s0 + (len(ring) - 1) * (seg + 1) + k])
        T.append(uv(xm + r * .5 * S(2 * math.pi * k / seg), .975 * h))
    F.append(tuple(range(n, n + seg)))
    return P, F, T


def glesa(p, n):
    p = list(p)
    while len(p) > n:
        p.pop(min(range(len(p)), key=lambda k: abs((p[k][0] - p[k - 1][0]) * (p[(k + 1) % len(p)][1] - p[k - 1][1]) - (p[(k + 1) % len(p)][0] - p[k - 1][0]) * (p[k][1] - p[k - 1][1]))))
    return p


def kanna(i, w, h, d, l, namn="", hel=False):
    """Sak med riktig kontur och handtagshål: framsida, fasad kant och sidor."""
    if namn in DUNK and l < 2:
        return dunk(i, w, h, d, l, namn)
    K = [([(x * w - w / 2, y * h) for x, y in c["p"]], c["hal"]) for c in i["kont"]]
    if l:                                                                     # färre hörn på håll
        K = [(glesa(p, (0, 14, 8)[l] if not hal else 5), hal) for p, hal in K if not hal or l == 1 and w > .15]
    f = min(.18 * d, .012) if l == 0 and d > .02 else 0
    P, F, T = [], [], []
    uv = lambda x, y: U(i, x / w + .5, y / h)

    def area(p):
        return sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p))) / 2
    fram = []
    for p, hal in K:
        if (area(p) < 0) != hal:                                               # ytterkontur moturs, hål medurs: insidan alltid till vänster
            p = p[::-1]
        n = len(p)
        inn = []
        for k in range(n):
            (ax, ay), (bx, by), (cx, cy) = p[k - 1], p[k], p[(k + 1) % n]
            d1, d2 = math.hypot(bx - ax, by - ay) or 1, math.hypot(cx - bx, cy - by) or 1
            nx, ny = -(by - ay) / d1 - (cy - by) / d2, (bx - ax) / d1 + (cx - bx) / d2
            q = max(.6, (nx * nx + ny * ny) / 2) or 1
            inn.append((bx + nx / q * f, by + ny / q * f))
        s0 = len(P)
        for lager, z in ((p, 0), (p, d - f), (inn, d)) if f else ((p, 0), (p, d)):
            for x, y in lager:
                P.append((x, y, z))
                T.append(uv(x, y))
        for j in range(2 if f else 1):
            for k in range(n):
                a, b = s0 + j * n + k, s0 + j * n + (k + 1) % n
                F.append((a, b, b + n, a + n))
        fram.append((inn if f else p, None))
    if l == 2:
        P, T, F = [], [], []
    n = len(P)
    pl = [[Vector((x, y, 0)) for x, y in q[0]] for q in fram]
    for q in pl:
        for v in q:
            P.append((v.x, v.y, d))
            T.append(uv(v.x, v.y))
    for t in tessellate_polygon(pl):
        a, b, c = (P[n + k] for k in t)
        o = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(o) > 1e-9:
            F.append(tuple(n + k for k in (t if o > 0 else t[::-1])))
    if hel:                                                                    # baksidan: trycket rättvänt, konturen är ungefär liksidig
        m = len(P)
        P += [(x, y, 0) for x, y, _ in P[n:m]]
        T += [uv(-x, y) for x, y, _ in P[n:m]]
        F += [tuple(m + k - n for k in reversed(f)) for f in F if min(f) >= n]
    return P, F, T


def glas(m, x0, x1, y0, y1, z):
    m.bild((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, "", "Glas", uv=(0, 0, 1, 1))


def ror(m, x0, x1, y, z, r, mat, seg=8, lods=(0, 1), uv=None, bul=0):
    """Liggande cylinder längs lx."""
    P, F, T = [], [], []
    st = [(x0, r * (1 - bul)), (x0 + (x1 - x0) * .12, r), (x1 - (x1 - x0) * .12, r), (x1, r * (1 - bul))] if bul else [(x0, r), (x1, r)]
    for x, q in st:
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            P.append((x, y + q * C(a), z + q * S(a)))
            t = (x - x0) / (x1 - x0)
            T.append(U(uv, .03 + .94 * t, .5 + .46 * C(a)) if uv else (t * (x1 - x0) / TILE, k / seg / 4))
    c = seg + 1
    F = [(j * c + k + 1, j * c + k, (j + 1) * c + k, (j + 1) * c + k + 1) for j in range(len(st) - 1) for k in range(seg)]
    F += [tuple(reversed(range(seg)))[::-1], tuple((len(st) - 1) * c + k for k in reversed(range(seg)))]
    for l in lods:
        m.add(mat, P, F, T, l)


# ================================================================== MÖBLERNA
def kyl():
    m = Mobel("Kyl", 1)
    W, D, H = 4.8, .72, 2.2
    a = W / 2
    vit = {"*": "VitInne"}
    m.box(-a, a, 0, .10, 0, D - .05, "Mork", utan="-z -y")
    m.box(-a, a, .10, .20, 0, D, "Metall", utan="-z")
    m.box(-a, a, 2.0, H, 0, D, {"*": "VitInne", "-y": "VarorKyl"}, utan="-z")
    for sg in (-1, 1):
        x0, x1 = sorted((sg * a, sg * (a - .04)))
        m.box(x0, x1, .20, 2.0, 0, D, {"*": "VitInne", "+x" if sg < 0 else "-x": "VarorKyl"}, utan="-z")
    m.box(-a + .04, a - .04, .20, 2.0, .03, .05, "VarorKyl", utan="-z -x +x -y +y")
    dw = (W - .02) / 5
    X = [-a + .01 + dw * k for k in range(6)]
    Y = [.215, .505, .795, 1.055, 1.335, 1.625]
    inn = [
        [["cola", "lattcola"], ["cola", "solfall"], ["varg", "blixt", "alg"], ["solfall", "citron"], ["must", "cola"], ["cola", "lattcola"]],
        [["troll", "hallon"], ["paron", "iste"], ["blixt", "varg"], ["hallon", "troll", "citron"], ["iste", "paron"], ["solfall", "hallon"]],
        [["vatten", "vattenc"], ["vattenc", "vatten"], ["alg", "varg", "blixt"], ["spurt", "vatten"], ["vatten", "spurt"], ["vattenc", "vatten", "spurt"]],
        [["mellan", "latt"], ["juice", "mellan"], ["tallar", "norrsken"], ["norrsken", "tallar"], ["fil", "yoghurt", "kalle"], ["kalle", "yoghurt", "kalle"]],
        [["cola", "lattcola", "vatten"], ["vatten", "cola"], ["m_bag_ost", "m_bag_rak"], ["m_sallad", "m_sallad"], ["m_macka", "m_macka"], ["m_macka", "m_bag_ost"]],
    ]
    for k in range(5):
        x0, x1 = X[k] + .035, X[k + 1] - .035
        for y, ids in zip(Y, inn[k]):
            m.plan(X[k] + .01, X[k + 1] - .01, y, .05, .60, "Hylla", rail=.032)
            if y > .3:                                                        # lysrör under planet ovanför
                pass
            if ids[0].startswith("m_bag"):
                m.rad(x0, x1, y, .47, ids, "VarorKyl", 2, .16, hog=2, hojd=.075, lappar=.612, vrid=4)
            elif ids[0] == "m_sallad":
                m.rad(x0, x1, y + .005, .46, ids, "VarorKyl", 2, .16, hog=1, lappar=.612, pitch=28, vrid=4)
            elif ids[0] == "m_macka":
                m.rad(x0, x1, y, .50, ids[:1], "VarorKyl", 3, .10, lappar=.612, vrid=4) if ids[1] == "m_macka" else m.rad(x0, x1, y, .50, ["m_macka"], "VarorKyl", 3, .10, lappar=.612, lucka=.2)
            else:
                paket = ids[0] in ("mellan", "juice")
                burk = ids[0] in ("varg", "blixt", "alg", "norrsken", "tallar")
                m.rad(x0, x1, y, .50 if paket else .54, ids, "VarorKyl", 3 if burk else 2, .06 if burk else .085, lucka=.05, lappar=.612, hel=y < 1.2, vrid=12)
    # dörrarna: svart ram, glas, handtag
    for k in range(5):
        x0, x1, y0, y1, z0, z1, r = X[k] + .003, X[k + 1] - .003, .205, 1.995, D - .04, D, .032
        m.box(x0, x1, y0, y0 + r, z0, z1, "Mork")
        m.box(x0, x1, y1 - r, y1, z0, z1, "Mork")
        m.box(x0, x0 + r, y0 + r, y1 - r, z0, z1, "Mork", utan="-y +y")
        m.box(x1 - r, x1, y0 + r, y1 - r, z0, z1, "Mork", utan="-y +y")
        glas(m, x0 + r, x1 - r, y0 + r, y1 - r, z1 - .012)
        hx = x1 - .022
        m.box(hx - .009, hx + .009, .85, 1.35, z1 + .035, z1 + .05, "Alu", lods=(0, 1))
        for y in (.90, 1.30):
            m.box(hx - .006, hx + .006, y - .01, y + .01, z1, z1 + .036, "Alu", lods=(0,), utan="-z +z")
        m.rubrik((x0 + x1) / 2, 2.10, D + .004, x1 - x0 - .01, .115, ("dryck", "dryck", "energi", "mejeri", "macka")[k])
    for y in (.13, .16):                                                      # galler i sockeln
        m.box(-a + .1, a - .1, y, y + .008, D, D + .004, "Mork", lods=(0,), utan="-z")
    m.kol(-a, a, 0, H, 0, D)
    m.bygg()


def gondolsida(m, x0, x1, hyllor, z0=.02, djup=(.39, .35, .33, .31), Y=(.14, .52, .86, 1.20)):
    for y, d, v in zip(Y, djup, hyllor):
        m.plan(x0, x1, y, z0, z0 + d - .012, "Hylla")
        kw = dict(v[1]) if isinstance(v, tuple) else {}
        ids = v[0] if isinstance(v, tuple) else v
        mm = kw.pop("m", 0)
        L = d - .012 + z0
        kw.setdefault("rader", 2)
        m.rad(x0 + .015, x1 - .015, y, L - .02 - kw.pop("in_", .05), ids, lappar=L + .009, **kw)


def krokar(m, x0, x1, y1, z, ids, rader=2, dy=.235):
    """Påsar på krok: tre påsar bakom varandra på varje krok."""
    R = m.R
    k = 0
    for r in range(rader):
        w = max(V[n]["m"][0] for n in ids) + .012
        n = int((x1 - x0) / w)
        g = (x1 - x0) / n
        for j in range(n):
            i = ids[k % len(ids)]
            k += 1
            x, y = x0 + (j + .5) * g, y1 - r * dy
            h = V[i]["m"][1]
            m.box(x - .003, x + .003, y - .012, y - .006, z, z + .20, "Metall", lods=(0,))
            m.bild(x, y - .004, z + .202, .046, .027, f"p{m.pris(i)}", lods=(0, 1))
            for q in range(R.choice((2, 3, 3, 4)) if R.random() > .06 else 0):
                lager, m.lods = m.lods, (0, 1, 2) if q == 0 else (0,)
                m.vara(i, x + R.uniform(-.004, .004), y - h, z + .165 - q * .042, R.uniform(-4, 4))
                m.lods = lager


def gondol(namn, fro, fram, bak, gavlar, rub, los=False):
    m = Mobel(namn, fro)
    L, H = 3.4, 1.56
    a, e = L / 2, L / 2 - .30                   # gavlarna tar 30 cm var
    m.box(-a, a, 0, .12, -.42, .42, "Mork", utan="-y")
    m.box(-e, e, .12, H, -.02, .02, "Hylla", utan="-y")
    for x in (-e - .02, -.02, e - .02):
        m.box(x, x + .04, .12, H, -.03, .03, "Metall", lods=(0, 1), utan="-y")
    for sida, (yaw, hyllor, ru) in enumerate(((0, fram, rub[0]), (180, bak, rub[1]))):
        m.t = (0, 0, yaw)
        if los and sida == 0:
            losgodis(m, -.90 + -.50, .60)
            m.box(.62, .635, .12, H, .02, .40, "Hylla")
            krokar(m, .65, e, H - .06, .02, hyllor, 5, .245)
            m.plan(.64, e, .14, .02, .40, "Hylla")
            m.rad(.66, e - .01, .14, .33, ["x_marie", "x_havre", "x_choklad"], rader=2, dz=.06, lucka=0, hog=3, hojd=.05, lappar=.409)
        else:
            gondolsida(m, -e + .005, e - .005, hyllor)
        m.box(-e, e, H, H + .13, .0, .02, "Teal", utan="-z -y")
        for sg in (-1, 1) if not los or sida else (0,):
            if los and not sida:
                break
            m.rubrik(sg * e / 2, H + .07, .024, 1.1, .11, ru, "Varor")
        if los and not sida:
            m.rubrik(-.40, H + .07, .024, 1.1, .11, "losgodis", "Varor")
            m.rubrik(1.0, H + .07, .024, .72, .09, "godis", "Varor")
    for sg, ids in zip((-1, 1), gavlar):
        m.t = (sg * e, 0, 90 * sg)
        m.box(-.42, .42, .12, H + .13, 0, .02, "Bok", utan="-y")
        if isinstance(ids[0], list):
            for y, d, v in zip((.14, .50, .86, 1.20), (.275, .26, .25, .24), ids):
                m.plan(-.41, .41, y, .02, d, "Hylla")
                m.rad(-.40, .40, y, d - (.05 if v[0][:2] != "ch" else .055), v, rader=2 if v[0][:2] == "ch" else 1, dz=.075, lappar=d + .009, **({"hog": 3, "hojd": .034} if v[0][:2] == "k_" else {"hog": 3, "hojd": .055} if v[0][:2] == "x_" else {}))
        else:
            m.plan(-.41, .41, .14, .02, .275, "Hylla")
            m.rad(-.40, .40, .14, .21, ["ch_not", "ch_jord", "ch_pinnar"], rader=2, lappar=.284)
            krokar(m, -.40, .40, H - .04, .02, ids, 4)
        m.rubrik(0, H + .07, .024, .82, .09, "godis" if sg < 0 else rub[2], "Varor")
    m.t = (0, 0, 0)
    m.kol(-a, a, 0, H + .13, -.40, .40)
    m.bygg()


def losgodis(m, x0, x1):
    """Lösgodis i sneda lådor: tre våningar, fem i bredd, plasthyllor, skopor och påsar."""
    n, g = 5, (x1 - x0) / 5
    N = ["hallon", "groda", "banan", "fisk", "cola", "bil", "toffee", "svamp", "persika", "knapp", "skalle", "mint", "banan", "fisk", "bil"]
    m.box(x0, x1, .12, .30, .02, .40, "Bok", utan="-y -z")
    m.bild((x0 + x1) / 2, .21, .404, .8, .1, "h_losgodis")
    for r, (y, z0, z1) in enumerate(((.30, .02, .40), (.70, .02, .36), (1.10, .02, .32))):
        for k in range(n):
            a, b = x0 + g * k, x0 + g * (k + 1)
            t = .006
            m.box(a + .002, a + .002 + t, y, y + .30, z0, z1, "Hylla", lods=(0, 1), utan="-z")
            m.box(b - .002 - t, b - .002, y, y + .30, z0, z1, "Hylla", lods=(0, 1), utan="-z")
            m.box(a, b, y, y + .012, z0, z1, "Hylla", utan="-z")
            m.box(a, b, y, y + .022, z1 - .006, z1, "Hylla")                   # klar plastfront: godiset syns hela vägen ner
            m.box(a, b, y + .118, y + .126, z1 - .008, z1 + .002, "Alu", lods=(0, 1))
            godis.lada(m, a + .009, b - .009, y + .108, y + .215, z0 + .01, z1 - .004, "%s" % N[r * n + k], fram=.085)
            m.box((a + b) / 2 - .036, (a + b) / 2 + .036, y + .040, y + .084, z1, z1 + .004, "VitInne", lods=(0, 1))
            m.lapp((a + b) / 2, y + .062, z1 + .0045, 0)
            m.box(a + .008, b - .008, y + .286, y + .296, z0 + .002, z0 + .012, "Alu", lods=(0, 1))      # gångjärnslist; inget glas: spelets glas är grått och skymmer godiset
            if (k + r) % 2 == 0:                                              # skopa: rundad skål med skaft
                xs, zs = (a + b) / 2 + .02, z1 - .13
                P, F_ = [], []
                for q in range(9):
                    e = math.pi * q / 8
                    for z_, ra in ((-.045, .030), (.035, .030)):
                        P.append((xs + ra * C(e), y + .235 - ra * S(e) * .9, zs + z_))
                F_ = [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(8)]
                for G_ in (F_, [f[::-1] for f in F_]):                       # ut- och insida var för sig
                    m.add("Alu", P, G_, [(p[0], p[2]) for p in P], 0)
                m.slang([(xs, y + .222, zs + .033), (xs, y + .235, zs + .07), (xs, y + .238, zs + .13)], .006, "Alu", 8, lods=(0,))
        m.box(x0, x1, y - .015, y, z0, z1, "Hylla", utan="-z")
    for x in (x0 + .20, x1 - .22):                                           # påshållare av plåt på ryggen, med en bunt papperspåsar
        m.box(x - .078, x + .078, 1.405, 1.415, .02, .085, "Alu")
        m.box(x - .078, x + .078, 1.415, 1.440, .079, .085, "Alu", lods=(0, 1))
        for s_ in (-1, 1):
            m.box(x + s_ * .075 - .003, x + s_ * .075 + .003, 1.415, 1.50, .02, .085, "Alu", lods=(0, 1))
        m.box(x - .066, x + .066, 1.415, 1.545, .022, .070, "Kartong")
        m.bild(x, 1.4825, .0705, .124, .125, "u_servett")


def bilvard():
    m = Mobel("Bilvard", 5)
    W, H = 2.3, 1.60
    a = W / 2
    m.box(-a, a, 0, .10, 0, .32, "Mork", utan="-z -y")
    m.box(-a, a, .10, H, 0, .02, "Hylla", utan="-z -y")
    for x in (-a, -.015, a - .03):
        m.box(x, x + .03, .10, H, .02, .32 if x != -.015 else .05, "Metall", utan="-z -y")
    m.box(-a, a, H - .02, H, 0, .33, "Hylla", utan="-z")
    m.box(-a, a, H - .10, H - .02, .30, .33, "Teal", utan="+y")
    m.rubrik(0, H - .06, .334, 1.2, .076, "bilvard", "Varor")
    m.plan(-a + .03, a - .03, .12, .02, .335, "Hylla")
    m.rad(-a + .04, a - .04, .12, .17, ["spolar", "o_10w40", "o_5w30"], rader=1, lappar=.346, vrid=4)
    m.plan(-a + .03, a - .03, .505, .02, .31, "Hylla")
    m.rad(-a + .04, a - .04, .505, .23, ["o_2takt", "o_15w40", "glykol", "schampo", "vax"], rader=2, dz=.10, lappar=.32, vrid=6)
    m.plan(-a + .03, a - .03, .84, .02, .29, "Hylla")
    m.rad(-a + .04, -.02, .84, .21, ["avfett", "insekt"], rader=2, dz=.09, lappar=.30, vrid=6)
    m.rad(.02, a - .04, .84, .24, ["sp_rost", "sp_las", "sp_silikon", "sp_start", "sp_dack"], rader=2, dz=.075, lappar=.30, vrid=25)
    for r, (y, ids) in enumerate(((1.47, ["lampa", "skrapa", "batteri", "doft", "lampa", "batteri"]), (1.29, ["batteri", "doft", "lampa"]))):
        x = -a + .10
        k = 0
        while x < a - .08:
            i = ids[k % len(ids)] if r == 0 or True else ""
            if r == 1 and any(abs(x - q) < .12 for q in getattr(m, "lang", [])):
                x += .125
                continue
            if i == "skrapa":
                m.lang = getattr(m, "lang", []) + [x]
            m.box(x - .003, x + .003, y - .010, y - .005, .02, .15, "Metall", lods=(0,))
            for q in range(2):
                m.vara(i, x, y - V[i]["m"][1], .125 - q * .03 + r * .012, m.R.uniform(-4, 4))
            x += .135
            k += 1
    m.kol(-a, a, 0, H, 0, .32)
    m.bygg()


def tidning():
    m = Mobel("Tidning", 6)
    W, H = 1.1, 1.70
    a = W / 2
    N = ["j_" + x for x in "algjakt korsord husvagn stugliv snickra fiske knep moped honsliv sylt skargard hemmafix hast tradgard".split()]
    m.box(-a, a, 0, .10, 0, .34, "Mork", utan="-z -y")
    m.box(-a, a, .10, H, 0, .02, "Hylla", utan="-z -y")
    for sg in (-1, 1):                                                       # sneda gavlar
        x0, x1 = sorted((sg * a, sg * (a - .02)))
        P = [(.10, .34), (.45, .34), (H, .10), (H, 0), (.10, 0)]
        pts = [(x, y, z) for x in (x0, x1) for y, z in P]
        n = 5
        F = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(k + n, (k + 1) % n + n, (k + 1) % n, k) for k in range(n)]
        F = [f[::-1] for f in F]
        m.add("Metall", pts, F, [(p[2] / TILE, p[1] / TILE) for p in pts])
    k = 0
    for r, (y, z) in enumerate(((.13, .28), (.50, .225), (.87, .165), (1.24, .105))):
        m.box(-a + .02, a - .02, y - .012, y, .02, z + .045, "Hylla", utan="-z")
        m.box(-a + .02, a - .02, y - .012, y + .055, z + .045, z + .052, "Metall")
        x = -a + .125
        while x < a - .10:
            for q in range(3):
                lager, m.lods = m.lods, (0, 1, 2) if q == 0 else (0,)
                m.vara(N[k % 14], x + m.R.uniform(-.004, .004), y + .002, z + .028 - q * .009, m.R.uniform(-1, 1), 12, d=.007)
                m.lods = lager
            x += .2125
            k += 1
    m.box(-a, a, 1.60, H, .02, .10, "Teal", utan="-z -y")
    m.rubrik(0, 1.65, .104, 1.0, .09, "tidning", "Varor")
    m.kol(-a, a, 0, H, 0, .28)
    m.bygg()


def tobak():
    m = Mobel("Tobak", 7)
    a = 1.0
    m.box(-a, a, 0, .08, 0, .40, "Mork", utan="-z -y")
    m.box(-a, a, .08, .82, 0, .43, "Bok", utan="-z -y")
    m.skiva_bank(-a, a, .45, .85, .03)
    for k in range(4):                                                       # luckor under bänken
        x = -a + .5 * k
        m.box(x + .006, x + .494, .10, .81, .43, .442, "Bok", lods=(0, 1), utan="-z")
        m.box(x + .40 if k % 2 == 0 else x + .06, x + .44 if k % 2 == 0 else x + .10, .72, .735, .442, .45, "Metall", lods=(0,), utan="-z")
    m.box(-a, a, 1.05, 2.35, 0, .02, "Hylla", utan="-z")
    for x in (-a, -.01, a - .02):
        m.box(x, x + .02, 1.05, 2.35, .02, .28, "Metall", utan="-z")
    m.box(-a, a, 2.20, 2.35, .02, .28, "Metall", utan="-z")
    m.rubrik(0, 2.275, .284, 1.96, .13, "snus")
    N = ["n_" + x for x in "grans knalle skuta bruket tjarn ladan kapten norrland fjall sotare vinter stan".split()]
    G = ["c_" + x for x in "prarie nord kobolt silver mentola jan hamn ebba riddar torg svarta latta".split()]
    for h, (x0, x1) in enumerate(((-a + .025, -.015), (.015, a - .025))):
        for r, y in enumerate((1.07, 1.17, 1.27, 1.37)):                   # snus: dosor på högkant, skyltade framåt
            m.plan(x0, x1, y, .02, .215, "Hylla", rail=.02, tj=.008)
            ids = [N[(q + r * 3 + h * 6) % 12] for q in range(6)]
            m.rad(x0, x1, y, .185, ids, rader=1, lucka=.07, glapp=.004, vrid=3, pitch=6, lappar=None)
        for r, y in enumerate((1.50, 1.67, 1.84, 2.01)):
            m.plan(x0, x1, y, .02, .225, "Hylla", rail=.03, tj=.010)
            ids = [G[(q + r * 5 + h * 6) % 12] for q in range(6)]
            m.rad(x0, x1, y, .195, ids, rader=2, dz=.026, lucka=.10, glapp=.003, vrid=2, lappar=.235, ly=y - .013)
    # på bänken: kartong med påsar, 18-årsskylt, lite kaffe
    m.lagg((0, .858, .30), *skarm(.43, .21, .012), "VitInne", (0, 1, 2), 12)
    m.platta((0, .858, .30), .42, .20, .005, .0135, V["s_alder"]["uv"], "Varor", 12)
    m.box(-.20, .20, .85, .862, .24, .36, "Mork", lods=(0, 1))
    m.vara("u_mugg", .72, .85, .28, 20, hel=True)
    m.box(-.86, -.60, .85, .99, .10, .34, "Mork")
    for q in range(6):
        m.bild(-.73, .995 + q * .004, .22, .22, .20, "u_servett", pitch=90, yaw=m.R.uniform(-8, 8), lods=(0,) if q < 5 else (0, 1, 2))
    m.kol(-a, a, 0, .85, 0, .45)
    m.kol(-a, a, 1.05, 2.35, 0, .28)
    m.bygg()


def kassa(m, x, t):
    """Kassaplats: pekskärm mot personalen, kunddisplay, kvittoskrivare, handskanner och kortterminal."""
    m.t = (x, .27, 180)
    m.svarva(0, t, 0, [(.105, 0), (.105, .008), (.098, .016), (.03, .024), (.024, .03)], "Gummi", 24)
    m.slang([(0, t + .02, 0), (0, t + .10, -.012), (0, t + .20, -.03)], .018, "Mork", 10)
    m.lut = (0, t + .115, 0, 16, 0)
    m.box(-.178, .178, 0, .285, 0, .030, "Mork", rund=.012)
    m.box(-.09, .09, .05, .22, -.03, .004, "Mork", rund=.014, utan="+z")
    m.bild(0, .143, .0312, .324, .246, "u_skarm", "VarorLjus")
    m.box(-.012, .012, .006, .011, .029, .0312, "Teal", lods=(0,), rund=0)
    m.lut = None
    # knappsats
    m.lut = (0, t + .006, .235, 0, 0)
    m.box(-.115, .115, -.006, .024, -.15, .0, "Mork", rund=.009)
    m.bild(0, .0248, -.076, .175, .135, "u_tangent", pitch=90)
    m.lut = None
    m.t = (0, 0, 0)
    # kunddisplay på stolpe
    m.slang([(x + .10, t, .36), (x + .10, t + .30, .36)], .010, "Krom", 8)
    m.svarva(x + .10, t, .36, [(.035, 0), (.035, .006), (.012, .012)], "Gummi", 16, lods=(0, 1))
    m.lut = (x + .10, t + .295, .355, 14, 0)
    m.box(-.112, .112, 0, .066, -.018, .018, "Mork", rund=.012)
    m.bild(0, .033, .0187, .20, .05, "s_vfd", "VarorLjus")
    m.lut = None
    # kvittoskrivare med remsa
    px, pz = x - .33, .20
    m.box(px - .073, px + .073, t, t + .125, pz - .10, pz + .10, "Mork", rund=.018)
    m.box(px - .045, px + .045, t + .124, t + .128, pz - .035, pz + .02, "Gummi", lods=(0, 1), rund=0)
    a = V["s_kvitto"]["uv"]
    B = [(0, 0), (.045, -.004), (.085, -.016), (.115, -.038), (.128, -.064)]
    for sg in (1, -1):
        P = [(px + sg * e * .035, t + .124 + h, pz - .008 + d + sg * .0004) for h, d in B for e in (-1, 1)]
        m.add("Varor", P, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(4)], [((a[0], a[2])[int(e > 0)], a[1] + (a[3] - a[1]) * (1 - k / 4 * .8)) for k in range(5) for e in (-1, 1)], 0)
    m.bild(px + .045, t + .035, pz + .1005, .012, .006, "ljus", "VarorLjus", lods=(0,), uv=V["ljus"]["uv"])
    # skanner i ställ
    sx, sz = x + .30, .24
    m.svarva(sx, t, sz, [(.048, 0), (.046, .010), (.014, .018)], "Gummi", 18)
    m.slang([(sx, t + .012, sz), (sx, t + .09, sz - .012), (sx, t + .14, sz + .01), (sx, t + .165, sz + .035)], .009, "Krom", 8)
    m.lut = (sx, t + .15, sz + .02, -24, 180)
    m.box(-.034, .034, 0, .044, -.05, .055, "Mork", rund=.016)
    m.box(-.012, .012, -.075, .01, -.03, .0, "Mork", rund=.009)
    m.box(-.024, .024, .010, .034, .054, .057, "Rod", lods=(0,), rund=0)
    m.lut = None
    # kortterminal på arm mot kunden
    cx, cz = x + .30, .555
    m.svarva(cx, t, cz, [(.052, 0), (.050, .010), (.016, .020), (.013, .055)], "Gummi", 18)
    m.lut = (cx, t + .045, cz + .055, 58, -12)
    m.box(-.043, .043, 0, .172, 0, .030, "Mork", rund=.013)
    m.bild(0, .086, .0308, .078, .078 * V["u_kort"]["m"][1] / V["u_kort"]["m"][0], "u_kort")
    m.lut = None
    m.slang([(cx, t + .008, cz - .05), (cx - .05, t + .006, cz - .12), (cx - .03, t + .006, cz - .20), (x + .10, t + .006, .36)], .004, "Gummi", 6, lods=(0,))


def godisburk(m, x, y, z, r, h, innehall, vrid=0):
    """Glasburk med lock, fylld med lösgodis."""
    m.svarva(x, y + .004, z, [(.001, 0), (r * .80, .001), (r * .80, h * .70), (.001, h * .74)], "Varor", 18, bild="l_" + innehall, varv=3)
    godis.burk(m, x, y + .006, z, r * .96, h * .72, innehall)
    m.svarva(x, y, z, [(r * .94, 0), (r, .008), (r, h * .84), (r * .86, h * .93), (r * .80, h * .95)], "Glas", 20, lods=(0, 1))
    m.svarva(x, y + h * .93, z, [(r * .88, 0), (r * .90, .006), (r * .88, .018), (r * .3, .026), (r * .2, .034), (r * .26, .046), (r * .16, .056), (.001, .058)], "Krom", 20)


def disk():
    """Kassadisk: rundade hörn, ribbor av bok, bänkskiva i laminat, nisch med impulsvaror."""
    m = Mobel("Disk", 8)
    a, D, t = 1.85, .69, 1.02
    n0, n1, R = -.62, .62, .30
    m.prisma(rundrekt(-a + .05, a - .05, .06, D - .05, R - .04, R - .04), 0, .10, "Gummi", lock=False)
    for x0, x1, f in ((-a, n0, dict(rfl=R)), (n1, a, dict(rfr=R))):
        o = rundrekt(x0, x1, 0, D, **f)
        m.prisma(o, .09, .96, "Teal", lock=False, botten=True, lods=(0, 1))
        m.prisma(o, .09, .96, "Bok", lock=False, lods=(2,))
        ribbor(m, o, .13, .925, lambda x, z, x0=x0, x1=x1: z < .03 or (n0 - .02 < x < n1 + .02))
    m.box(-a + .002, a - .002, .10, .955, -.004, .02, "Bok", utan="+z", rund=0)                 # personalsidan
    m.box(n0, n1, .09, .96, 0, D - .26, {"*": "Hylla", "-z": "Bok"}, utan="-y -x +x +y")
    m.box(n0, n1, .09, .14, D - .26, D - .005, "Hylla", utan="-z -x +x -y")
    m.box(n0, n1, .90, .96, D - .26, D, {"*": "Hylla", "+z": "Teal"}, utan="-z -x +x +y")
    m.prisma(rundrekt(-a - .05, a + .05, 0, D + .06, R + .05, R + .05), .955, .985, "Bok", lock=False, botten=True)
    m.prisma(rundrekt(-a - .05, a + .05, 0, D + .06, R + .05, R + .05, .02, .02), .985, t, "Laminat", rt=.013)
    ut = [(x + nx * .012, .115, z + nz * .012) for x, z, nx, nz in rundrekt(-a, a, 0, D, R, R)(0) if z > .02]       # sparkrör
    m.slang(ut, .011, "Krom", 8)
    # nisch: kartonger med uppställda kakor
    B = lambda *v: ["k_" + x for x in v]
    for y, z, ids in ((.14, D - .015, B("tuff", "knaster", "smaland", "nott", "krokant", "vidder", "dubbel", "ris")), (.40, D - .045, B("mint", "kokos", "pipa", "bond", "fjall", "jord", "mork", "tuff")),
                      (.64, D - .075, B("knaster", "ris", "vidder", "krokant", "nott", "mint", "bond", "kokos"))):
        if y > .2:
            m.plan(n0, n1, y, D - .26, z, "Hylla")
        br = (n1 - n0 - .02) / 8
        for k, i in enumerate(ids):
            x = n0 + .01 + br * (k + .5)
            for q in range(4 - (m.R.random() < .3) - (m.R.random() < .15)):
                m.vara(i, x, y + .012 + q * .036, z - .055 - q * .012, m.R.uniform(-4, 4))
            m.box(x - br / 2 + .004, x + br / 2 - .004, y, y + .022, z - .025, z - .021, "Kartong", lods=(0, 1))
            m.lapp(x, y + .002 if y < .2 else y - .016, z + .009 if y > .2 else z + .002, m.pris(i))
    # märket som rund skylt på ribborna, anslag i ram
    m.t = (-1.08, D + .024, 0)
    q = GR["logo"]
    for l in (0, 1, 2):
        n = (36, 18, 12)[l]
        P = [(.235 * S(-2 * math.pi * k / n), .55 + .235 * C(2 * math.pi * k / n), 0) for k in range(n)]
        m.add("Grafik", P, [tuple(range(n))], [(q[0] + (q[2] - q[0]) * (.5 + .46 * p[0] / .235), q[1] + (q[3] - q[1]) * (.5 + .46 * (p[1] - .55) / .235)) for p in P], l, [(0, 0, 1)] * n)
    P = [(.25 * S(2 * math.pi * k / 36), .55 + .25 * C(2 * math.pi * k / 36), 0) for k in range(37)]
    m.slang([(x, y, -.002) for x, y, _ in P], .013, "Krom", 8)
    m.t = (0, 0, 0)
    m.box(.86, 1.26, .27, .85, D + .012, D + .024, "Krom", utan="-z", rund=.005)
    m.bild(1.06, .56, D + .0246, .36, .36 * .587 / .38, "s_jobb", "Grafik")
    kassa(m, -.95, t)
    kassa(m, .78, t)
    # skraplotter i trappställ av plexi med skylt
    m.box(-.21, .21, t, t + .016, .42, .66, "Teal", rund=.007)
    for r in range(3):
        for k in range(4):
            m.vara("u_lott", -.147 + k * .098, t + .016 + r * .045, .61 - r * .055, 0, 35, d=.002)
    m.box(-.20, .20, t + .016, t + .235, .425, .433, "Teal", rund=.003)
    m.box(-.19, .19, t + .185, t + .285, .433, .441, "Teal", rund=.003)
    m.bild(0, t + .235, .4418, .36, .09, "s_lotter")
    # växelmatta med märket
    for x in (-.98, .52):
        m.prisma(rundrekt(x - .12, x + .12, .50, .67, .03, .03, .03, .03), t, t + .007, "Gummi", rt=.003)
        m.bild(x, t + .0078, .585, .13, .13, "logo", "Grafik", pitch=90, lods=(0, 1))
    # lösgodisburkar
    for k, (x, z, i) in enumerate(((1.36, .20, "hallon"), (1.53, .24, "skalle"), (1.44, .38, "banan"))):
        godisburk(m, x, t, z, .068, .21 - .02 * (k == 2), i)
    # glaskupa med bullar
    x, z = -1.52, .36
    m.svarva(x, t, z, [(.07, 0), (.06, .012), (.025, .03), (.022, .06), (.15, .072), (.165, .078), (.165, .084), (.001, .085)], "Krom", 28)
    for k in range(6):
        e = 2 * math.pi * k / 5
        r, y = (.092, t + .086) if k < 5 else (0, t + .122)
        i = ("m_bulle", "m_kard")[k % 2]
        m.vara(i, x + r * S(e), y, z + r * C(e) + V[i]["m"][1] / 2, 0, 90)
    m.svarva(x, t + .086, z, [(.150, 0), (.150, .07), (.142, .11), (.115, .150), (.07, .175), (.001, .185)], "Glas", 28, lods=(0, 1))
    m.svarva(x, t + .268, z, [(.006, 0), (.008, .012), (.017, .022), (.012, .036), (.001, .04)], "Krom", 14, lods=(0, 1))
    # tuggummi i trappkartong
    for r in range(3):
        m.box(1.10, 1.32, t, t + .022 + r * .028, .60 - r * .062, .662 - r * .062, "Gul", utan="-y", rund=.003)
        for q in range(5):
            m.vara("t_tutti", 1.125 + q * .043, t + .022 + r * .028, .625 - r * .062, m.R.uniform(-5, 5), 20)
    # doftgranar i skål, pennor i mugg, tidningsbunt
    m.vara("u_mugg", .24, t, .20, 15, hel=True)
    for k, f in enumerate(("Teal", "Rod", "Gummi", "Gul")):
        m.slang([(.24 + .012 * C(k * 1.7), t + .03, .20 + .012 * S(k * 1.7)), (.24 + .034 * C(k * 1.7), t + .165 - .008 * k, .20 + .034 * S(k * 1.7))], .0042, f, 6, lods=(0,))
    for q in range(9):
        m.vara("j_knep", -.40 + m.R.uniform(-.004, .004), t + q * .007, .30 + V["j_knep"]["m"][1] / 2 + m.R.uniform(-.004, .004), 0, 90, d=.007)
    m.lapp(-.40, t + .028, .30 + V["j_knep"]["m"][1] / 2 + .006, 3)
    m.kol(-a, a, 0, t, 0, D + .04)
    for x in (-.95, .78):
        m.kol(x - .18, x + .18, t, t + .40, .18, .34)
        m.kol(x - .40, x - .26, t, t + .125, .10, .30)
    m.kol(-1.68, -1.36, t, t + .28, .20, .52)
    m.kol(1.29, 1.60, t, t + .21, .13, .45)
    m.bygg()


def skarm(w, h, d):
    a = w / 2
    P = [(x, y, z) for z in (0, d) for x, y in ((-a, 0), (a, 0), (a, h), (-a, h))]
    P2, F, T = [], [], []
    for q in ((4, 5, 6, 7), (1, 0, 3, 2), (0, 4, 7, 3), (5, 1, 2, 6), (7, 6, 2, 3), (0, 1, 5, 4)):
        n = len(P2)
        P2 += [P[k] for k in q]
        T += [(P[k][0] / TILE, P[k][1] / TILE) for k in q]
        F.append((n, n + 1, n + 2, n + 3))
    return P2, F, T


def fika():
    m = Mobel("Fika", 9)
    a, D, t = 1.8, .66, .94
    m.box(-a, a, 0, .08, 0, D - .05, "Mork", utan="-z -y")
    m.box(-a, a, .08, .90, 0, D, "Bok", utan="-z -y")
    m.skiva_bank(-a, a, D + .06, t, .06)
    for k in range(6):
        x = -a + .6 * k
        m.box(x + .006, x + .594, .10, .80, D, D + .014, "Bok", lods=(0, 1), utan="-z")
        m.box(x + .27, x + .33, .74, .755, D + .014, D + .026, "Metall", lods=(0,), utan="-z")
    m.box(-a, a, .82, .88, D, D + .014, "Teal", utan="-z")
    for x, n in ((1.52, "u_kaffe1"), (1.10, "u_kaffe2")):                   # kaffeautomater
        w, h = .38, .76
        i = V[n]["uv"]
        yf = lambda f: i[1] + (i[3] - i[1]) * f
        m.box(x - w / 2, x + w / 2, t, t + h, .10, .48, "Mork", utan="-z -y +z")
        z = .50
        o, p = .335, .13                                                      # utmatningens över- och underkant (andel)
        m.bild(x, t + h * (1 + o) / 2, z, w, h * (1 - o), "", "Varor", uv=(i[0], yf(o), i[2], yf(1)))
        m.bild(x, t + h * p / 2, z + .04, w, h * p, "", "Varor", uv=(i[0], yf(0), i[2], yf(p)))
        m.box(x - w / 2, x + w / 2, t + h * p - .003, t + h * p, .38, z + .04, "Metall", utan="-z")
        m.bild(x, t + h * (o + p) / 2, .38, w, h * (o - p), "", "Varor", uv=(i[0], yf(p), i[2], yf(o)))
        for sg in (-1, 1):
            x0, x1 = sorted((x + sg * w / 2, x + sg * (w / 2 - .035)))
            m.box(x0, x1, t, t + h * o, .38, z, "Metall", utan="-z -y")
        m.box(x - w / 2, x + w / 2, t + h * o, t + h * o + .004, .38, z, "Mork", utan="-z +y")
        m.box(x - w / 2, x + w / 2, t + h, t + h + .004, .10, z, "Mork", utan="-y")
        m.box(x - w / 2, x + w / 2, t + h * o, t + h, .48, z, "Mork", utan="-z +z -y +y")
        m.rubrik(x, t + h + .045, .40, w - .02, .046, "fika")
        m.box(x - w / 2 + .005, x + w / 2 - .005, t + h, t + h + .072, .36, .396, "Mork", utan="-y")
    m.vara("u_mugg", 1.10, t + .76 * .13, .43, 10, hel=True)
    for k, x in enumerate((.86, .77)):                                       # muggstaplar, upp och ner
        for q in range(9 - 3 * k):
            i = V["u_mugg"]
            P, F, T = svarv({**i, "prof": [[0, .5], [1, .36]]}, .084, .105, 7, True)
            m.lagg((x, t + q * .014, .42), P, F, [U(i, .9, .75)] * len(T), "Varor", (0, 1) if q % 3 else (0, 1, 2))
    m.box(.72, .90, t, t + .10, .16, .30, "Metall")                         # servetter och lock
    m.bild(.81, t + .105, .23, .15, .12, "u_servett", pitch=90)
    # bakverksmonter
    x0, x1, z0, z1, h = -.08, .62, .14, .60, .40
    m.box(x0, x1, t, t + .035, z0, z1, "Metall", utan="-y")
    m.box(x0, x1, t + h, t + h + .025, z0, z1, "Metall")
    for x in (x0, x1 - .012):
        for z in (z0, z1 - .012):
            m.box(x, x + .012, t + .035, t + h, z, z + .012, "Alu", utan="-y +y")
    m.box(x0, x1, t + .035, t + h, z0, z0 + .004, "Hylla", utan="-y +y -z")
    glas(m, x0 + .012, x1 - .012, t + .035, t + h, z1 - .004)
    for yaw, x in ((90, x1 - .003), (270, x0 + .003)):
        m.bild(x, t + .035 + (h - .035) / 2, (z0 + z1) / 2, z1 - z0 - .024, h - .035, "", "Glas", uv=(0, 0, 1, 1), yaw=yaw)
    m.rubrik((x0 + x1) / 2, t + h + .055, z1 - .05, .62, .06, "fika")
    m.box(x0 + .03, x1 - .03, t + h + .025, t + h + .088, z1 - .08, z1 - .054, "Mork", utan="-y")
    for y, d0, rader in ((t + .040, .20, [["m_bulle", "m_bulle", "m_kard"], ["m_bulle", "m_kard", "m_kard"], ["m_wiener", "m_wiener", "m_socker"]]),
                         (t + .215, .28, [["m_munk", "m_munk", "m_muffin"], ["m_dammsug", "m_boll", "m_boll"]])):
        if y > t + .1:
            m.box(x0 + .012, x1 - .012, y - .008, y, z0, z1 - .10, "Alu", utan="-z")
        for r, ids in enumerate(rader):
            zc = z1 - .085 - r * .125 - (.10 if y > t + .1 else 0)
            br = (x1 - x0 - .06) / 5
            for k in range(5):
                i = ids[min(2, k * 3 // 5)]
                if m.R.random() < .12:
                    continue
                m.vara(i, x0 + .03 + br * (k + .5), y, zc + V[i]["m"][1] / 2, m.R.uniform(0, 0), 90, roll=0)
    for k, x in enumerate((.08, .27, .46)):
        m.lapp(x, t + .018, z1 + .003, (4, 2, 3)[k])
    # korvgrill: front ur bilden, rullar och korvar i 3D
    x, w = -.42, .56
    x0, x1 = x - w / 2, x + w / 2
    g = V["u_grill"]["uv"]
    fg = lambda f: g[1] + (g[3] - g[1]) * f
    m.box(x0, x1, t + .02, t + .13, .16, .56, "Metall", utan="+z")
    m.bild(x, t + .075, .561, w, .13, "", "Varor", uv=(g[0], fg(.08), g[2], fg(.66)))
    for sg in (-1, 1):
        q0, q1 = sorted((x + sg * w / 2, x + sg * (w / 2 - .03)))
        m.box(q0, q1, t + .13, t + .20, .16, .56, "Metall", utan="-y")
    for k in range(7):
        z = .20 + k * .053
        ror(m, x0 + .03, x1 - .03, t + .155, z, .013, "Metall", 7)
        if k < 6:
            for q in range(3):
                if m.R.random() < .2:
                    continue
                i = ("m_korv", "m_brat", "m_korv")[q]
                xx = x0 + .115 + q * .165
                ror(m, xx - .073, xx + .073, t + .155 + .022, z + .0265, .0135 if i == "m_korv" else .016, "Varor", 8, (0, 1, 2) if q % 2 == 0 else (0, 1), V[i], .35)
    m.bild(x, t + .33, .17, .50, .26, "", "Glas", uv=(0, 0, 1, 1))
    m.rubrik(x, t + .43, .175, w, .07, "korv", "VarorLjus")
    m.box(x0, x1, t + .39, t + .47, .15, .172, "Mork")
    for xx in (x0, x1 - .012):
        m.box(xx, xx + .012, t + .20, t + .39, .15, .162, "Metall", utan="-y +y")
    # bröd, ketchup, senap
    m.box(-.90, -.735, t, t + .012, .20, .56, "Alu")
    for q in range(7):
        m.vara("m_brod", -.82 + m.R.uniform(-.01, .01), t + .012 + (q // 4) * .035, .32 + (q % 4) * .062, m.R.uniform(-6, 6), 80)
    m.vara("u_ketchup", -.97, t, .50, 8, hel=True)
    m.vara("u_senap", -1.07, t, .48, -10, hel=True)
    m.bild(-1.02, t + .006, .28, .12, .12, "u_servett", pitch=90, yaw=12)
    # mikrovågsugn
    x, w, h = -1.45, .46, .27
    m.box(x - w / 2, x + w / 2, t + .015, t + h, .14, .52, "Metall", utan="+z")
    m.bild(x, t + .015 + (h - .015) / 2, .521, w, h - .015, "u_mikro")
    m.box(x - .2, x + .2, t, t + .015, .18, .48, "Mork", lods=(0, 1))
    m.kol(-a, a, 0, t, 0, D + .06)
    m.kol(.91, 1.71, t, t + .76, .10, .50)
    m.kol(-.08, .62, t, t + .42, .14, .60)
    m.kol(-.70, -.14, t, t + .20, .16, .56)
    m.kol(-1.68, -1.22, t, t + .27, .14, .52)
    m.bygg()


def glassbox():
    m = Mobel("Glassbox", 10)
    a, D, H = .75, .75, .86
    m.box(-a, a, 0, .08, .04, D - .04, "Mork", utan="-z -y")
    v = {"*": "VitInne"}
    m.box(-a, a, .08, H, D - .07, D, v, utan="-y")
    m.box(-a, a, .08, H, 0, .07, v, utan="-y -z")
    m.box(-a, -a + .07, .08, H, .07, D - .07, v, utan="-y -z +z")
    m.box(a - .07, a, .08, H, .07, D - .07, v, utan="-y -z +z")
    m.box(-a + .07, a - .07, .58, .60, .07, D - .07, "VarorKyl", utan="-y -x +x -z +z")
    m.bild(0, .45, D + .003, 1.48, .60, "glass", "Grafik")
    for x0, x1, z0, z1 in ((-a - .03, a + .03, D - .06, D + .03), (-a - .03, a + .03, 0, .06), (-a - .03, -a + .06, .06, D - .06), (a - .06, a + .03, .06, D - .06)):
        m.box(x0, x1, H, .905, z0, z1, "Teal")
    for x in (-.25, .25):                                                    # korgar
        m.box(x - .005, x + .005, .60, .80, .07, D - .07, "Alu", utan="-y -z +z")
    R = m.R
    for k, (x, ids) in enumerate(((-.465, ["i_vanilj", "i_mandel"]), (0, ["s_jord", "s_chok", "s_paron"]), (.465, ["i_hallon", "i_puck"]))):
        for lag in range(3):
            for j in range(3):
                for q in range(6):
                    i = ids[int(q > 2)] if k != 1 else ids[j]
                    if R.random() < (0, .08, .35)[lag]:
                        continue
                    xx = x - .17 + q * .067
                    if i == "i_puck":
                        xx = x - .16 + (q % 5) * .08
                    m.vara(i, xx + R.uniform(-.008, .008), .612 + lag * .032 + R.uniform(0, .012), .12 + (j + 1) * .185 + R.uniform(-.01, .01), R.uniform(-14, 14), 90)
    for x0, x1, y in ((-a + .06, .03, .893), (-.03, a - .06, .902)):        # skjutluckor av glas
        m.bild((x0 + x1) / 2, y, D / 2, x1 - x0, D - .12, "", "Glas", pitch=90, uv=(0, 0, 1, 1))
    for x, y in ((.02, .896), (-.02, .905)):
        m.box(x - .012, x + .012, y - .006, y + .006, .06, D - .06, "Alu", utan="-z +z")
    m.kol(-a - .03, a + .03, 0, .905, 0, D + .03)
    m.bygg()


def ute_spolar():
    m = Mobel("UteSpolar", 11)
    for x in (-.46, -.05, .36):
        m.box(x, x + .10, 0, .10, .02, .48, "Tra", utan="-y")
    for z in (.02, .14, .26, .38):
        m.box(-.5, .5, .10, .12, z, z + .10, "Tra")
    y = .12
    for l in range(3):
        for k in range(4):
            for r in range(2 if l < 2 or k > 1 else 1):
                if l == 2 and k == 3 and r == 0:
                    continue
                m.vara("spolar", -.36 + k * .24 + m.R.uniform(-.005, .005), y, .30 - r * .19 + m.R.uniform(-.006, .006), m.R.uniform(-3, 3), d=.15)
        y += .33
        if l < 2:
            m.box(-.49, .49, y, y + .006, .06, .47, "Kartong")
            y += .006
    m.box(-.49, .49, .125, .20, .452, .458, "Kartong", utan="-z")
    m.bild(.0, .40, .466, .26, .15, "p11")
    m.kol(-.5, .5, 0, .80, .06, .46, "wood")
    m.bygg()


def ute_ved():
    m = Mobel("UteVed", 12)
    a, D, H = .9, .44, 1.36
    for x in (-a, a - .03):
        for z in (0, D - .03):
            m.box(x, x + .03, 0, H, z, z + .03, "Metall", utan="-y")
    for y in (.08, .72, H - .02):
        m.box(-a, a, y - .02, y, 0, D, "Metall")
    m.box(-a, a, H - .13, H - .02, D - .005, D + .004, "Teal")
    m.rubrik(0, H - .075, D + .008, .86, .10, "ved", "Varor")
    for y in (.30, .50, .95):                                                  # ryggstag
        m.box(-a, a, y, y + .015, .0, .012, "Metall", lods=(0, 1))
    for k in range(5):
        for r in range(2):
            m.vara("ved", -.70 + k * .35 + m.R.uniform(-.01, .01), .08, .31 - r * .17, m.R.uniform(-6, 6), 0, d=.17)
    m.rad(-a + .05, .02, .72, .32, ["grillkol"], rader=2, dz=.15, lucka=0, vrid=6) if False else None
    for k in range(4):
        for r in range(2):
            i = "brikett" if k < 2 or True else "grillkol"
            m.vara(i, -.74 + k * .245, .72, .30 - r * .17, m.R.uniform(-6, 6), 0, d=.16)
    m.rad(.20, .86, .72, .34, ["tandv"], rader=3, dz=.09, lucka=.1, vrid=30, hel=True)
    m.bild(.55, .74 - .035, D + .006, .10, .058, "p8")
    m.bild(-.35, .74 - .035, D + .006, .10, .058, "p11")
    m.kol(-a, a, 0, H, 0, D)
    m.bygg()


def kampanj(namn="Kampanj", fro=21, kex=False):
    """Runt kampanjbord i två våningar med skylt på stolpe."""
    m = Mobel(namn, fro)
    m.prisma(rundel(0, 0, .46, 10), 0, .08, "Gummi", lock=False)
    o = rundel(0, 0, .50, 10)
    m.prisma(o, .08, .42, "Teal", lock=False)
    ribbor(m, lambda l: o(l) + o(l)[:1], .10, .40)
    m.prisma(rundel(0, 0, .55, 10), .42, .455, "Bok", rt=.012, botten=True)
    m.prisma(rundel(0, 0, .25, 8), .455, .80, "Teal", lock=False)
    m.prisma(rundel(0, 0, .31, 8), .80, .83, "Bok", rt=.012, botten=True)
    if kex:                                                                   # kexpaket i travar runt om, nötter och tandvätska inte: allt till fikat
        for k in range(12):
            e = 2 * math.pi * k / 12
            i = ("x_choklad", "x_havre", "x_citron")[k // 4]
            for q in range(m.R.choice((3, 4, 5, 5))):
                m.vara(i, .44 * S(e), .455 + q * .056, .44 * C(e), math.degrees(e) + m.R.uniform(-4, 4))
    for n, sekt in () if kex else ((26, ("hallon", "paron", "solfall", "must")),):
        for ring, (rr, ant) in enumerate(((.475, 30), (.395, 24))):
            for k in range(ant):
                f = k / ant
                i = sekt[int(f * 4)]
                if m.R.random() < (.12 if ring == 0 else .03) or abs(f * 4 - round(f * 4)) < .06:
                    continue
                e = 2 * math.pi * f
                lager, m.lods = m.lods, (0, 1, 2) if ring == 0 else (0, 1)
                m.vara(i, rr * S(e), .455, rr * C(e), math.degrees(e) + m.R.uniform(-8, 8), hel=True)
                m.lods = lager
    for k in range(6):
        e = 2 * math.pi * k / 6
        m.vara((("ch_not", "ch_jord", "ch_pinnar") if kex else ("ch_grill", "ch_salt", "ch_ost"))[k // 2], .20 * S(e), .83, .20 * C(e), math.degrees(e), 8)
    for k in range(4):
        e = math.pi / 2 * k + .78
        m.lut = (.553 * S(e), .438, .553 * C(e), 0, math.degrees(e))
        m.bild(0, 0, .001, .075, .043, "p14", lods=(0, 1))
        m.lut = None
    m.slang([(0, .83, 0), (0, 1.42, 0)], .011, "Krom", 10, lods=(0, 1, 2))
    m.rundskylt(0, 1.58, 0, .17, "s_kaffe" if kex else "s_kampanj")
    m.kol(-.50, .50, 0, .455, -.50, .50, "wood")
    m.kol(-.28, .28, .455, 1.10, -.28, .28, "wood")
    m.bygg()


def balja():
    """Rund isbalja med läsk och energidryck, på fot."""
    m = Mobel("Balja", 24)
    m.svarva(0, 0, 0, [(.27, 0), (.27, .03), (.10, .07), (.08, .30), (.10, .42), (.24, .46)], "Gummi", 28)
    m.svarva(0, .44, 0, [(.24, 0), (.33, .05), (.365, .16), (.37, .34), (.385, .36), (.385, .385), (.365, .39), (.35, .37), (.345, .28)], "Teal", 32)
    m.svarva(0, .70, 0, [(.35, 0), (.25, .02), (.12, .032), (.001, .036)], "VitInne", 24)
    a = V["s_iskall"]["uv"]
    for l in (0, 1, 2):                                                       # texten runt baljan, tre gånger
        n = (30, 18, 12)[l]
        for w in range(3):
            P, N, T = [], [], []
            for q in range(n // 3 + 1):
                e = 2 * math.pi * (w + (q / (n // 3)) * .8 + .1) / 3
                for h in (0, 1):
                    P.append((.3735 * S(e), .625 + .13 * h, .3735 * C(e)))
                    N.append((S(e), 0, C(e)))
                    T.append((a[0] + (a[2] - a[0]) * q / (n // 3), (a[1], a[3])[h]))
            m.add("Varor", P, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n // 3)], T, l, N)
    for r, ant, ids in ((.26, 12, ("cola", "solfall", "hallon", "paron")), (.14, 7, ("blixt", "varg", "norrsken")), (0, 1, ("must",))):
        for k in range(ant):
            e = 2 * math.pi * k / ant + r
            m.vara(ids[k % len(ids)], r * S(e), .655 if r > .2 else .69, r * C(e), m.R.uniform(-40, 40), m.R.uniform(4, 16), hel=True, roll=m.R.uniform(-10, 10))
    m.kol(-.36, .36, 0, .83, -.36, .36)
    m.bygg()


def snurra():
    """Snurrställ med bilkartor, vykort och wunderbaum."""
    m = Mobel("Snurra", 22)
    m.svarva(0, 0, 0, [(.24, 0), (.24, .012), (.21, .03), (.05, .05), (.03, .07)], "Gummi", 28)
    m.slang([(0, .05, 0), (0, 1.62, 0)], .017, "Krom", 12, lods=(0, 1, 2))
    m.svarva(0, 1.60, 0, [(.20, 0), (.21, .012), (.20, .03), (.06, .055), (.001, .058)], "Teal", 28)
    m.svarva(0, .30, 0, [(.001, 0), (.20, .001), (.20, .010), (.001, .011)], "Krom", 24, lods=(0, 1))
    for sida in range(4):
        m.t = (0, 0, 90 * sida)
        for x in (-.15, .15):
            m.slang([(x, .31, .15), (x, 1.60, .15)], .004, "Krom", 6, lods=(0, 1))
        for r, y in enumerate((1.36, 1.12, .87, .62, .38)):
            m.box(-.15, .15, y - .004, y + .002, .15, .185, "Krom", lods=(0, 1), rund=0)
            m.slang([(-.15, y + .05, .188), (.15, y + .05, .188)], .003, "Krom", 6, lods=(0,))
            ids = ("kort_vykort", "kort_vykort") if (r + sida) % 3 == 0 else ("kort_karta", "kort_karta") if (r + sida) % 3 == 1 else ("doft", "doft", "batteri")
            for k, i in enumerate(ids):
                x = -.15 + .30 * (k + .5) / len(ids)
                for q in range(3):
                    if q == 0 and m.R.random() < .12:
                        continue
                    lager, m.lods = m.lods, (0, 1, 2) if q == 1 else (0,)
                    m.vara(i, x + m.R.uniform(-.004, .004), y + .003, .176 - q * .008, m.R.uniform(-2, 2), 5, hel=True)
                    m.lods = lager
    m.t = (0, 0, 0)
    m.kol(-.20, .20, 0, 1.65, -.20, .20)
    m.bygg()


def pynt():
    """Det som hör till rummet: entrématta, taklampor över kassan och fikat, vimplar, hängande skyltar. x = öst, z här = söder (-z i ritningen), y från golvet."""
    m = Mobel("Pynt", 23)
    tak = 3.29
    m.prisma(rundrekt(.30, 2.10, 4.05, 5.05, .06, .06, .06, .06), 0, .012, "Gummi", rt=.004)
    m.bild(1.20, .0128, 4.55, 1.72, .92 * 1.72 / 1.656, "s_matta", pitch=90)
    for x, z, y in plats.LAMPOR:
        z = -z
        m.svarva(x, tak - .03, z, [(.05, 0), (.05, .03)], "Mork", 16, lods=(0, 1))
        m.slang([(x, tak, z), (x, y + .27, z)], .004, "Gummi", 6, lods=(0, 1))
        P = [(.150, 0), (.146, .05), (.125, .115), (.085, .165), (.045, .195), (.030, .235), (.022, .275), (.001, .277)]
        m.svarva(x, y, z, P, "Teal", 28)
        m.svarva(x, y, z, [(r - .004, h) for r, h in P[:5]][::-1], "VitInne", 24, lods=(0, 1))                 # insidan
        i = V["ljus"]["uv"]
        for l in (0, 1, 2):
            n = (20, 10, 6)[l]
            m.add("VarorLjus", [(x + .11 * S(2 * math.pi * q / n), y + .035, z + .11 * C(2 * math.pi * q / n)) for q in range(n)][::-1], [tuple(range(n))], [((i[0] + i[2]) / 2, i[3] - .0004)] * n, l, [(0, -1, 0)] * n)
        m.kol(x - .12, x + .12, y, y + .25, z - .12, z + .12)
    for (x0, y0, z0), (x1, y1, z1), haeng in plats.VIMPLAR:
        z0, z1 = -z0, -z1
        L = math.hypot(x1 - x0, z1 - z0)
        n = int(L / .24)
        Y = lambda f: y0 + (y1 - y0) * f - haeng * math.sin(math.pi * f * max(1, round(L / 3.4))) ** 2
        G_ = lambda f: (x0 + (x1 - x0) * f, Y(f), z0 + (z1 - z0) * f)
        m.slang([G_(k / (2 * n)) for k in range(2 * n + 1)], .0025, "VitInne", 4, lods=(0, 1))
        for k in range(n):
            p, q = G_((k + .12) / n), G_((k + .88) / n)
            s = tuple((a + b) / 2 for a, b in zip(p, q))
            s = (s[0], s[1] - .20, s[2])
            for tri in ((p, s, q), (q, s, p)):
                m.add(("Teal", "Gul", "VitInne", "Rod")[k % 4], list(tri), [(0, 1, 2)], [(0, .1), (.06, 0), (.12, .1)], 0)
                m.add(("Teal", "Gul", "VitInne", "Rod")[k % 4], list(tri), [(0, 1, 2)], [(0, .1), (.06, 0), (.12, .1)], 1)
    for x, z, y, yaw, n in plats.HANGSKYLTAR:
        m.t = (x, -z, yaw)
        m.rundskylt(0, y, 0, .21, n)
        for sx in (-.10, .10):
            m.slang([(sx, y + .18, 0), (sx, tak, 0)], .0018, "Krom", 4, lods=(0,))
        m.t = (0, 0, 0)
    m.bygg()


G = lambda *v: ["g_" + x for x in v]
Q = lambda *v: ["ch_" + x for x in v]
KK = lambda *v: ["k_" + x for x in v]
KX = lambda *v: ["x_" + x for x in v]
ALLA = {
    "Kampanj": kampanj, "Kampanj2": lambda: kampanj("Kampanj2", 25, True), "Balja": balja,
    "Gondol3": lambda: gondol("Gondol3", 4,
                              [(["cola", "must", "solfall", "hallon", "paron"], {"rader": 2, "hel": True}), (["iste", "vattenc", "vatten", "spurt"], {"rader": 2, "hel": True}), (Q("tortilla", "lins", "salt", "onion"), {}), (KX("havre", "marie", "peppar", "choklad"), {"hog": 4, "hojd": .058, "rader": 1})],
                              [["ch_popcorn", "ch_ost", "ch_sval"], Q("grill", "dill", "salt"), (KX("marie", "citron", "havre", "peppar", "choklad"), {"hog": 5, "hojd": .058, "rader": 1}), (Q("not", "pinnar", "jord"), {})],
                              [G("grodor", "mint", "tomte", "cola", "kola", "vin"), [Q("popcorn", "salt"), KX("marie", "choklad", "citron"), KK("tuff", "knaster", "nott", "jord"), KK("mint", "kokos", "bond", "pipa")]],
                              ("dryck", "kex", "snacks")),
    "Snurra": snurra, "Pynt": pynt,
    "Kyl": kyl,
    "Gondol1": lambda: gondol("Gondol1", 2,
                              [Q("grill", "salt", "dill", "onion"), Q("onion", "ost", "popcorn", "sval"), Q("lins", "tortilla", "salt", "grill"), (Q("jord", "not", "pinnar"), {})],
                              [["ch_popcorn", "ch_tortilla", "tandv", "ch_sval"], (KX("havre", "choklad", "citron", "marie", "peppar"), {"hog": 4, "hojd": .058, "rader": 1}), (KX("peppar", "marie", "havre", "citron", "choklad"), {"hog": 4, "hojd": .058, "rader": 1}),
                               (KK("tuff", "knaster", "nott", "krokant", "vidder", "dubbel", "mint", "kokos"), {"hog": 5, "hojd": .034, "rader": 1})],
                              [G("grodor", "fiskar", "vin", "banan", "ratt", "hjartan"), [Q("ost", "popcorn"), Q("grill", "dill"), KX("havre", "choklad", "citron"), KK("tuff", "knaster", "smaland", "jord")]],
                              ("snacks", "kex", "snacks")),
    "Gondol2": lambda: gondol("Gondol2", 3, G("hjartan", "vin", "kola", "mint", "batar", "persika", "knapp", "klubb", "tomte", "cola", "ratt", "hallon", "banan", "fiskar", "grodor"),
                              [Q("popcorn", "ost", "sval"), Q("tortilla", "lins", "grill"), Q("dill", "salt", "onion"), (Q("not", "pinnar", "jord"), {})],
                              [G("kola", "mint", "batar", "hallon", "klubb", "tomte"), [Q("salt", "onion"), Q("tortilla", "lins"), KK("bond", "pipa", "mork", "fjall"), KK("ris", "vidder", "dubbel", "nott")]],
                              ("losgodis", "snacks", "kex"), los=True),
    "Bilvard": bilvard, "Tidning": tidning, "Tobak": tobak, "Disk": disk, "Fika": fika, "Glassbox": glassbox, "UteSpolar": ute_spolar, "UteVed": ute_ved,
}
for namn, f in ALLA.items():
    if not BARA or namn in BARA:
        f()
