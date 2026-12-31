r"""Butiken CIPCA (2000-talets Sverige): byggnad, ruin och egen butiksinredning, parametriskt.

    .tmp\blender\blender-4.5.18-windows-x64\blender.exe -b --factory-startup --python tools\butik\lanthandel.py -- <ut-mapp> [--render <png-mapp>]

Enfusion-koordinater (x öster, y upp, z norr). Blender = (x, z, y), Workbench speglar tillbaka.
Skriver SO_Lanthandel_01.fbx, SO_Lanthandel_01_Ruin.fbx, SO_Butik_*.fbx och tools\butik\lanthandel.json."""
import bmesh, bpy, collections, json, math, os, random, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RENDER = argv[argv.index("--render") + 1] if "--render" in argv else None
REG = json.load(open(os.path.join(HERE, "atlas.json"), encoding="utf-8"))

L, D, T = 22.0, 14.0, 0.30
F0, CEIL = 0.16, 3.76
TOP = 4.06                       # takytans höjd rakt över ytterväggens utsida
WTOP = TOP - 0.05
BURY, PITCH, OH, RTH = 1.0, math.radians(16), 0.6, 0.25
X0, X1, Z0, Z1 = -L / 2, L / 2, -D / 2, D / 2
xi0, xi1, zi0, zi1 = X0 + T, X1 - T, Z0 + T, Z1 - T
ZF, ZB = Z0 + T / 2, Z1 - T / 2
ZP, XS, XW, TP = 2.90, 1.05, 8.05, 0.12       # mellanväggar: butik/bakre del, lager/personal, personal/WC
TAN = math.tan(PITCH)
RIDGE = TOP + D / 2 * TAN
GM = {"concrete": "concrete_1A05231C3FD1627A", "metal": "metal_CE9253778DD8FBDE",
      "wood": "wood_EA270CE454C419FD", "brick": "brick_B393F062AAE9EB74", "tiles": "tiles_0C63AA54AFA9CC2C"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9",
       "door_int": "PRT_DOOR_INT_A_8E55D99EDC035CEA"}
PRE = "SO_Butik_"
BRICK, PLINTH, WHITE, ROOF, INT, FLOOR, CONC, DARK, PANEL, GREEN, SIGN, GOODS, SHELF, WOOD, STEEL, RED, REK = [PRE + n for n in (
    "Tegel", "Sockel", "Vit", "Tak", "Innervagg", "Golv", "Betong", "Mork", "Panel", "Gron", "Skylt", "Varor", "Hylla", "Tra", "Stal", "Rod", "Reklam")]
TILE = 2.0


def B(p):
    return (p[0], p[2], p[1])


