r"""Butiken CIPCA: inredningsplan + kontroller (utan Workbench), material, prefabs och testlager.

    python tools\butik\gen_butik.py            planen, kontrollerna och allt som går (prefabs kräver importerade .xob.meta)
    python tools\butik\gen_butik.py --layer    dessutom Worlds\SO_Test_GM_Layers\butik.layer och bildlistan (kräver .tmp\butik\site.json)
"""
import collections, json, math, re, secrets, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hier  # noqa: E402
ROOT = HERE.parent.parent
MOD = ROOT / "mod/SkandinaviskaObjekt"
TMP = ROOT / ".tmp/butik"
AD = "Assets/Structures/Commercial/Nordic/Lanthandel"
PD = "Prefabs/Structures/Commercial/Nordic"
INFO = json.loads((HERE / "lanthandel.json").read_text(encoding="utf-8"))
MATT = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
_l = Path(r"Q:\Claude\wb\wb.lock")        # skriv aldrig i den delade mod\ medan någon annan har Workbench öppet (en egen arbetskopia är fri, som i gen_bensin.py)
if ROOT == Path(r"Q:\Claude\skandinaviska objekt") and _l.exists() and "nordic-butik" not in _l.read_text(encoding="utf-8", errors="replace"):
    sys.exit("wb.lock hålls av någon annan, skriver inget: " + _l.read_text(encoding="utf-8", errors="replace")[:80])
GF = HERE / "guids.json"
guids = json.loads(GF.read_text()) if GF.exists() else {}
F0, CEIL, ZP, XS, XW, TP = (INFO[k] for k in ("F0", "CEIL", "ZP", "XS", "XW", "TP"))
XI0, XI1, ZI0, ZI1 = INFO["inner"]


def gid(k):
    return guids.setdefault(k, secrets.token_hex(8).upper())


def put(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != t:
        p.write_text(t, encoding="utf-8", newline="\n")


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel, text, guid, cls):
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    put(MOD / rel, text)
    ls = ["MetaFileClass {", f' Name "{{{guid}}}{rel}"', " Configurations {"]
    for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]):
        ls += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    put(MOD / (rel + ".meta"), "\n".join(ls + [" }", "}", ""]))
    return f"{{{guid}}}{rel}"


