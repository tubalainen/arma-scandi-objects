r"""Bensinstation MACKAPÄR (2000-tal): fem egna modeller i Enfusion-koordinater (x öst, y upp, z norr, meter).

    blender.exe -b --factory-startup --python tools\bensin\bensin.py -- <fbx-mapp> <mats.json> <ut.json>

Butik (origo husets mitt, framsida söder), Skarmtak, Pump, Prisskylt, Plan. Materialnamnen har GUID-suffix
(mats.json från gen_bensin.py pre) så att Workbench kopplar dem direkt till våra .emat.
"""
import json, math, sys, collections
from pathlib import Path
import bmesh, bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent / "varor"))
from former import C, S, Former, inat, korsar, rundrekt, rundel  # noqa: E402

OUT, MATS, INFO = sys.argv[sys.argv.index("--") + 1:][:3]
MAT = json.load(open(MATS))
UVR = json.load(open(Path(__file__).with_name("grafik.json"))) | json.load(open(Path(__file__).with_name("reklam.json")))
GM = {"concrete": "concrete_1A05231C3FD1627A", "metal": "metal_CE9253778DD8FBDE", "wood": "wood_EA270CE454C419FD",
      "asphalt": "asphalt_roof_4D354EFA1F2688D2"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9",
       "door_int": "PRT_DOOR_INT_A_8E55D99EDC035CEA"}
B = lambda x, y, z: (x, z, y)
TILE = 2.0
bpy.ops.wm.read_factory_settings(use_empty=True)
info = {}


class Model:
    def __init__(s, name):
        s.name, s.boxes, s.quads, s.col, s.ops = name, [], [], [], []
        s.fr = Former()                          # rundade delar; former räknar z mot betraktaren framifrån, alltså -z här

    def box(s, x0, x1, y0, y1, z0, z1, mat, detail=False, col="metal"):
        """mat: ett namn eller dict {sida: namn, '*': namn}; sidor -x +x -y +y -z +z."""
        m = [mat] * 6 if isinstance(mat, str) else [mat.get(k, mat["*"]) for k in ("-x", "+x", "-y", "+y", "-z", "+z")]
        if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
            return
        s.boxes.append(((x0, y0, z0), (x1, y1, z1), m, detail))
        if col and not detail:
            s.col.append(((x0, y0, z0), (x1, y1, z1), GM[col]))

    def kol(s, x0, x1, y0, y1, z0, z1, col="metal"):
        """Bara kollider (den synliga formen är rundad och ligger i s.fr)."""
        s.col.append(((x0, y0, z0), (x1, y1, z1), GM[col]))

    def rundat(s, l):
        """De rundade delarna för en LOD som eget nät med färdiga normaler."""
        g = s.fr.g[l]
        namn = sorted(g)
        v, f, u, no, mi = [], [], [], [], []
        for k, m in enumerate(namn):
            P, F_, T_, N_ = g[m]
            n = len(v)
            v += [(x, -z, y) for x, y, z in P]
            no += [(x, -z, y) for x, y, z in N_]
            u += T_
            f += [tuple(n + i for i in q) for q in F_]
            mi += [k] * len(F_)
        me = bpy.data.meshes.new(f"rund{l}")
        me.from_pydata(v, [], f)
        for m in namn:
            me.materials.append(bpy.data.materials.get(MAT[m]) or bpy.data.materials.new(MAT[m]))
        me.polygons.foreach_set("material_index", mi)
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        ul = me.uv_layers.new(name="UVMap")
        ul.data.foreach_set("uv", [c for lo in me.loops for c in u[lo.vertex_index]])
        me.set_sharp_from_angle(angle=math.radians(50))
        assert not me.validate(verbose=False), (s.name, l)
        me.normals_split_custom_set([no[lo.vertex_index] for lo in me.loops])
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    def bild(s, x, y, z, w, h, yaw, ruta, mat="Grafik", sub=(0, 1), detail=False):
        """Platt grafik, mitt i (x, y, z), vänd åt kompassriktning yaw."""
        a = math.radians(yaw)
        n = (math.sin(a), math.cos(a))
        r = (-n[1], n[0])
        u0, v0, u1, v1 = UVR[ruta]
        u0, u1 = u0 + (u1 - u0) * sub[0], u0 + (u1 - u0) * sub[1]
        P = [(x + r[0] * p * w / 2, y + q * h / 2, z + r[1] * p * w / 2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.quads.append((P, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (n[0], 0, n[1]), mat, detail))

    def poly(s, P, n, mat, col=None):
        s.quads.append((P, [(p[0] / TILE, p[2] / TILE) for p in P], n, mat, False))
        if col:
            s.col.append((P, n, GM[col]))

    def wall(s, axis, c, t, u0, u1, v0, v1, ops, matfn, col="concrete"):
        H = [((o["x"] if axis == "x" else o["z"]) - o["w"] / 2, (o["x"] if axis == "x" else o["z"]) + o["w"] / 2,
              o["y"] - (0.01 if o["kind"] != "window" else 0), o["y"] + o["h"]) for o in ops]
        cuts = sorted({u0, u1, *[q for h in H for q in h[:2] if u0 < q < u1]})
        for a, b in zip(cuts, cuts[1:]):
            m = (a + b) / 2
            cur = v0
            for h0, h1 in sorted((h[2], h[3]) for h in H if h[0] <= m <= h[1]) + [(v1, v1)]:
                h0, h1 = min(max(h0, v0), v1), min(max(h1, v0), v1)
                if h0 > cur + 1e-4:
                    if axis == "x":
                        s.box(a, b, cur, h0, c - t / 2, c + t / 2, matfn, col=col)
                    else:
                        s.box(c - t / 2, c + t / 2, cur, h0, a, b, matfn, col=col)
                cur = max(cur, h1)

    def mesh(s, name, boxes, quads, names):
        me = bpy.data.meshes.new(name)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for m in names:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new("UVMap")

        def face(P, uv, n, mi):
            f = bm.faces.new([bm.verts.new(B(*p)) for p in P])
            f.material_index = mi
            for l, q in zip(f.loops, uv):
                l[uvl].uv = q
            f.normal_update()
            if f.normal.dot(Vector(B(*n))) < 0:
                f.normal_flip()
        for mn, mx, mats in boxes:
            (x0, y0, z0), (x1, y1, z1) = mn, mx
            for i, (P, n) in enumerate((([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
                                        ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0)),
                                        ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
                                        ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
                                        ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1)),
                                        ([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], (0, 0, 1)))):
                k = (2, 1) if i < 2 else ((0, 2) if i < 4 else (0, 1))
                face(P, [(p[k[0]] / TILE, p[k[1]] / TILE) for p in P], n, names.index(mats if isinstance(mats, str) else mats[i]))
        for P, uv, n, m in quads:
            face(P, uv, n, names.index(m))
        bm.normal_update()
        bm.to_mesh(me)
        bm.free()
        me.update()
        return ob

    def build(s):
        for o in list(bpy.context.scene.objects):
            bpy.data.objects.remove(o)
        used = sorted({MAT[m] for b in s.boxes for m in b[2]} | {MAT[q[3]] for q in s.quads})
        bx = lambda dt: [(b[0], b[1], [MAT[m] for m in b[2]]) for b in s.boxes if dt or not b[3]]
        qd = lambda dt: [(q[0], q[1], q[2], MAT[q[3]]) for q in s.quads if dt or not q[4]]
        rep = []
        for l, dt in ((0, True), (1, False), (2, False)):
            ob = s.mesh(f"{s.name}_LOD{l}", bx(dt), qd(dt), used)
            hits = coplanar(ob)
            rep.append(len(hits))
            if l == 0:
                for h in hits[:25]:
                    print("  CP", s.name, h)
            if s.fr.g[l]:
                r_ = s.rundat(l)
                bpy.ops.object.select_all(action="DESELECT")
                r_.select_set(True)
                ob.select_set(True)
                bpy.context.view_layer.objects.active = ob
                bpy.ops.object.join()
        cb = [c for c in s.col if len(c[0]) == 3 and not isinstance(c[0][0], tuple)]
        cp = [(c[0], [(0, 0)] * len(c[0]), c[1], c[2]) for c in s.col if isinstance(c[0][0], tuple)]
        for nm, us in ((f"UTM_{s.name}", "Building"), (f"UTM_{s.name}_FireGeo", "FireGeo")):
            s.mesh(nm, cb, cp, sorted(set(GM.values())))["usage"] = us
        for n, o in enumerate(s.ops, 1):
            x, y, z, w, h = o["x"], o["y"], o["z"], o["w"], o["h"]
            if o["ax"] == "x":
                P, nn = [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)], (0, 0, 1)
            else:
                P, nn = [(x, y, z - w / 2), (x, y, z + w / 2), (x, y + h, z + w / 2), (x, y + h, z - w / 2)], (1, 0, 0)
            m = PRT[o["kind"]]
            s.mesh(f"PRT_{n:02d}", [], [(P, [(0, 0), (1, 0), (1, 1), (0, 1)], nn, m)], [m])
        # hålkontroll: inget får ligga i ett fönster- eller dörrhål
        bl = 0
        for o in s.ops:
            u = o["x"] if o["ax"] == "x" else o["z"]
            c = o["z"] if o["ax"] == "x" else o["x"]
            for b in s.boxes:
                if b[2][0] == "Alu":
                    continue
                i, j = (0, 2) if o["ax"] == "x" else (2, 0)
                if (b[0][i] < u + o["w"] / 2 - .05 and b[1][i] > u - o["w"] / 2 + .05 and b[0][j] < c + .2 and b[1][j] > c - .2
                        and b[0][1] < o["y"] + o["h"] - .05 and b[1][1] > o["y"] + .05):
                    bl += 1
                    print("  HAL", s.name, o, b[:2])
        for o in bpy.context.scene.objects:
            o.select_set(True)
        import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
        riktning.vrid_scen(f"{OUT}/SO_Bensin_{s.name}.fbx")                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/SO_Bensin_{s.name}.fbx", use_selection=True, object_types={"MESH", "EMPTY"},
                                 use_custom_props=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True,
                                 global_scale=1.0, mesh_smooth_type="FACE")
        tris = sum(len(p.vertices) - 2 for p in bpy.data.objects[f"{s.name}_LOD0"].data.polygons)
        print(f"MODELL {s.name}: {tris} tri, material {len(used)}, COPLANAR {rep}, HAL_BLOCKERADE {bl}")
        info[s.name] = {"ops": s.ops, "tris": tris, "boxes": [(b[0], b[1]) for b in s.boxes if not b[3]]}


