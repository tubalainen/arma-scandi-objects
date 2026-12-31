r"""blender --python provbild.py -- <mapp> <ut.png> <namn:x,namn:x,...> <avstånd> <mitt-x> <mitt-z> [bredd höjd]"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent)); import scen as S  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; M = Path(A[0]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = S.gpu()
for q in A[2].split(","):
    n, _, x = q.partition(":"); x = float(x or 0); o, V, G = S.plagg(M, n, x); h = V[G["hank"]].mean(0)
    S.ror([(x, 0, .0), (x, .045, -.012), (x, .062, .004), (x, .060, .022)], .0045, (.32, .32, .31), .35, 1.); S.ror([(x, .002, -.03), (x, .004, .0), (x, .002, .03)], .011, (.32, .32, .31), .4, 1.)
    if n in S.PX:
        for dx in (-.004, 0, .004): S.ror([(x - .02, h[1], h[2] - .004), (x - .013 + dx, .045, .004), (x + .013 + dx, .045, .004), (x + .02, h[1], h[2] - .004)], .0035, (.02, .021, .023), .8)
def fl(P, farg, bump=0.):
    me = bpy.data.meshes.new("f"); me.from_pydata(P, [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("f", me); sc.collection.objects.link(o); m = bpy.data.materials.new("f"); m.use_nodes = True; T, K = m.node_tree.nodes, m.node_tree.links; b = T["Principled BSDF"]; b.inputs["Roughness"].default_value = .7; t = T.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 3.; t.inputs["Detail"].default_value = 8; c = T.new("ShaderNodeMix"); c.data_type = "RGBA"; c.inputs[6].default_value = (*[q * .88 for q in farg], 1); c.inputs[7].default_value = (*farg, 1); co = T.new("ShaderNodeTexCoord"); K.new(co.outputs["Object"], t.inputs[0]); K.new(t.outputs[0], c.inputs[0]); K.new(c.outputs[2], b.inputs["Base Color"]); me.materials.append(m)
fl([(-4, 0, -3), (4, 0, -3), (4, 0, 2), (-4, 0, 2)], (.50, .47, .39)); fl([(-4, .002, -.055), (4, .002, -.055), (4, .002, .055), (-4, .002, .055)], (.42, .29, .17))
av, mx, mz = map(float, A[3:6]); l = bpy.data.lights.new("l", "AREA"); l.energy, l.size = 42, .9; lo = bpy.data.objects.new("l", l); sc.collection.objects.link(lo); lo.location = (mx + 1.2, 1.7, .9); lo.rotation_euler = (Vector((mx, 0, -.3)) - lo.location).to_track_quat("-Z", "Y").to_euler(); w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.78, .84, .92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42; sc.world = w
c = bpy.data.cameras.new("c"); k = bpy.data.objects.new("c", c); sc.collection.objects.link(k); k.location = (mx - .25 * av, av, mz + .15); k.rotation_euler = (Vector((mx, .06, mz)) - k.location).to_track_quat("-Z", "Y").to_euler(); c.angle = math.radians(50); sc.camera = k; sc.cycles.samples = 96; sc.view_settings.view_transform = "AgX"
sc.render.resolution_x, sc.render.resolution_y = (int(A[6]), int(A[7])) if len(A) > 7 else (1800, 1100); sc.render.filepath = str(Path(A[1]).resolve()); bpy.ops.render.render(write_still=True)
