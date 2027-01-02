r"""Svenska småbyggnader (prio 1, 2026-12-21): garage, carport, förråd, vedbod och friggebod.

Ägaren: "återanvänd vanilla-objekten och re-skinna dom för snabbast väg framåt" och "dom ska dukas med
tavlorna". Därför:
  - garage, förråd, friggebod, vedbod = vanilla-byggnader genom arv: egna .emat som ärver vanilla-
    materialet och bara byter färglager (Color_n), egna prefabs som ärver vanilla-prefaben och pekar om
    MeshObject-materialen (samma metod som torpet, prototyp A). Vanilla ändras inte.
  - carport = egen liten modell (tools\smahus\carport.py), eftersom ingen vanilla-byggnad passar.
  - inredning: egna möbelprefabs (BuildingFurniture_base) med vanilla-möbler och våra tavlor/affischer,
    placerade efter uppmätta innerväggar (SO_SmahusProbePlugin, strålar från rummets mitt).

Skriver bara under tools\smahus\ (GUID:er i guids.json här), mod\...\Nordic\Smahus\ och
Worlds\SO_Test_GM_Layers\smahus.layer. Rör inte andra trådars filer.

    python tools\smahus\gen_smahus.py            (fas 1: material + byggnadsprefabs, carport om xob finns)
    python tools\smahus\gen_smahus.py --layer    (fas 2: även möbler, lagerfil och bildlista; kräver probe.json)
"""
from __future__ import annotations

import json
import math
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
GUIDS = HERE / "guids.json"
guids: dict[str, str] = json.loads(GUIDS.read_text(encoding="utf-8")) if GUIDS.exists() else {}
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]
HARN = ROOT.parent / "workbench-api-baseline" / "tools"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
VSRC = ROOT / ".tmp" / "vsmall"
PHASE2 = "--layer" in sys.argv

A = "Assets/Structures/Houses/Nordic/Smahus"
P = "Prefabs/Structures/Houses/Nordic/Smahus"


def gid(key: str) -> str:
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def meta(rel: str, guid: str, cls: str) -> str:
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLATFORMS):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    return "\n".join(lines + [" }", "}", ""])


sys.path.append(str(Path(__file__).resolve().parent.parent / "riktning"))
import riktning  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parent))
import garagegolv  # noqa: E402


def write(rel: str, text: str, cls: str, guid: str | None = None) -> str:
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    guid = guid or gid("res:" + rel)
    (MOD / rel).parent.mkdir(parents=True, exist_ok=True)
    for path, body in ((MOD / rel, text), (MOD / (rel + ".meta"), meta(rel, guid, cls))):
        # skriv bara ändrade filer: en omskriven .meta medan Workbench är öppet ger "Unknown class" i loggen
        if not path.exists() or path.read_bytes() != body.encode("utf-8"):
            path.write_text(body, encoding="utf-8", newline="\n")
    return f"{{{guid}}}{rel}"


def vanilla(path: str) -> str:
    f = VSRC / path
    if not f.exists():
        out = subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "find", str(DATA), path],
                             capture_output=True, text=True).stdout.split()
        subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "extract", str(DATA / out[0]), path, str(VSRC)],
                       check=True, capture_output=True)
    return f.read_text(encoding="utf-8")


def num(x: float) -> str:
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f3(v) -> str:
    return " ".join(num(x) for x in v)


def emat(name: str, cls: str, parent: str, props: dict[str, str]) -> str:
    body = "".join(f" {k} {v}\n" for k, v in props.items())
    return write(f"{A}/Data/{name}.emat", f'{cls} : "{parent}" {{\n{body}}}\n', "EMATResourceClass")


def assigns(pairs, key: str, ind: str = "   ") -> str:
    out = f"{ind}Materials {{\n"
    for src, dst in pairs:
        out += (f'{ind} MaterialAssignClass "{{{gid("ma:" + key + src)}}}" {{\n{ind}  SourceMaterial "{src}"\n'
                f'{ind}  AssignedMaterial "{dst}"\n{ind} }}\n')
    return out + f"{ind}}}\n"


# ------------------------------------------------------------------ färger
# Color multiplicerar lagrets textur. Vanilla-plankorna har Color ~0.25 (texturen är ljus), så falu-
# rött och vitt ges med samma ljushetsnivå. Justeras efter bilderna.
FALU = "0.55 0.11 0.07 1"
FALU_MLOD = "0.85 0.32 0.26 1"       # bakad fjärrtextur (prototyp A)
VIT = "0.85 0.85 0.82 1"
DBG = {1: "1 0 0 1", 2: "0 1 0 1", 3: "0 0 1 1", 4: "1 1 0 1"}     # lager 1 röd, 2 grön, 3 blå, 4 gul

# ------------------------------------------------------------------ vanilla-förlagor
# källmaterialnamn = strängarna i .xob (uppmätta 2026-12-21; Shed_03 har hela sökvägen som namn)
V = {
    "garage": dict(
        prefab="{B1C6B4A379D1BB77}Prefabs/Structures/Houses/Garage/Garage_E_01/Garage_E_01_Base.et",
        id="591B677B0142FAA0", dst_cid="5DA6E18364273678",
        ext=("Garage_E_01_multi02", "{15FF270354BF4FBD}Assets/Structures/Houses/Garage/Garage_E_01/Data/Garage_E_01_multi02.emat"),
        door=("Garage_E_01_multi03", "{E1F7609B596227C9}Assets/Structures/Houses/Garage/Garage_E_01/Data/Garage_E_01_multi03.emat"),
        mlod=("Garage_E_01_MLOD", "{E7927389259DDE8D}Assets/Structures/Houses/Garage/Garage_E_01/Data/Garage_E_01_MLOD.emat"),
        furniture="Prefabs/Structures/Houses/Garage/Garage_E_01/Furniture/Garage_E_01_furniture_01.et"),
    "forrad": dict(
        prefab="{8590602F727399F4}Prefabs/Structures/Houses/Shed/Shed_02/Shed_02_small.et", id="51D89213A9F67504",
        ext=("Shed_02_small_base_EXT", "{620CE735489EB24D}Assets/Structures/Houses/Shed/Shed_02/Data/Shed_02_small_base_EXT.emat"),
        mlod=("Shed_02_small_MLOD_EXT", "{8B1A6D6DAE5FF864}Assets/Structures/Houses/Shed/Shed_02/Data/Shed_02_small_MLOD_EXT.emat")),
    "friggebod": dict(
        prefab="{D61A7F2891D457C6}Prefabs/Structures/Houses/Shed/Shed_02/Shed_02_square.et", id="51D89213A9F7D23B",
        ext=("Shed_02_square_base_EXT", "{F8609986345FC4BC}Assets/Structures/Houses/Shed/Shed_02/Data/Shed_02_square_base_EXT.emat"),
        mlod=("Shed_02_square_MLOD_EXT", "{1F9E33662DD6A607}Assets/Structures/Houses/Shed/Shed_02/Data/Shed_02_square_MLOD_EXT.emat")),
    "forrad2": dict(
        prefab="{F08D8E78433D713A}Prefabs/Structures/Houses/Shed/Shed_01/Shed_01.et", id="F0DBA538AC2A0552",
        ext=("Shed_01_base_EXT", "{BA392D8BD8B05F93}Assets/Structures/Houses/Shed/Shed_01/Data/Shed_01_base_EXT.emat"),
        mlod=("Shed_01_MLOD_EXT", "{E4F19069283F46B2}Assets/Structures/Houses/Shed/Shed_01/Data/Shed_01_MLOD_EXT.emat")),
    "vedbod": dict(
        prefab="{8597237EA3C59701}Prefabs/Structures/Houses/Shed/Shed_03/Shed_03.et", id="F0DBA538AC2A0552",
        ext=("Assets/Structures/Houses/Shed/Shed_03/Data/shed_03", "{471D9FE1AB2B9896}Assets/Structures/Houses/Shed/Shed_03/Data/shed_03.emat"),
        mlod=("Shed_03_MLOD", "{20352FA940C9121C}Assets/Structures/Houses/Shed/Shed_03/Data/Shed_03_MLOD.emat")),
}
# Färgschema per byggnad: lagernummer -> färg. Lagrens innehåll (läst ur vanilla-.emat):
#   garage multi02: 1 vit puts (väggar), 2 skadad puts, 3 mörk puts, 4 asfaltpapp (tak)
#   garage multi03 (portar): 1 och 2 målad plåt, 3 stål, 4 rost
#   Shed_02_small: 1 plank, 2 hyvlat trä, 3 papp (tak), 4 betong
#   Shed_02_square: 1 plank, 2 plank, 3 eternit (tak), 4 betong
#   Shed_01: 1 plank, 2 betong, 3 rostig plåt (tak), 4 rödmålad plåt
#   Shed_03: 1 hyvlat trä, 2 plank, 3 ändträ, 4 målad plåt
SCHEME = {
    "garage_vit": ("garage", {1: VIT, 2: "0.72 0.71 0.68 1"}, {1: "0.78 0.78 0.76 1", 2: "0.78 0.78 0.76 1"}, "1.15 1.15 1.18 1"),
    "garage_gul": ("garage", {1: "0.86 0.68 0.36 1", 2: "0.70 0.56 0.32 1"}, {1: "0.16 0.09 0.05 1", 2: "0.16 0.09 0.05 1"}, "1.05 0.92 0.7 1"),
    "forrad_falu": ("forrad", {1: FALU, 2: FALU}, None, FALU_MLOD),   # lager 2 är plankorna (bild: vita ränder)
    "friggebod_falu": ("friggebod", {1: FALU, 2: FALU}, None, FALU_MLOD),   # båda lagren är plank (bild 1: lager 2 blev grått)
    "forrad2_falu": ("forrad2", {1: FALU}, None, FALU_MLOD),
    "vedbod_falu": ("vedbod", {1: FALU, 2: FALU}, None, FALU_MLOD),
}
NAMES = {   # prefabnamn
    "garage_vit": "SO_Garage_Vit", "garage_gul": "SO_Garage_Gul", "forrad_falu": "SO_Forrad_Falu",
    "friggebod_falu": "SO_Friggebod_Falu", "forrad2_falu": "SO_Forrad_Liten_Falu", "vedbod_falu": "SO_Vedbod_Falu",
}

