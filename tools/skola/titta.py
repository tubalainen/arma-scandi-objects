r"""blender -b --python tools\skola\titta.py -- <ut.jpg> <kol> <avstand> <vinkel> namn...   Rendering med de riktiga texturerna."""
import os, sys, math
from pathlib import Path
import bpy
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parent / "forskola"), str(H.parent / "miljo")]
import bild
from fsk_mat import MAT
RT = H.parents[1]
D = next(p for p in RT.parents if (p / ".tmp/forskola/tex").exists()) / ".tmp/forskola/tex"; KL = RT / ".tmp/klad/m"
ut, kol, avs, vin, *namn = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="cycles")
s = bild.scen((1500, 1100), 40, .8)
s.view_settings.view_transform = "Standard"
obs = []
for n in namn:
    n, _, l = n.partition("@")                                                        # Namn@3 visar LOD3
    with bpy.data.libraries.load(str(RT / f".tmp/sk/SO_Skola_{n}.blend")) as (a, b):
        b.objects = [o for o in a.objects if o.endswith("_LOD" + (l or "0"))]
    obs.append(b.objects[0])
kol, x, y, rad, hogst = int(kol), 0., 0., 0., 0.
BB = [[1e9] * 3, [-1e9] * 3]
for i, o in enumerate(obs):
    s.collection.objects.link(o)
    P = [v.co for v in o.data.vertices]
    lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
    if i % kol == 0 and i:
        x, y, rad = 0., y - rad - .5, 0.
    o.location = (-(x - lo[0]), y - hi[1], 0 if lo[2] > -.05 else -lo[2])
    x += hi[0] - lo[0] + .35
    rad = max(rad, hi[1] - lo[1])
    for p in P:
        for k in range(3):
            BB[0][k], BB[1][k] = min(BB[0][k], p[k] + o.location[k]), max(BB[1][k], p[k] + o.location[k])
for m in bpy.data.materials:
    k = m.name.split("SO_Fsk_")[-1].rsplit("_", 1)[0]
    if m.name.startswith(("SO_Skola_Bok", "SO_Skola_Plagg", "SO_Skola_Verkstad")):                               # skolans egna atlaser
        a = "bok" if "Bok" in m.name else "verk" if "Verkstad" in m.name else "plagg"; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); b, u, bu = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeBump"); L.new(b.outputs[0], u.inputs[0])
        f, r, h = (N.new("ShaderNodeTexImage") for _ in range(3)); f.image, r.image, h.image = (bpy.data.images.load(str(KL / f"{a}_{x}.png"), check_existing=True) for x in ("farg", "matt", "hojd" if a == "bok" else "normal")); r.image.colorspace_settings.name = h.image.colorspace_settings.name = "Non-Color"; L.new(f.outputs[0], b.inputs["Base Color"]), L.new(r.outputs[0], b.inputs["Roughness"])
        if a == "bok": bu.inputs["Distance"].default_value = 72.8 / 1380; L.new(h.outputs[0], bu.inputs["Height"]), L.new(bu.outputs[0], b.inputs["Normal"])
        else: nm = N.new("ShaderNodeNormalMap"); L.new(h.outputs[0], nm.inputs[1]), L.new(nm.outputs[0], b.inputs["Normal"])
        continue
    if m.name.startswith(("SO_Skola_Grafik", "SO_Skola_Slit", "SO_Skola_Forrad")):
        a, DD = m.name[9:16].strip("_").split("_")[0], RT / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Skola/Inredning/Data"; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); b, u, t = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(DD / f"SO_Skola_{a}_BCR.tif"), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"; L.new(b.outputs[0], u.inputs[0]), L.new(t.outputs[0], b.inputs["Base Color"]), L.new(t.outputs[1], b.inputs["Roughness"])
        if a == "Slit": q = N.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(str(DD / "SO_Skola_Slit_A.tif"), check_existing=True); q.image.colorspace_settings.name = "Non-Color"; L.new(q.outputs[0], b.inputs["Alpha"])
        continue
    if k not in MAT:
        continue
    tx, farg, ti, ro, me, _ = MAT[k]
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N.get("Principled BSDF") or N.new("ShaderNodeBsdfPrincipled")
    if not N.get("Material Output"):
        L.new(b.outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0])
    f = D / f"SO_Fsk_{tx}_BCR.tif"
    c = (*(farg or (1, 1, 1)), 1)
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = c, me, min(1, .5 * ro)
    if f.exists():
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
        mi = N.new("ShaderNodeMix"); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1
        mi.inputs[7].default_value = c
        L.new(t.outputs[0], mi.inputs[6]), L.new(mi.outputs[2], b.inputs["Base Color"]), L.new(t.outputs[1], b.inputs["Roughness"])
    if k == "sand" and not f.exists():
        b.inputs["Base Color"].default_value = (.42, .34, .23, 1)
    if k in ("slit", "slit2"):                                                                    # dekaler: täckning
        t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(D / f"SO_Fsk_{tx}_A.tif"), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"
        L.new(t2.outputs[0], b.inputs["Alpha"])
    if k == "vaxt":                                                                    # blad: täckning och lite genomsken
        t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(D / "SO_Fsk_Vaxt_A.tif"), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"
        L.new(t2.outputs[0], b.inputs["Alpha"])
if os.environ.get("HYLLA"):                                                       # spelets hylla runt sakerna, ur vanilj.py:s npz; står där modellens origo hamnar
    import numpy as np
    d = np.load(os.environ["HYLLA"]); me = bpy.data.meshes.new("hylla"); me.from_pydata([(a, c, b) for a, b, c in d["P"].tolist()], [], d["F"][:, ::-1].tolist()); o = bpy.data.objects.new("hylla", me); s.collection.objects.link(o); o.location = obs[0].location; o.location.z = 0; obs[0].location.z = 0; me.materials.append(bild.material("hylltra", (.30, .22, .14)))
    BB[0][2], BB[1][2] = .1, 2.3
g = bild.material("golv", (.42, .40, .36))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, BB[0][2] - .001))
bpy.context.object.data.materials.append(g)
c = [(BB[0][k] + BB[1][k]) / 2 for k in range(3)]
A = float(avs)
v, h = (float(q) for q in vin.split(","))
bild.ta(ut, (c[0] + A * math.sin(math.radians(v)) * math.cos(math.radians(h)), c[1] + A * math.cos(math.radians(v)) * math.cos(math.radians(h)), c[2] + A * math.sin(math.radians(h))), c, 40)
