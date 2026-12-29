r"""blender -b --python tools\forskola\hela.py -- <fram|gard|inne|n:kapprum,n:blabaret,...>   Hela förskolan med gården, för förhandsbilder. Spelets möbler visas inte."""
import math, sys
from pathlib import Path
import bpy, numpy as np
H = Path(__file__).resolve().parent
RT = H.parents[1]
sys.path[:0] = [str(H), str(H.parent / "miljo")]
import bild, plan
from fsk_mat import MAT
vy = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="cycles")
s = bild.scen((1800, 1100), 48, .8)
s.view_settings.view_transform = "Standard"
s.view_settings.exposure = .55
FBX = RT / ".tmp/forskola/fbx"
las = {}


def modell(n):
    if n not in las:
        with bpy.data.libraries.load(str(FBX / f"SO_Fsk_{n}.blend")) as (a, b):
            b.objects = [o for o in a.objects if o.endswith("_LOD0")]
        las[n] = b.objects[0].data
    return las[n]


def stall(me, x, y, z, yaw=0):
    o = bpy.data.objects.new("o", me)
    o.location, o.rotation_euler = (x, z, y), (0, 0, -math.radians(yaw))
    s.collection.objects.link(o)


d = np.load(RT / ".tmp/forskola/barracks_01.npz", allow_pickle=True)
P, F, M = d["P"], d["F"], d["M"]
INNE_ = vy == "inne" or vy.startswith("n:") and vy.split(",")[0] not in ("n:gunga", "n:grind", "n:entre", "n:altan")
if INNE_:
    keep = P[F][:, :, 1].max(1) < 2.75
    P = P.copy()
    hi = P[F][:, :, 1]
    keep |= (hi.min(1) < 1.0) & (hi.max(1) > 2.0) & (M == 3)
    P[:, 1] = np.minimum(P[:, 1], 2.6)
    F, M = F[keep], M[keep]
me = bpy.data.meshes.new("hus")
me.from_pydata([(p[0], p[2], p[1]) for p in P.tolist()], [], F.tolist())
for n, c in (("vagg", (.40, .39, .36)), ("detalj", (.42, .40, .35)), ("tak", (.09, .092, .095)), ("inne", (.55, .50, .41))):
    me.materials.append(bild.material(n, c, 0, .7))
me.polygons.foreach_set("material_index", M.astype("i4"))
stall(me, 0, 0, 0)
if not INNE_:
    stall(modell("Fasad"), 0, 0, 0)
stall(modell("Entre"), 0, 0, 13.80), stall(modell("Altan"), 0, 0, -16.225, 180)
if INNE_:
    stall(modell("Rum"), 0, 0, 0), stall(modell("Fonster"), 0, 0, 0)
    for n, x, y, z, yaw in plan.INNE:
        if n not in plan.V and y < 2.5:
            stall(modell(n), x, y, z, yaw)
LEK = (("Gungor", -3.6, -1.2, 0), ("Torn", 2, -2.8, 0), ("Sandlada", 2.9, 3.2, 0), ("Alg", -.6, 2.4, 25), ("Alg", -2.1, 3, 340), ("Skylt", -5.6, 3.6, 20))
for n, x, z, yaw in plan.GARD if not INNE_ else ():
    if n == "LEKPLATS":
        for l, a, b, w in LEK:
            fore = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=str(RT / f"mod/SkandinaviskaObjekt/Assets/Props/Nordic/Utemiljo/SO_Lek_{l}.fbx"))
            for o in [o for o in bpy.data.objects if o not in fore]:
                if o.type == "MESH" and o.name.split(".")[0].endswith("LOD0"):
                    stall(o.data, x + a, 0, z + b, w)
                    print("LEK", o.name, [round(v, 2) for v in o.dimensions], [m.name for m in o.data.materials])
                bpy.data.objects.remove(o)
    elif n == "Grind":
        stall(modell("Grind_Stolpar"), x, 0, z), stall(modell("Grind_Blad"), x - .598, 0, z, 35)
    elif n not in ("BREVLADA", "VIMPEL", "Barmark", "Grasmatta_03"):
        stall(modell(n), x, 0, z, yaw)
