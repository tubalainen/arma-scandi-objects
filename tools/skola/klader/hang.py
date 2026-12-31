r"""blender --python tools\skola\klader\hang.py -- <mapp> <plagg,plagg|alla>      hänger plaggen i hanken på en krok mot väggen (tygsimulering) -> <plagg>_sim.npz
Körs bara på processorn; ingen bild ritas."""
import json, math, sys, time
from pathlib import Path
import bpy, numpy as np
from mathutils import noise, Vector
A = sys.argv[sys.argv.index("--") + 1:]; M = Path(A[0]); N = [p.stem for p in M.glob("*.npz") if "_" not in p.stem] if A[1] == "alla" else A[1].split(",")
# vikt per punkt, böjstyvhet, dragstyvhet, dämpning, tygets tjocklek mot sig själv
TYG = {"Parkas": (.34, 16, 30, 8, .0045), "Tackjacka": (.26, 40, 34, 10, .0038), "Skaljacka": (.22, 6, 24, 6, .003), "Huvtroja": (.36, 5, 16, 10, .004), "Ullrock": (.45, 26, 34, 12, .0038), "Ryggsack": (.05, 14, 30, 10, .003), "Ryggsack2": (.05, 14, 30, 10, .003), "Pennfodral": (.02, 3, 25, 10, .002), "Gympapase": (.03, 1.5, 22, 8, .003)}
TRYCK = float(A[2]) if len(A) > 2 else 6.                                              # väskornas fyllning
FRAMES = 170 if not A[1].startswith(('Rygg', 'Penn', 'Gymp')) else 110
for nr, helt in enumerate(sorted(N)):
    namn, _, lage = helt.partition('@')                                                    # plagg@stol = hängt över en stolsrygg
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t0 = time.time(); d = np.load(M / f"{namn}.npz"); G = json.loads(str(d["G"])); p = json.loads(str(d["p"])); V = d["V"].copy(); rnd = np.random.default_rng(90 + nr); f0 = rnd.uniform(0, 50)
    for k in range(len(V)):                                                              # plagget är aldrig helt platt eller spegelvänt lika när det hängs upp
        q = V[k]; a = noise.noise_vector(Vector((q[0] * 5 + f0, q[2] * 5, f0))); V[k] = q + np.array([.004 * a[0], .016 * a[1] + .012, .003 * a[2]])
    V[:, 1] = np.maximum(V[:, 1], .012 if not lage else -9); me = bpy.data.meshes.new(namn); KN = [(a, b) for r, b in G.get('remfast', []) for a in r]; me.from_pydata(V.tolist(), KN, d["T"].tolist()); o = bpy.data.objects.new(namn, me); sc.collection.objects.link(o); g = o.vertex_groups.new(name="hank"); g.add(G["hank"], 1., "REPLACE")
    pl = dict(rotation=(-math.pi / 2, 0, 0), location=(0, 0, 0)) if not lage and p['hang'] != 'golv' else dict(location=(0, 0, V[:, 2].min() - (.45 if lage else .004)))
    bpy.ops.mesh.primitive_plane_add(size=4, **pl); v = bpy.context.object; v.modifiers.new("k", "COLLISION"); v.collision.thickness_outer = .004; v.collision.cloth_friction = 12
    bpy.ops.mesh.primitive_cylinder_add(radius=.007, depth=.075, rotation=(math.pi / 2, 0, 0), location=(0, .038, .012 if p['hang'] == 'hank' and not lage else 1.6)); kr = bpy.context.object; kr.modifiers.new("k", "COLLISION"); kr.collision.thickness_outer = .003
    if lage:                                                                             # ryggbrickan 39 x 20 cm inne i plagget, axlarna vilar på den
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, .035, -.185 if p['luva'] == 0 else V[G['hals_bak'][0]][2] - .118)); b = bpy.context.object; b.scale = (.37, .012, .20); b.rotation_euler.x = math.radians(8); q = b.modifiers.new("r", "BEVEL"); q.width = .004; q.segments = 3; b.modifiers.new("k", "COLLISION"); b.collision.thickness_outer = .003; b.collision.cloth_friction = 30; print("BRICKA", list(b.location))
    m = o.modifiers.new("tyg", "CLOTH"); c, k = m.settings, m.collision_settings; vikt, boj, drag, damp, tj = TYG[namn]; c.quality = 7; c.mass = vikt; c.air_damping = 1.; c.tension_stiffness = c.compression_stiffness = drag; c.shear_stiffness = drag * .45; c.bending_stiffness = boj; c.tension_damping = c.compression_damping = damp; c.bending_damping = 1.; c.pin_stiffness = 1
    if not lage and p["hang"] != "golv": c.vertex_group_mass = "hank"
    if lage and p["luva"]: hb = o.vertex_groups.new(name="nacke"); hb.add([int(i) for i in G["hals_bak"]], 1., "REPLACE"); c.vertex_group_mass = "nacke"          # nacken vilar på ryggens överkant, tung luva drar annars ner tröjan
    if p['hang'] in ('vaska', 'golv') or namn == 'Gympapase': c.use_pressure = True; c.uniform_pressure_force = TRYCK; c.use_sewing_springs = True; c.sewing_force_max = 40; c.air_damping = 4 if p['hang'] != 'golv' else 12
    k.use_collision = True; k.distance_min = .003; k.use_self_collision = True; k.self_distance_min = tj; k.collision_quality = 2; k.self_friction = 8; m.point_cache.frame_end = FRAMES; sc.frame_end = FRAMES
    for f in range(1, FRAMES + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).data; W = np.array([q.co for q in ev.vertices]); np.savez(M / f"{helt}_sim.npz", V=W); print("HANGT", helt, round(time.time() - t0), "s", W.min(0).round(3), W.max(0).round(3), "ändlig", np.isfinite(W).all(), flush=True)