def num(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f3(v):
    return " ".join(num(x) for x in v)


def rot(lx, lz, yaw):
    t = math.radians(yaw)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


# ================================================================== inredningsplanen
BND = {n: v["b"] for n, v in MATT.items()} | {n: b for n, b in INFO["props"].items()}
BND["A1"] = [-.297, -.421, 0, .297, .421, .002]
BND["A3"] = [-.1485, -.21, 0, .1485, .21, .002]
import kundkorg  # noqa: E402
BND |= kundkorg.MATT
AFF = {"Midsommar": "A1", "Dansband": "A1", "Norrland": "A1", "Loppis": "A3", "Fika": "A3", "Kraftskiva": "A3", "Allemansratten": "A3"}
# stationstrådens reklam (A1): platserna är reserverade och kontrolleras, men delarna hängs upp först när prefaben finns på disk
STN = {"stn:" + n: f"Prefabs/Structures/Infrastructure/Nordic/Station/Reklam/SO_Reklam_{n}.et" for n in ("Algkaffe", "Lingona", "Polarglass")}
AFF |= {k: "A1" for k in STN}
FOTO = ("Algen", "Skargarden", "Lucia", "Blabar")            # bordstavlor, origo i underkanten
BND |= {"SO_Foto_" + n: [-.081, 0, -.045, .081, .207, .008] for n in FOTO}
S, N_, WZ, NZ = "SO_Butik_", None, ZP - TP / 2, ZP + TP / 2
PLAN = []     # (rum, möbel, x, z, yaw, läge, höjd); läge wall = baksidans mitt på väggen, free = mitten. höjd = meter över golv, ("c", h) = mitt


def add(rum, item, x, z, yaw, mode="free", h=0.0):
    PLAN.append((rum, item, x, z, yaw, mode, h))


for row, z in (("A", -4.6), ("B", -2.4), ("C", -.2)):
    for i in range(5):
        add("butik", S + "Gondol_" + row, -8.26 + 1.28 * i, z, 180 * (i % 2))
for i in range(4):
    add("butik", S + "Gondol_D", .84 + 1.28 * i, -.2, 180 * (i % 2))
for k, x, z, yaw in (("Kaffe", -2.498, -4.6, 90), ("Sill", -2.498, -2.4, 90), ("Falukorv", -2.498, -.2, 90), ("Knacke", .198, -.2, 270), ("Glass", 5.322, -.2, 90)):
    add("butik", S + "Gavel_" + k, x, z, yaw, "wall")
for i, k in enumerate("ACACAC"):
    add("butik", S + "Vagghylla_" + k, XI0, -5.8 + 1.28 * i, 90, "wall")
add("butik", S + "Vagghylla_C", -9.4, WZ, 180, "wall"); add("butik", S + "Vagghylla_A", -8.12, WZ, 180, "wall")
for x in (-3.0, -.5, 2.0):
    add("butik", S + "Mejerikyl", x, WZ, 180, "wall")
for x in (4.0, 5.28):
    add("butik", S + "Vagghylla_B", x, WZ, 180, "wall")
for x in (7.1, 9.1):
    add("butik", "CoolingBoxShop_01", x, WZ - .02, 180, "wall")
for i, k in enumerate("ABAB"):
    add("butik", S + "Fruktdisk_" + k, XI1, -5.2 + 1.2 * i, 270, "wall")
add("butik", "ScaleShop_01_white", 10.35, -.6, 270)
add("butik", "Crate_01_green", 10.35, .1, 90); add("butik", "Crate_01_red", 10.35, .1, 90, h=.226)
add("butik", "FireExtinguisher_01", 10.5, 1.2, 270)
add("butik", S + "Kassa_V", 3.0, -3.9, 0); add("butik", S + "Kassa_H", -.2, -3.9, 0)
add("butik", "ChairOld_01", 3.74, -4.0, 270); add("butik", "ChairOld_01", -.94, -4.0, 90)
add("butik", S + "Kioskhylla", 4.95, -3.9, 270, "wall")
add("butik", "SO_Kundkorg_Stall_Rod", 7.36, ZI0 + .012, 0, "wall")      # korgställ mot väggen intill entrén; spelets staplade korgar flimrade (ärende 53)
add("butik", "-", 0, 0, 0); add("butik", "-", 0, 0, 0)                 # två borttagna korgar: möblernas ID följer ordningen
add("butik", "NewspaperStand_01", 1.95, -6.48, 0); add("butik", "NewspaperStand_01", 2.6, -6.48, 0)
add("butik", "Pallet_01", 7.0, -1.2, 0); add("butik", "CardboardBoxStack_01", 7.0, -1.5, 0, h=.142); add("butik", "CardboardBox_03", 7.0, -.82, 90, h=.142)
for n, z in (("Midsommar", -4.6), ("Dansband", -2.2)):
    add("butik", "aff:" + n, XI1, z, 270, "wall", ("c", 2.15))
for n, z, h in (("Lingona", -5.8, 2.15), ("Algkaffe", -1.0, 2.3), ("Polarglass", 2.0, 2.3)):
    add("butik", "aff:stn:" + n, XI1, z, 270, "wall", ("c", h))
add("butik", "aff:Loppis", XI1, .75, 270, "wall", ("c", 1.6)); add("butik", "aff:Fika", 3.55, ZI0, 0, "wall", ("c", 1.6))
add("butik", "ClockWall_01", 3.55, ZI0, 0, "wall", ("c", 2.5))
for x in (-9, -6, -3, 0, 3, 6, 9):
    for z in (-5.7, -3.4, -1.3, 1.2):
        add("tak", "LampFluorescent_02", x, z, 0, "ceil")
# lager
for x, z, y in ((-9.3, ZI1, 180), (-6.7, ZI1, 180), (-8.6, NZ, 0), (-1.9, NZ, 0)):
    add("lager", "Rack_01_Long", x, z, y, "wall")
add("lager", "Pallet_01", -10.2, 4.7, 0); add("lager", "CardboardBoxStack_01", -10.2, 4.45, 0, h=.142); add("lager", "CardboardBox_05", -10.2, 5.08, 90, h=.142)
add("lager", "PalletJack_01", .45, 3.85, 0)
add("lager", "Crate_01_yellow", -.35, 6.4, 0); add("lager", "Crate_01_white", -.35, 6.4, 0, h=.226); add("lager", "Crate_01_red", -.35, 6.4, 0, h=.452)
for x in (-9, -5.6, -2.0):
    add("tak", "LampFluorescent_01", x, 4.8, 0, "ceil")
# personalrum + kontor
add("personal", "Kitchen_02", 6.4, NZ, 0, "wall"); add("personal", "Fridge_01", 4.92, NZ, 0, "fridge")
add("personal", "TableKitchen_01", 4.6, 6.05, 0)
add("personal", "ChairOld_01", 3.62, 6.05, 90); add("personal", "ChairOld_01", 5.58, 6.05, 270); add("personal", "ChairOld_01", 4.6, 5.32, 0)
add("personal", "Desk_01_short", 2.1, NZ, 0, "wall"); add("personal", "ChairOld_01", 2.1, 4.0, 180)
for n, x, z, yaw, h in (("Algen", 1.42, NZ + .16, 12, .906), ("Skargarden", 1.68, NZ + .13, 0, .906), ("Lucia", 2.78, NZ + .16, 348, .906),
                        ("Blabar", 5.62, NZ + .13, 0, 1.018)):       # skrivbordet, köksbänkens fria ände (hon är åt andra hållet)
    add("personal", "SO_Foto_" + n, x, z, yaw, h=h)
add("personal", "CoatRack_01", 7.65, 4.25, 0)
add("personal", "FirstAidBox_01", 3.7, NZ, 0, "wall", ("c", 1.5)); add("personal", "aff:Kraftskiva", 3.2, NZ, 0, "wall", ("c", 1.6))
add("personal", "aff:Allemansratten", XS + TP / 2, 3.9, 90, "wall", ("c", 1.6))
add("tak", "LampFluorescent_01", 3, 4.7, 0, "ceil"); add("tak", "LampFluorescent_01", 6, 4.7, 0, "ceil")
# WC
add("wc", "Toilet_02", XI1, 5.8, 270, "wall"); add("wc", "Sink_01", 9.6, NZ, 0, "wall", ("abs", 0)); add("wc", "MirrorBathroom_01", 9.6, NZ, 0, "wall", ("c", 1.65))
add("wc", "Bucket_01", 8.4, 3.25, 0); add("wc", "TrashBin_02", 10.35, 3.35, 270)
add("tak", "LampFluorescent_01", 9.4, 4.7, 0, "ceil")
# ute (mark = 0, planet framför entrén = F0)
for i in range(4):
    add("ute", "ShoppingCart_01", 2.35 + .3 * i, -7.35, 90)
add("ute", "TrashBin_02", 8.75, -7.45, 180)
add("mark", "BenchStreet_01_green", -4.2, -7.6, 180)
add("ute", "Crate_01_green", -4.6, 7.4, 0); add("ute", "Crate_01_yellow", -4.6, 7.4, 0, h=.226); add("ute", "Pallet_01", -4.6, 8.3, 0)
RACK = HERE / "rack.json"       # hyllplanens höjder, uppmätta i Workbench: lådor på ställagen
if RACK.exists():
    import random
    R = random.Random(4)
    lv = json.loads(RACK.read_text())
    for cx, wz, yaw in ((-9.3, ZI1, 180), (-6.7, ZI1, 180), (-8.6, NZ, 0), (-1.9, NZ, 0)):
        for y in lv:
            for dx in (-.85, -.3, .3, .85):
                if R.random() < .72:
                    add("lager", R.choice(["CardboardBox_01", "CardboardBox_02", "CardboardBox_05", "CardboardBox_07"]), cx + dx,
                        wz + (.38 if yaw == 0 else -.38), R.choice([0, 180]) + R.uniform(-5, 5), h=y)

for x in (7.0995, 9.0995):       # varorna i kyldiskarna, samma origo som disken. Sist i planen: möblernas ID följer ordningen
    add("butik", S + "Frysvaror", x, 2.138, 180, h=BND[S + "Frysvaror"][1])

OUTP = []
for i, (rum, item, x, z, yaw, mode, h) in enumerate(PLAN):
    if item == "-":
        continue
    b = BND[AFF[item[4:]] if item.startswith("aff:") else item]
    x0, y0, z0, x1, y1, z1 = b
    if mode == "fridge":                 # dörren är lokal +X
        yaw = (yaw - 90) % 360
        ax, az = x0, (z0 + z1) / 2
    elif mode == "wall":
        ax, az = (x0 + x1) / 2, z0
    else:
        ax, az = (x0 + x1) / 2, (z0 + z1) / 2
    rx, rz = rot(ax, az, yaw)
    ox, oz = x - rx, z - rz
    if item.startswith("aff:"):
        d = rot(0, .005, yaw); ox += d[0]; oz += d[1]
    base = 0.0 if rum == "mark" else F0
    if mode == "ceil":
        oy = CEIL - y1 - .001
    elif isinstance(h, tuple):
        oy = base + (h[1] - (y0 + y1) / 2 if h[0] == "c" else h[1])
    else:
        oy = base + h - y0
    pts = [rot(a, c, yaw) for a in (x0, x1) for c in (z0, z1)]
    fp = [ox + min(p[0] for p in pts), ox + max(p[0] for p in pts), oz + min(p[1] for p in pts), oz + max(p[1] for p in pts)]
    OUTP.append(dict(i=i, rum=rum, item=item, pos=[ox, oy, oz], yaw=yaw % 360, fp=fp, y=[oy + y0, oy + y1], b=b))
(HERE / "layout.json").write_text(json.dumps(OUTP, indent=0), encoding="utf-8")

# ================================================================== kontroller
rep = []
low = [o for o in OUTP if o["y"][0] < F0 + 1.9 and o["rum"] != "tak" and not o["item"].startswith("aff:")]
for i, a in enumerate(low):
    for b in low[i + 1:]:
        if "Cart" in a["item"] and "Cart" in b["item"] or "Basket" in a["item"] and "Basket" in b["item"]:
            continue
        if a["item"] == "Rack_01_Long" and "CardboardBox_" in b["item"]:      # lådor på uppmätta hyllplan
            continue
        if a["item"] == "CoolingBoxShop_01" and "Frysvaror" in b["item"]:     # varorna ligger i disken
            continue
        if a["item"] == "Kitchen_02" and "SO_Foto_" in b["item"]:       # står på bänken (1,018 m, uppmätt), under överskåpen
            continue
        ov = [min(a["fp"][1], b["fp"][1]) - max(a["fp"][0], b["fp"][0]), min(a["fp"][3], b["fp"][3]) - max(a["fp"][2], b["fp"][2]),
              min(a["y"][1], b["y"][1]) - max(a["y"][0], b["y"][0])]
        if min(ov) > .012:
            rep.append((f"krock {a['item']} / {b['item']} {[round(v, 2) for v in ov]} vid {a['pos'][0]:.1f} {a['pos'][2]:.1f}", False))
rep.append(("inga möbler i varandra", not rep))
walls = []            # väggar som lådor i plan, dörrar är hål
OPS = INFO["openings"]


def wseg(axis, c, th, u0, u1, name):
    cur = u0
    for o in sorted((o for o in OPS if o["wall"] == name and o["kind"] != "window"), key=lambda o: o["x"] if axis == "x" else o["z"]):
        u = o["x"] if axis == "x" else o["z"]
        walls.append((cur, u - o["w"] / 2, c - th / 2, c + th / 2) if axis == "x" else (c - th / 2, c + th / 2, cur, u - o["w"] / 2))
        cur = u + o["w"] / 2
    walls.append((cur, u1, c - th / 2, c + th / 2) if axis == "x" else (c - th / 2, c + th / 2, cur, u1))


wseg("x", -6.85, .3, -11, 11, "front"); wseg("x", 6.85, .3, -11, 11, "back"); wseg("x", ZP, TP, XI0, XI1, "part")
wseg("z", XS, TP, ZP, ZI1, "xs"); wseg("z", XW, TP, ZP, ZI1, "xw")
walls += [(-11, -10.7, -7, 7), (10.7, 11, -7, 7)]
for o in low:
    if o["rum"] in ("butik", "lager", "personal", "wc"):
        f = o["fp"]
        ok = f[0] > XI0 - .012 and f[1] < XI1 + .012 and f[2] > ZI0 - .012 and f[3] < ZI1 + .012 and \
            all(min(f[1], w[1]) - max(f[0], w[0]) < .015 or min(f[3], w[3]) - max(f[2], w[2]) < .015 for w in walls)
        if not ok:
            rep.append((f"{o['item']} i vägg {[round(v, 2) for v in f]}", False))
posts = [(2.75, 2.87, -9.08, -8.96), (8.13, 8.25, -9.08, -8.96)]
obst = [o["fp"] for o in low] + walls + posts
G, RAD, GX, GZ = .05, .45, -11.5, -11.0
NX, NZZ = int(23 / G), int(21 / G)
occ = [[False] * NZZ for _ in range(NX)]
for a, b, c, d in obst:
    for i in range(max(0, int((a - RAD - GX) / G)), min(NX, int((b + RAD - GX) / G) + 1)):
        for k in range(max(0, int((c - RAD - GZ) / G)), min(NZZ, int((d + RAD - GZ) / G) + 1)):
            if a - RAD < GX + (i + .5) * G < b + RAD and c - RAD < GZ + (k + .5) * G < d + RAD:
                occ[i][k] = True
seen = set(); st = (int((5.5 - GX) / G), int((-8.0 - GZ) / G)); dq = collections.deque([st]); seen.add(st)
while dq:
    i, k = dq.popleft()
    if GX + i * G < 1.9 and GZ + k * G < -7 or GZ + k * G > 7.2:      # inte runt huset: allt ska nås inifrån
        continue
    for di, dk in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (i + di, k + dk)
        if 0 <= n[0] < NX and 0 <= n[1] < NZZ and n not in seen and not occ[n[0]][n[1]]:
            seen.add(n); dq.append(n)
for nm, x, z in (("entréhall", 6, -5.5), ("frukt", 9.1, -3.4), ("frysar", 8.1, 1.1), ("bröd", 4.6, 1.3), ("mejeri", -1, 1.1), ("gång 1", -6, -5.8),
                 ("gång 2", -6, -3.5), ("gång 3", -6, -1.3), ("gång 4", -7, 1.1), ("väggång väst", -9.55, -2), ("kassagång", 1.4, -4), ("kassör 1", 4.15, -3.0),
                 ("kassör 2", -1.2, -3.0), ("utgång efter kassan", 1.4, -5.75), ("lager", -7, 4.8), ("varuintag", -3, 6), ("personalrum", 3.2, 4.6), ("pentry", 6.4, 4.4),
                 ("skrivbord", 3.3, 4.3), ("WC", 9.2, 4.3), ("toalett", 9.4, 5.4)):
    c = (int((x - GX) / G), int((z - GZ) / G))
    rep.append((f"90 cm gångväg från entrén till {nm}", any((c[0] + a, c[1] + b) in seen for a in range(-4, 5) for b in range(-4, 5))))
sw = {"entré utåt": (4.15, 6.85, -8.4, -7), "varuintag utåt": (-3.71, -2.29, 7, 8.42), "lagerdörr": (-6.21, -4.79, ZP + .06, ZP + 1.48),
      "personaldörr": (XS + .06, XS + 1.48, 4.89, 6.31), "WC-dörr": (XW + .06, XW + 1.48, 4.89, 6.31)}
for nm, r in sw.items():
    rep.append((f"slagyta fri: {nm}", not any(min(r[1], o[1]) - max(r[0], o[0]) > 0 and min(r[3], o[3]) - max(r[2], o[2]) > 0 for o in [o["fp"] for o in low] + posts)))
for o in OUTP:
    if o["item"].startswith("aff:"):
        f = o["fp"]; hit = []
        for q in OPS:
            ax = q["wall"] in ("front", "back", "part")
            c, u = (q["z"], q["x"]) if ax else (q["x"], q["z"])
            a, b, e, g = (f[2], f[3], f[0], f[1]) if ax else (f[0], f[1], f[2], f[3])
            if abs(c - (a + b) / 2) < .4 and b - a < .1 and e < u + q["w"] / 2 + .15 and g > u - q["w"] / 2 - .15:
                hit.append(q["name"])
        hid = [p["item"] for p in low if min(p["fp"][1], f[1] + .02) - max(p["fp"][0], f[0] - .02) > .01 and min(p["fp"][3], f[3] + .02) - max(p["fp"][2], f[2] - .02) > .01
               and p["y"][1] > o["y"][0] + .03 and p["y"][0] < o["y"][1]]
        rep.append((f"{o['item']} på hel och fri vägg {hit} {hid}", not hit and not hid))
boxes = []           # reklamen i själva byggnaden: hel vägg, ingen möbel framför, inget ovanpå annat
for o in OUTP:
    if o["item"].startswith("aff:") or "Clock" in o["item"]:
        boxes.append((o["item"], o["fp"], o["y"]))
for namn, x, y, z, w, h, n, sida in INFO["ads"]:
    f = [x - w / 2, x + w / 2, z - .02, z + .02] if n[2] else [x - .02, x + .02, z - w / 2, z + w / 2]
    yy = [y - h / 2, y + h / 2]; hit = []
    for q in OPS:
        ax = q["wall"] in ("front", "back", "part")
        if ax != bool(n[2]) or abs((z if ax else x) - (q["z"] if ax else q["x"])) > .4:
            continue
        c, u = (x, q["x"]) if ax else (z, q["z"])
        if abs(c - u) < (w + q["w"]) / 2 + .149 and yy[0] < q["y"] + q["h"] + .149 and yy[1] > q["y"] - .149:
            hit.append(q["name"])
    g = [f[0] + min(0, n[0]) * .25, f[1] + max(0, n[0]) * .25, f[2] + min(0, n[2]) * .25, f[3] + max(0, n[2]) * .25]
    for nm, p, py in boxes + [(o["item"], o["fp"], o["y"]) for o in OUTP if o["rum"] != "tak" and not o["item"].startswith("aff:")]:
        if min(p[1], g[1]) - max(p[0], g[0]) > .01 and min(p[3], g[3]) - max(p[2], g[2]) > .01 and min(py[1], yy[1]) - max(py[0], yy[0]) > .02:
            hit.append(nm)
    if sida == "in" and yy[1] > CEIL - .03:
        hit.append("taket")
    rep.append((f"reklam {namn} {sida} {hit}", not hit)); boxes.append(("reklam " + namn, f, yy))
af = [o for o in OUTP if o["item"].startswith("aff:")]
for i, a in enumerate(af):
    for b in af[i + 1:]:
        if min(a["fp"][1], b["fp"][1]) - max(a["fp"][0], b["fp"][0]) > 0 and min(a["fp"][3], b["fp"][3]) - max(a["fp"][2], b["fp"][2]) > -.05 and min(a["y"][1], b["y"][1]) - max(a["y"][0], b["y"][0]) > -.05:
            rep.append((f"affischer för tätt: {a['item']} / {b['item']}", False))
bad = [r for r in rep if not r[1]]
(HERE / "framkomlighet.txt").write_text("\n".join(("OK  " if ok else "FEL ") + t for t, ok in rep) + "\n", encoding="utf-8")
print(f"kontroller {len(rep) - len(bad)}/{len(rep)} OK, {len(OUTP)} inredningsdelar")
for r in bad:
    print("  FEL", r[0])

# ================================================================== material (kräver import)
xm = MOD / AD / "SO_Lanthandel_01.xob.meta"
if not xm.exists():
    GF.write_text(json.dumps(guids, indent=1, sort_keys=True)); print("inte importerad än: bara planen"); sys.exit()
EG = {}
for f in (MOD / AD).glob("*.xob.meta"):
    for g, n in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + AD + r'/Data/(\w+)\.emat"', f.read_text(encoding="utf-8")):
        assert EG.setdefault(n, g) == g, (n, g, EG[n])
