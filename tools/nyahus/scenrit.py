r"""Ritar ett helt hus i Cycles för förhandsbilder: spelets delar (geometri och texturer ur vanilj/spelmat) och våra egna modeller.
Delar utan läsbara texturkoordinater får upprepad textur per plan yta (ST_-texturer) eller texturens medelfärg."""
import json, math, os, sys, time
from pathlib import Path
import bpy, numpy as np
H = Path(__file__).resolve().parent; RT = H.parents[1]; W = RT / ".tmp/nyahus"
sys.path[:0] = [str(H.parent / "miljo"), str(H)]
import bild  # noqa: E402
SPEL = json.loads((W / "spelmat.json").read_text()); _mat, _me, _med = {}, {}, {}


def medel(f):
    if f not in _med:
        im = bpy.data.images.load(f, check_existing=True); a = np.empty(len(im.pixels), "f4"); im.pixels.foreach_get(a); a = a.reshape(-1, im.channels)[::37, :3]; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); _med[f] = a.mean(0).tolist()
    return _med[f]


def bildmat(namn, tex, farg, strav=.75, metall=0., ti=(1, 1), alfa=None, nmo=None, bump=0., styrka=1.):
    m = bild.material(namn, farg, metall, strav); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    if tex:
        uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (*ti, 1); L.new(uv.outputs[0], mp.inputs[0])
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(tex), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"; L.new(mp.outputs[0], t.inputs[0])
        mi = N.new("ShaderNodeMix"); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1; mi.inputs[7].default_value = (*farg, 1); L.new(t.outputs[0], mi.inputs[6]); L.new(mi.outputs[2], b.inputs["Base Color"])
        if nmo:
            t3 = N.new("ShaderNodeTexImage"); t3.image = bpy.data.images.load(str(nmo), check_existing=True); t3.image.colorspace_settings.name = "Non-Color"; t3.image.alpha_mode = "CHANNEL_PACKED"; L.new(mp.outputs[0], t3.inputs[0])
            sep, com, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeCombineColor"), N.new("ShaderNodeNormalMap"); L.new(t3.outputs[0], sep.inputs[0]), L.new(sep.outputs[0], com.inputs[0]), L.new(sep.outputs[1], com.inputs[1]); com.inputs[2].default_value = 1
            L.new(com.outputs[0], nm.inputs[1]), L.new(nm.outputs[0], b.inputs["Normal"])
        elif bump:
            bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .01; L.new(t.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"])
        if alfa:
            t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(alfa), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"; L.new(mp.outputs[0], t2.inputs[0]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = styrka; L.new(t2.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], b.inputs["Alpha"])
    return m


def glas(namn="glas"):
    m = bild.material(namn, (.75, .8, .8), 0, .05); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = .22; return m


def spelmat(namn, har_uv):
    k = (namn, har_uv)
    if k in _mat: return _mat[k]
    r = SPEL.get(namn, {}); l = r.get("L") or next((r[q] for q in ("L_1", "L_2", "L_3", "L_4") if q in r), None); kort = namn.split("/")[-1][:-5]
    if "glass" in kort.lower(): m = glas(kort)
    elif not l: m = None
    elif l["tex"] and (har_uv or Path(l["tex"]).name.startswith("ST_")): m = bildmat(kort + str(har_uv), l["tex"], l["farg"], ti=l["ti"])
    else: m = bild.material(kort + "_medel", tuple(a * b for a, b in zip(medel(l["tex"]) if l["tex"] else (1, 1, 1), l["farg"])), 0, .7)
    _mat[k] = m; return m


def enkelsidig(m):
    """Som i spelet: baksidan av en yta ritas inte."""
    n = m.name + "_ens"
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = m.copy(); m.name = n; N, L = m.node_tree.nodes, m.node_tree.links; ut = next(x for x in N if x.type == "OUTPUT_MATERIAL"); k = ut.inputs[0].links[0].from_socket
    g, t, b = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); L.new(g.outputs["Backfacing"], b.inputs[0]); L.new(k, b.inputs[1]); L.new(t.outputs[0], b.inputs[2]); L.new(b.outputs[0], ut.inputs[0]); return m


