r"""Egen kundkorg i plast (ärende 53, B53): spelets korg flimrar när flera står i varandra. Enkel korg och en stapel i ställ, tre LOD.
    blender -b --factory-startup --python tools\butik\kundkorg.py -- <mapp>       SO_Kundkorg_*.fbx
    python tools\butik\kundkorg.py                                                 .xob.meta och prefabs
gen_butik.py, gen_bensin.py och sexhus\data.py ställer stället mot väggen intill entrén. Lös korg (SO_Kundkorg_Rod) finns bara att placera själv."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
RX, RZ, BX, BZ, H = .220, .155, .178, .115, .225          # halva måttet i överkant och botten, höjd
STEG, ANTAL, FOT = .046, 7, .050                          # avstånd mellan korgarna i stapeln, antal, underkant över golvet
A, P = "Assets/Structures/Commercial/Nordic/Kundkorg", "Prefabs/Structures/Commercial/Nordic/Inredning"
_L = "Assets/Structures/Commercial/Nordic/"
FARG = {"Rod": ("SO_Butik_Rod", "{5481F6CFBBD9972D}" + _L + "Lanthandel/Data/SO_Butik_Rod.emat"), "Gron": ("SO_Butik_Gron", "{4B9B27CC0BDBC6CD}" + _L + "Lanthandel/Data/SO_Butik_Gron.emat"),
        "Teal": ("SO_Bensin_Teal", "{2B74804F35A42996}" + _L + "Bensin/Data/SO_Bensin_Teal.emat")}
STAL = ("SO_Butik_Stal", "{69529FAD2C444E3A}" + _L + "Lanthandel/Data/SO_Butik_Stal.emat")
MORK = ("SO_Butik_Mork", "{CED301213E7CD806}" + _L + "Lanthandel/Data/SO_Butik_Mork.emat")
GAME = "{C17486F3DA1510F6}Common/Materials/Game/Plastic/plastic_3mm.gamemat"
TOPP = FOT + STEG * (ANTAL - 1) + H + .012
MATT = {"SO_Kundkorg_Stall_" + f: [-.250, 0, -.180, .250, round(TOPP, 3), .180] for f in FARG} | {"SO_Kundkorg_Rod": [-RX - .006, 0, -RZ - .006, RX + .006, H + .012, RZ + .006]}


def blender(ut):
    import bpy
    from mathutils import Vector
    B = lambda p: Vector((p[0], p[2], p[1]))                                                             # noqa: E731

    class Nat:
        def __init__(s):
            s.f = []

        def yta(s, pts, mat, inat):
            """inat: en punkt på insidan, ytan vänds bort från den"""
            v = [B(p) for p in pts]; n = (v[1] - v[0]).cross(v[2] - v[0]); m = sum(v, Vector()) / len(v)
            if n.length < 1e-12:
                return
            s.f.append((pts if n.dot(m - B(inat)) > 0 else pts[::-1], mat))

        def kropp(s, u, o, mat, utan=()):
            """u, o: samma antal hörn under och över"""
            c = [sum(p[i] for p in u + o) / len(u + o) for i in range(3)]; k = len(u)
            for i in range(k):
                if i not in utan:
                    s.yta([u[i], u[(i + 1) % k], o[(i + 1) % k], o[i]], mat, c)
            s.yta(u, mat, c); s.yta(o, mat, c)

        def ror(s, P, r, mat, n, sluten=False):
            P = [Vector(p) for p in P]; R = []; N = len(P)
            for i, p in enumerate(P):
                a = P[i] - P[i - 1] if i or sluten else P[1] - P[0]; b = P[(i + 1) % N] - P[i] if i < N - 1 or sluten else a
                t = (a.normalized() + b.normalized()).normalized(); q = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((0, 0, 1))
                e = t.cross(q).normalized(); f = e.cross(t)
                R.append([tuple(p + r * (math.cos(2 * math.pi * k / n) * e + math.sin(2 * math.pi * k / n) * f)) for k in range(n)])
            for i in range(N if sluten else N - 1):
                a, b = R[i], R[(i + 1) % N]; c = tuple((P[i] + P[(i + 1) % N]) / 2)
                for k in range(n):
                    s.yta([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], mat, c)
            if not sluten:
                s.yta(R[0], mat, tuple(P[1])); s.yta(R[-1], mat, tuple(P[-2]))

    def ring(x, z, r, y, n):                                                                            # rundade hörn, n bitar per hörn
        ut = []
        for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n); ut.append((sx * (x - r) + r * math.cos(a), y, sz * (z - r) + r * math.sin(a)))
        return ut

    def korg(m, y, mat, lod, full):
        """full: hela korgen syns; annars bara det som sticker upp ur korgen under"""
        n = (3, 2, 1)[lod]; t = .004; vid = lambda h: (BX + (RX - .010 - BX) * h / H, BZ + (RZ - .010 - BZ) * h / H)   # noqa: E731
        R = lambda h, d=0.0: ring(vid(h)[0] - d, vid(h)[1] - d, .030 - d, y + h, n)                       # noqa: E731
        c = (0, y + H / 2, 0); K = 4 * (n + 1)

        def band(a, b, ut, inn=False):                                                                    # a, b: ringar; ut: bort från mitten eller in mot den
            for i in range(K):
                q = [a[i], a[(i + 1) % K], b[(i + 1) % K], b[i]]; mitt = [sum(p[j] for p in q) / 4 for j in range(3)]
                m.yta(q, mat, c if ut else [2 * mitt[j] - (c[j] if j != 1 else mitt[1]) for j in range(3)])
        lagt = 0 if full else H - .085
        hal = (.075, H - .030)                                                                            # ribbornas höjd: genombruten del av sidorna
        genom = full and lod == 0
        for a, b in (((lagt, hal[0]), (hal[1], H - .012)) if genom else ((lagt, H - .012),)):
            band(R(a), R(b), True)
            if full:
                band(R(max(a, .006), t), R(b, t), False)
        if genom:                                                                                         # kanterna i hålen och ribborna mellan dem
            for h, upp in ((hal[0], 1), (hal[1], -1)):
                p, q = R(h), R(h, t)
                for i in range(K):
                    m.yta([p[i], p[(i + 1) % K], q[(i + 1) % K], q[i]], mat, (0, y + h - upp * .05, 0))
            for lx, antal in ((True, 13), (False, 8)):
                for sg in (-1, 1):
                    for k in range(antal):
                        g = -1 + 2 * k / (antal - 1); pts = []
                        for h in hal:
                            X, Z = vid(h); L, D = (X - .030, Z) if lx else (Z - .030, X); u0 = g * L
                            pts.append([(u, y + h, sg * d) if lx else (sg * d, y + h, u) for u, d in ((u0 - .0045, D), (u0 + .0045, D), (u0 + .0045, D - t), (u0 - .0045, D - t))])
                        m.kropp(pts[0], pts[1], mat)
            for h in (.125, .165):                                                                        # två vågräta ribbor
                band(R(h - .004), R(h + .004), True); band(R(h - .004, t), R(h + .004, t), False)
                for a, s in ((h - .004, 1), (h + .004, -1)):
                    p, q = R(a), R(a, t)
                    for i in range(K):
                        m.yta([p[i], p[(i + 1) % K], q[(i + 1) % K], q[i]], mat, (0, y + a + s * .05, 0))
        if full:                                                                                          # botten
            m.yta(R(0), mat, c); m.yta(R(.006, t), mat, (0, y - 1, 0))
        o0, o1 = ring(RX, RZ, .036, y + H - .020, n), ring(RX, RZ, .036, y + H, n); i1 = ring(RX - .014, RZ - .014, .026, y + H, n); w = R(H - .020)   # kanten
        band(o0, o1, True)
        for i in range(K):
            j = (i + 1) % K; m.yta([o1[i], o1[j], i1[j], i1[i]], mat, (0, y, 0)); m.yta([o0[i], o0[j], w[j], w[i]], mat, (0, y + 1, 0))
        if full:
            band(i1, ring(RX - .014, RZ - .014, .026, y + H - .012, n), False)
        if lod < 2:                                                                                       # två handtag, nedfällda på kanten
            for sg in (-1, 1):
                e = RX - .012
                m.ror([(-e, y + H + .004, sg * .012), (-e, y + H + .005, sg * (RZ - .030)), (-e + .022, y + H + .005, sg * (RZ - .009)),
                       (e - .022, y + H + .005, sg * (RZ - .009)), (e, y + H + .005, sg * (RZ - .030)), (e, y + H + .004, sg * .012)], .0052, MORK[0], (8, 4)[lod])

    def stall(m, lod):
        n = (8, 5, 3)[lod]; r = .0075; x, z, h = .238, .125, .40
        for sg in (-1, 1):                                                                                # en bygel på var kortsida, tvärstag under korgarna
            m.ror([(sg * x, .012, -z), (sg * x, h - .03, -z), (sg * x, h, -z + .03), (sg * x, h, z - .03), (sg * x, h - .03, z), (sg * x, .012, z)], r, STAL[0], n)
            m.ror([(-x, FOT - r - .0005, sg * .075), (x, FOT - r - .0005, sg * .075)], r, STAL[0], n)
            if lod < 2:
                m.ror([(sg * x, FOT - r - .0005, -z), (sg * x, FOT - r - .0005, z)], r * .9, STAL[0], n)
                for sz in (-1, 1):
                    q = lambda y, d: [(sg * x + a * d, y, sz * z + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]   # noqa: E731
                    m.kropp(q(0, .012), q(.016, .011), MORK[0])
    for namn, b in MATT.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        farg, stapel = FARG[namn.split("_")[-1]][0], "Stall" in namn; tri = []
        for lod in range(3):
            m = Nat()
            if stapel:
                stall(m, lod)
                for k in range(ANTAL):
                    korg(m, FOT + STEG * k, farg, lod, k == ANTAL - 1)
                q = [ring(BX, BZ, .030, FOT, (3, 2, 1)[lod]), ring(BX + (RX - .010 - BX) * .9, BZ + (RZ - .010 - BZ) * .9, .030, FOT + H * .9, (3, 2, 1)[lod])]
                for i in range(len(q[0])):                                                                # understa korgens utsida
                    m.yta([q[0][i], q[0][(i + 1) % len(q[0])], q[1][(i + 1) % len(q[0])], q[1][i]], farg, (0, FOT + H / 2, 0))
                m.yta(q[0], farg, (0, 1, 0))
            else:
                korg(m, 0, farg, lod, True)
            me = bpy.data.meshes.new(f"{namn[3:]}_LOD{lod}"); vs, fs, mi, uv, ms = [], [], [], [], []
            for p, mat in m.f:
                if mat not in ms:
                    ms.append(mat); me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
                v = [B(c) for c in p]; k = (v[1] - v[0]).cross(v[2] - v[0]); ax = max(range(3), key=lambda i: abs(k[i]))
                fs.append(list(range(len(vs), len(vs) + len(p)))); vs += [tuple(c) for c in v]; mi.append(ms.index(mat)); uv += [tuple(c[i] for i in range(3) if i != ax) for c in v]
            me.from_pydata(vs, [], fs); me.polygons.foreach_set("material_index", mi)
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for q in uv for c in q])
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35))
            ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob); tri.append(sum(len(p.vertices) - 2 for p in me.polygons))
        x0, y0, z0, x1, y1, z1 = b
        for efter, us in (("", "Building"), ("_FireGeo", "FireGeo")):
            me = bpy.data.meshes.new(f"UTM_{namn[3:]}{efter}"); g = .86 if stapel else .80
            v = [(x * k, y, z * k) for y, k in ((y0, 1 if stapel else g), (y1, 1)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            me.from_pydata([tuple(B(p)) for p in v], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.uv_layers.new(name="UVMap")
            me.materials.append(bpy.data.materials.new("plastic_3mm_" + GAME[1:17])); ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob); ob["usage"] = us
        for o in bpy.context.scene.objects:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{ut}/{namn}.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True, add_leaf_bones=False, bake_anim=False,
                                 apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        print("KUNDKORG", namn, tri)


def ref(namn):
    import re
    return re.search(r'Name "([^"]+)"', (HERE.parents[1] / f"mod/SkandinaviskaObjekt/{P}/{namn}.et.meta").read_text(encoding="utf-8"))[1]


def filer():
    sys.path.insert(0, str(HERE.parent / "smahus")); import garagegolv
    return garagegolv.filer({n: (A, P, n[3:], [FARG[n.split("_")[-1]]] + ([STAL] if "Stall" in n else []) + [MORK], GAME) for n in MATT})


if __name__ == "__main__":
    if "--" in sys.argv:
        blender(sys.argv[sys.argv.index("--") + 1])
    else:
        print(filer())