SD = "Assets/_SharedData/"
TX = {"plaster": ("{9C568F5695FC2681}Plaster/ST_Plaster_Clean_White_01_BCR", "{A48E34C44C8B741F}Plaster/ST_Plaster_Clean_White_01_NMO"),
      "concrete": ("{029A84113517FD09}Concrete/ST_Concrete_Clean_01_BCR", "{3A423F83EC60AF97}Concrete/ST_Concrete_Clean_01_NMO"),
      "granite": ("{A83CB1EA60A20F84}Tiles/ST_Tiles_Granite_01_BCR", "{90E40A78B9D55D1A}Tiles/ST_Tiles_Granite_01_NMO"),
      "metal": ("{6390F3AA091C74E1}Metal/ST_MetalPaint_Mate_1m_BCR", "{E33A5A9E39D9E660}Metal/ST_MetalPaint_Mate_1m_NMO"),
      "plates": ("{EF9E8ED675E5FF37}Metal/ST_metal_plates_01_BCR", "{D7463544AC92ADA9}Metal/ST_metal_plates_01_NMO"),
      "brick": ("{63A5BA526E991FD8}Brick/ST_Bricks_Clean_01_BCR", "{5B7D01C0B7EE4D46}Brick/ST_Bricks_Clean_01_NMO"),
      "paint": ("{2F62948847C4D093}Wood/ST_WoodPlanks_01_Paint_BCR", "{32129ACB7B31034F}Wood/ST_WoodPlanks_01_NMO"),
      "wood": ("{BC9A8DF1F2EDD684}Wood/ST_WoodPlain_Clean_01_BCR", "{844236632B9A841A}Wood/ST_WoodPlain_Clean_01_NMO")}