def coplanar(ob, tol=0.003):
    me, g, hits = ob.data, collections.defaultdict(list), []
    for p in me.polygons:
        if p.area > 1e-6:
            g[tuple(round(c, 3) + 0.0 for c in p.normal)].append((p.normal.dot(p.center), p))
    for it in g.values():
        it.sort(key=lambda t: t[0])
        for i, (d, a) in enumerate(it):
            A = [me.vertices[v].co for v in a.vertices]
            for d2, b in it[i + 1:]:
                if d2 - d > tol:
                    break
                Q = [me.vertices[v].co for v in b.vertices]
                ax = max(range(3), key=lambda k: abs(a.normal[k]))
                if all(min(max(v[k] for v in A), max(v[k] for v in Q)) - max(min(v[k] for v in A), min(v[k] for v in Q)) > .005
                       for k in range(3) if k != ax):
                    hits.append((me.materials[a.material_index].name[:18], me.materials[b.material_index].name[:18],
                                 tuple(round(x, 2) for x in a.center), tuple(round(x, 2) for x in b.center)))
    return hits


def ring(m, x0, x1, z0, z1, y0, y1, t, mat, col="metal"):
    """Ram: x0..x1, z0..z1 är yttermått, tjocklek t inåt."""
    m.box(x0, x1, y0, y1, z0, z0 + t, mat, col=col)
    m.box(x0, x1, y0, y1, z1 - t, z1, mat, col=col)
    m.box(x0, x0 + t, y0, y1, z0 + t, z1 - t, mat, col=col)
    m.box(x1 - t, x1, y0, y1, z0 + t, z1 - t, mat, col=col)


def band(m, x0, x1, z0, z1, y0, y1, logos):
    """Märkesband runt fyra sidor, 2 cm utanför; logotypen mitt på (bredd 8 x höjden)."""
    h, yc, e = y1 - y0, (y0 + y1) / 2, .02
    for yaw, ln, c in ((180, x1 - x0, ((x0 + x1) / 2, z0 - e)), (0, x1 - x0, ((x0 + x1) / 2, z1 + e)),
                       (270, z1 - z0, (x0 - e, (z0 + z1) / 2)), (90, z1 - z0, (x1 + e, (z0 + z1) / 2))):
        w = 8 * h if yaw in logos else 0
        if w:
            m.bild(c[0], yc, c[1], w, h, yaw, "band", "GrafikLjus")
        r = (ln - w) / (2 if w else 1)
        for sg in ((-1, 1) if w else (0,)):
            o = sg * (w / 2 + r / 2)
            dx, dz = (o, 0) if yaw in (0, 180) else (0, o)
            m.bild(c[0] + dx, yc, c[1] + dz, r, h, yaw, "band_tom", "GrafikLjus")


