r"""De sex husen, deras ruiner och alla egna inredningsobjekt (LOD, kollision, portaler) som FBX.

    blender.exe -b --factory-startup --python tools\sexhus\modell.py -- <ut-mapp> <hus|delar|allt> [--render <mapp>]
Mått, öppningar och plan kommer ur data.py, grafikrutorna ur grafik.json (grafik.py)."""
import json, math, os, random, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bas, data as D  # noqa: E401,E402
from bas import Geo, mesh, coplanar, export  # noqa: E402
argv = sys.argv[sys.argv.index("--") + 1:]
bas.OUT, VAD = argv[0], argv[1]
REG = json.load(open(os.path.join(HERE, "grafik.json"), encoding="utf-8"))
F0, T, TP, BURY = D.F0, D.T, D.TP, D.BURY
P = "SO_Hus6_"
GMAT = {"concrete": "concrete_1A05231C3FD1627A", "metal": "metal_CE9253778DD8FBDE", "wood": "wood_EA270CE454C419FD", "brick": "brick_B393F062AAE9EB74", "tiles": "tiles_0C63AA54AFA9CC2C"}
PRT = {"window": "PRT_130x142_A_EM_32EEDB65CD635FAA", "door_ext": "PRT_DOOR_EXT_A_EM_85F26F5A188BEBB9", "door_int": "PRT_DOOR_INT_A_8E55D99EDC035CEA"}
BAL = {"Bolag": "Gron", "Alko": "Rod", "SE": "PolisBla", "NO": "PolisSvart", "DK": "PolisMarin", "FI": "PlatBla"}
STAL, MORK, VIT, TRA, BET = P + "Stal", P + "Mork", P + "Vit", P + "INT_Tra", P + "Betong"
HYL, DYNA, PLAST, MSKAP, FLA = P + "INT_Hylla", P + "INT_Dyna", P + "INT_Plast", P + "INT_Skap", "SO_Skylt_Flaskor"
ISTAL, IMORK = P + "INT_Stal", P + "INT_Mork"
os.makedirs(bas.OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
ALL, INFO, FEL = {}, {"props": {}, "hus": {}}, []


def gm(m):
    k = m.replace(P, "")
    for s, g in (("Tegel", "brick"), ("Tak", "metal"), ("Panel", "wood"), ("panel", "wood"), ("Tra", "wood"), ("Golv", "tiles"), ("Kakel", "tiles"), ("Stal", "metal"), ("Mork", "metal"), ("Hylla", "metal"),
                 ("Skap", "metal"), ("Plat", "metal"), ("Polis", "metal"), ("Gron", "metal"), ("Rod", "metal"), ("Skylt", "metal"), ("Vit", "wood"), ("Plast", "wood"), ("Dyna", "wood")):
        if s in k:
            return GMAT[g]
    return GMAT["concrete"]


def wall(g, axis, c, th, u0, u1, v0, v1, wo, mats):
    holes = [(o["u"] - o["w"] / 2, o["u"] + o["w"] / 2, o["y"] - (0 if o["kind"] == "window" else .01), o["y"] + o["h"]) for o in wo]
    cuts = sorted({u0, u1, *[q for h in holes for q in h[:2] if u0 < q < u1]})
    for a, b in zip(cuts, cuts[1:]):
        cur = v0
        for h0, h1 in sorted((h[2], h[3]) for h in holes if h[0] <= (a + b) / 2 <= h[1]) + [(v1, v1)]:
            h0, h1 = min(max(h0, v0), v1), min(max(h1, v0), v1)
            if h0 > cur:
                g.box((a, cur, c - th / 2), (b, h0, c + th / 2), mats) if axis == "x" else g.box((c - th / 2, cur, a), (c + th / 2, h0, b), mats)
            cur = max(cur, h1)


def ext(ut, m, inne=P + "INT_Vagg"):
    r = [m] * 6
    r[{"left": 3, "right": 2, "front": 5, "back": 4}[ut]] = inne
    return r


def tilt(g, c, s, yaw, pitch, roll, mats):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    pts = []
    for y in (-1, 1):
        for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b, d = x * s[0] / 2, y * s[1] / 2, z * s[2] / 2
            a, b = a * cr - b * sr, a * sr + b * cr
            b, d = b * cp - d * sp, b * sp + d * cp
            a, d = a * cy + d * sy, -a * sy + d * cy
            pts.append((c[0] + a, c[1] + b, c[2] + d))
    g.solid(pts, mats)


def klart(namn, obs, extra, tag):
    for o in obs:
        h = coplanar(o)
        if h:
            FEL.append((o.name, len(h), h[:4]))
        print("COPLANAR", o.name, len(h), h[:4], "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
    export(namn + ".fbx", obs + extra)
    ALL[namn] = obs[0]


# =================================================================== husen
def hus(namn):
    h = D.HUS[namn]; M = lambda n: P + n
    L, DJ, CE, S = h["L"], h["D"], h["CEIL"], h["sida"]
    X, Z = L / 2, DJ / 2; xi, zi = X - T, Z - T
    TAN, OH, RTH = math.tan(math.radians(h["lut"])), h["oh"], .22
    platt = h["tak"] == "platt"
    TOP = CE + .85 if platt else CE + .09 + RTH + OH * TAN
    W1 = TOP if platt else TOP - .05
    ops, vag = D.oppningar(h), D.vaggar(h)
    W = lambda n: [o for o in ops if o["wall"] == n]
    G, RG = "SO_" + D.grafik(h), REG[h["land"]]
    fas = M(h["fasad"])
    core, main, det, inn = Geo(), Geo(), Geo(), Geo()
    band = [(-BURY, F0, M("Sockel"))] + ([(F0, h["band"][0], fas), (h["band"][0], W1, M(h["band"][1]))] if h["band"] else [(F0, W1, fas)])
    for v0, v1, m in band:
        wall(core, "x", -Z + T / 2, T, -X, X, v0, v1, W("front"), ext("front", m)); wall(core, "x", Z - T / 2, T, -X, X, v0, v1, W("back"), ext("back", m))
        wall(core, "z", -X + T / 2, T, -zi, zi, v0, v1, W("left"), ext("left", m)); wall(core, "z", X - T / 2, T, -zi, zi, v0, v1, W("right"), ext("right", m))
    cell = {"b2", "b3"}
    for n, ax, c, a, b in vag:
        wall(core, ax, c, TP, a, b, F0, CE, W(n), M("INT_Cellvagg") if n in cell else M("INT_Vagg"))
    # golv i rutor per rum (butiken: hela, polishuset: linoleum, celler och wc i klinker)
    core.box((-xi, F0 - .3, -zi), (xi, F0, zi), [BET, M("INT_Golv" if h["typ"] == "butik" else "INT_Linoleum"), BET, BET, BET, BET])
    core.box((-xi, CE, -zi), (xi, CE + .2, zi), M("INT_Tak"))
    # ------------------------------------------------ tak
    tm, trim = M(h["takmat"]), M(h["trim"])
    if platt:
        core.box((-xi, CE + .3, -zi), (xi, CE + .42, zi), [BET, tm, BET, BET, BET, BET])
        e = .05
        for a, b in (((-X - e, -Z - e), (X + e, -zi + e)), ((-X - e, zi - e), (X + e, Z + e)), ((-X - e, -zi + e), (-xi + e, zi - e)), ((xi - e, -zi + e), (X + e, zi - e))):
            core.box((a[0], TOP + .002, a[1]), (b[0], TOP + .06, b[1]), MORK)
        ye, RIDGE = TOP, TOP
        yr = lambda x, z: CE + .42
    else:
        xa, ze, ye = X + OH, Z + OH, TOP - OH * TAN
        if h["tak"] == "sadel":
            RIDGE = TOP + Z * TAN
            for s in (-1, 1):
                q = s * ze
                core.solid([(-xa, ye - RTH, q), (xa, ye - RTH, q), (xa, RIDGE - RTH, 0), (-xa, RIDGE - RTH, 0), (-xa, ye, q), (xa, ye, q), (xa, RIDGE, 0), (-xa, RIDGE, 0)],
                           [trim, tm, trim, trim, trim, trim], skip=(5,))
            for s in (-1, 1):
                for xx, n in ((s * X, s), (s * (X - T), -s)):
                    core.face([(xx, W1, -Z + .02), (xx, W1, Z - .02), (xx, RIDGE - .12, 0)], M(h["gavel"]), (n, 0, 0))
            yr = lambda x, z: TOP + (Z - abs(z)) * TAN
        else:                                            # valmat: fyra fall ovanpå en takfotsskiva
            RIDGE, hx = ye + ze * TAN, xa - ze
            core.box((-xa, ye - RTH, -ze), (xa, ye, ze), trim, skip=(1,))
            A, B_, C_, E = (-xa, ye, -ze), (xa, ye, -ze), (xa, ye, ze), (-xa, ye, ze)
            R0, R1 = (-hx, RIDGE, 0), (hx, RIDGE, 0)
            for pts, n in (((A, B_, R1, R0), (0, 1, -.4)), ((C_, E, R0, R1), (0, 1, .4)), ((B_, C_, R1), (.4, 1, 0)), ((E, A, R0), (-.4, 1, 0))):
                core.face(list(pts), tm, n)
            yr = lambda x, z: ye + min(ze - abs(z), xa - abs(x)) * TAN
        for s in (-1, 1):                                # hängrännor och stuprör
            z = s * ze; a, b = sorted((z + s * .01, z + s * .12))
            det.box((-xa, ye - .13, a), (xa, ye - .02, b), MORK)
            for x in (-X + .12, X - .20):
                a, b = sorted((s * (Z + .02), s * (Z + .10))); det.box((x, .15, a), (x + .08, ye - RTH - .02, b), MORK)
                a, b = sorted((s * (Z + .025), z + s * .05)); det.box((x + .006, ye - RTH - .10, a), (x + .074, ye - RTH - .012, b), MORK)
                a, b = sorted((z + s * .032, z + s * .098)); det.box((x + .01, ye - RTH - .096, a), (x + .07, ye - .12, b), MORK)
    for x, z, w, hh in ((-6.2 * S, 2.6, .5, .7), (1.8 * S, 3.0, .32, .55), (5.2 * S, 2.2, .32, .55)):
        y = yr(x, z)
        det.box((x - w / 2, y - .5, z - w / 2), (x + w / 2, y + hh, z + w / 2), STAL); det.box((x - w / 2 - .06, y + hh, z - w / 2 - .06), (x + w / 2 + .06, y + hh + .06, z + w / 2 + .06), MORK)
    if h["land"] == "DK":                                # skorsten i tegel
        for x in (-6.0, 7.0):
            core.box((x - .35, RIDGE - 1.0, -.35), (x + .35, RIDGE + .9, .35), fas); core.box((x - .42, RIDGE + .9, -.42), (x + .42, RIDGE + 1.02, .42), BET)
    if h["land"] in ("SE", "FI", "NO"):                  # radiomast
        x, z = 7.5 * S, 3.2; y = yr(x, z)
        main.box((x - .04, y - .3, z - .04), (x + .04, y + 6.5, z + .04), STAL)
        for q, w in ((5.9, .9), (4.9, .6)):
            det.box((x - w / 2, y + q, z - .015), (x + w / 2, y + q + .03, z + .015), STAL)
        for dx in (-.42, .42):
            det.box((x + dx - .012, y + 5.931, z - .012), (x + dx + .012, y + 6.7, z + .012), MORK)
    # ------------------------------------------------ entré, varuintag, skyltar
    en = [o for o in ops if o["name"] in ("entre", "glas_L")]
    ex = en[0]["x"] if h["typ"] == "butik" else 0.0
    hw, zc, y0 = (2.6, -Z - 2.0, 3.42) if h["typ"] == "butik" else (2.3, -Z - 2.0, 2.78)
    core.box((ex - hw, y0, zc), (ex + hw, y0 + .17, -Z), [VIT, MORK, trim, trim, trim, trim])
    for x in (ex - hw + .12, ex + hw - .24):
        core.box((x, F0, zc + .12), (x + .12, y0, zc + .24), MORK)
    pw = hw + .5
    core.box((ex - pw, -BURY, -Z - 2.9), (ex + pw, F0, -Z), BET)
    a, b = (ex - pw - 1.7, ex - pw) if ex * S <= 0 or h["typ"] == "polis" else (ex - pw - 1.7, ex - pw)
    core.solid([(a, -BURY, -Z - 2.5), (b, -BURY, -Z - 2.5), (b, -BURY, -Z - .9), (a, -BURY, -Z - .9), (a, 0, -Z - 2.5), (b, F0, -Z - 2.5), (b, F0, -Z - .9), (a, 0, -Z - .9)], BET, skip=(3,))
    for o in ops:
        if o["name"] == "ytter":
            q = o["x"]
            if o["ax"] == "x":
                core.box((q - 2.2, -BURY, Z), (q + 2.2, F0, Z + 1.9), BET); core.box((q - 1.2, 2.78, Z), (q + 1.2, 2.9, Z + 1.3), [VIT, MORK, trim, trim, trim, trim])
            else:
                s = 1 if q > 0 else -1; u = o["u"]
                a, b = sorted((s * X, s * (X + 1.7))); core.box((a, -BURY, u - 1.3), (b, F0, u + 1.3), BET)
                a, b = sorted((s * X, s * (X + 1.1))); core.box((a, 2.70, u - 1.1), (b, 2.79, u + 1.1), [VIT, MORK, trim, trim, trim, trim])
        if o["name"] == "skylt":                         # skyltfönster: egna karmar, spelets glas läggs som barn i gen.py
            x, y, c, km = o["x"], o["y"], o["c"], M(h["karm"])
            for a, b, e, d in ((-1.525, 1.525, 0, .13), (-1.525, 1.525, 1.71, 1.82), (-1.525, 1.525, 2.33, 2.40), (-1.525, -1.43, .13, 1.71), (1.43, 1.525, .13, 1.71), (-1.525, -1.43, 1.82, 2.33), (1.43, 1.525, 1.82, 2.33), (-.05, .05, 1.82, 2.33)):
                main.box((x + a, y + e, c - .045), (x + b, y + d, c + .045), km)
            main.box((x - 1.52, y + .002, -Z - .04), (x + 1.52, y + .03, c - .045), km)
        if o["name"] == "cell":                          # galler utanför cellfönstren
            for k in range(7):
                x = o["x"] - .42 + k * .14
                det.box((x - .011, o["y"] - .06, Z + .05), (x + .011, o["y"] + o["h"] + .06, Z + .072), MORK)
            for y in (o["y"] - .02, o["y"] + o["h"] - .01):
                det.box((o["x"] - .5, y, Z), (o["x"] + .5, y + .03, Z + .049), MORK)
    r = RG["huvud"]; w = 4.9 if h["typ"] == "butik" else 3.7; hh = w * r[5] / r[4]
    main.sign((ex, y0 + .172 + hh / 2, zc + .13), w, hh, (0, 0, -1), r, G, t=.12, edge=M(BAL[h["land"]]))
    if h["typ"] == "butik":
        for x, z, n in ((-X if S > 0 else X, -.5, (-S, 0, 0)), (-8.45 * S, -Z, (0, 0, -1))):
            q = 1.7 if n[0] else .62
            det.sign((x, 2.45 if n[0] else 2.0, z), q, q * RG["logo"][5] / RG["logo"][4], n, RG["logo"], G, t=.08, edge=M(BAL[h["land"]]))
        det.sign((8.05 * S + (0 if S > 0 else 0), 1.65, -Z), .5, .5 * RG["oppet"][5] / RG["oppet"][4], (0, 0, -1), RG["oppet"], G)
        det.sign((-1.2 * S, 1.65, -Z), .42, .42 * RG["legitim"][5] / RG["legitim"][4], (0, 0, -1), RG["legitim"], G)
        zs = 2.6 - TP / 2

        def hang(t, x, z, n, w=1.5):
            r = RG["h:" + t]; q = w * r[5] / r[4]; y = F0 + 2.65
            inn.sign((x, y, z), w, q, n, r, G, both=True)
            for s in (-1, 1):
                dx, dz = (s * w * .4, 0) if abs(n[2]) > .5 else (0, s * w * .4)
                inn.box((x + dx - .008, y + q / 2 - .01, z + dz - .008), (x + dx + .008, CE, z + dz + .008), IMORK)
        hang("VIN", -1.4 * S, .1, (1, 0, 0)); hang("OL", -1.4 * S, -2.1, (1, 0, 0)); hang("KASSA1", 3.2 * S, -3.9, (0, 0, 1), 1.1); hang("KASSA2", .4 * S, -3.9, (0, 0, 1), 1.1)
        for t, x in (("SPRIT", -6.8), ("OL", .06), ("ALKOHOLFRITT", 6.2)):
            r = RG["h:" + t]; inn.sign((x * S, F0 + 2.55, zs), 1.8, 1.8 * r[5] / r[4], (0, 0, -1), r, G)
        r = RG["h:PERSONAL"]; inn.sign((3.0 * S, F0 + 2.75, zs), .9, .9 * r[5] / r[4], (0, 0, -1), r, G)
        for t, z in (("banderoll", -3.2), ("banderoll2", -.3)):
            r = RG[t]; inn.sign((-xi * S, F0 + 2.75, z), 2.4, 2.4 * r[5] / r[4], (S, 0, 0), r, G)
    else:
        det.sign((-3.95 * S if S > 0 else 3.95, 1.95, -Z), .62, .62 * RG["vapen"][5] / RG["vapen"][4], (0, 0, -1), RG["vapen"], G)
        det.sign((1.86 * S, 1.6, -Z), .42, .42 * RG["oppet"][5] / RG["oppet"][4], (0, 0, -1), RG["oppet"], G)
        for x, t, sd in ((-5.2, "KONTOR", 0), (2.9, "RECEPTION", 0), (5.9, "FORHOR", 0), (9.1, "UTRUSTNING", 0), (-5.3, "ARKIV", 1), (-1.5, "PERSONAL", 1), (3.6, "WC", 1), (6.4, "ARREST2", 1), (9.3, "ARREST1", 1)):
            r = RG["d:" + t]; z, n = (TP / 2, (0, 0, 1)) if not sd else (2.0 - TP / 2, (0, 0, -1))
            q = x * S + (1.12 if x * S < 8 else -1.12)
            inn.sign((q, 1.75, z), .42, .42 * r[5] / r[4], n, r, G, t=.012, edge=ISTAL)
        r = RG["vapen"]; inn.sign((-1.6 * S, 2.35, -TP / 2), .55, .55 * r[5] / r[4], (0, 0, -1), r, G)
    # ------------------------------------------------ LOD, kollision, portaler
    g0, g1, g2 = Geo().add(core).add(main).add(det).add(inn), Geo().add(core).add(main).add(det), Geo().add(core).add(main)
    lods = [mesh(f"{namn}_LOD{i}", g) for i, g in enumerate((g0, g1, g2))]
    utm = mesh("UTM_" + namn, g1, gm); utm["usage"] = "Building"
    fire = mesh(f"UTM_{namn}_FireGeo", g2, gm); fire["usage"] = "FireGeo"
    prts = []
    for n, o in enumerate(ops, 1):
        x, y, z, w, q = o["x"], o["y"], o["z"], o["w"], o["h"]
        pts = [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + q, z), (x - w / 2, y + q, z)] if o["ax"] == "x" else [(x, y, z - w / 2), (x, y, z + w / 2), (x, y + q, z + w / 2), (x, y + q, z - w / 2)]
        g = Geo(); g.face(pts, PRT[o["kind"]], (0, 0, 1) if o["ax"] == "x" else (1, 0, 0)); prts.append(mesh(f"PRT_{n:02d}", g))
        lo = (x - w / 2 + .1, y + .15, z - .1) if o["ax"] == "x" else (x - .1, y + .15, z - w / 2 + .1)
        hi = (x + w / 2 - .1, y + q - .1, z + .1) if o["ax"] == "x" else (x + .1, y + q - .1, z + w / 2 - .1)
        if o["name"] != "skylt":
            for i, g in enumerate((g0, g1, g2)):
                if any(all(a[k] < hi[k] and b[k] > lo[k] for k in range(3)) for a, b in g.aabb):
                    FEL.append((namn, f"öppningen {o['name']} blockerad i LOD{i}"))
    klart(namn, lods, [utm, fire] + prts, namn)
    INFO["hus"][namn] = dict(TOP=TOP, RIDGE=RIDGE, ye=ye, sign=[ex, y0, zc], tris=[sum(len(p.vertices) - 2 for p in o.data.polygons) for o in lods])
    # ------------------------------------------------ ruin
    R, ru = random.Random(namn), Geo()
    ru.box((-xi, F0 - .3, -zi), (xi, F0, zi), BET); ru.box((ex - pw, -BURY, -Z - 2.9), (ex + pw, F0, -Z), BET)
    for ax, c, a, b, wo in (("x", -Z + T / 2, -X, X, W("front")), ("x", Z - T / 2, -X, X, W("back")), ("z", -X + T / 2, -zi, zi, W("left")), ("z", X - T / 2, -zi, zi, W("right"))):
        u, q = a, R.uniform(1.3, 2.4)
        while u < b - .01:
            w = min(R.uniform(.35, .7), b - u); end = min(u - a, b - u)
            q = max(.25, min(2.9, q + R.uniform(-.7, .6) + (.5 if end < 1.2 else -.05))); hh = q
            for o in wo:
                if u < o["u"] + o["w"] / 2 and u + w > o["u"] - o["w"] / 2:
                    hh = min(hh, max(.02, o["y"] - F0 - .02))
            for y0_, y1_, m in ((-BURY, F0, M("Sockel")), (F0, F0 + hh, fas)):
                ru.box((u, y0_, c - T / 2), (u + w, y1_, c + T / 2), m) if ax == "x" else ru.box((c - T / 2, y0_, u), (c + T / 2, y1_, u + w), m)
            u += w
    for _ in range(9):
        tilt(ru, (R.uniform(-X + 2.5, X - 2.5), F0 + R.uniform(.35, .7), R.uniform(-Z + 2.3, Z - 2.3)), (R.uniform(2.5, 4.2), .18, R.uniform(2, 3.2)), R.uniform(0, 6.3), R.uniform(-.25, .25), R.uniform(-.25, .25), [trim, tm, trim, trim, trim, trim])
    for _ in range(14):
        tilt(ru, (R.uniform(-X + 2, X - 2), F0 + R.uniform(.3, 1.1), R.uniform(-Z + 2, Z - 2)), (R.uniform(2, 4.2), .15, .1), R.uniform(0, 6.3), R.uniform(-.2, .2), R.uniform(-.45, .45), P + "INT_Tra")
    for _ in range(140):
        s = R.uniform(.12, .55)
        x, z = (R.uniform(-X - .8, X + .8), R.choice((-1, 1)) * R.uniform(Z - 1.8, Z + .9)) if R.random() < .6 else (R.uniform(-X + .5, X - .5), R.uniform(-Z + .5, Z - .5))
        tilt(ru, (x, (F0 if abs(z) < zi and abs(x) < xi else 0) + s * .15, z), (s, s * .5, s * .7), R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.5, .5), fas if R.random() < .7 else BET)
    tilt(ru, (ex, .72, -Z - 1.7), (3.8, .8, .12), .12, 1.1, .05, M(BAL[h["land"]]))
    rl = [mesh(f"{namn}_Ruin_LOD0", ru)]; ut = mesh(f"UTM_{namn}_Ruin", ru, gm); ut["usage"] = "BuildingFireView"
    klart(namn + "_Ruin", rl, [ut], namn)


