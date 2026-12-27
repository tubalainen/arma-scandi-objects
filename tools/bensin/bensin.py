r"""Bensinstation MACKAPÄR (2000-tal): fem egna modeller i Enfusion-koordinater (x öst, y upp, z norr, meter).

    blender.exe -b --factory-startup --python tools\bensin\bensin.py -- <fbx-mapp> <mats.json> <ut.json>

Butik (origo husets mitt, framsida söder), Skarmtak, Pump, Prisskylt, Plan. Materialnamnen har GUID-suffix
(mats.json från gen_bensin.py pre) så att Workbench kopplar dem direkt till våra .emat.
"""
import json, math, sys, collections
from pathlib import Path
import bmesh, bpy
from mathutils import Vector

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

    def box(s, x0, x1, y0, y1, z0, z1, mat, detail=False, col="metal"):
        """mat: ett namn eller dict {sida: namn, '*': namn}; sidor -x +x -y +y -z +z."""
        m = [mat] * 6 if isinstance(mat, str) else [mat.get(k, mat["*"]) for k in ("-x", "+x", "-y", "+y", "-z", "+z")]
        if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
            return
        s.boxes.append(((x0, y0, z0), (x1, y1, z1), m, detail))
        if col and not detail:
            s.col.append(((x0, y0, z0), (x1, y1, z1), GM[col]))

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
EXT = lambda side: {"*": "Trim", {"s": "-z", "n": "+z", "v": "-x", "o": "+x"}[side]: "Panel", {"s": "+z", "n": "-z", "v": "+x", "o": "-x"}[side]: "Vagg"}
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
m.box(-xi, xi, CEIL, SLABT, -zi, zi, {"*": "Vagg", "+y": "Tak"}, col="concrete")
m.wall("x", zp, tp, -xi, xi, F, CEIL, part, "Vagg")
for x in (-.56, 4.54):
    m.wall("z", x, tp, zp + tp / 2, zi, F, CEIL, [], "Vagg")
# krönplåt och märkesband
ring(m, -X - .04, X + .04, -Z - .04, Z + .04, TOP, TOP + .05, T + .08, "Metall")
ring(m, -X - .22, X + .22, -Z - .22, Z + .22, 3.52, 4.36, .22, "Teal")
band(m, -X - .22, X + .22, -Z - .22, Z + .22, 3.52, 4.36, (180, 90, 270))
# gångbana framför entrén och platta vid varuintaget
m.box(-X - .4, X + .4, -.5, F, -Z - 1.8, -Z, "Betong", col="concrete")
m.box(-7.2, -4.6, -.5, F, Z, Z + 1.5, "Betong", col="concrete")
# taket: ventilation
m.box(-3.2, -1.6, SLABT, SLABT + .9, 1.0, 2.2, "Metall")
m.box(-2.9, -1.9, SLABT + .9, SLABT + .98, 1.2, 2.0, "Mork", True)
for x, z in ((3.0, 3.4), (5.9, 3.6), (5.6, -2.8)):
    m.box(x - .1, x + .1, SLABT, SLABT + .75, z - .1, z + .1, "Metall")
    m.box(x - .15, x + .15, SLABT + .75, SLABT + .82, z - .15, z + .15, "Metall", True)
m.bild(-.48, F + 1.5, -Z - .015, .28, .364, 180, "s_oppet")

# --- inredning (fast): kylvägg
m.box(-xi, -6.45, F, F + 2.2, -4.6, .2, "Vit")
m.bild(-6.43, F + 1.11, -2.2, 4.78, 2.10, 90, "kyl", "GrafikLjus")
for k in range(5):
    m.box(-6.43, -6.39, F + .9, F + 1.35, -4.6 + .955 * (k + 1) - .13, -4.6 + .955 * (k + 1) - .10, "Mork", True)