def takband(m, X_, Z_, y0, y1, r, logos, rt=.10, fram=0):
    """Rundat plåtband runt ett tak: rullade kanter, hörnradie r, märkesbandet följer hörnen, logotyper på de raka sidorna."""
    fo = rundrekt(-X_, X_, -Z_, Z_, r, r, r, r, 10)
    m.fr.prisma(fo, y0, y1, "Teal", rt=rt, rb=rt, lock=False)
    a, b = y0 + rt, y1 - rt
    u0, v0, u1, v1 = UVR["band_tom"]
    for l in (0, 1, 2):
        O = fo(l)
        O = O + O[:1]
        P = [(x + nx * .004, y, z + nz * .004) for x, z, nx, nz in O for y in (a, b)]
        N = [(nx, 0, nz) for x, z, nx, nz in O for _ in (0, 1)]
        T_ = [((u0 + u1) / 2, v) for _ in O for v in (v0, v1)]
        m.fr.add("GrafikLjus", P, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(len(O) - 1)], T_, l, N)
    for yaw in logos:
        c = {180: (fram, -Z_ - .009), 0: (0, Z_ + .009), 270: (-X_ - .009, 0), 90: (X_ + .009, 0)}[yaw]
        m.bild(c[0], (a + b) / 2, c[1], 8 * (b - a), b - a, yaw, "band", "GrafikLjus")
    return fo


def ringlock(m, fo, y, inne, rx, rz, mat, upp=True):
    """Vågrät yta mellan bandets kant (inne = hur långt in rundningen når) och en rektangel rx x rz innanför."""
    for l in (0, 1, 2):
        O = [(x - nx * inne, z - nz * inne) for x, z, nx, nz in fo(l)]
        O += O[:1]
        P = [q for x, z in O for q in ((x, y, z), (max(-rx, min(rx, x)), y, max(-rz, min(rz, z))))]
        F_ = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(O) - 1)]
        ut = []
        for f in F_:
            q = [P[i] for i in f]
            q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > 1e-5]
            if len(q) > 2:
                n = sum(q[i - 1][0] * q[i][2] - q[i][0] * q[i - 1][2] for i in range(len(q)))      # vridning i (x, z)
                if (n < 0) != upp:
                    q = q[::-1]
                m.fr.add(mat, q, [tuple(range(len(q)))], [(p[0] / TILE, p[2] / TILE) for p in q], l, [(0, 1 if upp else -1, 0)] * len(q))


def yta(m, fo, y, inne, mat, upp=True):
    """Hel vågrät yta innanför en kontur."""
    for l in (0, 1, 2):
        q = [(x - nx * inne, y, z - nz * inne) for (x, z, _, _), (nx, nz) in zip(fo(l), inat(fo(l)))]
        q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > 1e-5]
        assert not korsar(q), (mat, y)
        n = sum(q[i - 1][0] * q[i][2] - q[i][0] * q[i - 1][2] for i in range(len(q)))
        if (n < 0) != upp:
            q = q[::-1]
        m.fr.add(mat, q, [tuple(range(len(q)))], [(p[0] / TILE, p[2] / TILE) for p in q], l, [(0, 1 if upp else -1, 0)] * len(q))


def stupror(m, x, z, dx, dz, y1):
    """Stuprör på vägg: (dx, dz) pekar ut från väggen (z mot betraktaren framifrån)."""
    a = lambda d, y: (x + dx * d, y, z + dz * d)
    m.fr.slang([a(.0, y1), a(.06, y1 - .06), a(.075, y1 - .16), a(.075, .42), a(.10, .30), a(.18, .24)], .042, "Metall", 12, lods=(0, 1, 2))
    for y in (.9, 1.9, 2.9):
        q = a(.045, y)
        m.fr.box(q[0] - .055, q[0] + .055, y - .018, y + .018, q[2] - .055, q[2] + .055, "Metall", lods=(0,), rund=.006)


# ================================================================== BUTIK
m = Model("Butik")
F, X, Z, T = .15, 7.5, 5.5, .30
CEIL, SLABT, TOP = 3.45, 3.75, 4.42
zf, zb, zp, tp = -Z + T / 2, Z - T / 2, 1.90, .12


def op(kind, ax, x, y, z, w, h, prefab, yaw):
    m.ops.append(dict(kind=kind, ax=ax, x=x, y=y, z=z, w=w, h=h, prefab=prefab, yaw=yaw))
    return m.ops[-1]


front = [op("window", "x", x, F + .35, zf, 3.05, 2.40, "shopwin", 0) for x in (-5.6, -2.3, 4.5)]
front.append(op("door_ext", "x", 1.2, F, zf, 2.77, 3.17, "shopdoor", 180))
back = [op("door_ext", "x", -5.9, F, zb, 2.05, 2.47, "metaldoor", 0), op("window", "x", 2.0, F + .95, zb, 1.30, 1.42, "win", 180)]
part = [op("door_int", "x", x, F, zp, 1.42, 2.45, "intdoor", 0) for x in (-3.9, .6, 5.9)]
EXT = lambda side: {"*": "Tegel", {"s": "-z", "n": "+z", "v": "-x", "o": "+x"}[side]: "Tegel", {"s": "+z", "n": "-z", "v": "+x", "o": "-x"}[side]: "Vagg"}
PLI = {"*": "Betong"}
for y0, y1, pl in ((-.5, F, True), (F, TOP, False)):
    m.wall("x", zf, T, -X, X, y0, y1, front, PLI if pl else EXT("s"))
    m.wall("x", zb, T, -X, X, y0, y1, back, PLI if pl else EXT("n"))
    m.wall("z", -X + T / 2, T, -Z + T, Z - T, y0, y1, [], PLI if pl else EXT("v"))
    m.wall("z", X - T / 2, T, -Z + T, Z - T, y0, y1, [], PLI if pl else EXT("o"))
for o in front[:3]:                      # egna karmar i ljus aluminium, vanilla-glas läggs som barn (gen_bensin.py)
    x, y = o["x"], o["y"]
    for a, b, c, d in ((-1.525, 1.525, 0, .13), (-1.525, 1.525, 1.71, 1.82), (-1.525, 1.525, 2.33, 2.40), (-1.525, -1.43, .13, 1.71), (1.43, 1.525, .13, 1.71),
                       (-1.525, -1.43, 1.82, 2.33), (1.43, 1.525, 1.82, 2.33), (-.05, .05, 1.82, 2.33)):
        m.box(x + a, x + b, y + c, y + d, zf - .045, zf + .045, "Alu")
xi, zi = X - T, Z - T
m.box(-xi, xi, F - .3, F, -zi, zi, {"*": "Betong", "+y": "Golv"}, col="concrete")
m.box(-xi, xi, CEIL, SLABT, -zi, zi, {"*": "Vagg", "-y": "Innertak", "+y": "Tak"}, col="concrete")
m.wall("x", zp, tp, -xi, xi, F, CEIL, part, "Vagg")
for x in (-.56, 4.54):
    m.wall("z", x, tp, zp + tp / 2, zi, F, CEIL, [], "Vagg")