def delar(P, F):
    """Sammanhängande delar: ett nummer per triangel."""
    _, w = np.unique(P.round(3), axis=0, return_inverse=True); w = w.ravel(); far = np.arange(w.max() + 1)
    def rot(a):
        while far[a] != a: far[a] = far[far[a]]; a = far[a]
        return a
    for a, b, c in w[F]: far[rot(b)] = rot(a); far[rot(c)] = rot(a)
    return np.array([rot(a) for a in w[F[:, 0]]])


def lagg(P, F, M, UV, mats, namn="spel"):
    """mats[i] = material eller None (delen visas inte). P i Enfusion."""
    keep = np.array([mats[i] is not None if i < len(mats) else False for i in M]); F, M, UV = F[keep], M[keep], UV[keep].copy()
    if not len(F): return None
    T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.abs(n).argmax(1); bad = ~np.isfinite(UV[:, 0, 0])
    for ax, (u, v) in enumerate(((2, 1), (0, 2), (0, 1))):
        q = bad & (a == ax); UV[q] = np.stack([T[q][:, :, u], -T[q][:, :, v]], -1) / 2
    ny = sorted(set(M.tolist())); me = bpy.data.meshes.new(namn); me.from_pydata(P[:, [0, 2, 1]].tolist(), [], F[:, ::-1].tolist())
    uv = me.uv_layers.new(name="UVMap"); q = UV[:, ::-1].reshape(-1, 2).copy(); q[:, 1] = 1 - q[:, 1]; uv.data.foreach_set("uv", q.astype("f4").ravel())
    for i in ny: me.materials.append(mats[i])
    me.polygons.foreach_set("material_index", np.array([ny.index(i) for i in M], "i4")); me.update(); return me


def spelmodell(npz, byt=None, sk=None):
    k = (npz, repr(byt), sk is not None)
    if k not in _me:
        d = np.load(npz); mm = json.loads(str(d["mats"])); M, UV = d["M"], d["UV"]; mats = []
        for i, (slot, e) in enumerate(mm):
            u = np.isfinite(UV[M == i][:, 0, 0]).mean() > .5 if (M == i).any() else False; b = (byt or {}).get(slot, 0)
            mats.append(b if b != 0 else None if any(s in e for s in ("ecal", "PRT_", "Occl")) else spelmat(e, bool(u)))
        F = d["F"]
        if sk is not None:
            z = sk(d["P"], F, M); F, M, UV = F[z], M[z], UV[z]
        _me[k] = lagg(d["P"], F, M, UV, mats, Path(npz).stem)
    return _me[k]


def stall(me, x, y, z, yaw=0, R=None):
    from mathutils import Matrix
    if me is None: return None
    o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    if R is None: o.location, o.rotation_euler = (x, z, y), (0, 0, -math.radians(yaw))
    else:
        S = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]); A = S @ np.array(R) @ S; m = Matrix.Identity(4)
        for i in range(3):
            for j in range(3): m[i][j] = A[i][j]
        m[0][3], m[1][3], m[2][3] = x, z, y; o.matrix_world = m
    return o


def mark(farg=((.045, .08, .02, 1), (.17, .23, .08, 1)), z=-.004):
    gr = bild.material("gras", (.10, .15, .045), 0, 1); N, L = gr.node_tree.nodes, gr.node_tree.links; no, ra = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 900, 8; ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = farg; L.new(no.outputs[0], ra.inputs[0]), L.new(ra.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, z)); bpy.context.object.data.materials.append(gr)


