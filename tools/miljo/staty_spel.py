r"""Grundläggaren och Torgtanten, från .blend till spelets modell (samma bakning som Lommannen).

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\staty_spel.py -- <fbx-mapp> <mats.json> <ut_staty_x.json> <figur.blend> nat|baka_brons|baka_berg|export grund|tant
Gömd kropp under kläderna tas bort. Inskriften och hårets slingor bakas från den täta modellen. Origo på marken, framsidan mot +Z, sockeln går 0,40 m ned."""
import json, math, os, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh  # noqa: E402,E401
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import lom_spel as LS  # noqa: E402
VEM = LS.ARG[5]
NAMN, MODELL = {"grund": ("Grund", "Grundlaggaren"), "tant": ("Tant", "Torgtanten"), "sv": ("Svard", "Svardsbryterskan"), "svh": ("Svard", "Svardsbryterskan_Hog")}[VEM]
SV, SKALA = VEM in ("sv", "svh"), 1.3 if VEM in ("sv", "svh") else 1.      # Svärdsbryterskan: 1,3 gånger naturlig storlek. svh = hög sockel till torget, samma figur och bronstextur
LS.NAT, LS.PRE, LS.SNO = str(LS.OUT / f"{VEM}_nat.blend"), VEM + "st", 0
LS.BUR = (.012, .03)
TRI = {"grund": {"har": 9000, "skagg": 1800, "mustasch": 1200, "fjader": 3600, "kropp": 9000, "rock": 7000, "kappa": 4200, "skort": 3600, "byxor": 2600, "stovelH": 2600, "stovelV": 2600, "rulle": 1600, "hatt": 2200, "krage": 1600, "stang": 700},
       "tant": {"har": 9000, "harknut": 1400, "kropp": 10000, "kappa": 6500, "skort": 6000, "kasse": 2600, "basker": 1600, "krage": 1700, "kangaH": 1900, "kangaV": 1900, "purjoblad": 2400, "halsduk": 1300}, "sv": (_t := {"har": 7000, "harknut": 1200, "knutkarna": 200, "los": 300, "kropp": 9000, "kjol": 7500, "blus": 4500, "sjal": 4200, "handV": 4800, "handH": 4800, "kangaV": 1700, "kangaH": 1700, "frans": 2600, "krage": 900, "trasa": 1800, "trasande": 600, "oga0": 120, "oga1": 120}), "svh": _t}[VEM]
BARA_TAT = ("text",)                                                        # finns bara i den bakade kartan


def oppet(delar):
    """Tar bort ytor som ingen kan se: strålar åt tolv håll träffar alla något."""
    V, F, n = [], [], 0
    for namn, me in delar:                                                  # hela kroppar med ytan in och ut vänds rätt
        bm = bmesh.new()
        bm.from_mesh(me)
        if namn.startswith(("apple", "stovelkrage", "uppslag", "manschett")):          # ytorna pekade in: syntes inte i figurens egen bild
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
        elif all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(me)
            print("VÄND", namn)
        bm.free()
    for _, me in delar:
        V += [tuple(v.co) for v in me.vertices]
        F += [tuple(i + n for i in p.vertices) for p in me.polygons]
        n = len(V)
    T = BVHTree.FromPolygons(V, F)
    k = np.arange(40) + .5
    ph, th = np.arccos(1 - 2 * k / 40), math.pi * (1 + 5 ** .5) * k
    D = [Vector(d) for d in np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)]
    for namn, me in delar:
        if namn.startswith(("sockel", "hall", "skylt", "apple") + BARA_TAT):
            continue
        bm = bmesh.new()
        bm.from_mesh(me)
        syns = set()
        for f in bm.faces:
            c, nn = f.calc_center_median(), f.normal
            c = c + nn * .0008
            if any(T.ray_cast(c, d, 4)[0] is None for d in D if d.dot(nn) > .08):
                syns.update(v for v in f.verts)
        for _ in range(2):                                                  # lite marginal in under kanterna
            syns |= {e.other_vert(v) for v in syns for e in v.link_edges}
        bort = [f for f in bm.faces if not any(v in syns for v in f.verts)]
        n0 = len(bm.faces)
        bmesh.ops.delete(bm, geom=bort, context="FACES")
        bm.to_mesh(me)
        bm.free()
        if len(bort) > n0 * .1:
            print("GÖMT", namn, f"{len(bort) / n0:.0%}")


def egna_normaler(me, grans=.75):
    """Hörnets normal räknas bara på ytor som pekar åt ungefär samma håll. Annars drar kjolens invikta kant och insida ned utsidans normaler, och kanten lyser vit i spelet."""
    ring = [[] for _ in me.vertices]
    for p in me.polygons:
        for v in p.vertices:
            ring[v].append((p.normal.copy(), p.area))
    N = [None] * len(me.loops)
    for p in me.polygons:
        for i in p.loop_indices:
            s = sum((n * a for n, a in ring[me.loops[i].vertex_index] if n.dot(p.normal) > grans), Vector())
            N[i] = tuple(s.normalized() if s.length > 1e-12 else p.normal)
    me.normals_split_custom_set(N)