# krönplåt, rundat takband
ring(m, -X - .04, X + .04, -Z - .04, Z + .04, TOP, TOP + .05, T + .08, "Metall")
fo = takband(m, X + .30, Z + .30, 3.50, 4.40, .60, (180, 90, 270), fram=-3.9)                # namnet till vänster om entrétaket
ringlock(m, fo, 4.40, .10, X, Z, "Teal")
ringlock(m, fo, 3.50, .10, X - .01, Z - .01, "Undertak", False)
m.kol(-X - .28, X + .28, 3.52, 4.38, -Z - .28, -Z)
m.kol(-X - .28, X + .28, 3.52, 4.38, Z, Z + .28)
m.kol(-X - .28, -X, 3.52, 4.38, -Z, Z)
m.kol(X, X + .28, 3.52, 4.38, -Z, Z)
# gångbana framför entrén (rundad kantsten) och platta vid varuintaget
m.fr.prisma(rundrekt(-X - .4, X + .4, Z - .01, Z + 1.8, .7, .7), -.5, F, "Betong", rt=.025)
m.kol(-X - .4, X + .4, -.5, F, -Z - 1.8, -Z, "concrete")
m.box(-7.2, -4.6, -.5, F, Z, Z + 1.5, "Betong", col="concrete")
f_ = m.fr
# murade pelare i hörnen och mellan fönstren, sockel
for x0, x1 in ((-X - .06, -7.17), (7.17, X + .06), (6.07, 6.37), (2.62, 2.93)):
    f_.box(x0, x1, -.5, 3.505, Z, Z + .065, "Tegel", rund=.004, utan="-z -y +y")
for sx in (-1, 1):
    for z0, z1 in ((Z - .33, Z + .06), (-Z - .06, -Z + .33)) + (((-1.95, -1.62),) if sx < 0 else ()):
        x0, x1 = sorted((sx * X, sx * (X + .06)))
        f_.box(x0, x1, -.5, 3.505, z0, z1, "Tegel", rund=.004, utan="-y +y " + ("+x" if sx < 0 else "-x"))
for x0, x1 in ((-X - .06, -7.17), (7.17, X + .06), (.35, .75)):
    f_.box(x0, x1, -.5, 3.505, -Z - .065, -Z, "Tegel", rund=.004, utan="+z -y +y")
for x0, x1 in ((-7.16, -.20), (2.60, 7.16)):
    f_.box(x0, x1, F, F + .13, Z, Z + .022, "Betong", utan="-z -y", rund=.008)
# träpanel på väggen intill entrén
for x0, x1 in ((-.755, -.205),):
    n = 5
    w = (x1 - x0) / n
    for k in range(n):
        f_.box(x0 + w * k + .005, x0 + w * (k + 1) - .005, F + .14, 3.505, Z, Z + .026, "Tra", rund=.006, utan="-z")
# fönster: bleck, omfattning, spröjsens täcklister
for o in front[:3]:
    x, y = o["x"], o["y"]
    f_.box(x - 1.60, x + 1.60, y - .035, y - .004, Z - .10, Z + .075, "Metall", rund=.010)
    for x0, x1, y0, y1 in ((x - 1.585, x - 1.50, y, y + 2.45), (x + 1.50, x + 1.585, y, y + 2.45), (x - 1.585, x + 1.585, y + 2.385, y + 2.47)):
        f_.box(x0, x1, y0, y1, Z - .11, Z + .022, "Alu", rund=.008)
# entrétak: rundad framkant, gul kant, två smala stolpar
e = rundrekt(-.55, 2.95, Z + .02, Z + 1.55, .75, .75, 0, 0, 10)
f_.prisma(e, 3.34, 3.47, "Teal", rt=.03, rb=.02, lock=True)
f_.prisma(rundrekt(-.556, 2.956, Z + .026, Z + 1.556, .756, .756, 0, 0, 10), 3.375, 3.405, "Gul", lock=False)
yta(m, e, 3.34, .02, "Undertak", False)
m.kol(-.55, 2.95, 3.34, 3.47, -Z - 1.55, -Z)
for x in (-.38, 2.78):
    f_.svarva(x, F, Z + 1.22, [(.085, 0), (.085, .012), (.040, .025), (.038, 3.13), (.038, 3.20)], "Krom", 16)
    m.kol(x - .04, x + .04, F, 3.34, -Z - 1.26, -Z - 1.18)
for x in (.35, 2.05):                                                      # runda armaturer under entrétaket
    f_.svarva(x, 3.305, Z + .85, [(.001, 0), (.10, .003), (.115, .014), (.115, .036)], "VitInne", 20, lods=(0, 1))
# stuprör
for x, z, dx, dz in ((X + .0, Z - .75, 1, 0), (-X, Z - .75, -1, 0), (7.0, -Z, 0, -1), (-4.2, -Z, 0, -1)):
    stupror(m, x, z, dx, dz, 3.52)
# bakfasad och gavlar: dörrtak, lampor, ventilgaller, elskåp
for x, w in ((-5.9, 2.6),):
    m.box(x - w / 2, x + w / 2, 2.80, 2.86, Z, Z + .95, "Metall")
def vagglampa(x, y, z, dx, dz):
    """Oval väggarmatur."""
    f_.svarva(x + dx * .06, y - .075, z + dz * .06, [(.001, 0), (.055, .008), (.082, .045), (.086, .085), (.07, .13), (.04, .15), (.001, .155)], "VitInne", 18, lods=(0, 1))
    a_ = (.03, .10) if dx else (.10, .03)
    f_.box(x - a_[0], x + a_[0], y - .10, y + .10, z - a_[1], z + a_[1], "Mork", lods=(0, 1), rund=.012)
for x, y, z, dx, dz in ((-4.65, 2.45, -Z, 0, -1), (3.2, 2.7, -Z, 0, -1), (X, 2.75, 2.9, 1, 0), (-X, 2.75, .6, -1, 0)):
    vagglampa(x, y, z, dx, dz)
for x, z, sx in ((X, -2.2, 1), (-X, -3.2, -1), (-X, 3.0, -1)):              # ventilgaller
    x0, x1 = sorted((x, x + sx * .03))
    f_.box(x0, x1, 2.55, 2.95, z - .25, z + .25, "Metall", rund=.008, lods=(0, 1))
    for k in range(6):
        a0, a1 = sorted((x + sx * .03, x + sx * .042))
        f_.box(a0, a1, 2.59 + k * .055, 2.62 + k * .055, z - .22, z + .22, "Mork", rund=0, lods=(0,))