def grafikkort(s):
    """Cycles på grafikkortet: OptiX, annars CUDA. Skriver ut vad som faktiskt är valt och varnar högt om det blir processorn. Brusborttagningen körs också på kortet, och scenen ligger kvar mellan bilderna."""
    p = bpy.context.preferences.addons["cycles"].preferences
    for typ in ("OPTIX", "CUDA"):
        try: p.compute_device_type = typ
        except TypeError: continue
        p.get_devices(); valda = [d for d in p.devices if d.type == typ]
        for d in p.devices: d.use = d.type == typ
        if valda: break
    if os.environ.get("NYAHUS_CPU"):                                                  # grafikkortet används till annat (spelet är igång): några få trådar med låg prioritet
        import ctypes
        valda = []; s.render.threads_mode, s.render.threads = "FIXED", int(os.environ["NYAHUS_CPU"]); ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    s.cycles.device = "GPU" if valda else "CPU"
    if os.environ.get("NYAHUS_FORE") != "1": s.cycles.denoising_use_gpu = bool(valda); s.render.use_persistent_data = True
    print("ENHET", s.render.engine, p.compute_device_type, s.cycles.device, "på:", [d.name for d in p.devices if d.use], "brus:", s.cycles.denoiser, "kort" if s.cycles.denoising_use_gpu else "processor", "kvar mellan bilder:", s.render.use_persistent_data, flush=True)
    if not valda: print("ENHET VARNING: INGET GRAFIKKORT, RITAR PÅ PROCESSORN", flush=True)


def borja(res=(1800, 1100), samples=48, himmel=.8, exp=.55):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module="cycles"); s = bild.scen(res, samples, himmel); s.view_settings.view_transform = "Standard"; s.view_settings.exposure = exp; s.cycles.transparent_max_bounces = 48; grafikkort(s); return s


def ta(fil, a, b, lins, sol):
    t = time.time(); bpy.data.objects["sol"].rotation_euler = [math.radians(q) for q in sol]; bild.ta(fil, a, b, lins); print("TID", Path(fil).name, round(time.time() - t, 1), "s", flush=True)


_egna, EGNA = {}, json.loads((W / "egnamat.json").read_text()) if (W / "egnamat.json").exists() else {}


def lysmat(k="lys", styrka=.34):
    m = bild.material(k, (.8, .77, .68), 0, .5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1, .88, .68, 1), styrka; return m


def flagga(x, y, z, yaw=0, w=2.4, h=1.5, n=48):
    """Flaggduken till förhandsbilden: spelets animerade duk går inte att läsa ut."""
    u = np.linspace(0, 1, n + 1); v = np.linspace(0, 1, 9); a = math.radians(yaw); P = []
    for q in u:
        for p in v: s = .16 * q ** .7 * math.sin(q * 8.5 - p * 1.1); P.append((x + w * .96 * q * math.cos(a) + s * math.sin(a), y - h * p - .16 * q * q, z - w * .96 * q * math.sin(a) + s * math.cos(a)))
    F, U = [], []
    for i in range(n):
        for j in range(8):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; k = [a_ * 9 + b_ for a_, b_ in q]
            for t in ((0, 1, 2), (0, 2, 3)): F.append([k[o] for o in t]); U.append([(u[q[o][0]], .050 + .507 * v[q[o][1]]) for o in t])
    e = next(e for e in SPEL if e.endswith("SO_Utemiljo_Flagga.emat")); m = bildmat("flagga", SPEL[e]["L"]["tex"], (1, 1, 1), .8); o = stall(lagg(np.array(P), np.array(F), np.zeros(len(F), int), np.array(U, "f4"), [m], "flagga"), 0, 0, 0); [setattr(f, "use_smooth", True) for f in o.data.polygons]


def egetmat(namn):
    """Material som i spelet: 'SO_Bst_tegel_GUID' eller 'SO_Fsk_farg_GUID'."""
    k = namn.split(".")[0]; k = k.rsplit("_", 1)[0] if k not in EGNA else k
    if k not in _egna:
        r = EGNA.get(k)
        if k.endswith("_glas"): _egna[k] = glas(k)
        elif k.endswith("_lyse"): _egna[k] = lysmat(k)
        elif r is None: _egna[k] = bild.material(k, (.5, .5, .5)); print("OKÄNT MATERIAL", namn)
        else: _egna[k] = bildmat(k, r["tex"], r["farg"], r["ro"], 0 if r["me"] < .6 else .6, (1, 1), r["alfa"], r["nmo"], styrka=r.get("styrka", 1))
    return _egna[k]


