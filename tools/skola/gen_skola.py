r"""Tegelskola (1960-70-tal) genom re-skin av vanilla Barracks_E_03 (bara arv och nya filer).

- Tegelmaterial: ärver vanilla EXT_Barracks_E_03_Walls och byter alla fyra lagren mot
  ST_Bricks_Clean_01 (rött fasadtegel) med en mörkare röd ton; fjärr-LOD och ruinens väggar tonas.
- Möblering: kopia av vanilla Barracks_USSR_03_furniture_02 där logement/sovjet-saker tas bort,
  tavlorna byts mot våra SO_Tavla_* (samma ram-bas = samma mått och upphängning) och klassrum
  (bänkrader, kateder, svarta tavlor, väggtavlor) läggs till efter rummen i tools\skola\rooms.json.
- Prefab: kopia av vanilla Barracks_USSR_03_brick.et (förälder Barracks_03_base) med vår möblering
  och tegelmaterialen.

GUID:er i tools\skola\guids_skola.json (egen fil: andra trådar skriver tools\guids.json).

    python tools\skola\gen_skola.py
"""
from __future__ import annotations

import json
import math
import re
import secrets
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
HARN = ROOT.parent / "workbench-api-baseline" / "tools"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
VSRC = ROOT / ".tmp" / "skola" / "vanilla"
GUIDS = HERE / "guids_skola.json"
CFG = json.loads((HERE / "skola.json").read_text(encoding="utf-8"))
guids: dict[str, str] = json.loads(GUIDS.read_text()) if GUIDS.exists() else {}
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]


def gid(key: str) -> str:
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def meta(rel: str, cls: str) -> str:
    lines = ["MetaFileClass {", f' Name "{{{gid(rel)}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLATFORMS):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    lines += [" }", "}", ""]
    return "\n".join(lines)


def write(rel: str, text: str, cls: str) -> str:
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parents[1] / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter
    path = MOD / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    (MOD / (rel + ".meta")).write_text(meta(rel, cls), encoding="utf-8", newline="\n")
    return f"{{{gid(rel)}}}{rel}"


def emat(rel: str, cls: str, parent: str, props: dict[str, str]) -> str:
    if (MOD / rel).exists() and "nya_material" not in sys.argv:           # tonerna är efterjusterade (tools\ljus): en omkörning får inte ta tillbaka dem
        return "{" + gid(rel) + "}" + rel
    body = "".join(f" {k} {v}\n" for k, v in props.items())
    return write(rel, f'{cls} : "{parent}" {{\n{body}}}\n', "EMATResourceClass")


def uid(key: str) -> str:
    return "{" + gid("id:" + key) + "}"


def vanilla(path: str) -> str:
    f = VSRC / path
    if not f.exists():
        pak = subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "find", str(DATA), path],
                             capture_output=True, text=True).stdout.split()[0]
        subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "extract", str(DATA / pak), path, str(VSRC)],
                       check=True, capture_output=True)
    return f.read_text(encoding="utf-8")


def own(folder: str, name: str) -> str:
    m = (MOD / folder / f"{name}.et.meta").read_text(encoding="utf-8")
    g = re.search(r'Name "\{([0-9A-F]{16})\}', m).group(1)
    return f"{{{g}}}{folder}/{name}.et"


A = "Assets/Structures/Houses/Nordic/Skola/Data/"
P = "Prefabs/Structures/Houses/Nordic/"
BAR = "Assets/Structures/Military/Houses/Barracks_E_03/"

# --- Material --------------------------------------------------------------------------------
BRICK_BCR = '"{63A5BA526E991FD8}Assets/_SharedData/Brick/ST_Bricks_Clean_01_BCR.edds"'
BRICK_NMO = '"{5B7D01C0B7EE4D46}Assets/_SharedData/Brick/ST_Bricks_Clean_01_NMO.edds"'
RED = CFG["brick_colors"]          # per lager 1..4, multipliceras med texturen
TILING = CFG["brick_tiling"]