class Geo:
    """Samling ytor: (punkter, material, riktning ut, uv eller None)."""
    def __init__(self):
        self.f, self.aabb = [], []

    def face(self, pts, mat, n, uv=None):
        self.f.append((pts, mat, n, uv))

    def solid(self, p8, mats, skip=()):
        """8 hörn: undersida 0-3, ovansida 4-7. Sidor: under, över, x0, x1, z0, z1."""
        q = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4), (3, 2, 6, 7)]
        c = [sum(p[k] for p in p8) / 8 for k in range(3)]
        for i, f in enumerate(q):
            if i in skip:
                continue
            pts = [p8[j] for j in f]
            m = [sum(p[k] for p in pts) / 4 - c[k] for k in range(3)]
            self.face(pts, mats if isinstance(mats, str) else mats[i], m)
        self.aabb.append(([min(p[k] for p in p8) for k in range(3)], [max(p[k] for p in p8) for k in range(3)]))

    def box(self, mn, mx, mats, skip=()):
        """mats: ett material eller [under, över, -x, +x, -z, +z]."""
        if any(mx[k] - mn[k] < 1e-4 for k in range(3)):
            return
        (a, b, c), (d, e, f) = mn, mx
        self.solid([(a, b, c), (d, b, c), (d, b, f), (a, b, f), (a, e, c), (d, e, c), (d, e, f), (a, e, f)], mats, skip)

    def quad_uv(self, c, w, h, n, reg, mat=SIGN):
        """Lodrät textad ruta med mitt c, normal n (axelriktad)."""
        r = (-n[2], 0, n[0])
        u0, v0, u1, v1 = reg[:4]
        pts = [(c[0] + r[0] * w / 2 * a, c[1] + h / 2 * b, c[2] + r[2] * w / 2 * a) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.face(pts, mat, n, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def sign(self, c, w, h, n, reg, t=0.03, both=False, edge=DARK):
        """Skyltlåda; c = mitten av BAKsidan (enkelsidig) eller av lådan (dubbelsidig)."""
        ax = 0 if abs(n[0]) > .5 else 2
        lo, hi = [0, 0, 0], [0, 0, 0]
        o = 2 - ax
        lo[o], hi[o], lo[1], hi[1] = c[o] - w / 2, c[o] + w / 2, c[1] - h / 2, c[1] + h / 2
        s = n[ax]
        a, b = (c[ax] - t / 2, c[ax] + t / 2) if both else sorted((c[ax] + s * .006, c[ax] + s * (.006 + t)))
        lo[ax], hi[ax] = a, b
        pos, neg = (3, 2) if ax == 0 else (5, 4)
        skip = (pos, neg) if both else ((pos,) if s > 0 else (neg,))
        self.box(lo, hi, edge, skip)
        for sg in ((1, -1) if both else (s,)):
            cc = [c[0], c[1], c[2]]; cc[ax] = b if sg > 0 else a
            nn = [0, 0, 0]; nn[ax] = sg
            self.quad_uv(cc, w, h, nn, REG[reg], REK if reg.startswith("r:") else SIGN)

    def add(self, o):
        self.f += o.f; self.aabb += o.aabb
        return self


def mesh(name, geo, conv=None):
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    names = []
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    for pts, mat, n, uv in geo.f:
        m = conv(mat) if conv else mat
        if m not in names:
            names.append(m); me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        f = bm.faces.new([bm.verts.new(B(p)) for p in pts])
        f.material_index = names.index(m)
        f.normal_update()
        a = [abs(c) for c in f.normal]
        for i, lp in enumerate(f.loops):
            p = pts[i]
            if uv:
                lp[uvl].uv = uv[i]
            elif a[2] >= .5:                       # golv och tak: meter längs fallet
                lp[uvl].uv = (p[0] / TILE, p[2] / TILE / a[2])
            elif a[0] > a[1]:
                lp[uvl].uv = (p[2] / TILE, p[1] / TILE)
            else:
                lp[uvl].uv = (p[0] / TILE, p[1] / TILE)
        if f.normal.dot(Vector(B(n))) < 0:
            f.normal_flip()
    bm.normal_update(); bm.to_mesh(me); bm.free()
    return ob


def coplanar(ob, tol=0.002):
    me = ob.data; g = collections.defaultdict(list)
    for p in me.polygons:
        if p.area > 1e-6:
            g[tuple(round(c, 3) for c in p.normal)].append((p.normal.dot(p.center), p))
    hits = []
    for items in g.values():
        items.sort(key=lambda t: t[0])
        bb = []
        for d, p in items:
            v = [me.vertices[i].co for i in p.vertices]
            bb.append(([min(q[k] for q in v) for k in range(3)], [max(q[k] for q in v) for k in range(3)]))
        for i, (d, a) in enumerate(items):
            ax = max(range(3), key=lambda k: abs(a.normal[k]))
            for j in range(i + 1, len(items)):
                if items[j][0] - d > tol:
                    break
                if all(min(bb[i][1][k], bb[j][1][k]) - max(bb[i][0][k], bb[j][0][k]) > .005 for k in range(3) if k != ax):
                    hits.append((me.materials[a.material_index].name[9:], me.materials[items[j][1].material_index].name[9:],
                                 tuple(round(c, 2) for c in a.center)))
    return hits


def export(fname, objs):
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
    riktning.vrid_scen(os.path.join(OUT, fname))                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, fname), use_selection=True, object_types={"MESH", "EMPTY"},
                             use_custom_props=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True,
                             global_scale=1.0, mesh_smooth_type="FACE")