MATS = {"Tegel": ("brick", "1 0.82 0.52 1", 1, 0), "Sockel": ("concrete", "0.62 0.61 0.58 1", 1, 0), "Vit": ("plaster", "1 1 1 1", 1, 0),
        "Tak": ("plates", "0.16 0.17 0.19 1", 1, 0), "Innervagg": ("plaster", "0.8 0.77 0.68 1", 1, 0), "Golv": ("granite", "0.92 0.9 0.85 1", 1, 0),
        "Betong": ("concrete", "0.72 0.71 0.69 1", 1, 0), "Mork": ("metal", "0.09 0.1 0.11 1", 2, 0), "Panel": ("paint", "0.93 0.93 0.9 1", 1, 0),
        "Gron": ("metal", "0.03 0.14 0.07 1", 2, 0), "Rod": ("metal", "0.45 0.02 0.025 1", 2, 0), "Hylla": ("metal", "0.74 0.7 0.61 1", 2, 0), "Tra": ("wood", "0.8 0.6 0.4 1", 1, 0),
        "Stal": ("metal", "0.55 0.57 0.58 1", 2, 0)}
for n, g in sorted(EG.items()):
    k = n.replace("SO_Butik_", "")
    if k in MATS:
        t, col, tile, met = MATS[k]
        ref = ['{%s}%s%s.edds' % (s[1:17], SD, s[18:]) for s in TX[t]]
        body = (f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{ref[0]}"\n NMO_1 "{ref[1]}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + k)}}}" {{\n'
                f'  TilingU {tile}\n  TilingV {tile}\n }}\n Metalness_1 {met}\n}}\n')
    else:                                       # Varor, Skylt: egna atlaser. Kör tools\ljus\dampa.py efteråt: här skrivs de odämpade
        em = (MOD / AD / f"Data/{n}_BCR.edds.meta").read_text(encoding="utf-8")
        tg = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', em).group(1)
        body = f'MatPBRBasic {{\n BCRMap "{tg}"\n}}\n'
    write(f"{AD}/Data/{n}.emat", body, g, "EMATResourceClass")


