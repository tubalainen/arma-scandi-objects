r"""Etapp 3 (ärende 17): från .tmp\miljo\e3\*.blend till spelmodeller. Varje "karta" i KARTA blir en texturuppsättning och en eller flera modeller.

    blender.exe -b --factory-startup --python tools\miljo\saga_spel.py -- <ut-mapp> <mats.json> <ut.json> <karta> nat,baka,export
nat:    glesa modeller av de riktiga formerna, dolda ytor bort, UV, tre avståndsnivåer
baka:   objektens egna material (färg, strävhet, metall, höjd) bakas på den glesa modellen: "direkt" på sig själv, "tat" från den täta formen
export: SO_<modell>.fbx med kollision. saga_tex.py gör .tif av de bakade .npy"""
import bpy, bmesh, math, os, sys, time
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ARG = sys.argv[sys.argv.index("--") + 1:]
OUT, NAMN, STEG = Path(ARG[0]), ARG[3], ARG[4].split(",")
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [ARG[0], ARG[1], ARG[2], "", ""]
import lom_spel as LS  # noqa: E402
import grafik  # noqa: E402
E3 = HERE.parents[1] / ".tmp/miljo/e3"
NAT = str(OUT / f"e3_{NAMN}.blend")
t0 = time.time()
C, S_ = math.cos, math.sin
E = lambda p: (-p[0], p[2], -p[1])                                          # fram blir +Z i spelet


def G(sel, tri, lage="direkt", **k):
    """sel(objekt, materialnamn) -> med i gruppen. tri = trianglar per avståndsnivå."""
    return dict(sel=sel, tri=tri, lage=lage, **k)


def vid(x, y, *mat, ej=("glas",)):
    return lambda o, m: (o.matrix_world.translation.xy - Vector((x, y))).length < .004 and not m.startswith(("grus", "jord", "lov", "grav") + tuple(ej)) and (not mat or m.startswith(mat))


def flytt(x, y, rot, lut=0.):
    return (Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(lut, 4, "X")).inverted()


mjuk = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
vaxlys = lambda zt, djup=.11: lambda P, m: np.where(np.char.startswith(m, "ljus") | np.char.startswith(m, "plast"), .16 + .84 * mjuk((P[:, 2] - zt + djup) / djup), 0)
QL = {"Lykta": (-.20, -.04, .32, 0), "Vit": (.035, -.115, .4, .02), "Rod": (.135, -.205, 1.1, -.015), "Rund": (.265, -.045, .5, 0)}
LX, HO, SAG, LL = (-1.86, -1.02, -.06, .92, 1.80), 2.42, .34, 2.6
lina = lambda x: HO - SAG * (1 - (x / LL) ** 2)
nara = lambda i: lambda o, m: m.startswith("papper_%d" % (i + 1)) or m == "lampa%d" % (i + 1) or m in ("papp", "trad") and abs(mitt(o).x - LX[i]) < .3 or m == "sladd" and matt(o).x < .3 and abs(mitt(o).x - LX[i]) < .3
hornen = lambda o: [o.matrix_world @ Vector(v) for v in o.bound_box]
mitt = lambda o: sum(hornen(o), Vector()) / 8
matt = lambda o: Vector([max(p[i] for p in hornen(o)) - min(p[i] for p in hornen(o)) for i in range(3)])
namn = lambda *n: lambda o, m: o.name.split(".")[0] in n
mat_ = lambda *n: lambda o, m: m in n


def skal(g, n=24, ytor="metal", vill=None):                                 # kollision: konvext skal av gruppens punkter (spelets koordinater)
    return lambda P: [(P[g] if vill is None else P[g][vill(P[g])], n, ytor)]


def lador(L, ytor):
    """[(x0, x1, y0, y1, z0, z1)] i Blenders ordning"""
    return lambda P: [(np.array([E((x, y, z)) for x in q[:2] for y in q[2:4] for z in q[4:]]), 26, ytor) for q in L]


def skivor(g, H, n, ytor):
    return lambda P: [(P[g][(P[g][:, 1] > a) & (P[g][:, 1] < b)], n, ytor) for a, b in H]


def spill(*K):
    return lambda P: [x for k in K for x in k(P)]


KROKH = .60                                                                  # lyktan gungar i ett eget barn. Kroken med kollisionen står still, med fästet så här högt över marken


def krok(g):
    def f(P):
        q = P[g][P[g][:, 1] < -.10] + (0, KROKH, 0)
        assert -.005 < q[:, 1].min() < .30, (g, "lyktans underkant över marken", q[:, 1].min())
        return [(q, 20, "wood")]
    return f