bpy.ops.wm.read_factory_settings(use_empty=True)
INFO = {"props": {}}
ALL = {}

# =================================================================== byggnaden
ops = []


def op(kind, wall, u, y, w, h, yaw, name):
    x, z = {"front": (u, ZF), "back": (u, ZB), "part": (u, ZP), "xs": (XS, u), "xw": (XW, u)}[wall]
    ops.append(dict(kind=kind, wall=wall, x=x, y=y, z=z, w=w, h=h, yaw=yaw, name=name))


for x in (-8.2, -4.2, -0.2, 9.0):
    op("window", "front", x, F0 + 0.6, 3.05, 2.40, 0, "skylt")
op("door_ext", "front", 5.5, F0, 2.70, 3.14, 180, "entre")
op("door_ext", "back", -3.0, F0, 1.42, 2.45, 0, "varuintag")
op("window", "back", -8.0, F0 + 1.9, 1.30, 0.72, 180, "130x72")
op("window", "back", 3.2, F0 + 0.95, 1.30, 1.42, 180, "130x142")
op("window", "back", 6.2, F0 + 0.95, 1.30, 1.42, 180, "130x142")
op("window", "back", 9.4, F0 + 1.5, 0.90, 0.72, 180, "90x72")
op("door_int", "part", -5.5, F0, 1.42, 2.45, 0, "lager")
op("door_int", "xs", 5.6, F0, 1.42, 2.45, 90, "personal")
op("door_int", "xw", 5.6, F0, 1.42, 2.45, 90, "wc")


def wall(g, axis, c, th, u0, u1, v0, v1, wo, mats):
    holes = []
    for o in wo:
        u = o["x"] if axis == "x" else o["z"]
        holes.append((u - o["w"] / 2, u + o["w"] / 2, o["y"] - (0 if o["kind"] == "window" else .01), o["y"] + o["h"]))
    cuts = sorted({u0, u1, *[q for h in holes for q in h[:2] if u0 < q < u1]})
    for a, b in zip(cuts, cuts[1:]):
        vs = sorted((h[2], h[3]) for h in holes if h[0] <= (a + b) / 2 <= h[1])
        cur = v0
        for h0, h1 in vs + [(v1, v1)]:
            h0, h1 = min(max(h0, v0), v1), min(max(h1, v0), v1)
            if h0 > cur:
                if axis == "x":
                    g.box((a, cur, c - th / 2), (b, h0, c + th / 2), mats)
                else:
                    g.box((c - th / 2, cur, a), (c + th / 2, h0, b), mats)
            cur = max(cur, h1)


def ext(out, m):
    r = [m] * 6
    r[{"-x": 3, "+x": 2, "-z": 5, "+z": 4}[out]] = INT
    return r


def W(n):
    return [o for o in ops if o["wall"] == n]


core = Geo()           # stomme: alla LOD:er + kollider
for v0, v1, m in ((-BURY, F0, PLINTH), (F0, WTOP, BRICK)):
    wall(core, "x", ZF, T, X0, X1, v0, v1, W("front"), ext("-z", m))
    wall(core, "x", ZB, T, X0, X1, v0, v1, W("back"), ext("+z", m))
    wall(core, "z", X0 + T / 2, T, zi0, zi1, v0, v1, [], ext("-x", m))
    wall(core, "z", X1 - T / 2, T, zi0, zi1, v0, v1, [], ext("+x", m))