# gondoler med hyllplan som sticker ut
def gondol(xc, z0, z1, ost):
    y0, h, w = F + .12, 1.5, .33
    m.box(xc - .43, xc + .43, F, y0, z0, z1, "Mork")
    m.box(xc - w, xc + w, y0, y0 + h, z0 + .02, z1 - .02, "Vit")
    L, zc = z1 - z0 - .04, (z0 + z1) / 2
    m.bild(xc - w - .01, y0 + h / 2, zc, L, h, 270, "gondol_a")
    if ost == "godis":
        m.bild(xc + w + .01, y0 + h / 2, z0 + .02 + 1.1, 2.2, h, 90, "godis")
        m.bild(xc + w + .01, y0 + h / 2, z0 + .02 + 2.2 + (L - 2.2) / 2, L - 2.2, h, 90, "gondol_b", sub=(0, .8))
    else:
        m.bild(xc + w + .01, y0 + h / 2, zc, L, h, 90, "gondol_a")
    for zz, yw in ((z0 + .01, 180), (z1 - .01, 0)):
        m.bild(xc, y0 + h / 2, zz, 2 * w, h, yw, "gondol_b", sub=(.5, .95))
    for k in range(4):
        y = y0 + h * k / 4
        for sg in (-1, 1):
            if ost == "godis" and sg > 0:
                m.box(xc + w + .01, xc + w + .09, y + .002, y + .03, z0 + 2.24, z1 - .02, "Vit", True)
                continue
            a, b = sorted((xc + sg * (w + .01), xc + sg * (w + .09)))
            m.box(a, b, y + .002, y + .03, z0 + .02, z1 - .02, "Vit", True)
    m.box(xc - .40, xc + .40, y0 + h, y0 + h + .04, z0, z1, "Teal")


gondol(-4.9, -4.0, -.6, "")
gondol(-2.75, -4.0, -.6, "godis")
# kassadisk
m.box(-.1, 3.6, F, F + .98, -.55, .15, {"*": "Vit", "-z": "Teal", "-x": "Teal", "+x": "Teal"})
m.box(-.16, 3.66, F + .98, F + 1.02, -.62, .20, "Mork")
m.box(-.1, 3.6, F + .78, F + .84, -.565, -.55, "Gul", True)
m.bild(1.75, F + .40, -.57, .62, .62, 180, "logo")
m.bild(.55, F + .40, -.57, .46, .624, 180, "s_bulle")
m.bild(2.95, F + .40, -.57, .40, .617, 180, "s_jobb")
for x in (.7, 2.5):       # kassaapparat med skärm, kortterminal
    m.box(x - .22, x + .22, F + 1.02, F + 1.12, -.22, .14, "Mork")
    m.box(x - .03, x + .03, F + 1.12, F + 1.24, -.05, .0, "Mork", True)
    m.box(x - .19, x + .19, F + 1.22, F + 1.50, -.06, -.02, "Mork", True)
    m.bild(x, F + 1.36, -.005, .34, .24, 0, "s_kassa", "GrafikLjus", detail=True)
    m.box(x + .34, x + .43, F + 1.02, F + 1.07, -.50, -.32, "Mork", True)
# kassaskylt i taket
m.box(1.2, 2.3, 2.72, 3.17, -.23, -.17, "Teal")
for x in (1.35, 2.13):
    m.box(x, x + .02, 3.17, CEIL, -.21, -.19, "Metall", True)
m.bild(1.75, 2.945, -.25, 1.08, .43, 180, "s_kassa", "GrafikLjus")
m.bild(1.75, 2.945, -.15, 1.08, .43, 0, "s_kassa", "GrafikLjus")
# bakom kassan: snusskåp över bänk
m.box(1.55, 3.55, F, F + .85, 1.39, zp - tp / 2, {"*": "Vit", "+y": "Mork"})
m.box(1.55, 3.55, F + 1.05, F + 2.35, 1.56, zp - tp / 2, "Metall")
m.bild(2.55, F + 1.70, 1.54, 1.98, 1.28, 180, "tobak", "GrafikLjus")
# tidningsställ och bilvårdshylla mot mellanväggen
m.box(3.85, 4.95, F, F + 1.70, 1.50, zp - tp / 2, "Metall")
m.bild(4.40, F + .92, 1.48, 1.08, 1.44, 180, "tidning")
for k in range(3):
    m.box(3.87, 4.93, F + .92 - .72 + .02 + k * .437, F + .92 - .72 + .07 + k * .437, 1.40, 1.48, "Metall", True)
