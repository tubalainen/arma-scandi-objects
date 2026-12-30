r"""Väder och slitage: varje grupp av modeller får en egen utfälld karta (UV set 2) med lav, mossa, rinnmärken, fukt och rost.

    blender -b --python tools\miljo\slitage.py -- <mapp med SO_*.blend> <mats.json> <grupp>    fäller ut, skriver .fbx/.blend på nytt och slit_<grupp>.npz
    python tools\miljo\slitage.py <mapp> <grupp>                                              målar SO_Miljo_<grupp>_MCR.tif och _MASK.tif

MCR: 128 = ingen ändring (färg i RGB, strävhet i alfa). Över 128 bränner spelet ut färgen (lysande fläckar, provat), så kartan går bara nedåt. Den räknas i sRGB. MASK: R = lager 2 (lav på sten, rost på järn), G = lager 3 (mossa)."""
import json, math, os, sys
import numpy as np
GRUPP = {                                                                   # grupp: (bildens sida, modeller)
    "KyrkSten": (2048, [f"Gravsten_0{i}" for i in range(1, 7)] + ["Minneslund", "Jarnkors", "Gravstaket", "Vattenpost", "Kannstall"]),
    "Pav": (2048, ["Musikpaviljong"]), "Bro": (1024, ["Trabro"]), "Damm": (1024, ["Damm"]),
    "Park": (2048, ["Parksoffa", "Pollare", "Pollare_Kedja", "Gatlykta_01", "Gatlykta_02", "Blomurna"]),
    "Gard": (2048, [f"Gardesgard_{n}" for n in ("Rak", "Horn", "Grind", "Grindblad", "Ande_V", "Ande_H", "Kort")]),
    "KyrkMur": (2048, ["Kyrkogardsmur_Rak", "Kyrkogardsmur_Horn", "Kyrkogrind", "Kyrkogrind_Blad"]),
    "Byn": (2048, ["Bautasten_01", "Bautasten_02", "Domarsten_01", "Domarsten_02", "Domarsten_03", "Milsten", "Langbord", "Brunn"]),
    "Vatten": (2048, ["Vindskydd", "Eldstad", "Badbrygga", "Ankare", "Natstall", "Syrenbersa"]),
    "Torg2": (2048, ["Torgstand", "Torgstand_Tomt", "Torgklocka", "Cykelstall", "Cykelstall_Tomt"]),
    "Torg3": (2048, ["Torgstand_Rod", "Torgstand_Bla"]),
    "Residens": (2048, ["Residens_Steg", "Stenbank", "Vagbank", "Torgkiosk", "Torgfontan"]),
}
JARN = ("AnkarJarn", "ResPlat", "TorgJarn", "TorgJarnKant", "KannGron", "KannGronJarn", "KannVit", "TorgKedja", "PavTak", "FontJarn", "FontJarnKant", "TorgZink", "KlockVit", "CykelGron", "CykelBla", "CykelRod")
TRA = ("BroTra", "ResVit", "BroRacke", "PavVit", "PavGron", "PavGolv", "SoffaTra", "SoffaTraSliten", "GardTra", "GardTraMork", "GardTraLjus", "GardVidja", "TorgTra", "LadTra", "DukGron", "DukVit", "Timmer", "TimmerMork", "BryggPale", "AlgPale")
LJUS = lambda t: 1.9 if t in JARN else 1.3                                  # kartan får bara mörka ned (se mala): grundfärgen höjs så mycket i materialet
UNDAN = ("Torv", "ResRuta", "Lind", "FogMossa", "Aska", "Kol", "SotJarn", "BojGlas", "Rep", "TimmerAnde", "MilText", "Linne", "Porslin", "MuggBla", "MuggVit", "BestickMatt", "HinkZink", "Vx", "Blom", "Syren", "TorgGlas", "FontVatten", "FontStrale", "FontFilm", "GardSnitt", "CykelK", "CykelGummi", "SadelBrun", "Appl", "Tomat", "Potatis", "Lok", "Morot", "Kal", "VagGron", "KorgVidja", "TorgVara", "ByVara", "KlockVisare", "Griffel", "Krit", "Papper")                                          # växter och glas har egna material
GOMT = .012                                                                 # hörnbit i kartan för allt som ligger under marken


def med(n):
    return not n.startswith(UNDAN)


def gnamn(tile, grupp):
    return f"{tile}_{grupp}"