wall(core, "x", ZP, TP, xi0, xi1, F0, CEIL, W("part"), INT)
wall(core, "z", XS, TP, ZP + TP / 2, zi1, F0, CEIL, W("xs"), INT)
wall(core, "z", XW, TP, ZP + TP / 2, zi1, F0, CEIL, W("xw"), INT)
core.box((xi0, F0 - .3, zi0), (xi1, F0, ZP), [CONC, FLOOR, CONC, CONC, CONC, CONC])
core.box((xi0, F0 - .3, ZP), (XS, F0, zi1), CONC)
core.box((XS, F0 - .3, ZP), (xi1, F0, zi1), [CONC, FLOOR, CONC, CONC, CONC, CONC])
core.box((xi0, CEIL, zi0), (xi1, CEIL + .2, zi1), INT)
# tak: två takfall
xa, xb, ye = X0 - OH, X1 + OH, TOP - OH * TAN
for s in (-1, 1):
    ze = s * (D / 2 + OH)
    core.solid([(xa, ye - RTH, ze), (xb, ye - RTH, ze), (xb, RIDGE - RTH, 0), (xa, RIDGE - RTH, 0),
                (xa, ye, ze), (xb, ye, ze), (xb, RIDGE, 0), (xa, RIDGE, 0)], [WHITE, ROOF, WHITE, WHITE, WHITE, WHITE], skip=(5,))
for s, x in ((-1, X0), (1, X1)):         # gavelspetsar i panel
    for xx, n in ((x, s), (x - s * T, -s)):
        core.face([(xx, WTOP, -6.98), (xx, WTOP, 6.98), (xx, RIDGE - .12, 0)], PANEL, (n, 0, 0))
# skärmtak över entrén, plan framför, ramp, lastkaj
CX0, CX1, CZ = 2.6, 8.4, -9.2
core.box((CX0, 3.42, CZ), (CX1, 3.60, Z0), [WHITE, DARK, WHITE, WHITE, WHITE, WHITE])
for x in (CX0 + .15, CX1 - .27):
    core.box((x, F0, CZ + .12), (x + .12, 3.42, CZ + .24), DARK)
core.box((1.8, -BURY, -10.6), (9.2, F0, Z0), CONC)
core.solid([(0.2, -BURY, -9.8), (1.8, -BURY, -9.8), (1.8, -BURY, -7.6), (0.2, -BURY, -7.6),
            (0.2, 0.0, -9.8), (1.8, F0, -9.8), (1.8, F0, -7.6), (0.2, 0.0, -7.6)], CONC, skip=(3,))
core.box((-5.2, -BURY, Z1), (-0.8, F0, 8.8), CONC)
core.box((-4.4, 3.0, Z1), (-1.6, 3.12, 8.5), [WHITE, DARK, WHITE, WHITE, WHITE, WHITE])
core.box((-9.2, -BURY, Z1), (-6.8, .10, 8.6), CONC)      # platta för kylaggregat
core.box((-8.9, .10, 7.35), (-7.1, 1.15, 8.05), [DARK, STEEL, STEEL, STEEL, STEEL, STEEL])
main = Geo()
for o in ops:          # skyltfönster: egna karmar utan galler, spelets glas läggs som barn (gen_butik.py)
    if o["name"] == "skylt":
        x, y = o["x"], o["y"]
        for a, b, c, d in ((-1.525, 1.525, 0, .13), (-1.525, 1.525, 1.71, 1.82), (-1.525, 1.525, 2.33, 2.40), (-1.525, -1.43, .13, 1.71), (1.43, 1.525, .13, 1.71),
                           (-1.525, -1.43, 1.82, 2.33), (1.43, 1.525, 1.82, 2.33), (-.05, .05, 1.82, 2.33)):
            main.box((x + a, y + c, ZF - .045), (x + b, y + d, ZF + .045), DARK)
        main.box((x - 1.52, y + .002, Z0 - .04), (x + 1.52, y + .03, ZF - .045), DARK)      # fönsterbleck
main.sign((5.5, 3.92, CZ - .02), 5.8, 1.19, (0, 0, -1), "huvud", t=.12, edge=GREEN)