m.box(-7.1, -4.8, F, F + 1.60, 1.48, zp - tp / 2, "Vit")
m.bild(-5.95, F + .84, 1.46, 2.28, 1.40, 180, "bil")
for k in range(3):
    m.box(-7.08, -4.82, F + .14 + k * .406, F + .17 + k * .406, 1.38, 1.46, "Vit", True)
# grill- och fikabänk
m.box(6.5, xi, F, F + .90, -4.6, -1.0, "Vit")
m.box(6.44, xi, F + .90, F + .94, -4.65, -.95, "Mork")
m.box(6.485, 6.5, F + .72, F + .78, -4.6, -1.0, "Teal", True)
for z in (-4.15, -3.55):
    m.box(6.70, 7.15, F + .94, F + 1.59, z - .25, z + .25, "Mork")
    m.bild(6.68, F + 1.265, z, .49, .637, 270, "kaffe", "GrafikLjus")
m.box(6.62, 7.12, F + .94, F + 1.28, -2.95, -2.05, "Metall")
m.bild(6.60, F + 1.11, -2.5, .86, .334, 270, "korv", "GrafikLjus")
m.box(6.75, 7.15, F + .94, F + 1.24, -1.80, -1.25, "Mork")            # mikro
m.box(6.735, 6.75, F + .97, F + 1.21, -1.77, -1.42, "Metall", True)
for k in range(4):                                                     # muggar
    m.box(6.60, 6.68, F + .94, F + 1.08 + .05 * (k % 2), -3.22 + k * .07 - .03, -3.22 + k * .07 + .03, "Vit", True)
m.bild(xi - .02, F + 2.10, -2.8, 1.9, 1.04, 270, "meny", "GrafikLjus")
# glassbox
m.box(6.45, xi, F, F + .86, -.75, .75, "Vit")
m.box(6.42, xi, F + .86, F + .91, -.78, .78, "Teal")
m.box(6.52, 7.12, F + .91, F + .925, -.70, .70, "Mork", True)
m.bild(6.43, F + .45, 0, 1.48, .60, 270, "glass")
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
m.box(-7.8, 7.8, Y0 + .02, Y1 - .12, -4.3, 4.3, {"*": "Vit", "+y": "Tak"})
ring(m, -8, 8, -4.5, 4.5, Y0, Y1, .2, "Teal")
band(m, -8, 8, -4.5, 4.5, Y0, Y1, (0, 90, 180, 270))
nr = 0
for xc in (-4, 4):
    m.box(xc - 2.7, xc + 2.7, -.5, .15, -.6, .6, "Betong", col="concrete")
    m.box(xc - 2.72, xc + 2.72, .04, .10, -.62, .62, "Gul", True)
    for sg in (-1, 1):
        nr += 1
        x = xc + sg * 2.15
        m.box(x - .15, x + .15, .15, Y0 + .02, -.15, .15, "Vit", col="metal")
        m.box(x - .17, x + .17, .13, 1.1, -.17, .17, "Teal", True)
        for yw, z in ((180, -.165), (0, .165)):
            m.bild(x, 2.75, z, .28, .28, yw, f"nr{nr}", "GrafikLjus")
            m.bild(x, 2.05, z, .28, .227, yw, "s_rok")
        px = xc + sg * 2.55
        m.box(px - .06, px + .06, .15, .95, .3, .42, "Gul")
        m.box(px - .06, px + .06, .15, .95, -.42, -.3, "Gul")
m.build()

# ================================================================== PUMP
m = Model("Pump")
m.box(-.46, .46, 0, .06, -.27, .27, "Mork")
m.box(-.45, .45, .06, 2.05, -.25, .25, {"*": "Vit", "-x": "Teal", "+x": "Teal"})
m.box(-.48, .48, 2.05, 2.12, -.29, .29, "Teal")
for yw, z in ((180, -.265), (0, .265)):
    m.bild(0, 1.055, z, .89, 1.97, yw, "pump")