def xref(name):
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / AD / f"{name}.xob.meta").read_text(encoding="utf-8")).group(1)


# ================================================================== prefabs
def child(cls, prefab, key, pos, yaw, hier=False):
    """hier: egen Hierarchy, annars hänger barnet kvar i luften när huset rivs (se hier.py). Aldrig på prefabs som redan ärver en."""
    h = f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n' if hier else ""
    s = f'  {cls} : "{prefab}" {{\n   ID "{gid("ent:" + key)}"\n{h}   coords {f3(pos)}\n'
    return s + (f"   angles 0 {yaw:g} 0\n" if yaw % 360 else "") + "  }\n"


REF = {n: v["ref"] for n, v in MATT.items()} | {n: kundkorg.ref(n) for n in kundkorg.MATT}
for n in INFO["props"]:
    rel = f"{PD}/Inredning/{n}.et"
    REF[n] = write(rel, f'''GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{
 ID "{gid("root:" + n)}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object "{xref(n)}"
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   ModelGeometry 1
   Static 1
  }}
 }}
}}
''', gid("res:" + rel), "EntityPrefabResourceClass")
for a in AFF:
    mf = MOD / ((STN[a] if a in STN else f"Prefabs/Props/Decorations/Rekvisita/SO_Affisch_{a}.et") + ".meta")
    if a in STN and not mf.exists():
        print("väntar på prefab:", a); continue
    m = mf.read_text(encoding="utf-8")
    REF["aff:" + a] = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', m).group(1)
