r"""Byggsats i Blender för de sex husen (Systembolaget, Alko, polishusen): ytor, lådor, skyltar, kontroll av ytor i samma plan, FBX.
Utbruten ur tools\\butik\\lanthandel.py. Enfusion-koordinater (x öster, y upp, z norr); Blender = (x, z, y)."""
import bmesh, bpy, collections, math, os
from mathutils import Vector
TILE = 2.0
OUT = "."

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

    def quad_uv(self, c, w, h, n, reg, mat):
        """Lodrät textad ruta med mitt c, normal n (axelriktad)."""
        r = (-n[2], 0, n[0])
        u0, v0, u1, v1 = reg[:4]
        pts = [(c[0] + r[0] * w / 2 * a, c[1] + h / 2 * b, c[2] + r[2] * w / 2 * a) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.face(pts, mat, n, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def sign(self, c, w, h, n, reg, mat, t=0.03, both=False, edge="SO_Hus6_Mork", back=None):
        """Skyltlåda; c = mitten av BAKsidan (enkelsidig) eller av lådan (dubbelsidig). reg = rutan i grafikatlasen, mat = dess material."""
        ax = 0 if abs(n[0]) > .5 else 2
        o = 2 - ax
        lo, hi = [0, 0, 0], [0, 0, 0]
        lo[o], hi[o], lo[1], hi[1] = c[o] - w / 2, c[o] + w / 2, c[1] - h / 2, c[1] + h / 2
        s = n[ax]
        a, b = (c[ax] - t / 2, c[ax] + t / 2) if both else sorted((c[ax] + s * .006, c[ax] + s * (.006 + t)))
        lo[ax], hi[ax] = a, b
        pos, neg = (3, 2) if ax == 0 else (5, 4)
        self.box(lo, hi, edge, (pos, neg) if both else ((pos,) if s > 0 else (neg,)))
        for sg in ((1, -1) if both else (s,)):
            cc = list(c); cc[ax] = b if sg > 0 else a
            nn = [0, 0, 0]; nn[ax] = sg
            self.quad_uv(cc, w, h, nn, reg, mat)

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
