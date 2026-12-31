r"""Sätter ihop enheterna (bakade, enheter.npz) med varorna till Systembolagets modeller och skriver FBX, eller renderar en förhandsbild.
    blender.exe -b --factory-startup --python tools\bolag\bygg.py -- <mapp> fbx <utmapp>
    blender.exe -b --factory-startup --python tools\bolag\bygg.py -- <mapp> bild <utmapp> [vy,vy] [lod]
Namn, mått och riktning som förut: vrid_scen (tools\riktning) vrider Flak och Kassa vid exporten precis som för de gamla modellerna."""
import json, math, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "riktning")]
import bmesh, bpy, numpy as np
ARG = sys.argv[sys.argv.index("--") + 1:]
IN, VAD, UT = Path(ARG[0]).resolve(), ARG[1], Path(ARG[2]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
from enheter import VAGG, GOND, ROND, BROS  # noqa: E402
from gods import Gods, V  # noqa: E402
t0, FEL = time.time(), []
D = np.load(IN / "enheter.npz")
B0 = np.concatenate([[0], np.cumsum(D["S"].astype(np.int64))])
P_, U_, N_ = D["P"].astype(float), D["U"], D["N"].astype(float)
G = {"metal": "metal_CE9253778DD8FBDE", "wood": "wood_EA270CE454C419FD"}


# ---------------------------------------------------------------- enheter per LOD
def forenkla(val, andel):
    ut = []
    for mat in ("InredA", "InredB"):
        idx = [i for i in val if D["M"][i] == mat]
        if not idx:
            continue
        bm = bmesh.new()
        lag = bm.loops.layers.uv.new("UVMap")
        for i in idx:
            a, b = B0[i], B0[i + 1]
            f = bm.faces.new([bm.verts.new(p) for p in P_[a:b].tolist()])
            for l, q in zip(f.loops, U_[a:b].tolist()):
                l[lag].uv = q
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        me = bpy.data.meshes.new("x")
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("x", me)
        bpy.context.scene.collection.objects.link(o)
        q = o.modifiers.new("d", "DECIMATE")
        q.ratio, q.use_collapse_triangulate = andel, True
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
        uv, nor = me.uv_layers[0].data, me.corner_normals
        for p in me.polygons:
            if p.area > 1e-9:
                ut.append((np.array([me.vertices[v].co for v in p.vertices], float), np.array([nor[j].vector for j in p.loop_indices], float), [tuple(uv[j].uv) for j in p.loop_indices], mat))
        bpy.data.objects.remove(o)
    return ut


ENH = {}


def enhet(n):
    if n not in ENH:
        val = np.nonzero(D["E"] == n)[0]
        yt = lambda v: [(P_[B0[i]:B0[i + 1]], N_[B0[i]:B0[i + 1]], [tuple(q) for q in U_[B0[i]:B0[i + 1]]], str(D["M"][i])) for i in v]
        l1 = [i for i in val if D["L"][i] >= 1]
        g = [i for i in l1 if D["M"][i] in ("Varor", "Ljus")]
        ENH[n] = (yt(val), forenkla(l1, .45) + yt(g), forenkla(l1, .16) + yt(g))
    return ENH[n]


class Modell:
    def __init__(s, namn, fro, rz=0):
        s.namn, s.rz, s.g, s.f, s.kol = namn, rz, Gods(fro), ([], [], []), []

    def satt(s, n, x=0, y=0, z=0, rz=0, spegla=False, skala=1):
        a = math.radians(rz)
        A = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.diag([-1 if spegla else 1, 1, 1])
        for l in range(3):
            for P, N, uv, mat in enhet(n)[l]:
                P, N = P * skala @ A.T + (x, y, z), N @ A.T
                if spegla:                                   # vänd varvet, och låt tryck stå rättvänt
                    P, N, uv = P[::-1], N[::-1], uv[::-1]
                    if mat in ("Varor", "Ljus"):
                        m = min(q[0] for q in uv) + max(q[0] for q in uv)
                        uv = [(m - q[0], q[1]) for q in uv]
                s.f[l].append((P, N, uv, mat))

    def box(s, x0, x1, y0, y1, z0, z1, m="metal"):
        s.kol.append((min(x0, x1), max(x0, x1), y0, y1, z0, z1, m))

    def klar(s):
        a = math.radians(s.rz)
        A = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        s.f = tuple([(np.asarray(P) @ A.T, np.asarray(N) @ A.T, uv, m) for P, N, uv, m in s.f[l] + s.g.ut[l]] for l in range(3))
        L = []
        for x0, x1, y0, y1, z0, z1, m in s.kol:
            q = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]) @ A.T
            L.append((*q.min(0), *q.max(0), m))
        s.kol = L
        return s


