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
        q = V[k]; a = noise.noise_vector(Vector((q[0] * 5 + f0, q[2] * 5, f0))); V[k] = q + np.array([.004 * a[0], .016 * a[1] + .012, .003 * a[2]]) * ((.4, .25, .4) if p.get("galge") else 1) + ([0, .009, 0] if p.get("galge") else 0)
    if p.get("galge"): D0 = d["V"]; ax = np.where((np.abs(D0[:, 1] - .030) < 1e-4) & (np.abs(D0[:, 0]) > .045) & (np.abs(D0[:, 0]) < p["galge"] - .004) & (D0[:, 2] > -.035))[0]; V[ax] = D0[ax] + [0, .012, 0]; G["hank"] = sorted({*G["hank"], *map(int, ax)}); print("AXLAR", namn, len(ax))          # axelsömmarna vilar på galgen
    V[:, 1] = np.maximum(V[:, 1], .012 if not lage and not p.get('galge') else -9); me = bpy.data.meshes.new(namn); KN = [(a, b) for r, b in G.get('remfast', []) for a in r]; me.from_pydata(V.tolist(), KN, d["T"].tolist()); o = bpy.data.objects.new(namn, me); sc.collection.objects.link(o); g = o.vertex_groups.new(name="hank"); g.add(G["hank"], 1., "REPLACE")
    pl = dict(rotation=(-math.pi / 2, 0, 0), location=(0, 0, 0)) if not lage and p['hang'] != 'golv' else dict(location=(0, 0, V[:, 2].min() - (.45 if lage else .004)))
    bpy.ops.mesh.primitive_plane_add(size=4, **pl); v = bpy.context.object; v.modifiers.new("k", "COLLISION"); v.collision.thickness_outer = .004; v.collision.cloth_friction = 12
    bpy.ops.mesh.primitive_cylinder_add(radius=.007, depth=.075, rotation=(math.pi / 2, 0, 0), location=(0, .038, .012 if p['hang'] == 'hank' and not lage and not p.get('luva') else 1.6)); kr = bpy.context.object; kr.modifiers.new("k", "COLLISION"); kr.collision.thickness_outer = .003
    for sx in (-1, 1) if p.get("fack") else ():                                          # förskolans kapprad: hyllans sidor trycker ihop plagget när det hängs in
        bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.scale = (.02, .5, 2); b.modifiers.new("k", "COLLISION"); b.collision.thickness_outer = .003; b.collision.cloth_friction = 2
        for fr, x in ((1, .45), (70, p["fack"] + .01)): b.location = (sx * x, .25, -.3); b.keyframe_insert("location", frame=fr)
    if p.get("galge"):                                                                   # ingen vägg; galgen ligger inne i plagget och växer till full tjocklek så att tyget aldrig börjar i den
        v.location.y = -3; gz = lambda x: .012 - .31 * abs(x)                                  # noqa: E731
        for sx in (-1, 1):
            a, b_ = Vector((0, .042, gz(0))), Vector((sx * p["galge"], .042, gz(p["galge"]))); bpy.ops.mesh.primitive_cylinder_add(radius=.008, depth=(b_ - a).length, location=(a + b_) / 2, rotation=(b_ - a).to_track_quat("Z", "Y").to_euler()); q = bpy.context.object; q.modifiers.new("k", "COLLISION"); q.collision.thickness_outer = .002; q.collision.cloth_friction = 20
            for fr, s in ((1, .15), (30, 1.)): q.scale = (s, s, 1); q.keyframe_insert("scale", frame=fr)
    if lage:                                                                             # ryggbrickan 39 x 20 cm inne i plagget, axlarna vilar på den
        # ryggstödet börjar smalt under plagget och skjuts upp inuti det, så att tyget aldrig börjar inne i skivan
        BR = Vector((0, .035, V[G['hals_bak'][0]][2] - .118)); NED = Vector((0, 0, V[:, 2].min() - BR.z - .16)); fast = []
        bpy.ops.mesh.primitive_cube_add(size=1, location=BR); b = bpy.context.object; b.scale = (.392, .016, .204); b.rotation_euler.x = math.radians(8); fast.append((b, BR.copy(), Vector((.25, .016, .204)), b.scale.copy(), 0.))
        for sx in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(radius=.012, depth=.26, location=BR + Vector((sx * .157, .012, -.055)), rotation=(math.radians(7), 0, 0)); q = bpy.context.object; fast.append((q, q.location.copy(), Vector((1, 1, 1)), Vector((1, 1, 1)), -sx * .06))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, BR.y + .222, BR.z - .277)); e = bpy.context.object; e.scale = (.40, .39, .014); fast.append((e, e.location.copy(), e.scale.copy(), e.scale.copy(), 0.))
        for b, L1, S0, S1, dx in fast:
            for fr, L, S in ((1, L1 + NED + Vector((dx, 0, 0)), S0), (45, L1 + Vector((dx, 0, 0)), S0), (62, L1, S1)): b.location = L; b.scale = S; b.keyframe_insert("location", frame=fr); b.keyframe_insert("scale", frame=fr)
            if b is not e and len(b.data.vertices) == 8: q = b.modifiers.new("r", "BEVEL"); q.width = .004; q.segments = 3
            b.modifiers.new("k", "COLLISION"); b.collision.thickness_outer = .004; b.collision.thickness_inner = .02; b.collision.cloth_friction = 25
        FR = 170
    m = o.modifiers.new("tyg", "CLOTH"); c, k = m.settings, m.collision_settings; vikt, boj, drag, damp, tj, *tryck = p.get("tyg") or TYG[namn]; tryck = tryck[0] if tryck else drag; c.quality = 7; c.mass = vikt; c.air_damping = 1.; c.tension_stiffness = drag; c.compression_stiffness = tryck; c.shear_stiffness = tryck * .45; c.bending_stiffness = boj; c.tension_damping = c.compression_damping = damp; c.bending_damping = 1.; c.pin_stiffness = 1
    if not lage and p["hang"] != "golv": c.vertex_group_mass = "hank"
    if p.get('luvlut'):                                                                  # luvan är mjuk mot kroppen, annars står den rakt upp över kroken
        kg = o.vertex_groups.new(name='kropp')
        for i, z in enumerate(V[:, 2]): kg.add([i], float(np.clip((.03 - z) / .03, 0, 1)), 'REPLACE')
        c.vertex_group_bending = c.vertex_group_structural_stiffness = c.vertex_group_shear_stiffness = 'kropp'; c.bending_stiffness_max = boj; c.tension_stiffness_max = drag; c.compression_stiffness_max = tryck; c.shear_stiffness_max = tryck * .45
        c.bending_stiffness = 3.5; c.tension_stiffness = 30; c.compression_stiffness = 15; c.shear_stiffness = 7
    if lage: hb = o.vertex_groups.new(name="nacke"); hb.add([int(i) for i in G["hals_bak"]], 1., "REPLACE"); c.vertex_group_mass = "nacke"          # nacken vilar på ryggens överkant, tung luva drar annars ner tröjan
    if p['hang'] in ('vaska', 'golv') or namn == 'Gympapase': c.use_pressure = True; c.uniform_pressure_force = TRYCK; c.use_sewing_springs = True; c.sewing_force_max = 40; c.air_damping = 4 if p['hang'] != 'golv' else 12
    if p.get("luft"): c.use_pressure = True; c.uniform_pressure_force = p["luft"]          # tjock väv håller formen utan stora invikta veck
    k.use_collision = True; k.distance_min = .003; k.use_self_collision = True; k.self_distance_min = tj; k.collision_quality = 3 if lage else 2; k.self_friction = 8; slut = FR if lage else FRAMES; c.quality = 8 if lage else 7; m.point_cache.frame_end = slut; sc.frame_end = slut
    for f in range(1, slut + 1):
        if p.get('luvlut'): w = max(0., 1 - f / 70); sc.gravity = (p['luvlut'] * 4 * w, 9 * w, -9.81)          # luftas ut från väggen först, så att luvan faller framåt och inte bakåt
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).data; W = np.array([q.co for q in ev.vertices]); np.savez(M / f"{helt}_sim.npz", V=W); print("HANGT", helt, round(time.time() - t0), "s", W.min(0).round(3), W.max(0).round(3), "ändlig", np.isfinite(W).all(), flush=True)
    if lage: q = W - np.array(BR); a = math.radians(8); y = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a); z = -q[:, 1] * math.sin(a) + q[:, 2] * math.cos(a); print("INUTI", helt, int(((np.abs(q[:, 0]) < .195) & (np.abs(y) < .006) & (np.abs(z) < .10)).sum()), "av", len(W), flush=True)
