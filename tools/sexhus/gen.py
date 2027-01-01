r"""De sex husen: inredningskontroller utan Workbench, material före importen, prefabar efter importen.

    python tools\sexhus\gen.py              bara planen och kontrollerna (kontroll.txt, layout.json), skriver inget i mod\
    python tools\sexhus\gen.py --mat        i egen slot FÖRE importen: FBX, texturer, alla material och kopplingarna i .xob.meta
    python tools\sexhus\gen.py --prefab     i egen slot EFTER importen: atlasmaterial, prefabar, speltest\sexhus.txt, kameralägen"""
import collections, json, math, os, re, secrets, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MOD = Path(os.environ.get("SEXHUS_MOD", ROOT / "mod/SkandinaviskaObjekt")); TMP = ROOT / ".tmp/sexhus"
sys.path[:0] = [str(HERE), str(ROOT / "tools/butik")]
import data as D, affischer, kundkorg  # noqa: E401,E402
F0, T, TP = D.F0, D.T, D.TP
INFO = json.loads((HERE / "modell.json").read_text(encoding="utf-8")); MATT = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
BND = {n: v["b"] for n, v in MATT.items()} | INFO["props"] | {"aff": [-.297, -.421, 0, .297, .421, .002]}
for _n, _g in (("RodGra", "628F12C872C483B6"), ("BlaVit", "01A1D3F2E32FD0C0")):                 # våra trasmattor, mått ur tools/gm/matt.txt
    MATT["SO_Matta_" + _n] = dict(ref=f"{{{_g}}}Prefabs/Props/Decorations/Rekvisita/SO_Matta_{_n}.et"); BND["SO_Matta_" + _n] = [-1.536, 0, -1.11, 1.656, .033, 1.101]
for _n, _b in kundkorg.MATT.items():
    MATT[_n] = dict(ref=kundkorg.ref(_n)); BND[_n] = _b
SLOT = os.environ.get("SO_SLOT", "nordic-sexhus")

MATT["SO_Flaggstang_Flagga"] = dict(ref="{78EF928BD2586A3B}Prefabs/Props/Nordic/Utemiljo/SO_Flaggstang_Flagga.et"); BND["SO_Flaggstang_Flagga"] = [-.32, -.5, -.32, .32, 10.155, .32]     # tools\\utemiljo, används som den är


def rot(x, z, yaw):
    t = math.radians(yaw); return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


def placera(h):
    ut = []
    for i, (rum, item, x, z, yaw, mode, hh) in enumerate(D.plan(h)):
        if item == "-":
            continue
        x0, y0, z0, x1, y1, z1 = b = BND["aff" if item.startswith("aff:") else item]
        if mode == "fridge":
            yaw = (yaw - 90) % 360; ax, az = x0, (z0 + z1) / 2
        else:
            ax, az = (x0 + x1) / 2, z0 if mode == "wall" else (z0 + z1) / 2
        r = rot(ax, az, yaw); ox, oz = x - r[0], z - r[1]
        if item.startswith("aff:"):
            d = rot(0, .005, yaw); ox += d[0]; oz += d[1]
        bas = 0.0 if rum == "mark" else F0
        oy = h["CEIL"] - y1 - .001 if mode == "ceil" else bas + (hh[1] - (y0 + y1) / 2 if hh[0] == "c" else hh[1]) if isinstance(hh, tuple) else bas + hh - (0 if rum == "mark" and item.startswith("SO_") else y0)
        p = [rot(a, c, yaw) for a in (x0, x1) for c in (z0, z1)]
        ut.append(dict(i=i, rum=rum, item=item, pos=[ox, oy, oz], yaw=yaw % 360, fp=[ox + min(q[0] for q in p), ox + max(q[0] for q in p), oz + min(q[1] for q in p), oz + max(q[1] for q in p)], y=[oy + y0, oy + y1]))
    return ut


def ov(a, b, m=0.0):
    return min(a[1], b[1]) - max(a[0], b[0]) > m and min(a[3], b[3]) - max(a[2], b[2]) > m