f_.box(-X - .20, -X, .75, 1.75, -4.4, -3.7, "PlatVit", rund=.02, utan="+x")   # elskåp på västra gaveln
f_.slang([(-X - .06, 1.74, -4.05), (-X - .06, 3.5, -4.05)], .022, "Metall", 8, lods=(0, 1))
m.kol(-X - .20, -X, .75, 1.75, 3.7, 4.4)
# taket: ventilation, rundade huvar, kylaggregat med fläktar, antenn
f_.box(-3.2, -1.6, SLABT, SLABT + .9, -2.2, -1.0, "Metall", rund=.05)
m.kol(-3.2, -1.6, SLABT, SLABT + .9, 1.0, 2.2)
for x in (-2.8, -2.0):
    f_.svarva(x, SLABT + .89, -1.6, [(.33, 0), (.33, .07), (.30, .09), (.28, .05), (.001, .05)], "Mork", 24)
for x, z, r in ((3.0, -3.4, .14), (5.9, -3.6, .14), (5.6, 2.8, .20), (4.9, 2.8, .10)):
    f_.svarva(x, SLABT, z, [(r * 1.5, 0), (r, .10), (r, .62), (r * 1.7, .66), (r * 1.75, .74), (r * .9, .92), (.001, .97)], "Metall", 20)
f_.slang([(-6.2, SLABT, -3.8), (-6.2, SLABT + 2.7, -3.8)], .022, "Metall", 8, lods=(0, 1))
for k in range(5):
    f_.slang([(-6.2 - .30 + .03 * k, SLABT + 2.0 + .13 * k, -3.8), (-6.2 + .30 - .03 * k, SLABT + 2.0 + .13 * k, -3.8)], .007, "Metall", 5, lods=(0, 1))
m.bild(-.48, F + 1.5, -Z - .0425, .28, .364, 180, "s_oppet")
f_.box(-.635, -.325, F + 1.303, F + 1.697, Z + .02, Z + .040, "Alu", rund=.006)

# --- inredningen är egna modeller med varor i 3D: varor\inredning.py, platserna i varor\plats.py
# kassaskylt i taket
m.box(2.05, 3.15, 2.72, 3.17, -.23, -.17, "Teal")
for x in (2.20, 2.98):
    m.box(x, x + .02, 3.17, CEIL, -.21, -.19, "Metall", True)
m.bild(2.60, 2.945, -.25, 1.08, .43, 180, "s_kassa", "GrafikLjus")
m.bild(2.60, 2.945, -.15, 1.08, .43, 0, "s_kassa", "GrafikLjus")
m.bild(xi - .02, F + 2.10, -2.8, 1.9, 1.04, 270, "meny", "GrafikLjus")
# dörrskyltar och glesare information
for x, r, w in ((-3.9, "s_lager", .5), (.6, "s_personal", .6), (5.9, "s_wc", .5)):
    m.bild(x, F + 2.76, zp - tp / 2 - .015, w, w * .5 if r != "s_personal" else w * .41, 180, r)
m.bild(X + .015, F + 1.75, -2.6, .55, .356, 90, "s_gasol")
# reklamaffischer (A1) från järnvägsstationen och butiken: (x, höjd över golv, z, vändning, motiv)
AFF = [(-6.3, 2.5, 1.834, 180, "TimmerTage"), (-5.4, 2.5, 1.834, 180, "Bergvall"), (-2.70, 2.5, 1.834, 180, "Tallfon"), (-.70, 2.5, 1.834, 180, "Tuffsing"),
       (-7.194, 1.55, .82, 90, "Myggfritt"), (7.194, 2.15, -4.4, 270, "bullar"), (7.194, 1.95, -1.4, 270, "Algkaffe"), (7.194, 1.65, -.5, 270, "Polarglass"),
       (7.194, 1.65, .16, 270, "Lingona"), (6.62, 2.55, -5.194, 0, "falukorv"),
       (3.35, 1.6, 5.194, 180, "kaffe"), (4.606, 1.6, 2.9, 90, "Bavertand"), (-5.6, 1.6, 1.966, 0, "TimmerTage"), (-.626, 2.35, 3.3, 270, "Bergvall"),
       (X + .006, 1.55, -.7, 90, "Polarglass"), (X + .006, 1.55, .1, 90, "Lingona"), (X + .006, 1.55, .9, 90, "Bergvall")]
for x, h, z, yw, r in AFF:
    m.bild(x, F + h, z, .594, .84, yw, "r_" + r, "Reklam")
# ställ för gasol på östra gaveln
m.box(X + .02, X + .72, -.5, .06, -3.5, -1.7, "Betong", col="concrete")
for z in (-3.48, -1.74):
    m.box(X + .02, X + .70, .06, 1.45, z, z + .02, "Metall")
m.box(X + .02, X + .72, 1.45, 1.49, -3.5, -1.7, "Metall")
for k in range(3):
    m.box(X + .69, X + .71, .3 + k * .45, .33 + k * .45, -3.46, -1.74, "Metall")
m.build()

# ================================================================== SKÄRMTAK
m = Model("Skarmtak")
Y0, Y1 = 4.7, 5.6
f_ = m.fr
fo = takband(m, 8.0, 4.5, Y0, Y1, 1.1, (0, 90, 180, 270), .12)
yta(m, fo, Y0 + .012, .10, "Undertak", False)
yta(m, fo, Y1 - .012, .10, "Tak")
m.kol(-7.95, 7.95, Y0 + .02, Y1 - .02, -4.45, 4.45)
nr = 0
for xc in (-4, 4):
    o = rundrekt(xc - 2.9, xc + 2.9, -.62, .62, .6, .6, .6, .6, 10)
    f_.prisma(o, -.5, .15, "Betong", rt=.03)
    o = rundrekt(xc - 2.92, xc + 2.92, -.64, .64, .62, .62, .62, .62, 10)
    f_.prisma(o, .03, .10, "Gul", lock=False)
    m.kol(xc - 2.8, xc + 2.8, -.5, .15, -.6, .6, "concrete")
    # servicestolpe: papper, hink med vindrutetvätt
    f_.prisma(rundrekt(xc - .17, xc + .17, -.13, .13, .06, .06, .06, .06, 6), .15, 1.18, "Teal", rt=.03)
    f_.box(xc - .13, xc + .13, .80, 1.10, .12, .20, "PlatVit", rund=.02)
    f_.box(xc - .10, xc + .10, .835, .85, .19, .204, "Mork", lods=(0,), rund=0)
    f_.svarva(xc, .42, .25, [(.085, 0), (.105, .24), (.112, .25), (.100, .245), (.095, .18), (.001, .18)], "Mork", 18, lods=(0, 1))
    f_.slang([(xc - .02, .60, .27), (xc + .05, .95, .25)], .009, "Alu", 6, lods=(0, 1))
    f_.box(xc - .06, xc + .16, .94, .97, .235, .265, "Gummi", lods=(0, 1), rund=.006)
    m.kol(xc - .17, xc + .17, .15, 1.18, -.25, .13)
    for sg in (-1, 1):
        nr += 1
        x = xc + sg * 2.15
        f_.svarva(x, .15, 0, [(.17, 0), (.17, 4.30), (.20, 4.42), (.27, 4.50), (.30, 4.56)], "PlatVit", 24)
        q_ = (.045,) * 4
        f_.prisma(rundrekt(x - .25, x + .25, -.25, .25, *q_, 5), .14, 1.08, "Tegel", lock=False)          # murad fot i butikens tegel
        f_.prisma(rundrekt(x - .275, x + .275, -.275, .275, .06, .06, .06, .06, 5), 1.08, 1.14, "Betong", rt=.02, botten=True)
        m.kol(x - .25, x + .25, .15, 1.13, -.25, .25)
        m.kol(x - .16, x + .16, .15, Y0 + .02, -.16, .16)
        for yw, z in ((180, -.190), (0, .190)):
            m.bild(x, 2.75, z, .26, .26, yw, f"nr{nr}", "GrafikLjus")
            m.bild(x, 2.05, z, .26, .211, yw, "s_rok")
        for y, h in ((2.75, .15), (2.05, .125)):
            f_.box(x - .15, x + .15, y - h, y + h, -.183, .183, "Alu", rund=.008)
        px = xc + sg * 2.62
        for z in (-.36, .36):                                              # påkörningsskydd: rör med kupol och svarta ringar
            f_.svarva(px, .15, z, [(.062, 0), (.062, .84), (.055, .885), (.034, .915), (.001, .926)], "Gul", 18)
            for y in (.50, .68):
                f_.svarva(px, .15 + y, z, [(.0655, 0), (.0655, .07)], "Mork", 18, lods=(0, 1))
            m.kol(px - .06, px + .06, .15, 1.07, z - .06, z + .06)