for n in FOTO:
    m = (MOD / f"Prefabs/Props/Decorations/Rekvisita/SO_Foto_{n}.et.meta").read_text(encoding="utf-8")
    REF["SO_Foto_" + n] = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', m).group(1)
assert all(o["item"] in REF or "stn:" in o["item"] for o in OUTP)
LOS = {o["item"]: hier.loose(REF[o["item"]]) for o in OUTP if o["item"] in REF}
print("egen Hierarchy på:", ", ".join(sorted(k for k, v in LOS.items() if v)))
furn = "".join(child("GenericEntity", REF[o["item"]], f"furn:{o['i']}", o["pos"], o["yaw"], LOS[o["item"]]) for o in OUTP if o["item"] in REF)
rel = f"{PD}/Furniture/SO_Lanthandel_01_furniture_01.et"
fref = write(rel, 'GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n ID "%s"\n components {\n  Hierarchy "{%s}" {\n  }\n }\n {\n%s }\n}\n' % (gid("ent:furnroot"), gid("hier:furnroot"), furn),
             gid("res:" + rel), "EntityPrefabResourceClass")
WP = "Prefabs/Structures/BuildingParts/"
WIN = {"skylt": ("{4E4C59F2CFB726B0}" + WP + "Windows/Win_ShopModern_E_A_305x240_1_B.et", 1.20 - .0215),
       "130x142": ("{5264A6B356447D10}" + WP + "Windows/Win_WoodenHouse_E/Win_woodenhouse_130x142_0_B.et", .71),
       "130x72": ("{77FC91AED697C759}" + WP + "Windows/Win_village_e_a_130x72_2_B.et", .36),
       "90x72": ("{47133483B8582332}" + WP + "Windows/Win_village_e_a_90x72_1_B.et", .36)}