SKRAP = lambda tri: G(namn("skrap"), tri, ihalig=True, vikt=1.4)            # löv och barr
KARTA = {
    "Gravljus": dict(blend="gravljus.blend", px=2048, grupper={
        **{n: G(vid(q[0], q[1]), t, M=flytt(*q), vikt=v, lys=vaxlys(*l)) for (n, q), t, v, l in zip(QL.items(), ((5200, 1500, 320), (3600, 1000, 220), (3600, 1000, 220), (4200, 1200, 260)), (1., 1.3, 1.3, 1.2), ((.135,), (.150, .13), (.105, .09), (.068, .05)))},
        "GlasL": G(vid(*QL["Lykta"][:2], "glas", ej=()), (48, 48, 48), "glas", M=flytt(*QL["Lykta"]), sot=(.046, .216)), "GlasR": G(vid(*QL["Rund"][:2], "glas", ej=()), (700, 220, 60), "glas", M=flytt(*QL["Rund"]), sot=(.034, .122))},
        modeller={"Gravlykta_Jarn": (("Lykta", "GlasL"), skal("Lykta", 30)), "Gravljus_Vitt": (("Vit",), skal("Vit", 26)), "Gravljus_Rott": (("Rod",), skal("Rod", 26)), "Gravlykta_Rund": (("Rund", "GlasR"), skal("Rund", 28))}),
    "Kraftlyktor": dict(blend="kraftlyktor.blend", px=4096, grupper={
        **{f"L{i}": G(nara(i), ((3600, 1100, 260) if i in (0, 4) else (4200, 1300, 800)), lage="tat", bur=.006, M=Matrix.Translation((-LX[i], 0, -lina(LX[i]))), ihalig=True, vikt=2.1, lys=lambda P, m: np.where(np.char.startswith(m, "papper"), .55 + .45 * np.exp(-((P[:, 2] + .30) / .11) ** 2), np.where(np.char.startswith(m, "lampa"), 1., 0))) for i in range(5)},
        "Stolpar": G(lambda o, m: m == "stolpe" or m == "rep" and abs(mitt(o).x) > 2.35 or m == "trad" and abs(mitt(o).x) > 2.4, (3600, 1200, 260), M=Matrix.Identity(4), vikt=.6),
        "Lina": G(lambda o, m: matt(o).x > 4 and m in ("rep", "sladd") or m == "rep" and abs(mitt(o).x) < 2.3, (3600, 900, 160), M=Matrix.Identity(4), helt=True, vikt=.3),
        "Andar": G(lambda o, m: m in ("rep", "trad") and abs(mitt(o).x) > 2.4, (1500, 500, 220), M=Matrix.Identity(4), blend="kraftlyktor_lina.blend", vikt=.3)},
        modeller={**{f"Kraftlykta_{i + 1}": ((f"L{i}",), None) for i in range(5)}, **{f"Kraftkrok_{i + 1}": ((), krok(f"L{i}")) for i in range(5)}, "Kraftlina_Stolpar": (("Stolpar",), lambda P: [(P["Stolpar"][(P["Stolpar"][:, 0] * s > 2.4) & (abs(P["Stolpar"][:, 0]) < 2.72) & (abs(P["Stolpar"][:, 2]) < .072)], 20, "wood") for s in (1, -1)]),
                  "Kraftlina": (("Lina",), None), "Kraftlina_Andar": (("Andar",), lambda P: [(P["Andar"][P["Andar"][:, 0] * s > 0], 20, "wood") for s in (1, -1)])}),
    "Kummel": dict(blend="kummel.blend", px=4096, grupper={
        "Rose": G(namn("kummel"), (24000, 7500, 1700), "tat", bur=.035, omnat=.0075), "Fot": G(namn("fot"), (4200, 1300, 260), "tat", bur=.025)},
        modeller={"Kummel": (("Rose", "Fot"), spill(skivor("Rose", ((-.5, .25), (.2, .8), (.75, 1.35), (1.3, 1.9), (1.85, 9)), 34, "concrete"), lambda P: [(P["Fot"][P["Fot"][:, 1] > -.05], 26, "concrete")]))}),
    "Sjojungfru": dict(blend="sjojungfru.blend", px=2048, grupper={
        "Kropp": G(namn("skal", "kropp", "oga0", "oga1", "fena"), (22000, 8000, 2200), "tat", bur=.012, vikt=1.5, dolda=("Har",)), "Har": G(namn("har"), (11000, 3600, 800), "tat", bur=.016, omnat=.0045, vikt=1.5, vass=180)},
        modeller={}),
    "Sjosten": dict(blend="sjojungfru.blend", px=2048, grupper={
        "Sten": G(namn("sten"), (7000, 2400, 600), "tat", bur=.03), "Tang": G(namn("tang"), (9000, 2600, 300), vikt=1.6, ihalig=True)}, modeller={}),
    "Minne": dict(blend="sjomansminne.blend", px=4096, grupper={
        "Hall": G(namn("hall"), (6000, 2200, 600), "tat", bur=.02, vikt=1.5, vass=32, viktad=True), "Ankare": G(mat_("jarn"), (7000, 2400, 600), "tat", bur=.010, vikt=1.3), "Strand": G(mat_("strandsten", "jord"), (13000, 4200, 900), "tat", bur=.06, falt=(1.60, 1.24, -.27, .024)),
        "Skrap": SKRAP((1000, 350, 60))},
        modeller={"Sjomansminne": (("Hall", "Ankare", "Strand", "Skrap"), spill(skivor("Hall", ((-.5, .6), (.5, 9)), 34, "concrete"), lambda P: [(P["Strand"], 30, "concrete")], lambda P: [(P["Ankare"][(P["Ankare"][:, 0] > a) & (P["Ankare"][:, 0] < b)], 24, "metal") for a, b in ((-.7, .1), (.05, .5), (.45, 1.1))]))}),
    "Troll": dict(blend="troll.blend", px=4096, grupper={
        "Troll": G(namn("troll", "Sphere"), (24000, 8500, 2400), "tat", bur=.02), "Tradar": G(namn("tradar"), (9000, 3000, 500), ihalig=True), "Block": G(namn("block"), (3200, 1200, 300), "tat", bur=.02), "Skrap": SKRAP((1400, 450, 80))},
        modeller={"Skogstroll": (("Troll", "Tradar", "Block", "Skrap"), spill(lambda P: [(P["Block"], 34, "concrete")], skivor("Troll", ((-.3, .22), (.2, .8), (.7, 1.35), (1.25, 1.75), (1.65, 9)), 30, "wood")))}),
    "Vardkas": dict(blend="vardkas.blend", px=4096, grupper={
        "Stockar": G(namn("stockar"), (30000, 10000, 2600), ihalig=True), "Ris": G(namn("ris", "naver", "flisor"), (9500, 2300, 260), ihalig=True, vikt=.8), "Sten": G(namn("stenar"), (9000, 2800, 600), "tat", bur=.02)},
        modeller={"Vardkas": (("Stockar", "Ris", "Sten"), lambda P: [(P["Stockar"][(P["Stockar"][:, 1] > a) & (P["Stockar"][:, 1] < b)], 30, "wood") for a, b in ((-.4, .7), (.6, 1.5), (1.4, 2.4), (2.3, 3.2), (3.1, 9))])}),
    "Glasskiosk": dict(blend="glasskiosk_spel.blend", px=4096, grupper={
        "Hus": G(lambda o, m: not o.name.startswith(("oppen", "stangd", "varor")) and m not in ("ruta", "burk", "mark", "skylt"), (52000, 19000, 9500), rak=True, vass=38),
        "Lista": G(mat_("skylt"), (2, 2, 2), vikt=2.6, helt=True), "Oppen": G(lambda o, m: o.name.startswith("oppen") and m != "strut", (4400, 1500, 400), rak=True, vass=38, dolj=("Stangd",)), "Strut": G(lambda o, m: o.name.startswith("oppen") and m == "strut", (1100, 400, 90), vikt=5, vass=42, dolj=("Stangd",)), "Stangd": G(lambda o, m: o.name.startswith("stangd"), (900, 500, 150), rak=True, vass=38, dolj=("Oppen", "Strut")),
        "Glas": G(mat_("ruta", "burk"), (2600, 600, 12), "glas", rak=True)},
        modeller={"Glasskiosk": (("Hus", "Lista", "Glas"), lambda P: lador([(-1.15, 1.15, -1.4, .92, -.5, .24), (-1.17, 1.17, .87, .945, .24, 2.3), (1.10, 1.17, -.74, .93, .24, 2.3), (-1.17, -1.10, -.74, .93, .24, 2.3), (-1.15, 1.15, -.745, -.66, .24, 1.05), (-1.15, -.98, -.745, -.66, 1.0, 2.3), (.24, 1.15, -.745, -.66, 1.0, 2.3), (-1.0, .3, -.745, -.66, 1.99, 2.3),
                                                                           (-1.02, .30, -.42, .10, .24, 1.0), (-1.15, 1.15, -1.40, -1.28, 2.08, 2.24), *((x - .06, x + .06, -1.40, -1.28, .2, 2.2) for x in (-1.09, 1.09)), (-1., 1., .60, .87, 1.28, 1.72)], "wood")(P)
                                  + [(np.array([E((s * x, y, z)) for x, z in ((0, 3.42), (0, 3.36), (1.46, 2.06), (1.46, 1.99)) for y in (-1.6, 1.18)]), 26, "metal") for s in (1, -1)] + [(np.array([E((x, y, z)) for x, z in ((-1.15, 2.28), (1.15, 2.28), (0, 3.36)) for y in q]), 20, "wood") for q in ((-.75, -.69), (.88, .95))]),
                  "Glasskiosk_Oppen": (("Oppen", "Strut"), lambda P: [(P["Oppen"][P["Oppen"][:, 1] > 1.3], 24, "wood"), (P["Oppen"][(P["Oppen"][:, 1] < 1.10)], 24, "wood")]), "Glasskiosk_Stangd": (("Stangd",), skal("Stangd", 24, "wood"))}),
}
KARTA["Glassvaror"] = dict(blend="glasskiosk_spel.blend", px=2048, grupper={      # allt inne i kiosken: egen texturbild, så att etiketterna går att läsa. Kollisionen för hyllor och frys ligger i huset
    "Stort": G(lambda o, m: o.name.startswith("varor") and m in ("inne", "vagg", "bank", "frys", "gra", "tyg"), (6600, 2400, 420), rak=True, vikt=.40, vass=42),
    "Varor": G(lambda o, m: o.name.startswith("varor") and m not in ("inne", "vagg", "bank", "frys", "gra", "tyg", "tryck"), (26000, 7600, 1100), vass=42), "Tryck": G(lambda o, m: o.name.startswith("varor") and m == "tryck", (5200, 1700, 420), vikt=1.7, helt=True, vass=42)},
    modeller={"Glasskiosk_Varor": (("Stort", "Varor", "Tryck"), None)})
