r"""Fabrikens påbyggnad (egna modeller): skylt, skärmtak över lastportarna, entrétak, ventilationsaggregat.

    blender.exe -b --factory-startup --python tools\hallar\pabyggnad.py -- <utmapp> <ut.json> [lasttakets bredd]

Lokala Enfusion-koordinater: väggen är planet z=0, utåt är -Z, x längs väggen, y=0 vid fästhöjden
(skylt: mitten, tak: underkant, aggregat: takytan). Enfusion (x,y,z) -> Blender (x, z, y) som carport.py.
"""
from __future__ import annotations

import collections
import json
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, OUT_JSON = argv[0], argv[1]
LW = float(argv[2]) if len(argv) > 2 else 12.0
GM = {"metal": "metal_CE9253778DD8FBDE"}
VIS = ["SO_HA_Skylt", "SO_HA_Vit", "SO_HA_Stal", "SO_HA_Plat"]


def B(x, y, z):
    return (x, z, y)


# ---------------------------------------------------------------- mesh-byggare (som lamellhus.py)
SIDES = [("x", -1), ("x", 1), ("y", -1), ("y", 1), ("z", -1), ("z", 1)]
TILE = 1.0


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
            for loop, p in zip(f.loops, q):
                loop[uvl].uv = uv_of(p, side)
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
            for loop, p in zip(f.loops, pts):
                loop[uvl].uv = ((p[0] + p[2] * 0.0) / TILE, (p[1] + p[2]) / TILE) if abs(pts[0][0] - pts[2][0]) > 1e-6 \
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



class Part:
    def __init__(self, name):
        self.name, self.b0, self.b1, self.col, self.p0, self.p1, self.pc = name, [], [], [], [], [], []

    def box(self, x0, y0, z0, x1, y1, z1, mat, lod1=True, col=True):
        e = ((x0, y0, z0), (x1, y1, z1), [mat] * 6)
        self.b0.append(e)
        if lod1:
            self.b1.append(e)
        if col:
            self.col.append((e[0], e[1], GM["metal"]))

    def slope(self, x0, x1, z0, z1, lo0, lo1, h, mat, lod1=True, col=True):
        P = [(x0, lo0, z0), (x1, lo0, z0), (x1, lo1, z1), (x0, lo1, z1),
             (x0, lo0 + h, z0), (x1, lo0 + h, z0), (x1, lo1 + h, z1), (x0, lo1 + h, z1)]
        fs = [[P[i] for i in f] for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4), (3, 2, 6, 7)]]
        self.p0 += [(f, mat) for f in fs]
        if lod1:
            self.p1 += [(f, mat) for f in fs]
        if col:
            self.pc += [(f, GM["metal"]) for f in fs]


def skylt():
    p = Part("SO_Fabrik_Skylt")
    w, h = 4.0, 1.0
    e = ((-w, -h, -0.16), (w, h, -0.06), ["SO_HA_Stal"] * 4 + ["SO_HA_Skylt", "SO_HA_Stal"])   # framsidan = -z
    p.b0.append(e); p.b1.append(e); p.col.append((e[0], e[1], GM["metal"]))
    for a, b, c, d in ((-w - .05, -h - .05, w + .05, -h - .001), (-w - .05, h + .001, w + .05, h + .05),
                       (-w - .05, -h - .001, -w - .001, h + .001), (w + .001, -h - .001, w + .05, h + .001)):
        p.box(a, b, -0.18, c, d, -0.05, "SO_HA_Stal", col=False)
    for x in (-3, -1, 1, 3):
        for y in (-0.7, 0.7):
            p.box(x - .04, y - .04, -0.059, x + .04, y + .04, 0.03, "SO_HA_Stal", lod1=False, col=False)
    return p