def vagglador(h, ops):
    L, X, Z = h["L"] / 2, h["L"] / 2 - T / 2, h["D"] / 2 - T / 2
    seg = [("front", "x", -Z, -L, L, T), ("back", "x", Z, -L, L, T), ("left", "z", -X, -Z, Z, T), ("right", "z", X, -Z, Z, T)] + [(*v, TP) for v in D.vaggar(h)]
    ut = []
    for n, a, c, u0, u1, th in seg:
        cur = u0
        for o in sorted((o for o in ops if o["wall"] == n and o["kind"] != "window"), key=lambda o: o["u"]) + [None]:
            e = o["u"] - o["w"] / 2 if o else u1
            if e > cur:
                ut.append([cur, e, c - th / 2, c + th / 2] if a == "x" else [c - th / 2, c + th / 2, cur, e])
            cur = o["u"] + o["w"] / 2 if o else 0
    return ut


def sving(o, m=1.42):
    """Dörrbladets svep: kvadrat på den sida som yaw pekar åt."""
    dx, dz = rot(0, 1, o["yaw"]); w = o["w"] / 2; dj = m if o["w"] < 2 else 1.40; t = (T if o["wall"] in ("front", "back", "left", "right") else TP) / 2
    if o["ax"] == "x":
        a, b = sorted((o["z"] + dz * t, o["z"] + dz * (t + dj))); return [o["x"] - w, o["x"] + w, a, b]
    a, b = sorted((o["x"] + dx * t, o["x"] + dx * (t + dj))); return [a, b, o["z"] - w, o["z"] + w]


