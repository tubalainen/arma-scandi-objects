r"""Byggsats för sjöbod/båthus/eka i Blender: lådor, väggar med hål, sadeltak, UV, kontroller, FBX, ruin.

Enfusion (x öst, y upp, z norr) -> Blender (x, z, y). Husen: gavel mot söder (-z) = vattensidan, nock längs z.
Delar: (hörn, ytor, material per yta, lods "012", tagg). Alla delar är konvexa, normalerna vänds ut från mitten.
"""
import collections
import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

QF = [(0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)]     # x- x+ y- y+ z- z+
GM = {"concrete": "concrete_1A05231C3FD1627A", "roof": "tiles_roof_075A6208C03D9D6E",
      "floor": "wood_floor_C727F17C8DD315A7", "metal": "metal_CE9253778DD8FBDE", "wood": "wood_EA270CE454C419FD"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9"}
PRE = "SO_Sjo_"
GRAIN = {"Lakt", "Trim", "Beam", "Deck", "Tjara", "Eka", "EkaIn"}      # enkelbräder: ådringen följer delens längsta led
VERT = {"Panel", "Raw"}                                                # stående panel (texturens bräder är vågräta)
COLORS = {"Panel": (.45, .07, .05), "Lakt": (.42, .06, .045), "Trim": (.93, .93, .9), "Stone": (.45, .45, .44), "Tegel": (.55, .22, .14),
          "Papp": (.12, .12, .13), "Raw": (.66, .52, .36), "Beam": (.45, .33, .22), "Deck": (.52, .5, .47), "Golv": (.6, .47, .32),
          "Metal": (.3, .33, .35), "Tjara": (.2, .13, .08), "Eka": (.88, .88, .85), "EkaIn": (.5, .33, .18)}


def B(p):
    return (p[0], p[2], p[1])


def newell(pts):
    n = Vector((0, 0, 0))
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n += Vector(((p[1] - q[1]) * (p[2] + q[2]), (p[2] - q[2]) * (p[0] + q[0]), (p[0] - q[0]) * (p[1] + q[1])))
    return n


def uvs(pts, mat, long, off):
    """1 UV-enhet = 2 m; v uppåt längs ytan."""
    n = newell(pts).normalized()
    if mat in GRAIN:
        s = long - n * long.dot(n)
        if s.length < 0.2:                                              # ändträ
            s = n.orthogonal()
        s.normalize()
        t = n.cross(s)
        return [(Vector(p).dot(s) / 2 + off[0], Vector(p).dot(t) / 2 + off[1]) for p in pts]
    if abs(n.y) > 0.95:
        return [(p[0] / 2, p[2] / 2) for p in pts]
    t = (Vector((0, 1, 0)) - n * n.y).normalized()
    s = t.cross(n)
    r = [(Vector(p).dot(s) / 2, Vector(p).dot(t) / 2) for p in pts]
    return [(v, u) for u, v in r] if mat in VERT else r


def aabb(P):
    return [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]


def planes(P, faces):
    c = sum((Vector(p) for p in P), Vector((0, 0, 0))) / len(P)
    for q in faces:
        n = newell([P[j] for j in q])
        if n.length > 1e-7:
            a = Vector(P[q[0]])
            n = n if n.dot(c - a) < 0 else -n
            yield n, n.dot(a)


def clip_area(A, C):
    def area(P):
        return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2
    if area(C) < 0:
        C = C[::-1]
    out = [tuple(p) for p in A]
    for i in range(len(C)):
        (ax, ay), (bx, by) = C[i], C[(i + 1) % len(C)]
        res = []
        sd = [(bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) for p in out]
        for j in range(len(out)):
            k = (j + 1) % len(out)
            p, q, sp, sq = out[j], out[k], sd[j], sd[k]
            if sp >= 0:
                res.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        out = res
        if len(out) < 3:
            return 0
    return abs(area(out))


class Model:
    def __init__(self, name):
        self.name, self.parts, self.cols, self.openings = name, [], [], []

    # ------------------------------------------------------------ delar
    def solid(self, P, faces, mats, lods="012", col="wood", tag=""):
        m = [mats] * len(faces) if isinstance(mats, str) else list(mats)
        if lods:
            self.parts.append((P, faces, m, lods, tag))
        if col:
            self.cols.append((P, faces, col, tag))

    def box(self, x0, x1, y0, y1, z0, z1, mats, lods="012", col="wood", tag=""):
        if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
            return
        self.solid([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
                    (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], QF, mats, lods, col, tag)

    def tilt(self, axis, u0, u1, w0, w1, lo, hi, mats, lods="012", col="wood", tag=""):
        """Låda vars under-/överkant lutar längs axis: lo = (y vid u0, y vid u1). w = den andra vågräta axeln."""
        if axis == "x":
            P = [(u0, lo[0], w0), (u1, lo[1], w0), (u1, lo[1], w1), (u0, lo[0], w1),
                 (u0, hi[0], w0), (u1, hi[1], w0), (u1, hi[1], w1), (u0, hi[0], w1)]
        else:
            P = [(w0, lo[0], u0), (w1, lo[0], u0), (w1, lo[1], u1), (w0, lo[1], u1),
                 (w0, hi[0], u0), (w1, hi[0], u0), (w1, hi[1], u1), (w0, hi[1], u1)]
        self.solid(P, QF, mats, lods, col, tag)

    def cyl(self, x, z, y0, y1, r, mat, n=8, lods="012", col="wood", tag=""):
        P = [(x + r * math.cos(6.28318 * (i + .5) / n), y, z + r * math.sin(6.28318 * (i + .5) / n)) for y in (y0, y1) for i in range(n)]
        F = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self.solid(P, F, mat, lods, col, tag)

    def planks(self, axis, x0, x1, z0, z1, y1, t=0.045, w=0.14, gap=0.008, mat="Deck", col="floor", tag="dack", seed=1):
        """Trall: bräder som ligger längs axis. LOD0 enskilda bräder, LOD1-2 en skiva, kollider = en låda."""
        rnd = random.Random(seed)
        a0, a1 = (z0, z1) if axis == "x" else (x0, x1)
        n = max(1, round((a1 - a0) / w))
        st = (a1 - a0) / n
        for i in range(n):
            a, b = a0 + i * st + gap / 2, a0 + (i + 1) * st - gap / 2
            d = rnd.uniform(0, 0.004)
            if axis == "x":
                self.box(x0, x1, y1 - t, y1 - d, a, b, mat, "0", None, tag)
            else:
                self.box(a, b, y1 - t, y1 - d, z0, z1, mat, "0", None, tag)
        self.box(x0, x1, y1 - t, y1 - 0.002, z0, z1, mat, "12", None, tag)
        self.box(x0, x1, y1 - 0.12, y1, z0, z1, mat, "", col, tag)

    # ------------------------------------------------------------ väggar
    def opening(self, kind, model, axis, c, t, u, y, w, h, yaw):
        self.openings.append(dict(kind=kind, model=model, axis=axis, c=c, t=t, u=u, y=y, w=w, h=h, yaw=yaw))

    def ops(self, axis, c):
        return [o for o in self.openings if o["axis"] == axis and abs(o["c"] - c) < 1e-6]

    def wall(self, axis, c, t, u0, u1, v0, v1, outm, inm, out, edge="Trim", col="wood", top=None, extra=(), lakt=None):
        """Vägg med hål. axis = riktningen väggen löper i; out = utsidans tecken; top(u) = lutande överkant.
        lakt = nederkant för locklisten, som sitter utvändigt var 20 cm."""
        hs = [(o["u"] - o["w"] / 2, o["u"] + o["w"] / 2, o["y"] - (0.01 if o["kind"] != "window" else 0), o["y"] + o["h"]) for o in self.ops(axis, c)]
        cuts = sorted({u0, u1, *[e for e in extra if u0 < e < u1], *[x for h in hs for x in h[:2] if u0 < x < u1]})
        n0, n1 = c - t / 2, c + t / 2
        nm = [inm, outm] if out > 0 else [outm, inm]
        for a, b in zip(cuts, cuts[1:]):
            m_ = (a + b) / 2
            for lo, hi, last in self._spans(hs, m_, m_, v0, v1):
                ya, yb = (top(a), top(b)) if (top and last) else (hi, hi)
                if axis == "x":
                    P = [(a, lo, n0), (b, lo, n0), (b, lo, n1), (a, lo, n1), (a, ya, n0), (b, yb, n0), (b, yb, n1), (a, ya, n1)]
                    M = [edge] * 4 + nm
                else:
                    P = [(n0, lo, a), (n1, lo, a), (n1, lo, b), (n0, lo, b), (n0, ya, a), (n1, ya, a), (n1, yb, b), (n0, yb, b)]
                    M = nm + [edge] * 4
                self.solid(P, QF, M, "012", col, "vagg")
        if lakt is None:
            return
        g = 0.125                                                       # fönsterfodrens bredd
        hh = [(h[0] - g, h[1] + g, h[2] - g, h[3] + g) for h in hs]
        n = round((u1 - u0) / 0.2)
        s0, s1 = (n1, n1 + 0.022) if out > 0 else (n0 - 0.022, n0)
        for i in range(1, n):
            u = u0 + (u1 - u0) * i / n
            if min(u - u0, u1 - u) < 0.17:
                continue
            for lo, hi, last in self._spans(hh, u - 0.022, u + 0.022, lakt, v1):
                y = min(top(u - 0.022), top(u + 0.022)) - 0.06 if last and top else hi
                if y - lo < 0.05:
                    continue
                if axis == "x":
                    self.box(u - 0.022, u + 0.022, lo, y, s0, s1, "Lakt", "01", None, "lakt")
                else:
                    self.box(s0, s1, lo, y, u - 0.022, u + 0.022, "Lakt", "01", None, "lakt")

    @staticmethod
    def _spans(hs, a, b, v0, v1):
        cur, spans = v0, []
        for h0, h1 in sorted((h[2], h[3]) for h in hs if h[0] < b + 1e-9 and h[1] > a - 1e-9):
            h0, h1 = min(max(h0, v0), v1), min(max(h1, v0), v1)
            if h0 > cur:
                spans.append((cur, h0, False))
            cur = max(cur, h1)
        if cur < v1:
            spans.append((cur, v1, True))
        return spans

    def board(self, axis, c, t, out, u0, u1, y0, y1, d=0.03, mat="Trim", lods="012"):
        """Bräda utanpå en vägg (väggens mitt c, tjocklek t)."""
        a, b = (c + t / 2, c + t / 2 + d) if out > 0 else (c - t / 2 - d, c - t / 2)
        if axis == "x":
            self.box(u0, u1, y0, y1, a, b, mat, lods, None, "foder")
        else:
            self.box(a, b, y0, y1, u0, u1, mat, lods, None, "foder")

    def casings(self, w=0.12):
        for o in self.openings:
            out = 1 if o["c"] > 0 else -1
            a, b, y0, y1 = o["u"] - o["w"] / 2, o["u"] + o["w"] / 2, o["y"], o["y"] + o["h"]
            ww = o["kind"] == "window"
            k = (o["axis"], o["c"], o["t"], out)
            self.board(*k, a - w, a, y0 - w if ww else y0, y1 + w)
            self.board(*k, b, b + w, y0 - w if ww else y0, y1 + w)
            self.board(*k, a, b, y1, y1 + w, 0.028)
            if ww:
                self.board(*k, a, b, y0 - w, y0, 0.028)

    def rail(self, axis, c, u0, u1, y, h=1.0):
        """Vågrätt räcke med spjälor och kollider."""
        def bx(a, b, y0, y1, t, mat, lods, col, tag=""):
            if axis == "z":
                self.box(c - t / 2, c + t / 2, y0, y1, a, b, mat, lods, col, tag)
            else:
                self.box(a, b, y0, y1, c - t / 2, c + t / 2, mat, lods, col, tag)
        bx(u0, u1, y + h - 0.05, y + h, 0.08, "Beam", "01", None)
        bx(u0, u1, y + 0.08, y + 0.13, 0.05, "Beam", "01", None)
        n = max(2, int((u1 - u0) / 0.12))
        for i in range(n + 1):
            u = u0 + 0.02 + i * (u1 - u0 - 0.04) / n
            bx(u - 0.015, u + 0.015, y + 0.13, y + h - 0.05, 0.03, "Beam", "0", None)
        bx(u0, u1, y + 0.001, y + h, 0.05, "Beam", "", "wood", "racke")

    def rail_slope(self, x, z0, z1, y0, y1, zs, h=0.95):
        """Lutande räcke längs z; trappans linje går (z0, y0)-(z1, y1), räcket från z0 till zs."""
        def f(z):
            return y0 + (z - z0) / (z1 - z0) * (y1 - y0)
        a, b = min(z0, zs), max(z0, zs)
        self.tilt("z", a, b, x - .04, x + .04, (f(a) + h, f(b) + h), (f(a) + h + .05, f(b) + h + .05), "Beam", "01", None)
        self.tilt("z", a, b, x - .025, x + .025, (f(a) + .1, f(b) + .1), (f(a) + h + .05, f(b) + h + .05), "Beam", "", "wood", "racke")
        n = int((b - a) / 0.12)
        for i in range(n + 1):
            z = a + .03 + i * (b - a - .06) / n
            self.box(x - .016, x + .016, f(z) + .03, f(z) + h + .012, z - .016, z + .016, "Beam", "0", None)

    # ------------------------------------------------------------ sadeltak med nock längs z
    def roof(self, hw, wt, tan, z0, z1, eave, goh, th, mat, trim="Trim", rafters=1.0, xi=None, zi=None):
        cos = 1 / math.sqrt(1 + tan * tan)
        ridge = wt + hw * tan
        v = th / cos
        xe = hw + eave

        def f(x):                                                       # takets undersida
            return ridge - abs(x) * tan
        for s in (-1, 1):
            def ends(m, s=s):                                           # ytan i nocken ritas inte
                return [None if s > 0 else m, None if s < 0 else m]
            a, b = sorted((0.0, s * xe))
            self.tilt("x", a, b, z0 - goh, z1 + goh, (f(a), f(b)), (f(a) + v, f(b) + v), ends(trim) + ["Raw", mat, trim, trim], "012", "roof", "tak")
            a2, b2 = sorted((0.0, s * (xe + .02)))
            for za, zb in ((z0 - goh - .035, z0 - goh - .003), (z1 + goh + .003, z1 + goh + .035)):      # vindskivor
                self.tilt("x", a2, b2, za, zb, (f(a2) - .07, f(b2) - .07), (f(a2) + v + .03, f(b2) + v + .03), ends(trim) + [trim] * 4, "012", None, "tak")
            n0, n1 = sorted((0.0, s * .17))                             # nock
            self.tilt("x", n0, n1, z0 - goh - .045, z1 + goh + .045, (f(n0) + v - .02, f(n1) + v - .02), (f(n0) + v + .045, f(n1) + v + .045),
                      ends(mat) + [mat] * 4, "012", None, "tak")
            n = round((zi[1] - zi[0] - .5) / rafters)
            r0, r1 = sorted((0.0, s * (xi - .01)))
            for i in range(n + 1):
                z = zi[0] + .25 + i * (zi[1] - zi[0] - .5) / n
                self.tilt("x", r0, r1, z - .045, z + .045, (f(r0) - .15, f(r1) - .15), (f(r0) - .004, f(r1) - .004),
                          ends("Beam") + ["Beam", None, "Beam", "Beam"], "01", None, "tak")
        return f

    # ------------------------------------------------------------ mesh, kontroller, export
    def mesh(self, name, items, gm=False):
        mats = sorted({it[2] for it in items}) if gm else sorted({m for it in items for m in it[2] if m})
        me = bpy.data.meshes.new(name)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for m in mats:
            nm = GM[m] if gm else PRE + m
            me.materials.append(bpy.data.materials.get(nm) or bpy.data.materials.new(nm))
        bm = bmesh.new()
        lay = bm.loops.layers.uv.new("UVMap")
        for it in items:
            P, faces, M = it[:3]
            M = [M] * len(faces) if isinstance(M, str) else M
            cen = Vector(B([sum(p[k] for p in P) / len(P) for k in range(3)]))
            lo, hi = aabb(P)
            long = max(((Vector(P[q[i]]) - Vector(P[q[i - 1]])) for q in faces for i in range(len(q))), key=lambda e: e.length).normalized()
            off = ((lo[0] * 3.7 + hi[2] * 1.3) % 1, (lo[2] * 5.1 + hi[0] * 2.9 + lo[1]) % 1)
            for q, m in zip(faces, M):
                pts = [P[j] for j in q]
                if m is None or newell(pts).length < 1e-7:
                    continue
                f = bm.faces.new([bm.verts.new(B(p)) for p in pts])
                f.material_index = mats.index(m)
                for lp, uv in zip(f.loops, uvs(pts, m, long, off)):
                    lp[lay].uv = uv
                f.normal_update()
                if len(faces) > 1 and f.normal.dot(f.calc_center_median() - cen) < 0:
                    f.normal_flip()
        bm.to_mesh(me)
        bm.free()
        me.validate()
        return ob

    @staticmethod
    def coplanar(ob, tol=0.002):
        """Överlappande ytor i samma plan med samma riktning (= flimmer)."""
        me, g, hits = ob.data, collections.defaultdict(list), []
        for p in me.polygons:
            if p.area > 1e-5:
                g[tuple(round(c, 2) for c in p.normal)].append((p.normal.dot(p.center), p))
        for it in g.values():
            it.sort(key=lambda t: t[0])
            for i, (d, a) in enumerate(it):
                ax = max(range(3), key=lambda k: abs(a.normal[k]))
                ks = [k for k in range(3) if k != ax]
                A = [[me.vertices[v].co[k] for k in ks] for v in a.vertices]
                for d2, b in it[i + 1:]:
                    if d2 - d > tol:
                        break
                    if clip_area(A, [[me.vertices[v].co[k] for k in ks] for v in b.vertices]) > 2e-4:
                        hits.append(tuple(me.materials[p.material_index].name[len(PRE):] for p in (a, b))
                                    + tuple(tuple(round(p.center[k], 2) for k in (0, 2, 1)) for p in (a, b)))
        return hits

    def blocked(self, items):
        """Delar som sticker in i ett dörr- eller fönsterhål (provpunkter mot konvexa delar)."""
        bad = []
        for o in self.openings:
            i, j = (0, 2) if o["axis"] == "x" else (2, 0)
            lo, hi = [0, o["y"] + .03, 0], [0, o["y"] + o["h"] - .03, 0]
            lo[i], hi[i] = o["u"] - o["w"] / 2 + .03, o["u"] + o["w"] / 2 - .03
            lo[j], hi[j] = o["c"] - o["t"] / 2 - .05, o["c"] + o["t"] / 2 + .05
            g = [[lo[k] + (hi[k] - lo[k]) * q / 8 for q in range(9)] for k in range(3)]
            for it in items:
                mn, mx = aabb(it[0])
                if all(mn[k] < hi[k] and mx[k] > lo[k] for k in range(3)):
                    pl = list(planes(it[0], it[1]))
                    if any(all(n.dot(Vector((x, y, z))) <= d for n, d in pl) for x in g[0] for y in g[1] for z in g[2]):
                        bad.append((o["model"], o["u"], o["y"], [round(v, 2) for v in mn + mx]))
        return bad

    def finish(self):
        """LOD, kollider och portaler. Returnerar info till JSON."""
        info = {"openings": self.openings, "tris": {}}
        for lod in "012":
            it = [p for p in self.parts if lod in p[3]]
            ob = self.mesh(f"{self.name}_LOD{lod}", it)
            cp, bl = self.coplanar(ob), self.blocked(it)
            info["tris"][lod] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
            print(f"{self.name} LOD{lod}: {info['tris'][lod]} trianglar, COPLANAR {len(cp)}, HAL_BLOCKERADE {len(bl)}")
            for h in cp[:14] + bl[:10]:
                print("   ", h)
        bl = self.blocked(self.cols)
        print(f"{self.name} KOLLIDER: {len(self.cols)} delar, HAL_BLOCKERADE {len(bl)}", *bl[:8])
        self.mesh(f"UTM_{self.name}", self.cols, True)["usage"] = "Building"
        self.mesh(f"UTM_{self.name}_FireGeo", self.cols, True)["usage"] = "FireGeo"
        for n, o in enumerate(self.openings, 1):
            if o["kind"] not in PRT:
                continue
            u, w, y, h, c = o["u"], o["w"] / 2, o["y"], o["h"], o["c"]
            pts = [(u - w, y, c), (u + w, y, c), (u + w, y + h, c), (u - w, y + h, c)]
            if o["axis"] == "z":
                pts = [(p[2], p[1], p[0]) for p in pts]
            ob = self.mesh(f"PRT_{self.name}_{n:02d}", [(pts, [(0, 1, 2, 3)], ["Raw"], "", "")])
            m = PRT[o["kind"]]
            ob.data.materials[0] = bpy.data.materials.get(m) or bpy.data.materials.new(m)
        info["solids"] = [[*[round(v, 3) for v in aabb(P)[0] + aabb(P)[1]], t] for P, _, _, t in self.cols]
        lo, hi = zip(*(aabb(p[0]) for p in self.parts))
        info["bounds"] = [min(v[k] for v in lo) for k in range(3)] + [max(v[k] for v in hi) for k in range(3)]
        return info

    def ruin(self, F0, keep, seed, heaps, roofmat, xr, zr):
        """Rasmodell: grund, bryggor och golv står kvar (keep = taggar), väggarna som taggiga stumpar, bråte i xr x zr."""
        rnd, R = random.Random(seed), Model(self.name + "_Ruin")
        R.parts = [p for p in self.parts if p[4] in keep]
        R.cols = [c for c in self.cols if c[3] in keep]
        for P, _, M, _, tag in self.parts:
            lo, hi = aabb(P)
            if tag != "vagg" or lo[1] > F0 + 1.6:
                continue
            a = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2
            n = max(1, round((hi[a] - lo[a]) / 0.3))
            for k in range(n):
                t = lo[a] + (hi[a] - lo[a]) * (k + .5) / n
                top = F0 + max(.12, .55 + .5 * math.sin(t * 1.7 + a) + rnd.uniform(-.3, .3))
                if top <= lo[1] + .04:
                    continue
                b0, b1 = list(lo), list(hi)
                b0[a], b1[a] = lo[a] + (hi[a] - lo[a]) * k / n, lo[a] + (hi[a] - lo[a]) * (k + 1) / n
                b1[1] = min(hi[1], top)
                R.box(b0[0], b1[0], b0[1], b1[1], b0[2], b1[2], M, "012", "wood", "vagg")
        for k in range(heaps):
            cx, cz = rnd.uniform(xr[0] + 1.2, xr[1] - 1.2), zr[0] + (zr[1] - zr[0]) * (k + .5) / heaps
            h = rnd.uniform(.35, .6)
            for _ in range(28):
                r, w = rnd.uniform(0, 1.4), rnd.uniform(0, 6.28)
                m, cm, d = rnd.choice([("Panel", "wood", (rnd.uniform(.8, 2.2), .03, .16)), ("Raw", "wood", (rnd.uniform(.8, 2.0), .03, .16)),
                                       ("Beam", "wood", (rnd.uniform(1.2, 3.0), .12, .09)), ("Trim", "wood", (rnd.uniform(.6, 1.6), .03, .12)),
                                       (roofmat, "roof", (rnd.uniform(.5, 1.2), .05, rnd.uniform(.4, .9)))])
                mid = Vector((min(max(cx + r * math.cos(w), xr[0] + .3), xr[1] - .3), F0 + .05 + h * max(.1, 1 - r / 1.4) + rnd.uniform(0, .15), cz + r * math.sin(w)))
                e = Euler((rnd.uniform(-.35, .35), rnd.uniform(0, 6.28), rnd.uniform(-.4, .4)), "XYZ").to_matrix()
                P = [tuple(mid + e @ Vector((sx * d[0] / 2, sy * d[1] / 2, sz * d[2] / 2))) for sy in (-1, 1)
                     for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                big = d[0] > 1.5
                R.solid(P, QF, m, "012" if big else "0", cm if big else None, "rasmassa")
        for lod in "012":
            ob = R.mesh(f"{R.name}_LOD{lod}", [p for p in R.parts if lod in p[3]])
            print(f"{R.name} LOD{lod}: {sum(len(p.vertices) - 2 for p in ob.data.polygons)} trianglar")
        R.mesh(f"UTM_{R.name}", R.cols, True)["usage"] = "Building"
        R.mesh(f"UTM_{R.name}_FireGeo", R.cols, True)["usage"] = "FireGeo"


def export(path, names):
    for ob in bpy.context.scene.objects:
        ob.select_set(ob.name in names)
    import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
    riktning.vrid_scen(path)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, use_custom_props=True,
                             add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
