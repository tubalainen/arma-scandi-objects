r"""blender -b --factory-startup --python tools\nyahus\visa.py -- <scen.json> <ut-prefix> <vy,vy,...>
Vyer: fram bak hoger vanster (ute), plan:<y> (rakt uppifrån med allt över y bortskuret), snitt:<y> (snett uppifrån, bortskuret över y).
Spelets modell med grova färger efter materialnamn. +Z (framåt) pekar uppåt i planerna."""
import hashlib, json, math, sys
from pathlib import Path
import bpy, numpy as np
H = Path(__file__).resolve().parent; RT = H.parents[1]; sys.path.insert(0, str(H.parent / "miljo")); import bild  # noqa: E401,E702
scen, ut, vyer = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module="cycles")
s = bild.scen((1400, 1000), 24, .9); s.view_settings.view_transform = "Standard"; s.view_settings.exposure = .3
ut = str(Path(ut).resolve())
if "--cycles" not in sys.argv:                                       # snabbt: Blenders egen visning med kantskuggor
    s.render.engine = "BLENDER_WORKBENCH"; h_ = s.display.shading; h_.light, h_.color_type, h_.show_cavity, h_.cavity_type, h_.show_shadows = "STUDIO", "MATERIAL", True, "BOTH", False
MT = {}


def mat(n):
    if n not in MT:
        l = n.lower(); h = hashlib.md5(l.encode()).digest()
        c = next((c for k, c in (("glass", (.25, .35, .4)), ("roof", (.3, .13, .09)), ("floor", (.35, .27, .2)), ("decal", None), ("prt_", None), ("mlod", None), ("ext", (.62, .55, .42)), ("int", (.6, .62, .6))) if k in l), tuple(.15 + .5 * h[i] / 255 for i in range(3)))
        if c and ("ext" in l or "int" in l): c = tuple(q * (.75 + .4 * h[3 + i] / 255) for i, q in enumerate(c))
        MT[n] = c and bild.material(n, c)
        if c: MT[n].diffuse_color = (*c, 1)
    return MT[n]


L = [o for o in json.loads(Path(scen).read_text()) if o.get("npz")]; ALLT = []
for o in L:
    d = np.load(o["npz"], allow_pickle=False); P = d["P"] @ np.array(o["R"]).T + np.array(o["p"]); mats = json.loads(str(d["mats"])); ALLT.append((P, d["F"], d["M"], mats))


def bygg(kap=1e9):
    for ob in [q for q in s.collection.objects if q.type == "MESH"]: bpy.data.objects.remove(ob)
    for P, F, M, mats in ALLT:
        namn = [m[0] for m in mats] or ["okand"]; ok = np.array([mat(namn[min(m, len(namn) - 1)]) is not None for m in range(max(M.max() + 1, len(namn)))])
        f = ok[M] & (P[F][:, :, 1].min(1) < kap)
        if not f.any(): continue
        Q = P.copy(); Q[:, 1] = np.minimum(Q[:, 1], kap); me = bpy.data.meshes.new("m"); me.from_pydata([(p[0], p[2], p[1]) for p in Q.tolist()], [], F[f].tolist())
        for m in namn: me.materials.append(mat(m))
        me.polygons.foreach_set("material_index", np.minimum(M[f], len(namn) - 1).astype("i4")); ob = bpy.data.objects.new("o", me); s.collection.objects.link(ob)


P0 = ALLT[0][0]; lo, hi = P0.min(0), P0.max(0); print("BOX", lo.round(2), hi.round(2)); c = (lo + hi) / 2; R = float(np.linalg.norm(hi - np.array([lo[0], 0, lo[2]])))
g = None
for v in vyer.split(","):
    k, _, y = v.partition(":"); kap = float(y) if y else 1e9; bygg(kap); cam = s.camera.data; cam.type = "PERSP"
    if not y:
        bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0)); bpy.context.object.data.materials.append(bild.material("mark", (.2, .25, .13))); bpy.context.object.data.materials[0].diffuse_color = (.2, .25, .13, 1)
        a = dict(fram=(.55, .85), bak=(-.6, -.8), hoger=(.95, -.3), vanster=(-.95, .3))[k]; m = (c[0], c[2], hi[1] * .42)
        bild.ta(f"{ut}_{k}.png", (c[0] + a[0] * R * 1.35, c[2] + a[1] * R * 1.35, hi[1] * .55 + 1), m, 32)
    elif k == "plan":
        cam.type = "ORTHO"; cam.ortho_scale = max(hi[0] - lo[0], (hi[2] - lo[2]) * 1.4) + 2; bild.ta(f"{ut}_plan{y}.png", (c[0], c[2] - .001, 40), (c[0], c[2], 0))
    else:
        bild.ta(f"{ut}_snitt{y}.png", (c[0] + R * .5, c[2] - R * .75, kap + R * 1.0), (c[0], c[2], kap - 1.5), 36)
