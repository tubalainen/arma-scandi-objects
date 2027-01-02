r"""Sjöbod, båthus, eka: material, färgvarianter, möbler, ruiner, prefabs, lager, bildlista och speltest.

    python tools\sjobod\gen_sjobod.py        (utan .xob.meta: bara kontrollerna)

Läser hus.json (Blender), matt.json (vanillas mått) och .tmp\sjobod\site.json (tomter från tomt.py). Skriver bara under
tools\sjobod\, mod\...\Infrastructure\Nordic\Sjobod\ och Worlds\SO_Test_GM_Layers\sjobod.layer.
"""
import collections
import functools
import json
import math
import os
import re
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = Path(os.environ.get("SO_MOD", ROOT / "mod" / "SkandinaviskaObjekt"))      # SO_MOD: torrkörning mot en kopia
TMP = ROOT / ".tmp" / "sjobod"
sys.path.insert(0, str(HERE))
import matt  # noqa: E402

A = "Assets/Structures/Infrastructure/Nordic/Sjobod"
P = "Prefabs/Structures/Infrastructure/Nordic/Sjobod"
GF = HERE / "guids.json"
guids = json.loads(GF.read_text(encoding="utf-8")) if GF.exists() else {}
INFO = json.loads((HERE / "hus.json").read_text(encoding="utf-8"))
M = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
checks, NEED = [], {}
for _n in ("Sommarstugan", "Skargarden", "Eka", "Fyren"):          # egna bordstavlor: samma ram som TablePhotoFrame_01
    M["SO_Foto_" + _n] = M["TablePhotoFrame_01_base"]
YTOR = HERE / "ytor.json"
SURF = json.loads(YTOR.read_text()) if YTOR.exists() else {}
RES = TMP / "sjoytor_out.txt"                                     # översta ytan under maxhöjden, från SO_SjoStrandPlugin
if RES.exists():
    for ln in RES.read_text(encoding="utf-8", errors="replace").splitlines():
        q = ln.split()
        if len(q) > 2:
            SURF[q[1]] = float(q[2])
    YTOR.write_text(json.dumps(SURF, indent=1, sort_keys=True), encoding="utf-8")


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


@functools.lru_cache(None)
def loose(path):
    """Barnet behöver en egen Hierarchy för att följa med när huset rivs: baskedjan saknar den, och det är ett fönster, en egen
    prefab, något utan fysik eller en SCR_DestructibleEntity. Dubbel Hierarchy skadar (se NOTES.md, Radhus)."""
    t, egen = "", "/SO_" in path or "/Windows/" in path
    while path:
        f = MOD / path if (MOD / path).exists() else matt.get(path)
        x = f.read_text(encoding="utf-8-sig", errors="replace")
        t += x + "\n"
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
        path = m and m[1]
    return not re.search(r"^  Hierarchy\b", t, re.M) and bool(egen or not re.search(r"^  RigidBody\b", t, re.M) or re.search(r"^SCR_DestructibleEntity\b", t, re.M))


HIER = {}


def child(cls, ref, key, pos, yaw=0.0, pitch=0.0, scale=None):
    path = ref.split("}", 1)[-1]
    hier = bool(path) and loose(path)
    HIER[path.rsplit("/", 1)[-1]] = hier
    s = f'  {cls} : "{ref}" {{\n   ID "{gid("ent:" + key)}"\n'
    if hier:
        s += f'   components {{\n    Hierarchy "{{{gid("hier:" + key)}}}" {{\n    }}\n   }}\n'
    s += f'   coords {" ".join(num(v) for v in pos)}\n'
    if yaw % 360 or pitch:
        s += f"   angles {pitch:g} {yaw % 360:g} 0\n"
    if scale:
        s += f"   scale {scale:g}\n"
    return s + "  }\n"


def rot(x, z, yaw):
    t = math.radians(yaw)                       # yaw = kompassriktning för lokal +Z
    return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)


