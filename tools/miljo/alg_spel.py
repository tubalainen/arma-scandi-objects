r"""Älgen, från alg.npz till spelets modell (samma bakning som Lommannen).

    blender.exe -b --factory-startup --python tools\miljo\alg_spel.py -- <fbx-mapp> <mats.json> <ut_alg.json> <alg.npz> nat|baka_brons|baka_berg|export|bild"""
import math, os, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh  # noqa: E401,E402
import lom_spel as LS  # noqa: E402
LS.NAT, LS.PRE, LS.SNO = str(LS.OUT / "alg_nat.blend"), "alg", 0
MARK = .75


def berg_uv(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    U = bm.loops.layers.uv.verify()
    for f in bm.faces:
        c, n = f.calc_center_median(), f.normal
        for l in f.loops:
            p = l.vert.co
            if n.z > .6 and c.z > .5:
                l[U].uv = (p.x + 12, p.y)
            else:
                a = math.atan2(p.x - .1, -p.y)
                if abs(math.atan2(c.x - .1, -c.y)) > math.pi / 2:
                    a = (a if a > 0 else a + 2 * math.pi) + 4
                l[U].uv = (a * 1.45, p.z if p.z > -.05 else -.05 + (p.z + .05) * .2)
    bm.to_mesh(o.data)
    bm.free()
    LS.valj(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=.004, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def nat():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d = np.load(LS.ARG[3])
    import alg as A
    ob = {}
    for namn, v, f in (("brons", d["v"], d["f"]), ("berg", d["kv"], d["kf"])):
        me = bpy.data.meshes.new(namn)
        me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1] + MARK], 1).tolist(), [], [tuple(q) if q[3] != q[2] else tuple(q[:3]) for q in f.tolist()])
        me.shade_smooth()
        if namn == "brons":                                                 # mulen är blank av alla händer
            fr = (v - A.HB) @ A.FR
            sida = np.linalg.norm(v - A.HB - fr[:, None] * A.FR, axis=1)
            k = np.clip((fr - .30) / .32, 0, 1) * np.clip((.26 - sida) / .05, 0, 1)
            me.attributes.new("blank", "FLOAT", "POINT").data.foreach_set("value", (k * k * (3 - 2 * k) * .6).astype(np.float32))
        o = ob[namn] = LS.ny(namn + "_tat", me)
        for i, t in enumerate({"brons": (26000, 8000, 2200), "berg": (5000, 1800, 600)}[namn]):
            x = LS.ny(namn + str(i), (me if i == 0 else bpy.data.objects[namn + "0"].data).copy())
            LS.gles(x, t)
            if i == 0:
                LS.uv(x, lambda c: 1.6 if (c - LS.Vector((1.2, -.45, 1.85))).length < .42 else 1.) if namn == "brons" else berg_uv(x)
    print("NAT", {o.name: len(o.data.polygons) for o in bpy.data.objects})
    bpy.ops.wm.save_as_mainfile(filepath=LS.NAT)