# ---------------------------------------------------------------- Blender
def fall_ut(IN, matsf, grupp):
    import bmesh, bpy
    from mathutils import Matrix, Vector
    S, namn = GRUPP[grupp]
    MATS = json.load(open(matsf))
    inv = {v: k for k, v in MATS.items()}
    obs, meta = [], []
    for n in namn:                                                          # allt i en enda scen: samma karta för hela gruppen
        with bpy.data.libraries.load(f"{IN}/SO_{n}.blend") as (a, b):
            b.objects = [x for x in a.objects if x.startswith(n + "_LOD")]
        for o in b.objects:
            bpy.context.scene.collection.objects.link(o)
            obs.append(o)
            meta.append((n, int(o.name.split("_LOD")[1][0])))
    kopior, comp0 = [], 0
    for o, (n, l) in zip(obs, meta):                                        # svetsad kopia: originalets ytor delar inga hörn
        me = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.layers.int.new("fi"), bm.faces.layers.int.new("comp")
        fi, cl = bm.faces.layers.int["fi"], bm.faces.layers.int["comp"]
        for f in bm.faces:
            f[fi] = f.index
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
        bm.faces.ensure_lookup_table()
        co = {}
        for f in bm.faces:                                                  # sammanhängande delar = en sten, en stång
            if f in co:
                continue
            st, co[f] = [f], comp0
            while st:
                g = st.pop()
                for e in g.edges:
                    for h in e.link_faces:
                        if h not in co:
                            co[h] = comp0
                            st.append(h)
            comp0 += 1
        for f in bm.faces:
            f[cl] = co[f]
            nm = me.materials[f.material_index].name.split(".")[0]
            f.select = med(inv.get(nm, nm)) and max(v.co.z for v in f.verts) > -.03
            f.hide = not f.select
        sk = (1, .5, .33)[l]
        bmesh.ops.scale(bm, vec=(sk,) * 3, verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        k = bpy.data.objects.new(f"k_{o.name}", me)
        bpy.context.scene.collection.objects.link(k)
        me.uv_layers.active = me.uv_layers[0]
        kopior.append(k)
    bpy.ops.object.select_all(action="DESELECT")
    for k in kopior:
        k.select_set(True)
    bpy.context.view_layer.objects.active = kopior[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.2 / S, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    P, N, M, C, O, V = (np.zeros((S, S, k), t) for k, t in ((3, "f4"), (3, "f4"), (1, "i2"), (1, "i4"), (1, "i2"), (2, "f4")))
    M[:], C[:], O[:] = -1, -1, -1
    names = sorted({inv.get(m.name.split(".")[0], m.name) for o in obs for m in o.data.materials})
    for oi, (o, k, (n, l)) in enumerate(zip(obs, kopior, meta)):
        me, mk, sk = o.data, k.data, (1, .5, .33)[l]
        uv2 = me.uv_layers.new(name="UVMap2")
        me.uv_layers.active_index = 0
        fa, ca, U = mk.attributes["fi"].data, mk.attributes["comp"].data, mk.uv_layers[0].data
        hitta = {fa[p.index].value: p for p in mk.polygons}
        for p in me.polygons:
            q = hitta.get(p.index)
            tn = inv.get(me.materials[p.material_index].name.split(".")[0], "")
            syn = max(me.vertices[v].co.z for v in p.vertices) > -.03
            if q is None or not med(tn) or not syn:
                for i, li in enumerate(p.loop_indices):
                    uv2.data[li].uv = (GOMT * .3 + GOMT * .2 * (i % 2), GOMT * .3 + GOMT * .2 * (i // 2 % 2))
                continue
            ql = [(mk.vertices[mk.loops[j].vertex_index].co / sk, U[j].uv) for j in q.loop_indices]
            T = []
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                u = min(ql, key=lambda t: (t[0] - c).length_squared)[1]
                u = (GOMT + u[0] * (1 - GOMT), GOMT + u[1] * (1 - GOMT))
                uv2.data[li].uv = u
                T.append((np.array(u) * S - .5, np.array(c), np.array(me.corner_normals[li].vector), np.array(me.uv_layers[0].data[li].uv)))
            mi, ci = names.index(tn), ca[q.index].value
            for a, b, c in ((T[0], T[i], T[i + 1]) for i in range(1, len(T) - 1)):
                A, B, D = a[0], b[0], c[0]
                d = (B[0] - A[0]) * (D[1] - A[1]) - (D[0] - A[0]) * (B[1] - A[1])
                if abs(d) < 1e-9:
                    continue
                x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(A, B), D)).astype(int) - 1, 0)
                x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(A, B), D)).astype(int) + 2, S)
                X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
                w1 = ((X - A[0]) * (D[1] - A[1]) - (D[0] - A[0]) * (Y - A[1])) / d
                w2 = ((B[0] - A[0]) * (Y - A[1]) - (X - A[0]) * (B[1] - A[1])) / d
                w0 = 1 - w1 - w2
                i = np.minimum(np.minimum(w0, w1), w2) > -.02
                if not i.any():
                    continue
                q_ = (Y[i], X[i])
                W = np.stack([w0[i], w1[i], w2[i]], 1)
                P[q_], N[q_] = W @ np.stack([a[1], b[1], c[1]]), W @ np.stack([a[2], b[2], c[2]])
                V[q_] = W @ np.stack([a[3], b[3], c[3]])
                M[q_], C[q_], O[q_] = mi, ci, oi
    for k in kopior:
        bpy.data.objects.remove(k)
    # skymning: hur mycket himmel som syns, en modell i taget
    sc = bpy.context.scene
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import grafik, time
    grafik.grafikkort(sc)
    sc.cycles.samples, t0 = 24, time.time()
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.world.light_settings.distance = .45
    im = bpy.data.images.new("ao", S, S, float_buffer=True)
    im.generated_color = (1, 1, 1, 1)
    for m in {m for o in obs for m in o.data.materials}:
        m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = im
        m.node_tree.nodes.active = t
    mark = bpy.data.meshes.new("mark")
    mark.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("mark", mark))
    for o in obs:
        o.hide_render = True
    for o in obs:
        o.hide_render = False
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        o.data.uv_layers.active_index = 1
        bpy.ops.object.bake(type="AO", use_clear=False, margin=3)
        o.data.uv_layers.active_index = 0
        o.hide_render = True
    print(f"SLIT AO {grupp}: {time.time() - t0:.0f} s")
    AO = np.empty(S * S * 4, "f4")
    im.pixels.foreach_get(AO)
    np.savez(f"{IN}/slit_{grupp}.npz", P=P, N=N, V=V, M=M[..., 0], C=C[..., 0], O=O[..., 0], AO=AO.reshape(S, S, 4)[..., 0], names=np.array(names), obj=np.array([f"{n}:{l}" for n, l in meta]))
    print(f"UTFÄLLT {grupp}: {(M >= 0).mean():.0%} av kartan används, {comp0} delar")
    # tillbaka till varje modells egen fil och ny .fbx
    uvs = {(n, l): np.array([tuple(d.uv) for d in o.data.uv_layers["UVMap2"].data], "f4").ravel() for o, (n, l) in zip(obs, meta)}
    info = {}
    for n in namn:
        bpy.ops.wm.open_mainfile(filepath=f"{IN}/SO_{n}.blend")
        for o in bpy.data.objects:
            if o.name.startswith(n + "_LOD"):
                me = o.data
                nor = [tuple(c.vector) for c in me.corner_normals]
                if "UVMap2" in me.uv_layers:
                    me.uv_layers.remove(me.uv_layers["UVMap2"])
                u = me.uv_layers.new(name="UVMap2")
                u.data.foreach_set("uv", uvs[n, int(o.name.split("_LOD")[1][0])])
                me.uv_layers.active_index = 0
                me.uv_layers[0].active_render = True
                me.normals_split_custom_set(nor)
        for m in list(bpy.data.materials):
            k = inv.get(m.name)
            if k and med(k):
                m.name = MATS[gnamn(k, grupp)]
        info[n] = sorted({m.name for o in bpy.data.objects if o.name.startswith(n + "_LOD") for m in o.data.materials if m})
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.fbx(filepath=f"{IN}/SO_{n}.fbx", use_selection=True, object_types={"MESH", "EMPTY"}, use_custom_props=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        bpy.ops.wm.save_as_mainfile(filepath=f"{IN}/slit/SO_{n}.blend")
    json.dump(info, open(f"{IN}/ut_slit_{grupp}.json", "w"), indent=1)
    print("SLIT KLAR", grupp)


# ---------------------------------------------------------------- målningen
def mala(IN, grupp):
    from PIL import Image
    Z = np.load(f"{IN}/slit_{grupp}.npz")
    S = Z["M"].shape[0]
    har = Z["M"] >= 0
    P, N, M, C, O, AO = Z["P"][har], Z["N"][har], Z["M"][har], Z["C"][har], Z["O"][har], np.clip(Z["AO"][har], 0, 1)
    names, obj = [str(x) for x in Z["names"]], [str(x).split(":")[0] for x in Z["obj"]]
    x, y, z = P[:, 0], P[:, 2], P[:, 1]
    up = N[:, 2] / np.maximum(np.linalg.norm(N, axis=1), 1e-6)
    nC = C.max() + 1
    R = np.random.default_rng(17).random((nC, 5)).astype("f4")
    topp, bott = np.full(nC, -9., "f4"), np.full(nC, 9., "f4")
    np.maximum.at(topp, C, y), np.minimum.at(bott, C, y)
    otopp = np.full(len(obj), -9., "f4")
    np.maximum.at(otopp, O, y)
    r1, r2, r3, r4 = (R[C, i] for i in range(4))
    sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    ox = O // 3 * 7.7                                                       # varje modell får sin egen bit av bruset, LOD:arna samma

    def brus(sk, sx=1., sy=1., sz=1., fro=0, okt=3):
        ut, amp, tot = np.zeros(len(x), "f4"), 1., 0.
        for o in range(okt):
            s = 2 ** o / sk
            q = [(x + ox) * s * sx + 31.7 * fro + 5.1 * o, y * s * sy + 11.3 * fro, z * s * sz + 7.9 * fro]
            f = [np.floor(v).astype(np.int64) for v in q]
            t = [v - g for v, g in zip(q, f)]
            t = [v * v * (3 - 2 * v) for v in t]
            acc = 0
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1):
                        h = ((f[0] + i) * 73856093 ^ (f[1] + j) * 19349663 ^ (f[2] + k) * 83492791) & 0x7fffffff
                        h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff
                        acc = acc + (h % 10007) / 10007 * np.abs(1 - i - t[0]) * np.abs(1 - j - t[1]) * np.abs(1 - k - t[2])
            ut += (amp * acc).astype("f4")
            tot, amp = tot + amp, amp * .55
        return np.clip((ut / tot - .5) * 1.7 + .5, 0, 1)
    def koloni(sk, tat, fro):
        """Runda kolonier av skorplav: styrka 0..1 med mjuk kant, avståndet från mitten 0..1 och ett slumptal per koloni."""
        q = [(x + ox) / sk + 3.1 * fro, y / sk + 7.7 * fro, z / sk + 1.9 * fro]
        b = [np.floor(v).astype(np.int64) for v in q]
        ut, mitt_, sl = np.zeros(len(x), "f4"), np.zeros(len(x), "f4"), np.zeros(len(x), "f4")
        kn = (brus(sk * .30, fro=fro + 20, okt=2) - .5) * .34               # ojämn kant
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    h = ((b[0] + i) * 73856093 ^ (b[1] + j) * 19349663 ^ (b[2] + k) * 83492791 ^ fro * 7919) & 0x7fffffff
                    u = []
                    for _ in range(5):
                        h = ((h ^ (h >> 13)) * 1274126177 + 12345) & 0x7fffffff
                        u.append((h >> 8) % 9973 / 9973)
                    r = .18 + .42 * u[3] ** 1.5
                    d = np.sqrt((b[0] + i + u[0] - q[0]) ** 2 + (b[1] + j + u[1] - q[1]) ** 2 + (b[2] + k + u[2] - q[2]) ** 2) / r + kn
                    v = np.clip((1 - d) / .45, 0, 1) * np.clip((tat - u[4]) / .10, 0, 1)
                    n = v > ut
                    ut, mitt_, sl = np.where(n, v, ut), np.where(n, np.clip(d, 0, 1), mitt_), np.where(n, u[2], sl)
        return ut.astype("f4"), mitt_.astype("f4"), sl.astype("f4")
    arI = lambda *n: np.isin(M, [names.index(k) for k in n if k in names])
    jarn, tra = arI(*JARN), arI(*TRA)
    jord = arI("RabattJord", "GravGrus", "DammBotten", "HackKarna")
    sten = ~jarn & ~tra & ~jord
    ALDER = {"Torgstand": .22, "Torgstand_Tomt": .22, "Torgstand_Rod": .22, "Torgstand_Bla": .22, "Cykelstall": .6, "Cykelstall_Tomt": .6, "Gravsten_01": .42, "Gravsten_02": .72, "Gravsten_03": .45, "Gravsten_04": 1., "Gravsten_05": .85, "Gravsten_06": .6, "Minneslund": .6, "Jarnkors": .85, "Gravstaket": .85, "Vattenpost": .7, "Kannstall": .95, "Parksoffa": .75, "Pollare": .8, "Pollare_Kedja": .8, "Gatlykta_01": .6, "Gatlykta_02": .6, "Blomurna": .6}
    al = np.array([ALDER.get(o, 1.) for o in obj], "f4")[O]
    grav = arI("Grav")
    al = np.where(sten & ~grav, np.maximum(al, .6), al)                     # socklarna är äldre än de putsade stenarna
    if grupp == "Residens":                                                 # torg i bruk: sopat och nött, smuts i fogar och vrår men nästan ingen lav
        al = np.minimum(al, .48)
    stort, mel, fin = brus(.55, fro=1), brus(.14, fro=2, okt=4), brus(.03, fro=3)
    vagg = 1 - sm(.55, .85, np.abs(up))
    ned = np.where(grav | tra, topp[C] - y, topp[C] - y)
    rinn = sm(np.where(grav, .44, .50), np.where(grav, .62, .74), brus(.045, sy=.05, fro=4, okt=2)) * np.exp(-np.maximum(ned, 0) / np.where(grav, .75, .42)) * sm(.0, .03, ned) * vagg
    ljusrinn = sm(.60, .80, brus(.030, sy=.04, fro=5, okt=2)) * np.exp(-np.maximum(ned, 0) / .6) * vagg
    fukt = 1 - sm(.02, .16 + .30 * stort, y + .10 * (mel - .5))
    fukt = np.where(grav, np.maximum(fukt, (1 - sm(.06, .20 + .34 * stort, y + .12 * (mel - .5))) * .9), fukt)
    vra = 1 - AO
    text_ = grav * sm(.10, .30, y / np.maximum(otopp[O], .1)) * (1 - sm(.86, .97, y / np.maximum(otopp[O], .1)))
    if grav.any():                                                          # exakt var bokstäverna står, ur grav_tex.py
        T_ = np.asarray(Image.open(f"{IN}/gravtext.png").convert("L"), "f4") / 255
        vv = Z["V"][har]
        bok = grav * T_[np.clip(((1 - vv[:, 1]) * T_.shape[0]).astype(int), 0, T_.shape[0] - 1), np.clip((vv[:, 0] * T_.shape[1]).astype(int), 0, T_.shape[1] - 1)]
    else:
        bok = np.zeros(len(x), "f4")
    halv = np.zeros(len(obj), "f4")
    np.maximum.at(halv, O[grav], np.abs(x[grav]))
    text_ = text_ * (1 - sm(.84, .96, np.abs(x) / np.maximum(halv[O], .05)))    # sidokanterna får behålla sin lav
    f = np.ones((len(x), 3), "f4")
    mul = lambda w, c: f.__imul__(1 - w[:, None] * (1 - np.array(c, "f4")))
    ru = np.zeros(len(x), "f4")
    lav, mossa = np.zeros(len(x), "f4"), np.zeros(len(x), "f4")
    # sten
    s = sten.astype("f4")
    ton = np.where(grav, .94 + .12 * r1, .66 + .62 * r1)
    f *= (1 - s + s * ton)[:, None] * np.stack([1 + s * .16 * (r2 - .5), np.ones_like(x), 1 - s * .20 * (r2 - .5)], 1)
    mul(s * (.20 + .5 * al) * sm(.30, .75, 1 - stort), (.62, .60, .55))      # stora moln av smuts
    mul(s * al * rinn, (.34, .34, .29))
    mul(s * al * fukt, (.44, .44, .34))
    mul(s * np.clip(vra * 1.25, 0, 1) * .85, (.34, .33, .27))
    f *= (1 + s * al * .30 * ljusrinn * (1 - rinn))[:, None]
    alg = s * al * np.clip(fukt * .8 + sm(.5, .8, brus(.35, fro=6)) * .55 + .3 * np.clip(up, 0, 1), 0, 1)
    mul(alg * .8, (.80, .93, .58))
    ru += s * (30 * al + 20 * fukt)
    tr = np.where(grav, .665 - .16 * al + np.where(al > .95, .095, .17) * text_, .70 - .20 * al * (.35 + r3))
    prick = brus(.075, fro=7, okt=4) * .62 + .38 * brus(.32, fro=8)
    lav = s * sm(tr, tr + .05, prick) * sm(.2, .5, AO) * (1 - .7 * fukt)
    mt = .90 - .27 * al * np.clip(up, 0, 1) - .22 * vra * (up > -.3) - .22 * fukt * al
    mur = np.array([o.startswith("Kyrkogardsmur") for o in obj])[O]
    mt = mt - .16 * mur * np.clip(up, 0, 1) * (y > .9)                        # krönet
    mossa = s * sm(mt, mt + .08, brus(.16, fro=9, okt=4) * .7 + .3 * stort) * (up > -.45)
    mossa = np.where(grav & (al < .5), mossa * .25, mossa)
    polerad = grav & (al < .5)                                              # polerad sten: lav bara i kanten, annars damm och vattenmärken
    lav = np.where(polerad, lav * np.where(np.abs(up) > .3, .75, 0), lav)
    vm = polerad * sm(.52, .72, brus(.05, sy=.045, fro=12, okt=2)) * vagg * np.exp(-np.maximum(ned, 0) / .55)
    damm = polerad * np.clip(.9 * vm + .5 * sm(.35, .8, stort) + .8 * fukt, 0, 1) * .52
    lav = np.maximum(lav, damm)                                             # damm på mörk sten: en tunn hinna av lavlagret
    # gravstenarna: skorplav i små runda kolonier, tätast upptill och på baksidan, aldrig över text
    hojd_ = np.clip(y / np.maximum(otopp[O], .1), 0, 1)
    tat = al * (.22 + .62 * sm(.40, .95, hojd_) + .35 * np.clip(up, 0, 1) + .25 * (N[:, 1] < -.3)) * (.35 + .65 * sm(.30, .55, .5 * stort + .5 * mel))
    tat = np.where(polerad, tat * .45, tat) * (y > .02)
    lavfarg, lavv = np.ones((len(x), 3), "f4"), np.zeros(len(x), "f4")
    for sk, tk, fro in ((.085, 1., 1), (.042, .95, 2), (.021, .8, 3)):
        v, d_, u_ = koloni(sk, tat * tk, fro)
        v = v * grav * (1 - sm(.05, .30, bok))
        farg_ = np.select([u_[:, None] < .50, u_[:, None] < .92], [np.array([[.86, .88, .80]], "f4"), np.array([[.62, .74, .48]], "f4")], np.array([[.98, .60, .20]], "f4")) * (.78 + .30 * d_ + .25 * (fin - .5))[:, None]
        n = v > lavv
        lavfarg, lavv = np.where(n[:, None], farg_, lavfarg), np.maximum(lavv, v)
    lav = np.where(grav, np.maximum(damm, lavv), lav)
    ru += polerad * (50 * sm(.35, .8, stort) + 60 * vm + 40 * fukt)
    text = grav                                        # texten ska gå att läsa på nära håll
    mitt = text * sm(.10, .30, y / np.maximum(otopp[O], .1)) * (1 - sm(.86, .97, y / np.maximum(otopp[O], .1)))
    mossa = mossa * (mitt < .5)                                              # laven glesas ut med tröskeln ovan: halv styrka syns inte i spelet
    eld = np.array([o == "Eldstad" for o in obj])[O] & sten                  # stenringen: ingen mossa mot elden, sot där i stället
    rad_ = np.hypot(x, z)
    inat = -(N[:, 0] * x + N[:, 1] * z) / np.maximum(rad_, .05)              # vänd mot elden
    sot = eld * np.clip(sm(-.25, .35, inat) + sm(.60, .48, rad_), 0, 1) * (rad_ < .80)
    mossa, lav = mossa * (1 - sm(.05, .30, sot)), lav * (1 - sm(.05, .30, sot))
    mul(sot * np.clip(.62 + .55 * (mel - .5) + .25 * (1 - sm(.02, .16, y)), 0, 1), (.13, .125, .12))
    if grupp == "Residens":
        bet = arI("ResBetong")
        lav, mossa = lav * np.where(sten, .30, 1) * ~bet, mossa * np.where(sten, .35 - .15 * np.clip(up, 0, 1), 1)
        mul(s * .30 * np.clip(up, 0, 1) * sm(.45, .75, brus(.09, fro=41, okt=4)), (.66, .64, .58))      # spill och skospår där folk sitter och går
        f *= (1 + s * .22 * np.clip(1 - np.abs(up), 0, 1) * sm(.02, .0, topp[C] - y - .012))[:, None]      # nötta, ljusare kanter
        mul(bet * .55 * sm(.58, .72, brus(.02, sy=.35, fro=42, okt=2)) * vagg, (.62, .60, .54))      # rinnmärken på betongens sidor
        f *= (1 - .55 * bet * sm(.80, .84, brus(.018, fro=43, okt=1)) * vagg)[:, None]      # gjutblåsor
    # järn: matt, damm i vrårna, en antydan rost där delar möts och nertill
    j = jarn.astype("f4")
    mul(j * .75 * sm(.30, .75, 1 - stort), (.58, .57, .52))
    mul(j * al * np.clip(.9 * vra + .7 * rinn + .8 * (1 - sm(0, .10, y - bott[C])) * mel, 0, 1), (.42, .38, .30))
    f *= (1 + j * .9 * al * (sm(.45, .85, mel) * .5 + .7 * np.clip(up, 0, 1)))[:, None] * np.stack([1 + j * .05, np.ones_like(x), 1 - j * .10], 1)
    ru += j * 45
    kann_ = arI("KannGron", "KannVit").astype("f4")
    kn_ = np.clip(np.round((x + .68) / .34), 0, 4).astype(int)              # varje kanna sin nyans
    f *= (1 - kann_[:, None]) + kann_[:, None] * np.array([[.80, .84, .86], [1.15, 1.02, 1.05], [1, 1, 1], [.92, 1.05, .80], [1.05, 1., .92]], "f4")[kn_]
    f *= (1 + kann_ * .7 * sm(.70, .80, brus(.035, sx=.25, sy=3., sz=.25, fro=30, okt=2)))[:, None]      # repor
    kann, tak = arI("KannGron", "KannVit", "KannGronJarn").astype("f4"), arI("PavTak").astype("f4")
    f *= (1 + kann * .45 * sm(.35, .7, stort) * np.clip(.4 + up, 0, 1))[:, None]          # solblekt ovantill
    mul(kann * .8 * sm(.45, .75, mel), (.62, .60, .48))
    mul(kann * .9 * (1 - sm(.01, .16, y - bott[C] + .08 * (mel - .5))), (.52, .42, .30))   # jordstänk nertill
    mul(tak * sm(.70, .78, brus(.035, sx=.35, fro=31, okt=2)) * (.3 + .7 * stort), (.50, .36, .22))      # barr
    mul(tak * .85 * sm(.42, .72, .5 * mel + .5 * stort), (.55, .55, .44))
    urna = (arI("FontJarn", "FontJarnKant") & (grupp == "Park")).astype("f4")
    mul(urna * .85 * sm(.42, .66, brus(.055, sy=.10, fro=32, okt=2)) * vagg, (.50, .50, .42))      # vatten och jord som runnit över kanten
    mul(urna * .8 * np.clip(vra * 1.3 + 1 - sm(.0, .30, y + .15 * (mel - .5)), 0, 1), (.46, .50, .34))
    matt = arI("KannGron", "KannVit", "PavTak", "TorgZink", "CykelGron", "CykelBla", "CykelRod")
    rost = np.clip(vra * 1.1 + .55 * (1 - sm(.02, .22, y)) + .25 * rinn, 0, 1) * .6 + .55 * brus(.05, fro=10, okt=3)
    rost = rost - .055 * (arI("TorgZink") & (al < .7))                       # cykelstället: rost bara i skarvar och nertill
    lav = np.where(jarn, sm(np.where(matt, .74, .67), np.where(matt, .82, .79), rost) * ~arI("KannGron", "KannVit", "KlockVit"), lav)
    mossa = np.where(arI("PavTak"), sm(np.where(al < 1, .54, .62), np.where(al < 1, .68, .8), mel * .6 + stort * .4) * np.clip(up * 1.3, 0, 1), mossa)
    # trä: gråare och mörkare nertill, grönt i skugga
    t = tra.astype("f4")
    f *= (1 + t * (.36 * (r1 - .5)))[:, None]
    mul(t * al * np.clip(vra + .8 * fukt + .5 * rinn, 0, 1), (.45, .44, .36))
    mul(t * al * sm(.45, .8, brus(.4, fro=11)) * .7, (.74, .84, .58))
    ru += t * 25
    malat = arI("PavVit", "ResVit", "PavGron", "BroRacke", "SoffaTra")
    racke = arI("BroRacke")
    mul(racke * .75 * sm(.40, .70, brus(.22, fro=33, okt=4)), (.62, .72, .74))      # solblekt och smutsig rödfärg i fläckar
    golv, benk = arI("PavGolv", "BroTra"), arI("SoffaTra")
    flag = brus(.075, fro=14, okt=4) * .65 + .35 * brus(.5, fro=15)
    kant = np.clip(.45 * np.clip(up, 0, 1) + .35 * (1 - sm(.05, .4, y - bott[C])) + .25 * vra, 0, 1)
    lav = np.where(malat, sm(.74 - .18 * kant + .07 * benk - .045 * racke, .765 - .18 * kant + .07 * benk - .045 * racke, flag), lav)
    f *= (1 + malat * (.22 * (stort - .5) + .25 * (sm(.3, .8, mel) - .5)))[:, None]
    mul(malat * (.25 + .6 * sm(.35, .75, 1 - stort)), (.72, .70, .60))
    mul(malat * .8 * (1 - sm(.0, .45, y - bott[C])) * (.4 + .6 * mel), (.55, .55, .45))   # smutsigare nertill
    vit = arI("ResVit").astype("f4")                                          # kioskerna: underhållna men gulnade, damm och regnränder, bara lite flagad färg
    lav = np.where(vit > 0, sm(.80 - .12 * kant, .825 - .12 * kant, flag), lav)
    f = f * (1 - vit[:, None]) + vit[:, None] * np.sqrt(np.clip(f, 0, 2)) * np.array([1.03, 1., .93], "f4")
    mul(vit * .45 * rinn, (.60, .57, .48))
    f = np.where((tra & (up < -.6))[:, None], f ** .55, f)                   # undersidor och innertak: torrt, bara lite gulnat
    gang = golv * np.clip(up, 0, 1) * np.exp(-(np.minimum(np.abs(x), np.abs(z)) / .7) ** 2)      # där folk går: ljusare och blankare
    f *= (1 + .35 * gang * mel)[:, None]
    ru -= 30 * gang
    mossa = np.where(tra, sm(.72, .82, .5 * stort + .5 * mel + .30 * fukt + .12 * vra) * .7 * al * (1 - gang) * ~arI("ResVit"), mossa)
    # jord och grus
    g = jord.astype("f4")
    f *= (1 - g + g * (.45 + .55 * mel + .42 * stort))[:, None]
    mul(g * sm(.70, .78, brus(.06, fro=13, okt=2)) * .55, (.50, .36, .20))    # löv och barr i gruset
    mt = np.where(arI("RabattJord") & (GRUPP[grupp][1][0][:4] == "Kyrk"), .46, .68)          # murens fogar är mossiga
    mossa = np.where(jord, sm(mt, mt + .12, .6 * stort + .4 * mel + .22 * vra) * .8, mossa)
    w = np.clip(.75 * lav + .60 * mossa, 0, 1)[:, None]                     # kartan ligger även över lav, mossa och rost: släpp fram dem
    f = f * (1 - w) + (.95 + .2 * (mel[:, None] - .5)) * w
    f = f * (1 - lavv[:, None]) + lavfarg * lavv[:, None]
    if os.environ.get("RENT"):
        f[:], ru[:], lav[:], mossa[:] = 1, 0, 0, 0
    MCR, MA = np.full((S, S, 4), 128., "f4"), np.zeros((S, S, 4), "f4")
    MCR[..., 3], MA[..., 3] = 127, 255
    gain = np.array([LJUS(n) for n in names], "f4")[M][:, None]
    MCR[har, :3], MCR[har, 3] = 128 * np.clip(f / gain, .004, 1) ** (1 / 2.2), np.clip(127 + ru, 20, 235)
    MA[har, 0], MA[har, 1] = 255 * np.clip(lav, 0, 1), 255 * np.clip(mossa, 0, 1)
    fyllt = har.copy()
    for _ in range(12):                                                     # kanter: dra ut färgen så att småbilderna inte blöder
        su, nn = np.zeros((S, S, 8), "f4"), np.zeros((S, S), "f4")
        allt = np.dstack([MCR, MA]) * fyllt[..., None]
        for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            su += np.roll(allt, d, a)
            nn += np.roll(fyllt, d, a)
        nya = ~fyllt & (nn > 0)
        v = su[nya] / nn[nya][:, None]
        MCR[nya], MA[nya] = v[:, :4], v[:, 4:]
        fyllt |= nya
    k = int(GOMT * S)
    MCR[:k, :k], MA[:k, :k] = (58, 56, 46, 165), (0, 60, 0, 255)            # det som tittar fram ur marken i en slänt är jordigt
    b8 = lambda a: np.clip(a, 0, 255).round().astype("u1")[::-1]
    for n, a in (("MCR", MCR), ("MASK", MA)):
        Image.fromarray(b8(a), "RGBA").save(f"{IN}/Data/SO_Miljo_{grupp}_{n}.tif", compression=None)
    print(f"MÅLAT {grupp}: lav {lav[sten].mean() if sten.any() else 0:.0%}, mossa {mossa[sten].mean() if sten.any() else 0:.0%}, rost {lav[jarn].mean() if jarn.any() else 0:.0%}, färg {f.mean(0).round(2)}")


if __name__ == "__main__":
    if "--" in sys.argv:
        fall_ut(*sys.argv[sys.argv.index("--") + 1:])
    else:
        mala(*sys.argv[1:])