# =================================================================== varor
C8 = 1 / 8


def cell(r, c, a=.02, b=.98, v0=.02, v1=.98):
    return [(c + a) * C8, 1 - (r + 1 - v0) * C8, (c + b) * C8, 1 - (r + 1 - v1) * C8]


def flaska(g, x, y, z, s, w, hh, r, c, lod, burk=False):
    """Flaska eller burk med mitten i (x, z), etiketten mot s*z. Rutans nedre 70 % är kroppen, sedan axel, hals och kapsyl."""
    n = 6 if lod == 0 else 4
    v = [.02, .98] if burk else [.02, .70, .84, .98]
    prof = [(w / 2, 0), (w / 2, hh)] if burk else [(w / 2, 0), (w / 2, hh * .62), (w * .19, hh * .78), (w * .19, hh)]
    ang = [math.pi * 2 * i / n + math.pi / n for i in range(n + 1)]
    for (r0, h0), (r1, h1), v0, v1 in zip(prof, prof[1:], v, v[1:]):
        for i in range(n):
            a, b = ang[i], ang[i + 1]
            # u: etiketten är mitt i rutan och vänd mot kunden; samma bild upprepas på baksidan
            f = lambda t: .5 - .48 * math.sin(t) if math.cos((a + b) / 2) > 0 else .5 + .48 * math.sin(t)
            u = [f(a), f(b)]
            q = cell(r, c, 0, 1, v0, v1)
            U = lambda t: (c + t) * C8
            pts = [(x + s * r0 * math.sin(a), y + h0, z + s * r0 * math.cos(a)), (x + s * r0 * math.sin(b), y + h0, z + s * r0 * math.cos(b)),
                   (x + s * r1 * math.sin(b), y + h1, z + s * r1 * math.cos(b)), (x + s * r1 * math.sin(a), y + h1, z + s * r1 * math.cos(a))]
            m = (a + b) / 2
            g.face(pts, FLA, (s * math.sin(m), .1, s * math.cos(m)), [(U(u[0]), q[1]), (U(u[1]), q[1]), (U(u[1]), q[3]), (U(u[0]), q[3])])
    rt = prof[-1][0]
    q = cell(r, c, .4, .6, .93, .97)
    g.face([(x + rt * math.sin(t), y + hh, z + rt * math.cos(t)) for t in ang[:-1]], FLA, (0, 1, 0), [(q[0] + (q[2] - q[0]) * (i % 2), q[1] + (q[3] - q[1]) * (i // 2 % 2)) for i in range(n)])


BURK = {3}
MATT = {0: (.078, .30), 1: (.078, .31), 2: (.086, .31), 3: (.067, .168), 4: (.062, .235), 5: (.084, .29), 6: (.088, .27), 7: (.075, .27)}


def rad(g, rnd, y, clear, x0, x1, zf, s, rows, lod, djup):
    x = x0
    while x < x1 - .12:
        r = rnd.choice(rows); c = rnd.randrange(8); w, hh = MATT[r]; hh = min(hh, clear - .03)
        for _ in range(rnd.randint(2, 4)):
            if x + w + .012 > x1:
                x = x1; break
            if rnd.random() > .06:
                flaska(g, x + w / 2 + .006, y, zf - s * (w / 2 + .02 + rnd.uniform(0, .02)), s, w, hh, r, c, lod, r in BURK)
                if lod == 0 and djup > .3:
                    flaska(g, x + w / 2 + .006, y, zf - s * (w * 1.6 + .05), s, w, hh, r, c, 1, r in BURK)
            x += w + .012


def kant(g, RG, G, x0, x1, y, z, s):
    u0, v0, u1, v1 = RG["etikett"][:4]
    g.quad_uv(((x0 + x1) / 2, y, z + s * .003), x1 - x0, .04, (0, 0, s), [u0, v0, u0 + (u1 - u0) * min(1, (x1 - x0) / 1.28), v1], G)


def hylla(l, dubbel, rows, seed, lod):
    g, rnd = Geo(), random.Random(seed); RG, G = REG[l], f"SO_Skylt_{l}"
    a = .64; bas_ = P + "INT_Hylla" if l == "Bolag" else P + "INT_HyllaMork"; so = P + ("Gron" if l == "Bolag" else "Rod")
    H, sides = (1.55, ((1, .45), (-1, .45))) if dubbel else (2.10, ((1, .50),))
    lev = [.17, .60, 1.03] if dubbel else [.17, .60, 1.03, 1.46]
    zb = -.02 if dubbel else 0
    g.box((-a, .02, zb), (a, H, zb + .04), bas_)
    for s, d in sides:
        z0 = s * .02 if dubbel else .04
        lo, hi = sorted((z0, s * (d - .04))); g.box((-a, 0, lo), (a, .145, hi), IMORK)
        for i, y in enumerate(lev):
            dd = d if i == 0 else d - .06
            lo, hi = sorted((z0, s * dd)); g.box((-a + .002, y - .025, lo), (a - .002, y, hi), bas_)
            kant(g, RG, G, -a + .002, a - .002, y - .012, s * dd, s)
            rad(g, rnd, y + .001, (lev[i + 1] - .025 if i + 1 < len(lev) else H + .2) - y, -a + .02, a - .02, s * dd, s, rows, lod, dd)
    if not dubbel:
        g.box((-a + .002, 1.93, .04), (a - .002, 2.10, .34), so)
    else:
        g.box((-a + .002, H, -.03), (a - .002, H + .03, .03), so)
    return g


def lada(g, RG, G, x, y, z, yaw90=False):
    w, d, hh = (.40, .30, .27) if not yaw90 else (.30, .40, .27)
    g.box((x - w / 2, y, z - d / 2), (x + w / 2, y + hh, z + d / 2), P + "INT_Plast", skip=(4,))
    g.quad_uv((x, y + hh / 2, z - d / 2), w, hh, (0, 0, -1), RG["lada"], G)


def flak(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_{l}"
    for z in (-.55, -.05, .45):
        g.box((-.40, 0, z), (.40, .09, z + .10), TRA)
    for i in range(6):
        g.box((-.40 + i * .137, .09, -.6), (-.40 + i * .137 + .115, .112, .6), TRA)
    rnd = random.Random(9)
    for q in range(4):
        for i in range(4):
            for j in range(2):
                if q == 3 and (i, j) in ((0, 0), (0, 1), (1, 1)):
                    continue
                lada(g, RG, G, -.201 + j * .402, .113 + q * .271, -.45 + i * .301)
    if lod == 0:
        for i in range(3):
            for j in range(4):
                flaska(g, -.32 + j * .085, .113 + 3 * .271, -.52 + i * .1, -1, .067, .168, 3, 2 + j % 2, 0, True)
    g.box((-.012, .11, .602), (.012, 1.75, .626), IMORK); g.sign((0, 1.75, .614), .42, .42 * RG["legitim"][5] / RG["legitim"][4], (0, 0, -1), RG["pris"], G, both=True)
    return g


def rund(l, lod):
    """Runt trappat exponeringsbord."""
    g, RG, G = Geo(), REG[l], f"SO_Skylt_{l}"; n = 16 if lod == 0 else 8; rnd = random.Random(4)
    nivå = ((.78, 0, .42), (.56, .42, .62), (.34, .62, .82))
    for k, (r, y0, y1) in enumerate(nivå):
        pt = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            a, b = pt[i], pt[(i + 1) % n]
            for ya, yb, m in ((y0, y1 - .04, TRA), (y1 - .04, y1, P + ("Gron" if l == "Bolag" else "Rod"))):
                g.face([(a[0], ya, a[1]), (b[0], ya, b[1]), (b[0], yb, b[1]), (a[0], yb, a[1])], m, (a[0] + b[0], 0, a[1] + b[1]))
        g.face([(p[0], y1, p[1]) for p in pt], TRA, (0, 1, 0))
        rr = r - .09; m = int(2 * math.pi * rr / (.12 if k < 2 else .13))
        for i in range(m):
            t = 2 * math.pi * i / m; ro = (0, 1, 2)[(i * 3 // m + k) % 3]; w, hh = MATT[ro]
            flaska(g, rr * math.cos(t), y1 + .001, rr * math.sin(t), 1 if math.sin(t) > 0 else -1, w, hh, ro, (i // 4 + k) % 8, lod)
    g.box((-.012, .82, -.012), (.012, 1.55, .012), IMORK)
    r = RG["pris"]; g.sign((0, 1.55 + .28, 0), .4, .4 * r[5] / r[4], (0, 0, 1), r, G, both=True)
    return g


def kassa(l, m, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_{l}"; so = P + ("Teal" if l == "Bolag" else "Rod")

    def bx(x0, x1, y0, y1, z0, z1, mat, skip=()):
        a, b = sorted((m * x0, m * x1)); g.box((a, y0, z0), (b, y1, z1), mat, skip)
    bx(-.05, .40, 0, .82, -1.3, 1.3, so); bx(-.40, -.05, 0, .82, .35, 1.3, so); bx(-.40, -.05, 0, .82, -1.3, -.55, so)
    bx(-.42, .42, .82, .86, .30, 1.32, ISTAL); bx(-.36, .30, .861, .875, .36, 1.28, IMORK)
    bx(-.08, .42, .82, .86, -.55, .30, ISTAL); bx(-.42, .42, .82, .858, -1.32, -.55, ISTAL); bx(-.36, .36, .858, .90, -1.315, -1.28, ISTAL); bx(.38, .415, .86, .93, -1.27, 1.30, ISTAL)
    bx(-.02, .30, .862, .98, -.15, .20, IMORK); bx(.12, .15, .98, 1.10, 0, .04, IMORK); bx(.10, .14, 1.10, 1.36, -.16, .18, IMORK)
    g.quad_uv((m * .098, 1.23, .01), .30, .22, (-m, 0, 0), RG["skarm"], G)
    u0, v0, u1, v1 = RG["tangent"][:4]
    g.face([(0, .984, -.13), (m * .28, .984, -.13), (m * .28, .984, .18), (0, .984, .18)], G, (0, 1, 0), [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    bx(.20, .30, .862, .95, -.42, -.24, IMORK); bx(-.34, .30, .876, .93, .54, .57, VIT)
    for k, (x, z, r, c) in enumerate(((-.1, .72, 0, 1), (.08, .84, 1, 3), (-.15, 1.0, 4, 2), (-.05, 1.05, 4, 2), (.1, 1.12, 3, 0))):
        flaska(g, m * x, .876, z, 1, *MATT[r], r, c, lod, r in BURK)
    r = RG["legitim"]; g.sign((m * .42, .47, .55), .30, .30 * r[5] / r[4], (m, 0, 0), r, G, t=.012)
    return g


def broschyr(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_{l}"
    g.box((-.40, 0, 0), (.40, 1.80, .06), TRA)
    for y in (.45, .85, 1.25):
        g.box((-.38, y, .06), (.38, y + .02, .16), ISTAL); g.box((-.38, y + .021, .145), (.38, y + .10, .16), ISTAL)
        for i in range(4):
            x = -.27 + i * .18
            r = RG["broschyr"]; k = [r[0] + (r[2] - r[0]) * i / 4, r[1], r[0] + (r[2] - r[0]) * (i + 1) / 4, r[3]]
            g.box((x - .075, y + .021, .07), (x + .075, y + .27, .11), VIT, skip=(5,)); g.quad_uv((x, y + .1455, .11), .15, .249, (0, 0, 1), k, G)
    r = RG["logo"]; g.sign((0, 1.65, .054), .26, .26 * r[5] / r[4], (0, 0, 1), r, G, t=.012)
    return g


def pelare(l, G, reg, w, hh, lod, so, y0=1.0):
    """Skyltpelare utomhus: betongfot, två stolpar, dubbelsidig skylt."""
    g = Geo()
    g.box((-w / 2, -.4, -.25), (w / 2, .12, .25), BET)
    for x in (-w / 2 + .10, w / 2 - .18):
        g.box((x, .12, -.04), (x + .08, y0 + .01, .04), STAL)
    g.sign((0, y0 + .012 + hh / 2, 0), w, hh, (0, 0, -1), reg, G, t=.14, both=True, edge=so)
    return g


# =================================================================== polisens möbler
def disk(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_Polis{l}"
    g.box((-1.0, 0, -.375), (1.0, .74, .20), TRA); g.box((-1.0, .74, -.375), (1.0, .78, .20), ISTAL)
    g.box((-1.0, 0, .20), (1.0, 1.08, .26), VIT); g.box((-1.0, 1.08, .06), (1.0, 1.12, .375), TRA)
    r = RG["disk"]; g.quad_uv((0, .58, .264), 1.9, 1.9 * r[5] / r[4], (0, 0, 1), r, G)
    return g


def tavla(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_Polis{l}"
    r = RG["anslag"]; w = 1.5; h = w * r[5] / r[4]
    g.box((-w / 2 - .03, 0, 0), (w / 2 + .03, h + .06, .025), TRA, skip=()); g.quad_uv((0, h / 2 + .03, .029), w, h, (0, 0, 1), r, G)
    return g


def foto(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_Polis{l}"
    g.box((-.5, 0, 0), (.5, 2.2, .02), VIT); r = RG["matt"]; g.quad_uv((0, 1.1, .024), .72, 2.12, (0, 0, 1), r, G)
    return g


def sparr(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_Polis{l}"
    for x in (-.85, .85):
        g.box((x - .025, 0, -.30), (x + .025, .05, .30), STAL); g.box((x - .02, .05, -.02), (x + .02, 1.02, .02), STAL)
    r = RG["sparr"]
    g.sign((0, .82, .036), 2.0, 2.0 * r[5] / r[4], (0, 0, 1), r, G, t=.03, both=True, edge=VIT) ; g.box((-.83, .30, -.012), (.83, .33, .012), STAL)
    return g


def flagga(l, lod):
    g, RG, G = Geo(), REG[l], f"SO_Skylt_Polis{l}"
    g.box((-.25, -.4, -.25), (.25, .15, .25), BET)
    n = 10 if lod == 0 else 6
    for (r0, y0), (r1, y1), m in (((.055, .15), (.035, 7.9), VIT),):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            g.face([(r0 * math.cos(a), y0, r0 * math.sin(a)), (r0 * math.cos(b), y0, r0 * math.sin(b)), (r1 * math.cos(b), y1, r1 * math.sin(b)), (r1 * math.cos(a), y1, r1 * math.sin(a))], m, (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
    g.box((-.06, 7.9, -.06), (.06, 8.0, .06), P + "INT_Massing")
    u0, v0, u1, v1 = RG["flagga"][:4]; k = 8 if lod == 0 else 4; w, h = 2.0, 2.0 * RG["flagga"][5] / RG["flagga"][4]
    zz = lambda t: .16 * t * math.sin(t * 7.5); yy = lambda t: -.10 * t * t
    for i in range(k):
        a, b = i / k, (i + 1) / k
        for sg in (1, -1):
            d = .004 * sg
            g.face([(.05 + w * a, 7.75 - h + yy(a), zz(a) + d), (.05 + w * b, 7.75 - h + yy(b), zz(b) + d), (.05 + w * b, 7.75 + yy(b), zz(b) + d), (.05 + w * a, 7.75 + yy(a), zz(a) + d)], G, (0, 0, sg),
                   [(u0 + (u1 - u0) * a, v0), (u0 + (u1 - u0) * b, v0), (u0 + (u1 - u0) * b, v1), (u0 + (u1 - u0) * a, v1)])
    return g


def brits(lod):
    g = Geo(); g.box((-1.0, 0, 0), (1.0, .38, .75), P + "INT_Cellvagg"); g.box((-.97, .38, .02), (.97, .49, .73), DYNA); g.box((-.97, .49, .06), (-.62, .56, .69), DYNA)
    return g


def toa(lod):
    g = Geo()
    g.box((-.30, 0, 0), (.30, 1.05, .16), ISTAL); g.box((-.20, 0, .16), (.20, .40, .55), ISTAL); g.box((-.21, .40, .16), (.21, .43, .58), IMORK)
    g.box((-.26, .82, .16), (.26, .92, .40), ISTAL); g.box((-.20, .921, .19), (.20, .926, .37), IMORK); g.box((-.02, .96, .16), (.02, .99, .26), ISTAL)
    return g


def vapen(lod):
    g = Geo()
    g.box((-.45, 0, 0), (.45, 1.85, .03), MSKAP)
    for x in (-.45, .42):
        g.box((x, 0, .03), (x + .03, 1.85, .42), MSKAP)
    g.box((-.42, 0, .03), (.42, .30, .42), MSKAP); g.box((-.42, 1.55, .03), (.42, 1.85, .42), MSKAP); g.box((-.42, .95, .03), (.42, .98, .16), IMORK)
    for i in range(6):                                    # långvapen i ställ
        x = -.34 + i * .135
        g.box((x - .014, .33, .10), (x + .014, .62, .17), TRA); g.box((x - .012, .62, .11), (x + .012, .86, .16), IMORK); g.box((x - .007, .86, .125), (x + .007, 1.42, .139), IMORK)
    for k in range(9):                                    # gallerdörr
        x = -.40 + k * .10
        g.box((x - .006, .30, .40), (x + .006, 1.55, .412), ISTAL)
    g.box((-.03, .90, .415), (.03, 1.02, .45), P + "INT_Massing")
    for y in (.08, 1.63):
        g.box((-.38, y, .42), (.38, y + .14, .426), IMORK)
    return g


def klapp(lod):
    g = Geo()
    g.box((-.45, .08, 0), (.45, 1.86, .48), MSKAP); g.box((-.43, 0, .02), (.43, .08, .45), IMORK)
    for i in range(3):
        x = -.30 + i * .30
        g.box((x - .14, .11, .48), (x + .14, 1.83, .495), P + "INT_SkapDorr")
        for k in range(4 if lod == 0 else 0):
            g.box((x - .07, 1.60 + k * .035, .495), (x + .07, 1.612 + k * .035, .499), IMORK)
        g.box((x + .09, .98, .495), (x + .11, 1.08, .515), ISTAL)
    return g


def bank(lod):
    g = Geo()
    for x in (-.80, .75):
        g.box((x, 0, .08), (x + .05, .414, .46), ISTAL)
    g.box((-.95, .38, .10), (.95, .42, .14), ISTAL)
    for i in range(3):
        x = -.63 + i * .63
        g.box((x - .29, .42, .07), (x + .29, .46, .52), P + "INT_Plastbla"); g.box((x - .29, .56, .03), (x + .29, .90, .07), P + "INT_Plastbla"); g.box((x - .03, .40, .02), (x + .03, .70, .03), ISTAL)
    return g


def kon(lod):
    g = Geo(); g.box((-.18, 0, -.18), (.18, .03, .18), IMORK); n = 12 if lod == 0 else 6
    seg = [(.125, .03, "Orange"), (.095, .22, "Vit"), (.075, .34, "Orange"), (.052, .48, "Vit"), (.038, .57, "Orange"), (.02, .68, None)]
    for (r0, y0, m), (r1, y1, _) in zip(seg, seg[1:]):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            g.face([(r0 * math.cos(a), y0, r0 * math.sin(a)), (r0 * math.cos(b), y0, r0 * math.sin(b)), (r1 * math.cos(b), y1, r1 * math.sin(b)), (r1 * math.cos(a), y1, r1 * math.sin(a))], P + m, (math.cos((a + b) / 2), .15, math.sin((a + b) / 2)))
    g.face([(.02 * math.cos(2 * math.pi * i / n), .68, .02 * math.sin(2 * math.pi * i / n)) for i in range(n)], P + "Orange", (0, 1, 0))
    return g


def radio(l, lod):
    """Sambandsbord: bord med radiostapel, bildskärm, mikrofon och telefon."""
    g = Geo(); RG, G = REG[l], f"SO_Skylt_Polis{l}"
    g.box((-.80, .72, 0), (.80, .76, .75), TRA)
    for x in (-.80, .76):
        g.box((x, 0, .02), (x + .04, .72, .72), TRA)
    for k in range(3):
        y = .761 + k * .151
        g.box((-.74, y, .05), (-.26, y + .15, .42), IMORK); g.box((-.70, y + .02, .42), (-.52, y + .13, .424), ISTAL)
        for i in range(3):
            g.box((-.48 + i * .07, y + .05, .42), (-.44 + i * .07, y + .09, .44), ISTAL)
    g.box((-.12, .761, .12), (.38, 1.16, .50), MSKAP); g.quad_uv((.13, .965, .504), .42, .32, (0, 0, 1), RG["skarm"], G)
    g.box((.50, .761, .30), (.62, .78, .44), IMORK); g.box((.555, .78, .36), (.565, 1.02, .37), ISTAL); g.box((.54, 1.02, .345), (.58, 1.07, .385), IMORK)
    g.box((-.10, .761, .54), (.36, .785, .70), MSKAP)
    return g


def forhor(lod):
    g = Geo(); g.box((-.70, .70, -.40), (.70, .74, .40), P + "INT_Skiva")
    for x in (-.66, .61):
        for z in (-.36, .31):
            g.box((x, 0, z), (x + .05, .70, z + .05), ISTAL)
    g.box((.30, .741, -.14), (.62, .83, .10), IMORK); g.box((.33, .83, -.10), (.45, .836, .04), ISTAL); g.box((.47, .83, -.10), (.59, .836, .04), ISTAL)      # bandspelare
    g.box((.06, .741, -.03), (.12, .755, .03), IMORK); g.box((.085, .755, -.005), (.095, .90, .005), ISTAL)
    g.box((-.45, .741, -.20), (-.24, .746, .10), VIT); g.box((-.20, .741, -.05), (-.185, .752, .10), P + "PolisBla")
    return g


def wb(l, lod):
    g = Geo(); RG, G = REG[l], f"SO_Skylt_Polis{l}"; r = RG["whiteboard"]; w = 1.8; h = w * r[5] / r[4]
    g.box((-w / 2 - .02, 0, 0), (w / 2 + .02, h + .04, .02), ISTAL); g.quad_uv((0, h / 2 + .02, .024), w, h, (0, 0, 1), r, G); g.box((-.4, .0, .02), (.4, .015, .08), ISTAL)
    return g


def delar():
    MOD = {}
    for l in ("Bolag", "Alko"):
        for n, (k, rows) in enumerate(D.HYLLOR.items()):
            MOD[f"SO_{l}_Vagghylla_{k}"] = lambda o, l=l, rows=rows, n=n: hylla(l, False, rows, 20 + n, o)
        MOD |= {f"SO_{l}_Gondol_Vin": lambda o, l=l: hylla(l, True, [0, 1], 31, o), f"SO_{l}_Gondol_Ol": lambda o, l=l: hylla(l, True, [3, 4], 32, o), f"SO_{l}_Ronddisk": lambda o, l=l: rund(l, o),
                f"SO_{l}_Kassa_H": lambda o, l=l: kassa(l, 1, o), f"SO_{l}_Kassa_V": lambda o, l=l: kassa(l, -1, o), f"SO_{l}_Broschyrstall": lambda o, l=l: broschyr(l, o), f"SO_{l}_Flak": lambda o, l=l: flak(l, o),
                f"SO_{l}_Skyltpelare": lambda o, l=l: pelare(l, f"SO_Skylt_{l}", REG[l]["logo"], 1.4, 1.4 * REG[l]["logo"][5] / REG[l]["logo"][4], o, P + BAL[l], 2.2)}
    for l in ("SE", "NO", "DK", "FI"):
        MOD |= {f"SO_Polis_Radiobord_{l}": lambda o, l=l: radio(l, o), f"SO_Polis_Whiteboard_{l}": lambda o, l=l: wb(l, o), f"SO_Polis_Disk_{l}": lambda o, l=l: disk(l, o), f"SO_Polis_Anslagstavla_{l}": lambda o, l=l: tavla(l, o), f"SO_Polis_Fotovagg_{l}": lambda o, l=l: foto(l, o), f"SO_Polis_Avsparrning_{l}": lambda o, l=l: sparr(l, o),
                f"SO_Polis_Flagga_{l}": lambda o, l=l: flagga(l, o), f"SO_Polis_Skyltstolpe_{l}": lambda o, l=l: pelare(l, f"SO_Skylt_Polis{l}", REG[l]["stolpe"], .84, .84 * REG[l]["stolpe"][5] / REG[l]["stolpe"][4], o, P + BAL[l], .35)}
    MOD |= dict(zip(["SO_Polis_" + n for n in D.GEMENSAMT], (brits, toa, vapen, klapp, bank, kon, forhor)))
    assert set(MOD) == set(D.PROPS), set(MOD) ^ set(D.PROPS)
    for namn, fn in MOD.items():
        g0, g1 = fn(0), fn(1)
        obs = [mesh(namn + "_LOD0", g0), mesh(namn + "_LOD1", g1)]
        lo = [min(p[k] for f in g0.f for p in f[0]) for k in range(3)]; hi = [max(p[k] for f in g0.f for p in f[0]) for k in range(3)]
        c = Geo(); bx = lambda *q, m=MSKAP: c.box(q[:3], q[3:], m)
        if "Vagghylla" in namn:
            bx(-.64, 0, 0, .64, 2.10, .46)
        elif "Gondol" in namn:
            bx(-.64, 0, -.42, .64, 1.58, .42)
        elif "Ronddisk" in namn:
            bx(-.62, 0, -.62, .62, .80, .62, m=TRA); bx(-.78, 0, -.35, .78, .42, .35, m=TRA); bx(-.35, 0, -.78, .35, .42, .78, m=TRA)
        elif "Kassa" in namn:
            s = 1 if namn.endswith("H") else -1
            for x0, x1, z0, z1 in ((-.05, .42, -1.32, 1.32), (-.42, -.05, .30, 1.32), (-.42, -.05, -1.32, -.55)):
                a, b = sorted((s * x0, s * x1)); bx(a, 0, z0, b, .87, z1)
        elif "Flagga" in namn:
            bx(-.25, -.4, -.25, .25, .15, .25, m=BET); bx(-.05, .15, -.05, .05, 8.0, .05)
        elif "stolpe" in namn or "pelare" in namn:
            bx(lo[0], lo[1], -.25, hi[0], .12, .25, m=BET); bx(lo[0], .12, -.07, hi[0], hi[1], .07)
        elif "Flak" in namn:
            bx(-.41, 0, -.61, .41, 1.10, .61, m=TRA)
        elif "Disk_" in namn:
            bx(-1, 0, -.375, 1, .78, .20, m=TRA); bx(-1, 0, .20, 1, 1.12, .26, m=TRA)
        elif "Forhor" in namn:
            bx(-.70, .70, -.40, .70, .74, .40, m=TRA)
            for x in (-.66, .61):
                bx(x, 0, -.36, x + .05, .70, .36)
        elif "Radiobord" in namn:
            bx(-.80, .72, 0, .80, .76, .75, m=TRA); bx(-.74, .76, .05, .38, 1.16, .5); bx(-.80, 0, .02, -.76, .72, .72, m=TRA); bx(.76, 0, .02, .80, .72, .72, m=TRA)
        elif "Vantbank" in namn:
            bx(-.95, 0, .07, .95, .46, .52); bx(-.95, .46, .02, .95, .90, .08)
        elif "Avsparr" in namn:
            bx(-1, .60, -.03, 1, 1.02, .03, m=VIT); bx(-.88, 0, -.3, -.82, .6, .3); bx(.82, 0, -.3, .88, .6, .3)
        else:
            bx(*lo, *hi, m=BET if "Brits" in namn else MSKAP)
        u = mesh("UTM_" + namn, c, gm); u["usage"] = "BuildingFireView"
        klart(namn, obs, [u], namn)
        INFO["props"][namn] = [round(v, 3) for v in lo + hi]


if VAD in ("hus", "allt") or VAD in D.HUS:
    for n in ([VAD] if VAD in D.HUS else D.HUS):
        hus(n)
if VAD in ("delar", "allt"):
    delar()
f = os.path.join(HERE, "modell.json"); old = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"props": {}, "hus": {}}
for k in INFO:
    old[k].update(INFO[k])
json.dump(old, open(f, "w", encoding="utf-8"), indent=1, sort_keys=True)
print("FEL", len(FEL)); [print("  FEL", e) for e in FEL]
if "--render" in argv:
    import bild
    bild.run(ALL, argv[argv.index("--render") + 1])