# ------------------------------------------------------------------ material (UV: 1 enhet = 2 m)
SD = "Assets/_SharedData/"
TEX = {
    "planks": ("{0ACA2159A24651D1}Wood/ST_WoodPlanks_01_BCR", "{32129ACB7B31034F}Wood/ST_WoodPlanks_01_NMO"),
    "grey": ("{42D93EA9992BB127}Wood/ST_WoodPlanks_02_BCR", "{7A01853B405CE3B9}Wood/ST_WoodPlanks_02_NMO"),
    "mid": ("{1AA12E733F4CD6D9}Wood/ST_WoodPlain_Mid_01_BCR", "{227995E1E63B8447}Wood/ST_WoodPlain_Mid_01_NMO"),
    "clean": ("{BC9A8DF1F2EDD684}Wood/ST_WoodPlain_Clean_01_BCR", "{844236632B9A841A}Wood/ST_WoodPlain_Clean_01_NMO"),
    "rough": ("{12F7DB7333E60620}Wood/ST_WoodPlain_Rough_01_BCR", "{6E8CE1807D694599}Wood/ST_WoodPlain_Rough_01_NMO"),
    "floorpl": ("{1DADF5196CDE6B12}Wood/ST_WoodPlanks_Floor_01_BCR", "{25754E8BB5A9398C}Wood/ST_WoodPlanks_Floor_01_NMO"),
    "stone": ("{56DCE285C3C460E5}Stone/ST_StoneWall_02_BCR", "{6E0459171AB3327B}Stone/ST_StoneWall_02_NMO"),
    "tiles": ("{B742B8A2EC5827E7}Roof/ST_Roofing_Tiles_Ceramic_01_BCR", "{8F9A0330352F7579}Roof/ST_Roofing_Tiles_Ceramic_01_NMO"),
    "tar": ("{90D434717C26D063}Roof/ST_TarPaper_BCR", "{A80C8FE3A55182FD}Roof/ST_TarPaper_NMO"),
    "metal": ("{6390F3AA091C74E1}Metal/ST_MetalPaint_Mate_1m_BCR", "{E33A5A9E39D9E660}Metal/ST_MetalPaint_Mate_1m_NMO"),
}
# planks är mycket mörkare än mid och clean: i samma kulör lyste ribborna. Rött får egen ribbkulör, de andra samma textur på båda
ROD, GUL, GRA, VIT = "0.55 0.11 0.07 1", "0.62 0.42 0.15 1", "0.3 0.31 0.31 1", "0.93 0.93 0.9 1"
MATS = {"Panel": ("planks", ROD, 1), "Lakt": ("mid", "0.27 0.052 0.033 1", 1), "Trim": ("clean", VIT, 1), "Stone": ("stone", "0.72 0.71 0.69 1", 1),
        "Tegel": ("tiles", "0.75 0.42 0.34 1", 1), "Papp": ("tar", "0.5 0.5 0.52 1", 1), "Raw": ("planks", "0.8 0.68 0.52 1", 1),
        "Beam": ("rough", "0.62 0.5 0.38 1", 1), "Deck": ("rough", "0.62 0.61 0.58 1", 1), "Golv": ("floorpl", "0.7 0.58 0.45 1", 1),
        "Metal": ("metal", "0.3 0.33 0.36 1", 2), "Tjara": ("rough", "0.2 0.15 0.11 1", 1), "Eka": ("clean", "0.88 0.88 0.85 1", 1),
        "EkaIn": ("mid", "0.6 0.42 0.26 1", 1)}


def tex(t):
    g, p = t.split("}", 1)
    return f"{g}}}{SD}{p}.edds"


def emat(name, t, col, tile, guid=None):
    return write(f"{A}/Data/{name}.emat", f'MatPBRMulti {{\n Color_1 {col}\n BCR_1 "{tex(TEX[t][0])}"\n NMO_1 "{tex(TEX[t][1])}"\n'
                 f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + name)}}}" {{\n  TilingU {tile}\n  TilingV {tile}\n }}\n Metalness_1 0\n}}\n',
                 "EMATResourceClass", guid)


XG, EG = {}, {}
for x in ("Sjobod_01", "Sjobod_01_Ruin", "Bathus_01", "Bathus_01_Ruin", "Eka_01"):
    f = MOD / f"{A}/SO_{x}.xob.meta"
    if f.exists():
        t = f.read_text(encoding="utf-8")
        XG[x] = f'{{{re.search(r"""Name "{([0-9A-F]{16})}""", t)[1]}}}{A}/SO_{x}.xob'
        for g, n in re.findall(r'"\{([0-9A-F]{16})\}' + A + r'/Data/SO_Sjo_(\w+)\.emat"', t):
            assert EG.setdefault(n, g) == g, f"{n}: olika GUID i {x}"
READY = len(XG) == 5
if READY:
    assert set(EG) == set(MATS), f"material skiljer: {set(EG) ^ set(MATS)}"
    for n, (t, c, tile) in MATS.items():
        emat(f"SO_Sjo_{n}", t, c, tile, EG[n])


def assigns(pairs, key, ind):
    s = f"{ind}Materials {{\n"
    for src, dst in pairs:
        s += f'{ind} MaterialAssignClass "{{{gid("ma:" + key + src)}}}" {{\n{ind}  SourceMaterial "{src}"\n{ind}  AssignedMaterial "{dst}"\n{ind} }}\n'
    return s + f"{ind}}}\n"


def paint(color, key, delar=("Panel", "Lakt")):
    """Materialbyten för en annan panelfärg (tom = faluröd som modellen)."""
    if not color:
        return ""
    cname, col = color
    return assigns([(f"SO_Sjo_{n}", emat(f"SO_Sjo_{n}_{cname}", "clean" if cname == "Vit" else "mid", col, 1)) for n in delar], key, "   ")


# ------------------------------------------------------------------ båthusporten: vanillas ladport målad grön, handtag nåbart från bryggan
def gate():
    src = "Assets/Structures/BuildingsParts/Doors/Data/Door_Hayloft_Woodgate"
    col = "0.2 0.33 0.24 1"
    ext = write(f"{A}/Data/SO_Sjo_Port.emat", f'MatPBRMulti : "{{660A6B53B8CCD935}}{src}.emat" {{\n Color_1 {col}\n Color_2 {col}\n MudOpacity 0.15\n DirtOpacity 0.1\n}}\n',
                "EMATResourceClass")
    inn = write(f"{A}/Data/SO_Sjo_Port_INT.emat", f'MatPBRMulti : "{{2BE395077D14930C}}{src}_INT.emat" {{\n MudOpacity 0.15\n DirtOpacity 0.1\n}}\n', "EMATResourceClass")
    pr = [("Hayloft_Woodgate", ext), ("Hayloft_Woodgate_INT", inn)]
    s = f'GenericEntity : "{M["DoorSet_Hayloft_01_woodgate_Base"]["ref"]}" {{\n ID "26326831C74F1A1C"\n components {{\n  MeshObject "{{61B367470698533A}}" {{\n'
    s += assigns(pr, "portkarm", "   ") + "  }\n }\n {\n"
    for i, (g, side) in {"568C838039DBC4B1": ("9916ABE62DCDED71", "RIGHT"), "568C838039DBC49B": ("DF1CA1470CAFA258", "LEFT")}.items():
        s += (f'  GenericEntity : "{{{g}}}Prefabs/Structures/BuildingParts/Doors/Door_Hayloft_01_woodgate_{side}_EXT_COV_B.et" {{\n   ID "{i}"\n   components {{\n    Hierarchy "{{7642683606C70747}}" {{\n     PivotID "Socket_door_{side.lower()}"\n    }}\n'
              '    MeshObject "{309366462BDAFB24}" {\n' + assigns(pr, "port" + side, "     ") + '    }\n    ActionsManagerComponent "{F32B667C3C823800}" {\n     ActionContexts {\n'
              '      UserActionContext "{50888D37F529F720}" {\n       Position PointInfo "{50888D37F0EB77E0}" {\n        Offset 0.6 1.3 0\n       }\n      }\n     }\n    }\n   }\n  }\n')
    return write(f"{P}/SO_Bathus_Port.et", s + " }\n}\n", "EntityPrefabResourceClass")


