r"""Carport (svensk villa, 2000-tal): stolpar, bÃ¤rlinor, takskiva med vita vindskivor, betongplatta.

Ingen vanilla-byggnad passar som carport (fÃ¶rstudien + mÃ¤tning 2026-12-21): Shed_03 Ã¤r fÃ¶r grund och
ShedMetal_02 Ã¤r en industrihall. DÃ¤rfÃ¶r en egen liten modell, byggd som lamellhus.py:

    blender.exe -b --factory-startup --python tools\smahus\carport.py -- <ut.fbx> <ut.json>

Enfusion-koordinater (x Ã¶ster, y upp, z norr). Workbench speglar z vid FBX-import, sÃ¥ Enfusion (x,y,z)
-> Blender (x, z, y) (uppmÃ¤tt 2026-12-21 pÃ¥ lamellhuset). Infarten Ã¤r lokal -Z (sÃ¶der).
Objekt: Carport_LOD0, Carport_LOD1 (utan reglar och stolpskor), UTM_Carport (usage Building),
UTM_Carport_FireGeo. Inga BOXVOL (gav "Build failed"), inga portaler (Ã¶ppen byggnad).
"""
from __future__ import annotations

import json
import sys
import collections

import bmesh
from mathutils import Vector
import bpy
sys.path.append(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "riktning")); import virke  # noqa: E401,E402,E702

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT_FBX = argv[0] if argv else "carport.fbx"
OUT_JSON = argv[1] if len(argv) > 1 else "carport.json"

# ---------------------------------------------------------------- mÃ¥tt (meter)
W = 3.6            # bredd (x), en bil + Ã¶ppna dÃ¶rrar
D = 6.0            # djup (z)
H_FRONT = 2.55     # underkant bÃ¤rlina vid infarten (fri hÃ¶jd > 2.3 m)
H_BACK = 2.40      # bakkant: taket faller 2.5 % bakÃ¥t (norrut)
POST = 0.12        # stolpe 12 x 12
BEAM_W, BEAM_H = 0.09, 0.22   # bÃ¤rlina lÃ¤ngs z ovanpÃ¥ stolparna
RAFT_W, RAFT_H = 0.045, 0.17  # takreglar tvÃ¤rs (x) ovanpÃ¥ bÃ¤rlinorna, c/c 0.6
ROOF_T = 0.03                 # takskiva (rÃ¥spont + papp)
FASCIA_H, FASCIA_T = 0.22, 0.025
OVER = 0.25                   # takutsprÃ¥ng runt om
SLAB_T, SLAB_BURY = 0.08, 0.30
X0, X1, Z0, Z1 = -W / 2, W / 2, -D / 2, D / 2

GM = {"wood": "wood_EA270CE454C419FD", "concrete": "concrete_1A05231C3FD1627A",
      "roof": "asphalt_roof_4D354EFA1F2688D2"}
VIS = ["SO_Carport_Wood", "SO_Carport_Trim", "SO_Carport_Roof", "SO_Carport_Slab"]


def B(x, y, z):
    return (x, z, y)


def y_beam_bottom(z):
    """BÃ¤rlinornas underkant, faller frÃ¥n H_FRONT (z0) till H_BACK (z1)."""
    return H_FRONT + (z - Z0) / (Z1 - Z0) * (H_BACK - H_FRONT)


boxes0: list = []     # (mn, mx, mats) LOD0
boxes1: list = []     # LOD1
col: list = []        # (mn, mx, gamemat)
polys0: list = []     # (punkter, material): lutande delar
polys1: list = []
colp: list = []


def box(mn, mx, mat, lod1=True, colmat="wood"):
    e = (tuple(mn), tuple(mx), [mat] * 6 if isinstance(mat, str) else mat)
    boxes0.append(e)
    if lod1:
        boxes1.append(e)
    if colmat:
        col.append((tuple(mn), tuple(mx), GM[colmat]))


def hexa(P):
    q = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4), (3, 2, 6, 7)]
    return [[P[i] for i in f] for f in q]