PREFABS: dict[str, str] = {}      # nyckel -> {GUID}path
FURN_REF: dict[str, str] = {}     # nyckel -> möbelprefab (fas 2)


def mlod_class(ref: str) -> str:
    return re.match(r"\s*(\w+)", vanilla(ref.split("}", 1)[1])).group(1)


def building(key: str, base: str, ext_cols: dict, door_cols, mlod_col, debug=False) -> str:
    v = V[base]
    tag = key + ("_dbg" if debug else "")
    cols = {i: DBG[i] for i in range(1, 5)} if debug else ext_cols
    props = {f"Color_{i}": c for i, c in sorted(cols.items())}
    if not debug:
        props.update(CLEAN)
    ext = emat(f"SO_{tag}_EXT", "MatPBRMulti", v["ext"][1], props)
    pairs = [(v["ext"][0], ext)]
    if door_cols or (debug and "door" in v):
        dc = {i: DBG[i] for i in range(1, 5)} if debug else door_cols
        pairs.append((v["door"][0], emat(f"SO_{tag}_Door", "MatPBRMulti", v["door"][1],
                                         {f"Color_{i}": c for i, c in sorted(dc.items())})))
    if mlod_col and not debug:
        pairs.append((v["mlod"][0], emat(f"SO_{tag}_MLOD", mlod_class(v["mlod"][1]), v["mlod"][1], {"Color": mlod_col})))
    comps = '  MeshObject "{506EDA9D46FC6C06}" {\n' + assigns(pairs, tag) + "  }\n"
    if base == "garage" and not debug:
        comps += ('  SCR_DestructibleBuildingComponent "{' + v["dst_cid"] + '}" {\n   m_aEffects {\n'
                  '    SCR_TimedPrefab Prefab_Ruins_01 {\n     m_bPersistent 1\n'
                  f'     m_sRuinsPrefab "{garage_ruin(key, ext_cols, mlod_col, pairs[1][1] if door_cols else None)}"\n    }}\n   }}\n  }}\n')
    if base == "forrad2" and not debug:
        comps += ('  SCR_DestructibleBuildingComponent "{5DA6E1832F5DFF9A}" {\n   m_aEffects {\n'
                  '    SCR_TimedPrefab Prefab_Ruins_01 {\n     m_bPersistent 1\n'
                  f'     m_sRuinsPrefab "{shed01_ruin(key, ext)}"\n    }}\n   }}\n  }}\n')
    inner = "" if debug else openings(key, base)
    if PHASE2 and not debug and key in FURN_REF:
        inner += (f'  GenericEntity : "{FURN_REF[key]}" {{\n   ID "{gid("ent:furn:" + key)}"\n'
                  "   coords 0 0 0\n  }\n")
    kids = f" {{\n{inner} }}\n" if inner else ""
    rel = f"{P}/Debug/{NAMES[tag]}_Debug.et" if debug else f"{P}/{NAMES[key]}.et"
    text = f'SCR_DestructibleBuildingEntity : "{v["prefab"]}" {{\n ID "{v["id"]}"\n components {{\n{comps} }}\n{kids}}}\n'
    ref = write(rel, text, "EntityPrefabResourceClass")
    PREFABS[tag] = ref
    return ref


_RUINS: dict[str, str] = {}

# Mindre smuts och mossa än vanilla (2000-tal, välskött). Mud = mossa/lera, Dirt = smutsfläckar.
CLEAN = {"MudOpacity": "0.2", "DirtOpacity": "0.1"}

# Dörrar och fönster är egna barnentiteter med egna modeller. Barnen ärvs från vanilla-prefaben och
# skrivs över med samma ID (samma mönster som vanillas DoorSet_*_painted gör med sin dörr).
SHED02_PAINTED = "{1143A12A92CAEBD2}Assets/Structures/BuildingsParts/Doors/Data/Shed_02_doors_windows_painted.emat"
DOOR_VIT = "0.72 0.72 0.7 1"


def over(cls: str, cid: str, mesh: str, pairs, tagk: str, ind: str, sub: str = "") -> str:
    s = f"{ind}{cls} {{\n{ind} ID \"{cid}\"\n{ind} components {{\n{ind}  MeshObject \"{{{mesh}}}\" {{\n"
    s += assigns(pairs, tagk, ind + "   ") + f"{ind}  }}\n{ind} }}\n"
    if sub:
        s += f"{ind} {{\n{sub}{ind} }}\n"
    return s + f"{ind}}}\n"


