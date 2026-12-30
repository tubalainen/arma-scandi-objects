r"""blender -b --factory-startup --python tools\nyahus\rad.py -- <ut.png> <fx,fy,fz> <mx,my,mz> <lins> <Namn[:dx]>...   Närbild av enskilda modeller i rad, baksidor genomskinliga som i spelet."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenrit import *  # noqa: F401,F403
a = sys.argv[sys.argv.index("--") + 1:]; s = borja((1400, 900), 40, .9, .45); mark(((.30, .29, .27, 1), (.34, .33, .30, 1))); f, m = ([float(q) for q in b.split(",")] for b in a[1:3])
for i, n in enumerate(a[4:]): n, dx = (n.split(":") + [i * 1.4])[:2]; stall(modell(W / f"fbx/SO_{n}.blend"), float(dx), 0, 0)
for t in list(bpy.data.materials):
    if not t.use_nodes or "gras" in t.name: continue
    N, L = t.node_tree.nodes, t.node_tree.links; ut = next((x for x in N if x.type == "OUTPUT_MATERIAL"), None); b = ut and ut.inputs[0].links and ut.inputs[0].links[0].from_node
    if b: g, tr, mx = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); L.new(g.outputs["Backfacing"], mx.inputs[0]), L.new(b.outputs[0], mx.inputs[1]), L.new(tr.outputs[0], mx.inputs[2]), L.new(mx.outputs[0], ut.inputs[0])
ta(Path(a[0]).resolve(), f, m, float(a[3]), (50, 0, 160))