det = Geo()            # detaljer, LOD0 och LOD1
for s in (-1, 1):      # hängrännor + stuprör
    z = s * (D / 2 + OH)
    a, b = sorted((z + s * .01, z + s * .12))
    det.box((xa, ye - .13, a), (xb, ye - .02, b), DARK)
    for x in (X0 + .12, X1 - .20):
        a, b = sorted((s * (D / 2 + .02), s * (D / 2 + .10)))
        det.box((x, .15, a), (x + .08, ye - RTH - .02, b), DARK)
        a, b = sorted((s * (D / 2 + .025), z + s * .05))
        det.box((x + .006, ye - RTH - .10, a), (x + .074, ye - RTH - .012, b), DARK)
        a, b = sorted((z + s * .032, z + s * .098))       # upp till rännan
        det.box((x + .01, ye - RTH - .096, a), (x + .07, ye - .12, b), DARK)


def yr(z):
    return TOP + (D / 2 - abs(z)) * TAN


for x, z, w, h in ((-7, 3.0, .55, .8), (-1.5, 3.4, .35, .6), (4, 3.2, .35, .6), (9.4, 4.0, .16, .5)):   # ventilation
    det.box((x - w / 2, yr(z) - .5, z - w / 2), (x + w / 2, yr(z) + h, z + w / 2), STEEL)
    det.box((x - w / 2 - .06, yr(z) + h, z - w / 2 - .06), (x + w / 2 + .06, yr(z) + h + .06, z + w / 2 + .06), DARK)
det.sign((X0, 2.35, 0), 3.4, 1.7, (-1, 0, 0), "gavel", t=.06, edge=GREEN)
det.sign((7.16, 1.65, Z0), .46, .654, (0, 0, -1), "oppet")
det.sign((-2.2, 1.55, Z0), .80, .573, (0, 0, -1), "anslag")
det.sign((3.3, 1.85, Z0), 1.2, .628, (0, 0, -1), "ombud")
det.sign((-1.55, 1.75, Z1), .8, .418, (0, 0, 1), "dorr")
inn = Geo()            # invändiga skyltar, bara LOD0
ADS = []


def ad(g, namn, x, y, z, w, n, edge=WHITE):
    """Reklamaffisch/banderoll; (x, y, z) = mitten på väggytan. Sparas i lanthandel.json så gen_butik.py kan kontrollera väggen."""
    r = REG["r:" + namn]; h = w * r[5] / r[4]
    g.sign((x, y, z), w, h, n, "r:" + namn, t=.012, edge=edge)
    ADS.append([namn, x, y, z, w, h, list(n), "in" if g is inn else "ut"])


for namn, x in (("bullar", 2.02), ("kaffe", -6.2), ("falukorv", -10.35)):          # fasaden
    ad(det, namn, x, 1.95 if namn == "bullar" else 1.62, Z0, .64, (0, 0, -1), DARK)
ad(det, "fredagsmys", X0, 2.35, 4.3, 2.6, (-1, 0, 0), DARK); ad(det, "konserver", X0, 2.35, -4.3, 2.6, (-1, 0, 0), DARK)      # gaveln


def hang(t, x, z, n, w=1.6):
    h = w * 160 / 512
    y = F0 + 2.55
    inn.sign((x, y, z), w, h, n, "h:" + t, both=True)
    for s in (-1, 1):
        dx, dz = (s * w * .4, 0) if abs(n[2]) > .5 else (0, s * w * .4)
        inn.box((x + dx - .008, y + h / 2 - .01, z + dz - .008), (x + dx + .008, CEIL, z + dz + .008), DARK)


hang("SKAFFERI", -3.4, -4.6, (1, 0, 0)); hang("KONSERVER", -3.4, -2.4, (1, 0, 0)); hang("HUSHÅLL", -3.4, -.2, (1, 0, 0))
hang("KIOSK & DRICKA", 4.4, -.2, (0, 0, -1)); hang("FRUKT & GRÖNT", 8.7, -3.4, (0, 0, -1), 1.8)
hang("KASSA 2", -.2, -3.9, (0, 0, -1), 1.1); hang("KASSA 1", 3.0, -3.9, (0, 0, -1), 1.1)
wz = ZP - TP / 2
inn.sign((8.1, 2.45, wz), 1.6, .5, (0, 0, -1), "h:FRYST")
inn.sign((4.3, 2.75, wz), 1.6, .5, (0, 0, -1), "h:BRÖD & KAFFEBRÖD")
inn.sign((-5.5, 2.85, wz), .96, .3, (0, 0, -1), "h:PERSONAL")
yb = F0 + 2.75          # över hyllor och kylar
ad(inn, "konserver", xi0, yb, -4.4, 2.4, (1, 0, 0)); ad(inn, "fredagsmys", xi0, yb, -1.0, 2.4, (1, 0, 0))
ad(inn, "godis", -8.76, yb, wz, 2.4, (0, 0, -1))
for namn, x in (("mjolk", -1.75), ("sill", .75), ("knacke", 2.9), ("bullar", 5.75), ("glass", 9.75)):
    ad(inn, namn, x, yb, wz, .70, (0, 0, -1))