def kontroll(namn, h):
    fel, n = [], 0; O, ops = placera(h), D.oppningar(h); X, Z = h["L"] / 2 - T, h["D"] / 2 - T
    W = vagglador(h, ops); low = [o for o in O if o["y"][0] < F0 + 1.9 and o["rum"] != "tak" and not o["item"].startswith("aff:")]
    PA = ("Computer", "PhoneTable", "Notebook", "FileOffice", "Litter", "RadioSmall", "Typewriter", "PlantRoom_03")
    for i, a in enumerate(low):
        for b in low[i + 1:]:
            n += 1
            if a["item"] == b["item"] and ("Basket" in a["item"] or "Kon" in a["item"]) and abs(a["y"][0] - b["y"][0]) > .01:
                continue
            if "Rack_01" in a["item"] and "CardboardBox_" in b["item"] or "Matta" in a["item"] + b["item"]:
                continue
            if min(a["y"][1], b["y"][1]) - max(a["y"][0], b["y"][0]) > .012 and ov(a["fp"], b["fp"], .012):
                if any(b["item"].startswith(p) for p in PA) and re.search("Disk|Desk|Dresser|TableSmall", a["item"]) and "Radio" not in a["item"]:
                    continue                                        # saker på bordsskivan: höjden kontrolleras i bild
                fel.append(f"krock {a['item']} / {b['item']} vid {b['pos'][0]:.1f} {b['pos'][2]:.1f}")
    for o in low:
        n += 1
        ute = o["rum"] in ("ute", "mark"); f = o["fp"]
        if any(ov(f, w, .015) for w in W) or (not ute and not (f[0] > -X - .015 and f[1] < X + .015 and f[2] > -Z - .015 and f[3] < Z + .015)):
            fel.append(f"{o['item']} i vägg {[round(v, 2) for v in f]}")
    for o in ops:                                                   # dörrarnas svep: inga möbler, inga väggar, inga andra svep
        if o["kind"] == "window":
            continue
        n += 1; s = sving(o); hit = [q["item"] for q in low if ov(s, q["fp"], .01) and q["y"][1] > F0 + .05] + ["vägg" for w in W if ov(s, w, .03)]
        if hit:
            fel.append(f"dörren {o['name']} slår i {hit}")
        for p in ops:
            if p is not o and p["kind"] != "window" and not p["name"].startswith("glas") and ov(s, sving(p), .02):
                fel.append(f"dörrarna {o['name']} och {p['name']} krockar")
    G, R = .05, .45; gx, gz = -h["L"] / 2 - 4, -h["D"] / 2 - 5; nx, nz = int((h["L"] + 8) / G), int((h["D"] + 9) / G)
    occ = [[False] * nz for _ in range(nx)]
    for a, b, c, d in [o["fp"] for o in low if o["y"][1] > F0 + .05] + W:
        for i in range(max(0, int((a - R - gx) / G)), min(nx, int((b + R - gx) / G) + 1)):
            for k in range(max(0, int((c - R - gz) / G)), min(nz, int((d + R - gz) / G) + 1)):
                if a - R < gx + (i + .5) * G < b + R and c - R < gz + (k + .5) * G < d + R:
                    occ[i][k] = True
    ent = next(o for o in ops if o["name"] in ("entre", "glas_L")); st = (int((ent["x"] - gx) / G), int((-h["D"] / 2 - 1.0 - gz) / G)); seen, dq = {st}, collections.deque([st])
    while dq:
        i, k = dq.popleft(); x, z = gx + i * G, gz + k * G
        if not (abs(x) < h["L"] / 2 + .1 and z < h["D"] / 2 + .1) and not (abs(x - ent["x"]) < 1.6 and z < 0):
            continue                                                # inte runt huset: allt ska nås inifrån
        for m in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
            if 0 <= m[0] < nx and 0 <= m[1] < nz and m not in seen and not occ[m[0]][m[1]]:
                seen.add(m); dq.append(m)
    s = h["sida"]
    MAL = ([("röda viner", -7.8, -3.5), ("vita viner", -7.8, .5), ("sprithyllan", -6.6, 1.5), ("ölhyllan", .1, 1.5), ("alkoholfritt", 6.4, 1.5), ("gången mellan gondolerna", -4.5, -1.0), ("kassagång", 1.8, -3.9), ("kassör 1", 4.2, -3.2), ("kassör 2", -.7, -3.2),
            ("lager", -5.5, 4), ("personalrum", 3.2, 4.2), ("pentry", 2.4, 4.3), ("WC", 7.2, 4.6)] if h["typ"] == "butik" else
           [("reception", 0, -4.8), ("bakom disken", 0, -1.6), ("kontor", -7, -3), ("förhör", 5.0, -2), ("utrustning", 9.2, -4.5), ("korridor väst", -9.5, 1), ("korridor öst", 9.5, 1), ("omklädning", -6, 4), ("personalrum", -2, 3.6), ("pentry", 1.1, 4.6),
            ("WC", 3.6, 4.6), ("arrest 1", 9.2, 4.2), ("arrest 2", 6.4, 4.2)])
    for nm, x, z in MAL:
        n += 1; c = (int((x * s - gx) / G), int((z - gz) / G))
        if not any((c[0] + a, c[1] + b) in seen for a in range(-6, 7) for b in range(-6, 7)):
            fel.append(f"ingen 90 cm gångväg till {nm}")
    for o in O:                                                     # affischer, tavlor och klockor: hel vägg och inget framför
        if not (o["item"].startswith("aff:") or re.search("Clock|Anslags|Whiteboard|Notice|WallMap|FirstAid|Mirror|Fotovagg", o["item"])):
            continue
        n += 1; f = o["fp"]; g = [f[0] - .03, f[1] + .03, f[2] - .03, f[3] + .03]
        for q in ops:
            r = [q["x"] - q["w"] / 2 - .1, q["x"] + q["w"] / 2 + .1, q["z"] - .2, q["z"] + .2] if q["ax"] == "x" else [q["x"] - .2, q["x"] + .2, q["z"] - q["w"] / 2 - .1, q["z"] + q["w"] / 2 + .1]
            if ov(g, r) and o["y"][0] < q["y"] + q["h"] + .05 and o["y"][1] > q["y"] - .05:
                fel.append(f"{o['item']} hänger över {q['name']}")
        for q in O:
            if q is not o and q["rum"] != "tak" and ov(g, q["fp"], .005) and min(q["y"][1], o["y"][1]) - max(q["y"][0], o["y"][0]) > .03:
                fel.append(f"{o['item']} skyms av {q['item']}")
        if o["y"][1] > h["CEIL"] - .02:
            fel.append(f"{o['item']} går upp i taket")
        d = rot(0, -.04, o["yaw"]); m = [(f[0] + f[1]) / 2 + d[0], (f[2] + f[3]) / 2 + d[1]]
        if "Fotovagg" not in o["item"] and not any(w[0] - .06 < m[0] < w[1] + .06 and w[2] - .06 < m[1] < w[3] + .06 for w in W):
            fel.append(f"{o['item']} hänger inte på någon vägg")
    return O, ops, sorted(set(fel)), n


HUSEN = {}; rader = []
for namn, h in D.HUS.items():
    O, ops, fel, n = kontroll(namn, h); HUSEN[namn] = (h, O, ops); rader += [f"{namn}: {n} kontroller, {len(fel)} fel, {len(O)} delar"] + ["  FEL " + f for f in fel]
print("\n".join(rader)); (HERE / "kontroll.txt").write_text("\n".join(rader) + "\n", encoding="utf-8")
(TMP / "layout.json").write_text(json.dumps({n: dict(O=v[1]) for n, v in HUSEN.items()}), encoding="utf-8")
if not {"--mat", "--prefab"} & set(sys.argv):
    raise SystemExit(1 if any("  FEL" in r for r in rader) else 0)

