r"""Jättedalahästen, 3 m hög. Egen form, målad i dala_tex.py. Sidan mot +Z, huvudet mot -X i spelet (höger när man står framför).
    blender.exe -b --factory-startup --python tools\miljo\dala.py -- <fbx-mapp> <mats.json> <ut_dala.json> [bild <prefix>]"""
import math, os, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), str(Path(__file__).resolve().parents[1] / "smaobjekt")]
import bpy  # noqa: E402
import lom_spel as LS  # noqa: E402
import modell as mo  # noqa: E402
from form import Falt, brus3, enhet  # noqa: E402
SOCKEL = .16


def hast(h=.022):
    f = Falt((-1.62, -.15, -.62), (1.62, 3.10, .62), h)
    Z = ((0, 0, 1), .80)
    f.ror([(-.72, 1.36, 0), (-.05, 1.38, 0), (.55, 1.42, 0)], [.50, .475, .515], .10, Z)
    f.ror([(-.70, 1.58, 0), (.05, 1.52, 0)], [.40, .36], .12, Z)                       # rund länd, lätt svank
    f.ror([(.62, 1.62, 0), (.66, 1.95, 0), (.78, 2.36, 0), (.90, 2.58, 0)], [.47, .42, .33, .25], .12, Z)      # tjock välvd hals
    f.ror([(.92, 2.56, 0), (1.16, 2.42, 0), (1.36, 2.18, 0)], [.255, .215, .150], .08, ((0, 0, 1), .84))
    f.boll((1.385, 2.145, 0), (.125, .110, .125), .05)
    for s in (1, -1):
        f.ror([(.86, 2.72, .10 * s), (.84, 2.87, .125 * s), (.835, 2.98, .130 * s)], [.085, .060, .018], .04)
        f.ror([(.64, 1.20, .215 * s), (.66, .70, .215 * s), (.66, .30, .215 * s), (.68, -.10, .215 * s)], [.235, .180, .165, .190], .09)
        f.ror([(-.80, 1.25, .215 * s), (-.88, .78, .215 * s), (-.92, .36, .215 * s), (-.90, -.10, .215 * s)], [.270, .195, .165, .190], .09)
    f.ror([(-1.14, 1.66, 0), (-1.27, 1.50, 0), (-1.29, 1.25, 0), (-1.25, 1.02, 0)], [.10, .12, .115, .07], .05)
    f.slata(2)
    i = np.argwhere(abs(f.d) < .08)                                         # täljda plan
    X = f.lo + f.h * i.astype(np.float32)
    f.d[tuple(i.T)] -= (.007 * brus3(X, 1.9, 4, 2)).astype(np.float32)
    return f.nat()