ad(inn, "applen", xi1, F0 + 2.3, -3.4, .70, (-1, 0, 0)); ad(inn, "pant", 2.3, F0 + 2.55, zi0, 1.3, (0, 0, 1))
inn.sign((5.5, 3.52, zi0), .96, .3, (0, 0, 1), "h:UTGÅNG")

full = Geo().add(core).add(main).add(det).add(inn)
g1 = Geo().add(core).add(main).add(det)
g2 = Geo().add(core).add(main)
N = "SO_Lanthandel_01"
lods = [mesh(f"{N}_LOD{i}", g) for i, g in enumerate((full, g1, g2))]


def gm(m):
    return {BRICK: GM["brick"], ROOF: GM["metal"], DARK: GM["metal"], STEEL: GM["metal"], PANEL: GM["wood"], FLOOR: GM["tiles"],
            WHITE: GM["wood"], GREEN: GM["metal"], RED: GM["metal"], SIGN: GM["metal"], REK: GM["wood"], WOOD: GM["wood"], SHELF: GM["metal"],
            GOODS: GM["wood"]}.get(m, GM["concrete"])


utm = mesh("UTM_" + N, g1, gm); utm["usage"] = "Building"
fire = mesh(f"UTM_{N}_FireGeo", g2, gm); fire["usage"] = "FireGeo"
prts = []
for n, o in enumerate(ops, 1):
    x, y, z, w, h = (o[k] for k in "xyzwh")
    zw = o["wall"] in ("front", "back", "part")
    pts = [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)] if zw else \
          [(x, y, z - w / 2), (x, y, z + w / 2), (x, y + h, z + w / 2), (x, y + h, z - w / 2)]
    g = Geo(); g.face(pts, PRT[o["kind"]], (0, 0, 1) if zw else (1, 0, 0))
    prts.append(mesh(f"PRT_{n:02d}", g))


def blocked(g):
    bad = []
    for o in ops:
        zw = o["wall"] in ("front", "back", "part")
        dx, dz = (o["w"] / 2 - .05, .2) if zw else (.2, o["w"] / 2 - .05)
        lo, hi = (o["x"] - dx, o["y"] + .05, o["z"] - dz), (o["x"] + dx, o["y"] + o["h"] - .05, o["z"] + dz)
        if any(all(a[k] < hi[k] and b[k] > lo[k] for k in range(3)) for a, b in g.aabb):
            bad.append((o["name"], o["x"]))
    return bad