# ------------------------------------------------------------------ hus: fönster, dörrar, möbler, kontroller
MODEL = {"w72": "win_cowshed_e_130x72_1_B_white", "w142": "Win_cowshed_e_130x142_11_B_white", "door": "DoorSet_Cowshed_R_EXT_B", "gate": "DoorSet_Hayloft_01_woodgate_Base"}
FB = {"Big_01": (-.5, -.35, 0, .5, .27, .052), "Big_02": (-.275, -.385, -.045, .275, .385, .001), "Small_01": (-.2, -.3, 0, .2, .3, .03),
      "Small_02": (-.325, -.225, 0, .325, .225, .03), "A1": (-.297, -.421, 0, .297, .421, 0), "A3": (-.148, -.21, 0, .148, .21, 0)}
A3 = {"Affisch_Kraftskiva", "Affisch_Allemansratten", "Affisch_Loppis", "Affisch_Fika"}
WALKABLE = ("golv", "dack", "grund", "tak", "trappa", "loft")


def own(rel):
    return f'{{{re.search(r"""Name "{([0-9A-F]{16})}""", (MOD / (rel + ".meta")).read_text(encoding="utf-8"))[1]}}}{rel}'


def ov(a, b, m=0.02):
    return a[1] < b[2] - m and b[1] < a[2] - m and a[3] < b[4] - m and b[3] < a[4] - m and a[5] < b[6] - m and b[5] < a[6] - m


