r"""Bildark av våra egna modeller, så att varje möbel kan granskas för sig: sticker något ut för långt, svävar något, ser det ut så i ett riktigt hem?
    python tools\feedback\blend.py tools\feedback\modellark.py <utmapp> <regex på sökvägen> [per ark]
Ritas med våra egna texturer (.tif bredvid .edds), spelets ytor i lagrets färg. Dessutom: lösa delar som inte nuddar något annat skrivs ut."""
import bmesh, bpy, math, re, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ut, rx, *r = sys.argv[sys.argv.index("--") + 1:]; PER = int(r[0]) if r else 20; ROOT = Path(__file__).resolve().parents[2]; MOD = ROOT / "mod/SkandinaviskaObjekt"; UT = Path(ut); UT.mkdir(parents=True, exist_ok=True)
EMAT = {p.stem: p for p in MOD.rglob("SO_*.emat")}; F = [p for p in sorted((MOD / "Assets").rglob("SO_*.fbx")) if re.search(rx, p.as_posix())]


def yta(m):
    """Materialet får vår textur eller lagrets färg."""
    n = re.sub(r"(_[0-9A-F]{16})?(\.\d+)?$", "", m.name); p = EMAT.get(n); m.diffuse_color = (.6, .6, .6, 1)
    if not p: return
    t = p.read_text(encoding="utf-8-sig"); c = re.search(r"\n Color(?:_1)? ([\d. ]+)", t); k = [float(x) for x in c[1].split()[:3]] if c else [.8] * 3
    m.diffuse_color = (*[min(1, (x * (1.6 if "_SharedData" in t else 1)) ** .8) for x in k], 1); b = re.search(r'BCRMap "\{\w+\}([^"]+)\.edds"', t) or re.search(r'BCR_1 "\{\w+\}([^"]+)\.edds"', t); f = MOD / (b[1] + ".tif") if b else None
    if f and f.exists():
        m.use_nodes = True; i = m.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(str(f), check_existing=True); m.node_tree.nodes.active = i
    m["bild"] = bool(f and f.exists())


def losa(o):
    """Delar som svävar: ingen punkt inom 1,5 cm från en annan del, och inte på golvet."""
    me = o.data; par = list(range(len(me.vertices))); nyckel = {}

    def rot(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for v in me.vertices:
        k = tuple(round(c * 2000) for c in v.co); par[rot(v.index)] = rot(nyckel.setdefault(k, v.index))
    for p in me.polygons:
        for v in p.vertices[1:]: par[rot(v)] = rot(p.vertices[0])
    G = {}
    for p in me.polygons: G.setdefault(rot(p.vertices[0]), []).append(p)
    if len(G) < 2 or len(G) > 400: return []
    W = [o.matrix_world @ v.co for v in me.vertices]; golv = min(w.z for w in W); ut_ = []
    for g, P in G.items():
        vi = sorted({v for p in P for v in p.vertices}); A = [W[v] for v in vi]; lo = [min(a[i] for a in A) for i in range(3)]; hi = [max(a[i] for a in A) for i in range(3)]
        if max(hi[i] - lo[i] for i in range(3)) < .04 or lo[2] < golv + .02: continue
        andra = [tuple(p.vertices) for h, Q in G.items() if h != g for p in Q]; B, C = BVHTree.FromPolygons(W, andra), BVHTree.FromPolygons(W, [tuple(p.vertices) for p in P])
        if B.overlap(C) or any((t := B.find_nearest(a))[3] is not None and t[3] < .015 for a in A): continue
        if any((t := C.find_nearest(w))[3] is not None and t[3] < .015 for w in W if all(lo[i] - .02 < w[i] < hi[i] + .02 for i in range(3)) and w not in A): continue
        ut_.append((me.materials[P[0].material_index].name[:24], [round(x, 2) for x in lo], [round(x, 2) for x in hi]))
    return ut_


for a in range(0, len(F), PER):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; kol = 5; rutor = F[a:a + PER]
    for i, f in enumerate(rutor):
        fo = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=str(f)); nya = [o for o in bpy.data.objects if o not in fo]; bpy.context.view_layer.update(); syn = [o for o in nya if o.type == "MESH" and re.search(r"LOD0$", o.name)] or [o for o in nya if o.type == "MESH" and not o.name.startswith(("UTM", "UCX", "UBX", "LOD")) and "LOD" not in o.name]
        for o in nya:
            if o not in syn and o.type == "MESH": bpy.data.objects.remove(o)
        if not syn: print("TOM", f.stem); continue
        for o in syn:                                                              # slitagedekalerna är genomskinliga i spelet och täcker allt här
            bort = {i for i, m in enumerate(o.data.materials) if m and re.search("_(slit|lslit|fasadsmuts|smuts)", m.name)}
            if bort: b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[x for x in b.faces if x.material_index in bort], context="FACES"); b.to_mesh(o.data); b.free()
        for o in syn:
            if (l := losa(o)): print("LÖS", f.stem, l[:4])
        P = [o.matrix_world @ Vector(b) for o in syn for b in o.bound_box]; lo, hi = [Vector([g(p[k] for p in P) for k in range(3)]) for g in (min, max)]; m, h = (lo + hi) / 2, 1.0 / max((hi - lo).length, .01)
        front = -1 if abs(lo.y) > abs(hi.y) else 1; v = math.radians(180 + 28) if front > 0 else math.radians(28)
        from mathutils import Matrix
        X = Matrix.Translation((i % kol * 1.02, -(i // kol) * 1.0, 0)) @ Matrix.Rotation(math.radians(-90 + 22), 4, "X").inverted().inverted() @ Matrix.Rotation(v, 4, "Z") @ Matrix.Scale(h, 4) @ Matrix.Translation(-m)
        for o in syn: o.parent = None if o.parent is None else o.parent; o.matrix_world = X @ o.matrix_world
        t = bpy.data.curves.new("t", "FONT"); t.body = f.stem[3:]; t.size = .045; q = bpy.data.objects.new("t", t); q.location = (i % kol * 1.02 - .49, -(i // kol) * 1.0 - .49, .9); s.collection.objects.link(q)
    for mm in bpy.data.materials: yta(mm)
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; rad = math.ceil(len(rutor) / kol); c.ortho_scale = max(kol * 1.02, rad * 1.0); k = bpy.data.objects.new("c", c); s.collection.objects.link(k); s.camera = k; k.location = ((kol - 1) * .51, -(rad - 1) * .5, 10)
    s.render.engine = "BLENDER_WORKBENCH"; d = s.display.shading; d.light, d.color_type, d.show_cavity, d.show_object_outline = "STUDIO", "TEXTURE", True, True; d.show_shadows = False
    s.view_settings.view_transform = "Standard"; s.view_settings.exposure = .8; w = bpy.data.worlds.new("w"); s.world = w; w.color = (.32, .36, .42); s.render.resolution_x, s.render.resolution_y = 2000, int(2000 * rad / (kol * 1.02)); s.render.filepath = str(UT / f"ark{a // PER:02}.png"); bpy.ops.render.render(write_still=True); print("ARK", a // PER, len(rutor))