def sloped(x0, x1, z0, z1, lo0, lo1, hi0, hi1, mat, lod1=True, colmat="wood"):
    """LÃ¥da mellan x0..x1, z0..z1 vars under-/Ã¶verkant lutar lÃ¤ngs z (lo0->lo1, hi0->hi1)."""
    P = [(x0, lo0, z0), (x1, lo0, z0), (x1, lo1, z1), (x0, lo1, z1),
         (x0, hi0, z0), (x1, hi0, z0), (x1, hi1, z1), (x0, hi1, z1)]
    fs = [(f, mat) for f in hexa(P)]
    polys0.extend(fs)
    if lod1:
        polys1.extend(fs)
    if colmat:
        colp.extend((f, GM[colmat]) for f in hexa(P))


# betongplatta (5 cm Ã¶ver mark, resten nedgrÃ¤vd)
SLAB_TOP = 0.05
box((X0 - 0.10, -SLAB_BURY, Z0 - 0.10), (X1 + 0.10, SLAB_TOP, Z1 + 0.10), "SO_Carport_Slab", colmat="concrete")

# stolpar: 3 per lÃ¥ngsida (fram, mitt, bak); stolpen slutar 1 mm under bÃ¤rlinan (inga sammanfallande ytor)
post_z = [Z0 + 0.25, 0.0, Z1 - 0.25]
for sx in (X0 + 0.06, X1 - 0.06):
    for pz in post_z:
        top = y_beam_bottom(pz) - 0.001
        box((sx - POST / 2, SLAB_TOP + 0.001, pz - POST / 2), (sx + POST / 2, top, pz + POST / 2), "SO_Carport_Wood")
        # stolpsko (plÃ¥t) 15 cm hÃ¶g, 1 cm runt stolpen: bara LOD0
        box((sx - POST / 2 - 0.01, SLAB_TOP + 0.006, pz - POST / 2 - 0.01),
            (sx + POST / 2 + 0.01, SLAB_TOP + 0.15, pz + POST / 2 + 0.01), "SO_Carport_Trim", lod1=False, colmat=None)
    # bÃ¤rlina lÃ¤ngs hela djupet + utsprÃ¥ng, lutar med taket
    za, zb = Z0 - OVER + 0.05, Z1 + OVER - 0.05
    sloped(sx - BEAM_W / 2, sx + BEAM_W / 2, za, zb,
           y_beam_bottom(za), y_beam_bottom(zb), y_beam_bottom(za) + BEAM_H, y_beam_bottom(zb) + BEAM_H, "SO_Carport_Wood")

# takreglar tvÃ¤rs ovanpÃ¥ bÃ¤rlinorna (bara visuellt i LOD0; LOD1 har takskivans undersida)
n = int((Z1 - Z0 + 2 * OVER - 0.2) / 0.6) + 1
for k in range(n):
    zc = Z0 - OVER + 0.1 + k * (Z1 - Z0 + 2 * OVER - 0.2) / (n - 1)
    z0_, z1_ = zc - RAFT_W / 2, zc + RAFT_W / 2
    lo0, lo1 = y_beam_bottom(z0_) + BEAM_H + 0.001, y_beam_bottom(z1_) + BEAM_H + 0.001
    sloped(X0 - OVER + 0.03, X1 + OVER - 0.03, z0_, z1_, lo0, lo1, lo0 + RAFT_H, lo1 + RAFT_H, "SO_Carport_Wood",
           lod1=False, colmat=None)

# takskiva ovanpÃ¥ reglarna
RB = BEAM_H + 0.001 + RAFT_H + 0.001       # takskivans underkant Ã¶ver bÃ¤rlinans underkant
ra, rb = Z0 - OVER, Z1 + OVER
xa, xb = X0 - OVER, X1 + OVER
lo_a, lo_b = y_beam_bottom(ra) + RB, y_beam_bottom(rb) + RB
roofm = ["SO_Carport_Wood", "SO_Carport_Wood", "SO_Carport_Wood", "SO_Carport_Roof", "SO_Carport_Wood", "SO_Carport_Wood"]
P = [(xa, lo_a, ra), (xb, lo_a, ra), (xb, lo_b, rb), (xa, lo_b, rb),
     (xa, lo_a + ROOF_T, ra), (xb, lo_a + ROOF_T, ra), (xb, lo_b + ROOF_T, rb), (xa, lo_b + ROOF_T, rb)]