f_.slang([(-4 - 2.15 + .19, 4.55, .05), (-4 - 2.15 + .19, 1.10, .05)], .032, "Metall", 10, lods=(0, 1))      # rakt ner genom betonghatten, inne i den murade foten
m.build()

# ================================================================== PUMP
m = Model("Pump")
f_ = m.fr
f_.prisma(rundrekt(-.47, .47, -.28, .28, .06, .06, .06, .06, 6), 0, .08, "Gummi", rt=.015)
f_.prisma(rundrekt(-.45, .45, -.25, .25, .045, .045, .045, .045, 6), .08, 2.0, "PlatVit", lock=False)
f_.prisma(rundrekt(-.50, .50, -.31, .31, .10, .10, .10, .10, 8), 1.97, 2.16, "Teal", rt=.06, rb=.02, botten=True)
f_.prisma(rundrekt(-.505, .505, -.315, .315, .105, .105, .105, .105, 8), 2.02, 2.045, "Gul", lock=False)
m.kol(-.47, .47, 0, 2.14, -.28, .28)
for yw, z in ((180, -.256), (0, .256)):
    m.bild(0, 1.03, z, .80, .80 * 1.97 / .89, yw, "pump")
for sg in (-1, 1):                                                        # sidor: tealfärgad panel, munstycken i hållare, hängande slangar
    a, b = sorted((sg * .445, sg * .457))
    f_.box(a, b, .14, 1.93, -.20, .20, "Teal", rund=.004)
    for z in (-.10, .10):                                                 # z mot betraktaren; spelets munstycke sitter i ritningens (-x, -z) = här z +
        a, b = sorted((sg * .455, sg * .525))
        f_.box(a, b, .98, 1.34, z - .055, z + .055, "Mork", rund=.02)
        eget = not (sg < 0 and z > 0)
        if eget:
            f_.lut = (sg * .555, 1.20, z, 0, 0)
            f_.box(-.028, .028, -.10, .09, -.022, .022, "Mork", rund=.014)
            f_.lut = None
            f_.slang([(sg * .555, 1.27, z), (sg * .60, 1.33, z), (sg * .67, 1.335, z), (sg * .73, 1.29, z)], .013, "Alu", 8)
            f_.slang([(sg * .582, 1.24, z), (sg * .62, 1.20, z), (sg * .61, 1.13, z), (sg * .575, 1.11, z)], .006, "Mork", 6, lods=(0,))
        y0_ = 1.10 if eget else 1.05
        P = []
        for k in range(17):                                               # slangen: upp till toppen, bukt nertill, tillbaka till munstycket
            t = k / 16
            y = 1.93 * (1 - t) ** 3 + 3 * .15 * (1 - t) ** 2 * t + 3 * -.32 * (1 - t) * t ** 2 + y0_ * t ** 3
            u_ = sg * (.47 + .16 * math.sin(math.pi * t) + .075 * t)
            P.append((u_, y, z + (.055 if z > 0 else -.055) * (1 - t) ** 2))
        f_.slang(P, .014, "Gummi", 8, lods=(0, 1, 2))
        f_.svarva(P[0][0], 1.90, P[0][2], [(.022, 0), (.026, .05), (.022, .09)], "Alu", 10, lods=(0,))
m.build()

# ================================================================== PRISSKYLT
m = Model("Prisskylt")
f_ = m.fr
f_.prisma(rundrekt(-1.42, 1.42, -.60, .60, .5, .5, .5, .5, 10), -.5, .52, "Tegel", lock=False)      # murad sockel i butikens tegel
f_.prisma(rundrekt(-1.47, 1.47, -.65, .65, .55, .55, .55, .55, 10), .52, .60, "Betong", rt=.025, botten=True)
m.kol(-1.42, 1.42, -.5, .60, -.60, .60, "concrete")
for x in (-.72, .72):                                                     # två rör med fläns bär skylten
    f_.svarva(x, .59, 0, [(.20, 0), (.20, .03), (.115, .05), (.115, .93)], "Metall", 24)
    m.kol(x - .11, x + .11, .24, 1.5, -.11, .11)
o = rundrekt(-1.16, 1.16, -.21, .21, .18, .18, .18, .18, 10)
f_.prisma(o, 1.42, 6.02, "Teal", rb=.05, lock=False, botten=True)
m.kol(-1.14, 1.14, 1.42, 6.2, -.20, .20)
for yw, z in ((180, -.2135), (0, .2135)):
    m.bild(0, 3.72, z, 1.92, 4.40, yw, "pris", "GrafikLjus")