class House:
    def __init__(self, tag):
        self.tag, self.I = tag, INFO[tag]
        self.F0, self.kids, self.items, self.foot, self.sweeps = self.I["F0"], [], [], [], []
        self.BLK = [(t, x0, x1, z0, z1, y0, y1) for x0, y0, z0, x1, y1, z1, t in self.I["solids"] if t not in WALKABLE]
        for n, o in enumerate(self.I["openings"]):
            out = 1 if o["c"] > 0 else -1
            c = o["c"] + out * (0.05 if o["kind"] == "window" else o["t"] / 2 - 0.10)          # karmen nära utsidan
            y = o["y"] + (o["h"] / 2 if o["kind"] == "window" else 0)
            ref = M[MODEL[o["model"]]]["ref"] if o["model"] != "gate" else (gate() if READY else "")
            self.kids.append(child("Building" if o["kind"] == "window" else "GenericEntity", ref, f"{tag}:open{n}",
                                   (o["u"], y, c) if o["axis"] == "x" else (c, y, o["u"]), o["yaw"]))
            if tag == "Bathus" and o["model"] == "door":                                       # inåt, utåt svepte den över landtrappan (issue #1)
                import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dorrar")); import utat  # noqa: E401,E702
                self.kids[-1] = self.kids[-1][:-len("  }\n")] + utat.BATHUS_BLAD + "  }\n"; out = -out
            if o["kind"] != "window":                                                          # bladets slagyta (utåt)
                a, b = sorted((c, c + out * (2.25 if o["model"] == "gate" else 1.42)))
                self.sweeps.append((f"{o['model']} {o['c']}", (o["u"] - o["w"] / 2, o["u"] + o["w"] / 2, a, b)))

    def put(self, name, x, z, yaw=0.0, y=None, mode="mid", s=1.0, raw=False, block=True):
        """mode "mid": (x, z) = mitten; "wall": (x, z) = punkt på väggytan, yaw = väggens inåtriktning. raw: y utan bottenjustering."""
        y = self.F0 if y is None else y
        b = M[name]["b"]
        rx, rz = rot((b[0] + b[3]) / 2 * s, (b[2] - 0.01 if mode == "wall" else (b[2] + b[5]) / 2) * s, yaw)
        ox, oz, oy = x - rx, z - rz, y if raw else y - b[1] * s
        ref = own(f"Prefabs/Props/Decorations/Rekvisita/{name}.et") if name.startswith("SO_Foto") else M[name]["ref"]
        self.items.append(child("GenericEntity", ref, f"{self.tag}:furn{len(self.items)}:{name}", (ox, oy, oz), yaw, 0, None if s == 1 else s))
        q = [rot(a * s, c * s, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
        if block:
            self.foot.append((name, ox + min(p[0] for p in q), ox + max(p[0] for p in q), oz + min(p[1] for p in q), oz + max(p[1] for p in q),
                              max(y, oy + b[1] * s), oy + b[4] * s))
        return name, ox, oy, oz, yaw

    def on(self, host, name, dx, dz, yaw=0.0, maxh=None, s=1.0):
        """Sak på en möbel: (dx, dz) = husets axlar från möbelns mitt. Ytans höjd är uppmätt i Workbench (ytor.json)."""
        hn, ox, oy, oz, hy = host
        b = M[hn]["b"]
        mx, mz = rot((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, hy)
        lx, lz = rot(mx + dx, mz + dz, -hy)
        key = f"{hn}|{lx:.2f}|{lz:.2f}|{maxh or b[4] + .05:.2f}"
        NEED.setdefault(hn, []).append((key, lx, lz, maxh or b[4] + .05))
        self.put(name, ox + mx + dx, oz + mz + dz, yaw, oy + SURF.get(key, b[4] if maxh is None else maxh - .05), block=False, s=s)

    def flat(self, name, x, y, z, yaw, d, s=1.0):
        """Föremål som ligger ned i vanilla (livboj, åra): reses mot väggen, d = origos avstånd från väggen."""
        dx, dz = rot(0, d, yaw)
        self.items.append(child("GenericEntity", M[name]["ref"], f"{self.tag}:furn{len(self.items)}:{name}", (x + dx, y, z + dz), yaw, 90, None if s == 1 else s))

    def rug(self, name, x, z, yaw, y, s):
        b = M["Carpet_03_base"]["b"]
        rx, rz = rot((b[0] + b[3]) / 2 * s, (b[2] + b[5]) / 2 * s, yaw)
        self.items.append(child("GenericEntity", own(f"Prefabs/Props/Decorations/Rekvisita/SO_{name}.et"), f"{self.tag}:matta", (x - rx, y + .003, z - rz), yaw, 0, s))

    def hang(self, name, x, z, yaw, yc):
        kind = "Tavlor" if name.startswith("Tavla") else "Rekvisita"
        rel = f"Prefabs/Props/Decorations/{kind}/SO_{name}.et"
        b = FB[re.search(r"Painting((?:Big|Small)_\d\d)_base", (MOD / rel).read_text(encoding="utf-8"))[1] if kind == "Tavlor" else ("A3" if name in A3 else "A1")]
        rx, rz = rot((b[0] + b[3]) / 2, b[2] - 0.005, yaw)
        self.items.append(child("GenericEntity", own(rel), f"{self.tag}:bild:{name}", (x - rx, yc - (b[1] + b[4]) / 2, z - rz), yaw))
        hw, hh, alongx = (b[3] - b[0]) / 2, (b[4] - b[1]) / 2, yaw % 180 == 0
        u, c = (x, z) if alongx else (z, x)
        hit = [o["model"] for o in self.I["openings"] if (o["axis"] == "x") == alongx and abs(o["c"] - c) < 0.4 and abs(o["u"] - u) < o["w"] / 2 + hw + 0.06
               and o["y"] - 0.06 < yc + hh and yc - hh < o["y"] + o["h"] + 0.06]
        d = rot(0, 1, yaw)
        for nm, x0, x1, z0, z1, y0, y1 in self.foot:
            if y0 < yc + hh and y1 > yc - hh + .05 and x0 < x + d[0] * .3 + (hw if alongx else .05) and x1 > x - (hw if alongx else .05) \
                    and z0 < z + d[1] * .3 + (.05 if alongx else hw) and z1 > z - (.05 if alongx else hw):
                hit.append(nm)
        checks.append((f"{self.tag}: {name} på hel, fri vägg {hit or ''}", not hit))

    def check(self):
        for i, f in enumerate(self.foot):
            hit = [g[0] for g in self.foot[i + 1:] if ov(f, g)] + [b[0] or "bjälke" for b in self.BLK if ov(f, b, 0.03)]
            checks.append((f"{self.tag}: {f[0]} ({(f[1] + f[2]) / 2:.1f} {(f[3] + f[4]) / 2:.1f}) krockar inte {hit or ''}", not hit))
        for n, (x0, x1, z0, z1) in self.sweeps:
            r = ("", x0, x1, z0, z1, self.F0 + 0.1, self.F0 + 2.3)
            hit = [f[0] for f in self.foot if ov(r, f)] + [b[0] or "bjälke" for b in self.BLK if ov(r, b, 0.16)]
            checks.append((f"{self.tag}: slagyta {n} fri {hit or ''}", not hit))

    def reach(self, level, X, Z0, Z1, start, goals, label, extra=()):
        """Gångväg för 90 cm bred person (rutnät 5 cm, hinder uppblåsta 45 cm)."""
        G, R = 0.05, 0.44
        ob = [b[1:5] for b in self.foot + self.BLK if b[5] < level + 1.8 and b[6] > level + 0.12] + list(extra)
        nx, nz = int(2 * X / G), int((Z1 - Z0) / G)
        free = [[True] * nz for _ in range(nx)]
        for x0, x1, z0, z1 in ob + [(-99, -X, -99, 99), (X, 99, -99, 99), (-99, 99, -99, Z0), (-99, 99, Z1, 99)]:
            for i in range(max(0, int((x0 - R + X) / G)), min(nx, int((x1 + R + X) / G) + 1)):
                for k in range(max(0, int((z0 - R - Z0) / G)), min(nz, int((z1 + R - Z0) / G) + 1)):
                    free[i][k] = False

        def cell(p):
            return int((p[0] + X) / G), int((p[1] - Z0) / G)
        a = cell(start)
        seen, q = {a}, collections.deque([a])
        checks.append((f"{self.tag} {label}: start fri", free[a[0]][a[1]]))
        while q:
            i, k = q.popleft()
            for n in ((i + 1, k), (i - 1, k), (i, k + 1), (i, k - 1)):
                if 0 <= n[0] < nx and 0 <= n[1] < nz and n not in seen and free[n[0]][n[1]]:
                    seen.add(n)
                    q.append(n)
        for gn, g in goals:
            checks.append((f"{self.tag} {label} -> {gn} (90 cm)", cell(g) in seen))

    def build(self, name, dst, colors, ruincol=True):
        """Prefab per färg: byggnad + ruin + gemensam möbelprefab. colors: {ändelse: None eller (namn, färg)}."""
        fr = write(f"{P}/Furniture/SO_{name}_furniture.et", 'GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n'
                   f' ID "{gid("id:furn" + name)}"\n components {{\n  Hierarchy "{{{gid("hier:furnroot" + name)}}}" {{\n  }}\n }}\n {{\n{"".join(self.items)} }}\n}}\n', "EntityPrefabResourceClass")
        kids = "".join(self.kids) + child("GenericEntity", fr, f"{name}:furnchild", (0, 0, 0))
        out = {}
        for suf, col in colors.items():
            n = f"SO_{name}{suf}"
            ruin = write(f"{P}/Dst/{n}_Ruin.et", 'StaticModelEntity : "{A7C1BCA45681EB56}Prefabs/Structures/Core/BuildingRuin_base.et" {\n'
                         f' ID "{gid("ent:ruin" + n)}"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n   Object "{XG[name + "_Ruin"]}"\n'
                         + paint(col, n + "_ruin", ("Panel",)) + "  }\n }\n}\n", "EntityPrefabResourceClass")
            out[suf] = write(f"{P}/{n}.et", f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "{gid("id:" + n)}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{XG[name]}"
{paint(col, n)}   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:dst" + n)}}}" : "{dst}" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
  }}
 }}
 {{
{kids} }}
}}
''', "EntityPrefabResourceClass")
        return out


CT = "{%s}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Wood_%s.ct"

# ================================================================== SJÖBOD
S = House("Sjobod")
F0, LOFT, CEIL = S.F0, S.I["LOFT"], S.I["CEIL"]
D = F0 - 0.02                                                     # bryggans trall
# --- bottenvåningen: arbetsbänk med verktyg, frys, fisklådor, nät och tinor
bank = S.put("Workbench_02", 2.4, -1.30, 270, mode="wall")
S.on(bank, "ToolBox_01_red", 0, .80, 95)
S.on(bank, "FishingRope_01", 0, .10, 80)
S.on(bank, "PaintCan_01", .08, -.45, 20)
S.on(bank, "MiningLantern_01", .15, -.75, 250)
S.on(bank, "ScrubBrush_01", -.2, -.35, 70)
S.on(bank, "BeerBottle_01_brown", -.1, .48, 10)
S.put("Workbench_Vice_01", 1.86, -2.25, 270, F0 + 1.0, raw=True, block=False)
S.put("Stool_02", 1.30, -.95, 300)
S.put("FireExtinguisher_01", 1.85, -3.3, 0, mode="wall")
S.put("FirstAidBox_01", 2.05, -3.3, 0, F0 + 1.35, "wall", block=False)
S.flat("Paddle_01", 2.4, F0 + 1.72, .05, 270, .05)
frys = S.put("Freezer_01", 2.4, .55, 270, mode="wall")
S.on(frys, "Crate_01_white", 0, 0, 90)
S.put("Jerrycan_01", 2.18, 1.12, 90)
S.put("Crate_01_orange", 2.14, 1.62, 90)
S.put("Crate_01_yellow", 2.14, 1.62, 94, F0 + .20, block=False)
S.put("Crate_01_white", 2.14, 1.62, 87, F0 + .40, block=False)
S.put("FishingBuoy_01", 1.62, 1.68, 30, s=.9)
S.put("FishingNet_03", 1.74, 2.58, 90, s=.5)
hylla = S.put("ShelfOld_01", 2.4, 2.45, 270, F0 + 1.45, "wall", block=False)
S.on(hylla, "PaintCan_01", 0, -.30, 40, s=.7)
S.on(hylla, "LampKerosene_01_green", 0, .05, 0)
S.on(hylla, "SO_Foto_Eka", .02, .32, 270)
S.put("CrateWooden_01_base", -1.93, 1.55, 0)
S.put("LobsterTrapWooden_01", -1.75, 2.98, 0)
S.put("LobsterTrapWooden_01", -1.73, 2.96, 4, F0 + .39, block=False)
S.put("FishingBuoy_01", -1.72, 2.96, 70, F0 + .78, block=False, s=.9)
S.put("BoxWooden_01", -2.10, .50, 90)
S.put("BoxWooden_01", -2.10, .50, 95, F0 + .285, block=False)
S.put("Bucket_01", -.95, 3.0)
S.put("Broom_01", -.35, -3.3, 0, mode="wall")
S.put("SackUniversal_01", -1.95, -2.9, 0, s=.8)
S.put("CoatHook_01", 1.87, 3.3, 180, F0 + 1.65, "wall", block=False)
S.put("CurtainsWindow_01_small_V1", -1.35, -3.3, 0, F0 + 1.29, "wall", raw=True, block=False)
for z in (-.80, 1.40):
    S.put("LampFluorescent_01", .45, z, 0, CEIL, raw=True, block=False)
S.hang("Affisch_Allemansratten", 2.4, .62, 270, F0 + 1.75)
S.hang("Affisch_Fika", -.42, 3.3, 180, F0 + 1.6)
# --- loftet: kräftskiva vid bordet, två sängar, nattduksbord, trasmatta, tavlor
bord = S.put("TableKitchen_01", -1.05, -2.78, 0, LOFT)
S.put("ChairOld_02", -1.40, -2.08, 180, LOFT)
S.put("ChairOld_02", -.68, -2.10, 184, LOFT)
S.put("ChairOld_01", -.06, -2.78, 270, LOFT)
S.put("ChairOld_01", -2.05, -2.76, 90, LOFT)
S.on(bord, "LampKerosene_01_blue", 0, .02, 0)
S.on(bord, "PotOld_01", -.32, -.05, 15, s=.8)
S.on(bord, "CarrierFood_01", .30, -.25, 30, s=.6)
for dx, dz, q in ((-.48, .27, 0), (.12, .29, 40), (.50, -.02, 200)):
    S.on(bord, "GlassBeer_01", dx, dz, q, s=.8)
for n, dx, dz in (("brown", -.28, .28), ("empty_brown", .28, .20), ("brown", .47, .14), ("empty_green", -.55, .10)):
    S.on(bord, "BeerBottle_01_" + n, dx, dz)
S.on(bord, "RadioSmall_01_red", -.42, -.30, 10, s=.8)
sangn = S.put("Bed_01", 1.82, 2.08, 0, LOFT)
sangs = S.put("Bed_01", 1.82, -2.10, 180, LOFT)
S.put("Guitar_01", 1.0, -3.2, 180, LOFT, raw=True, block=False)       # lutad mot gaveln, inte liggande på sängen (ärende 53)
S.items[-1] = re.sub(r"coords .*", f"coords 1 {num(LOFT + .58)} -3.205", re.sub(r"\n   angles .*", "", S.items[-1])).replace("\n  }\n", "\n   angles 78 180 0\n  }\n")
S.on(sangn, "BlanketFolded_01_orange", 0, -.88, 0)
S.on(sangs, "BlanketFolded_01_green", 0, .85, 5)
natt = S.put("Nightstand_02", 2.4, .30, 270, LOFT, "wall")
S.on(natt, "AlarmClock_01_red_V1", -.10, .0, 270)
S.put("Suitcase_01", 2.4, -.52, 270, LOFT, "wall")
S.put("CardboardBox_03", .42, -2.95, 0, LOFT, s=.8)
S.put("LampInterior_01", .95, 2.95, 0, LOFT)
S.rug("Matta_BlaVit", .15, .15, 90, LOFT, .65)
for z, q in ((-3.3, 0), (3.3, 180)):
    S.put("CurtainsWindow_01_small_V1", 0, z, q, LOFT + 1.16, "wall", raw=True, block=False)
S.hang("Tavla_Small_RottHus", 2.4, -2.1, 270, LOFT + 1.02)
S.hang("Tavla_Small_Dalahast", 2.4, 2.1, 270, LOFT + 1.02)
S.hang("Tavla_Small_Midsommardans", 1.45, -3.3, 0, LOFT + 1.45)
S.hang("Affisch_Kraftskiva", -1.35, -3.3, 0, LOFT + 1.55)
S.hang("Affisch_Loppis", -1.25, 3.3, 180, LOFT + 1.45); _bort = S.items[-1]
S.on(natt, "SO_Foto_Sommarstugan", .08, .12, 250)
S.on(natt, "SO_Foto_Skargarden", .10, -.10, 285)
S.items[S.items.index(_bort)] = ""      # färre affischer (ärende 53). Platsen lämnas tom: GUID:erna följer numret i listan
# --- bryggan och fasaden
S.put("NetHanger_01_short", -2.42, -4.6, 0, D - .1, s=.65)
S.put("LobsterTrapWooden_02", -1.75, -5.45, 0, D)
S.put("LobsterTrapWooden_01", -1.75, -5.45, 6, D + .44, block=False)
S.put("FishingNet_01", -1.5, -4.50, 0, D, s=.55)
S.put("BenchWooden_01", -1.35, -3.62, 180, D, "wall")
S.put("Crate_01_white", -.72, -5.32, 80, D)
S.put("Crate_01_orange", -.72, -5.32, 84, D + .20, block=False)
S.put("FishingBuoy_01", -1.35, -4.35, 60, D + .10, block=False)
S.put("FlowerpotStreet_01_rect_short_begonia_red", 2.12, -3.55, 180, D, "wall")
S.put("DeckChair_01_turquoise", 2.08, -4.90, 195, D)
S.put("FlowerpotPelargonia_01_red", -1.45, 3.53, 0, 1.18, "wall", raw=True, block=False)
S.put("LightWall_01", -.29, -3.5, 180, 2.45, "wall", raw=True, block=False)
S.put("LightWall_01", 1.75, 3.5, 0, 2.45, "wall", raw=True, block=False)
S.flat("LifeBuoy_01", 2.07, 1.85, -3.52, 180, .02, .88)
S.check()
ST = (-2.4, -1.4, -1.3, 2.3)                                      # trappan: huvudhöjd saknas under den
S.reach(F0, 2.4, -3.3, 3.3, (.85, -2.8), [("landsidans dörr", (.6, 2.8)), ("trappans fot", (-1.9, -1.8)), ("arbetsbänken", (.4, -1.6)), ("frysen", (1.1, .5))], "sjödörren", [ST])
S.reach(LOFT, 2.4, -3.3, 3.3, (-1.9, 2.82), [("mitt på loftet", (0, 0)), ("sängen norr", (.75, 1.6)), ("sängen söder", (.75, -1.6)), ("bordet", (-.85, -1.30))], "trappans topp",
        [(-2.4, -1.34, -.6, 2.3)])
S.reach(D, 2.6, -5.9, -3.52, (.85, -4.2), [("bryggans kant", (.85, -5.4)), ("bänken", (-.15, -4.2))], "bryggan")

# ================================================================== BÅTHUS
H = House("Bathus")
F0b = H.F0
if READY:                                                         # egen eka: förtöjd i bassängen, går att placera fritt (origo = vattenlinjen)
    eka = write(f"{P}/SO_Eka_01.et", f'''GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{
 ID "{gid("id:eka")}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object "{XG["Eka_01"]}"
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   ResponseIndex "LargeDestructible"
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructionMultiPhaseComponent "{{5624A88D86EFE8BA}}" {{
   Enabled 1
   m_fBaseHealth 2000
   m_DestroySpawnObjects {{
    SCR_ParticleSpawnable "{{{gid("cmp:ekaptc")}}}" {{
     m_Particle "{{63D673751320F318}}Particles/Props/Dest_Prop_Wood_Medium.ptc"
    }}
   }}
   m_eMaterialSoundType BREAK_WOOD_SOLID
  }}
  RplComponent "{{5624A88DC2D9928D}}" {{
   Enabled 1
  }}
 }}
}}
''', "EntityPrefabResourceClass")
    H.items.append(child("GenericEntity", eka, "Bathus:eka", (-.7, .05, -1.6)))
H.put("Workbench_02", 1.9, 4.8, 180, mode="wall")
H.put("ToolBox_01_red", 2.6, 4.5, 12, F0b + 1.0, block=False)
H.put("Workbench_Vice_01", 1.2, 4.22, 180, F0b + 1.0, raw=True, block=False)
H.put("FishingNet_03", -2.95, -3.95, 0, s=.6)
H.put("BarrelMetal_01_blue", -3.38, -1.75)
H.put("Jerrycan_01", -3.62, -1.0, 90)
H.put("Jerrycan_01", -3.62, -.78, 80)
H.put("BenchWooden_01", -3.8, 1.2, 90, mode="wall")
H.put("LobsterTrapWooden_02", 3.42, -3.9, 90)
H.put("LobsterTrapWooden_02", 3.42, -2.9, 90)
H.put("LobsterTrapWooden_01", 3.44, -3.9, 94, F0b + .44, block=False)
H.put("FishingBuoy_01", 3.5, -2.20, 0, s=.9)
H.put("FishingBuoy_01", 3.45, -1.7, 200, s=.85)
hylla_b = H.put("ShelfOld_01", 3.8, 1.75, 270, F0b + 1.35, "wall", block=False)
H.on(hylla_b, "SO_Foto_Fyren", .02, -.25, 270)
H.on(hylla_b, "PaintCan_01", 0, .05, 60, s=.7)
H.on(hylla_b, "LampKerosene_01_blue", 0, .30, 0)
H.put("BoxWooden_01", 3.55, 1.6, 90)
H.put("BoxWooden_01", 3.55, 1.6, 84, F0b + .285, block=False)
H.put("Bucket_01", 3.5, .8)
H.put("FishingRope_01", 3.4, -.4, 90)
H.put("Broom_01", -1.3, 4.8, 180, mode="wall")
H.put("ToolBox_02_lightblue", 1.7, 4.55, 0, F0b + 1.0, block=False)
H.put("StepladderWooden_01", 3.45, 4.55, 0)
for z in (-2.4, 0.0, 2.4):
    H.put("LampFluorescent_01", 0, z, 0, 3.32, raw=True, block=False)
for i, z in enumerate((1.75, 2.05)):
    H.flat("Paddle_01", -3.8, F0b + 1.65, z, 90, .05)
H.flat("LifeBuoy_01", 3.8, F0b + 1.55, -1.4, 270, .02)
H.hang("Affisch_Allemansratten", -.75, 4.8, 180, F0b + 1.6)
H.hang("Affisch_Dansband", .1, 4.8, 180, F0b + 1.65)
H.put("LightWall_01", -1.25, 5.0, 0, 2.75, "wall", raw=True, block=False)
H.put("LightWall_01", 2.9, -5.0, 180, 2.75, "wall", raw=True, block=False)
H.check()
BAS = [(-2.0, 2.0, -4.8, 2.0)]
H.reach(F0b, 3.8, -4.8, 4.8, (-2.4, 4.2), [("arbetsbänken", (1.9, 3.4)), ("badtrappan", (1.31, 2.5)), ("höger brygga", (2.5, -4.3)), ("vänster brygga", (-2.5, -2.5)), ("bänken", (-2.7, 1.2))],
        "landdörren", BAS)

bad = [t for t, ok in checks if not ok]
RD = {n: M[n]["ref"] for n in NEED}
(TMP / "sjoytor.txt").write_text("".join(f"P {RD[n]}\n" + "".join(f"M {k} {a:.3f} {b:.3f} {c:.2f}\n" for k, a, b, c in dict.fromkeys(v)) for n, v in NEED.items()), encoding="utf-8")
print("egen Hierarchy:", ", ".join(sorted(k for k, v in HIER.items() if v)))
print("ärver/behöver inte:", ", ".join(sorted(k for k, v in HIER.items() if not v)))
print("ytor uppmätta:", sum(k[0] in SURF for v in NEED.values() for k in v), "av", sum(map(len, NEED.values())))
(HERE / "kontroll.txt").write_text("\n".join(f"{'OK ' if ok else 'FEL'} {t}" for t, ok in checks) + "\n", encoding="utf-8")
print(f"kontroller: {len(checks) - len(bad)}/{len(checks)} OK, {len(S.items)} + {len(H.items)} föremål, {len(S.kids)} + {len(H.kids)} fönster/dörrar")
for t in bad:
    print("  FEL", t)

# ================================================================== prefabs, lager, bilder, speltest
if READY:
    REF = {"Sjobod" + k: v for k, v in S.build("Sjobod_01", CT % ("E97151493E89A500", "Medium"), {"": None, "_Gul": ("Gul", GUL), "_Gra": ("Gra", GRA), "_Vit": ("Vit", VIT)}).items()}
    REF |= {"Bathus" + k: v for k, v in H.build("Bathus_01", CT % ("C8A780CB94131214", "Large"), {"": None, "_Gra": ("Gra", GRA)}).items()}
    for k, v in REF.items():
        print("PREFAB", k, v)
VIEWS = {
    "Sjobod": [("vatten", (-9, 3.2, -16), (0, 2.6, 0)), ("land", (9, 3.6, 13), (0, 2.8, 0)), ("dorr", (.9, 2.0, -5.7), (-.6, 1.7, -3)), ("inne", (.2, 2.05, 2.9), (1.6, 1.2, -2)),
               ("inne2", (1.0, 2.05, -2.9), (-1.5, 1.6, 2)), ("loft", (-1.9, 4.9, 2.9), (1.2, 3.8, -1.6)), ("loft2", (1.0, 4.9, -2.9), (.2, 3.9, 2))],
    "Bathus": [("vatten", (-9, 3.0, -17), (0, 2.4, 0)), ("land", (10, 4, 15), (0, 2.4, 0)), ("port", (2.5, 2.2, -11), (0, 1.8, 0)), ("inne", (-3.3, 2.3, 4.4), (1.2, 1.0, -3)),
               ("inne2", (2.8, 2.2, -4.2), (-1.5, 1.2, 4)), ("bank", (-.6, 2.2, 2.4), (2.2, 1.4, 4.8)), ("eka", (-2.4, 2.0, .9), (-.6, .3, -1.8))]}
WALK = {
    "Sjobod": [("brygga-dorr", (.85, 1.37, -5.3), (.85, 1.37, -2.6)), ("landtrappa-dorr", (.6, 1.45, 4.6), (.6, 1.37, 2.6)), ("rakt-igenom", (.7, 1.37, -2.6), (.6, 1.37, 2.6)),
               ("till-trappan", (.4, 1.37, -2.3), (-1.9, 1.37, -1.95)), ("trappa", (-1.915, 1.37, -1.45), (-1.915, 4.18, 2.3)), ("loft", (-1.9, 4.18, 2.8), (.3, 4.18, 2.6)),
               ("loft-mitt", (.2, 4.18, 2.4), (.2, 4.18, -1.7))],
    "Bathus": [("landtrappa-dorr", (-2.4, 1.55, 6.6), (-2.4, 1.52, 3.9)), ("bakre-brygga", (-2.4, 1.52, 3.4), (2.6, 1.52, 3.3)), ("hoger-brygga", (2.5, 1.52, 3.0), (2.5, 1.52, -4.3)),
               ("vanster-brygga", (-2.5, 1.52, 3.0), (-2.5, 1.52, -2.6)), ("ur-vattnet", (1.31, -.4, -.9), (1.31, 1.55, 2.1)), ("ut-genom-porten", (0, 1.3, -4), (0, 1.3, -7.4))]}


def direction(c, t):
    d = [b - a for a, b in zip(c, t)]
    n = math.hypot(*d)
    return [v / n for v in d]


def f3(v):
    return " ".join(f"{q:.3f}" for q in v)


for tag, w in WALK.items():
    ln = [f"H SO_{tag}_01.et"] + [f"W {n} {f3(a)} {f3(b)}" for n, a, b in w] + [f"C {tag}_{n} {f3(c)} {f3(direction(c, t))}" for n, c, t in VIEWS[tag]]
    (TMP / f"sjotest_{tag}.txt").write_text("\n".join(ln + [ln[len(w) + 1].replace("vatten", "fore"), "B"]) + "\n", encoding="utf-8")
if READY and (TMP / "site.json").exists():
    lager, shots = "", []
    for n, s in enumerate(json.loads((TMP / "site.json").read_text())):
        k, yaw = s["kind"], s["yaw"]
        lager += f'SCR_DestructibleBuildingEntity SO_SJO_{n + 1} : "{REF[k]}" {{\n coords {num(s["x"])} {num(s["y"] - s["ground"])} {num(s["z"])}\n angles 0 {yaw:g} 0\n}}\n'
        for vn, c, t in VIEWS[k.split("_")[0]][:2 if "_" in k else 99]:
            (cx, cz), d = rot(c[0], c[2], yaw), direction(c, t)
            dx, dz = rot(d[0], d[2], yaw)
            shots.append(f"{k}_{vn}|{s['x'] + cx:.2f} {s['y'] + c[1]:.2f} {s['z'] + cz:.2f}|{dx:.3f} {d[1]:.3f} {dz:.3f}")
    put_file(MOD / "Worlds/SO_Test_GM_Layers/sjobod.layer", riktning.lager(lager))
    (TMP / "shots.txt").write_text("\n".join(shots) + "\n", encoding="utf-8")
    print("lager och", len(shots), "bilder")
GF.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