# ---------------------------------------------------------------- modellerna
def vagg(namn, fro, rubrik, planer, **kw):
    m = Modell("SO_Bolag_Vagghylla_" + namn, fro, 180)
    m.satt("vagg")
    g = m.g
    for (z, dj), p in zip(VAGG, planer):
        ids, k = (p, {}) if isinstance(p, list) else p
        if k.get("kartong"):                                 # nedersta planet: uppskurna kartonger direkt på hyllan
            for i, n in enumerate(ids):
                x = -.42 + i * .42
                kart = k["kartong"][i]
                g.tray(kart, x, -dj + .150, z, .398, .264, .115, g.R.uniform(-1.5, 1.5))
                w = V[n]["m"][0]
                nx, ny = int(.386 / (w + .003)), int(.252 / (w + .003))
                for a in range(nx):
                    for b in range(ny):
                        if g.R.random() < (.30 if b == 0 else .06):
                            continue
                        g.flaska(n, x + (a - (nx - 1) / 2) * .384 / nx, -dj + .150 + (b - (ny - 1) / 2) * .250 / ny, z + .004, g.R.uniform(-25, 25), bak=b > 0)
                g.etikett("e_" + n, x, dj, z)
            continue
        g.rad(ids, z, dj, .014, **{"rader": 3 if z < .3 else 2, **k})
    sk = "h_" + rubrik
    w, h = V[sk]["m"]
    for l in range(3):
        g.lagg(l, [g.ruta(l, sk, [(-w / 2, -.3385, 2.0315 - h / 2), (w / 2, -.3385, 2.0315 - h / 2), (w / 2, -.3385, 2.0315 + h / 2), (-w / 2, -.3385, 2.0315 + h / 2)])], 0, 0, 0)
    m.box(-.64, .64, -.46, 0, 0, 2.10)
    return m.klar()