def openings(key: str, base: str) -> str:
    if base == "garage":
        d = f"{{{guids['res:' + A + '/Data/SO_' + key + '_Door.emat']}}}{A}/Data/SO_{key}_Door.emat"
        return "".join(over("GenericEntity", i, "309366462BDAFB24", [("door", d)], f"{key}:door{n}", "  ")   # slotnamnet står före emat-sökvägen i xob-huvudet
                       for n, i in enumerate(("5566F7B6D62F071B", "5566F7B6D62F07F6")))
    if base in ("forrad", "friggebod"):
        vit = emat("SO_Shed02_DorrFonster_Vit", "MatPBRMulti", SHED02_PAINTED,
                   {"Color_1": DOOR_VIT, "Color_2": DOOR_VIT, **CLEAN})
        ds, win = {"forrad": ("565ED16C3A242B18", "565ED16C3A242BF4"), "friggebod": ("565ED16C98453642", "565ED16C98453637")}[base]
        pr = [("shed_02_doors_windows", vit)]
        door = over("GenericEntity", "5868A8EBB1314136", "309366462BDAFB24", pr, f"{key}:door", "    ")
        return (over("GenericEntity", ds, "61B367470698533A", pr, f"{key}:frame", "  ", door)
                + over("Building", win, "5104B6C51D848E87", pr, f"{key}:win", "  "))
    if base == "forrad2":
        d = emat("SO_Shed01_Dorr_Vit", "MatPBRMulti", V["forrad2"]["ext"][1], {"Color_1": DOOR_VIT, **CLEAN})
        return over("GenericEntity", "5584C63A6372721C", "309366462BDAFB24", [("Shed_01_multimaterial", d)], f"{key}:door", "  ")
    return ""


def shed01_ruin(key: str, ext: str) -> str:
    if key in _RUINS:
        return _RUINS[key]
    r_mlod = emat(f"SO_{key}_Ruin_MLOD", "MatPBRBasic",
                  "{D17A4307F532322F}Assets/Structures/Houses/Shed/Shed_01/dst/Data/Shed_01_Ruin_MLOD.emat", {"Color": FALU_MLOD})
    text = ('StaticModelEntity : "{BE34698CFA200F28}Prefabs/Structures/Houses/Shed/Shed_01/Dst/Shed_01_Ruin.et" {\n'
            ' ID "5CAE9B8BF56E4173"\n components {\n  MeshObject "{5CAE9B8B9983D35F}" {\n'
            + assigns([("Shed_01_base_EXT", ext), ("Shed_01_ruin_MLOD", r_mlod)], key + "_ruin")
            + "  }\n }\n}\n")
    _RUINS[key] = write(f"{P}/Dst/{NAMES[key]}_Ruin.et", text, "EntityPrefabResourceClass")
    return _RUINS[key]


def garage_ruin(key: str, ext_cols: dict, mlod_col: str, port: str | None) -> str:
    """Ruinen färgas likadant (samma lager 1-2 i ruinens puts-material, MLOD tonad, porten som på garaget)."""
    if key in _RUINS:
        return _RUINS[key]
    r_ext = emat(f"SO_{key}_Ruin_EXT", "MatPBRMulti",
                 "{4E71DF8E4AE2AF38}Assets/Structures/Houses/Garage/Garage_E_01/dst/Data/Garage_E_01_multi_02_Ruin.emat",
                 {"Color_1": ext_cols[1]})
    r_mlod = emat(f"SO_{key}_Ruin_MLOD", "MatPBRBasic",
                  "{1C0320D44EADE490}Assets/Structures/Houses/Garage/Garage_E_01/dst/Data/Garage_E_01_Ruin_MLOD.emat",
                  {"Color": mlod_col})
    text = ('StaticModelEntity : "{3ABBC2184F70ED6B}Prefabs/Structures/Houses/Garage/Garage_E_01/Dst/Garage_E_01_Ruin.et" {\n'
            ' ID "5CAE9B8BF56E4173"\n components {\n  MeshObject "{5CAE9B8B9983D35F}" {\n'
            + assigns([("Garage_E_01_multi02", r_ext), ("Garage_E_01_Ruin_MLOD", r_mlod)] + ([("Garage_E_01_multi03", port)] if port else []), key + "_ruin")
            + "  }\n }\n}\n")
    _RUINS[key] = write(f"{P}/Dst/{NAMES[key]}_Ruin.et", text, "EntityPrefabResourceClass")
    return _RUINS[key]


# ------------------------------------------------------------------ carport (egen modell)
CP_XOB = f"{A}/Carport/SO_Carport_01.xob"
CP_TEX = {
    "planks": ("{0ACA2159A24651D1}Assets/_SharedData/Wood/ST_WoodPlanks_01_BCR.edds",
               "{32129ACB7B31034F}Assets/_SharedData/Wood/ST_WoodPlanks_01_NMO.edds"),
    "plaster": ("{9C568F5695FC2681}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_BCR.edds",
                "{A48E34C44C8B741F}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_NMO.edds"),
    "tarpaper": ("{90D434717C26D063}Assets/_SharedData/Roof/ST_TarPaper_BCR.edds",
                 "{A80C8FE3A55182FD}Assets/_SharedData/Roof/ST_TarPaper_NMO.edds"),
    "concrete": ("{029A84113517FD09}Assets/_SharedData/Concrete/ST_Concrete_Clean_01_BCR.edds",
                 "{3A423F83EC60AF97}Assets/_SharedData/Concrete/ST_Concrete_Clean_01_NMO.edds"),
}
CP_MATS = {   # UV i modellen: 1 enhet = 2 m
    "SO_Carport_Wood": ("planks", FALU, 1.0),
    "SO_Carport_Trim": ("plaster", "1 1 1 1", 1.0),
    "SO_Carport_Roof": ("tarpaper", "0.12 0.12 0.12 1", 2.0),
    "SO_Carport_Slab": ("concrete", "0.62 0.61 0.58 1", 1.0),
}