def bygg():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mo.coplanar = lambda *a, **k: []
    V, F = hast()
    me = bpy.data.meshes.new("d")
    me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).tolist(), [], F)
    me.shade_smooth()
    bas = LS.ny("dala", me)
    E = lambda p: (-p[0], p[2], -p[1])
    m = mo.M("Dalahast")
    for l, t in enumerate((9000, 3200, 1000)):
        o = LS.ny(f"dala{l}", me.copy())
        LS.gles(o, t)
        o.data.shade_smooth()
        C = o.data.corner_normals
        for p in o.data.polygons:
            if p.area > 1e-9:
                K = [E(o.data.vertices[o.data.loops[i].vertex_index].co) for i in p.loop_indices]
                m.f.append(([(x, y + SOCKEL, z) for x, y, z in K], [((-x + 1.6) / 3.2, y / 3.2) for x, y, z in K], E(p.normal), "Dala", (l,), [E(C[i].vector) for i in p.loop_indices]))
    print("DALA", len(V), V.min(0).round(2), V.max(0).round(2))
    # sockel: låg granitplatta med rundad kant, grund 1 m ned
    n = 40
    kont = [(1.52 * abs(math.cos(a)) ** .35 * (1 if math.cos(a) > 0 else -1), .72 * abs(math.sin(a)) ** .35 * (1 if math.sin(a) > 0 else -1)) for a in (2 * math.pi * (i + .5) / n for i in range(n))]
    prof = [(0, -1.0), (0, SOCKEL - .035), (.010, SOCKEL - .010), (.035, SOCKEL)]
    omk = np.r_[0, np.cumsum([math.dist(kont[i], kont[(i + 1) % n]) for i in range(n)])]
    for (i0, y0), (i1, y1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = kont[i], kont[(i + 1) % n]
            q = lambda p, d: (p[0] * (1 - d / 1.52), p[1] * (1 - d / .72))
            (ax, az), (bx, bz), (cx, cz), (dx, dz) = q(a, i0), q(b, i0), q(b, i1), q(a, i1)
            nn = enhet((bz - az, 0, ax - bx))
            if nn[0] * a[0] + nn[2] * a[1] < 0:
                nn = -nn
            nn = enhet(nn + (0, (i1 - i0) / max(1e-6, y1 - y0) if y1 > y0 else 1, 0))
            m.face([(ax, y0, az), (bx, y0, bz), (cx, y1, cz), (dx, y1, dz)], [(omk[i] / 1.2, y0 / 1.2), (omk[i + 1] / 1.2, y0 / 1.2), (omk[i + 1] / 1.2, y1 / 1.2), (omk[i] / 1.2, y1 / 1.2)], tuple(nn), "FontSten", mo.ALL)
    t = [(p[0] * (1 - .035 / 1.52), SOCKEL, p[1] * (1 - .035 / .72)) for p in kont]
    m.face(t, [(p[0] / 1.2, p[2] / 1.2) for p in t], (0, 1, 0), "FontSten", mo.ALL)
    # kollision
    v = V * [-1, 1, 1] + [0, SOCKEL, 0]
    x, y, z = V.T
    for q in ((y > .92) & (x < -.05) & (x > -1.15) & (y < 2.0), (y > .92) & (x > -.10) & (y < 1.85), (y > 1.7) & (x > .2) & (y < 2.45) & (x < 1.1), (y > 2.0) & (x > .55), (x < -1.05) & (y > .9)):
        H, c = LS.hull(v[q], 26)
        m.col.append((H, c, mo.GM["wood"]))
    for s in (1, -1):
        for q in ((x > .3) & (y < 1.05) & (z * s > .02), (x < -.5) & (y < 1.05) & (z * s > .02)):
            H, c = LS.hull(v[q], 18)
            m.col.append((H, c, mo.GM["wood"]))
    H, c = LS.hull([(a, b, d) for a, d in kont for b in (-1.0, SOCKEL)], 24)
    m.col.append((H, c, mo.GM["concrete"]))
    np.savez(LS.OUT / "dala0.npz", v=np.array([v.co for v in bpy.data.objects["dala0"].data.vertices]), f=np.array([tuple(p.vertices)[:3] for p in bpy.data.objects["dala0"].data.polygons]))
    m.build()
    mo.spara()


bygg()
if "bild" in sys.argv:
    import bild
    pre = sys.argv[sys.argv.index("bild") + 1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d0 = np.load(LS.OUT / "dala0.npz")
    o0 = bpy.data.meshes.new("dala0")
    o0.from_pydata(d0["v"].tolist(), [], d0["f"].tolist())
    o0.shade_smooth()
    LS.ny("dala0", o0)
    U = o0.uv_layers.new(name="u")
    for lo in o0.loops:
        c = o0.vertices[lo.vertex_index].co
        U.data[lo.index].uv = ((c.x + 1.6) / 3.2, c.z / 3.2)
    for o in list(bpy.data.objects):
        if o.name != "dala0":
            bpy.data.objects.remove(o)
    bild.scen((1000, 1000), 48, .8)
    mt = bild.material("d", (.5, .1, .05), 0, .5)
    n = mt.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(LS.OUT / "Data/SO_Miljo_Dala_BCR.tif"))
    n.image.alpha_mode = "CHANNEL_PACKED"
    mt.node_tree.links.new(n.outputs[0], mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    o0.materials.append(mt)
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(bild.material("g", (.10, .13, .06), 0, .9))
    for namn, a, t, l in (("sida", (.1, -7.2, 1.6), (.1, 0, 1.45), 50), ("snett", (5.0, -4.8, 1.8), (.1, 0, 1.45), 50)):
        bild.ta(f"{pre}{namn}.png", a, t, l)