def gondol(namn, fro, sidor):
    m = Modell("SO_Bolag_Gondol_" + namn, fro, 0)
    m.satt("gondol")
    for v, pl in ((0, sidor[0]), (180, sidor[1])):
        a = math.radians(v)
        m.g.M = np.array([[math.cos(a), -math.sin(a), 0, 0], [math.sin(a), math.cos(a), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
        for (z, dj), p in zip(GOND, pl):
            ids, k = (p, {}) if isinstance(p, list) else p
            m.g.rad(ids, z, dj, .012, **{"hel": True, "rader": 2, **k})
    m.box(-.64, .64, -.42, .42, 0, 1.43)
    return m.klar()


def rond():
    m = Modell("SO_Bolag_Ronddisk", 77, 0)
    m.satt("rond")
    g = m.g
    for (z, _), r, inre, ids in zip(ROND, (.690, .455, .235), (.590, .355, .140), (["r_masse", "r_alma", "r_kaap", "v_tui", "r_cerro", "r_wattle"], ["r_bell", "v_luna", "r_vern", "v_kaap"], ["b_arany", "ro_mas"])):
        n = int(2 * math.pi * r / .098)
        for k in range(n):
            a = 2 * math.pi * k / n
            i = ids[k * len(ids) // n]
            if g.R.random() > .07:
                g.flaska(i, r * math.sin(a), -r * math.cos(a), z, math.degrees(a) + g.R.uniform(-8, 8))
        n = int(2 * math.pi * inre / .110)
        for k in range(n):
            a = 2 * math.pi * k / n
            if g.R.random() > .15 and z < .8:
                g.flaska(ids[k * len(ids) // n], inre * math.sin(a), -inre * math.cos(a), z, math.degrees(a), bak=True)
    m.box(-.62, .62, -.62, .62, 0, .80, "wood"); m.box(-.78, .78, -.35, .35, 0, .42, "wood"); m.box(-.35, .35, -.78, .78, 0, .42, "wood")
    return m.klar()


def flak():
    m = Modell("SO_Bolag_Flak", 5, 0)
    m.satt("flak")
    g, H = m.g, V["w_nord"]["m"][1]
    for lag in range(4):
        for i in range(2):
            for j in range(4):
                z = .1445 + lag * (H + .0008)
                x, y, v = (i - .5) * .4000, (j - 1.5) * .2900 - .010, g.R.uniform(-.5, .5)
                if lag < 3:
                    n = "w_nord" if (i + j) % 5 or lag < 2 else "w_kron"
                    g.lada(n, x + g.R.uniform(-.001, .001), y, z, .394, .280, H, v, "w_tom")
                elif j > 1 or (i, j) == (1, 1):              # översta lagret: uppskurna flak, de närmast kunden är redan slut
                    g.tray("w_nord", x, y, z, .394, .280, .075, v)
                    for a in range(6):
                        for b in range(4):
                            if g.R.random() < (.55 if j == 1 else .25 if b == 0 else .05):
                                continue
                            g.flaska("c_nord", x + (a - 2.5) * .0640, y + (b - 1.5) * .0670, z + .004, g.R.uniform(-40, 40), bak=b > 0)
    m.box(-.41, .41, -.61, .61, 0, 1.10, "wood")
    return m.klar()


def bros():
    m = Modell("SO_Bolag_Broschyrstall", 9, 180)
    m.satt("bros")
    g = m.g
    B = ["fisk", "rott", "ol", "sommar", "ost", "jul", "guide", "fest"]
    for r, z in enumerate(BROS):
        for k in range(4):
            n = "t_" + B[(k + r * 3) % 8]
            w, h = V[n]["m"]
            x, tj = (k - 1.5) * .1805, g.R.choice((.006, .012, .018, .024))
            if (r, k) == (1, 2):
                continue                                     # slut
            a = math.radians(13)
            for l in range(3):
                for q in range(1 if l else 3):               # några blad har glidit isär
                    dy, dx, sn = q * tj / 3, g.R.uniform(-.004, .004), g.R.uniform(-.012, .012)
                    Q = []
                    for px, pz, d in ((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)):
                        px, pz = px * math.cos(sn) - pz * math.sin(sn) + dx, pz + px * math.sin(sn) + .002
                        Q.append((x + px, -.112 + dy + pz * math.sin(a) * .36, z + pz))
                    g.lagg(l, [g.ruta(l, n, Q)], 0, 0, 0)
            # traven bakom, så att det inte är ett ensamt blad
            g.lada("t_guide", x, -.100 + tj / 2, z, w * .985, tj, .120, 0, lods=(0, 1), fram=(.02, .98, .05, .60))
    m.box(-.40, .40, -.14, 0, 0, 1.78)
    return m.klar()


def kassa(namn, s):
    m = Modell("SO_Bolag_Kassa_" + namn, 21 + s, 0)
    m.satt("disk", spegla=s < 0)
    m.satt("kassa", s * -.232, .620, .8682, 0, skala=.98)
    m.satt("display", s * -.095, .985, .8682, s * 90)
    m.satt("terminal", s * .325, -.385, .8065 + .058, s * 90, skala=.92)
    m.satt("terminalstolpe", s * .325, -.385, .8062)
    m.satt("nasta", s * .183, .470, .8485)
    m.satt("leg", s * .235, 1.289, .8625, 180)
    g = m.g
    for n, x, y, v in (("r_vern", .11, .245, 20), ("r_vern", .20, .215, -12), ("v_rhein", .28, .26, 35), ("x_wattle", .20, .355, 4), ("s_oster", .10, .80, -20), ("b_arany", .23, .86, 15), ("r_masse", .31, .78, 50), ("l_port", .16, -.75, 100), ("r_roch", .25, -.86, 60)):
        z = .8485 if y > 0 else .8065
        if n[0] == "x":
            g.lada(n, s * x, y, z, .178, .100, .285, 180 + v)
        else:
            g.flaska(n, s * x, y, z, v + (180 if y > 0 else 90 * s))
    for a in range(2):
        for b in range(3):
            g.flaska("c_nord", s * .13 + (a - .5) * .067, .640 + (b - 1) * .067, .8485, g.R.uniform(-60, 60), bak=False)
    g.flaska("f_vatten", s * -.345, .385, .8683, 160)
    for x0, x1, y0, y1 in ((-.05, .42, -1.32, 1.32), (-.42, -.05, .30, 1.32), (-.42, -.05, -1.32, -.55)):
        m.box(s * x0, s * x1, y0, y1, 0, .87)
    return m.klar()


ROTT = ["r_bell", "r_vern", "r_cerro", "r_wattle", "r_alma", "r_roch", "r_kaap", "r_masse"]
VITT = ["v_rhein", "v_cerro", "v_tui", "v_roch", "v_blau", "v_kaap", "v_als", "v_luna"]
OLF = ["o_nord", "o_berg", "o_kopp", "o_varg", "o_klost", "o_hoorn", "o_abb", "o_fett"]
CAN = ["c_nord", "c_stark", "c_varg", "c_smed", "c_berg", "c_hoorn", "c_kron", "c_svart"]
v_ = lambda L, k: L[k:] + L[:k]
ALLA = {
    "Vagghylla_Rott": lambda: vagg("Rott", 1, "rott", [(["r_vern", "r_bell", "r_cerro"], {"kartong": ["w_vern", "w_bell", "w_tom"]}), (["x_cerro", "x_wattle", "x_masse"], {"rader": 2}), v_(ROTT, 5), v_(ROTT, 2), ROTT]),
    "Vagghylla_Vitt": lambda: vagg("Vitt", 2, "vitt", [(["v_cerro", "v_kaap", "v_luna"], {"kartong": ["w_tom", "w_bell", "w_tom"]}), (["x_chard", "x_rhein", "x_mas"], {"rader": 2}), v_(VITT, 5), v_(VITT, 2), VITT]),
    "Vagghylla_Bubbel": lambda: vagg("Bubbel", 3, "bubbel", [["ro_mas", "ro_kaap", "s_glogg", "ro_mas"], ["b_serena", "b_adler", "b_belle"], ["b_arany", "b_serena", "b_adler", "b_belle"], ["ro_kaap", "ro_mas", "s_glogg", "ro_kaap"], ["b_duval", "b_arany", "b_belle", "b_duval"]]),
    "Vagghylla_Sprit": lambda: vagg("Sprit", 4, "sprit", [["s_rim", "s_torran", "s_oster", "s_port", "s_rim"], ["s_norr", "s_oster", "l_svart", "l_punsch", "s_glogg"], (["p_vodka", "p_whisky", "l_port", "l_cream", "l_orange"], {}), ["s_gin", "s_port", "s_marsac", "s_torran", "s_norr"], ["s_ard", "s_marsac", "s_torran", "l_port", "s_ard"]]),
    "Vagghylla_Ol": lambda: vagg("Ol", 5, "ol", [(["c_nord", "c_kron", "c_smed", "c_stark", "c_berg"], {"hog": 2}), (["c_hoorn", "c_varg", "c_svart", "c_appel", "c_paron"], {"hog": 2}), (v_(OLF, 3), {}), (["o_brau", "ci_paron", "ci_hallon", "o_nord", "o_klost"], {}), OLF]),
    "Vagghylla_Alkoholfritt": lambda: vagg("Alkoholfritt", 6, "fritt", [(["f_vatten", "f_ol", "k_fri"], {"rader": 3}), ["f_ol", "f_vatten", "f_ol"], (["k_fri", "f_ol", "f_vatten"], {}), ["f_flader", "f_must", "f_vinbar"], ["f_vitt", "f_rott", "f_must", "f_flader"]]),
    "Gondol_Vin": lambda: gondol("Vin", 7, [[(["x_wattle", "x_cerro", "x_mas"], {}), v_(ROTT, 1), v_(ROTT, 4), ["r_masse", "ro_mas", "v_kaap", "r_alma", "v_tui"]], [(["x_chard", "x_masse", "x_rhein"], {}), v_(VITT, 3), v_(VITT, 6), ["v_cerro", "r_cerro", "v_luna", "ro_kaap", "r_kaap"]]]),
    "Gondol_Ol": lambda: gondol("Ol", 8, [[(["c_nord", "c_kron", "c_stark"], {"hog": 2}), (v_(CAN, 3), {}), v_(OLF, 2), ["o_brau", "ci_paron", "ci_hallon", "o_abb"]], [(["c_berg", "c_smed", "c_hoorn"], {"hog": 2}), (["k_nord", "k_kron", "k_smed", "k_nord"], {"hog": 2}), v_(OLF, 6), ["o_klost", "o_kopp", "o_varg", "o_hoorn", "o_fett"]]]),
    "Ronddisk": rond, "Flak": flak, "Broschyrstall": bros, "Kassa_H": lambda: kassa("H", 1), "Kassa_V": lambda: kassa("V", -1),
}
GAMMAL = json.loads((HERE.parent / "sexhus/modell.json").read_text(encoding="utf-8"))["props"]
MNAMN = {"InredA": "SO_Bolag_InredA", "InredB": "SO_Bolag_InredB", "Varor": "SO_Bolag_Varor", "Ljus": "SO_Bolag_VarorLjus"}


def natet(namn, F):
    idx, P, Fc, k = {}, [], [], 0
    for p, *_ in F:
        r = []
        for q in p:
            h = tuple(round(float(x), 5) for x in q)
            if h not in idx:
                idx[h] = len(P); P.append(h)
            r.append(idx[h])
        Fc.append(r)
    ok = [i for i, r in enumerate(Fc) if len(set(r)) == len(r)]
    # trianglar av ytor där två hörn sammanfaller (flaskbottnar och liknande)
    rest = [(i, [j for j, q in enumerate(Fc[i]) if q not in Fc[i][:j]]) for i in range(len(Fc)) if i not in set(ok)]
    val = [(i, list(range(len(Fc[i])))) for i in ok] + [(i, j) for i, j in rest if len(j) > 2]
    me = bpy.data.meshes.new(namn)
    me.from_pydata(P, [], [[Fc[i][j] for j in js] for i, js in val])
    if len(me.polygons) != len(val):
        FEL.append((namn, "ytor försvann"))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([F[i][2][j] for i, js in val for j in js], np.float32).ravel())
    mats = sorted({f[3] for f in F})
    for m in mats:
        me.materials.append(bpy.data.materials.get(MNAMN[m]) or bpy.data.materials.new(MNAMN[m]))
    me.polygons.foreach_set("material_index", [mats.index(F[i][3]) for i, _ in val])
    me.shade_smooth()
    me.normals_split_custom_set([tuple(F[i][1][j]) for i, js in val for j in js])
    o = bpy.data.objects.new(namn, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def kolla(m):
    q = np.concatenate([np.asarray(f[0]) for f in m.f[0]])
    lo, hi = q.min(0), q.max(0)
    g = GAMMAL[m.namn]
    g = [g[0], g[2], g[1], g[3], g[5], g[4]]
    ut = max(max(g[i] - lo[i], hi[i] - g[i + 3]) for i in range(3))
    vikt = [sum(len(f[0]) - 2 for f in m.f[l]) for l in range(3)]
    fel = 0
    for P, N, *_ in m.f[0]:                                   # ytor vars normal pekar åt fel håll
        P, N = np.asarray(P), np.asarray(N)
        c = np.cross(P[1] - P[0], P[-1] - P[0]) + (np.cross(P[2] - P[0], P[-1] - P[0]) if len(P) > 3 else 0)
        fel += np.dot(c, N.sum(0)) < -1e-12
    print(f"{m.namn:34} LOD {vikt} mått {lo.round(3)} {hi.round(3)} utanför gamla {ut * 1000:.0f} mm, vända ytor {fel}")
    if ut > .0021:
        FEL.append((m.namn, "större än förut", round(ut, 3)))
    if fel:
        FEL.append((m.namn, "vända", fel))


if VAD == "fbx":
    import riktning
    UT.mkdir(parents=True, exist_ok=True)
    INFO = {}
    if (UT / "matt.json").exists():
        INFO = json.loads((UT / "matt.json").read_text())
    for k, f in ALLA.items():
        if len(ARG) > 3 and k not in ARG[3].split(","):
            continue
        m = f()
        kolla(m)
        obs = [natet(f"{m.namn}_LOD{l}", m.f[l]) for l in range(3)]
        P, Fc, Mi, mats = [], [], [], []
        for x0, y0, z0, x1, y1, z1, mt in m.kol:
            n = len(P)
            P += [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
            Fc += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
            if mt not in mats:
                mats.append(mt)
            Mi += [mats.index(mt)] * 6
        me = bpy.data.meshes.new("UTM_" + m.namn)
        me.from_pydata(P, [], Fc)
        me.uv_layers.new(name="UVMap")
        for mt in mats:
            me.materials.append(bpy.data.materials.get(G[mt]) or bpy.data.materials.new(G[mt]))
        me.polygons.foreach_set("material_index", Mi)
        u = bpy.data.objects.new("UTM_" + m.namn, me)
        u["usage"] = "BuildingFireView"
        bpy.context.scene.collection.objects.link(u)
        for o in bpy.context.scene.objects:
            o.select_set(o in obs + [u])
        fil = str(UT / f"{m.namn}.fbx")
        riktning.vrid_scen(fil)
        q = np.array([v.co for v in obs[0].data.vertices])
        INFO[m.namn] = {"lo": q.min(0).round(4).tolist(), "hi": q.max(0).round(4).tolist(), "tri": [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs]}
        bpy.ops.export_scene.fbx(filepath=fil, use_selection=True, object_types={"MESH", "EMPTY"}, use_custom_props=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        for o in obs + [u]:
            bpy.data.objects.remove(o)
    (UT / "matt.json").write_text(json.dumps(INFO, indent=1))
    print("FEL", FEL, "FBX KLART", f"{time.time() - t0:.0f}s")
else:
    import forhand
    forhand.kor(ALLA, natet, kolla, IN, UT, ARG[3].split(",") if len(ARG) > 3 and ARG[3] != "-" else None, int(ARG[4]) if len(ARG) > 4 else 0)
    print("FEL", FEL, "BILD KLAR", f"{time.time() - t0:.0f}s")