def nat():
    bpy.ops.wm.open_mainfile(filepath=LS.ARG[3])
    dg = bpy.context.evaluated_depsgraph_get()
    delar = []
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name not in ("mark", "platta0") and not o.name.startswith("Cube"):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            me.transform(o.matrix_world)
            me.materials.clear()
            delar.append((o.name, me))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    berg = [d for d in delar if d[0].startswith(("sockel", "hall", "block"))]
    me = berg[-1][1]
    ho = np.array([a.value for a in me.attributes["hojd"].data])
    z = np.array([v.co.z for v in me.vertices])
    i = int(np.argmin(z))
    mark = float(z[i] - ho[i])
    P = np.array([v.co for _, m in berg for v in m.vertices])
    T = Matrix.Scale(SKALA, 4) @ Matrix.Translation((-(P[:, 0].min() + P[:, 0].max()) / 2, -(P[:, 1].min() + P[:, 1].max()) / 2, -mark))
    print("MARK", round(mark, 3), "DELAR", len(delar))
    oppet(delar)
    fig, bg = [], []
    for n, me in delar:
        me.transform(T)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(48))
        o = LS.ny("d_" + n, me)
        if (n, me) in berg:
            bg.append(o)
            continue
        for a in ("tyg", "blank", "del"):
            if a in me.attributes:
                me.attributes.remove(me.attributes[a])
        co = np.array([v.co for v in me.vertices])
        me.attributes.new("tyg", "FLOAT", "POINT")
        me.attributes.new("blank", "FLOAT", "POINT")
        kod = 9 if SV and n.startswith(BARA_TAT) else 5 if SV and n.startswith(("klinga", "parer", "grepp", "knapp")) else 1 if n in ("har", "harknut", "hatt", "basker", "fjader", "band", "knutkarna", "los", "oga0", "oga1") else 4 if n.startswith(("kasse", "handtag", "purjo", "frukt", "limpa")) else 5 if n.startswith(("stang", "matt", "spets")) else 6 if n.startswith(BARA_TAT + ("skylt",)) else 8 if n == "platta" else 7 if n in ("rock", "kappa", "skort", "kropp", "kjol", "blus", "sjal") else 3
        me.attributes.new("del", "INT", "POINT").data.foreach_set("value", np.full(len(co), kod, np.int32))
        fig.append(o)
    LS.valj(*fig)
    kopior = []
    for o in fig:
        if o.name[2:].startswith(BARA_TAT):
            continue
        k = LS.ny("k_" + o.name[2:], o.data.copy())
        LS.gles(k, TRI.get(o.name[2:], 1000))
        kopior.append(k)
    LS.valj(*fig)
    bpy.ops.object.join()
    t = bpy.context.object
    t.name = t.data.name = "brons_tat"
    LS.valj(*kopior)
    bpy.ops.object.join()
    b = bpy.context.object
    b.name = b.data.name = "brons0"
    co = np.array([v.co for v in b.data.vertices])
    hu = Vector(co[co[:, 2].argmax()])
    dl = np.array([a.value for a in b.data.attributes["del"].data])
    sk = co[dl == 6]
    a, c_ = Vector(sk.min(0)) - Vector((.01,) * 3), Vector(sk.max(0)) + Vector((.01,) * 3)
    LS.uv(b, lambda c: 3.2 if all(a[i] < c[i] < c_[i] for i in range(3)) else 2.2 if SV and (c - hu).length < .36 else 1.9 if (c - hu).length < .42 else 1.)
    if SV:                                                                  # blocket är en tät huggen yta: en gles kopia till spelet, den täta bakas in
        tb = bg[0]
        tb.name = tb.data.name = "berg_tat"
        bg = [LS.ny("b", tb.data.copy())]
        LS.gles(bg[0], 9000)
        bpy.context.scene["T"] = [T.translation.x, T.translation.y, T.translation.z]
    LS.valj(*bg)
    if len(bg) > 1:
        bpy.ops.object.join()
    g = bpy.context.object
    g.name = g.data.name = "berg0"
    LS.uv(g)
    for bas, tal in ((b, (13500, 7000 if VEM == "grund" else 5000)), (g, (4200, 2200) if SV else (400, 400))):
        for i, k in enumerate(tal, 1):
            o = LS.ny(bas.name[:-1] + str(i), bas.data.copy())
            if bas is g:
                LS.gles(o, k)
                continue
            delar = [o]                                                     # skylten och den smala stången glesas för sig, annars går de sönder
            for kod in (6, 5, 8):
                e = LS.ny("e", o.data.copy())
                for x, vill in ((e, lambda v: v == kod), (o, lambda v: v != kod)):
                    bm = bmesh.new()
                    bm.from_mesh(x.data)
                    L = bm.verts.layers.int["del"]
                    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not vill(v[L])], context="VERTS")
                    bm.to_mesh(x.data)
                    bm.free()
                if len(e.data.polygons):
                    LS.gles(e, {5: (700, 330)[i - 1], 6: 108, 8: 99}[kod])
                    delar.append(e)
            LS.gles(o, k)
            LS.valj(o, *delar[1:])
            bpy.ops.object.join()
    for i in range(3 if VEM == "tant" or SV else 0):
        egna_normaler(bpy.data.objects[f"brons{i}"].data)
    print("NAT", {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects})
    bpy.ops.wm.save_as_mainfile(filepath=LS.NAT)