def modell(fil):
    """LOD0 ur en av våra .blend, med material för förhandsbilden."""
    if fil not in _me:
        with bpy.data.libraries.load(str(fil)) as (a, b): b.objects = [o for o in a.objects if o.endswith("_LOD0")]
        me = b.objects[0].data
        for i, m in enumerate(me.materials): me.materials[i] = egetmat(m.name)
        _me[fil] = me
    return _me[fil]


def svav(namn, tal=.03):
    """Letar slitage som ligger i luften: varje yta i ett slitagematerial ska ha en vanlig yta inom tal meter."""
    import re
    from mathutils.bvhtree import BVHTree
    P, F, S = [], [], []; bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or len(o.data.vertices) < 3 or max(o.dimensions) > 300: continue
        m = o.data; M = o.matrix_world; V = [M @ v.co for v in m.vertices]; ar = [bool(x and re.search(r"SO_\w+?_p(tegell?|putsl?|plat|golvl?|dekal|innel?|mobel)(_|$|\.)", x.name)) for x in m.materials]; n0 = len(P); P += V
        for f in m.polygons:
            if ar and ar[f.material_index]: S.append((o.data.name, [V[i] for i in f.vertices]))
            else: F.append([n0 + i for i in f.vertices])
    T = BVHTree.FromPolygons(P, F); G = {}; ut = 0.
    for n, Q in S:
        c = sum(Q, Q[0] * 0) / len(Q); d = 0
        for q in (c, *[c + (q - c) * .93 for q in Q]): d = max(d, T.find_nearest(q)[3])
        if d > tal: a = sum(((Q[i] - Q[0]).cross(Q[i + 1] - Q[0])).length / 2 for i in range(1, len(Q) - 1)); ut += a; G.setdefault((n, round(c.x), round(c.y), round(c.z)), []).append((d, a))
    dolda = {}
    for n, Q in S:                                                                                 # begravda ytor: något ligger tätt framför mitten
        k = (Q[1] - Q[0]).cross(Q[2] - Q[0])
        if k.length < 2e-3: continue
        k.normalize(); c = sum(Q, Q[0] * 0) / len(Q); h = T.ray_cast(c + k * .0002, k, .03)
        if h[0] is not None and h[1].dot(k) > .5: g = (n, round(c.x), round(c.y), round(c.z)); dolda[g] = dolda.get(g, 0) + sum(((Q[i] - Q[0]).cross(Q[i + 1] - Q[0])).length / 2 for i in range(1, len(Q) - 1))
    print(f"SVAV {namn}: dolda bakom väggen {sum(dolda.values()):.2f} m2", [(*k[1:], round(v, 2)) for k, v in sorted(dolda.items(), key=lambda t: -t[1])[:12]])
    print(f"SVAV {namn}: {len(S)} slitageytor, {sum(map(len, G.values()))} utanför, {ut:.2f} m2")
    for k, v in sorted(G.items(), key=lambda t: -sum(a for _, a in t[1]))[:25]: print("  SVAV", namn, k[0], "x,z,y", k[1:], "antal", len(v), f"längst {max(d for d, _ in v):.2f} m, yta {sum(a for _, a in v):.3f}")


def lampa(x, y, z, watt, w=1.2, d=.3, farg=(1, .93, .82), yaw=0):
    """Taklampa som lyser nedåt, Enfusion-läge."""
    l = bpy.data.lights.new("l", "AREA"); l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", w, d, watt, farg; o = bpy.data.objects.new("l", l); o.location, o.rotation_euler = (x, z, y), (0, 0, math.radians(yaw)); bpy.context.scene.collection.objects.link(o); return o


PYNT = json.loads((W / "pynt.json").read_text()) if (W / "pynt.json").exists() else {}