# ======================================================================== skrivande delen
if "SEXHUS_MOD" not in os.environ:
    _l = Path(r"Q:\Claude\wb\wb.lock"); _t = _l.read_text(encoding="utf-8", errors="replace") if _l.exists() else ""
    if not _t.startswith(SLOT + "|"):
        sys.exit("skriver bara i mod\\ med eget lås: " + (_t[:80] or "inget lås"))
sys.path.insert(0, str(ROOT.parent / "workbench-api-baseline/tools"))
from import_asset import fbx_materials, stub_xob_meta  # noqa: E402
GF = (TMP / "torr_guids.json") if "SEXHUS_MOD" in os.environ else HERE / "guids.json"
if not GF.exists() and (HERE / "guids.json").exists():
    shutil.copyfile(HERE / "guids.json", GF)
guids = json.loads(GF.read_text()) if GF.exists() else {}
AD, PD, RD, RP = D.ASSET, D.PREFAB, "Assets/Props/Decorations/Rekvisita/Data", "Prefabs/Props/Decorations/Rekvisita"
gid = lambda k: guids.setdefault(k, secrets.token_hex(8).upper())
namn_i = lambda f: re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', f.read_text(encoding="utf-8-sig")).group(1)


def put(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != t:
        p.write_text(t, encoding="utf-8", newline="\n")


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel, text, cls):
    """Skriver filen, och .meta bara om den saknas: ett GUID byts aldrig."""
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    m = MOD / (rel + ".meta"); put(MOD / rel, text)
    if m.exists():
        return namn_i(m)
    g = gid("res:" + rel)
    put(m, "\n".join(["MetaFileClass {", f' Name "{{{g}}}{rel}"', " Configurations {"] + [s for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]) for s in (f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }")] + [" }", "}", ""]))
    return f"{{{g}}}{rel}"


def spara():
    put(GF, json.dumps(guids, indent=1, sort_keys=True))


SD = "Assets/_SharedData/"
TX = {"plaster": ("9C568F5695FC2681", "A48E34C44C8B741F", "Plaster/ST_Plaster_Clean_White_01", (.686, .686, .686)), "concrete": ("029A84113517FD09", "3A423F83EC60AF97", "Concrete/ST_Concrete_Clean_01", (.425, .404, .376)),
      "granite": ("A83CB1EA60A20F84", "90E40A78B9D55D1A", "Tiles/ST_Tiles_Granite_01", (.226, .215, .196)), "metal": ("6390F3AA091C74E1", "E33A5A9E39D9E660", "Metal/ST_MetalPaint_Mate_1m", (.894, .894, .894)),
      "plates": ("EF9E8ED675E5FF37", "D7463544AC92ADA9", "Metal/ST_metal_plates_01", (.299, .294, .292)), "brick": ("63A5BA526E991FD8", "5B7D01C0B7EE4D46", "Brick/ST_Bricks_Clean_01", (.464, .317, .256)),
      "paint": ("2F62948847C4D093", "32129ACB7B31034F", "Wood/ST_WoodPlanks_01_Paint", (.7, .7, .7)), "wood": ("BC9A8DF1F2EDD684", "844236632B9A841A", "Wood/ST_WoodPlain_Clean_01", (.553, .553, .553)),
      "tegeltak": ("F7B299875A44A5A0", "CF6A22158333F73E", "Roof/ST_roofing_tiles_ceramic_02", (.216, .145, .113)), "skiffer": ("76269C3DE41F8F15", "4EFE27AF3D68DD8B", "Roof/ST_Roof_Slate_01", (.332, .332, .327))}