KARTA["Sjojungfru"]["modeller"] = {"Sjojungfru_Figur": (("Kropp", "Har"), None)}
KARTA["Sjosten"]["modeller"] = {"Sjojungfru": (("Sten", "Tang"), None)}      # kollisionen läggs i export
K = KARTA[NAMN]


def valj(*o):
    LS.valj(*o)


def nytt(namn_, me):
    o = bpy.data.objects.new(namn_, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def tri(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def grupp_kvar(o, villkor):
    """Tar bort alla ytor där villkor(gruppindex) är falskt."""
    g = np.zeros(len(o.data.polygons), np.int32)
    o.data.attributes["grp"].data.foreach_get("value", g)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~villkor(g))[0]], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def synliga(o, tak):
    """Tar bort ytor som ingen kan se: 40 strålar åt alla håll träffar alla något inom 7 meter."""
    me = o.data
    T = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices] + tak[0], [tuple(p.vertices) for p in me.polygons] + [tuple(i + len(me.vertices) for i in f) for f in tak[1]])
    k = np.arange(40) + .5
    ph, th = np.arccos(1 - 2 * k / 40), math.pi * (1 + 5 ** .5) * k
    D = [Vector(q) for q in np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)]
    bm = bmesh.new()
    bm.from_mesh(me)
    syns = set()
    for f in bm.faces:
        c, n = f.calc_center_median(), f.normal
        pr = [c]
        if max(e.calc_length() for e in f.edges) > .08:                     # en lång bräda kan vara skymd på mitten men synas vid ändarna
            V = [v.co for v in f.verts]
            pr += [V[i].lerp(V[i - 1], u).lerp(c, .12) for i in range(len(V)) for u in (0, .2, .4, .6, .8)]
        if any(T.ray_cast(p + n * .0008, q, 7)[0] is None for p in pr for q in D if q.dot(n) > .06):
            syns.update(f.verts)
    syns |= {e.other_vert(v) for v in list(syns) for e in v.link_edges}
    bort = [f for f in bm.faces if not any(v in syns for v in f.verts)]
    n0 = len(bm.faces)
    bmesh.ops.delete(bm, geom=bort, context="FACES")
    bm.to_mesh(me)
    bm.free()
    print("GÖMT", o.name, f"{len(bort) / max(1, n0):.0%}", flush=True)


