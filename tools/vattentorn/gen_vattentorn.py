r"""Vattentornen: material, inredning, prefabs, lager, bildlista och speltestlista. Läser .tmp/vattentorn/<svamp|tegel>.json och matt.json.

    python tools\vattentorn\gen_vattentorn.py        (utan .xob.meta: bara kontrollerna)

Skriver bara ändrade filer, med oförändrade GUID, under tools\vattentorn\, mod\...\Industrial\Nordic\Vattentorn\
och Worlds\SO_Test_GM_Layers\vattentorn.layer.
"""
import collections
import json
import os
import math
import re
import secrets
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = Path(os.environ.get("VTORN_MOD") or ROOT / "mod" / "SkandinaviskaObjekt")      # VTORN_MOD: torrkörning mot en kopia
TMP = ROOT / ".tmp" / "vattentorn"
AS = "Assets/Structures/Industrial/Nordic/Vattentorn"
PF = "Prefabs/Structures/Industrial/Nordic/Vattentorn"
GF = HERE / "guids.json"
guids = json.loads(GF.read_text(encoding="utf-8")) if GF.exists() else {}
M = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def gid(k):
    return guids.setdefault(k, secrets.token_hex(8).upper())


def put_file(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8", newline="\n")


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402


def write(rel, text, cls, guid=None):
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    guid = guid or gid("res:" + rel)
    cfg = "".join(f"  {cls} {p}{'' if i == 0 else ' : PC'} {{\n  }}\n" for i, p in
                  enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]))
    put_file(MOD / rel, text)
    put_file(MOD / (rel + ".meta"), f'MetaFileClass {{\n Name "{{{guid}}}{rel}"\n Configurations {{\n{cfg} }}\n}}\n')
    return f"{{{guid}}}{rel}"


def num(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


LOS = {}


def losgor(ref):
    """Samma regel som radhusen (NOTES.md): barnet behöver en egen Hierarchy för att rivas med huset om baskedjan saknar den
    och det är en egen prefab, saknar fysik eller är SCR_DestructibleEntity. Har kedjan redan en får det INTE läggas till."""
    if ref not in LOS:
        t, p = "", ref.split("}", 1)[1]
        egen = "/SO_" in p or "/Windows/" in p             # fönster: vanilla lägger alltid till den på instansen
        while p:
            f = MOD / p if (MOD / p).exists() else matt.get(p)
            x = Path(f).read_text(encoding="utf-8-sig", errors="replace") if f else ""
            assert x, f"hittar inte {p}"
            t += x + "\n"
            m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
            p = m and m[1]
        LOS[ref] = not re.search(r"^  Hierarchy\b", t, re.M) and bool(egen or not re.search(r"^  RigidBody\b", t, re.M)
                                                                        or re.search(r"^SCR_DestructibleEntity\b", t, re.M))
    return LOS[ref]


def child(cls, ref, key, pos, yaw=0.0, roll=0.0, scale=1):
    s = f'  {cls} : "{ref}" {{\n   ID "{gid("ent:" + key)}"\n   coords {" ".join(num(v) for v in pos)}\n'
    if losgor(ref):
        s = s.replace("   coords ", f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n   coords ', 1)
    if yaw % 360 or roll:
        s += f"   angles 0 {num(yaw % 360)} {num(roll)}\n"
    if scale != 1:
        s += f"   scale {num(scale)}\n"
    return s + "  }\n"


def rot(x, z, yaw):
    t = math.radians(yaw)
    return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


def pol(r, a):
    return r * math.sin(math.radians(a)), r * math.cos(math.radians(a))


# ------------------------------------------------------------------ material (UV: 1 enhet = 2 m)
SD = "Assets/_SharedData/"
T = {"boards": ("A2A79511EE59A8AD", "9A7F2E83372EFA33", "Concrete/ST_Concrete_Wood_01"),
     "concrete": ("029A84113517FD09", "3A423F83EC60AF97", "Concrete/ST_Concrete_Clean_01"),
     "plaster": ("9C568F5695FC2681", "A48E34C44C8B741F", "Plaster/ST_Plaster_Clean_White_01"),
     "brick": ("ABF409BE2A5CFA20", "932CB22CF32BA8BE", "Brick/ST_Bricks_02"),
     "granite": ("00D509E2077977B8", "380DB270DE0E2526", "Stone/ST_TowerWall_01"),
     "metal": ("6390F3AA091C74E1", "E33A5A9E39D9E660", "Metal/ST_MetalPaint_Mate_1m"),
     "galv": ("6E3195AD6C06CB70", "56E92E3FB57199EE", "Metal/ST_Metal_Galv_01"),
     "bitumen": ("208181C817FCF0F2", "18593A5ACE8BA26C", "Roof/ST_Roofing_Bitumen_01"),
     "planks": ("1DADF5196CDE6B12", "25754E8BB5A9398C", "Wood/ST_WoodPlanks_Floor_01")}
MATS = {"Concrete": ("boards", "0.86 0.84 0.79 1", 1), "Inner": ("plaster", "0.84 0.84 0.8 1", 1), "Floor": ("concrete", "0.5 0.49 0.47 1", 1),
        "Stair": ("concrete", "0.72 0.71 0.68 1", 1), "Steel": ("metal", "0.2 0.21 0.22 1", 2), "Pipe": ("metal", "0.07 0.17 0.3 1", 2),
        "Roof": ("bitumen", "0.16 0.16 0.165 1", 0.5), "Flash": ("galv", "0.55 0.56 0.57 1", 1), "Stone": ("granite", "0.95 0.95 0.95 1", 0.6),
        "Brick": ("brick", "1 0.74 0.66 1", 1), "Copper": ("koppar", "0.9 0.9 0.9 1", 1), "Wood": ("planks", "0.62 0.52 0.41 1", 1),
        "White": ("metal", "0.8 0.81 0.8 1", 2), "Tank": ("metal", "0.2 0.25 0.21 1", 1), "Red": ("metal", "0.5 0.03 0.02 1", 2)}
RUINBASE = "{A7C1BCA45681EB56}Prefabs/Structures/Core/BuildingRuin_base.et"
MODEL = {"w72": "win_cowshed_e_130x72_1_B_white", "w72r": "win_cowshed_e_130x72_1_B_white", "w142": "Win_cowshed_e_130x142_11_B_white",
         "metal": "DoorSet_MetalDoor_01_R_EXT", "wood": "DoorSet_Cowshed_R_EXT_B"}
QUADS = [(0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)]
emats = {}
report, shots_all, play_all, layer, placed = [], [], [], [], []
SITE = json.loads((TMP / "site.json").read_text()) if (TMP / "site.json").exists() else None


def newell(p):
    q = np.roll(p, -1, axis=0)
    return np.array([((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])).sum(), ((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])).sum(),
                     ((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])).sum()])