def brick_props(tag: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for k in (1, 2, 3, 4):
        out[f"Color_{k}"] = RED[k - 1]
        out[f"BCR_{k}"] = BRICK_BCR
        out[f"NMO_{k}"] = BRICK_NMO
        out[f"UVTransform_{k}"] = (f'MatUVTransform "{uid(tag + str(k))}" {{\n  TilingU {TILING}\n'
                                   f"  TilingV {TILING}\n }}")
    return out


WALLS = emat(A + "SO_Skola_Walls_Tegel.emat", "MatPBRMulti",
             "{68E53D725C61B7CA}" + BAR + "Data/EXT_Barracks_E_03_Walls.emat", brick_props("uvw"))
MLOD = emat(A + "SO_Skola_MLOD_Tegel.emat", "MatPBRBasic",
            "{3BC5CB714D77949C}" + BAR + "Data/EXT_Barracks_E_03_MLOD.emat", {"Color": CFG["mlod_color"]})
RUIN_WALLS = emat(A + "SO_Skola_Walls_Ruin_Tegel.emat", "MatPBRMulti",
                  "{670CBBB47F36B6D5}" + BAR + "Dst/Data/EXT_Barracks_E_03_Walls_Ruin.emat", brick_props("uvr"))
RUIN_MLOD = emat(A + "SO_Skola_Ruin_MLOD_Tegel.emat", "MatPBRBasic",
                 "{A02E5F8C84B420E4}" + BAR + "Dst/Data/Barracks_E_03_Ruin_MLOD.emat", {"Color": CFG["mlod_color"]})


def assigns(pairs: list[tuple[str, str]], key: str) -> str:
    out = "   Materials {\n"
    for src, dst in pairs:
        out += (f'    MaterialAssignClass "{uid(key + src)}" {{\n     SourceMaterial "{src}"\n'
                f'     AssignedMaterial "{dst}"\n    }}\n')
    return out + "   }\n"


RUIN = write(P + "Dst/SO_Skola_Tegel_Ruin.et", (
    'StaticModelEntity : "{9F988067B50D9D94}Prefabs/Structures/Military/Houses/Barracks_E_03/Dst/Barracks_E_03_Ruin.et" {\n'
    ' ID "5CAE9B8BF56E4173"\n components {\n  MeshObject "{5CAE9B8B9983D35F}" {\n'
    + assigns([("EXT_Barracks_E_03_Walls_Ruin", RUIN_WALLS), ("Barracks_E_03_Ruin_MLOD", RUIN_MLOD)], "ruin")
    + "  }\n }\n}\n"), "EntityPrefabResourceClass")

# --- Möblering -------------------------------------------------------------------------------
FURN_SRC = "Prefabs/Structures/Military/Houses/Barracks_E_03/Furniture/Barracks_USSR_03_furniture_02.et"
FURN_REF = "{5D6CC5206AF8FE32}" + FURN_SRC


def parse_children(text: str):
    """Barnen i en BuildingFurniture-prefab -> (huvud, [(klass, ref, kropp)], svans).
    kropp = raderna inne i entitetens block (ID, coords, angles, components ...)."""
    lines = text.split("\n")
    # barnblocket börjar med raden " {" efter ID-raden och slutar med " }" före sista "}"
    start = next(i for i, l in enumerate(lines) if l == " {")
    end = max(i for i, l in enumerate(lines) if l == " }")
    head, body, tail = lines[:start + 1], lines[start + 1:end], lines[end:]
    ents = []
    i = 0
    hdr = re.compile(r'^  (\$grp )?(\w+) : "(\{[0-9A-F]{16}\}[^"]+)" \{$')
    while i < len(body):
        m = hdr.match(body[i])
        if not m:
            raise ValueError(f"unexpected line {body[i]!r}")
        grp, cls, ref = m.group(1), m.group(2), m.group(3)
        j = i + 1
        depth = 1
        block = []
        while depth:
            l = body[j]
            depth += l.count("{") - l.count("}")
            if depth:
                block.append(l)
            j += 1
        if grp:
            # items: "   {" ... "   }"
            k = 0
            while k < len(block):
                assert block[k] == "   {", block[k]
                d = 1
                item = []
                k += 1
                while d:
                    l = block[k]
                    d += l.count("{") - l.count("}")
                    if d:
                        item.append(l[1:])      # en nivå mindre indrag
                    k += 1
                ents.append((cls, ref, item))
        else:
            ents.append((cls, ref, block))
        i = j
    return head, ents, tail


def coords(body: list[str]) -> list[float]:
    for l in body:
        m = re.match(r"\s*coords (\S+) (\S+) (\S+)", l)
        if m:
            return [float(v) for v in m.groups()]
    return [0.0, 0.0, 0.0]


def emit(cls: str, ref: str, body: list[str]) -> str:
    return f'  {cls} : "{ref}" {{\n' + "".join(l + "\n" for l in body) + "  }\n"


def name_of(ref: str) -> str:
    return ref.rsplit("/", 1)[1][:-3]


REMOVE = re.compile(CFG["remove_regex"])
SWAP = CFG["paintings"]            # vanilla-ram -> våra motiv i tur och ordning
TAV = "Prefabs/Props/Decorations/Tavlor"

head, ents, tail = parse_children(vanilla(FURN_SRC))
kept: list[tuple[str, str, list[str]]] = []
removed: dict[str, int] = {}
swapped: list[str] = []
used = {k: 0 for k in SWAP}
removed_pos: list[list[float]] = []
for cls, ref, body in ents:
    n = name_of(ref)
    if REMOVE.search(n):
        removed[n] = removed.get(n, 0) + 1
        removed_pos.append(coords(body))
        continue
    frame = re.match(r"(Painting(?:Big|Small)_0[12])_V\d+$", n)
    if frame and frame.group(1) in SWAP:
        lst = SWAP[frame.group(1)]
        motif = lst[used[frame.group(1)] % len(lst)]
        used[frame.group(1)] += 1
        swapped.append(f"{n} -> {motif}")
        ref = own(TAV, f"SO_Tavla_{motif}")
    kept.append((cls, ref, body))

# --- Utplacering --------------------------------------------------------------------------------
added: list[tuple[str, str, list[str]]] = []
report: list[str] = []


def put(key: str, ref: str, x: float, y: float, z: float, yaw: float) -> None:
    body = [f'   ID "{gid("id:klass:" + key)}"', f"   coords {x:.3f} {y:.3f} {z:.3f}"]
    if yaw:
        body.append(f"   angles 0 {yaw:g} 0")
    added.append(("GenericEntity", ref, body))


# --- Fasadtext, klocka och klotter (tools\skola\make_klotter.py ritar texturen) ----------------
# Vanilla-klottrets platta mesher (Graffiti_*_V1) visar var sin ruta av sin atlas. Vi byter atlasen
# mot vår egen (samma rutor) och färgen: vit för SKOLA och sprayklottret, blå kulspets för hjärtat.
GR = "{D0238C6ADFBEFBC1}Assets/Structures/BuildingsParts/Graffiti/Graffiti_01/Data/Graffiti_01.emat"
D = "Assets/Structures/Houses/Nordic/Skola/Data/"
ATLAS = {"A": "{0B7911CA647B93A6}" + D + "SO_Skola_Text_A.edds",
         "B": "{4FD0D82EA4863863}" + D + "SO_Skola_KlotterB_A.edds",
         "C": "{219DE67791E7D6EB}" + D + "SO_Skola_KlotterC_A.edds",
         "D": "{688EBC13B22869C0}" + D + "SO_Skola_KlotterD_A.edds"}
COLOR = {"Vit": ("0.93 0.93 0.9 1", "0.988"), "Skylt": ("0.97 0.97 0.95 1", "1"),
         "Penna": ("0.02 0.04 0.3 1", "1"), "Tusch": ("0.02 0.02 0.025 1", "0.95"),
         "Rod": ("0.35 0.02 0.02 1", "0.95")}
for _v in "EFGHIJKLMNO":   # personal-klottrets atlaser (GUID ur .edds.meta när de är importerade)
    _m = MOD / D / f"SO_Skola_Klotter{_v}_A.edds.meta"
    if _m.exists():
        ATLAS[_v] = re.search(r'Name "(\{[0-9A-F]+\}[^"]+)"', _m.read_text(encoding="utf-8")).group(1)
GRAF = "Prefabs/Structures/BuildingParts/Graffiti/"
SLOT = {"PAM": "{1F54D9E5E0F03152}" + GRAF + "Graffiti_Pamatujeme_V1.et",
        "FIA": "{52DF7372676313FC}" + GRAF + "Graffiti_FIA_V1.et",
        "PEACE": "{3E49A2FF5FFE1CA8}" + GRAF + "Graffiti_Peace_V1.et",
        "EVERON": "{BE040FF3E42C9D24}" + GRAF + "Graffiti_Everon_V1.et",
        "ANAR": "{A46242F569F68E38}" + GRAF + "Graffiti_Anarchy_V1.et"}
_mats: dict = {}


def text_mat(atlas, color):
    if (atlas, color) not in _mats:
        c, am = COLOR[color]
        _mats[(atlas, color)] = emat(D + f"SO_Skola_Text{atlas}_{color}.emat", "MatPBRDecal", GR,
                                     {"Color": c, "AlphaMul": am, "OpacityMap": f'"{ATLAS[atlas]}"'})
    return _mats[(atlas, color)]


def decal(name, atlas, slot, color):
    return write(f"Prefabs/Structures/BuildingParts/Skola/SO_Skola_Text_{name}.et", (
        f'GenericEntity : "{SLOT[slot]}" {{\n ID "5E047E6807CD4EE2"\n components {{\n  MeshObject "{{5E047E6807CD4ED7}}" {{\n'
        + assigns([("Graffiti_01", text_mat(atlas, color))], "text" + name) + "  }\n }\n}\n"), "EntityPrefabResourceClass")


def put_s(key, ref, x, y, z, yaw, scale, roll=0.0):
    put(key, ref, x, y, z, yaw)
    body = added[-1][2]
    if roll:
        body[:] = [l for l in body if "angles" not in l] + [f"   angles 0 {yaw:g} {roll:.1f}"]
    if scale != 1:
        body.append(f"   scale {scale:g}")


NORTH_Z, SOUTH_Z, EAST_X, WEST_X = 5.34, -7.26, 26.54, -26.49  # uppmätta ytterytor (local)
# korridorens norra vägg (mot korridoren) mäts per ställe: z 0.90-1.06; 1.24 är rumssidan
DX = 11.5                                       # huvudentrén mitt på norra fasaden
put_s("fasad:skola", decal("SKOLA", "A", "PAM", "Skylt"), DX, 11.62, NORTH_Z + 0.02, 0, 2.9)
put_s("fasad:klocka", "{D51E223FD6EDB039}Prefabs/Props/Furniture/ClockWall_01.et", DX, 8.1, NORTH_Z + 0.005, 0, 3.0)
rng = __import__("random").Random(2002)
tilt = lambda: rng.choice((-1, 1)) * rng.uniform(3, 11)
# (namn, atlas, ruta, färg, x, y, z, yaw, skala)  yaw: 180 = mot söder/in i korridoren, 90 öster, 270 väster
KLOTTER = [
    ("Tubalainen", "A", "EVERON", "Vit", -19.0, 1.25, SOUTH_Z - 0.02, 180, 1.35),
    ("Snopp", "A", "FIA", "Vit", -4.0, 1.35, SOUTH_Z - 0.02, 180, 1.8),
    ("Snippa", "A", "PEACE", "Vit", 6.0, 1.35, SOUTH_Z - 0.02, 180, 1.5),
    ("Hjarta", "A", "ANAR", "Penna", -15.0, 5.75, 1.03 - 0.01, 180, 0.8),
    # easter eggs ute (vit spray)
    ("ImCrimson", "B", "PAM", "Vit", 17.0, 1.2, SOUTH_Z - 0.02, 180, 1.2),
    ("Manfred", "B", "EVERON", "Vit", 22.6, 1.4, SOUTH_Z - 0.02, 180, 1.15),
    ("Ares", "B", "FIA", "Vit", EAST_X + 0.02, 1.3, -4.0, 90, 1.4),
    ("Walish", "B", "PEACE", "Vit", EAST_X + 0.02, 1.35, 3.0, 90, 1.2),
    ("Kontrolldon", "B", "ANAR", "Vit", WEST_X - 0.02, 1.35, -4.0, 270, 1.2),
    ("Weasel", "C", "PAM", "Vit", WEST_X - 0.02, 1.2, 3.0, 270, 1.3),
    ("Kefflo", "C", "EVERON", "Vit", -15.0, 1.3, NORTH_Z + 0.02, 0, 1.15),
    # easter eggs inne (tusch/penna, små)
    ("William", "C", "FIA", "Tusch", -19.75, 2.2, 1.03 - 0.01, 180, 0.45),
    ("Anton", "C", "PEACE", "Penna", -25.0, 2.2, 1.03 - 0.01, 180, 0.35),
    ("Lukas", "C", "ANAR", "Tusch", -23.0, 5.6, 1.03 - 0.01, 180, 0.35),
    ("Basun", "D", "PAM", "Penna", -24.5, 9.1, 1.03 - 0.01, 180, 0.45),
]
# personal-klottret: tools\skola\personal_klotter.json (personal.py), en prefab per smeknamn
_pk = HERE / "personal_klotter.json"
_np = 0
if _pk.exists():
    for o in json.loads(_pk.read_text(encoding="utf-8")):
        if o["atlas"] not in ATLAS:
            continue
        safe = re.sub(r"[^A-Za-z0-9]", "", o["namn"].replace("ö", "o").replace("Ö", "O"))
        x, y, z = o["pos"]
        put_s("personal:" + o["namn"], decal("P_" + safe, o["atlas"], o["ruta"], o["farg"]), x, y, z, o["yaw"], o["skala"], o["lut"])
        _np += 1
report.append(f"personal-klotter: {_np} st")
for name, atlas, slot, color, x, y, z, yaw, sc in KLOTTER:
    put_s("klotter:" + name, decal(name, atlas, slot, color), x, y, z, yaw, sc, tilt())
report.append(f"fasad: SKOLA + klocka över entrén (norr); {len(KLOTTER)} klotter ute och inne, snett skrivna")

# --- Anslagstavlor: papperslagret (vanilla NoticeBoard_Motor_Pool) med våra affischer ------------
# tools\skola\make_anslag.py ritar om vanilla-texturen; varje NoticeBoardCork_01 får lagret som syskon
# med samma coords/angles, i tur och ordning variant A, B, C.
ANSLAG = {}
for v in "ABC":
    m = MOD / D / f"SO_Skola_Anslag{v}_BCR.edds.meta"
    if m.exists():
        g = re.search(r'Name "(\{[0-9A-F]+\})', m.read_text(encoding="utf-8")).group(1)
        mat = emat(D + f"SO_Skola_Anslag{v}.emat", "MatPBRBasic",
                   "{92442E76D55E8F36}Assets/Props/Civilian/NoticeBoardCork_01/Data/NoticeBoardCork_01_US.emat",
                   {"BCRMap": f'"{g}{D}SO_Skola_Anslag{v}_BCR.edds"'})
        ANSLAG[v] = write(f"Prefabs/Structures/BuildingParts/Skola/SO_Skola_Anslag{v}.et", (
            'GenericEntity : "{83E6FF1C73E92AA3}Prefabs/Props/Civilian/NoticeBoardCork_01_posters.et" {\n'
            ' ID "F0DBA538AC2A0552"\n components {\n  MeshObject "{5872F0EB7FA40561}" {\n'
            + assigns([("NoticeBoardCork_01_US", mat)], "anslag" + v) + "  }\n }\n}\n"), "EntityPrefabResourceClass")
if ANSLAG:
    boards = [e for e in kept if name_of(e[1]) == "NoticeBoardCork_01"]
    for i, (cls, ref, body) in enumerate(boards):
        v = "ABC"[i % 3]
        nb = [f'   ID "{gid(f"id:anslag:{i}")}"'] + [l for l in body if re.match(r"\s*(coords|angles|scale) ", l)]
        added.append(("GenericEntity", ANSLAG[v], nb))
    report.append(f"anslagstavlor: {len(boards)} st fyllda med våra affischer")

# --- Rummen (tools\skola\inredning.py): klassrum, matsal, bibliotek, slöjdsalar m.m. ---------------
import inredning  # noqa: E402


def vinkel(body: list[str]) -> float:
    return next((float(m.group(1)) for l in body if (m := re.match(r"\s*angles \S+ (\S+)", l))), 0.0)


fore = len(kept) + len(added)
inne = inredning.Skola(own, kept, name_of, coords, vinkel)
for cls, ref, body in added:                             # klotter och anslag upptar sin plats på väggen
    n, k = name_of(ref), next((float(l.split()[1]) for l in body if l.strip().startswith("scale")), 1.0)
    b = [v * k for v in inne.matt(n)]; p = coords(body); f = inredning.vaning(p[1]); inredning.VAN["_"] = [ref, b]
    inne.lad.append((*inne.lada("_", *p, vinkel(body)), n, f, None, -1))
inne.alla()
fel = inne.kontroll()
kept = [e for e in inne.kvar if e is not None]
import slit  # noqa: E402
slit.spara(inne, None)
for f in range(3):                                       # slitaget på väggar och golv, en modell per våning
    if f"SO_Skola_Slitage_{f}" in inredning.EGNA:
        inne.ut.append((f"{f}:slit", inne.ref(f"SO_Skola_Slitage_{f}"), 0., inredning.GOLV[f], 0., 0., None))
for key, ref, x, y, z, yaw, vinklar in list(inne.ut):   # en stickad mössa på hatthyllan ovanför varje krokrad
    if (h_ := name_of(ref).removeprefix("SO_Skola_Krokrad_")) in ("A", "B"):
        dx, dz = inredning.rot(*((-.34, .15), (.41, .14))[h_ == "B"], yaw); inne.ut.append((key + ":mossa", own("Prefabs/Props/Nordic/Skola", f"SO_Skola_Mossa_{h_}"), x + dx, y + 1.709, z + dz, (yaw + (35, 160)[h_ == "B"]) % 360, None))
for key, ref, x, y, z, yaw, vinklar in inne.ut:
    put("inne:" + key, ref, x, y, z, yaw)
    if vinklar:
        added[-1][2][:] = [l for l in added[-1][2] if "angles" not in l] + [f"   angles {vinklar}"]
# Skåpet (Cupboard_01_F) med tydligare nötta kanter: spelets material, där lagret för nötning (lager 2) breddas. Bara skolans exemplar
SKAP = emat("Assets/Structures/Houses/Nordic/Skola/Inredning/Data/SO_Skola_Skap.emat", "MatPBRMulti", "{5C072E586A80136B}Assets/Props/Furniture/Cupboard_01/data/Cupboard_01_F.emat",
            {"Color_2": "0.70 0.50 0.29 1", "MaskOffset_2": "0.16", "Color_1": "0.40 0.185 0.062 1"})
for _, ref, body in added:
    if name_of(ref) == "Cupboard_01_F":
        body[1:1] = ["   components {", '    MeshObject "{5872F0EB7FA40561}" {'] + ["  " + l for l in assigns([("Cupboard_01_F", SKAP)], body[0]).rstrip("\n").split("\n")] + ["    }", "   }"]
report.append(f"inredning: {len(inne.ut)} nya, {sum(inne.borta.values())} av spelets saker borta; platser {inne.platser}")
report.append("golv som nås med 90 cm fri gång (våning, rum, längd m, yta m2): " + " ".join(f"{f}{r} {l}/{n}" for f, r, l, n in inne.rap))
print("\n".join(fel) if fel else "KONTROLL OK: allt inne i rummen, inga överlapp, dörrarna fria, 90 cm innanför varje dörr")

furn_text = "\n".join(head) + "\n" + "".join(emit(*e) for e in kept + added) + "\n".join(tail)
FURN = write(P + "Furniture/SO_Skola_Tegel_furniture.et", furn_text, "EntityPrefabResourceClass")

# --- Byggnaden -------------------------------------------------------------------------------
bt = vanilla("Prefabs/Structures/Military/Houses/Barracks_E_03/Barracks_USSR_03_brick.et")
assert bt.count(FURN_REF) == 2, bt.count(FURN_REF)
bt = bt.replace(FURN_REF, FURN)
mesh = ('  MeshObject "{506EDA9D46FC6C06}" {\n'
        + assigns([("EXT_Barracks_E_03_Walls", WALLS), ("EXT_Barracks_E_03_MLOD", MLOD)], "skola") + "  }\n"
        '  SCR_DestructibleBuildingComponent "{65A0DE3117AEAC85}" {\n   m_aEffects {\n'
        f'    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_sRuinsPrefab "{RUIN}"\n    }}\n   }}\n  }}\n')
first, rest = bt.split("\n", 2)[0:2], bt.split("\n", 2)[2]
assert first[1].startswith(" ID "), first
bt = first[0] + "\n" + first[1] + "\n components {\n" + mesh + " }\n" + rest
# Dörrar som stod i vägen när de var öppna (mätta 2026-12-26, tools\dorrar) slår åt andra hållet: de två bakdörrarna och takdörrarna utåt
# (inåt täckte de källardörren) och klassrumsdörrarna, en per våning, ut i korridoren (inåt stängde de gången till bänkarna).
import sys as _sys; _sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dorrar")); import utat  # noqa: E401,E402,E702
for rel, text in utat.innerdorr().items():
    (MOD / rel).parent.mkdir(parents=True, exist_ok=True); (MOD / rel).write_text(text, encoding="utf-8", newline="\n")
bt = utat.skola(bt)
# Slitage på innerdörrarna: ett barn till dörrbladet, som på brandstationen. Bladet själv är spelets och rörs inte, så alla dörrar av samma sort är lika.
# Bara EN sorts slitage per dörrblad: blandas två får klienterna den första på alla dörrar (serverprovet 2026-12-31).
nd = 0
for sats, blad, s_ in (("DoorSet_Village_E_01_L_INT_COV_B", "5668D20503330112", "V_A"), ("DoorSet_Village_E_01_R_INT_COV_B", "55649319921183B4", "H_B")):
    if f"SO_Skola_Dorrslit_{s_}" not in inredning.EGNA:
        continue
    a = bt.index(f"/{sats}.et\" {{\n"); e = bt.index("\n  }\n", a); delar = bt[a:e].split("\n    coords 0 0 0\n   }")
    for i in range(len(delar) - 1):
        did = re.findall(r'^    ID "(\w+)"', delar[i], re.M)[-1]
        delar[i] += ('\n    coords 0 0 0\n    {\n     GenericEntity {\n      ID "%s"\n      {\n       GenericEntity : "%s" {\n        ID "%s"\n        coords 0 0 0\n       }\n      }\n     }\n    }\n   }'
                     % (blad, inne.ref(f"SO_Skola_Dorrslit_{s_}"), gid("id:dorrslit:" + did)))
        nd += 1
    bt = bt[:a] + "".join(delar) + bt[e:]
report.append(f"slitage på {nd} innerdörrar")
SKOLA = write(P + "SO_Skola_Tegel.et", bt, "EntityPrefabResourceClass")

# Samma skola utan klotter (ägaren 2026-12-23): egen möblering utan textdekalerna, men skylten SKOLA sitter kvar.
rena = [e for e in kept + added if not (name_of(e[1]).startswith("SO_Skola_Text_") and name_of(e[1]) != "SO_Skola_Text_SKOLA")]
REN_F = write(P + "Furniture/SO_Skola_Tegel_UtanKlotter_furniture.et",
              "\n".join(head) + "\n" + "".join(emit(*e) for e in rena) + "\n".join(tail), "EntityPrefabResourceClass")
assert bt.count(FURN) == 2
REN = write(P + "SO_Skola_Tegel_UtanKlotter.et", bt.replace(FURN, REN_F), "EntityPrefabResourceClass")
report.append(f"utan klotter: {len(kept + added) - len(rena)} dekaler borta, {len(rena)} saker kvar")

GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True))
print(SKOLA)
print(REN)
print(FURN)
print("borttaget:", ", ".join(f"{k} x{v}" for k, v in sorted(removed.items())))
print("tavlor:", "; ".join(swapped))
print("klassrum:", " | ".join(report) if report else "inga (rooms.json/bounds.json saknas)")
print("tillagda föremål:", len(added), " kvar från vanilla:", len(kept))
import gm_fil  # noqa: E402
gm_fil.skriv()                                           # Game Master-filen pekar ut barnen med ID: skrivs om varje gång, annars stannar nya saker kvar vid flytt
import krock  # noqa: E402
import sitter  # noqa: E402   ligger i tools\feedback; krock lägger till sökvägen
stopp = list(fel)                                        # de riktiga ytorna, även element, rör, fönster och dörrar som hänger på husets fästpunkter: båda varianterna
for hus in ("SO_Skola_Tegel", "SO_Skola_Tegel_UtanKlotter"):
    f = krock.kontroll(hus); stopp += [f"{hus}: {' '.join(map(str, x))}" for x in f]; print(f"KROCK {hus}: {len(f)} ställen")
    f = sitter.prova(hus); stopp += [f"{hus}: {' '.join(map(str, x))}" for x in f]; print(f"SITTER {hus}: {len(f)} ställen")          # på dörrlist, utanför kanten, svävar, skyms, framför fönster
import klotterkoll  # noqa: E402
_S, _L = klotterkoll.las(); _f = [(k["namn"], klotterkoll.framfor(_S, k, k["tlo"], k["thi"])) for k in _L]; _f = [x for x in _f if x[1]]       # klottret mot hyllor, skåp, skyltar och annat klotter
stopp += [f"klotter skymt: {n} av {v}" for n, v in _f]; print(f"KLOTTER: {len(_L)} texter, {len(_f)} skymda")
if stopp:
    raise SystemExit("STOPP, saker skär i varandra eller står i vägen:\n" + "\n".join(stopp))