TUVOR = []


def hamta():
    """Läser scenerna och samlar varje grupps objekt som ett nät i spelets läge."""
    ut = {}
    for fil in dict.fromkeys([K["blend"]] + [g["blend"] for g in K["grupper"].values() if "blend" in g]):
        if ut:
            with bpy.data.libraries.load(str(E3 / fil)) as (a, b):
                b.scenes = a.scenes
            sc = b.scenes[0]
            bpy.context.window.scene = sc
        else:
            bpy.ops.wm.open_mainfile(filepath=str(E3 / fil))
            sc = bpy.context.scene
        for o in sc.objects:
            if o.type == "MESH" and any(g.get("rak") for g in K["grupper"].values()):
                for m in [m for m in o.modifiers if m.type == "BEVEL"]:
                    o.modifiers.remove(m)
        dg = bpy.context.evaluated_depsgraph_get()
        rn = np.random.default_rng(3)
        for o in list(sc.objects):
            if "rot" in o:                                                  # grästuvorna: bara platserna, spelets eget gräs ställs där i export
                TUVOR[:] = [*o["rot"]], [*o["hojd"]]
            if o.type != "MESH":
                continue
            m = o.data.materials[0].name.split(".")[0] if o.data.materials and o.data.materials[0] and not o.data.materials[0].name.startswith("plast") else o.data.materials[0].name if o.data.materials else ""
            for n, g in K["grupper"].items():
                if g.get("blend", K["blend"]) == fil and g["sel"](o, m):
                    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
                    me.transform(o.matrix_world)
                    if me.materials and o.matrix_world.determinant() < 0:
                        me.flip_normals()
                    a = me.attributes.new("slump", "FLOAT", "POINT")
                    a.data.foreach_set("value", np.full(len(me.vertices), rn.random(), np.float32))
                    if "lys" in g:
                        L = np.array([(g["M"] @ v.co)[:] for v in me.vertices])
                        q = me.attributes.new("lys", "FLOAT", "POINT")
                        q.data.foreach_set("value", np.asarray(g["lys"](L, np.full(len(L), m)), np.float32))
                    ut.setdefault(n, []).append((me, m))
                    break
    return ut