for l, n in ((0, 24), (1, 12), (2, 6)):                                   # svängd topp i teal med gul list
    B_ = [(-1.16 + 2.32 * k / n, 6.02 + .30 * math.sin(math.pi * k / n) ** .8) for k in range(n + 1)]
    for z, nz in ((.21, 1), (-.21, -1)):
        q = [(x, y, z) for x, y in B_] + [(1.16 - .0, 6.0, z), (-1.16, 6.0, z)]
        q = q[::-1] if nz > 0 else q
        f_.add("Teal", q, [tuple(range(len(q)))], [(p[0] / TILE, p[1] / TILE) for p in q], l, [(0, 0, nz)] * len(q))
    P = [(x, y + d, z) for x, y in B_ for z, d in ((-.235, .0), (.235, .0), (.235, .05), (-.235, .05))]
    N = []
    for k in range(n + 1):
        a_, b_ = B_[max(0, k - 1)], B_[min(n, k + 1)]
        L_ = math.dist(a_, b_)
        N.append((-(b_[1] - a_[1]) / L_, (b_[0] - a_[0]) / L_, 0))
    for i0, i1, sida in ((3, 2, "upp"), (1, 0, "ner"), (2, 1, "fram"), (0, 3, "bak")):
        Q_ = [P[4 * k + i] for k in range(n + 1) for i in (i0, i1)]
        no = [{"upp": N[k], "ner": tuple(-c for c in N[k]), "fram": (0, 0, 1), "bak": (0, 0, -1)}[sida] for k in range(n + 1) for _ in (0, 1)]
        f_.add("Gul", Q_, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], [(p[0] / TILE, p[2] / TILE) for p in Q_], l, no)
m.build()

# ================================================================== PLAN (asfalt, linjer, luft och vatten)
m = Model("Plan")
A = .04
# material (mats.json), x, z, sida, vridning, höjd över asfalten: aldrig samma höjd där två möts
DEK = [("OljaM", -7.6, -13.0, 1.3, 40, .008), ("OljaS", -7.3, -15.6, .7, 80, .008), ("OljaL", .5, -12.6, 2.0, 15, .008), ("OljaS", 7.5, -14.2, .7, 200, .008),
       ("OljaM", 11.0, -1.9, 1.3, 120, .008), ("Bensin1", -9.9, -13.5, 1.6, 30, .008), ("Bensin2", 7.4, -12.2, 1.6, 100, .008), ("Spricka1", -9.0, -19.0, 3.0, 20, .008),
       ("Spricka3", 6.6, -18.8, 3.2, 70, .008), ("Lagning", 2.9, -9.3, 1.7, 0, .008), ("Brunn", -2.0, -9.0, .8, 0, .008), ("OljaM", 5.6, 7.3, 1.3, 10, .008),
       ("Smuts", 1.0, 7.4, 2.6, 45, .008), ("Spricka1", 11.2, 6.9, 2.6, 130, .008)]
x0, x1, z0, z1, k = -13.5, 13.5, -21.5, 9.0, .6
m.box(x0, x1, -.5, A, z0, z1, "Asfalt", col="asphalt")
lo = -.03
c = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
e = [(x0 - k, z0 - k), (x1 + k, z0 - k), (x1 + k, z1 + k), (x0 - k, z1 + k)]
for i in range(4):
    j = (i + 1) % 4
    m.poly([(c[i][0], A, c[i][1]), (c[j][0], A, c[j][1]), (e[j][0], lo, e[j][1]), (e[i][0], lo, e[i][1])], (0, 1, 0), "Asfalt", "asphalt")
for q in range(5):                       # parkering öster om butiken
    z = -4.5 + q * 2.6
    m.box(9.0, 13.2, A, A + .012, z - .05, z + .05, "Linje", col=None)
for x in (-9.0, 9.0):                    # körriktning
    for zz in (-17.0, -11.0):
        m.box(x - .9, x + .5, A, A + .012, zz - .07, zz + .07, "Linje", col=None)
        s_ = 1 if zz > -14 else -1
        m.poly([(x + s_ * .5 - (0 if s_ > 0 else .4), A + .012, zz - .3), (x + s_ * .5 - (0 if s_ > 0 else .4), A + .012, zz + .3),
                (x + s_ * 1.1 - (0 if s_ > 0 else .4), A + .012, zz)], (0, 1, 0), "Linje")
for n, x, z, w, yw, h in DEK:            # slitage: platta rutor med spelets egna dekalmaterial
    a = math.radians(yw)
    P = [(x + w / 2 * (p * math.cos(a) + q * math.sin(a)), A + h, z + w / 2 * (q * math.cos(a) - p * math.sin(a))) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.quads.append((P, [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0), n, False))
f_ = m.fr
f_.prisma(rundrekt(9.55, 10.65, 8.2, 9.2, .3, .3, .3, .3, 8), -.45, .16, "Betong", rt=.03)
m.kol(9.6, 10.6, -.45, .16, -9.1, -8.3, "concrete")
f_.prisma(rundrekt(9.80, 10.40, 8.485, 8.915, .06, .06, .06, .06, 8), .16, 1.62, "Teal", rt=.06)
m.kol(9.82, 10.38, .16, 1.60, -8.9, -8.5)
for k in range(4):                                                        # luftslang i varv på en krok
    f_.slang([(10.43 + .012 * k, .80 + (.20 + .012 * k) * C(2 * math.pi * q / 20), 8.70 + (.17 + .01 * k) * S(2 * math.pi * q / 20)) for q in range(21)], .011, "Gummi", 6)
f_.box(10.39, 10.50, .97, 1.01, 8.66, 8.74, "Mork", rund=.01)
for yw, z in ((180, -8.915), (0, -8.485)):
    m.bild(10.1, 1.22, z + (.008 if yw == 0 else -.008), .46, .46, yw, "s_luft")      # utanför höljet: i samma plan flimrade skylten
    m.box(9.95, 10.25, .55, .85, *sorted((z + (-.006 if yw == 0 else .006), z + (.03 if yw == 0 else -.03))), "Mork", True)
m.build()
info["Butik"]["affischer"] = AFF

# =================================================================== ruiner (det som ligger kvar när huset, taket eller skylten rivs)
import random
R = random.Random(7)


def tilt(m, c, d, yaw, pitch, roll, mat, col="concrete", bild=None):
    """Vriden låda; c = mitt, d = mått. bild = (ruta, material) på ovansidan (+y)."""
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)

    def t(v):
        x, y, z = v
        x, y = x * cr - y * sr, x * sr + y * cr
        y, z = y * cp - z * sp, y * sp + z * cp
        return x * cy + z * sy, y, -x * sy + z * cy
    a, b, e = (q / 2 for q in d)
    for n, P in (((-1, 0, 0), [(-a, -b, -e), (-a, -b, e), (-a, b, e), (-a, b, -e)]), ((1, 0, 0), [(a, -b, -e), (a, -b, e), (a, b, e), (a, b, -e)]),
                 ((0, -1, 0), [(-a, -b, -e), (a, -b, -e), (a, -b, e), (-a, -b, e)]), ((0, 1, 0), [(-a, b, -e), (a, b, -e), (a, b, e), (-a, b, e)]),
                 ((0, 0, -1), [(-a, -b, -e), (a, -b, -e), (a, b, -e), (-a, b, -e)]), ((0, 0, 1), [(-a, -b, e), (a, -b, e), (a, b, e), (-a, b, e)])):
        W = [tuple(c[i] + v[i] for i in range(3)) for v in map(t, P)]
        k = [i for i in range(3) if n[i] == 0]
        sida = ("-" if min(n) < 0 else "+") + "xyz"[[i for i in range(3) if n[i]][0]]
        uv, mt = [(v[k[0]] / TILE, v[k[1]] / TILE) for v in P], mat if isinstance(mat, str) else mat.get(sida, mat["*"])
        if bild and n == (0, 1, 0):
            u0, v0, u1, v1 = UVR[bild[0]]
            uv, mt = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], bild[1]
        m.quads.append((W, uv, t(n), mt, False))
        m.col.append((W, t(n), GM[col]))