# önskad ytfärg före dämpningen (dampa.py halverar och trycker ihop): färgen räknas som mål / texturens medel, högst 1
MATS = {"Sockel": ("concrete", (.26, .25, .235), 1), "Betong": ("concrete", (.30, .29, .27), 1), "Stal": ("metal", (.48, .50, .51), 2), "Mork": ("metal", (.05, .053, .058), 2), "Vit": ("paint", (.62, .61, .56), 1),
        "Gron": ("metal", (.02, .19, .09), 2), "Rod": ("metal", (.42, .03, .04), 2), "Teal": ("metal", (.10, .33, .31), 2), "Orange": ("metal", (.72, .20, .03), 2), "PolisBla": ("metal", (.02, .06, .24), 2),
        "PolisSvart": ("metal", (.035, .04, .05), 2), "PolisMarin": ("metal", (.02, .03, .11), 2), "PlatBla": ("metal", (.02, .12, .36), 2), "TegelGul": ("brick", (.46, .295, .135), 1), "TegelBrun": ("brick", (.20, .115, .075), 1),
        "TegelRod": ("brick", (.36, .125, .075), 1), "PutsLjus": ("plaster", (.58, .55, .47), 1), "Trapanel": ("paint", (.40, .25, .12), 1), "PanelBrun": ("paint", (.15, .085, .05), 1), "PanelRod": ("paint", (.30, .055, .035), 1),
        "KakelVit": ("plaster", (.56, .56, .53), 1), "TakPlat": ("plates", (.055, .058, .064), 1), "TakPapp": ("concrete", (.075, .075, .075), 1), "TakSkiffer": ("skiffer", (.12, .125, .135), 1), "TakTegel": ("tegeltak", (.19, .078, .045), 1),
        "INT_Vagg": ("plaster", (.66, .64, .57), 1), "INT_Cellvagg": ("plaster", (.52, .56, .50), 1), "INT_Golv": ("granite", (.21, .20, .175), 1), "INT_Linoleum": ("plaster", (.30, .27, .20), 1), "INT_Tak": ("plaster", (.68, .68, .66), 1),
        "INT_Tra": ("wood", (.42, .29, .17), 1), "INT_Hylla": ("metal", (.62, .62, .58), 2), "INT_HyllaMork": ("metal", (.12, .12, .125), 2), "INT_Dyna": ("metal", (.06, .12, .22), 2), "INT_Plast": ("metal", (.56, .55, .50), 2),
        "INT_Plastbla": ("metal", (.05, .13, .30), 2), "INT_Skap": ("metal", (.40, .43, .44), 2), "INT_SkapDorr": ("metal", (.30, .37, .42), 2), "INT_Stal": ("metal", (.50, .51, .52), 2), "INT_Mork": ("metal", (.045, .047, .05), 2),
        "INT_Massing": ("metal", (.45, .32, .12), 2), "INT_Skiva": ("wood", (.46, .43, .38), 1)}
ATLAS = ["SO_Skylt_Bolag", "SO_Skylt_PolisSE", "SO_Skylt_Flaskor"]
for _k in "INT_HyllaMork KakelVit PanelRod PlatBla PolisMarin PolisSvart PutsLjus Rod TakPapp TakSkiffer TakTegel TegelRod Trapanel".split():
    del MATS[_k]                                            # användes bara av de borttagna husen (data.BORTTAGET)
num = lambda x: "0" if f"{x:.3f}".rstrip("0").rstrip(".") in ("-0", "") else f"{x:.3f}".rstrip("0").rstrip(".")
f3 = lambda v: " ".join(num(x) for x in v)
MODELLER = [n for h in D.HUS for n in (h, h + "_Ruin")] + D.PROPS


def emat(n):
    """Materialets text. Atlasen får sin textur först när Workbench gjort .edds.meta."""
    if n in ATLAS:
        m = MOD / AD / f"Data/{n}_BCR.edds.meta"
        return "MatPBRBasic {\n" + (f' BCRMap "{namn_i(m)}"\n' if m.exists() else "") + "}\n"
    t, mal, tile = MATS[n[8:]]; a, b, p, med = TX[t]
    return (f'MatPBRMulti {{\n Color_1 {" ".join(num(min(1, c / k)) for c, k in zip(mal, med))} 1\n BCR_1 "{{{a}}}{SD}{p}_BCR.edds"\n NMO_1 "{{{b}}}{SD}{p}_NMO.edds"\n'
            f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {tile}\n  TilingV {tile}\n }}\n Metalness_1 0\n}}\n')


