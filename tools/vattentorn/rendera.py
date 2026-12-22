r"""Provbilder utan Workbench: FBX + vanilla-texturer i Cycles (fönster och dörrar som enkla skivor).
    blender.exe -b --factory-startup --python tools\vattentorn\rendera.py -- <svamp|tegel> <bildprefix>"""
import json, math, re, sys
from pathlib import Path
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
R = Path(__file__).resolve().parents[2]
T = R / ".tmp/vattentorn"
I = json.loads((T / f"{a[0]}.json").read_text(encoding="utf-8"))
src = (R / "tools/vattentorn/gen_vattentorn.py").read_text(encoding="utf-8")
ns = {}
exec(re.search(r"^T = \{.*?\n     \"planks\".*?\}$", src, re.S | re.M).group(0).replace("T = ", "TX = ", 1), ns)
exec(re.search(r"^MATS = \{.*?\}$", src, re.S | re.M).group(0), ns)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(T / f"{I['name']}.fbx"))
for ob in list(bpy.data.objects):
    if ob.type == "MESH" and ob.name not in ("VTorn_LOD0", "VTornRuin_LOD0"):
        bpy.data.objects.remove(ob)
def mat(m, tex, col, tile, rough=.8, metal=0):
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n.get("Principled BSDF") or n.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    if not tex:
        b.inputs["Base Color"].default_value = col
        return
    im = n.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(tex)
    mp, uv = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord")
    mp.inputs["Scale"].default_value = (tile, tile, 1)
    l.new(uv.outputs["UV"], mp.inputs[0]); l.new(mp.outputs[0], im.inputs[0])
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
    l.new(im.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = col
    l.new(mx.outputs[2], b.inputs["Base Color"])
for m in list(bpy.data.materials):
    k = m.name.split(".")[0].replace("SO_VTorn_", "")
    if k == "Streak":
        mat(m, None, (.055, .05, .04, 1), 1, .9)
        n, l = m.node_tree.nodes, m.node_tree.links
        im = n.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(T / "png/SO_VTorn_Streak.png")); im.image.colorspace_settings.name = "Non-Color"
        mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .75
        l.new(im.outputs[0], mu.inputs[0]); l.new(mu.outputs[0], n["Principled BSDF"].inputs["Alpha"])
    elif k in ns["MATS"]:
        t, c, tile = ns["MATS"][k]
        mat(m, str(T / "png" / ("SO_VTorn_Copper.png" if t == "koppar" else ns["TX"][t][2].split("/")[1] + ".png")), [float(v) for v in c.split()], tile)
def new(name, col, rough):
    m = bpy.data.materials.new(name); mat(m, None, col, 1, rough); return m
G, FR, DO = new("glas", (.02, .025, .03, 1), .08), new("karm", (.8, .8, .78, 1), .5), new("dorr", (.22, .25, .28, 1) if a[0].startswith("svamp") else (.2, .11, .06, 1), .5)
def slab(x, z, y, ang, w, h, d, m, off=0, u=0):
    s, c = math.sin(math.radians(ang)), math.cos(math.radians(ang))
    P = [(x + s * (off + n) + c * (u + i), y + j, z + c * (off + n) - s * (u + i)) for n in (-d / 2, d / 2) for i, j in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]
    me = bpy.data.meshes.new("s"); me.from_pydata([(p[0], p[2], p[1]) for p in P], [], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new("s", me))
INT = len(a) > 2
for o in I["openings"]:
    if o["kind"] == "opening":
        continue
    w, h, g = o["w"], o["h"], (o["x"], o["z"])
    if o["kind"] == "window":
        if not INT:
            slab(*g, o["y"], o["a"], w, h, .01, G, .05)
        for u, ww, y, hh in ((-w / 2 + .035, .07, 0, h), (w / 2 - .035, .07, 0, h), (0, w, 0, .07), (0, w, h - .07, .07)) + (((0, .05, 0, h), (0, w, h * .6, .04)) if o["model"] == "w142" else ()):
            slab(*g, o["y"] + y, o["a"], ww, hh, .06, FR, .05, u)
    else:
        slab(*g, o["y"], o["a"], w, h, .05, DO, o["t"] / 2 - .1)
bpy.ops.mesh.primitive_plane_add(size=900); gr = new("gras", (.07, .1, .03, 1), 1); bpy.context.object.data.materials.append(gr)
sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .72, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
sun = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN")); sun.data.energy = 3; sun.data.angle = .05; sun.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(sun)
sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 6
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 900, 1200
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .05
Y, A1 = I["YT"], I["A1"]
pol = lambda r, g, y: (r * math.sin(math.radians(g)), y, r * math.cos(math.radians(g)))
if INT:
    V = [("schakt", (.2, 1.8, -2.4), (0, 2.8, 1), 15)]
    V += [("huv", pol(2.2, A1 + 70, Y + 1.7), pol(1.6, A1 - 60, Y + .5), 15), ("drift", (1.7, 1.9, -3.4), (-1, 1.2, -7), 16)] if a[0].startswith("svamp") else [("trumma", pol(3.7, 330, Y + 1.7), pol(3.4, 60, Y + 1.2), 16)]
    for n, (c, t, _) in {v[0]: v[1:] for v in V}.items():
        L = bpy.data.objects.new("l", bpy.data.lights.new("l", "POINT")); L.data.energy = 120; L.data.shadow_soft_size = .2; L.location = (c[0] * .8, c[2] * .8, c[1] + .5); sc.collection.objects.link(L)
else:
    V = [("hel", (-24, 1.7, -40) if a[0].startswith("svamp") else (-15, 1.7, -28), (0, 14.5, 0), 28), ("entre", (-6, 1.8, -14) if a[0].startswith("svamp") else (-4, 1.8, -10), (0, 3.5, -2), 28)]
    if a[0] == "tegel":
        V.append(("trumma", (-9, 13, -14), (0, 19.8, 0), 30))
    else:
        V.append(("tak", (-13, 32, -14), (0, 26, 0), 26))
if a[0].endswith("ruin"):
    V = [("fram", (-13, 5, -19), (0, 1.6, 0), 28), ("bak", (15, 7, 14), (0, 1.4, 0), 28)]
for n, c, t, lens in V:
    cam.location = (c[0], c[2], c[1]); cam.data.lens = lens
    d = Vector((t[0] - c[0], t[2] - c[2], t[1] - c[1])); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{a[1]}{a[0]}_{n}.png"; bpy.ops.render.render(write_still=True)