def tak(name, w, d, n, stag):
    """Skärmtak: konsolbalkar c/c, plåttak med fall utåt, vit sarg, dragstag upp till väggen."""
    p = Part(name)
    big = d > 2
    bh = 0.18 if big else 0.08
    bw = 0.05 if big else 0.03
    fall = 0.03 * d
    for k in range(n):
        x = -w / 2 + 0.25 + k * (w - 0.5) / (n - 1)
        p.slope(x - bw, x + bw, -d, 0.03, 0, fall, bh, "SO_HA_Stal")
        # dragstag: från 80 % ut till stag m upp på väggen
        z1, y1 = -0.8 * d, bh + 0.05 + 0.2 * fall
        t = 0.05 if big else 0.03
        p.slope(x - t / 2, x + t / 2, z1, 0.02, y1 + 0.03, stag, t * 1.6, "SO_HA_Stal", lod1=big, col=False)
        p.box(x - .1, stag - .12, -0.02, x + .1, stag + .2, 0.015, "SO_HA_Stal", lod1=False, col=False)
    r0 = bh + 0.002
    p.slope(-w / 2, w / 2, -d - 0.05, 0.02, r0 - 0.0015, r0 + fall, 0.05, "SO_HA_Plat")
    sh = 0.34 if big else 0.18
    y0 = r0 + 0.12 - sh
    p.box(-w / 2 - .04, y0, -d - .1, w / 2 + .04, y0 + sh, -d - .06, "SO_HA_Vit")
    for sx in (-1, 1):
        a, b = sorted((sx * (w / 2 + .005), sx * (w / 2 + .039)))
        p.slope(a, b, -d - .058, 0.01, y0 + .001, y0 + .001 + fall, sh - .002, "SO_HA_Vit")
    return p


def aggregat():
    p = Part("SO_Fabrik_Ventilation")
    for x in (-1.4, 1.3):
        for z in (-0.65, 0.55):
            p.box(x, -0.3, z, x + .1, 0.249, z + .1, "SO_HA_Stal", col=False)
    p.box(-1.6, 0.25, -0.8, 1.6, 1.75, 0.8, "SO_HA_Vit")
    p.box(-1.66, 1.751, -0.86, 1.66, 1.80, 0.86, "SO_HA_Stal")
    for k in range(9):
        y = 0.45 + k * 0.13
        p.box(-1.3, y, -0.83, -0.2, y + 0.07, -0.801, "SO_HA_Stal", lod1=False, col=False)
    for x in (0.3, 0.95):
        p.box(x, 0.4, -0.812, x + .58, 1.6, -0.801, "SO_HA_Vit", lod1=False, col=False)
        p.box(x + .47, 0.95, -0.85, x + .5, 1.1, -0.813, "SO_HA_Stal", lod1=False, col=False)
    p.box(1.601, 0.55, -0.4, 2.6, 1.35, 0.4, "SO_HA_Vit")         # kanal ut och ner genom taket
    p.box(2.601, -0.3, -0.42, 3.4, 1.37, 0.42, "SO_HA_Vit")
    p.box(-0.9, 1.801, -0.3, -0.3, 2.2, 0.3, "SO_HA_Vit")          # avluftshuv
    p.box(-1.0, 2.201, -0.4, -0.2, 2.26, 0.4, "SO_HA_Stal")
    return p


info = {}
for part in (skylt(), tak("SO_Fabrik_Lasttak", LW, 3.4, max(3, round(LW / 3.0) + 1), 2.2), tak("SO_Fabrik_Entretak", 2.6, 1.3, 2, 0.75), aggregat()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    used = [m for m in VIS if any(m in e[2] for e in part.b0) or any(m == q[1] for q in part.p0)]
    for m in used + list(GM.values()):
        bpy.data.materials.new(m)
    l0 = build_mesh(part.name + "_LOD0", part.b0, used, part.p0)
    l1 = build_mesh(part.name + "_LOD1", part.b1, used, part.p1)
    if "SO_HA_Skylt" in used:                        # skyltens framsida: hela texturen en gång
        for ob in (l0, l1):
            me = ob.data
            k = me.materials.find("SO_HA_Skylt")
            for poly in me.polygons:
                if poly.material_index == k:
                    for li in poly.loop_indices:
                        co = me.vertices[me.loops[li].vertex_index].co
                        me.uv_layers[0].data[li].uv = ((co.x + 4) / 8, (co.z + 1) / 2)
    h0, h1 = coplanar_report(l0), coplanar_report(l1)
    mats = list(GM.values())
    for nm, us in (("UTM_" + part.name, "Building"), ("UTM_" + part.name + "_FireGeo", "FireGeo")):
        build_mesh(nm, part.col, mats, part.pc)["usage"] = us
    for ob in bpy.context.scene.objects:
        ob.select_set(True)
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{part.name}.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True,
                             add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
    vs = [v.co for v in l0.data.vertices]
    info[part.name] = {"coplanar": [len(h0), len(h1)], "tris": sum(len(q.vertices) - 2 for q in l0.data.polygons),
                       "bounds": [round(f(v[a] for v in vs), 3) for f in (min, max) for a in (0, 2, 1)]}
    print("PART", part.name, info[part.name], h0[:8])
json.dump(info, open(OUT_JSON, "w"), indent=1)