class Solids:
    """Kolliderns konvexa delar som plan, för frågan: ligger punkten i någon del?"""

    def __init__(self, cols, skip=()):
        self.S = []
        for P, t in cols:
            if t in skip:
                continue
            P = np.array(P)
            c, pl = P.mean(0), []
            for q in QUADS:
                n = newell(P[list(q)])
                ln = np.linalg.norm(n)
                if ln > 1e-7:
                    n = n / ln
                    a = P[list(q)].mean(0)
                    n = -n if n @ (c - a) > 0 else n
                    pl.append((*n, n @ a))
            self.S.append((P.min(0), P.max(0), np.array(pl), t))

    def inside(self, X):
        """X: (n,3) -> bool per punkt samt taggar som träffats"""
        hit, tags = np.zeros(len(X), bool), set()
        lo, hi = X.min(0), X.max(0)
        for a, b, pl, t in self.S:
            if (a > hi).any() or (b < lo).any():
                continue
            m = ((X > a) & (X < b)).all(1)
            if m.any():
                k = np.where(m)[0]
                g = (X[k] @ pl[:, :3].T <= pl[:, 3] - 1e-4).all(1)
                if g.any():
                    hit[k[g]] = True
                    tags.add(t)
        return hit, tags


for _n in ("Dalarna", "Sommarstugan", "Fyren", "Skargarden", "Eka"):                        # bordsfoton: egna prefabs på vanillas ram
    _t = (MOD / f"Prefabs/Props/Decorations/Rekvisita/SO_Foto_{_n}.et.meta").read_text(encoding="utf-8")
    M["SO_Foto_" + _n] = {"ref": re.search(r'Name "([^"]+)"', _t).group(1), "b": M["TablePhotoFrame_01_base"]["b"]}