if "--mat" in sys.argv:
    MATREF = {n: write(f"{AD}/Data/{n}.emat", emat(n), "EMATResourceClass") for n in ["SO_Hus6_" + k for k in MATS] + ATLAS}
    kopior = [(TMP / f"in/{n}.fbx", MOD / AD / f"{n}.fbx") for n in MODELLER] + [(TMP / f"in/Data/{n}_BCR.tif", MOD / AD / f"Data/{n}_BCR.tif") for n in ATLAS] + [(TMP / f"in/Affisch/SO_Affisch_{a}_BCR.tif", MOD / RD / f"SO_Affisch_{a}_BCR.tif") for a in affischer.A]
    for a, b in kopior:
        if not b.exists() or a.read_bytes() != b.read_bytes():
            shutil.copyfile(a, b)
    okand = set()
    for n in MODELLER:
        fbx = MOD / AD / f"{n}.fbx"; stub_xob_meta(MOD, fbx); meta = fbx.with_suffix(".xob.meta"); text = meta.read_text(encoding="utf-8"); rows = ""
        for m in fbx_materials(fbx):
            if f'SourceMaterial "{m}"' in text:
                continue
            if m.startswith("PRT_"):
                bas_, g = m.rsplit("_", 1); dst = f"{{{g}}}Assets/_SharedMaterials/Portals/{bas_}.emat"
            elif m in MATREF:
                dst = MATREF[m]
            else:
                okand.add(m) if m.startswith("SO_") else None; continue       # kolliderns ytmaterial kopplas av Workbench ur namnet
            rows += f'    MaterialAssignClass "{{{gid("ma:" + n + m)}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{dst}"\n    }}\n'
        if rows:
            if "   MaterialAssigns {\n" in text:
                text = text.replace("   MaterialAssigns {\n", "   MaterialAssigns {\n" + rows, 1)
            else:
                assert text.count("  FBXResourceClass PC {\n") == 1, n
                text = text.replace("  FBXResourceClass PC {\n", "  FBXResourceClass PC {\n   MaterialAssigns {\n" + rows + "   }\n", 1)
            put(meta, text)
    spara()
    assert not okand, okand
    print("material och kopplingar klara:", len(MODELLER), "modeller,", len(MATREF), "material"); raise SystemExit

# ------------------------------------------------------------------------ prefabar
import hier  # noqa: E402
hier.MOD = MOD
for n in ATLAS:
    t = emat(n); assert "BCRMap" in t, n; write(f"{AD}/Data/{n}.emat", t, "EMATResourceClass")
xref = lambda n: namn_i(MOD / AD / f"{n}.xob.meta")
EP = "EntityPrefabResourceClass"; REF = {n: v["ref"] for n, v in MATT.items()}
for n in D.PROPS:
    if n == "SO_Polis_Flagga_SE":                                   # den fristående flaggstången (rör sig i vinden), under det gamla namnet: issue 10
        REF[n] = write(f"{PD}/Inredning/{n}.et", f'GenericEntity : "{REF["SO_Flaggstang_Flagga"]}" {{\n ID "{gid("root:" + n)}"\n}}\n', EP); continue
    REF[n] = write(f"{PD}/Inredning/{n}.et", f'GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{\n ID "{gid("root:" + n)}"\n components {{\n  MeshObject "{{5872F0EB7FA40561}}" {{\n   Object "{xref(n)}"\n  }}\n'
                   f'  RigidBody "{{5872F0EB7DFB5A9D}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n }}\n}}\n', EP)
for a in affischer.A:
    em = write(f"{RD}/SO_Affisch_{a}.emat", f'MatPBRBasic : "{{6B8F1F3B06763CCF}}Assets/Props/Commercial/Posters/Data/Poster_motoservisnehoda02.emat" {{\n Color .80 .79 .76 1\n BCRMap "{namn_i(MOD / RD / f"SO_Affisch_{a}_BCR.edds.meta")}"\n}}\n', "EMATResourceClass")
    REF["aff:" + a] = write(f"{RP}/SO_Affisch_{a}.et", f'GenericEntity : "{{335D3C121AF1A613}}Prefabs/Props/Commercial/Posters/PosterSingle_A1.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n'
                            f'    MaterialAssignClass "{{{gid("affma:" + a)}}}" {{\n     SourceMaterial "Poster_A1_mat"\n     AssignedMaterial "{em}"\n    }}\n   }}\n  }}\n }}\n}}\n', EP)


def child(cls, prefab, key, pos, yaw, h=False, roll=0):
    hh = f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n' if h else ""
    return f'  {cls} : "{prefab}" {{\n   ID "{gid("ent:" + key)}"\n{hh}   coords {f3(pos)}\n' + (f"   angles 0 {yaw:g} {roll:g}\n" if yaw % 360 or roll else "") + "  }\n"


WP = "Prefabs/Structures/BuildingParts/"
WIN = {"130x142": ("{5264A6B356447D10}" + WP + "Windows/Win_WoodenHouse_E/Win_woodenhouse_130x142_0_B.et", .71), "130x72": ("{77FC91AED697C759}" + WP + "Windows/Win_village_e_a_130x72_2_B.et", .36),
       "90x72": ("{47133483B8582332}" + WP + "Windows/Win_village_e_a_90x72_1_B.et", .36)}