def rest(m, axis, c, u0, u1, t, y0, lo, hi, hal, mat):
    """Avbruten vägg: ojämna stumpar, lägre där det fanns fönster och dörrar."""
    u, h = u0, hi
    while u < u1 - .01:
        w = min(R.uniform(.35, .75), u1 - u)
        h = max(lo, min(hi, h + R.uniform(-.6, .55)))
        q = h
        for a, b, top in hal:
            if u < b and u + w > a:
                q = min(q, top)
        if q > .02:
            m.box(*((u, u + w, y0, y0 + q, c - t / 2, c + t / 2) if axis == "x" else (c - t / 2, c + t / 2, y0, y0 + q, u, u + w)), mat, col="concrete")
        u += w


r = Model("Butik_Ruin")
r.box(-7.5, 7.5, -.5, F, -5.5, 5.5, {"+y": "Golv", "*": "Betong"}, col="concrete")
r.box(-7.9, 7.9, -.5, F - .005, -7.3, -5.505, "Betong", col="concrete")
r.box(-7.2, -4.6, -.5, F - .005, 5.505, 7.0, "Betong", col="concrete")
fr, ba = ([(o["x"] - o["w"] / 2, o["x"] + o["w"] / 2, .33 if o["kind"] == "window" and o["z"] < 0 else (.9 if o["kind"] == "window" else 0))
           for o in info["Butik"]["ops"] if (o["z"] < -5 if s_ < 0 else o["z"] > 5)] for s_ in (-1, 1))
rest(r, "x", -5.35, -7.2, 7.2, .3, F, .3, 2.3, fr, {"*": "Betong", "-z": "Tegel", "+z": "Vagg"})
rest(r, "x", 5.35, -7.2, 7.2, .3, F, .5, 2.7, ba, {"*": "Betong", "+z": "Tegel", "-z": "Vagg"})
rest(r, "z", -7.35, -5.5, 5.5, .3, F, .4, 2.6, [], {"*": "Betong", "-x": "Tegel", "+x": "Vagg"})
rest(r, "z", 7.35, -5.5, 5.5, .3, F, .4, 2.6, [], {"*": "Betong", "+x": "Tegel", "-x": "Vagg"})
rest(r, "x", 1.90, -7.15, 7.15, .12, F, .1, 1.5, [(-4.61, -3.19, 0), (-.11, 1.31, 0), (5.19, 6.61, 0)], {"*": "Betong", "-z": "Vagg", "+z": "Vagg"})
for _ in range(9):
    tilt(r, (R.uniform(-5, 5), F + R.uniform(.4, .8), R.uniform(-3.4, 3.4)), (R.uniform(2.4, 4.4), .22, R.uniform(2, 3.4)), R.uniform(0, 6.3), R.uniform(-.25, .25), R.uniform(-.25, .25), {"*": "Betong", "+y": "Tak"})
for _ in range(12):
    tilt(r, (R.uniform(-5, 5), F + R.uniform(.5, 1.2), R.uniform(-3.4, 3.4)), (R.uniform(2, 4), .14, .14), R.uniform(0, 6.3), R.uniform(-.2, .2), R.uniform(-.4, .4), "Metall", "metal")
for _ in range(95):
    k = R.uniform(.12, .55)
    if R.random() < .5:
        x, z = R.uniform(-8.3, 8.3), R.choice((-1, 1)) * R.uniform(5.7, 7.6)
    else:
        x, z = R.uniform(-6.9, 6.9), R.uniform(-4.9, 4.9)
    tilt(r, (x, (F if abs(z) < 5.5 else .04) + k * .18, z), (k, k * .5, k * .7), R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.5, .5), R.choice(("Vagg", "Betong", "Betong", "Tak", "Mork")))
tilt(r, (1.0, F + .55, -6.5), (6.3, .10, .84), .10, .55, .06, "Teal", "metal", ("band", "Grafik"))
tilt(r, (-4.6, F + .45, -1.6), (2.6, .5, .7), .7, .2, .5, "Mork", "metal", ("gondol_a", "Grafik"))
r.build()

r = Model("Skarmtak_Ruin")
for x in (-4, 4):
    r.box(x - 2.6, x + 2.6, -.5, .15, -.55, .55, "Betong", col="concrete")
    for dx, h in ((-2.15, R.uniform(.6, 1.4)), (2.15, R.uniform(.5, 1.0))):
        r.box(x + dx - .15, x + dx + .15, .13, .15 + h, -.15, .15, "PlatVit")
tilt(r, (-3.9, 2.62, .2), (7.4, .55, 8.4), .05, .50, .03, {"*": "Teal", "-y": "Undertak", "+y": "Tak"}, "metal")
tilt(r, (4.1, 2.66, -.2), (7.4, .55, 8.2), -.06, -.52, -.03, {"*": "Teal", "-y": "Undertak", "+y": "Tak"}, "metal")
tilt(r, (4.5, .55, -5.9), (7.6, .10, 1.01), .08, .7, .05, "Teal", "metal", ("band", "Grafik"))
for _ in range(16):
    tilt(r, (R.uniform(-8, 8), R.uniform(.12, .3), R.choice((-1, 1)) * R.uniform(4.4, 6)), (R.uniform(.4, 1.8), .06, R.uniform(.1, .5)), R.uniform(0, 6.3), R.uniform(-.2, .2), R.uniform(-.2, .2), R.choice(("PlatVit", "Teal", "Metall")), "metal")
r.build()

r = Model("Prisskylt_Ruin")
r.box(-1.4, 1.4, -.5, .20, -.58, .58, "Tegel", col="concrete")
r.box(-.9, .9, .18, .75, -.13, .13, "Metall")
tilt(r, (.15, .42, 3.1), (1.98, .32, 4.7), .10, -.03, .06, "Teal", "metal", ("pris", "Grafik"))
r.build()
json.dump(info, open(INFO, "w"), indent=1)
print("BENSIN OK")
