r"""Lommannen, steg 3: från lommannen.blend till spelets modell. Två körningar som kan gå samtidigt efter "nat".

    blender.exe -b --factory-startup --python tools\miljo\lom_spel.py -- <fbx-mapp> <mats.json> <ut.json> <lommannen.blend> nat|baka_brons|baka_berg|export
nat:    gles modell, UV, avståndsmodeller -> lom_nat.blend
baka_*: ytorna bakas till .npy (lom_tex.py gör .tif av dem)
export: SO_Lommannen.fbx (på klippan) och SO_Lommannen_Lag.fbx (samma klippa nedsänkt 0,80 m, utan skylt)"""
import bpy, bmesh, json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grafik  # noqa: E402
ARG = sys.argv[sys.argv.index("--") + 1:]
OUT, BLEND, STEG = Path(ARG[0]), *(ARG[3:5] + ["", ""])[:2]
NAT, PRE = str(OUT / "lom_nat.blend"), "lom"
PX, SNO = 2048, 1
BUR = (.03, .08)                                                            # hur långt bakningen letar efter den täta ytan


def ny(namn, me, mats=()):
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    return o


def valj(*obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def gles(o, tri):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tri:
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio, m.use_collapse_triangulate = tri / n, True
        valj(o)
        bpy.ops.object.modifier_apply(modifier="d")


def uv(o, storre=None):
    """Automatisk utbredning; storre(center) ger skalfaktor per yta (ansiktet får fler bildpunkter)."""
    valj(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0, area_weight=.3, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if storre:                                                              # hela öar skalas lika: öns medelläge avgör
        bm = bmesh.new()
        bm.from_mesh(o.data)
        L = bm.loops.layers.uv.active
        kvar = set(bm.faces)
        while kvar:
            f0 = kvar.pop()
            o_, ko = [f0], [f0]
            while ko:
                f = ko.pop()
                for l in f.loops:
                    for m in l.edge.link_loops:
                        g = m.face
                        if g in kvar and any((m[L].uv - x[L].uv).length < 1e-6 for x in (l, l.link_loop_next)):
                            kvar.discard(g)
                            o_.append(g)
                            ko.append(g)
            s = storre(sum((f.calc_center_median() for f in o_), Vector()) / len(o_))
            if s != 1:
                for f in o_:
                    for l in f.loops:
                        l[L].uv *= s
        bm.to_mesh(o.data)
        bm.free()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=.0012, rotate=True, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def berg_uv(o):
    """Framsida, baksida och ovansida som tre öar i verklig skala. Under marken trycks höjden ihop."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    L = bm.loops.layers.uv.verify()
    top = max(v.co.z for v in bm.verts)
    for f in bm.faces:
        c, n = f.calc_center_median(), f.normal
        for l in f.loops:
            p = l.vert.co
            if n.z > .75 and c.z > .75:
                l[L].uv = (p.x + 6, p.y)
            else:
                a = math.atan2(p.x, -p.y)                                   # 0 = fram
                if abs(math.atan2(c.x, -c.y)) > math.pi / 2:
                    a = (a if a > 0 else a + 2 * math.pi) + 6
                l[L].uv = (a * .56, p.z if p.z > -.05 else -.05 + (p.z + .05) * .2)
    bm.to_mesh(o.data)
    bm.free()
    valj(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=.004, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def nat():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    dg = bpy.context.evaluated_depsgraph_get()
    MAL = {"huvud": 13000, "rock": 12000, "byxor": 5000, "fjadrar": 42000, "fjall": 13000, "krage": 1400, "keps": 1600, "skarm": 500, "rutor": 2600, "sla": 900, "slag1": 300, "slag-1": 300, "ficka1": 160, "ficka-1": 160, "skarp": 600, "skoV": 1200, "skoH": 1200, "oga0": 250, "oga1": 250}
    delar, berg, led = [], None, {}
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH" or o.name in ("mark", "Cube") or (o.name.startswith("Cube")):
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.transform(o.matrix_world)
        me.materials.clear()
        delar.append((o.name, me))
    bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    fig = []
    for namn, me in delar:
        o = ny("d_" + namn, me)
        if namn == "klippa":
            berg = o
            continue
        gles(o, MAL.get(namn, 700))
        co = np.array([v.co for v in o.data.vertices])
        t = o.data.attributes.new("tyg", "FLOAT", "POINT")                  # veck i tyget: rock och byxor
        t.data.foreach_set("value", np.full(len(co), 1. if namn in ("rock", "byxor", "sla") else 0., np.float32))
        a = o.data.attributes.new("blank", "FLOAT", "POINT")
        if namn.startswith("sko"):                                          # tårna är blankslitna av alla händer
            y = (co[:, 1].max() - co[:, 1]) / np.ptp(co[:, 1])
            k = np.clip((y - .38) / .40, 0, 1)
            a.data.foreach_set("value", (k * k * (3 - 2 * k)).astype(np.float32))
        if namn.startswith(("knapp", "spanne")):
            a.data.foreach_set("value", np.full(len(co), .7, np.float32))
        g = o.data.attributes.new("del", "INT", "POINT")
        kod = {"huvud": 1, "rock": 2, "byxor": 3, "fjadrar": 4, "fjall": 4, "keps": 1, "skarm": 1, "krage": 1}.get(namn, 3)
        g.data.foreach_set("value", np.full(len(co), kod, np.int32))
        fig.append(o)
    print({o.name: len(o.data.polygons) for o in fig})
    valj(*fig)
    bpy.ops.object.join()
    brons = bpy.context.object
    brons.name = brons.data.name = "brons0"
    brons.data.shade_smooth()
    hz = [v.co for v in brons.data.vertices]
    topp = max(hz, key=lambda p: p.z).copy()
    uv(brons, lambda c: 2.0 if (c - topp).length < .42 else 1.0)
    # berget: tätt original för bakningen, gles kopia till spelet
    tat = berg
    tat.name = "berg_tat"
    b0 = ny("berg0", berg.data.copy())
    gles(b0, 9000)
    b0.data.shade_smooth()
    berg_uv(b0)
    for bas, tal in ((brons, (30000, 9000)), (b0, (3000, 900))):
        for i, t in enumerate(tal, 1):
            o = ny(bas.name[:-1] + str(i), bas.data.copy())
            gles(o, t)
    print("NAT", {o.name: len(o.data.polygons) for o in bpy.data.objects}, "topp", tuple(round(x, 2) for x in topp))
    bpy.ops.wm.save_as_mainfile(filepath=NAT)


class Nod:
    """Kortare skrivsätt för materialnoder."""
    def __init__(s, m):
        m.use_nodes = True
        s.n, s.l = m.node_tree.nodes, m.node_tree.links
        s.n.clear()

    def __call__(s, typ, _ut=0, _attr={}, **k):
        n = s.n.new("ShaderNode" + typ)
        for a, v in _attr.items():
            setattr(n, a, v)
        for a, v in k.items():
            i = n.inputs[int(a[1:])] if a[0] == "i" and a[1:].isdigit() else n.inputs[a]
            s.l.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, "default_value", v)
        return n.outputs[_ut]

    def ma(s, op, a, b=0., c=0., klamp=False):
        return s("Math", _attr={"operation": op, "use_clamp": klamp}, i0=a, i1=b, i2=c)

    def ramp(s, x, a, b):                                                   # mjukt steg
        return s("MapRange", _attr={"interpolation_type": "SMOOTHSTEP"}, i0=x, i1=a, i2=b)

    def mix(s, f, a, b):
        return s("Mix", 2, _attr={"data_type": "RGBA"}, i0=f, i6=(*a, 1) if isinstance(a, tuple) else a, i7=(*b, 1) if isinstance(b, tuple) else b)

    def mixf(s, f, a, b):
        return s("Mix", 0, _attr={"data_type": "FLOAT"}, i0=f, i2=a, i3=b)

    def brus(s, sk, det=4., vec=None):
        return s("TexNoise", 0, Scale=sk, Detail=det, **({"Vector": vec} if vec else {}))


def kanaler(brons):
    """Ytorna som noder: färg, strävhet, metall, AO, höjd; vanlig och snöig."""
    m = bpy.data.materials.new("b")
    N = Nod(m)
    geo = N.n.new("ShaderNodeNewGeometry")
    P, sep = geo.outputs["Position"], N.n.new("ShaderNodeSeparateXYZ")
    N.l.new(geo.outputs["Normal"], sep.inputs[0])
    kord = N.n.new("ShaderNodeSeparateXYZ")
    N.l.new(P, kord.inputs[0])
    nz, z = sep.outputs[2], kord.outputs[2]
    ao = N("AmbientOcclusion", 1, _attr={"samples": 24}, Distance=.07 if brons else .10)
    aos = N("AmbientOcclusion", 1, _attr={"samples": 24}, Distance=.35)
    upp = N("AmbientOcclusion", 1, _attr={"samples": 24}, Distance=1.2, Normal=N("CombineXYZ", 0, i0=0., i1=0., i2=1.))
    if brons:
        blank = N("Attribute", 2, _attr={"attribute_name": "blank"})
        fl = N.brus(7, 6, P)
        rinn = N.brus(1., 5, N("Mapping", 0, Vector=P, Scale=(26., 26., 2.2)))   # regnets ränder: utdragna på höjden
        pat = N.ma("ADD", N.ma("MULTIPLY", N.ma("SUBTRACT", 1., ao), 1.55), N.ma("MULTIPLY", N.ma("SUBTRACT", fl, .5), .9))
        pat = N.ma("ADD", pat, N.ma("MULTIPLY", N.ma("SUBTRACT", rinn, .52), .85))
        pat = N.ma("ADD", pat, N.ma("MULTIPLY", nz, .06))
        pat = N.ma("MULTIPLY", N.ramp(pat, .52, 1.0), N.ma("SUBTRACT", 1., blank))
        morkt = N.mix(N.ramp(fl, .3, .7), (.058, .037, .023), (.088, .056, .033))
        gron = N.mix(N.ramp(N.brus(30, 4, P), .35, .65), (.070, .130, .105), (.120, .195, .158))
        farg = N.mix(N.ma("MULTIPLY", pat, .85), morkt, gron)
        farg = N.mix(blank, farg, (.205, .128, .062))
        farg = N.mix(N.ma("MULTIPLY", N.ma("SUBTRACT", 1., ao), .55), farg, (.02, .022, .018))
        stravt = N.mixf(blank, N.mixf(pat, N.mixf(fl, .40, .56), .85), .27)
        metall = N.mixf(blank, N.mixf(pat, .75, .05), .95)
        if PRE == "alg":                                                    # mattare brons än Lommannens: mörk patina i fördjupningarna, ingen ärg
            djup = N.ma("MULTIPLY", N.ma("SUBTRACT", 1., ao), 2.4, klamp=True)
            pat = N.ma("MULTIPLY", N.ramp(N.ma("ADD", N.ma("MULTIPLY", N.brus(4.5, 6, P), .6), N.ma("MULTIPLY", rinn, .4)), .42, .66), N.ma("SUBTRACT", 1., blank))
            farg = N.mix(N.ma("MULTIPLY", pat, .75), (.074, .048, .030), (.040, .031, .023))
            farg = N.mix(blank, farg, (.120, .078, .042))
            farg = N.mix(N.ma("MULTIPLY", djup, .85), farg, (.016, .015, .012))
            stravt = N.mixf(blank, N.mixf(djup, N.mixf(pat, .60, .72), .86), .46)
            metall = N.mixf(blank, N.mixf(djup, N.mixf(pat, .62, .42), .15), .80)
        hojd = N.ma("ADD", N.ma("MULTIPLY", N.brus(55, 3, P), .0010), N.ma("MULTIPLY", N.brus(260, 2, P), .00025))
        tyg = N("Attribute", 2, _attr={"attribute_name": "tyg"})
        veck = N("TexNoise", 0, Scale=1., Detail=2., Distortion=.6, Vector=N("Mapping", 0, Vector=P, Scale=(13., 13., 4.2), Rotation=(.0, .55, .0)))
        hojd = N.ma("ADD", hojd, N.ma("MULTIPLY", N.ma("MULTIPLY", N.ramp(veck, .30, .70), .020), tyg))
    else:
        korn = N("TexVoronoi", 1, Vector=P, Scale=330.)
        g = N("SeparateColor", 0, i0=korn)
        ljus = N.mix(N.ramp(g, .28, .34), (.105, .105, .110), (.300, .285, .270))
        ljus = N.mix(N.ma("MULTIPLY", N.ramp(g, .82, .86), .8), ljus, (.400, .375, .350))
        ljus = N.mix(.35, ljus, (.250, .240, .230))                        # kornen är 4 mm och svaga: granit, inte leopard
        flack = N.brus(3.1, 6, P)
        farg = N.mix(N.ma("MULTIPLY", N.ramp(flack, .45, .75), .35), ljus, (.17, .165, .15))
        lav = N.ma("MULTIPLY", N.ramp(N.brus(16, 6, P), .60, .68), N.ramp(N.brus(2.3, 2, P), .50, .62))
        if PRE == "grund":                                                 # hållen sten i staden: ingen lav, svaga rinnmärken under listerna, grönt bara i fogar och mot marken
            li, ho = (N("Attribute", 2, _attr={"attribute_name": n}) for n in ("rinn", "hojd"))
            strimma = N.ma("MULTIPLY", N.ramp(N.brus(1., 5, N("Mapping", 0, Vector=P, Scale=(30., 30., 1.6))), .46, .66), N.ma("MULTIPLY", li, li))
            lav = N.ma("MULTIPLY", lav, 0.)
            farg = N.mix(N.ma("MULTIPLY", strimma, .55), farg, (.105, .105, .095))
        farg = N.mix(N.ma("MULTIPLY", lav, .7), farg, (.30, .31, .21))
        mossa = N.ma("MULTIPLY", N.ramp(z, .32, -.02), N.ramp(N.brus(12, 6, P), .42, .62))
        if PRE == "grund":
            mossa = N.ma("MULTIPLY", N.ma("ADD", N.ramp(ho, .16, 0.), N.ma("MULTIPLY", N.ma("SUBTRACT", 1., ao), .9), klamp=True), N.ramp(N.brus(12, 6, P), .38, .62))
        farg = N.mix(N.ma("MULTIPLY", mossa, .65), farg, (.075, .090, .038))
        farg = N.mix(N.ma("MULTIPLY", N.ma("SUBTRACT", 1., ao), .75), farg, (.045, .045, .038))
        farg = N.mix(1., (0., 0., 0.), N("VectorMath", 0, _attr={"operation": "MULTIPLY"}, i0=farg, i1=(.40, .40, .41)))
        stravt, metall = N.mixf(g, .78, .88), N.ma("ADD", 0., 0.)
        hojd = N.ma("ADD", N.ma("MULTIPLY", N.brus(120, 4, P), .0016), N.ma("MULTIPLY", N.brus(26, 5, P), .004))
    # snö: på ytor som ser himlen och lutar högst ca 50 grader, med ojämn kant
    sno = N.ma("ADD", nz, N.ma("MULTIPLY", N.ma("SUBTRACT", N.brus(19, 5, P), .5), .75))
    sno = N.ma("MULTIPLY", N.ramp(sno, .52, .70), N.ramp(upp, .45, .75))
    sfarg = N.mix(sno, farg, (.27, .285, .31))
    skanal = {"farg": sfarg, "stravt": N.mixf(sno, stravt, .80), "metall": N.mixf(sno, metall, 0.)}
    kan = {"farg": farg, "stravt": stravt, "metall": metall, "ao": aos}
    return m, N, kan, skanal, hojd


def baka(namn):
    bpy.ops.wm.open_mainfile(filepath=NAT)
    S = bpy.context.scene
    S.render.engine = "CYCLES"
    grafik.grafikkort(S)
    S.cycles.samples, S.cycles.use_denoising = 8, False
    o = bpy.data.objects[namn + "0"]
    for x in list(bpy.data.objects):                                        # bara det som skuggar varandra i verkligheten
        x.hide_render = x.name not in {"brons": ("brons0", "brons_tat", "berg_tat") if "brons_tat" in bpy.data.objects else ("brons0", "berg_tat"), "berg": ("brons0", "berg_tat", "berg0")}[namn]
    m, N, kan, sno, hojd = kanaler(namn == "brons")
    if namn == "brons" and "brons_tat" in bpy.data.objects:
        o.hide_render = False
    for x in [o] + [x for x in bpy.data.objects if x.name.endswith("_tat")]:
        x.data.materials.clear()
        x.data.materials.append(m)
    ut = N.n.new("ShaderNodeOutputMaterial")
    em = N.n.new("ShaderNodeEmission")
    img = bpy.data.images.new("t", PX, PX, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    im = N.n.new("ShaderNodeTexImage")
    im.image = img
    N.n.active = im
    b = S.render.bake
    b.margin, b.use_clear = 8, True
    tat = bpy.data.objects.get(namn + "_tat")
    if tat:
        # ytan bakas från det täta berget till det glesa
        b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, *BUR
        o.data.materials.clear()
        m2 = bpy.data.materials.new("mal")
        N2 = Nod(m2)
        i2 = N2.n.new("ShaderNodeTexImage")
        i2.image = img
        N2.n.active = i2
        o.data.materials.append(m2)
        o.hide_render = False
        valj(tat, o)
        bpy.context.view_layer.objects.active = o
    else:
        valj(o)

    def spara(fil, typ, **k):
        bpy.ops.object.bake(type=typ, **k)
        a = np.empty(PX * PX * 4, np.float32)
        img.pixels.foreach_get(a)
        np.save(OUT / f"{PRE}_{namn}_{fil}.npy", a.reshape(PX, PX, 4)[::-1, :, :3].astype(np.float16))
        print("BAKAT", namn, fil, flush=True)
    N.l.new(em.outputs[0], ut.inputs[0])
    for pre, K in (("", kan), ("sno_", sno))[:SNO + 1]:
        for k, v in K.items():
            N.l.new(v, em.inputs[0])
            spara(pre + k, "EMIT")
    bs = N.n.new("ShaderNodeBsdfPrincipled")
    bu = N.n.new("ShaderNodeBump")
    bu.inputs["Distance"].default_value = 1
    N.l.new(hojd, bu.inputs["Height"])
    N.l.new(bu.outputs[0], bs.inputs["Normal"])
    N.l.new(bs.outputs[0], ut.inputs[0])
    spara("normal", "NORMAL", normal_space="TANGENT")


def hull(P, n=26):
    """Konvext skal av högst n hörn."""
    P = np.asarray(P)
    i = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * i / n), math.pi * (1 + 5 ** .5) * i
    D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    Q = P[np.unique((P @ D.T).argmax(0))]
    bm = bmesh.new()
    for q in Q:
        bm.verts.new(q)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    ut = [[tuple(v.co) for v in f.verts] for f in bm.faces]
    c = tuple(Q.mean(0))
    bm.free()
    return ut, c


def export():
    bpy.ops.wm.open_mainfile(filepath=NAT)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
    import modell as mo
    mo.coplanar = lambda *a, **k: []
    E = lambda p: (-p[0], p[2], p[1] * -1)                                  # vänd ett halvt varv: fram blir +Z i spelet
    yta = {}
    for n in ("brons", "berg"):
        for l in range(3):
            me = bpy.data.objects[f"{n}{l}"].data
            U, C, L_ = me.uv_layers.active.data, me.corner_normals, []
            for p in me.polygons:
                if p.area > 1e-9:
                    L_.append(([E(me.vertices[me.loops[i].vertex_index].co) for i in p.loop_indices], [tuple(U[i].uv) for i in p.loop_indices], E(p.normal), [E(C[i].vector) for i in p.loop_indices]))
            yta[n, l] = L_
    me = bpy.data.objects["brons0"].data
    co, dl = np.array([v.co for v in me.vertices]), np.array([a.value for a in me.attributes["del"].data])
    be = np.array([v.co for v in bpy.data.objects["berg0"].data.vertices])
    co, be = ([-1, -1, 1] * a for a in (co, be))
    co, be = co[:, [0, 2, 1]], be[:, [0, 2, 1]]
    kol = []
    arm = np.abs(co[:, 0]) > .30
    kol += [(hull(be[be[:, 1] < .05], 20), "concrete"), (hull(be[(be[:, 1] > -.05) & (be[:, 1] < .55)], 26), "concrete"), (hull(be[be[:, 1] > .5], 30), "concrete")]
    kol += [(hull(co[(dl == 1)], 20), "metal"), (hull(co[(dl == 2) & ~arm & (co[:, 1] > 2.0)], 24), "metal"), (hull(co[(dl == 2) & ~arm & (co[:, 1] <= 2.05)], 24), "metal")]
    kol += [(hull(co[(dl == 3) & (co[:, 0] * s > 0) & (co[:, 1] < 1.9)], 20), "metal") for s in (1, -1)]
    kol += [(hull(co[((dl == 4) | (dl == 2)) & (co[:, 0] * s > a) & (co[:, 0] * s < b)], 24), "metal") for s in (1, -1) for a, b in ((.28, .80), (.75, 3))]
    for namn, dy in (("Lommannen", 0.), ("Lommannen_Lag", -.80)):
        m = mo.M(namn)
        F = lambda p: (p[0], p[1] + dy, p[2])
        for (n, l), L_ in yta.items():
            for P, U, nn, C in L_:
                P = [F(p) for p in P]
                if max(p[1] for p in P) < -1.12:
                    continue
                m.f.append((P, U, nn, "LomBrons" if n == "brons" else "LomBerg", (l,), C))
        if not dy:                                                          # skylten: egen textur, rundade hörn
            zf = max(p[2] for P, *_ in yta["berg", 0] for p in P if .46 < p[1] < .84 and abs(p[0]) < .34) + .012
            pl = mo.Plan(0, .655, zf, 0)
            U = mo.rund(.64, .27, .012)
            uv_ = [(.5 + u / .64 * .996, .5 + v / .27 * .996) for u, v in U]
            m.face([pl(u, v, 0) for u, v in U], uv_, pl.W, "LomSkylt", mo.ALL)
            for (a, ua), (b, ub) in zip(list(zip(U, uv_)), list(zip(U, uv_))[1:] + [(U[0], uv_[0])]):
                nv = Vector((b[1] - a[1], a[0] - b[0])).normalized()
                nn = tuple(nv.x * pl.U[i] + nv.y * pl.V[i] for i in range(3))
                if nv.x * a[0] + nv.y * a[1] < 0:
                    nn = tuple(-x for x in nn)
                m.face([pl(*a, 0), pl(*b, 0), pl(*b, -.17), pl(*a, -.17)], [ua, ub, ub, ua], nn, "LomSkylt", mo.ALL)
        for (H, c), g in kol:
            if max(p[1] for P in H for p in P) + dy > -1:
                m.col.append(([[F(p) for p in P] for P in H], F(c), mo.GM[g]))
        m.build()
    mo.spara()


if __name__ == "__main__":
    {"nat": nat, "baka_brons": lambda: baka("brons"), "baka_berg": lambda: baka("berg"), "export": export}[STEG]()