for f, m in zip(hexa(P), ["SO_Carport_Wood", "SO_Carport_Roof", "SO_Carport_Wood", "SO_Carport_Wood",
                          "SO_Carport_Wood", "SO_Carport_Wood"]):
    polys0.append((f, m))
    polys1.append((f, m))
colp.extend((f, GM["roof"]) for f in hexa(P))

# vita vindskivor runt takkanten, 1 cm utanfÃ¶r takskivan (inga ytor i samma plan)
FT = FASCIA_T
top_a, top_b = lo_a + ROOF_T + 0.04, lo_b + ROOF_T + 0.04
bot_a, bot_b = top_a - FASCIA_H, top_b - FASCIA_H
# lÃ¥ngsidor (x), lutar lÃ¤ngs z
for xs in ((xa - 0.01 - FT, xa - 0.01), (xb + 0.01, xb + 0.01 + FT)):
    sloped(xs[0], xs[1], ra - 0.01 - FT, rb + 0.01 + FT, bot_a, bot_b, top_a, top_b, "SO_Carport_Trim", colmat=None)
# kortsidor (z), plana; 1 mm innanfÃ¶r lÃ¥ngsidornas brÃ¤dor i x
for zs, yb, yt in (((ra - 0.01 - FT, ra - 0.01), bot_a, top_a), ((rb + 0.01, rb + 0.01 + FT), bot_b, top_b)):
    box((xa - 0.009, yb, zs[0]), (xb + 0.009, yt, zs[1]), "SO_Carport_Trim", colmat=None)

# ---------------------------------------------------------------- mesh-byggare (som lamellhus.py)
SIDES = [("x", -1), ("x", 1), ("y", -1), ("y", 1), ("z", -1), ("z", 1)]
TILE = 2.0


def face_verts(mn, mx, side):
    ax, sg = SIDES[side]
    x0, y0, z0 = mn
    x1, y1, z1 = mx
    if ax == "x":
        x = x1 if sg > 0 else x0
        return [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
    if ax == "y":
        y = y1 if sg > 0 else y0
        return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    z = z1 if sg > 0 else z0
    return [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)]


def uv_of(p, side):
    ax, _ = SIDES[side]
    x, y, z = p
    if ax == "x":
        return (z / TILE, y / TILE)
    if ax == "y":
        return (x / TILE, z / TILE)
    return (x / TILE, y / TILE)


def build_mesh(name, items, material_names, extra_polys=()):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in material_names:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for mn, mx, mats in items:
        for side in range(6):
            q = face_verts(mn, mx, side)
            vs = [bm.verts.new(B(*p)) for p in q]
            f = bm.faces.new(vs)
            f.material_index = material_names.index(mats if isinstance(mats, str) else mats[side])
            v = virke.uv([(x, y, z) for x in (mn[0], mx[0]) for y in (mn[1], mx[1]) for z in (mn[2], mx[2])], q, [float(k == "xyz".index(SIDES[side][0])) for k in range(3)], TILE)
            for i, (loop, p) in enumerate(zip(f.loops, q)):
                loop[uvl].uv = v[i] if v else uv_of(p, side)
            f.normal_update()
            bc = Vector(B(*[(a + b) / 2 for a, b in zip(mn, mx)]))
            if f.normal.dot(f.calc_center_median() - bc) < 0:
                f.normal_flip()
    # lutande lÃ¥dor: 6 ytor per lÃ¥da i fÃ¶ljd; normal bort frÃ¥n lÃ¥dans mitt
    for i in range(0, len(extra_polys), 6):
        group = extra_polys[i:i + 6]
        allp = [p for pts, _ in group for p in pts]
        c = Vector(B(*[sum(p[k] for p in allp) / len(allp) for k in range(3)]))
        for pts, mname in group:
            vs = [bm.verts.new(B(*p)) for p in pts]
            f = bm.faces.new(vs)
            f.material_index = material_names.index(mname)
            v = virke.uv(allp, pts, (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0])), TILE)
            for i, (loop, p) in enumerate(zip(f.loops, pts)):
                loop[uvl].uv = v[i] if v else ((p[0] + p[2] * 0.0) / TILE, (p[1] + p[2]) / TILE) if abs(pts[0][0] - pts[2][0]) > 1e-6 \
                    else (p[2] / TILE, p[1] / TILE)
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - c) < 0:
                f.normal_flip()
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.validate()
    return ob