def export():
    bpy.ops.wm.open_mainfile(filepath=LS.NAT)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
    import modell as mo
    mo.coplanar = lambda *a, **k: []
    E = lambda p: (-p[0], p[2], -p[1])
    m = mo.M("Alg_Brons")
    for n in ("brons", "berg"):
        for l in range(3):
            me = bpy.data.objects[f"{n}{l}"].data
            U, C = me.uv_layers.active.data, me.corner_normals
            for p in me.polygons:
                if p.area > 1e-9:
                    m.f.append(([E(me.vertices[me.loops[i].vertex_index].co) for i in p.loop_indices], [tuple(U[i].uv) for i in p.loop_indices], E(p.normal), "AlgBrons" if n == "brons" else "AlgBerg", (l,), [E(C[i].vector) for i in p.loop_indices]))
    # kollision: delar i älgens egna mått (x framåt, y upp från klippan, z mot betraktaren)
    import alg as A
    d = np.load(LS.ARG[3])
    v, k = d["v"], d["kv"]
    x, y, z = v.T
    fr = (v - A.HB) @ A.FR
    lin = np.linalg.norm(v - A.HB - np.clip(fr, 0, .65)[:, None] * A.FR, axis=1)
    sid = (v - A.HB) @ A.SI
    upp = (v - A.HB) @ A.UP
    horn = (upp > .05) & (abs(sid) > .20) & (y > 1.2)
    huv = (lin < .17) & ~horn & (fr > -.05)
    kr = ~horn & ~huv & (y > .16)
    delar = [((kr & (x < -.35) & (abs(z) < .40)), 24), (kr & (x > -.40) & (x < .30) & (abs(z) < .36), 24), (kr & (x > .20) & (y < .98) & (x < .80) & (abs(z) < .36), 24), (kr & (x > .45) & (y > .80), 20), (huv, 26)]
    delar += [(horn & (sid * s > 0) & (sid * s > a) & (sid * s < b), 20) for s in (1, -1) for a, b in ((.18, .42), (.38, 2))]
    delar += [((y < .25) & (z > .30) & (x < -.2), 18), ((y < .25) & (z < -.30) & (x < -.2), 18), ((y < .25) & (z > .28) & (x > .2), 18), ((y < .25) & (z < -.16) & (x > .75), 18)]
    for q, n in delar:
        assert q.sum() > 50, "tom kollisionsdel"
        H, c = LS.hull(v[q] * [-1, 1, 1] + [0, MARK, 0], n)
        m.col.append((H, c, mo.GM["metal"]))
    for q, n in ((k[:, 1] < -.70, 20), ((k[:, 1] > -.78) & (k[:, 1] < -.30), 28), (k[:, 1] > -.36, 34)):
        H, c = LS.hull(k[q] * [-1, 1, 1] + [0, MARK, 0], n)
        m.col.append((H, c, mo.GM["concrete"]))
    m.build()
    mo.spara()


def bild_():
    """Slutlig modell med bakade ytor."""
    import bild
    bpy.ops.wm.open_mainfile(filepath=LS.NAT)
    for o in list(bpy.data.objects):
        if not o.name.endswith("0"):
            bpy.data.objects.remove(o)
    bild.scen((1100, 850), 64, .8)
    for n, t in (("brons", "AlgBrons"), ("berg", "AlgBerg")):
        m = bpy.data.materials.new(n)
        N = LS.Nod(m)
        def tx(k, cs):
            i = N.n.new("ShaderNodeTexImage")
            i.image = bpy.data.images.load(str(LS.OUT / f"Data/SO_Miljo_{t}_{k}.tif"))
            i.image.colorspace_settings.name = cs
            i.image.alpha_mode = "CHANNEL_PACKED"
            return i
        b, nm = tx("BCR", "sRGB"), tx("NMO", "Non-Color")
        s = N.n.new("ShaderNodeSeparateColor")
        N.l.new(nm.outputs[0], s.inputs[0])
        c = N.n.new("ShaderNodeCombineColor")
        N.l.new(s.outputs[0], c.inputs[0]), N.l.new(s.outputs[1], c.inputs[1])
        c.inputs[2].default_value = 1
        q = N.n.new("ShaderNodeNormalMap")
        N.l.new(c.outputs[0], q.inputs["Color"])
        p, u = N.n.new("ShaderNodeBsdfPrincipled"), N.n.new("ShaderNodeOutputMaterial")
        for a, i in ((b.outputs[0], "Base Color"), (b.outputs[1], "Roughness"), (s.outputs[2], "Metallic"), (q.outputs[0], "Normal")):
            N.l.new(a, p.inputs[i])
        N.l.new(p.outputs[0], u.inputs[0])
        d = bpy.data.objects[n + "0"].data
        d.materials.clear()
        d.materials.append(m)
        d.shade_smooth()
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(bild.material("g", (.10, .13, .06), 0, .9))
    for n, a, m, l in (("fram", (.3, -6.4, 1.6), (.15, 0, 1.3), 50), ("snett", (4.0, -4.4, 1.7), (.2, 0, 1.3), 50), ("bak", (-3.2, 5.0, 1.9), (.1, 0, 1.2), 50), ("huvud", (2.6, -2.2, 2.2), (1.15, -.35, 1.9), 70), ("klov", (.75, -2.0, 1.5), (-.02, -.52, .79), 55), ("klov2", (2.6, -.6, 1.45), (1.55, .2, .80), 70)):
        bild.ta(str(LS.OUT.parent / f"t_alg_{n}.png"), a, m, l)


{"nat": nat, "baka_brons": lambda: LS.baka("brons"), "baka_berg": lambda: LS.baka("berg"), "export": export, "bild": bild_}[LS.STEG]()