kan0 = LS.kanaler


def kanaler(brons):
    p, LS.PRE = LS.PRE, "grund"
    try:
        return kan0(brons)
    finally:
        LS.PRE = p


LS.kanaler = kanaler


def hog_brons():
    """Den höga sockeln: samma figur, UV och textur som den låga. Figuren lyfts, och skylten sätts på sin plats i blocket."""
    dz = {k: [] for k in ("fig", "skylt")}
    T1, h1 = Vector(bpy.context.scene["T"]), bpy.data.objects["brons0"].data
    kod = lambda me: np.array([a.value for a in me.attributes["del"].data])
    co = lambda me: np.array([v.co for v in me.vertices])
    s1 = co(h1)[kod(h1) == 6].min(0)
    for l in range(3):
        bpy.data.objects.remove(bpy.data.objects[f"brons{l}"])
    with bpy.data.libraries.load(str(LS.OUT / "sv_nat.blend")) as (_, m):
        m.objects = [f"brons{l}" for l in range(3)]
        m.scenes = ["Scene"]
    T0 = Vector(m.scenes[0]["T"])
    s0 = co(m.objects[0].data)[kod(m.objects[0].data) == 6].min(0)
    for l, o in enumerate(m.objects):
        o.name = f"brons{l}"
        bpy.context.scene.collection.objects.link(o)
        k6 = kod(o.data) == 6
        P = co(o.data) + np.where(k6[:, None], s1 - s0, np.array(T1 - T0))
        o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        o.data.update()
        egna_normaler(o.data)
    print("HOG figur upp", tuple(round(x, 3) for x in T1 - T0), "skylt", (s1 - s0).round(3))


def export():
    bpy.ops.wm.open_mainfile(filepath=LS.NAT)
    if VEM == "svh":
        hog_brons()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
    import modell as mo
    mo.coplanar = lambda *a, **k: []
    E = lambda p: (-p[0], p[2], -p[1])
    m = mo.M(MODELL)
    for n, mat in (("brons", NAMN + "Brons"), ("berg", NAMN + ("HBerg" if VEM == "svh" else "Berg"))):
        for l in range(3):
            me = bpy.data.objects[f"{n}{l}"].data
            U, C = me.uv_layers.active.data, me.corner_normals
            for p in me.polygons:
                if p.area > 1e-9:
                    m.f.append(([E(me.vertices[me.loops[i].vertex_index].co) for i in p.loop_indices], [tuple(U[i].uv) for i in p.loop_indices], E(p.normal), mat, (l,), [E(C[i].vector) for i in p.loop_indices]))
    me = bpy.data.objects["brons0"].data
    P = np.array([E(v.co) for v in me.vertices])
    d = np.array([a.value for a in me.attributes["del"].data])
    be = np.array([E(v.co) for v in bpy.data.objects["berg0"].data.vertices])
    x, y, z = P.T
    kr = (d == 7) | (d == 3)
    fot, topp = be[:, 1].max(), P[d == 1][:, 1].max()
    h = topp - fot
    mx = float(np.median(x[kr]))
    print("mitt", round(mx, 2), "fot", round(float(fot), 2), "topp", round(float(topp), 2))
    yy = (y - fot) / h
    delar = [((d == 1) | (kr & (yy > .82)), 24), (kr & (yy > .58) & (yy < .84) & (abs(x - mx) < .20), 26), (kr & (yy > .24) & (yy < .62) & (abs(x - mx) < .27), 26)]
    delar += [(kr & (yy < .27) & (s * (x - mx) > .0), 18) for s in (1, -1)]
    delar += [(kr & (yy > .45) & (yy < .82) & (s * (x - mx) > .17), 20) for s in (1, -1)]
    delar += [(d == k, 18) for k in (4, 5)]
    for q, n in delar:
        if q.sum() < 30:
            continue
        H, c = LS.hull(P[q], n)
        m.col.append((H, c, mo.GM["metal"]))
    nivaer = [(-9, 9)] if VEM in ("tant", "sv") else [(-9, .7), (.6, 1.4), (1.3, 9)] if VEM == "svh" else [(-9, .21), (.19, .41), (.39, fot - .10), (fot - .13, 9)]
    for a, b in nivaer:                                                     # sockeln: en låda per avsats
        q = be[(be[:, 1] > a) & (be[:, 1] < b)]
        if len(q) >= 8:
            H, c = LS.hull(q, 40)
            m.col.append((H, c, mo.GM["concrete"]))
    m.build()
    mo.spara()


if __name__ == "__main__":
    {"nat": nat, "baka_brons": lambda: LS.baka("brons"), "baka_berg": lambda: LS.baka("berg"), "export": export}[LS.STEG]()
