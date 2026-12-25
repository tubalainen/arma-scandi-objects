r"""Förhandsbilder i Blender: blender.exe -b --factory-startup --python tools\moraklocka\preview.py -- <.tmp\moraklocka>"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
T = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(n, farg=None, bild=None, metall=0, r=.55):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Metallic"].default_value, p.inputs["Roughness"].default_value = metall, r
    if farg:
        p.inputs["Base Color"].default_value = (*farg, 1)
    else:
        i = m.node_tree.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(str(bild))
        i.image.alpha_mode = "CHANNEL_PACKED"
        m.node_tree.links.new(i.outputs[0], p.inputs["Base Color"])
    return m


MS, SV = mat("ms", (.45, .26, .08), metall=.9, r=.35), mat("sv", (.02, .02, .02))
for k, (v, lod) in enumerate((("Bla", 0), ("Gra", 0), ("Rod", 0), ("Bla", 1), ("Bla", 2))):
    with bpy.data.libraries.load(str(T / "in/../SO_Moraklocka.blend")) as (a, b):
        b.objects = [f"Moraklocka_LOD{lod}"]
    o = b.objects[0]
    o.parent = None
    o.modifiers.clear()
    for h, grader in (("HourHand", 304), ("MinuteHand", 54)):        # 10:09
        g, a = o.vertex_groups[h].index, math.radians(grader)
        for w in o.data.vertices:
            if any(e.group == g and e.weight > .5 for e in w.groups):
                x, z = w.co.x, w.co.z - 1.745
                w.co.x, w.co.z = x * math.cos(a) - z * math.sin(a), 1.745 + z * math.cos(a) + x * math.sin(a)
    sc.collection.objects.link(o)
    o.location = (-k * .95 if k < 3 else -k * .95 - .8, 0, 0)
    for i, s in enumerate(o.data.materials):
        o.data.materials[i] = MS if "Massing" in s.name else SV if "Svart" in s.name else mat(v + str(k), bild=T / f"in/Data/SO_Moraklocka_{v}_BCR.tif")
for loc, rot, f in (((0, 0, 0), (0, 0, 0), (.20, .12, .06)), ((0, -.202, 0), (math.pi / 2, 0, 0), (.52, .50, .42))):
    bpy.ops.mesh.primitive_plane_add(size=30, location=loc, rotation=rot)
    bpy.context.object.data.materials.append(mat("yta", f))
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.8, .87, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .55
s = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
s.data.energy, s.data.size, s.location = 170, 2, (2.2, 3.2, 2.9)
s.rotation_euler = (Vector((-1, 0, 1)) - s.location).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(s)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = 48, True
sc.view_settings.view_transform = "Standard"
(T / "pre").mkdir(exist_ok=True)
for k, a, b, v, x, y in (("tre", (-.95, 4.2, 1.35), (-.95, 0, 1.06), 38, 1400, 1200), ("nara", (.0, 1.35, 1.72), (0, 0, 1.70), 34, 1000, 1000), ("sida", (1.5, 1.5, 1.5), (-.05, 0, 1.05), 62, 900, 1200), ("lod", (-4.1, 3.6, 1.3), (-4.1, 0, 1.06), 40, 1000, 1100)):
    cam.data.angle = math.radians(v)
    a, b = Vector(a), Vector(b)
    cam.location, cam.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = x, y, str(T / "pre" / f"{k}.png")
    bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