D = RT / ".tmp/forskola/tex"
ERS = {"tra": (.30, .22, .13), "betong": (.33, .325, .31), "stal": (.35, .36, .37), "plat": (.10, .105, .11), "sand": (.45, .36, .23)}
GISS = (("Rod", (.33, .05, .035)), ("Gul", (.5, .33, .06)), ("Bla", (.06, .15, .30)), ("Gron", (.08, .20, .08)), ("Sand", (.45, .36, .23)), ("Stal", (.3, .3, .31)), ("Skylt", (.5, .5, .45)))
for m in bpy.data.materials:
    k = m.name.split("SO_Fsk_")[-1].rsplit("_", 1)[0]
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N.get("Principled BSDF") or N.new("ShaderNodeBsdfPrincipled")
    if not N.get("Material Output"):
        L.new(b.outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0])
    if "SO_Fsk_" not in m.name or k not in MAT:
        if m.name.startswith("SO_"):
            for i in list(b.inputs["Base Color"].links):
                L.remove(i)
            b.inputs["Base Color"].default_value = (*next((c for g, c in GISS if g.lower() in m.name.lower()), (.30, .21, .12)), 1)
            b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = .7, 0
            f = RT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Utemiljo/Data" / f"SO_Utemiljo_{next((k for k in ('LekSkylt', 'LekTra', 'LekAnde') if k in m.name), 'x')}_BCR.tif"
            if f.exists():                                                             # lekplatsens egna texturer
                t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
                mi = N.new("ShaderNodeMix"); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1; mi.inputs[7].default_value = (.7, .7, .7, 1)
                L.new(t.outputs[0], mi.inputs[6]), L.new(mi.outputs[2], b.inputs["Base Color"])
        continue
    tx, farg, ti, ro, metall, _ = MAT[k]
    c = (*(ERS.get(k) or farg or ((.52, .50, .47) if k == "bjork" else (.61, .61, .6))), 1)
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = c, metall if k == "spegel" else 0, 1. if k.startswith("plysch") else min(1, .55 * ro)
    f = D / f"SO_Fsk_{tx}_BCR.tif"
    if f.exists():
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
        mi = N.new("ShaderNodeMix"); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1
        mi.inputs[7].default_value = c
        if k in ("slit", "slit2", "vaxt", "gras"):
            m.blend_method = "BLEND" if k in ("slit", "slit2") else "HASHED"
            t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(D / f"SO_Fsk_{tx}_A.tif"), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"
            L.new(t2.outputs[0], b.inputs["Alpha"])
        nf = D / f"SO_Fsk_{tx}_NMO.tif"
        if nf.exists():
            t3 = N.new("ShaderNodeTexImage"); t3.image = bpy.data.images.load(str(nf), check_existing=True); t3.image.colorspace_settings.name = "Non-Color"; t3.image.alpha_mode = "CHANNEL_PACKED"
            sep, com, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeCombineColor"), N.new("ShaderNodeNormalMap")
            L.new(t3.outputs[0], sep.inputs[0]), L.new(sep.outputs[0], com.inputs[0]), L.new(sep.outputs[1], com.inputs[1]); com.inputs[2].default_value = 1
            L.new(com.outputs[0], nm.inputs[1]), L.new(nm.outputs[0], b.inputs["Normal"])
        L.new(t.outputs[0], mi.inputs[6]), L.new(mi.outputs[2], b.inputs["Base Color"])
gr = bild.material("gras", (.10, .15, .045), 0, 1)
N, L = gr.node_tree.nodes, gr.node_tree.links
no, ra = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB")
no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 900, 8
ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = (.045, .08, .02, 1), (.17, .23, .08, 1)
L.new(no.outputs[0], ra.inputs[0]), L.new(ra.outputs[0], N["Principled BSDF"].inputs["Base Color"])
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.004))
bpy.context.object.data.materials.append(gr)
sol = bpy.data.objects["sol"]
KAM = {"fram": ((13, 31, 3.4), (.3, 9, 1.5), 34, (50, 0, 150)), "gard": ((-19, -43, 9.5), (.5, -22, .3), 34, (48, 0, -28)), "inne": ((15, -23, 22), (.3, -1.5, 0), 34, (35, 0, 20)),
       "n:kapprum": ((2.2, 9.3, 1.15), (5.2, 13.3, .75), 24, (42, 0, 20)), "n:blabaret": ((2.7, 4.9, 1.1), (5.6, -.6, .5), 22, (42, 0, 20)), "n:atelje": ((2.6, -2.4, 1.1), (5.8, -7.2, .55), 22, (42, 0, 20)),
       "n:skotrum": ((-2.4, 9.9, 1.2), (-6.6, 12.6, .7), 22, (42, 0, 20)), "n:lingonet": ((2.6, -9.6, 1.1), (5.6, -14.8, .4), 22, (42, 0, 20)), "n:matrum": ((-2.6, -2.2, 1.1), (-5.8, -6.8, .5), 22, (42, 0, 20)),
       "n:vilrum": ((-2.5, -9.4, 1.1), (-5.6, -14.4, .2), 22, (42, 0, 20)), "n:fonster": ((5.35, 3.55, 1.52), (7.1, 3.95, 1.42), 30, (52, 0, -60)), "n:fonster2": ((4.6, -14.6, 1.6), (7.1, -14.1, 1.45), 30, (52, 0, -60)), "n:fonster3": ((-4.7, -2.9, 1.6), (-7.1, -3.3, 1.4), 30, (52, 0, 60)), "n:korridor": ((.6, 5.6, 1.1), (-.5, -10, .8), 24, (42, 0, 20)),
       "n:gardin1": ((5.75, -13.7, 1.75), (7.0, -13.55, 1.7), 32, (52, 0, -60)), "n:gardin2": ((5.75, 4.4, 1.75), (7.0, 4.5, 1.7), 32, (52, 0, -60)), "n:gardin3": ((5.6, -3.0, 1.75), (7.0, -2.9, 1.7), 32, (52, 0, -60)),
       "n:gunga": ((-3.6, -24.2, 1.1), (2, -29.6, .5), 26, (48, 0, -28)), "n:altan": ((-5.2, -22.6, 1.8), (.3, -17.0, .7), 26, (48, 0, -28)), "n:grind": ((-7.4, -20.2, 1.1), (-9.1, -15.5, .6), 32, (48, 0, -28)), "n:entre": ((-4.4, 19.6, 1.2), (1, 13.9, 1.2), 26, (50, 0, 150))}
for vy in vy.split(","):
    a, b, lins, sr = KAM[vy]
    sol.rotation_euler = [math.radians(q) for q in sr]
    bild.ta(RT / f".tmp/forskola/hela_{vy.replace(':', '_')}.png", a, b, lins)