TAVLA = {"SO_Tavla_Big_Stadshuset": (-.445, .445, -.295, .215, .034, .6), "SO_Tavla_Big_AlgarVinter": (-.445, .445, -.295, .215, .034, .6), "SO_Tavla_Small_RottHus": (-.295, .295, -.195, .195, .024, .715), "SO_Tavla_Small_AlgSkogsbryn": (-.295, .295, -.195, .195, .024, .715)}


def duk_ram(rel):
    """Dukens mått ur ramens; bilden ligger skalenlig från texturens övre vänstra hörn."""
    P = np.load(PYNT[rel][0]["npz"])["P"]; a, b = P.min(0), P.max(0); k = .05; w, h = b[0] - a[0] - 2 * k, b[1] - a[1] - 2 * k; m = max(w, h); print("RAM", rel.split("/")[-1], a.round(2), b.round(2)); return (a[0] + k, b[0] - k, a[1] + k, b[1] - k, b[2] + .002, h / m, w / m)


def prefab(rel, x, y, z, yaw=0):
    """Ställer en befintlig prefab (se pynt.py) med dess materialbyten."""
    a = math.radians(yaw); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    kort = rel.split("/")[-1][:-3]; t = TAVLA.get(kort) or (duk_ram(rel) if "Tavla_" in kort else None)
    if "Affisch" in kort and "Tavla" not in kort and PYNT.get(rel):                      # affischens duk läses inte ur modellen
        o = PYNT[rel][0]; sl, e = next((k, v) for k, v in o["byt"].items() if "MLOD" not in v); w, h = (.297, .42) if "A3" in sl else (.594, .841); P = np.array([(-w / 2, -h / 2, .004), (w / 2, -h / 2, .004), (w / 2, h / 2, .004), (-w / 2, h / 2, .004)]) @ R.T + [x, y, z]; F = np.array([(0, 1, 2), (0, 2, 3)]); stall(lagg(P, F, np.array([0, 0]), np.array([(.72, 1), (0, 1), (0, 0), (.72, 0)], "f4")[F], [spelmat(e, True)], "affisch"), 0, 0, 0); return
    if t:                                                                              # målningen: lagren i ramens material går inte att läsa ur modellen, så duken ritas här
        o = PYNT[rel][0]; e = next(v for v in o["byt"].values() if "MLOD" not in v); x0, x1, y0, y1, zz, h, *ub = t; ub = ub[0] if ub else 1; P = np.array([(x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz)]) @ R.T + [x, y, z]; U = np.array([(ub, h), (0, h), (0, 0), (ub, 0)], "f4")
        F = np.array([(0, 1, 2), (0, 2, 3)]); stall(lagg(P, F, np.array([0, 0]), U[F], [bildmat("duk_" + rel, SPEL[e]["L_4"]["tex"], (1, 1, 1), .6, 0, (1, 1), None, None)], "duk"), 0, 0, 0)
    for o in PYNT.get(rel, []):
        if not o.get("npz"): continue
        d = np.load(o["npz"]); mm = json.loads(str(d["mats"])); byt = {}
        for i, (slot, _) in enumerate(mm):
            e = next((v for k, v in o["byt"].items() if k == slot or slot.startswith(k + "_") or k.startswith(slot)), None)
            if e: byt[slot] = spelmat(e, bool(np.isfinite(d["UV"][d["M"] == i][:, 0, 0]).mean() > .5) if (d["M"] == i).any() else False)
        k = (o["npz"], json.dumps(o["byt"]))
        if k not in _me:
            _me[k] = None; g = spelmodell.__wrapped__ if hasattr(spelmodell, "__wrapped__") else spelmodell; _me[k] = g(o["npz"], byt or None, (lambda P, F, M: np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])[:, 1] > 0) if "Matta" in rel else None)
        stall(_me[k], *(R @ np.array(o["p"]) + [x, y, z]), R=(R @ np.array(o["R"])).tolist())