for sg in (-1, 1):                       # munstyckshållare och slangar på båda sidor
    for z in (-.12, .12):
        a, b = sorted((sg * .45, sg * .50))
        m.box(a, b, .95, 1.40, z - .06, z + .06, "Mork", True)
        if not (sg < 0 and z < 0):       # där sitter spelets eget munstycke
            a, b = sorted((sg * .50, sg * .56))
            m.box(a, b, 1.12, 1.36, z - .025, z + .025, "Mork", True)
            a, b = sorted((sg * .505, sg * .66))
            m.box(a, b, 1.30, 1.345, z - .02, z + .02, "Mork", True)
        a, b = sorted((sg * .505, sg * .53))
        m.box(a, b, .30, 1.94, z + .075, z + .10, "Mork", True)
        m.box(a, b, .275, .30, z - .04, z + .10, "Mork", True)
        m.box(a, b, .30, 1.10, z - .04, z - .015, "Mork", True)
m.build()

# ================================================================== PRISSKYLT
m = Model("Prisskylt")
m.box(-1.25, 1.25, -.5, .20, -.45, .45, "Betong", col="concrete")
m.box(-.96, .96, .20, 1.45, -.17, .17, "Metall")
m.box(-1.0, 1.0, 1.45, 6.0, -.20, .20, "Teal")
for yw, z in ((180, -.22), (0, .22)):
    m.bild(0, 3.72, z, 1.92, 4.40, yw, "pris", "GrafikLjus")
m.box(-1.03, 1.03, 6.0, 6.06, -.23, .23, "Gul")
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
m.box(9.6, 10.6, -.45, .16, -9.1, -8.3, "Betong", col="concrete")
m.box(9.85, 10.35, .16, 1.55, -8.9, -8.5, "Teal")
for yw, z in ((180, -8.915), (0, -8.485)):
    m.bild(10.1, 1.22, z, .46, .46, yw, "s_luft")
    m.box(9.95, 10.25, .55, .85, *sorted((z, z + (.03 if yw == 0 else -.03))), "Mork", True)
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
rest(r, "x", -5.35, -7.2, 7.2, .3, F, .3, 2.3, fr, {"*": "Betong", "-z": "Panel", "+z": "Vagg"})
rest(r, "x", 5.35, -7.2, 7.2, .3, F, .5, 2.7, ba, {"*": "Betong", "+z": "Panel", "-z": "Vagg"})
rest(r, "z", -7.35, -5.5, 5.5, .3, F, .4, 2.6, [], {"*": "Betong", "-x": "Panel", "+x": "Vagg"})
rest(r, "z", 7.35, -5.5, 5.5, .3, F, .4, 2.6, [], {"*": "Betong", "+x": "Panel", "-x": "Vagg"})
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
        r.box(x + dx - .15, x + dx + .15, .13, .15 + h, -.15, .15, "Vit")
tilt(r, (-3.9, 2.62, .2), (7.4, .55, 8.4), .05, .50, .03, {"*": "Teal", "-y": "Vit", "+y": "Tak"}, "metal")
tilt(r, (4.1, 2.66, -.2), (7.4, .55, 8.2), -.06, -.52, -.03, {"*": "Teal", "-y": "Vit", "+y": "Tak"}, "metal")
tilt(r, (4.5, .55, -5.9), (7.6, .10, 1.01), .08, .7, .05, "Teal", "metal", ("band", "Grafik"))
for _ in range(16):
    tilt(r, (R.uniform(-8, 8), R.uniform(.12, .3), R.choice((-1, 1)) * R.uniform(4.4, 6)), (R.uniform(.4, 1.8), .06, R.uniform(.1, .5)), R.uniform(0, 6.3), R.uniform(-.2, .2), R.uniform(-.2, .2), R.choice(("Vit", "Teal", "Metall")), "metal")
r.build()

r = Model("Prisskylt_Ruin")
r.box(-1.2, 1.2, -.5, .20, -.55, .55, "Betong", col="concrete")
r.box(-.9, .9, .18, .75, -.13, .13, "Metall")
tilt(r, (.15, .42, 3.1), (1.98, .32, 4.7), .10, -.03, .06, "Teal", "metal", ("pris", "Grafik"))
r.build()
json.dump(info, open(INFO, "w"), indent=1)
print("BENSIN OK")