WIN["cell"] = WIN["90x72"]
DORR = {"entre": "{C97D2037C275C757}" + WP + "Doors/DoorSet_ShopModern_E_EXT_A.et", "ytter": "{96FE174FB59A3532}" + WP + "Doors/DoorSet_Village_E_01_R_EXT_ST_B_brown.et", "glas_L": "{6737D0D3B83CFBAD}" + WP + "Doors/DoorSet_Office_E_Balcony_L_SPE.et",
        "glas_R": "{F38930DC06BC7778}" + WP + "Doors/DoorSet_Office_E_Balcony_R_SPE.et"}
sys.path.insert(0, str(ROOT / "tools/celler"))
import las  # noqa: E402
DORR["cell"] = write(f"{PD}/Doors/SO_DoorSet_Cell.et", f'GenericEntity : "{las.DORR}" {{\n {{\n{las.blad(gid)} }}\n}}\n', EP)          # celldörren med lås
INRE_V = "{178CEDDE3B7B90F5}" + WP + "Doors/DoorSet_Village_E_01_L_INT_ST_B.et"      # gångjärn på andra sidan: i speglade hus stod dörren annars mot möblerna (tools\\dorrar)
INRE = "{1623DE74CC2B83E5}" + WP + "Doors/DoorSet_Village_E_01_R_INT_ST_B.et"
LOS, HREF, test, shots = {}, {}, ["# skrivs av tools\\sexhus\\gen.py. Husens egna koordinater, golv 0.16, kulans mitt 1.36."], []
for namn, (h, O, ops) in HUSEN.items():
    s = h["sida"]; k_ = namn + ":"
    for o in O:
        if o["item"] not in LOS:
            LOS[o["item"]] = hier.loose(REF[o["item"]])
    rel = f"{PD}/Furniture/{namn}_furniture_01.et"; mob = "".join(child("GenericEntity", REF[o["item"]], f"{k_}furn:{o['i']}", o["pos"], o["yaw"], LOS[o["item"]]) for o in O)
    fref = write(rel, f'GenericEntity : "{{28411B0C79460DF8}}Prefabs/Structures/Core/BuildingFurniture_base.et" {{\n ID "{gid(k_ + "furnroot")}"\n components {{\n  Hierarchy "{{{gid("hier:" + k_ + "furnroot")}}}" {{\n  }}\n }}\n {{\n{mob} }}\n}}\n', EP)
    kids = []
    for i, o in enumerate(ops):
        p, key = (o["x"], o["y"], o["z"]), f"{k_}op:{i}"
        if o["name"] == "skylt":
            y = o["y"] + 1.20; kids.append(child("GenericEntity", "{2B2276EC3CC1EF50}" + WP + "Windows/Glass_290x162/Glass_290x162.et", key + ":n", (p[0], y - .284, p[2]), 0))
            kids += [child("GenericEntity", "{1A408ACB9121A808}" + WP + "Windows/Glass_54x140/Glass_54x140.et", f"{key}:{q}", (p[0] + .744 * q, y + .875, p[2]), 0, roll=90) for q in (-1, 1)]
        elif o["kind"] == "window":
            r, up = WIN[o["name"]]; kids.append(child("Building", r, key, (p[0], p[1] + up, p[2]), o["yaw"], True))
        else:
            kids.append(child("GenericEntity", DORR["cell"] if o["name"].startswith("cell_") else DORR.get(o["name"], INRE_V if h["typ"] == "polis" and o["name"] in (("kontor", "personal") if s < 0 else ("arkiv",)) else INRE), key, p, o["yaw"]))
    kids += [child("GenericEntity", fref, k_ + "furnchild", (0, 0, 0), 0), child("GameEnvironmentProbeEntity", "{565470F7BA530E0D}Prefabs/Structures/Core/ProbeHouse_Base.et", k_ + "probe", (0, F0 + 1.8, -1.9), 0)]
    rref = write(f"{PD}/Dst/{namn}_Ruin.et", f'StaticModelEntity : "{{A7C1BCA45681EB56}}Prefabs/Structures/Core/BuildingRuin_base.et" {{\n ID "{gid(k_ + "ruin")}"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n   Object "{xref(namn + "_Ruin")}"\n  }}\n }}\n}}\n', EP)
    HREF[namn] = write(f"{PD}/{namn}.et", f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "F0DBA538AC2A0552"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{xref(namn)}"
   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid(k_ + "dst")}}}" : "{{CBF503591C054345}}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Brick_Large.ct" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{rref}"
    }}
   }}
   m_aInteriorQueryBoundingBoxes {{
    SCR_InteriorBoundingBox "{{{gid(k_ + "ibb")}}}" {{
     m_vCenter PointInfo "{{{gid(k_ + "ibbp")}}}" {{
      Offset 0 {num((F0 + h["CEIL"]) / 2)} 0
     }}
     m_vScale {num(h["L"] - 2 * T)} {num(h["CEIL"] - F0)} {num(h["D"] - 2 * T)}
    }}
   }}
  }}
 }}
 {{
{"".join(kids)} }}
}}
''', EP)
    # speltest: gång genom varje dörr, disk som stoppar, bilder, rivning
    antal = len([o for o in ops if o["kind"] != "window"]); test += [f"H {namn}.et", f"D {antal + (h['typ'] == 'butik')}"]          # butiksentrén har två blad
    for o in ops:
        if o["kind"] == "window":
            continue
        a = 1.25 if o["name"] != "wc" else .95; dx, dz = rot(0, 1, o["yaw"]); y = F0 + 1.2; q = o["x"] - (.12 if o["name"] == "glas_L" else 0) + (.12 if o["name"] == "glas_R" else 0)
        test.append(f"W dorr_{o['name']} {f3((q + dx * a, y, o['z'] + dz * a))} {f3((q - dx * a, y, o['z'] - dz * a))}")
    if h["typ"] == "butik":
        test += [f"W gang_viner {f3((-7.75 * s, 1.36, -4.6))} {f3((-7.75 * s, 1.36, 1.5))}", f"W gang_bak {f3((-7.2 * s, 1.36, 1.5))} {f3((2 * s, 1.36, 1.5))}", f"W kassagang {f3((1.8 * s, 1.36, -1.7))} {f3((1.8 * s, 1.36, -5.4))}",
                 f"X kassadisk {f3((3.2 * s, .8, -1.5))} {f3((3.2 * s, .8, -5.8))}", f"X skyltfonster {f3((-3 * s, 1.6, -9))} {f3((-3 * s, 1.6, -5.0))}"]
        C = [("ute_fram", (-13, 2.6, -19), (.55, .0, .8)), ("ute_entre", (11, 2.2, -15), (-.42, .03, .9)), ("in_butik", (7.6, 2.4, -5.0), (-.9, -.16, .42)), ("in_hyllor", (-1.2, 1.9, 1.7), (-.95, -.1, -.45)), ("in_lager", (.6, 1.9, 4.7), (-1, -.08, -.1)), ("in_personal", (4.8, 1.9, 3.6), (-.85, -.12, .45))]
    else:
        test += [f"W korridor {f3((-9.8, 1.36, 1))} {f3((9.6, 1.36, 1))}", f"X receptionsdisk {f3((0, .8, -4.6))} {f3((0, .8, -1.8))}", f"X cellfonster {f3((6.4 * s, 2.1, 4.8))} {f3((6.4 * s, 2.1, 8.0))}"]
        C = [("ute_fram", (-13, 3, -21), (.55, -.02, .8)), ("ute_entre", (7.5, 2.2, -16), (-.6, .02, .85)), ("in_reception", (-3.4, 1.85, -5.8), (.55, -.08, .8)), ("in_kontor", (-4.8, 1.95, -.5), (-.75, -.16, -.7)), ("in_utrustning", (8.2, 1.9, -.5), (.35, -.1, -1)), ("in_arrest", (10.2, 1.9, 2.4), (-.35, -.18, 1))]
    test += [f"C {n} {f3((p[0] * s, *p[1:]))} {f3((d[0] * s, *d[1:]))}" for n, p, d in C] + ["B"]
spara()
sp = (TMP / "torr_sexhus.txt") if "SEXHUS_MOD" in os.environ else ROOT / "speltest/sexhus.txt"
put(sp, riktning.speltest("\n".join(test) + "\n")); (TMP / "prefabs.json").write_text(json.dumps(dict(hus=HREF, delar={n: REF[n] for n in D.PROPS}, affischer={a: REF["aff:" + a] for a in affischer.A}), indent=1), encoding="utf-8")
print("egen Hierarchy på:", ", ".join(sorted(k for k, v in LOS.items() if v))); print(len(HREF), "hus,", len(D.PROPS), "delar,", len(affischer.A), "affischer,", len(test), "testrader")