def tower(kind):
    I = json.loads((TMP / f"{kind}.json").read_text(encoding="utf-8"))
    NAME, F0, YT, SV = I["name"], I["F0"], I["YT"], kind == "svamp"
    RI = 2.70 * math.cos(math.radians(3.75))
    line, A0, SEG, A1 = I["line"], I["A0"], I["SEG"], I["A1"]
    checks, items, foot, kids, sweeps, small = [], [], [], [], [], []

    def stair_y(a):
        t, out = ((a - A0) % 360) / SEG, []
        while t <= I["NSEG"]:
            i = min(int(t * 2), len(line) - 2)
            out.append(line[i] + (line[i + 1] - line[i]) * (t * 2 - i))
            t += 360 / SEG
        return out

    # ---------------- fönster och dörrar
    for n, o in enumerate(I["openings"]):
        if o["kind"] == "opening":
            continue
        s, c = pol(1, o["a"])
        shift = 0.05 if o["kind"] == "window" else o["t"] / 2 - 0.10
        if o["model"] == "w72r" and not SV:
            shift = 0.14
        if o["model"] == "wood":
            shift = 0.38
        x, z = o["x"] + s * shift, o["z"] + c * shift
        y = o["y"] + (o["h"] / 2 if o["kind"] == "window" else 0)
        win = o["kind"] == "window"
        kids.append(child("Building" if win else "GenericEntity", M[MODEL[o["model"]]]["ref"], f"{kind}:open{n}", (x, y, z),
                          o["a"] + (180 if win else 0), 90 if o["model"] == "w72r" else 0))
        if not win:
            sweeps.append((o["model"], o["a"], x, z, o["w"], y))

    # ---------------- inredning. foot: (namn, mitt x, z, halv bredd, halvt djup, yaw, y0, y1)
    def place(name, x, z, yaw, y, wall=False, raw=False, block=True):
        """(x, z) = mitten, eller punkten på väggen om wall (yaw = in i rummet)."""
        b = M[name]["b"]
        rx, rz = rot((b[0] + b[3]) / 2, b[2] - 0.01 if wall else (b[2] + b[5]) / 2, yaw)
        ox, oz = x - rx, z - rz
        oy = y if raw else y - b[1]
        items.append(child("GenericEntity", M[name]["ref"], f"{kind}:furn{len(items)}:{name}", (ox, oy, oz), yaw))
        cx, cz = rot((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, yaw)
        f = (name, ox + cx, oz + cz, (b[3] - b[0]) / 2, (b[5] - b[2]) / 2, yaw, oy + b[1], oy + b[4])
        (foot if block else small).append(f)
        return f

    def onwall(name, a, y, raw=False, block=True, r=RI):
        """Mot den runda väggen: bakkantens hörn precis innanför."""
        b = M[name]["b"]
        d = math.sqrt(r * r - ((b[3] - b[0]) / 2) ** 2)
        x, z = pol(d, a)
        return place(name, x, z, a + 180, y, True, raw, block)

    onwall("ElectricityBox_01", 122, F0 + .25)
    onwall("FireExtinguisher_01", 95, F0)
    onwall("Bucket_02", 62, F0)
    onwall("Broom_01", 45, F0)
    lamps = []
    for a in ((150, 330) if SV else (60, 300)):                 # lampor längs trappan, skilda från fönstren
        for y in stair_y(a):
            if F0 + 1.0 < y < YT - 3.2:
                lamps.append((a, y + 2.25))
    for a, y in lamps + [(150 if SV else 200, F0 + 2.45)]:
        onwall("LightWall_01", a, y, True, False)
    if SV:
        E, W, S = 2.2, -2.2, -7.1                               # driftrummets insidor
        place("ElectricCabinetInterior_01", E, -6.3, 270, F0, True)
        place("Desk_01_short", E, -4.55, 270, F0, True)
        place("ChairOffice_01", 1.05, -4.55, 90, F0)
        place("PhoneTable_01_grey", 1.95, -5.15, 270, F0 + .907, block=False)
        place("Notebook_01_Open", 1.75, -4.45, 270, F0 + .907, block=False)
        place("RadioSmall_01_red", 1.98, -3.95, 270, F0 + .907, block=False)
        place("RadiatorCastIron_01_95", .75, S, 0, F0 + .55, True, True)
        place("CabinetMetal_01_grey_V1", W, -6.62, 90, F0, True)
        place("CabinetMetal_01_grey_V1", W, -5.84, 90, F0, True)
        place("Sink_01", W, -4.6, 90, F0, True, True)
        place("ToolBox_01_red", 1.85, -3.2, 270, F0)
        place("LampFluorescent_01", 0, -5.3, 0, 2.85, raw=True, block=False)
        place("LightWall_01", -1.95, -7.4, 180, 2.35, True, True, False)
        place("SignIndustrial_30x20_1_NoEntry", .1, -7.4, 180, 1.75, True, True, False)
        onwall("LightWall_01", 300, YT + 2.1, True, False)
        onwall("CoatHook_01", 230, YT + 1.6, True, False)
    else:
        onwall("CrateWooden_01_base", 350, F0)
        rd = 4.25 * math.cos(math.radians(3.75))
        for a in (15, 345):
            onwall("BenchWooden_03", a, YT, r=rd)
        onwall("StepladderWooden_01", 90, YT, r=rd)
        onwall("ToolBox_01_red", 105, YT, r=rd)
        onwall("PaintCan_01", 297, YT, r=rd)
        onwall("PaintCan_01", 303, YT, r=rd)
        x, z = pol(3.35, 45)
        place("Table_01", x, z, 225, YT)
        place("Notebook_01_Open", x + .1, z + .1, 45, YT + .915, block=False)
        place("RadioSmall_01_red", x - .38, z + .42, 225, YT + .915, block=False)
        x, z = pol(3.75, 68)
        place("ChairOld_01", x, z, 300, YT)
        for a in (0, 90, 180, 270):
            onwall("LightWall_01", a, YT + (2.27 if a == 90 else 2.05), True, False, rd)
        x, z = pol(3.3 * math.cos(math.radians(1)), 163)
        place("LightWall_01", x, z, 163, 2.55, True, True, False)

    def corners(f, g=0.0):
        return [(f[1] + p[0], f[2] + p[1]) for p in (rot(i * (f[3] + g), j * (f[4] + g), f[5]) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)))]

    def overlap(f, g, m=0.015):
        A, C = corners(f), corners(g)
        for yaw in (f[5], f[5] + 90, g[5], g[5] + 90):
            ax = rot(1, 0, yaw)
            a, c = [p[0] * ax[0] + p[1] * ax[1] for p in A], [p[0] * ax[0] + p[1] * ax[1] for p in C]
            if max(a) < min(c) + m or max(c) < min(a) + m:
                return False
        return True

    def own(name):
        d = "Prefabs/Structures/BuildingParts/Skola" if name.startswith("SO_Skola") else \
            f"Prefabs/Props/Decorations/{'Tavlor' if 'Tavla' in name else 'Rekvisita'}"
        return re.search(r'Name "([^"]+)"', (MOD / f"{d}/{name}.et.meta").read_text(encoding="utf-8")).group(1)

    def bildmatt(name):
        """(bredd, höjd, hur långt ryggen ligger bakom origo) ur prefabens förälder; framsidan är alltid lokala +Z."""
        d = "Tavlor" if "Tavla" in name else "Rekvisita"
        base = re.search(r"/([^/]+)\.et", (MOD / f"Prefabs/Props/Decorations/{d}/SO_{name}.et").read_text(encoding="utf-8")).group(1)
        assert base.startswith(("Poster", "Painting")), f"{name} är ingen väggbild ({base})"
        b = M[base]["b"]
        return 2 * max(-b[0], b[3]), 2 * max(-b[1], b[4]), max(-b[2], 0.0)

    def dekal(ref, x, z, y, yaw):
        """Projiceras rakt ned på golvet (som i maskinhallen)."""
        items.append(child("DecalEntity", ref, f"{kind}:dekal{len(items)}", (x, y + .02, z), yaw))

    def klotter(name, x, y, z, yaw, sc, tilt):
        items.append(child("GenericEntity", own("SO_Skola_Text_" + name), f"{kind}:klotter:{name}", (x, y, z), yaw, tilt, sc))

    def rund(name, a, yc, r=RI):
        """Tavla eller affisch på den runda väggen: kanterna ligger an, aldrig över ett fönster."""
        w, h, back = bildmatt(name)
        x, z = pol(math.sqrt(r * r - w * w / 4) - back - .004, a)
        items.append(child("GenericEntity", own("SO_" + name), f"{kind}:bild:{name}", (x, yc, z), a + 180))
        x, z = pol(math.sqrt(r * r - w * w / 4) - .04, a)
        f = (name, x, z, w / 2, .03, a, yc - h / 2, yc + h / 2)
        hit = [o["model"] for o in I["openings"] if o["wall"] in ("rund", "trumma") and o["y"] - .05 < f[7] and o["y"] + o["h"] + .05 > f[6]
               and abs((o["a"] - a + 180) % 360 - 180) < math.degrees((o["w"] + w) / 2 / r) + 1.5]
        hit += [g[0] for g in foot + small if g[6] < f[7] and g[7] > f[6] and overlap(f, g, 0)]
        checks.append((f"{name} på hel, fri vägg {hit or ''}", not hit))
        small.append(f)

    def galleri(names, angles, first=0):
        """Längs trappan, 1,55 m över steget: varannan plats får en tavla, skild från fönster och lampor."""
        spots = sorted((y, a) for a in angles for y in stair_y(a) if y < YT - 2.6 and y > F0 + .5)
        assert len(spots) >= len(names), (kind, len(spots), len(names))
        for k, n in enumerate(names):
            y, a = spots[first + round(k * (len(spots) - 1 - first) / max(len(names) - 1, 1))]
            rund(n, a, y + 1.55)

    # ---------------- liv och slitage
    PF_D = "Prefabs/Decals/"
    PUDDLE, PUDDLE_M = "{443FC2CC3AF45EA1}" + PF_D + "Fluids/Decal_Puddle_01_small.et", "{438BFAD516A0E18F}" + PF_D + "Fluids/Decal_Puddle_01_medium.et"
    OIL, STEPS = "{EE58596A0C85394E}" + PF_D + "Fluids/Decal_OilStain_01_small.et", "{FC56FA6166DEE7B7}" + PF_D + "Dirt/Decal_Dirt_Footprints_01.et"
    DIRT = "{4932978A48FA10B0}" + PF_D + "Dirt/Decal_Dirt_Patch_05.et"
    L = "LitterInterior_USSR_01_"
    los = lambda n, x, z, yaw, y: place(n, x, z, yaw, y, block=False)          # noqa: E731
    dekal(OIL, .45, -.75, F0, 40)
    dekal(PUDDLE, -.55, -.6, F0, 10)
    onwall("FishingRope_01", 27, F0)
    onwall("ElectricityBox_small_01", 146, F0 + 1.55, True, False)
    onwall("LightSwitch_02", 158, F0 + 1.2, True, False)
    if SV:
        T0 = F0 + .907                                          # skrivbordets skiva
        los(L + "mug", 1.60, -4.88, 200, T0)
        los("Notebook_01_Stack", 2.02, -4.81, 278, T0)
        los(L + "document_V1", 1.60, -5.24, 255, T0)
        los(L + "document_V3", 1.62, -4.08, 290, T0)
        los("Ashtray_01_Full_clear", 1.62, -3.88, 0, T0)
        los(L + "cigarettes_V1", 1.80, -3.80, 300, T0)
        los(L + "matches_V1", 1.80, -4.00, 20, T0)
        place("SO_Foto_Dalarna", 2.08, -4.32, 270, T0, block=False)
        place("BinInterior_01_green", 1.93, -2.62, 20, F0)
        place("CardboardBox_01", -1.98, -2.86, 0, F0)
        place("CardboardBox_02", -1.96, -2.86, 4, F0 + .425)
        place("CardboardBox_02", -1.93, -6.25, 2, F0 + 1.985)
        place("ClockWall_01", E, -2.75, 270, 2.1, True, True, False)
        place("LightSwitch_02", -.02, S, 0, 1.3, True, True, False)
        place("SocketElectrical_01", E, -3.60, 270, .5, True, True, False)
        los(L + "newspaper_V4", .55, -5.55, 35, F0)
        dekal(STEPS, -.8, -6.2, F0, 5)
        dekal(DIRT, -.6, -5.0, F0, 70)
        dekal(PUDDLE, -1.35, -4.5, F0, 120)
        place("CableReelWooden_01", *pol(1.76, 350), 350, F0)
        los(L + "tincan_V1", .0, -7.62, 0, .13)                    # askkopp på trappan
        # trapphuven: takvaktens hörn
        onwall("BenchWooden_03", 268, YT)
        bx, bz = pol(2.42, 268)
        los("LampKerosene_01_green", bx, bz + .5, 100, YT + .5)
        los(L + "mug", bx + .05, bz + .22, 40, YT + .5)
        los(L + "newspaper_V1", bx, bz - .3, 80, YT + .5)
        los("SO_Foto_Fyren", bx - .1, bz + .02, 88, YT + .5)
        onwall("Broom_01", 208, YT)
        onwall("Bucket_02", 128, YT)
        onwall("CardboardBox_01", 312, YT)
        onwall("ElectricityBox_medium_01", 112, YT + 1.5, True, False)
        onwall("LightSwitch_02", 158, YT + 1.2, True, False)
        rund("Affisch_Norrland", 252, YT + 1.55)
        rund("Affisch_Dansband", 277, YT + 1.55)
        rund("Tavla_Small_AffischLoppis", 297, YT + 1.45)
        rund("Tavla_Big_AffischMidsommar", 128, YT + 1.6)
        rund("Affisch_Kraftskiva", 76, F0 + 1.75)
        rund("Tavla_Big_Tuvstarr", 20, F0 + 1.75)
        galleri(["Tavla_Small_RottHus", "Affisch_Arvikafestivalen2004", "Tavla_Small_Midsommardans", "Tavla_Big_BonadVantar", "Affisch_Nationaldag",
                 "Tavla_Small_AlgSkogsbryn", "Affisch_Socialmoderaterna", "Tavla_Small_BonadSvenskTiger", "Tavla_Small_BonadEgenHard"], (15, 105, 205, 285))
        dekal(PUDDLE_M, .1, -1.75, YT, 0)
        for n, g, y, sc in (("Anton", 328, 1.75, .35), ("Lukas", 143, 1.8, .35)):
            x, z = pol(2.655, g)
            klotter(n, x, YT + y, z, g + 180, sc, 6)
        los("BeerBottle_01_empty_brown", -1.9, -9.75, 0, 26.0 + .5 * (10.8 - 9.93) / (10.8 - 2.85))
        los("BeerBottle_01_empty_brown", -1.72, -9.80, 60, 26.0 + .5 * (10.8 - 9.95) / (10.8 - 2.85))
        klotter("Kefflo", -2.52, 1.25, -2.95, 270, .8, -5)
        klotter("Walish", 2.52, 1.3, -6.35, 90, .8, 7)
    else:
        onwall("Shelf_01", 75, F0 + 1.5, True, False)
        x, z = pol(2.56, 75)
        onwall("CardboardBox_01", 351, F0 + .835)
        onwall("PhoneWall_01_grey", 136, F0 + 1.35, True, False)
        rund("Affisch_Loppis", 109, F0 + 2.05)
        rund("Tavla_Big_AffischSocialmoderaterna", 24, F0 + 1.75)
        galleri(["Tavla_Small_Dalahast", "Affisch_Nationaldag", "Tavla_Small_BonadEgenHard", "Tavla_Big_Tuvstarr", "Affisch_Allemansratten",
                 "Tavla_Small_RottHus"], (30, 90, 150, 210, 270, 330))
        dekal(STEPS, .1, -2.2, F0, 0)
        dekal(DIRT, .2, -1.4, F0, 70)
        los("SodaBottle_01", *pol(2.3, 330), 0, F0)
        # cisternvåningen: fikabord, utkik och kvarglömt målararbete
        tx, tz = pol(3.35, 45)
        d, e = rot(1, 0, 225), rot(0, 1, 225)
        at = lambda u, v: (tx + d[0] * u + e[0] * v, tz + d[1] * u + e[1] * v)      # noqa: E731
        T0 = YT + .915
        los(L + "mug", *at(-.32, .35), 200, T0)
        los(L + "cup", *at(-.50, .18), 0, T0)
        los("SodaBottle_01", *at(-.55, -.3), 30, T0)
        los("LampKerosene_01_green", *at(.30, -.42), 0, T0)
        los("Ashtray_01_Full_clear", *at(.22, .30), 0, T0)
        los(L + "cigarettes_V1", *at(.45, .36), 30, T0)
        los(L + "newspaper_V1", *at(-.18, -.05), 250, T0)
        rund("Affisch_Midsommar", 60, YT + 1.75, r=rd)
        rund("Affisch_Arvikafestivalen2004", 30, YT + 1.75, r=rd)
        rund("Affisch_Norrland", 330, YT + 1.75, r=rd)
        rund("Tavla_Big_BonadVantar", 120, YT + 1.7, r=rd)
        rund("Tavla_Small_Midsommardans", 0, YT + 1.5, r=rd)
        rund("Tavla_Small_AlgSkogsbryn", 180, YT + 1.55, r=rd)
        rund("Tavla_Small_AffischKraftskiva", 150, YT + 1.7, r=rd)
        rund("Tavla_Big_AffischDansband", 210, YT + 1.7, r=rd)
        place("SO_Foto_Sommarstugan", *at(-.05, .42), 45, T0, block=False)
        los("SO_Foto_Skargarden", *pol(4.02, 9), 189, YT + .5)
        los("SO_Foto_Eka", *pol(4.02, 350), 170, YT + .5)
        onwall("ClockWall_01", 300, YT + 2.1, True, False, rd)
        onwall("CoatHook_01", 240, YT + 1.6, True, False, rd)
        onwall("Broom_01", 273, YT, r=rd)
        onwall("Bucket_02", 266, YT, r=rd)
        onwall("CardboardBox_01", 284, YT, r=rd - .06)
        onwall("LightSwitch_02", 246, YT + 1.2, True, False, rd)
        los("BeerBottle_01_empty_brown", *pol(3.95, 290), 0, YT)
        los("BeerBottle_01_empty_brown", *pol(3.90, 292), 90, YT)
        x, z = pol(3.6, 294)
        dekal(OIL, x, z, YT, 0)
        for g in (200, 310):
            x, z = pol(3.3, g)
            dekal(DIRT, x, z, YT, g)
        x, z = pol(4.2, 150)
        klotter("William", x, YT + 1.05, z, 330, .4, 6)
        x, z = pol(math.sqrt(3.3 ** 2 - .14 ** 2), 199)
        place("SignIndustrial_30x20_1_NoEntry", x, z, 199, 1.95, True, True, False)

    # ---------------- tavlor och affischer: bara raka, hela väggar i driftrummet
    def hang(name, x, z, yaw, yc):
        w, h, back = bildmatt(name)
        kd = "Tavlor" if name.startswith("Tavla") else "Rekvisita"
        t = (MOD / f"Prefabs/Props/Decorations/{kd}/SO_{name}.et.meta").read_text(encoding="utf-8")
        ref = re.search(r'Name "([^"]+)"', t).group(1)
        d = rot(0, 1, yaw)
        items.append(child("GenericEntity", ref, f"{kind}:bild:{name}", (x + d[0] * (.006 + back), yc, z + d[1] * (.006 + back)), yaw))
        hit = []
        for o in I["openings"]:
            u = o["z"] - z if yaw % 180 else o["x"] - x
            v = o["x"] - x if yaw % 180 else o["z"] - z
            if abs(v) < .4 and abs(u) < (o["w"] + w) / 2 + .1 and o["y"] - .1 < yc + h / 2 and yc - h / 2 < o["y"] + o["h"] + .1:
                hit.append(o["model"])
        hit += [f[0] for f in foot + small if f[6] < yc + h / 2 and f[7] > yc - h / 2 and overlap(f, ("", x + d[0] * .15, z + d[1] * .15, w / 2, .14, yaw, 0, 9))]
        checks.append((f"{name} på hel, fri vägg {hit or ''}", not hit))
        small.append((name, x + d[0] * .04, z + d[1] * .04, w / 2, .025, yaw, yc - h / 2, yc + h / 2))

    if SV:
        hang("Tavla_Small_Dalahast", -2.2, -3.62, 90, 1.7)
        hang("Affisch_Allemansratten", -2.2, -3.2, 90, 1.72)
        hang("Affisch_Loppis", -2.2, -2.8, 90, 1.68)
        hang("Affisch_Fika", 2.2, -3.46, 270, 1.7)
        hang("Tavla_Small_BonadMorgonstund", 2.2, -2.88, 270, 1.55)

    # ---------------- kontroller
    sol = Solids(I["cols"])
    for i, f in enumerate(foot):
        hit = [g[0] for g in foot[i + 1:] if f[6] < g[7] - .02 and g[6] < f[7] - .02 and overlap(f, g)]
        g = np.linspace(-1, 1, 9)
        X = np.array([(f[1] + p[0], y, f[2] + p[1]) for u in g for v in g for p in [rot(u * (f[3] - .025), v * (f[4] - .025), f[5])]
                      for y in np.linspace(f[6] + .03, f[7] - .02, 7)])
        h, tg = sol.inside(X)
        checks.append((f"{f[0]} ({f[1]:.1f} {f[6]:.1f} {f[2]:.1f}) krockar inte {hit or ''}{tg or ''}", not hit and not h.any()))
    for i, f in enumerate(small):
        hit = [g[0] for g in small[i + 1:] + foot if f[6] < g[7] - .02 and g[6] < f[7] - .004 and overlap(f, g, .004)]
        X = np.array([(f[1] + p[0], y, f[2] + p[1]) for u in (-.8, 0, .8) for v in (-.6, 0, .8) for p in [rot(u * f[3], v * f[4], f[5])]
                      for y in np.linspace(f[6] + .03, max(f[7] - .01, f[6] + .035), 4)])
        h, tg = sol.inside(X)
        checks.append((f"{f[0]} ({f[1]:.1f} {f[6]:.1f} {f[2]:.1f}) fri {hit or ''}{tg or ''}", not hit and not h.any()))
    for m, a, x, z, w, y in sweeps:
        s, c = pol(1, a)
        r = ("slag", x + s * (.12 + w / 2), z + c * (.12 + w / 2), w / 2, w / 2, a, y + .15, y + 2.35)
        hit = [f[0] for f in foot if f[6] < r[7] and f[7] > r[6] and overlap(f, r)]
        X = np.array([(r[1] + p[0], yy, r[2] + p[1]) for u in np.linspace(-1, 1, 15) for v in np.linspace(-1, 1, 15)
                      for p in [rot(u * (r[3] - .02), v * r[4], a)] for yy in (r[6], y + 1.2, r[7])])
        d = np.abs(X[:, 0] - x) * c ** 2 + np.abs(X[:, 2] - z) * s ** 2      # väggen intill karmen räknas inte
        h, tg = sol.inside(X)
        checks.append((f"slagyta {m} {a} fri {hit or ''}{tg or ''}", not hit and not h.any()))
        # två meter fri mark/golv utanför

    def reach(level, box_, start, goals, label):
        """90 cm bred gångväg: rutnät 5 cm, hinder uppblåsta 45 cm, höjder 0.35-1.85 m."""
        G = .05
        x0, x1, z0, z1 = box_
        xs, zs = np.arange(x0, x1, G), np.arange(z0, z1, G)
        XX, ZZ = np.meshgrid(xs, zs, indexing="ij")
        occ = np.zeros(XX.shape, bool)
        for y in (.35, .7, 1.1, 1.5, 1.85):
            h, _ = Solids_ng.inside(np.stack([XX.ravel(), np.full(XX.size, level + y), ZZ.ravel()], 1))
            occ |= h.reshape(XX.shape)
        for f in foot:
            if f[6] < level + 1.85 and f[7] > level + .12:
                dx, dz = XX - f[1], ZZ - f[2]
                t = math.radians(f[5])
                u, v = dx * math.cos(t) - dz * math.sin(t), dx * math.sin(t) + dz * math.cos(t)
                occ |= (np.abs(u) < f[3]) & (np.abs(v) < f[4])
        k = 9
        fat = np.zeros_like(occ)
        pad = np.pad(occ, k, constant_values=False)
        for i in range(-k, k + 1):
            for j in range(-k, k + 1):
                if math.hypot(i, j) * G <= .45 - .02:
                    fat |= pad[k + i:k + i + occ.shape[0], k + j:k + j + occ.shape[1]]
        cell = lambda p: (int((p[0] - x0) / G + .5), int((p[1] - z0) / G + .5))       # noqa: E731
        a = cell(start)
        checks.append((f"{label}: start fri", not fat[a]))
        seen, q = {a}, collections.deque([a])
        while q:
            i, j = q.popleft()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (i + d[0], j + d[1])
                if 0 <= n[0] < occ.shape[0] and 0 <= n[1] < occ.shape[1] and n not in seen and not fat[n]:
                    seen.add(n)
                    q.append(n)
        for gn, g in goals:
            checks.append((f"{label} -> {gn} (90 cm)", cell(g) in seen))
    Solids_ng = Solids(I["cols"], ("golv", "ramp", "tak"))
    foot_stair = pol(2.14, A0 - 12)
    top = pol(2.14, A1 + 14)
    if SV:
        reach(F0, (-2.6, 2.6, -8.6, 2.7), (-.85, -8.2), [("driftrummets mitt", (0, -5)), ("skrivbordet", (.55, -3.6)), ("ventilerna", (.1, -1.25)),
                                                        ("elskåpet", (.9, -6.1)), ("trappans fot", foot_stair), ("elcentralen", pol(1.95, 122))], "entrén")
        reach(YT, (-3, 3, -4.6, 3), top, [("takdörren", (0, -2.3)), ("taket", (0, -4.0))], "trappans topp")
    else:
        reach(F0, (-2.8, 2.8, -5.0, 2.8), (0, -4.4), [("ventilerna", (.1, -1.25)), ("trappans fot", foot_stair), ("elcentralen", pol(1.95, 122))], "entrén")
        top = pol(2.14, A1 + 20)
        reach(YT, (-4.4, 4.4, -4.4, 4.4), top, [(f"fönstren {a} grader", pol(3.55, a)) for a in (100, 150, 180, 240, 315)], "trappans topp")
    # trappan hela vägen: 90 cm bred kropp på gånglinjens mitt
    bad_, ang_ = [], np.linspace(0, 2 * math.pi, 16, endpoint=False)
    for i in range(0, len(line)):
        x, z = pol(2.14, A0 + i * SEG / 2)
        X = np.array([(x + r * math.cos(t), line[i] + y, z + r * math.sin(t)) for r in (.0, .25, .45) for t in ang_ for y in (.5, .9, 1.3, 1.85, 2.0)])
        h, tg = sol.inside(X)
        fh = [f[0] for f in foot if f[6] < line[i] + 1.9 and f[7] > line[i] + .3 and overlap(f, ("", x, z, .32, .32, 0, 0, 0))]
        if h.any() or fh:
            bad_.append((i / 2, tg, fh))
    checks.append((f"trappan fri hela vägen, 90 cm bred och 2,0 m hög {bad_[:4] or ''}", not bad_))
    steps = [b - a for a, b in zip(line, line[1:])]
    checks.append((f"trappans ramp stiger högst {max(steps):.3f} m per halvsteg, topp {line[-1]:.2f} = golv {YT}", max(steps) < .10 and abs(line[-1] - YT) < 1e-3))
    bad = [t for t, ok in checks if not ok]
    report.append(f"== {NAME}: {len(checks) - len(bad)}/{len(checks)} OK")
    report.extend(f"{'OK ' if ok else 'FEL'} {t}" for t, ok in checks)
    print(f"{NAME}: {len(checks) - len(bad)}/{len(checks)} kontroller OK, {len(items)} föremål, {len(kids)} fönster/dörrar")
    for t in bad:
        print("  FEL", t)

    # ---------------- samlat speltest (speltest\\vattentorn.txt, format i NOTES.md): kula r 0.30, 0.95 m över gånglinjen
    def P(r, a, yy):
        p = pol(r, a)
        return (p[0], yy, p[1])
    fm = lambda *v: " ".join(f"{x:.3f}" for x in v)                       # noqa: E731
    play_all.append(f"H {NAME}.et")
    play_all.append(f"D {len(sweeps)}")
    way = [(-.85, F0, -9.0), (-.85, F0, -6.3), (-.1, F0, -4.6), (0, F0, -2.0)] if SV else [(0, F0, -5.2), (0, F0, -2.0)]
    way += [P(2.0, a, F0) for a in np.arange(186, A0 - 4, 10)]
    n0 = len(way)
    stairs = [P(2.12, A0 + i * SEG / 2, line[i]) for i in range(0, len(line), 4)]
    if (len(line) - 1) % 4:
        stairs.append(P(2.12, A1, line[-1]))
    way += stairs
    if SV:
        way += [P(2.0, a, YT) for a in np.arange(A1 + 15, A1 + 97, 15)] + [(0, YT, -2.0), (0, YT, -4.6), (3, YT - .15, -7)]
    else:
        way += [P(2.1, A1 + 12, YT), P(3.3, A1 + 35, YT)] + [P(3.3, a, YT) for a in np.arange(A1 + 45, A1 + 105, 12)]
    for i, (p, q) in enumerate(zip(way, way[1:])):
        zon = "in" if i < n0 - 1 else "trappa" if i < n0 + len(stairs) - 1 else "uppe"
        play_all.append(f"W {zon}{i} " + fm(p[0], p[1] + .95, p[2], q[0], q[1] + .95, q[2]))
    for k, (x, y, z) in enumerate(stairs[2::6] + [way[-1]]):               # golvet och stegen ska bära, räcket ska hålla
        play_all.append(f"X bar{k} " + fm(x, y + .95, z, x, y - .6, z))
    for k, i in enumerate(range(20, len(line) - 1, 60)):
        a = A0 + i * SEG / 2
        play_all.append(f"X racke{k} " + fm(*P(2.05, a, line[i] + .75), *P(1.0, a, line[i] + .75)))
    if SV:
        play_all.append("X takracke " + fm(0, 27.0, -9.6, 0, 27.0, -11.6))
    pc = [("entre", (-5, 1.8, -13) if SV else (-3, 1.8, -9.5), (0, 1.8, -3)), ("schakt", (.2, 1.8, -2.4), (0, 2.6, 1)),
          ("topp", (-5, YT + 2, -9) if SV else P(3.7, 330, YT + 1.7), (1, YT + .8, 0) if SV else P(3.4, 60, YT + 1)), ("hel", (-26, 2, -40), (0, 14, 0))]
    for n, c, t in pc:
        play_all.append(f"C {n} " + fm(*c, *[t[k] - c[k] for k in range(3)]))
    play_all.append("B")

    # ---------------- prefab
    xob = f"{AS}/{NAME}.xob"
    xm = MOD / (xob + ".meta")
    if not all((MOD / AS / f"SO_Vattentorn_{k}.xob").exists() for k in ("Svamp", "Tegel", "Svamp_Ruin", "Tegel_Ruin")):
        return
    xmeta = xm.read_text(encoding="utf-8")
    for g, n in re.findall(r'"\{([0-9A-F]{16})\}' + AS + r'/Data/SO_VTorn_(\w+)\.emat"', xmeta):
        if emats.setdefault(n, g) != g:
            print("OLIKA GUID för", n, emats[n], g)
    for n in I["mats"]:
        if n[9:] not in emats:
            print("MATERIAL SAKNAS i xob.meta:", n)
    fr = write(f"{PF}/Furniture/{NAME}_furniture.et", 'GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n'
               f' ID "{gid(kind + ":furn")}"\n components {{\n  Hierarchy "{{{gid("hier:" + kind + ":furnroot")}}}" {{\n  }}\n }}\n {{\n{"".join(items)} }}\n}}\n', "EntityPrefabResourceClass")
    kids.append(f'  GenericEntity : "{fr}" {{\n   ID "{gid("ent:" + kind + ":furnchild")}"\n   coords 0 0 0\n  }}\n')
    xg = re.search(r'Name "\{([0-9A-F]{16})\}', xmeta).group(1)
    rx = f"{AS}/{NAME}_Ruin.xob"
    rg = re.search(r'Name "\{([0-9A-F]{16})\}', (MOD / (rx + ".meta")).read_text(encoding="utf-8")).group(1)
    ruin = write(f"{PF}/Dst/{NAME}_Ruin.et", f'''StaticModelEntity : "{RUINBASE}" {{
 ID "{gid(kind + ":ruin")}"
 components {{
  MeshObject "{{5CAE9B8B9983D35F}}" {{
   Object "{{{rg}}}{rx}"
  }}
 }}
}}
''', "EntityPrefabResourceClass")
    ref = write(f"{PF}/{NAME}.et", f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "{gid(kind + ":id")}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{{{xg}}}{xob}"
   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid(kind + ":dst")}}}" : "{{809BE3CAD3BB1141}}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Brick_Huge.ct" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
  }}
 }}
 {{
{"".join(kids)} }}
}}
''', "EntityPrefabResourceClass")
    print("PREFAB", ref)
    if not SITE:
        return
    x, z, y = SITE[kind]
    layer.append(f'SCR_DestructibleBuildingEntity SO_VTORN_{kind.upper()} : "{ref}" {{\n coords {num(x)} 0 {num(z)}\n}}\n')

    def P(r, a, yy):
        p = pol(r, a)
        return (p[0], yy, p[1])

    def onst(a, turn=0):
        return stair_y(a)[turn]
    if SV:
        sh = [("U_hel", (-26, 2, -42), (0, 15, 0)), ("U_entre", (-6.5, 1.8, -14), (0, 2.8, -3)), ("U_skal", (-9, 2, -13), (0, 22, 0)), ("U_nordost", (24, 12, 26), (0, 16, 0)),
              ("U_100m", (-70, 6, -80), (0, 14, 0)), ("U_300m", (-200, 12, -230), (0, 14, 0)), ("I_drift", (-.2, 1.8, -3.1), (.7, 1.1, -7)), ("I_drift2", (-.6, 1.8, -6.9), (1.2, 1.0, -3)),
              ("I_schakt", (.2, 1.8, -2.4), (0, 2.6, 1)), ("I_trappa", P(2.1, 285, onst(285) + 1.7), P(2.1, 350, onst(350) + 1.2)), ("I_fonster", P(1.9, 200, onst(200, 1) + 1.7), P(2.7, 242, onst(240, 1) + 1.7)),
              ("I_schaktupp", (.9, 1.6, -.9), (.6, 20, .3)), ("I_huv", P(2.2, A1 + 70, YT + 1.7), P(1.6, A1 - 60, YT + .5)), ("U_taket", (-5, YT + 2.0, -9), (1, YT + .8, 0)), ("U_utsikt", (1, YT + 1.7, -4), (4, YT + .4, -14))]
    else:
        sh = [("U_hel", (-19, 2, -32), (0, 13, 0)), ("U_entre", (-4, 1.8, -10.5), (0, 1.9, -3)), ("U_trumma", (-9, 13, -14), (0, 19.5, 0)), ("U_nordost", (17, 8, 20), (0, 14, 0)),
              ("U_100m", (-70, 6, -80), (0, 12, 0)), ("U_300m", (-200, 12, -230), (0, 12, 0)), ("I_schakt", (.2, 1.8, -2.4), (0, 2.6, 1)), ("I_trappa", P(2.1, 285, onst(285) + 1.7), P(2.1, 350, onst(350) + 1.2)),
              ("I_fonster", P(1.9, 200, onst(200, 1) + 1.7), P(2.7, 242, onst(240, 1) + 1.7)), ("I_trumma", P(3.7, 330, YT + 1.7), P(3.4, 60, YT + 1.0)), ("I_trumma2", P(3.6, A1 + 45, YT + 1.7), P(2.4, A1 - 40, YT + .8)),
              ("I_cistern", P(3.9, 270, YT + 1.2), (0, YT + 4.2, .5)), ("I_utsikt", P(3.3, 200, YT + 1.7), P(12, 195, YT + .8))]
    for n, c, t in sh:
        d = [t[k] - c[k] for k in range(3)]
        ln = math.sqrt(sum(v * v for v in d))
        shots_all.append(f"{kind}_{n}|{x + c[0]:.2f} {y + c[1]:.2f} {z + c[2]:.2f}|" + " ".join(f"{v / ln:.3f}" for v in d))


def tex(name):
    """Egen textur: GUID ur .edds.meta efter importen."""
    f = MOD / AS / "Data" / (name + ".edds.meta")
    if not f.exists():
        f = MOD / AS / "Data" / (name + ".tif.meta")
    if not f.exists():
        print("TEXTUR SAKNAS:", name)
        return None
    return "{" + re.search(r'Name "\{([0-9A-F]{16})\}', f.read_text(encoding="utf-8")).group(1) + "}" + f"{AS}/Data/{name}.edds"


def material():
    for n, g in emats.items():
        if n == "Streak":
            write(f"{AS}/Data/SO_VTorn_Streak.emat", 'MatPBRDecal : "{D0238C6ADFBEFBC1}Assets/Structures/BuildingsParts/Graffiti/Graffiti_01/Data/Graffiti_01.emat" {\n'
                  f' Color 0.055 0.05 0.04 1\n AlphaMul 0.75\n OpacityMap "{tex("SO_VTorn_Streak_A")}"\n}}\n', "EMATResourceClass", g)
            continue
        t, col, tile = MATS[n]
        if t == "koppar":
            write(f"{AS}/Data/SO_VTorn_Copper.emat", f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{tex("SO_VTorn_Copper_BCR")}"\n'
                  f' NMO_1 "{{{T["metal"][1]}}}{SD}{T["metal"][2]}_NMO.edds"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {tile}\n'
                  f'  TilingV {tile}\n }}\n Metalness_1 0\n}}\n', "EMATResourceClass", g)
            continue
        b, m, p = T[t]
        write(f"{AS}/Data/SO_VTorn_{n}.emat", f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{{{b}}}{SD}{p}_BCR.edds"\n NMO_1 "{{{m}}}{SD}{p}_NMO.edds"\n'
              f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {tile}\n  TilingV {tile}\n }}\n Metalness_1 0\n}}\n', "EMATResourceClass", g)


def forbered():
    """Före importen (steg "mat"): skriv ALLA material och kopplingarna i .xob.meta. Workbench kraschade 2026-12-22 när det
    laddade ett material som importen själv nyss skapat, så importen ska inte behöva skapa några."""
    sys.path.insert(0, str(ROOT.parent / "workbench-api-baseline/tools"))
    from import_asset import fbx_materials, stub_xob_meta
    for n in [*MATS, "Streak"]:
        f = MOD / AS / f"Data/SO_VTorn_{n}.emat.meta"
        m = re.search(r'Name "\{([0-9A-F]{16})\}', f.read_text(encoding="utf-8")) if f.exists() else None
        emats[n] = m[1] if m else gid(f"res:{AS}/Data/SO_VTorn_{n}.emat")
    material()
    for k in ("Svamp", "Tegel", "Svamp_Ruin", "Tegel_Ruin"):
        fbx = MOD / AS / f"SO_Vattentorn_{k}.fbx"
        stub_xob_meta(MOD, fbx)
        meta = fbx.with_suffix(".xob.meta")
        text = meta.read_text(encoding="utf-8")
        rows, new = "", []
        for n in fbx_materials(fbx):
            if f'SourceMaterial "{n}"' in text:
                continue
            if n.startswith("PRT_"):
                base, g = n.rsplit("_", 1)
                dst = f"{{{g}}}Assets/_SharedMaterials/Portals/{base}.emat"
            elif not n.startswith("SO_VTorn_"):
                continue                                     # kolliderns ytmaterial (.gamemat), kopplas av Workbench ur namnet
            else:
                dst = f"{{{emats[n[9:]]}}}{AS}/Data/{n}.emat"
            new.append(n)
            rows += f'    MaterialAssignClass "{{{gid("ma:" + k + n)}}}" {{\n     SourceMaterial "{n}"\n     AssignedMaterial "{dst}"\n    }}\n'
        if rows:
            if "   MaterialAssigns {\n" in text:
                text = text.replace("   MaterialAssigns {\n", "   MaterialAssigns {\n" + rows, 1)
            else:
                assert text.count("  FBXResourceClass PC {\n") == 1
                text = text.replace("  FBXResourceClass PC {\n", "  FBXResourceClass PC {\n   MaterialAssigns {\n" + rows + "   }\n", 1)
            put_file(meta, text)
        print("MAT", k, "nya kopplingar:", len(new), new)
    put_file(GF, json.dumps(guids, indent=1, sort_keys=True))


if "--mat" in sys.argv:
    forbered()
    raise SystemExit
for kd in ("svamp", "tegel"):
    tower(kd)
material()
if layer:
    put_file(MOD / "Worlds/SO_Test_GM_Layers/vattentorn.layer", riktning.lager("".join(layer)))
    (TMP / "shots.txt").write_text("\n".join(shots_all) + "\n", encoding="utf-8")
    print("lager,", len(shots_all), "bilder")
put_file(ROOT / "speltest" / "vattentorn.txt", "# skrivs av tools\\vattentorn\\gen_vattentorn.py\n" + riktning.speltest("\n".join(play_all) + "\n"))
print(len(play_all), "speltestrader")
put_file(HERE / "kontroll.txt", "\n".join(report) + "\n")
put_file(GF, json.dumps(guids, indent=1, sort_keys=True))