def coplanar_report(ob, tol=0.002):
    me = ob.data
    groups = collections.defaultdict(list)
    for poly in me.polygons:
        if poly.area < 1e-6:
            continue
        key = tuple(round(c, 3) for c in poly.normal)
        groups[key].append((poly.normal.dot(poly.center), poly))
    hits = []
    for items in groups.values():
        items.sort(key=lambda t: t[0])
        for i, (d, a) in enumerate(items):
            va = [me.vertices[v].co for v in a.vertices]
            amin = [min(v[k] for v in va) for k in range(3)]
            amax = [max(v[k] for v in va) for k in range(3)]
            for d2, b in items[i + 1:]:
                if d2 - d > tol:
                    break
                vb = [me.vertices[v].co for v in b.vertices]
                bmin = [min(v[k] for v in vb) for k in range(3)]
                bmax = [max(v[k] for v in vb) for k in range(3)]
                ov = [min(amax[k], bmax[k]) - max(amin[k], bmin[k]) for k in range(3)]
                ax = max(range(3), key=lambda k: abs(a.normal[k]))
                if all(ov[k] > 0.005 for k in range(3) if k != ax):
                    hits.append((me.materials[a.material_index].name, me.materials[b.material_index].name,
                                 tuple(round(x, 2) for x in a.center)))
    return hits


bpy.ops.wm.read_factory_settings(use_empty=True)
for m in VIS + list(GM.values()):
    bpy.data.materials.new(m)

lod0 = build_mesh("Carport_LOD0", boxes0, VIS, polys0)
lod1 = build_mesh("Carport_LOD1", boxes1, VIS, polys1)
hits0, hits1 = coplanar_report(lod0), coplanar_report(lod1)
print("COPLANAR LOD0", len(hits0), dict(collections.Counter((a, b) for a, b, _ in hits0)), "LOD1", len(hits1))
for h in hits0[:40]:
    print("  CP", h)
colmats = list(GM.values())
utm = build_mesh("UTM_Carport", col, colmats, colp)
utm["usage"] = "Building"
fire = build_mesh("UTM_Carport_FireGeo", col, colmats, colp)
fire["usage"] = "FireGeo"

for ob in bpy.context.scene.objects:
    ob.select_set(ob.name.startswith(("Carport_", "UTM_")))
import os as _os, sys as _sys; _sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "riktning")); import riktning  # noqa: E401,E702
riktning.vrid_scen(OUT_FBX)                          # framsidan mot +Z (pilen), se tools/riktning/riktning.py
bpy.ops.export_scene.fbx(filepath=OUT_FBX, use_selection=True, object_types={"MESH"},
                         use_custom_props=True, add_leaf_bones=False, bake_anim=False,
                         apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")

info = {"W": W, "D": D, "clear_front": H_FRONT, "clear_back": H_BACK, "posts_z": post_z,
        "slab_top": SLAB_TOP, "coplanar": [len(hits0), len(hits1)],
        "bounds": [X0 - OVER - 0.04, -SLAB_BURY, Z0 - OVER - 0.04, X1 + OVER + 0.04, lo_a + ROOF_T + 0.04, Z1 + OVER + 0.04],
        "tris": {ob.name: sum(len(p.vertices) - 2 for p in ob.data.polygons)
                 for ob in bpy.context.scene.objects if ob.type == "MESH"}}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=1)
print("CARPORT OK", OUT_FBX, info["tris"])
