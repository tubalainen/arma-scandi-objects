"""Förhandsbilder i Cycles: ljus, kamera och ark. Används av lommannen.py och fontan.py."""
import bpy, math
from mathutils import Vector


def scen(res=(700, 1000), samples=48, himmel=.9):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "GPU", samples, True
    s.render.resolution_x, s.render.resolution_y = res
    s.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("w")
    s.world, w.use_nodes = w, True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .70, .80, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = himmel
    L = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    L.data.energy, L.data.angle = 3.2, .03
    L.rotation_euler = (math.radians(48), 0, math.radians(35))
    s.collection.objects.link(L)
    k = bpy.data.objects.new("kam", bpy.data.cameras.new("kam"))
    s.collection.objects.link(k)
    s.camera = k
    return s


def ta(fil, fran, mot, lins=50):
    s, k = bpy.context.scene, bpy.context.scene.camera
    k.location, k.data.lens = fran, lins
    k.rotation_euler = (Vector(mot) - Vector(fran)).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = str(fil)
    bpy.ops.render.render(write_still=True)


def material(namn, farg, metall=0., strav=.6):
    m = bpy.data.materials.new(namn)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*farg, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metall, strav
    return m