DOOR = {"entre": "{C97D2037C275C757}" + WP + "Doors/DoorSet_ShopModern_E_EXT_A.et",
        "varuintag": "{96FE174FB59A3532}" + WP + "Doors/DoorSet_Village_E_01_R_EXT_ST_B_brown.et"}
INTD = "{1623DE74CC2B83E5}" + WP + "Doors/DoorSet_Village_E_01_R_INT_ST_B.et"
kids = []
DJ = json.loads((HERE / "dorr.json").read_text()) if (HERE / "dorr.json").exists() else {}
_v, _s = (next((v for k, v in DJ.items() if t in k), 1) for t in ("Village", "ShopModern"))
SHOP_FLIP = _v * _s < 0          # butiksdörren slår åt andra hållet än bydörren (som slår mot +Z)
print("butiksdörren vänds" if SHOP_FLIP else "butiksdörren som bydörren (+Z)", DJ)
for i, o in enumerate(OPS):
    if o["name"] == "entre" and SHOP_FLIP:
        o = dict(o, yaw=(o["yaw"] + 180) % 360)
    if o["name"] == "skylt":          # karmen finns i modellen; glasen ärver redan en Hierarchy
        y = o["y"] + 1.20
        kids.append(child("GenericEntity", "{2B2276EC3CC1EF50}" + WP + "Windows/Glass_290x162/Glass_290x162.et", f"op:{i}:n", (o["x"], y - .284, o["z"]), 0))
        for s_ in (-1, 1):
            g = child("GenericEntity", "{1A408ACB9121A808}" + WP + "Windows/Glass_54x140/Glass_54x140.et", f"op:{i}:{s_}", (o["x"] + .744 * s_, y + .875, o["z"]), 0)
            assert g.endswith("\n  }\n"); kids.append(g[:-5] + "\n   angles 0 0 90\n  }\n")
    elif o["kind"] == "window":
        p, up = WIN[o["name"]]
        kids.append(child("Building", p, f"op:{i}", (o["x"], o["y"] + up, o["z"]), o["yaw"], True))
    else:
        kids.append(child("GenericEntity", DOOR.get(o["name"], INTD), f"op:{i}", (o["x"], o["y"], o["z"]), o["yaw"]))
