r"""blender --python tools\skola\klader\hang.py -- <mapp> <plagg,plagg|alla>      hänger plaggen i hanken på en krok mot väggen (tygsimulering) -> <plagg>_sim.npz
Körs bara på processorn; ingen bild ritas."""
import json, math, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import noise, Vector
A = sys.argv[sys.argv.index("--") + 1:]; M = Path(A[0]); N = [p.stem for p in M.glob("*.npz") if "_" not in p.stem] if A[1] == "alla" else A[1].split(",")
# vikt per punkt, böjstyvhet, dragstyvhet, dämpning, tygets tjocklek mot sig själv
TYG = {"Parkas": (.34, 16, 30, 8, .0045), "Tackjacka": (.26, 28, 28, 10, .007), "Skaljacka": (.22, 6, 24, 6, .003), "Huvtroja": (.36, 5, 16, 10, .0045), "Ullrock": (.45, 24, 32, 12, .0055)}
FRAMES = 170
for nr, namn in enumerate(sorted(N)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t0 = time.time(); d = np.load(M / f"{namn}.npz"); G = json.loads(str(d["G"])); p = json.loads(str(d["p"])); V = d["V"].copy(); rnd = np.random.default_rng(90 + nr); f0 = rnd.uniform(0, 50)
    for k in range(len(V)):                                                              # plagget är aldrig helt platt eller spegelvänt lika när det hängs upp
        q = V[k]; a = noise.noise_vector(Vector((q[0] * 5 + f0, q[2] * 5, f0))); V[k] = q + np.array([.004 * a[0], .016 * a[1] + .012, .003 * a[2]])
    V[:, 1] = np.maximum(V[:, 1], .012); me = bpy.data.meshes.new(namn); me.from_pydata(V.tolist(), [], d["T"].tolist()); o = bpy.data.objects.new(namn, me); sc.collection.objects.link(o); g = o.vertex_groups.new(name="hank"); g.add(G["hank"], 1., "REPLACE")
    bpy.ops.mesh.primitive_plane_add(size=4, rotation=(-math.pi / 2, 0, 0), location=(0, 0, 0)); v = bpy.context.object; v.modifiers.new("k", "COLLISION"); v.collision.thickness_outer = .004; v.collision.cloth_friction = 12
    bpy.ops.mesh.primitive_cylinder_add(radius=.007, depth=.075, rotation=(math.pi / 2, 0, 0), location=(0, .038, .012 if p['hang'] == 'hank' else .4)); kr = bpy.context.object; kr.modifiers.new("k", "COLLISION"); kr.collision.thickness_outer = .003
    m = o.modifiers.new("tyg", "CLOTH"); c, k = m.settings, m.collision_settings; vikt, boj, drag, damp, tj = TYG[namn]; c.quality = 9; c.mass = vikt; c.air_damping = 1.; c.tension_stiffness = c.compression_stiffness = drag; c.shear_stiffness = drag * .45; c.bending_stiffness = boj; c.tension_damping = c.compression_damping = damp; c.bending_damping = 1.; c.vertex_group_mass = "hank"; c.pin_stiffness = 1
    k.use_collision = True; k.distance_min = .003; k.use_self_collision = True; k.self_distance_min = tj; k.collision_quality = 3; k.self_friction = 8; m.point_cache.frame_end = FRAMES; sc.frame_end = FRAMES
    for f in range(1, FRAMES + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).data; W = np.array([q.co for q in ev.vertices]); np.savez(M / f"{namn}_sim.npz", V=W); print("HANGT", namn, round(time.time() - t0), "s", W.min(0).round(3), W.max(0).round(3), "ändlig", np.isfinite(W).all(), flush=True)