def carport() -> str | None:
    xm = MOD / (CP_XOB + ".meta")
    if not xm.exists():
        print("carport: ingen xob än (import_asset.py först)")
        return None
    xmeta = xm.read_text(encoding="utf-8")
    eg = dict((m[1], m[0]) for m in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + A + r'/Carport/Data/(SO_Carport_\w+)\.emat"', xmeta))
    for name, (tex, col, tile) in CP_MATS.items():
        if name not in eg:
            print("carport: material saknas i xob.meta:", name)
            continue
        bcr, nmo = CP_TEX[tex]
        body = (f' Color_1 {col}\n BCR_1 "{bcr}"\n NMO_1 "{nmo}"\n'
                f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + name)}}}" {{\n  TilingU {tile}\n  TilingV {tile}\n }}\n'
                " Metalness_1 0\n")
        write(f"{A}/Carport/Data/{name}.emat", "MatPBRMulti {\n" + body + "}\n", "EMATResourceClass", eg[name])
    xg = re.search(r'Name "\{([0-9A-F]{16})\}', xmeta).group(1)
    rel = f"{P}/SO_Carport_01.et"
    text = f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "{gid("id:carport")}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{{{xg}}}{CP_XOB}"
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:carport:dst")}}}" : "{{8C6D275FB795A453}}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Wood_Tiny.ct" {{
   m_aEffects {{
   }}
  }}
 }}
 IsBuilding 0
}}
'''
    PREFABS["carport"] = write(rel, text, "EntityPrefabResourceClass")
    return PREFABS["carport"]


# ------------------------------------------------------------------ fas 2: möbler från mätningen
PROBE = HERE / "probe.json"
PR = json.loads(PROBE.read_text(encoding="utf-8")) if PROBE.exists() else {}


def pref_name(ref: str) -> str:
    return ref.rsplit("/", 1)[1][:-3]


def bnd(name: str):
    """(x0, y0, z0, x1, y1, z1) uppmätt av proben (eller lamell-trådens furniture_bounds.json), eller None."""
    return PR.get("props", {}).get(name) or FBJ.get(name)


FBJ = json.loads((ROOT / "tools" / "furniture_bounds.json").read_text(encoding="utf-8")) \
    if (ROOT / "tools" / "furniture_bounds.json").exists() else {}


def own(kind: str, name: str) -> str | None:
    d = MOD / "Prefabs/Props/Decorations" / kind
    m = d / f"SO_{name}.et.meta"
    if not m.exists():
        return None
    g = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}Prefabs/Props/Decorations/{kind}/SO_{name}.et"


# Ramens mått väljs efter tavlans förälder (hang_tavla). Big_02 har baksidan vid z -0.045 (origo 0.045 m ut).
FB = {   # ramarnas mått (tools\furniture_bounds.json, uppmätta av lamell-tråden)
    "PaintingBig_01_V3": (-0.5, -0.35, 0.0, 0.5, 0.27, 0.052),
    "PaintingBig_02_V5": (-0.275, -0.385, -0.045, 0.275, 0.385, 0.001),
    "PaintingSmall_01_V2": (-0.2, -0.3, 0.0, 0.2, 0.3, 0.03),
    "PaintingSmall_02_V7": (-0.325, -0.225, 0.0, 0.325, 0.225, 0.03),
    "PosterSingle_A1": (-0.297, -0.421, 0.0, 0.297, 0.421, 0.0),
    "PosterSingle_A3": (-0.148, -0.21, 0.0, 0.148, 0.21, 0.0),
}
POSTER = {"Affisch_Midsommar": "PosterSingle_A1", "Affisch_Norrland": "PosterSingle_A1", "Affisch_Dansband": "PosterSingle_A1",
          "Affisch_Nationaldag": "PosterSingle_A1", "Affisch_Socialmoderaterna": "PosterSingle_A1",
          "Affisch_Kraftskiva": "PosterSingle_A3", "Affisch_Allemansratten": "PosterSingle_A3",
          "Affisch_Loppis": "PosterSingle_A3", "Affisch_Fika": "PosterSingle_A3"}

VPROPS = {   # vanilla-rekvisita (mått mäts av proben)
    "Bed_01": "{0164749D6EAA4518}Prefabs/Props/Furniture/Bed_01.et",
    "TableKitchen_01": "{2CD0BA0D32115DD2}Prefabs/Props/Furniture/TableKitchen_01.et",
    "ChairOld_01": "{261F10BDC068BB35}Prefabs/Props/Furniture/ChairOld_01.et",
    "LampInterior_01": "{FA81E4DDBA1189AF}Prefabs/Props/Furniture/LampInterior_01.et",
    "Shelf_01": "{A84A73E9D9D4B20E}Prefabs/Props/Furniture/Shelf_01.et",
    "ShelfOld_01_small": "{081107D1147FDBE0}Prefabs/Props/Furniture/ShelfOld_01_small.et",
    "LawnMower_01": "{94382B87F09261BE}Prefabs/Props/Civilian/LawnMower_01.et",
    "Wheelbarrow_01": "{6DD0648BB7A52420}Prefabs/Props/Civilian/Wheelbarrow_01.et",
    "LogChopping_01": "{6105032F794BA64B}Prefabs/Props/Civilian/LogChopping_01.et",
    "WoodPile_01_A": "{13FD3EC5D111AD6D}Prefabs/Props/Forest/WoodPile/WoodPile_01_A.et",
    "WoodPile_01_B": "{7FA90A256DD52243}Prefabs/Props/Forest/WoodPile/WoodPile_01_B.et",
    "Workbench_02": "{64A37FE9287F1A77}Prefabs/Props/Industrial/Workbench_02.et",
    "WoodPile_02_A": "{4D1517866E9C2362}Prefabs/Props/Forest/WoodPile/WoodPile_02_A.et",
    "Carpet_03_base": "{56FB185A7697E02A}Prefabs/Props/Furniture/Carpet_03_base.et",
}


def rot(lx: float, lz: float, yaw: float):
    t = math.radians(yaw)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


class Room:
    """Innerrummet i byggnadens lokala koordinater: golv y, väggplan x0 x1 z0 z1 (uppmätta strålar)."""

    def __init__(self, key: str):
        r = PR["rooms"][key]
        self.y = r["floor"]
        self.x0, self.x1, self.z0, self.z1 = r["x0"], r["x1"], r["z0"], r["z1"]
        self.openings = r.get("openings", [])     # (vägg, u0, u1, y0, y1) i väggens längdled
        self.items: list[str] = []
        self.foot: list[tuple] = []               # (x0, x1, z0, z1) fotavtryck på golvet
        self.checks: list[tuple[str, bool]] = []
        self.key = key
        self.doorz = []                           # fri yta innanför dörrar (dörrbladets svep, 1.0 m)
        self.last = None
        self.tops = {}                            # placerade möbler som småsaker kan stå på
        for w, u0, u1, y0, y1 in self.openings:
            if y0 > 0.3:
                continue
            if w in ("-z", "+z"):
                pl = self.z0 if w == "-z" else self.z1
                self.doorz.append((u0, u1) + tuple(sorted((pl, pl + (1.0 if w == "-z" else -1.0)))))
            else:
                pl = self.x0 if w == "-x" else self.x1
                self.doorz.append(tuple(sorted((pl, pl + (1.0 if w == "-x" else -1.0)))) + (u0, u1))

    def wall(self, w: str):
        """Väggens plan och inåtriktning (yaw för lokal +Z in i rummet)."""
        return {"-x": (self.x0, 90), "+x": (self.x1, 270), "-z": (self.z0, 0), "+z": (self.z1, 180)}[w]

    def free_on_wall(self, w: str, u0: float, u1: float, y0: float, y1: float, margin=0.15) -> bool:
        for ow, a, b, c, d in self.openings:
            if ow == w and a - margin < u1 and u0 < b + margin and c - margin < y1 and y0 < d + margin:
                return False
        return True

    def hang(self, ref: str, frame: str, w: str, u: float, yc: float, kid: str, label: str):
        """Tavla/affisch på väggen w, mitt i u (längs väggen), mitten på höjd yc över golvet."""
        b = FB[frame]
        plane, yaw = self.wall(w)
        off = -b[2] + (0.004 if frame.startswith("Poster") else 0.0)   # Big_02: origo 0.045 ut; affisch 4 mm ut
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        half = (b[3] - b[0]) / 2
        hh = (b[4] - b[1]) / 2
        lo_, hi_ = (self.z0, self.z1) if w in ("-x", "+x") else (self.x0, self.x1)
        u = min(max(u, lo_ + 0.12 + half), hi_ - 0.12 - half)      # in på väggen, 12 cm från hörnet
        # flytta längs väggen tills den inte täcker dörr/fönster (15 cm marginal); annars hoppa över
        for du in [0.0] + [s * k * 0.1 for k in range(1, 40) for s in (1, -1)]:
            uu = u + du
            if lo_ + 0.12 + half <= uu <= hi_ - 0.12 - half and self.free_on_wall(w, uu - half, uu + half, yc - hh, yc + hh):
                u = uu
                break
        else:
            self.checks.append((f"{label}: ingen ledig väggyta på {w}, hoppas över", True))
            return
        ok = self.free_on_wall(w, u - half, u + half, yc - hh, yc + hh)
        lo, hi = (self.z0, self.z1) if w in ("-x", "+x") else (self.x0, self.x1)
        ok = ok and lo + 0.1 <= u - half and u + half <= hi - 0.1
        self.checks.append((f"{label} på hel vägg {w}", ok))
        inward = 1 if w.startswith("-") else -1
        if w in ("-x", "+x"):
            wx, wz = plane + inward * off, u
        else:
            wx, wz = u, plane + inward * off
        rx, rz = rot(cx, 0, yaw)
        self.items.append(child(ref, kid, (wx - rx, self.y + yc - cy, wz - rz), yaw))

    def put(self, name: str, ref: str, x: float, z: float, yaw: float, kid: str, on=None, block=True, outside=False):
        """Möbel med mitt (fotavtryckets mitt) i (x, z), på golvet eller ovanpå en annan möbel."""
        b = bnd(name)
        if not b:
            self.checks.append((f"{name}: mått saknas, hoppas över", False))
            return
        cx, cz = (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
        rx, rz = rot(cx, cz, yaw)
        ox, oz = x - rx, z - rz
        y = self.y - b[1] if on is None else self.y + on - b[1]
        pts = [rot(a, c, yaw) for a in (b[0], b[3]) for c in (b[2], b[5])]
        fx = (ox + min(p[0] for p in pts), ox + max(p[0] for p in pts))
        fz = (oz + min(p[1] for p in pts), oz + max(p[1] for p in pts))
        inside = self.x0 - 0.01 <= fx[0] and fx[1] <= self.x1 + 0.01 and self.z0 - 0.01 <= fz[0] and fz[1] <= self.z1 + 0.01
        hit = lambda f: fx[0] < f[1] - 0.01 and f[0] < fx[1] - 0.01 and fz[0] < f[3] - 0.01 and f[2] < fz[1] - 0.01  # noqa: E731
        if outside:
            inside = True
        if not inside or any(hit(f) for f in self.doorz) or (block and any(hit(f) for f in self.foot)):
            self.checks.append((f"{name} ({kid}): får inte plats (vägg, dörr eller möbel), hoppas över", True))
            return False
        self.checks.append((f"{name} inom väggarna, fritt från dörrar", True))
        if block:
            self.foot.append((fx[0], fx[1], fz[0], fz[1]))
        self.items.append(child(ref, kid, (ox, y, oz), yaw))
        self.last = (x, z, yaw, y + b[4])     # mitt, vridning, ovansidans höjd (lokalt y)
        return True

    def keep_free(self, label: str, x0, x1, z0, z1):
        ok = not any(x0 < f[1] and f[0] < x1 and z0 < f[3] and f[2] < z1 for f in self.foot)
        self.checks.append((label, ok))


# ------------------------------------------------------------------ fler föremål (ägaren 2026-12-22: "Inred och gör den mer levande")
_EX = HERE / "vprops_extra.json"
VREF = dict(VPROPS, **(json.loads(_EX.read_text(encoding="utf-8")) if _EX.exists() else {}))


def wput(room, name, w, u, kid, turn=0, gap=0.03, out=None, block=True, ref=None, bname=None, along=False):
    """Föremål mot väggen w. u = mitt längs väggen, eller "lo"/"hi" (i hörnet). along: långsidan längs väggen.
    out = avstånd utanför väggen (står på marken ute). Returnerar (x, z, ovansida) eller None."""
    bn = bname or name
    b = bnd(bn)
    if not b:
        room.checks.append((f"{name}: mått saknas, hoppas över", False))
        return None
    if along and (b[5] - b[2]) > (b[3] - b[0]):
        turn += 90
    plane, yaw = room.wall(w)
    yaw = (yaw + turn) % 360
    d, e = ((b[5] - b[2]), (b[3] - b[0])) if turn % 180 == 0 else ((b[3] - b[0]), (b[5] - b[2]))
    lo, hi = (room.z0, room.z1) if w in ("-x", "+x") else (room.x0, room.x1)
    if u == "lo":
        u = lo + e / 2 + 0.05
    elif u == "hi":
        u = hi - e / 2 - 0.05
    inward = 1 if w[0] == "-" else -1
    off = -inward * (out + d / 2) if out is not None else inward * (d / 2 + gap)
    x, z = (u, plane + off) if w in ("-z", "+z") else (plane + off, u)
    on = -room.y if out is not None else None          # ute: på marken (byggnadens origo)
    if room.put(bn, ref or VREF[name], x, z, yaw, kid, on=on, block=block, outside=out is not None):
        return room.last
    return None


def row(room, w, names, kid, start="lo", step=0.08):
    """Föremål i rad längs väggen från ena hörnet. Det som inte får plats hoppas över."""
    lo, hi = (room.z0, room.z1) if w in ("-x", "+x") else (room.x0, room.x1)
    sgn = 1 if start == "lo" else -1
    u = (lo if start == "lo" else hi) + sgn * 0.05
    placed = {}
    for k, nm in enumerate(names):
        along = nm.endswith("~")
        nm = nm.rstrip("~")
        b = bnd(nm)
        if not b:
            room.checks.append((f"{nm}: mått saknas, hoppas över", False))
            continue
        turn = 90 if along and (b[5] - b[2]) > (b[3] - b[0]) else 0
        e = (b[3] - b[0]) if turn == 0 else (b[5] - b[2])
        r = wput(room, nm, w, u + sgn * e / 2, f"{kid}{k}", turn=turn)
        if r:
            placed[nm] = r
            u += sgn * (e + step)
    return placed


def ontop(room, sup, items, kid, outside=False):
    """Småsaker ovanpå en möbel (sup = (x, z, yaw, ovansida) från wput/row), utspridda längs den."""
    if not sup:
        return
    x, z, yaw, top = sup
    for k, (nm, du, dv, turn) in enumerate(items):
        b = bnd(nm)
        if not b:
            room.checks.append((f"{nm}: mått saknas, hoppas över", False))
            continue
        dx, dz = rot(du, dv, yaw)
        ref = VREF.get(nm) or own("Rekvisita", nm.replace("TablePhotoFrame_01_base", ""))
        room.put(nm, ref, x + dx, z + dz, (yaw + turn) % 360, f"{kid}{k}", on=top - room.y, block=False, outside=outside)


def lively(room, base):
    """Mer liv: rekvisita längs väggarna, småsaker på bord och hyllor, saker ute vid dörren."""
    foto = own("Rekvisita", "Foto_Sommarstugan")
    if base == "garage":
        p = row(room, "-x", ["TirePile_01_small", "Workbench_02~", "StepladderWooden_01~", "Jerrycan_01", "Bucket_01"], "gx:r")
        ontop(room, p.get("Workbench_02"), [("ToolBox_01_red", -0.6, 0.0, 0), ("RadioSmall_01_red", 0.5, 0.05, 0),
                                            ("CardboardBox_03", 0.0, 0.0, 15)], "gx:t")
    elif base == "friggebod":
        tb = room.tops.get("table")
        ontop(room, tb, [("LampKerosene_01_green", -0.4, 0.0, 0), ("Notebook_01_Stack", 0.4, 0.0, 20)], "fx:t")
        if foto and tb:
            x, z, yaw, top = tb
            dx, dz = rot(0.05, 0.0, yaw)
            room.put("TablePhotoFrame_01_base", foto, x + dx, z + dz, (yaw + 200) % 360, "fx:foto", on=top - room.y, block=False)
        fj = own("Rekvisita", "Foto_Fjall")   # nya bordstavlor (2026-12-22), samma ram 0.16 x 0.21
        if fj and tb:
            x, z, yaw, top = tb
            dx, dz = rot(-0.15, 0.1, yaw)
            room.put("TablePhotoFrame_01_base", fj, x + dx, z + dz, (yaw + 165) % 360, "fx:foto2", on=top - room.y, block=False)
        st = wput(room, "Stool_01", "-z", room.tops.get("bed_end", 0.6), "fx:stool")
        ontop(room, st, [("RadioSmall_01_red", 0.0, 0.0, 0)], "fx:s")
        wput(room, "PlantRoom_01", "+z", "lo", "fx:plant")
        wput(room, "BasketWicker_01_wood", "+x", "hi", "fx:basket")
        # ute framför: två solstolar under fönstret, pelargon vid dörren, picknickbord vid gaveln
        wput(room, "DeckChair_01_greenstripe", "+z", -1.35, "fx:dc1", turn=180, out=0.5)
        wput(room, "DeckChair_01_ochre", "+z", -0.3, "fx:dc2", turn=195, out=0.6)
        wput(room, "FlowerpotStreet_01_rect_short_begonia_red", "+z", 1.65, "fx:pot", out=0.15, along=True)
        pt = wput(room, "PicnicTable_01", "+x", (room.z0 + room.z1) / 2, "fx:pic", out=0.9, along=True)
        ontop(room, pt, [("BeerBottle_01_group", 0.2, 0.0, 0)], "fx:pt", outside=True)
    elif base == "forrad":
        row(room, "-z", ["Bucket_01", "Jerrycan_01", "PaintCan_01", "SackUniversal_01"], "rx:r", start="lo")   # hyllan är 20 cm djup: burkarna på golvet
        wput(room, "Wheelbarrow_01", "+z", (room.x0 + room.x1) / 2, "rx:wb", out=0.45, along=True)
    elif base == "forrad2":
        tw = wput(room, "TableWorkshop_01_short", "-x", room.z0 + 0.53, "qx:w0")   # slutar före dörrsvepet (z 0.07)
        ontop(room, tw, [("ToolBox_01_red", 0.0, -0.2, 90), ("PaintCan_01", 0.0, 0.25, 0)], "qx:t")
        row(room, "+x", ["CrateWooden_01_plain~", "SackUniversal_01", "Bucket_01"], "qx:r", start="lo")
        wput(room, "FlowerpotStreet_01_rect_short_begonia_red", "+z", 1.0, "qx:pot", out=0.2, along=True)
    elif base == "vedbod":
        front = {"+z": "-z", "-z": "+z", "+x": "-x", "-x": "+x"}[PR["rooms"]["vedbod"].get("back", "+z")]
        lo_hi = "lo" if front[0] == "-" else "hi"
        wput(room, "WoodKindling_Crate_01", "-x", lo_hi, "vx:kind")
        wput(room, "BasketWicker_01_wood", "+x", lo_hi, "vx:basket")
        wput(room, "Wheelbarrow_01", front, (room.x0 + room.x1) / 2 - 1.6, "vx:wb", out=0.9, along=True)


HYLLA = 1.15        # ShelfOld_01_small är en vägghylla: underkanten så högt över golvet


def child(ref: str, kid: str, pos, yaw: float) -> str:
    s = f'  GenericEntity : "{ref}" {{\n   ID "{gid("ent:" + kid)}"\n   coords {f3(pos)}\n'
    if yaw % 360:
        s += f"   angles 0 {yaw % 360:g} 0\n"
    return s + "  }\n"


def furniture_prefab(key: str, items: list[str], extra_text: str = "") -> str:
    rel = f"{P}/Furniture/{NAMES[key]}_furniture.et"
    body = "".join(items) + extra_text
    text = ('GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n'
            f' ID "{gid("id:furnroot:" + key)}"\n {{\n{body} }}\n}}\n')
    FURN_REF[key] = write(rel, text, "EntityPrefabResourceClass")
    return FURN_REF[key]


def door_zone(room: Room, depth=1.0):
    """Fri yta innanför varje dörr: dörrens bredd x 1.0 m (dörrbladets svep)."""
    for w, u0, u1, y0, y1 in room.openings:
        if y0 > 0.3:            # fönster
            continue
        if w in ("-z", "+z"):
            plane = room.z0 if w == "-z" else room.z1
            za, zb = sorted((plane, plane + (depth if w == "-z" else -depth)))
            room.keep_free(f"fritt innanför dörren ({w})", u0, u1, za, zb)
        else:
            plane = room.x0 if w == "-x" else room.x1
            xa, xb = sorted((plane, plane + (depth if w == "-x" else -depth)))
            room.keep_free(f"fritt innanför dörren ({w})", xa, xb, u0, u1)


def furnish() -> list[str]:
    """Möblerar efter uppmätta rum. Returnerar kontrollrader."""
    report = []
    T = lambda n: own("Tavlor", f"Tavla_{n}")       # noqa: E731
    R = lambda n: own("Rekvisita", n)                # noqa: E731

    def hang_tavla(room, name, w, u, yc, kid):
        ref = T(name)
        if ref:
            # ramens mått efter tavlans förälder (Big_01/Big_02/Small_01/Small_02)
            par = (MOD / "Prefabs/Props/Decorations/Tavlor" / f"SO_Tavla_{name}.et").read_text(encoding="utf-8")
            base = re.search(r"Paintings/(Painting\w+?)_base\.et", par).group(1)
            frame = next(k for k in FB if k.startswith(base + "_"))
            room.hang(ref, frame, w, u, yc, kid, name)

    def hang_poster(room, name, w, u, yc, kid):
        ref = R(name)
        if ref:
            room.hang(ref, POSTER[name], w, u, yc, kid, name)

    # Väggarnas val: den vägg som har dörren hålls fri från möbler framför dörren; bilder på de andra.
    def door_wall(room):
        ws = [o[0] for o in room.openings if o[3] < 0.3]
        return ws[0] if ws else "-z"

    def opposite(w):
        return {"-x": "+x", "+x": "-x", "-z": "+z", "+z": "-z"}[w]

    def side_walls(w):
        return ("-x", "+x") if w in ("-z", "+z") else ("-z", "+z")

    def mid(room, w):
        return (room.z0 + room.z1) / 2 if w in ("-x", "+x") else (room.x0 + room.x1) / 2

    # --- garage: vanillans möblering (verktygstavla, burkar, låda) + affischer och en tavla
    if "garage" in PR.get("rooms", {}):
        room = Room("garage")
        van = vanilla(V["garage"]["furniture"])
        inner = van[van.index("{", van.index("ID")) + 1: van.rstrip().rfind("}")]
        inner = inner[: inner.rstrip().rfind("}")]
        # eget betonggolv ovanför marken (garagegolv.py): allt på golvet höjs lika mycket
        inner = re.sub(r"(\n\s*coords \S+ )(\S+)", lambda m: m[1] + num(float(m[2]) + garagegolv.HOJD), inner)
        room.y += garagegolv.HOJD
        dw = door_wall(room)
        back = opposite(dw)
        s1, s2 = side_walls(dw)
        hang_poster(room, "Affisch_Norrland", back, mid(room, back) + 0.9, 1.55, "gar:p2")
        lively(room, "garage")
        room.items.append(child(garagegolv.filer()["Liten"], "gar:golv", (0, 0, 0), 0))
        for key in ("garage_vit", "garage_gul"):
            furniture_prefab(key, room.items, inner)
        report += [(room.key, *c) for c in room.checks]

    # --- förråd (Shed_02_small): hylla mot bakväggen, gräsklippare, affisch
    if "forrad" in PR.get("rooms", {}):
        room = Room("forrad")
        dw = door_wall(room)
        back = opposite(dw)
        # uppmätt: dörren på -x, fönster på +z. Vägghylla på bakväggen (+x), gräsklipparen längs fönsterväggen
        # bort från dörren, arbetsbänken får inte plats (2.5 m) utan att täcka dörrsvepet.
        sb = bnd("ShelfOld_01_small")
        if room.put("ShelfOld_01_small", VPROPS["ShelfOld_01_small"], room.x1 - (sb[5] - sb[2]) / 2 + 0.008,
                    room.z0 + (sb[3] - sb[0]) / 2 + 0.12, 270, "frd:shelf", on=HYLLA):
            room.tops["shelf"] = room.last
        lb = bnd("LawnMower_01")
        room.put("LawnMower_01", VPROPS["LawnMower_01"], room.x1 - 0.05 - (lb[5] - lb[2]) / 2,
                 room.z1 - (lb[3] - lb[0]) / 2 - 0.06, 90, "frd:mower")
        s1, s2 = "-z", "-z"
        hang_poster(room, "Affisch_Allemansratten", s2, mid(room, s2), 1.5, "frd:p1")
        lively(room, "forrad")
        door_zone(room)
        furniture_prefab("forrad_falu", room.items)
        report += [(room.key, *c) for c in room.checks]

    # --- friggebod (Shed_02_square): säng mot bakväggen, bord med två stolar, trasmatta, lampa, tavlor
    if "friggebod" in PR.get("rooms", {}):
        room = Room("friggebod")
        dw = door_wall(room)
        back = opposite(dw)
        s1, s2 = side_walls(dw)
        pl, yw = room.wall(back)
        bb = bnd("Bed_01")
        if bb:
            # sängen längs bakväggen (långsidan mot väggen), i hörnet mot s1
            L, Wd = bb[5] - bb[2], bb[3] - bb[0]
            if back in ("-z", "+z"):
                zc = pl + (Wd / 2 + 0.02) * (1 if back == "-z" else -1)
                x_s1 = room.x0 if s1 == "-x" else room.x1
                xc = x_s1 + (L / 2 + 0.02) * (1 if s1 == "-x" else -1)
                room.put("Bed_01", VPROPS["Bed_01"], xc, zc, 90, "frg:bed")
                bed_u = xc
                room.tops["bed_end"] = xc + (L / 2 + 0.3) * (1 if s1 == "-x" else -1)
            else:
                xc = pl + (Wd / 2 + 0.02) * (1 if back == "-x" else -1)
                z_s1 = room.z0 if s1 == "-z" else room.z1
                zc = z_s1 + (L / 2 + 0.02) * (1 if s1 == "-z" else -1)
                room.put("Bed_01", VPROPS["Bed_01"], xc, zc, 0, "frg:bed")
                bed_u = zc
            hang_tavla(room, "Big_AlgarVinter", back, bed_u, 1.45, "frg:t1")
        # bord mot sidoväggen s2, en stol på var sida
        tb = bnd("TableKitchen_01")
        if tb:
            pl2, _ = room.wall(s2)
            tw = (tb[5] - tb[2]) / 2
            if s2 in ("-x", "+x"):
                tx = pl2 + (tw + 0.02) * (1 if s2 == "-x" else -1)
                tz = room.z0 + 0.51 + (tb[3] - tb[0]) / 2    # mot bakre hörnet, bort från dörrsvepet
                if room.put("TableKitchen_01", VPROPS["TableKitchen_01"], tx, tz, 90, "frg:table"):
                    room.tops["table"] = room.last
                cb = bnd("ChairOld_01")
                if cb:
                    for k, sg in enumerate((-1, 1)):
                        room.put("ChairOld_01", VPROPS["ChairOld_01"], tx, tz + sg * ((tb[3] - tb[0]) / 2 + 0.2),
                                 0 if sg < 0 else 180, f"frg:chair{k}", block=False)
            else:
                tz = pl2 + (tw + 0.02) * (1 if s2 == "-z" else -1)
                tx = mid(room, s2)
                if room.put("TableKitchen_01", VPROPS["TableKitchen_01"], tx, tz, 0, "frg:table"):
                    room.tops["table"] = room.last
                cb = bnd("ChairOld_01")
                if cb:
                    for k, sg in enumerate((-1, 1)):
                        room.put("ChairOld_01", VPROPS["ChairOld_01"], tx + sg * ((tb[3] - tb[0]) / 2 + 0.2), tz,
                                 90 if sg < 0 else 270, f"frg:chair{k}", block=False)
            hang_tavla(room, "Small_Dalahast", s2, mid(room, s2), 1.55, "frg:t2")
        mat = R("Matta_BlaVit")
        if mat and bnd("Carpet_03_base"):
            b = bnd("Carpet_03_base")
            cxr, czr = (room.x0 + room.x1) / 2, (room.z0 + room.z1) / 2
            room.items.append(child(mat, "frg:rug", (cxr - (b[0] + b[3]) / 2, room.y - b[1] + 0.005, czr - (b[2] + b[5]) / 2), 0))
        hang_poster(room, "Affisch_Fika", s1, mid(room, s1) - 0.3, 1.5, "frg:p1")
        hang_tavla(room, "Small_BonadMorgonstund", s1, mid(room, s1) + 0.75, 1.55, "frg:t3")
        lively(room, "friggebod")
        door_zone(room)
        furniture_prefab("friggebod_falu", room.items)
        report += [(room.key, *c) for c in room.checks]

    # --- liten förråd (Shed_01): arbetsbänk och verktyg, en bonad
    if "forrad2" in PR.get("rooms", {}):
        room = Room("forrad2")
        dw = door_wall(room)
        back = opposite(dw)
        pl, yaw = room.wall(back)
        b = bnd("ShelfOld_01_small")
        if b:
            d = (b[5] - b[2]) / 2 + 0.01
            if back in ("-z", "+z"):
                room.put("ShelfOld_01_small", VPROPS["ShelfOld_01_small"], mid(room, back), pl + (d if back == "-z" else -d), yaw, "fr2:shelf", on=HYLLA)
            else:
                room.put("ShelfOld_01_small", VPROPS["ShelfOld_01_small"], pl + (d if back == "-x" else -d), mid(room, back), yaw, "fr2:shelf", on=HYLLA)
        s1, s2 = side_walls(dw)
        hang_tavla(room, "Small_BonadEgenHard", s1, mid(room, s1), 1.55, "fr2:t1")
        lively(room, "forrad2")
        door_zone(room)
        furniture_prefab("forrad2_falu", room.items)
        report += [(room.key, *c) for c in room.checks]

    # --- vedbod (Shed_03, öppen framsida): vedtravar mot bakväggen, huggkubbe framför
    if "vedbod" in PR.get("rooms", {}):
        room = Room("vedbod")
        back = PR["rooms"]["vedbod"].get("back", "+z")
        pl, yaw = room.wall(back)
        b = bnd("WoodPile_02_A")
        if b:
            # vedtravens långsida längs bakväggen: mät vilken axel som är lång
            long_x = (b[3] - b[0]) >= (b[5] - b[2])
            L = max(b[3] - b[0], b[5] - b[2])
            dep = min(b[3] - b[0], b[5] - b[2])
            ya = 0 if long_x else 90
            span = (room.x0, room.x1) if back in ("-z", "+z") else (room.z0, room.z1)
            n = max(1, int((span[1] - span[0] - 0.2) // (L + 0.05)))
            start = (span[0] + span[1]) / 2 - (n * (L + 0.05) - 0.05) / 2 + L / 2
            for k in range(n):
                u = start + k * (L + 0.05)
                name = "WoodPile_02_A"
                if back in ("-z", "+z"):
                    room.put(name, VPROPS[name], u, pl + (dep / 2 + 0.05) * (1 if back == "-z" else -1),
                             ya if back in ("-z", "+z") else ya + 90, f"ved:pile{k}")
                else:
                    room.put(name, VPROPS[name], pl + (dep / 2 + 0.05) * (1 if back == "-x" else -1), u,
                             (ya + 90) % 180, f"ved:pile{k}")
        lb = bnd("LogChopping_01")
        if lb:
            front = {"+z": "-z", "-z": "+z", "+x": "-x", "-x": "+x"}[back]
            fpl, _ = room.wall(front)
            if front in ("-z", "+z"):
                room.put("LogChopping_01", VPROPS["LogChopping_01"], (room.x0 + room.x1) / 2 + 1.0,
                         fpl + (1.2 if front == "+z" else -1.2), 20, "ved:chop", block=False, outside=True)
            else:
                room.put("LogChopping_01", VPROPS["LogChopping_01"], fpl + (1.2 if front == "+x" else -1.2),
                         (room.z0 + room.z1) / 2 + 1.0, 20, "ved:chop", block=False, outside=True)
            room.checks[-2:] = [c for c in room.checks[-2:] if "inom väggarna" not in c[0]]   # står ute, avsiktligt
        lively(room, "vedbod")
        furniture_prefab("vedbod_falu", room.items)
        report += [(room.key, *c) for c in room.checks]
    return report


# ------------------------------------------------------------------ lagerfil och bildlista
WORLD_LAYER = Path(os.environ["SO_LAYER_OUT"]) if os.environ.get("SO_LAYER_OUT") else MOD / "Worlds" / "SO_Test_GM_Layers" / "smahus.layer"
SITE = (float(os.environ.get("SO_SITE_X", "1610")), float(os.environ.get("SO_SITE_Z", "2900")))   # skolan står på 1465 2910     # sydvästra hörnet av tomten; raden 2840 och lamellhuset (1575 2866) lämnas fria
ROW_A = [("garage_vit", 0), ("garage_gul", 9), ("carport", 18), ("friggebod_falu", 29), ("forrad_falu", 39),
         ("forrad2_falu", 47), ("vedbod_falu", 56)]
ROW_B = [("garage_dbg", 0), ("forrad_dbg", 12), ("friggebod_dbg", 22), ("forrad2_dbg", 32), ("vedbod_dbg", 42)]
ROW_B_DZ = 20.0


def site_y(x: float, z: float) -> float:
    pts = PR.get("site", [])
    if not pts:
        return 0.0
    return min(pts, key=lambda p: (p[0] - x) ** 2 + (p[1] - z) ** 2)[2]


def layer() -> list[str]:
    ents, shots = [], []
    for row, dz in ((ROW_A, 0.0), (ROW_B, ROW_B_DZ)):
        for key, dx in row:
            ref = PREFABS.get(key)
            if not ref:
                continue
            x, z = SITE[0] + dx, SITE[1] + dz
            sib = {"garage_gul": "garage_vit", "garage_dbg": "garage_vit", "forrad_dbg": "forrad_falu",
                   "friggebod_dbg": "friggebod_falu", "forrad2_dbg": "forrad2_falu", "vedbod_dbg": "vedbod_falu"}.get(key, key)
            relp = PR.get("rel", {}).get(pref_name(PREFABS.get(sib, ref)), 1)
            y = 0.0 if relp else site_y(x, z)
            ents.append(f'SCR_DestructibleBuildingEntity SO_SH_{key} : "{ref}" {{\n coords {f3((x, y, z))}\n}}\n')
    WORLD_LAYER.write_text(riktning.lager("".join(ents)), encoding="utf-8", newline="\n")
    # bilder: översikt från sydost och nordväst, varje byggnad snett framifrån (söder) och bakifrån
    gy = site_y(SITE[0] + 28, SITE[1] + 10)
    shots.append(f"S_oversikt_syd|{SITE[0] + 28} {gy + 22} {SITE[1] - 22}|0 -0.55 0.83")
    shots.append(f"S_oversikt_nord|{SITE[0] + 28} {gy + 22} {SITE[1] + ROW_B_DZ + 24}|0 -0.55 -0.83")
    for row, dz in ((ROW_A, 0.0), (ROW_B, ROW_B_DZ)):
        for key, dx in row:
            if key not in PREFABS:
                continue
            x, z = SITE[0] + dx, SITE[1] + dz
            g = site_y(x, z)
            shots.append(f"S_{key}_sv|{x - 5:.1f} {g + 2.6:.1f} {z - 8:.1f}|0.5 -0.15 0.85")
            if row is ROW_A:
                shots.append(f"S_{key}_no|{x + 5:.1f} {g + 2.6:.1f} {z + 8:.1f}|-0.5 -0.15 -0.85")
    # interiörer: kameran i rummets ena hörn, 1.6 m över golvet, mot motsatta hörnet
    for key, base in (("garage_vit", "garage"), ("friggebod_falu", "friggebod"), ("forrad_falu", "forrad"),
                      ("forrad2_falu", "forrad2"), ("vedbod_falu", "vedbod")):
        r = PR.get("rooms", {}).get(base)
        if not r or key not in PREFABS:
            continue
        dx = dict(ROW_A)[key]
        ox, oz = SITE[0] + dx, SITE[1]
        g = site_y(ox, oz) + r["floor"]
        for n, (cx, cz) in enumerate(((r["x0"] + 0.25, r["z0"] + 0.25), (r["x1"] - 0.25, r["z1"] - 0.25))):
            tx, tz = (r["x1"] - 0.25, r["z1"] - 0.25) if n == 0 else (r["x0"] + 0.25, r["z0"] + 0.25)
            d = (tx - cx, tz - cz)
            ln = math.hypot(*d)
            shots.append(f"I_{key}_{n}|{ox + cx:.2f} {g + 1.6:.2f} {oz + cz:.2f}|{d[0] / ln:.3f} -0.25 {d[1] / ln:.3f}")
    (ROOT / ".tmp" / "smahus").mkdir(parents=True, exist_ok=True)
    (ROOT / ".tmp" / "smahus" / "shots.txt").write_text("\n".join(shots) + "\n", encoding="utf-8")
    return ents


# ------------------------------------------------------------------ kör
if PHASE2 and PR:
    rep = furnish()
    out = HERE / "smahus_kontroll.txt"
    out.write_text("\n".join(f"{k:10} {'OK ' if ok else 'FEL'}  {t}" for k, t, ok in rep) + "\n", encoding="utf-8")
    bad = [r for r in rep if not r[2]]
    print(f"kontroller: {len(rep) - len(bad)}/{len(rep)} OK")
    for r in bad:
        print("  FEL", r)

for key, (base, ext_cols, door_cols, mlod_col) in SCHEME.items():
    building(key, base, ext_cols, door_cols, mlod_col)
for base in ("garage", "forrad", "friggebod", "forrad2", "vedbod"):
    k = {"garage": "garage_vit"}.get(base, base + "_falu")
    NAMES[base + "_dbg"] = NAMES[k].replace("_Vit", "").replace("_Falu", "")
    building(base, base, {}, None, None, debug=True)
    PREFABS[base + "_dbg"] = PREFABS.pop(base + "_dbg")
carport()
if PHASE2 and PR:
    n = layer()
    print("lager:", WORLD_LAYER, len(n), "entiteter; bilder:", ROOT / ".tmp" / "smahus" / "shots.txt")
GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
(HERE / "prefabs.json").write_text(json.dumps(PREFABS, indent=1), encoding="utf-8")
for k, v in PREFABS.items():
    print(f"{k:16} {v}")
