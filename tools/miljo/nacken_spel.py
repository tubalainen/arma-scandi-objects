r"""Näcken, från nacken.blend till spelets modell (samma bakning som Lommannen).

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\nacken_spel.py -- <fbx-mapp> <mats.json> <ut_nacken.json> <nacken.blend> nat|baka_brons|baka_berg|export|bild
Origo på vattenytan vid stenens mitt, framsidan mot +Z. Stenen går 0,75 m ned."""
import math, os, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import lom_spel as LS  # noqa: E402
LS.NAT, LS.PRE, LS.SNO = str(LS.OUT / "nack_nat.blend"), "nack", 0
TRI = {"kropp": 14000, "tyg": 11000, "valk": 2600, "forklade": 3200, "sittyg": 900, "har": 13000, "skagg": 3000, "mustasch": 900, "krans": 5200, "vattenblad": 2400, "vattenrosor": 4600}


def ratt(namn, me):
    """Vänder slutna delar som ligger ut och in: spelet ritar bara utsidor, så stenen syntes inte alls."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    if namn in ("sten", "fotsten", "fiol", "tagel"):                                           # manteln är öppen vid topp och botten
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    b.faces.ensure_lookup_table()
    sett, vand = set(), []
    for s in b.faces:
        if s.index in sett:
            continue
        ko, L, sluten = [s], [], True
        sett.add(s.index)
        while ko:
            p = ko.pop()
            L.append(p)
            for e in p.edges:
                sluten &= len(e.link_faces) == 2
                for q in e.link_faces:
                    if q.index not in sett:
                        sett.add(q.index)
                        ko.append(q)
        c, v = L[0].verts[0].co.copy(), 0.
        for p in L:
            w = [x.co - c for x in p.verts]
            v += sum(w[0].dot(w[i].cross(w[i + 1])) for i in range(1, len(w) - 1))
        if v < -1e-5:
            print("INAT", namn, len(L), "sluten", sluten, round(v / 6, 5))
        if (sluten or namn in ("sten", "fotsten", "fiol", "tagel")) and v < 0:
            vand += L
    if vand:
        print("VAND", namn, len(vand), "av", len(b.faces))
        bmesh.ops.reverse_faces(b, faces=vand)
        b.to_mesh(me)
    b.free()


def nat():
    bpy.ops.wm.open_mainfile(filepath=LS.ARG[3])
    dg = bpy.context.evaluated_depsgraph_get()
    delar = []
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name not in ("mark", "vatten") and not o.name.startswith("Cube"):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            me.transform(o.matrix_world)
            me.materials.clear()
            ratt(o.name, me)
            if "tyg" in me.attributes:
                me.attributes.remove(me.attributes["tyg"])
            delar.append((o.name, me))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    P = {n: np.array([v.co for v in me.vertices]) for n, me in delar}
    vy = np.median(P["vattenblad"][:, 2]) - .006
    s = P["sten"]
    s = s[abs(s[:, 2] - vy) < .05]
    from mathutils import Matrix
    T = Matrix.Translation((-(s[:, 0].min() + s[:, 0].max()) / 2, -(s[:, 1].min() + s[:, 1].max()) / 2 + .12, -vy))
    fig, berg = [], []
    print("DELAR", {n: len(me.polygons) for n, me in delar}, "vattenyta", round(float(vy), 3))
    for n, me in delar:
        me.transform(T)
        me.shade_smooth()
        o = LS.ny("d_" + n, me)
        if n in ("sten", "fotsten"):
            berg.append(o)
            continue
        LS.gles(o, TRI.get(n, 3400))
        fig.append(o)
        o.data.attributes.new("tyg", "FLOAT", "POINT").data.foreach_set("value", np.full(len(o.data.vertices), float(n in ("tyg", "forklade", "sittyg")), np.float32))
        o.data.attributes.new("blank", "FLOAT", "POINT")
        kod = {"kropp": 1, "tyg": 2, "forklade": 2, "sittyg": 2, "valk": 2, "har": 3, "skagg": 3, "mustasch": 3, "krans": 3, "vattenblad": 5, "vattenrosor": 5}.get(n, 4)
        o.data.attributes.new("del", "INT", "POINT").data.foreach_set("value", np.full(len(o.data.vertices), kod, np.int32))
    LS.valj(*fig)
    bpy.ops.object.join()
    b = bpy.context.object
    b.name = b.data.name = "brons0"
    b.data.shade_smooth()
    hu = max((v.co for v in b.data.vertices), key=lambda p: p.z).copy()
    LS.uv(b, lambda c: 1.9 if (c - hu).length < .34 else 1.)
    LS.valj(*berg)
    bpy.ops.object.join()
    t = bpy.context.object
    t.name = t.data.name = "berg_tat"
    g = LS.ny("berg0", t.data.copy())
    LS.gles(g, 5200)
    g.data.shade_smooth()
    LS.uv(g)
    for bas, tal in ((b, (18000, 5200)), (g, (1700, 500))):
        for i, k in enumerate(tal, 1):
            o = LS.ny(bas.name[:-1] + str(i), bas.data.copy())
            LS.gles(o, k)
    print("NAT", {o.name: len(o.data.polygons) for o in bpy.data.objects})
    bpy.ops.wm.save_as_mainfile(filepath=LS.NAT)


kan0 = LS.kanaler


def kanaler(brons):
    m, N, kan, sno, hojd = kan0(brons)
    if not brons:                                                           # våt, mörkare rand vid vattnet
        g = N.n.new("ShaderNodeNewGeometry").outputs["Position"]
        z = N.n.new("ShaderNodeSeparateXYZ")
        N.l.new(g, z.inputs[0])
        v = N.ramp(N.ma("ADD", z.outputs[2], N.ma("MULTIPLY", N.brus(7, 4, g), .07)), .135, .075)
        kan["farg"], kan["stravt"] = N.mix(v, kan["farg"], N.mix(.60, kan["farg"], (.012, .015, .012))), N.mixf(v, kan["stravt"], .30)
    return m, N, kan, sno, hojd


LS.kanaler = kanaler


def export():
    bpy.ops.wm.open_mainfile(filepath=LS.NAT)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
    import modell as mo
    mo.coplanar = lambda *a, **k: []
    E = lambda p: (-p[0], p[2], -p[1])
    m = mo.M("Nacken")
    for n, mat in (("brons", "NackBrons"), ("berg", "NackBerg")):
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
    bk = d == 1
    x, y, z = P.T
    mitt = np.median(P[d == 2], axis=0)
    topp = P[bk][:, 1].max()
    print("mitt", mitt.round(2), "topp", round(float(topp), 2))
    delar = [(((d == 3) | bk) & (y > topp - .30), 22, "metal"), (bk & (y < topp - .26) & (y > mitt[1] + .05) & (abs(x - mitt[0]) < .24), 24, "metal"), (d == 2, 26, "metal")]
    delar += [(bk & (y > mitt[1] + .2) & (y < topp - .15) & (s * (x - mitt[0]) > .20), 18, "metal") for s in (1, -1)]
    delar += [(bk & (y < mitt[1] - .02) & (s * (x - mitt[0]) > .02), 18, "metal") for s in (1, -1)]
    delar += [(d == 4, 16, "metal")]
    for q, n, g in delar:
        assert q.sum() > 30, "tom kollisionsdel"
        H, c = LS.hull(P[q], n)
        m.col.append((H, c, mo.GM[g]))
    for q, n in ((be[:, 1] < -.10, 20), ((be[:, 1] > -.16) & (be[:, 1] < .22), 26), (be[:, 1] > .16, 26)):
        H, c = LS.hull(be[q], n)
        m.col.append((H, c, mo.GM["concrete"]))
    m.build()
    mo.spara()


if __name__ == "__main__":
    {"nat": nat, "baka_brons": lambda: LS.baka("brons"), "baka_berg": lambda: LS.baka("berg"), "export": export}[LS.STEG]()