def nat():
    D = hamta()
    assert set(D) == set(K["grupper"]), set(K["grupper"]) - set(D)
    for m in bpy.data.materials:                                            # slumptalet per objekt försvinner när delarna slås ihop
        for q in [q for q in (m.node_tree.nodes if m.use_nodes else ()) if q.type == "OBJECT_INFO"]:
            a = m.node_tree.nodes.new("ShaderNodeAttribute")
            a.attribute_name = "slump"
            for l in list(q.outputs["Random"].links):
                m.node_tree.links.new(a.outputs["Fac"], l.to_socket)
    for q in [q for m in bpy.data.materials if m.use_nodes for q in m.node_tree.nodes if q.type == "UVMAP"]:
        q.uv_map = "UVMap"
    gamla = list(bpy.data.objects)
    hog = {}
    for n, L in D.items():
        obs = [nytt("t", me) for me, _ in L]
        valj(*obs)
        if len(obs) > 1:
            bpy.ops.object.join()
        o = bpy.context.object
        o.name = "t_" + n
        hog[n] = o
    for o in gamla:
        bpy.data.objects.remove(o)
    print("HÄMTAT", {n: tri(o) for n, o in hog.items()}, round(time.time() - t0), "s", flush=True)
    lag = []
    for i, (n, g) in enumerate(K["grupper"].items()):
        o = nytt("l_" + n, hog[n].data.copy())
        if "falt" in g:                                                     # stenbädden: ett höjdfält som följer stenarnas ovansida
            rx, ry, cy, st = g["falt"]
            T = BVHTree.FromPolygons([tuple(v.co) for v in hog[n].data.vertices], [tuple(p.vertices) for p in hog[n].data.polygons])
            X, Y = np.arange(-rx, rx + st, st), np.arange(cy - ry, cy + ry + st, st)
            Z = {}
            for a, x in enumerate(X):
                for b, y in enumerate(Y):
                    p = T.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]
                    Z[a, b] = p.z if p else None
            inne = lambda a, b: Z.get((a, b)) is not None
            V, F, ix = [], [], {}
            for (a, b), z in Z.items():
                if z is not None or any(inne(a + p, b + q) for p in (-1, 0, 1) for q in (-1, 0, 1)):
                    ix[a, b] = len(V)
                    V.append((X[a], Y[b], z if z is not None else -.10))      # kanten går ned i marken
            for a, b in ix:
                q = [(a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)]
                if all(x in ix for x in q):
                    F.append([ix[x] for x in q])
            me = bpy.data.meshes.new("falt")
            me.from_pydata(V, [], F)
            o.data = me
        if "omnat" in g:
            r = o.modifiers.new("r", "REMESH")
            r.mode, r.voxel_size = "VOXEL", g["omnat"]
            valj(o)
            bpy.ops.object.modifier_apply(modifier="r")
        if g["lage"] == "tat":
            o.data.materials.clear()
            LS.gles(o, max(60000, g["tri"][0] * 5))
        if not (g["lage"] == "glas" or g.get("helt") or "falt" in g):
            tak = ([], [])
            for x in g.get("dolda", ()):
                pass
            synliga(o, tak)
        LS.gles(o, g["tri"][0])
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(g.get("vass", 48)))
        a = o.data.attributes.new("grp", "INT", "FACE")
        a.data.foreach_set("value", np.full(len(o.data.polygons), i, np.int32))
        lag.append(o)
        print("GLES", n, tri(o), round(time.time() - t0), "s", flush=True)
    for o in lag:                                                           # bakningens UV skilt från tryckets
        for l in o.data.uv_layers:
            l.active_render = l.name == "UVMap"
        l = o.data.uv_layers.new(name="bak", do_init=False)
        o.data.uv_layers.active = o.data.uv_layers["bak"]
    valj(*lag)
    if len(lag) > 1:
        bpy.ops.object.join()
    A = bpy.context.object
    A.data.uv_layers.active = A.data.uv_layers["bak"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(64), island_margin=0, area_weight=.3, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    grp = np.zeros(len(A.data.polygons), np.int32)
    A.data.attributes["grp"].data.foreach_get("value", grp)
    antal = np.zeros(len(grp), np.int32)
    A.data.polygons.foreach_get("loop_total", antal)
    vikt = np.array([g.get("vikt", 1.) * (.02 if g["lage"] == "glas" else 1) for g in K["grupper"].values()], np.float32)
    U = np.zeros(len(A.data.loops) * 2, np.float32)
    A.data.uv_layers["bak"].data.foreach_get("uv", U)
    U = U.reshape(-1, 2) * np.repeat(vikt[grp], antal)[:, None]
    A.data.uv_layers["bak"].data.foreach_set("uv", U.ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=2.4 / K["px"], rotate=True, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    U = np.zeros(len(A.data.loops) * 2, np.float32)
    A.data.uv_layers["bak"].data.foreach_get("uv", U)
    if U.max() > 1 or U.min() < 0:                                          # packningen kan hamna utanför rutan
        U = (U - min(U.min(), 0)) / (max(U.max(), 1) - min(U.min(), 0)) * .999
        A.data.uv_layers["bak"].data.foreach_set("uv", U)
        print("UV utanför rutan, krympt", flush=True)
    for i, (n, g) in enumerate(K["grupper"].items()):
        o = nytt(f"{n}_0", A.data.copy())
        grupp_kvar(o, lambda q: q == i)
        for l in (1, 2):
            x = nytt(f"{n}_{l}", o.data.copy())
            LS.gles(x, g["tri"][l])
        for l in range(3):
            if g.get("viktad"):
                viktade(bpy.data.objects[f"{n}_{l}"], g["vass"])
            me = bpy.data.objects[f"{n}_{l}"].data
            print("LOD", n, l, tri(bpy.data.objects[f"{n}_{l}"]), flush=True)
        if g["lage"] != "tat":
            bpy.data.objects.remove(hog[n])
    bpy.data.objects.remove(A)
    if TUVOR:
        bpy.context.scene["rot"], bpy.context.scene["hojd"] = TUVOR
    bpy.ops.wm.save_as_mainfile(filepath=NAT, compress=True)
    print("NAT KLAR", round(time.time() - t0), "s", flush=True)



def viktade(o, vass):
    """Normaler vägda efter ytornas storlek: en plan yta skuggas plant ända ut till kanten. Utan det får den ljusa kilar i spelet."""
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(vass))
    q = o.modifiers.new("vn", "WEIGHTED_NORMAL")
    q.mode, q.weight, q.keep_sharp = "FACE_AREA", 100, True
    valj(o)
    bpy.ops.object.modifier_apply(modifier="vn")


def niva():
    """Gör om avståndsnivå 1 och 2 från det färdiga nätet: samma UV, så ingen ny bakning behövs."""
    bpy.ops.wm.open_mainfile(filepath=NAT)
    for n, g in K["grupper"].items():
        for l in (1, 2):
            o = bpy.data.objects[f"{n}_{l}"]
            o.data = bpy.data.objects[f"{n}_0"].data.copy()
            LS.gles(o, g["tri"][l])
            if g.get("viktad"):
                viktade(o, g["vass"])
            print("LOD", n, l, tri(o), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=NAT, compress=True)


def baka():
    bpy.ops.wm.open_mainfile(filepath=NAT)
    S = bpy.context.scene
    grafik.grafikkort(S)
    S.cycles.samples, S.cycles.use_denoising = 24, False
    if not S.world:
        S.world = bpy.data.worlds.new("w")
    S.world.light_settings.distance = K.get("ao", .35)
    px = K["px"]
    img = bpy.data.images.new("t", px, px, float_buffer=True, alpha=True)
    img.colorspace_settings.name = "Non-Color"
    B = S.render.bake
    B.margin = 0
    tom = bpy.data.materials.new("mal")
    tom.use_nodes = True
    for m in bpy.data.materials:
        if m.use_nodes:
            q = m.node_tree.nodes.new("ShaderNodeTexImage")
            q.image = img
            m.node_tree.nodes.active = q
            m["e"] = m.node_tree.nodes.new("ShaderNodeEmission").name
    bakas = {n: g for n, g in K["grupper"].items() if g["lage"] != "glas"}

    def kanal(k):
        for m in bpy.data.materials:
            if not m.use_nodes or "e" not in m:
                continue
            t = m.node_tree
            p, e = next((q for q in t.nodes if q.type == "BSDF_PRINCIPLED"), None), t.nodes[m["e"]]
            u = next(q for q in t.nodes if q.type == "OUTPUT_MATERIAL")
            if k in ("normal", "ao") or p is None:
                if p:
                    t.links.new(p.outputs[0], u.inputs[0])
                continue
            if k == "lys":
                a = t.nodes.new("ShaderNodeAttribute")
                a.attribute_name = "lys"
                t.links.new(a.outputs["Fac"], e.inputs[0])
            else:
                i = p.inputs[{"farg": "Base Color", "stravt": "Roughness", "metall": "Metallic"}[k]]
                for l in list(e.inputs[0].links):
                    t.links.remove(l)
                if i.links:
                    t.links.new(i.links[0].from_socket, e.inputs[0])
                else:
                    v = i.default_value
                    e.inputs[0].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
            t.links.new(e.outputs[0], u.inputs[0])

    for k in ("farg", "stravt", "metall", "normal", "ao") + (("lys",) if any("lys" in g for g in bakas.values()) else ()):
        img.pixels.foreach_set(np.zeros(px * px * 4, np.float32))
        kanal(k)
        for n, g in bakas.items():
            o, tat = bpy.data.objects[n + "_0"], bpy.data.objects.get("t_" + n)
            if k == "lys" and "lys" not in g:
                continue
            for x in bpy.data.objects:                                     # grannarna skuggar bara i skymningskartan
                nn = x.name[2:] if x.name.startswith("t_") else x.name[:-2]
                x.hide_render = x not in (o, tat) and not (nn in bakas and nn not in g.get("dolj", ()) and "M" not in g and (x.name.startswith("t_") or x.name.endswith("_0") and "t_" + nn not in bpy.data.objects))
            B.use_clear = False
            if tat:
                o.data.materials.clear(), o.data.materials.append(tom)
                valj(tat, o)
                bpy.context.view_layer.objects.active = o
                B.use_selected_to_active, B.cage_extrusion, B.max_ray_distance = True, g["bur"], g["bur"] * 2.6
            else:
                valj(o)
                B.use_selected_to_active = False
            o.data.uv_layers.active = o.data.uv_layers["bak"]
            bpy.ops.object.bake(type={"normal": "NORMAL", "ao": "AO"}.get(k, "EMIT"), use_clear=False, margin=0, **({"normal_space": "TANGENT"} if k == "normal" else {}))
        a = np.empty(px * px * 4, np.float32)
        img.pixels.foreach_get(a)
        a = a.reshape(px, px, 4)[::-1]
        np.save(OUT / f"e3_{NAMN}_{k}.npy", a[..., :3].astype(np.float16) if k in ("farg", "normal") else a[..., 0].astype(np.float16))
        print("BAKAT", k, round(time.time() - t0), "s", flush=True)
    # vilka bildpunkter som hör till modellen, ur UV: resten fylls från grannarna i saga_tex.py
    T = []
    for n in bakas:
        me = bpy.data.objects[n + "_0"].data
        U = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers["bak"].data.foreach_get("uv", U)
        U = U.reshape(-1, 2)
        me.calc_loop_triangles()
        L = np.zeros(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("loops", L)
        T.append(U[L].reshape(-1, 3, 2))
    np.save(OUT / f"e3_{NAMN}_uv.npy", np.concatenate(T))


def sotuv(P, z0, z1):
    """Sotglas: v = höjden på glaset, u = varvet runt lyktan, utan hopp i skarven."""
    a = [math.atan2(p.y, p.x) / (2 * math.pi) for p in P]
    return [((x - round(x - a[0])) * 2, (p.z - z0) / (z1 - z0)) for x, p in zip(a, P)]


def export():
    bpy.ops.wm.open_mainfile(filepath=NAT)
    sys.path.insert(0, str(HERE.parent / "smaobjekt"))
    import random
    import modell as mo
    import vaxtbas as vb
    rot, hojd = [*bpy.context.scene.get("rot", ())], [*bpy.context.scene.get("hojd", ())]
    mo.coplanar = lambda *a, **k: []
    ytor, P0 = {}, {}
    for n, g in K["grupper"].items():
        M = g.get("M", Matrix.Identity(4))
        for l in range(3):
            me = bpy.data.objects[f"{n}_{l}"].data
            me.transform(M)
            U, N = me.uv_layers["bak"].data, me.corner_normals
            ytor[n, l] = [([E(me.vertices[me.loops[i].vertex_index].co) for i in p.loop_indices], sotuv([me.vertices[me.loops[i].vertex_index].co for i in p.loop_indices], *g["sot"]) if "sot" in g else [tuple(U[i].uv) for i in p.loop_indices], E(p.normal), "SgSotglas" if "sot" in g else "SgGlas" if g["lage"] == "glas" else "Sg" + NAMN, (l,), [E(N[i].vector if N[i].vector.dot(p.normal) > .3 else p.normal) for i in p.loop_indices]) for p in me.polygons if p.area > 1e-10]
        P0[n] = np.array([p for y in ytor[n, 0] for p in y[0]])
    if NAMN == "Sjojungfru":                                                # figurens kollision ligger hos stenen
        np.save(OUT / "e3_sjo_figur.npy", P0["Kropp"])
    for namn_, (gr, kol) in K["modeller"].items():
        m = vb.V(namn_) if rot else mo.M(namn_)
        m.usage = mo.M.usage
        for n in gr:
            for l in range(3):
                m.f += ytor[n, l]
        if namn_.startswith("Kraftkrok"):                                   # en liten järnbit, dold inne i kroken eller linan: spelet vill ha något att rita
            m.box(-.002, .002, KROKH - .0045, KROKH - .0015, -.002, .002, "TorgJarn", col=None)
        rn = random.Random(namn_)
        for i in range(0, len(rot), 3):
            vb.gras(m, Vector(E(rot[i:i + 3])), rn.uniform(*hojd) * 1.25, rn)
        H = kol(P0) if kol else []
        if NAMN == "Sjosten":
            P, F = P0["Sten"], np.load(OUT / "e3_sjo_figur.npy")
            H = [(P[(P[:, 1] > a) & (P[:, 1] < b)], 30, "concrete") for a, b in ((-3, -1.0), (-1.1, -.2), (-.3, .4), (.3, 9))]
            H += [(F[(F[:, 1] > a) & (F[:, 1] < b)], 24, "metal") for a, b in ((.95, 1.32), (1.28, 9))] + [(F[(F[:, 1] < 1.0) & (F[:, 0] > a) & (F[:, 0] < b)], 24, "metal") for a, b in ((-.3, .25), (.2, .55), (.5, 1.2))]
        for q, n, y in H:
            assert len(q) >= 6, (namn_, n, y, len(q))
            h, c = LS.hull(q, n)
            m.col.append((h, c, mo.GM[y]))
        m.build()
    mo.spara()


for s in STEG:
    {"nat": nat, "niva": niva, "baka": baka, "export": export}[s]()