def report(obs):
    for o in obs:
        h = coplanar(o)
        print("COPLANAR", o.name, len(h), h[:6], "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))


report(lods)
print("HAL_BLOCKERADE", [blocked(g) for g in (full, g1, g2)])
export(N + ".fbx", lods + [utm, fire] + prts)
ALL[N] = lods[0]

# =================================================================== ruin
R = random.Random(11)
ru = Geo()
ru.box((xi0, F0 - .3, zi0), (xi1, F0, zi1), CONC)
ru.box((1.8, -BURY, -10.6), (9.2, F0, Z0), CONC); ru.box((-5.2, -BURY, Z1), (-.8, F0, 8.8), CONC)


def stump(axis, c, u0, u1, wo):
    u, h = u0, R.uniform(1.4, 2.6)
    while u < u1 - .01:
        w = min(R.uniform(.35, .7), u1 - u)
        end = min(u - u0, u1 - u)
        h = max(.25, min(3.2, h + R.uniform(-.7, .6) + (.5 if end < 1.2 else -.05)))
        hh = h
        for o in wo:
            q = o["x"] if axis == "x" else o["z"]
            if u < q + o["w"] / 2 and u + w > q - o["w"] / 2:
                hh = min(hh, max(.02, o["y"] - F0 - .02))
        for a, b, m in ((-BURY, F0, PLINTH), (F0, F0 + hh, BRICK)):
            if axis == "x":
                ru.box((u, a, c - T / 2), (u + w, b, c + T / 2), m)
            else:
                ru.box((c - T / 2, a, u), (c + T / 2, b, u + w), m)
        u += w


stump("x", ZF, X0, X1, W("front")); stump("x", ZB, X0, X1, W("back"))
stump("z", X0 + T / 2, zi0, zi1, []); stump("z", X1 - T / 2, zi0, zi1, [])


def tilt(g, c, s, yaw, pitch, roll, mats):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    pts = []
    for y in (-1, 1):
        for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b, d = x * s[0] / 2, y * s[1] / 2, z * s[2] / 2
            a, b = a * cr - b * sr, a * sr + b * cr
            b, d = b * cp - d * sp, b * sp + d * cp
            a, d = a * cy + d * sy, -a * sy + d * cy
            pts.append((c[0] + a, c[1] + b, c[2] + d))
    g.solid(pts, mats)


for _ in range(9):         # nedrasade takskivor
    tilt(ru, (R.uniform(-8.5, 8.5), F0 + R.uniform(.35, .7), R.uniform(-4.5, 4.5)), (R.uniform(2.5, 4.5), .2, R.uniform(2, 3.4)),
         R.uniform(0, 6.3), R.uniform(-.25, .25), R.uniform(-.25, .25), [WHITE, ROOF, WHITE, WHITE, WHITE, WHITE])
for _ in range(14):        # takbalkar
    tilt(ru, (R.uniform(-9, 9), F0 + R.uniform(.3, 1.1), R.uniform(-5, 5)), (R.uniform(2, 4.5), .15, .1),
         R.uniform(0, 6.3), R.uniform(-.2, .2), R.uniform(-.45, .45), WOOD)
for _ in range(150):       # tegel och betongbitar
    s = R.uniform(.12, .6)
    e = R.random() < .6
    x, z = (R.uniform(-11.8, 11.8), R.choice((-1, 1)) * R.uniform(5.2, 7.9)) if e else (R.uniform(-10.5, 10.5), R.uniform(-6.5, 6.5))
    y = (F0 if abs(z) < zi1 and abs(x) < xi1 else 0) + s * .15
    tilt(ru, (x, y, z), (s, s * .5, s * .7), R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.5, .5), BRICK if R.random() < .75 else CONC)
tilt(ru, (5.0, .75, -8.7), (5.6, 1.15, .12), .12, 1.1, .05, GREEN)       # nedfallen skylt
rl = [mesh(f"{N}_Ruin_LOD0", ru)]
ut = mesh(f"UTM_{N}_Ruin", ru, gm); ut["usage"] = "BuildingFireView"
report(rl)
export(N + "_Ruin.fbx", rl + [ut])
ALL[N + "_Ruin"] = rl[0]

# =================================================================== inredning
# Hyllor, kylar, diskar och kassor byggs i hyllor.py (2026-12-28). Planen i gen_butik.py behöver bara deras mått.
INFO["props"] = json.load(open(os.path.join(HERE, "hyllor.json"), encoding="utf-8"))

INFO.update(ads=ADS, openings=ops, F0=F0, CEIL=CEIL, L=L, D=D, inner=[xi0, xi1, zi0, zi1], ZP=ZP, XS=XS, XW=XW, TP=TP, ridge=RIDGE)
json.dump(INFO, open(os.path.join(HERE, "lanthandel.json"), "w", encoding="utf-8"), indent=1)
print("OK")
if RENDER:
    sys.path.insert(0, HERE)
    import forhand
    forhand.run(ALL, RENDER, INFO)