kids.append(child("GenericEntity", fref, "furnchild", (0, 0, 0), 0))
kids.append(child("GameEnvironmentProbeEntity", "{565470F7BA530E0D}Prefabs/Structures/Core/ProbeHouse_Base.et", "probe1", (0, F0 + 1.8, -1.9), 0))
rrel = f"{PD}/Dst/SO_Lanthandel_01_Ruin.et"
rref = write(rrel, f'''StaticModelEntity : "{{A7C1BCA45681EB56}}Prefabs/Structures/Core/BuildingRuin_base.et" {{
 ID "{gid("root:ruin")}"
 components {{
  MeshObject "{{5CAE9B8B9983D35F}}" {{
   Object "{xref("SO_Lanthandel_01_Ruin")}"
  }}
 }}
}}
''', gid("res:" + rrel), "EntityPrefabResourceClass")
brel = f"{PD}/SO_Lanthandel_01.et"
bref = write(brel, f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "F0DBA538AC2A0552"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{xref("SO_Lanthandel_01")}"
   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:dst")}}}" : "{{CBF503591C054345}}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Brick_Large.ct" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{rref}"
    }}
   }}
   m_aInteriorQueryBoundingBoxes {{
    SCR_InteriorBoundingBox "{{{gid("ibb")}}}" {{
     m_vCenter PointInfo "{{{gid("ibbp")}}}" {{
      Offset 0 {num((F0 + CEIL) / 2)} 0
     }}
     m_vScale 21.4 {num(CEIL - F0)} 13.4
    }}
   }}
  }}
 }}
 {{
{"".join(kids)} }}
}}
''', gid("res:" + brel), "EntityPrefabResourceClass")
print(bref); print(rref)
GF.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")

if "--layer" in sys.argv:
    s = json.loads((TMP / "site.json").read_text())
    (hx, hz, hy), (rx, rz, ry) = s["hus"], s["ruin"]
    put(MOD / "Worlds/SO_Test_GM_Layers/butik.layer", riktning.lager(
        f'SCR_DestructibleBuildingEntity SO_BU_Lanthandel : "{bref}" {{\n coords {hx} 0 {hz}\n}}\nStaticModelEntity SO_BU_Ruin : "{rref}" {{\n coords {rx} {ry} {rz}\n}}\n'))
    SH = [("ute_entre", (3.5, 1.9, -21), (0, .02, 1)), ("ute_snett", (17, 4.5, -17), (-.72, -.12, .7)), ("ute_vast", (-19, 3, -11), (.85, -.02, .5)),
          ("ute_bak", (-13, 3.2, 17), (.6, -.08, -.8)), ("ute_langt", (30, 9, -115), (-.25, -.04, 1)), ("entre_nara", (8.0, 1.75, -11.5), (-.45, .06, 1)),
          ("in_entre", (5.6, 1.8, -6.2), (.12, -.06, 1)), ("in_kassa", (1.4, 1.8, .9), (.12, -.12, -1)), ("in_gang", (-2.1, 1.75, -3.5), (-1, -.08, -.03)),
          ("in_mejeri", (1.0, 1.75, .75), (-.6, -.1, .8)), ("in_frukt", (6.6, 1.8, -3.4), (1, -.14, -.05)), ("in_ostvagg", (4.6, 1.9, -1.6), (1, .03, .12)), ("in_gavlar", (1.2, 1.8, -2.3), (-1, -.07, 0)), ("in_brod", (3.2, 1.8, -1.3), (.2, .06, 1)), ("in_oversikt", (9.8, 3.2, 1.2), (-1, -.3, -.62)),
          ("in_lager", (.3, 1.8, 5.8), (-1, -.06, -.12)), ("in_personal", (1.6, 1.8, 6.2), (.85, -.12, -.5)), ("in_wc", (8.5, 1.8, 6.3), (.75, -.25, -.6))]
    ls = [f"{n}|{f3((hx + p[0], hy + p[1], hz + p[2]))}|{f3(d)}" for n, p, d in SH]
    ls.append(f"ruin|{f3((rx + 14, ry + 6, rz - 17))}|-.62 -.28 .75")
    (TMP / "shots.txt").write_text("\n".join(ls) + "\n", encoding="utf-8")
    # speltest: gångprov genom dörrarna, bilder, rivning. Lägen lokalt mot huset.
    pt = ["W entre 5.5 1.15 -9.0 5.5 1.15 -5.6", "W lager -5.5 1.15 2.0 -5.5 1.15 3.9", "W varuintag -3 1.15 5.9 -3 1.15 8.7",
          "W personal .2 1.15 5.6 2.0 1.15 5.6", "W wc 7.2 1.15 5.6 9.0 1.15 5.6"]
    pick = ["ute_entre", "in_entre", "in_kassa", "in_gang", "in_mejeri", "in_lager", "in_personal", "ute_snett"]
    pt += [f"C {n} {f3(p)} {f3(d)}" for k in pick for n, p, d in SH if n == k] + ["B"]
    (TMP / "butiktest.txt").write_text(riktning.speltest("H SO_Lanthandel_01.et\n" + "\n".join(pt) + "\n").split("\n", 1)[1], encoding="utf-8")
    print("lager, bildlista och speltest skrivna")
