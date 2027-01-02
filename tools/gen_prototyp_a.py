r"""Prototyp A: falurödda varianter av vanilla-hus, bara genom arv (inga vanilla-filer ändras).

Skriver .emat (som ärver vanilla-materialen och bara byter färger) och .et (som ärver vanilla-
prefaben och byter material i MeshObject + ruinprefab), med .meta-filer. GUID:er sparas i
guids.json bredvid skriptet så att en omkörning behåller dem.

    python tools\gen_prototyp_a.py
"""
from __future__ import annotations

import json
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
GUIDS = Path(__file__).with_name("guids.json")
guids: dict[str, str] = json.loads(GUIDS.read_text()) if GUIDS.exists() else {}

# Färger (Color multiplicerar textur). Falu rödfärg ~ #7F2F22; justeras efter skärmbild.
FALU = "0.42 0.1 0.07 1"
FALU_MLOD = "0.85 0.32 0.26 1"      # bakad fjärrtextur: tona hela, taket blir också rödare
WHITE = "1 1 1 1"
DEBUG = {1: "1 0 0 1", 2: "0 1 0 1", 3: "0 0 1 1", 4: "1 1 0 1"}   # lager 1 röd, 2 grön, 3 blå, 4 gul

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



def _put(path, text: str) -> None:
    """Skriv bara om innehållet ändrats: en omskriven men lika .meta får en öppen Workbench att ladda om
    den, och den omladdningen ger 'Unknown class EntityPrefabResourceClass' (loggar 2026-12-21)."""
    try:
        if path.read_text(encoding="utf-8") == text:
            return
    except OSError:
        pass
    path.write_text(text, encoding="utf-8", newline="\n")

def write(rel: str, text: str, cls: str) -> str:
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parents[0] / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter
    path = MOD / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    _put(path, text)
    _put(MOD / (rel + ".meta"), meta(rel, cls))
    return f"{{{gid(rel)}}}{rel}"


def emat(rel: str, cls: str, parent: str, props: dict[str, str]) -> str:
    body = "".join(f" {k} {v}\n" for k, v in props.items())
    return write(rel, f'{cls} : "{parent}" {{\n{body}}}\n', "EMATResourceClass")


def uid(key: str) -> str:
    return "{" + gid("id:" + key) + "}"


def assigns(pairs: list[tuple[str, str]], key: str) -> str:
    out = "   Materials {\n"
    for src, dst in pairs:
        out += f'    MaterialAssignClass "{uid(key + src)}" {{\n     SourceMaterial "{src}"\n     AssignedMaterial "{dst}"\n    }}\n'
    return out + "   }\n"


A = "Assets/Structures/Houses/Nordic/Falu/Data/"
P = "Prefabs/Structures/Houses/Nordic/"

# --- House_Wooden_E_1I01 -------------------------------------------------------------------
HW = "{A8881459F37584FC}Assets/Structures/Houses/Wooden/House_Wooden_E_1I01/Data/House_Wooden_E_1I01_EXT.emat"
HW_MLOD = "{74772BF3F8EB0016}Assets/Structures/Houses/Wooden/House_Wooden_E_1I01/Data/House_Wooden_E_1I01_EXT_MLOD.emat"
HW_RUIN = "{7FB25AB1ACD1C67F}Assets/Structures/Houses/Wooden/House_Wooden_E_1I01/Data/House_Wooden_E_1I01_EXT_Ruin.emat"
HW_RUIN_MLOD = "{D455718F96ED1A06}Assets/Structures/Houses/Wooden/House_Wooden_E_1I01/Data/House_Wooden_E_1I01_Ruin_MLOD.emat"
HW_PREFAB = "{C212C8AC6001F002}Prefabs/Structures/Houses/Wooden/House_Wooden_E_1I01/House_Wooden_E_1I01.et"
HW_RUIN_PREFAB = "{5CB8A53DA9559013}Prefabs/Structures/Houses/Wooden/House_Wooden_E_1I01/Dst/House_Wooden_E_1I01_Ruin.et"

# Lager 3 = målade brädor (ST_WoodPlanks_01_Paint), 1-2 = puts, 4 = takskiffer (läst ur vanilla-.emat).
hw_ext = emat(A + "SO_House_Wooden_E_1I01_EXT_Falu.emat", "MatPBRMulti", HW, {"Color_3": FALU})
hw_mlod = emat(A + "SO_House_Wooden_E_1I01_EXT_MLOD_Falu.emat", "MatPBRBasic", HW_MLOD, {"Color": FALU_MLOD})
hw_dbg = emat(A + "SO_House_Wooden_E_1I01_EXT_Debug.emat", "MatPBRMulti", HW,
              {"Color": WHITE, **{f"Color_{k}": v for k, v in DEBUG.items()}})
hw_ruin = emat(A + "SO_House_Wooden_E_1I01_EXT_Ruin_Falu.emat", "MatPBRMulti", HW_RUIN, {"Color_3": FALU})
hw_ruin_mlod = emat(A + "SO_House_Wooden_E_1I01_Ruin_MLOD_Falu.emat", "MatPBRBasic", HW_RUIN_MLOD, {"Color": FALU_MLOD})

ruin_rel = P + "Dst/SO_House_Wooden_E_1I01_Ruin_Falu.et"
ruin_ref = write(ruin_rel, (
    f'StaticModelEntity : "{HW_RUIN_PREFAB}" {{\n'
    ' ID "5CAE9B8BF56E4173"\n'
    " components {\n"
    '  MeshObject "{5CAE9B8B9983D35F}" {\n'
    + assigns([("House_Wooden_E_1I01_EXT", hw_ruin), ("House_Wooden_E_1I01_Ruin_MLOD", hw_ruin_mlod)], "hwruin")
    + "  }\n }\n}\n"), "EntityPrefabResourceClass")

MAILBOX = "{3AC9CDFE7E068E5E}Prefabs/Props/Services/Post/Mailbox_02.et"


def house(rel: str, parent: str, mats: list[tuple[str, str]], key: str, ruin: str | None,
          mailbox_at: str | None, extra: str = "", dst: str = "5DA867F489292DF6") -> str:
    t = f'SCR_DestructibleBuildingEntity : "{parent}" {{\n ID "F0DBA538AC2A0552"\n components {{\n'
    t += '  MeshObject "{506EDA9D46FC6C06}" {\n' + assigns(mats, key) + "  }\n"
    if ruin:
        t += ('  SCR_DestructibleBuildingComponent "{' + dst + '}" {\n   m_aEffects {\n'
              f'    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_sRuinsPrefab "{ruin}"\n    }}\n   }}\n  }}\n')
    t += " }\n"
    kids = extra
    if mailbox_at:
        kids += (f'  GenericEntity : "{MAILBOX}" {{\n   ID "{gid("id:mb" + key)}"\n'
                 f"   coords {mailbox_at}\n  }}\n")
    if kids:
        t += " {\n" + kids + " }\n"
    return write(rel, t + "}\n", "EntityPrefabResourceClass")


# --- Svenska tavlor (speltest 2026-12-21: "ersätt befintliga tavlor med svenska") --------------
# Vanilla-möbleringarna kopieras som egna prefabs där bara tavlornas prefab byts mot våra SO_Tavla_*
# (samma ram-bas = samma mått och upphängning; ID och läge behålls). Trähuset: vanilla-huset kopieras
# som mellanled (ärver _Base) med vår möblering; farmhouse ärver redan _Base och får vår möblering.
import re as _re
import subprocess as _sp
import sys as _sys
_HARN = ROOT.parent / "workbench-api-baseline" / "tools"
_DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
_VSRC = ROOT / ".tmp" / "vemat"


def vanilla(path: str) -> str:
    f = _VSRC / path
    if not f.exists():
        pak = _sp.run([_sys.executable, "-I", str(_HARN / "pak.py"), "find", str(_DATA), path],
                      capture_output=True, text=True).stdout.split()[0]
        _sp.run([_sys.executable, "-I", str(_HARN / "pak.py"), "extract", str(_DATA / pak), path, str(_VSRC)],
                check=True, capture_output=True)
    return f.read_text(encoding="utf-8")


_TAV = MOD / "Prefabs/Props/Decorations/Tavlor"


def tavla(name: str) -> str | None:
    m = _TAV / f"SO_Tavla_{name}.et.meta"
    if not m.exists():
        return None
    g = _re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}Prefabs/Props/Decorations/Tavlor/SO_Tavla_{name}.et"


SV = {   # vanilla-ram -> våra motiv i tur och ordning
    "PaintingBig_01": ["Big_AlgarVinter", "Big_BonadBortaBra", "Big_Stadshuset", "Big_BonadHallTruten"],
    "PaintingBig_02": ["Big_AffischNorrland", "Big_Tuvstarr", "Big_BonadVantar"],   # Molnet = tom ram i spel (NOTES, Radhus)
    "PaintingSmall_01": ["Small_Dalahast", "Small_Midsommardans", "Small_BonadSvenskTiger"],
    "PaintingSmall_02": ["Small_RottHus", "Small_AlgSkogsbryn", "Small_BonadMorgonstund", "Small_BonadEgenHard"],
}
SWAPPED: dict[str, list[str]] = {}


def svensk_moblering(src: str, rel: str) -> str:
    text = vanilla(src)
    used = {k: 0 for k in SV}
    out = []

    def sub(m):
        frame = m.group(2)
        lst = SV[frame]
        ref = tavla(lst[used[frame] % len(lst)])
        if not ref:
            return m.group(0)
        out.append(f"{m.group(1)} -> {lst[used[frame] % len(lst)]}")
        used[frame] += 1
        return f'"{ref}"'
    text = _re.sub(r'"\{[0-9A-F]{16}\}Prefabs/Props/Decorations/Paintings/((Painting(?:Big|Small)_0[12])_[A-Za-z0-9]+)\.et"',
                   sub, text)
    text = extra_rekvisita(text, rel, out)
    text = add_moraklocka(text, rel, out)
    text = add_hierarchy(text, rel)
    SWAPPED[rel] = out
    return write(rel, text, "EntityPrefabResourceClass")


_BND = json.loads((Path(__file__).with_name("furniture_bounds.json")).read_text()) \
    if Path(__file__).with_name("furniture_bounds.json").exists() else {}
_REKV = MOD / "Prefabs/Props/Decorations/Rekvisita"


def rekv(name: str) -> str | None:
    m = _REKV / f"SO_{name}.et.meta"
    if not m.exists():
        return None
    g = _re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}Prefabs/Props/Decorations/Rekvisita/SO_{name}.et"


def _rot(lx, lz, yaw):
    import math as _m
    t = _m.radians(yaw)
    return lx * _m.cos(t) + lz * _m.sin(t), -lx * _m.sin(t) + lz * _m.cos(t)


def add_moraklocka(text: str, rel: str, out: list) -> str:
    """Moraklockan i vardagsrummet (tools/moraklocka.json: prefab, mått, placering per hus; tools/mora.py tar
    fram och prövar placeringen mot mätningen). Ingen klocka förrän prefaben finns och kontrollen går igenom.
    Hierarchy sätts av add_hierarchy (egen SO_-sak utan Hierarchy i baskedjan)."""
    cfg = json.loads((Path(__file__).with_name("moraklocka.json")).read_text(encoding="utf-8"))
    hits = [(k, pl) for k, pl in cfg["placering"].items() if pl.get("mobelfil") == rel]
    if not hits:
        return text
    key, pl = hits[0]
    prefab = cfg.get("prefabs", {}).get(cfg.get("farg", {}).get(key, ""))
    if not prefab:
        print(f"moraklocka {key}: ingen prefab än ({cfg.get('farg', {}).get(key)}), hoppar över")
        return text
    if cfg.get("bounds_antagna"):
        print(f"moraklocka {key}: måtten är antagna, inte uppmätta: hoppar över")
        return text
    _sys.path.insert(0, str(Path(__file__).parent))
    import mora
    errs = mora.kontroll(key)
    if errs:
        print(f"moraklocka {key}: placeringen underkänd, ingen klocka:", "; ".join(errs))
        return text
    x, y, z = pl["coords"]
    hier = (f'   components {{\n    Hierarchy "{{{gid("hier:mora:" + rel)}}}" {{\n    }}\n   }}\n'
            if cfg.get("hierarchy") else "")          # prefaben ärver ingen: på instansen (add_hierarchy hoppar då över)
    kid = (f'  GenericEntity : "{prefab}" {{\n   ID "{gid("id:mora:" + rel)}"\n{hier}'
           f'   coords {x:.3f} {y:.3f} {z:.3f}\n   angles 0 {pl["yaw"]:g} 0\n  }}\n')
    out.append("+ moraklocka")
    i = text.rstrip().rfind("}")
    j = text.rstrip()[:i].rstrip().rfind("\n") + 1
    return text[:j] + kid + text[j:]


def add_hierarchy(text: str, rel: str) -> str:
    """Rivning (NOTES.md, Radhus): våra egna saker (SO_: tavlor, fotoramar, mattor) och möbelgruppens rot
    behöver en Hierarchy, annars blir de kvar i luften när huset rivs. Inte där baskedjan redan har en
    (affischer). GUID:erna är stabila (nyckel = filen + barnets ID)."""
    def chain_has(ref):
        path, t = _re.sub(r"^\{[0-9A-F]+\}", "", ref), ""
        while path:
            f = MOD / path
            x = f.read_text(encoding="utf-8-sig") if f.exists() else vanilla(path)
            t += x + "\n"
            m = _re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
            path = m and m[1]
        return _re.search(r"^  Hierarchy\b", t, _re.M) is not None

    def one(m):
        ind, head, ref, idl, rest = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        if "/SO_" not in ref or "Hierarchy" in rest or chain_has(ref):
            return m.group(0)
        return (f'{head}{ind} ID "{idl}"\n{ind} components {{\n{ind}  Hierarchy "{{{gid("hier:" + rel + idl)}}}" {{\n'
                f'{ind}  }}\n{ind} }}\n{rest}')
    text = _re.sub(r'(?m)^(  +)(\w+ : "(\{[0-9A-F]{16}\}[^"]+)" \{\n)\1 ID "([0-9A-F]+)"\n((?:\1 .*\n)*?\1\})',
                   lambda m: one(type("M", (), {"group": lambda self, k=0: (m.group(0) if k == 0 else
                                                  [None, m.group(1), m.group(1) + m.group(2), m.group(3), m.group(4), m.group(5)][k])})()),
                   text)
    if not _re.search(r"^ components \{\n  Hierarchy", text, _re.M):
        text = _re.sub(r'^( ID "[0-9A-F]+"\n)', lambda m: m.group(1) + f' components {{\n  Hierarchy "{{{gid("hier:root:" + rel)}}}" {{\n  }}\n }}\n',
                       text, count=1, flags=_re.M)
    return text


def extra_rekvisita(text: str, rel: str, out: list) -> str:
    """Omgång 2: en fotoram mitt på varje (enkel) Dresser_01 och en trasmatta under varje Table_01."""
    pat = _re.compile(r'\n  GenericEntity : "\{[0-9A-F]{16}\}Prefabs/Props/Furniture/(Dresser_01|Table_01)\.et" \{\n'
                      r'   ID "[0-9A-F]+"\n   coords (\S+) (\S+) (\S+)\n(?:   angles (\S+) (\S+) (\S+)\n)?  \}')
    # även grupperade ($grp) byråer/bord: varje instans '   {\n    ID ..\n    coords ..\n    angles ..\n   }'
    grp = _re.compile(r'\n  \$grp GenericEntity : "\{[0-9A-F]{16}\}Prefabs/Props/Furniture/(Dresser_01|Table_01)\.et" \{\n((?:   .*\n)*?)  \}')
    inst = _re.compile(r'    coords (\S+) (\S+) (\S+)\n(?:    angles (\S+) (\S+) (\S+)\n)?')
    found = [(m.group(1), m.group(2, 3, 4), m.group(6)) for m in pat.finditer(text)]
    for g in grp.finditer(text):
        found += [(g.group(1), i.group(1, 2, 3), i.group(5)) for i in inst.finditer(g.group(2))]
    add = []
    for n, (kind, xyz, yw) in enumerate(found):
        x, y, z = (float(v) for v in xyz)
        yaw = float(yw or 0)
        if kind == "Dresser_01" and "Dresser_01" in _BND and "TablePhotoFrame_01_base" in _BND:
            b, f = _BND["Dresser_01"], _BND["TablePhotoFrame_01_base"]
            name = ["Foto_Fyren", "Foto_Skargarden", "Foto_Bjorkar", "Foto_Lucia"][(n + len(rel)) % 4]
            ref = rekv(name)
            if not ref:
                continue
            dx, dz = _rot((b[0] + b[3]) / 2 - (f[0] + f[3]) / 2, (b[2] + b[5]) / 2 - (f[2] + f[5]) / 2, yaw)
            add.append((ref, (x + dx, y + b[4] - f[1], z + dz), yaw + 15, name))
        elif kind == "Table_01" and "Table_01" in _BND and "Carpet_03_base" in _BND:
            b, f = _BND["Table_01"], _BND["Carpet_03_base"]
            name = ["Matta_RodGra", "Matta_BlaVit"][n % 2]
            ref = rekv(name)
            if not ref:
                continue
            dx, dz = _rot((b[0] + b[3]) / 2 - (f[0] + f[3]) / 2, (b[2] + b[5]) / 2 - (f[2] + f[5]) / 2, yaw)
            add.append((ref, (x + dx, y + b[1] - f[1] + 0.005, z + dz), yaw, name))
    if not add:
        return text
    kids = "".join(f'  GenericEntity : "{r}" {{\n   ID "{gid("id:rekv:" + rel + str(i))}"\n'
                   f'   coords {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}\n   angles 0 {yw:g} 0\n  }}\n'
                   for i, (r, p, yw, _) in enumerate(add))
    out += [f"+ {nm}" for *_, nm in add]
    i = text.rstrip().rfind("}")          # prefabens sista '}' ; barnblocket slutar med ' }' före den
    j = text.rstrip()[:i].rstrip().rfind("\n") + 1     # början av raden ' }'
    return text[:j] + kids + text[j:]


HW_FURN_SV = svensk_moblering(
    "Prefabs/Structures/Houses/Wooden/House_Wooden_E_1I01/Furniture/House_Wooden_E_1I01_furniture_01.et",
    P + "Furniture/SO_House_Wooden_E_1I01_furniture_sv.et")
FH_FURN_SV = svensk_moblering(
    "Prefabs/Structures/Houses/Farm/FarmHouse_E_1L01/Furniture/FarmHouse_E_1L01_furniture_01.et",
    P + "Furniture/SO_FarmHouse_E_1L01_furniture_sv.et")
_hw_text = vanilla("Prefabs/Structures/Houses/Wooden/House_Wooden_E_1I01/House_Wooden_E_1I01.et")
_old_furn = "{05368CD6D20E22BE}Prefabs/Structures/Houses/Wooden/House_Wooden_E_1I01/Furniture/House_Wooden_E_1I01_furniture_01.et"
assert _old_furn in _hw_text
HW_PREFAB = write(P + "Base/SO_House_Wooden_E_1I01_Sv.et", _hw_text.replace(_old_furn, HW_FURN_SV),
                  "EntityPrefabResourceClass")
for k, v in SWAPPED.items():
    print(k, len(v), "tavlor bytta:", "; ".join(v))

_sys.path.insert(0, str(ROOT / "tools/dorrar")); import utat  # noqa: E402  ytterdörrarna slår utåt
hw_falu = house(P + "SO_House_Wooden_E_1I01_Falu.et", HW_PREFAB,
                [("House_Wooden_E_1I01_EXT", hw_ext), ("House_Wooden_E_1I01_EXT_MLOD", hw_mlod)],
                "hwfalu", ruin_ref, None)               # ytterdörren slår inåt, utåt stod den över trappan (issue #1)
hw_debug = house(P + "SO_House_Wooden_E_1I01_Debug.et", HW_PREFAB,
                 [("House_Wooden_E_1I01_EXT", hw_dbg)], "hwdbg", None, None)

# --- FarmHouse_E_1L01 (träpanelad variant) ----------------------------------------------------
FH_WOOD = "{3AF7F26E53E5224E}Assets/Structures/Houses/Farm/FarmHouse_E_1L01/Data/FarmHouse_E_1L01_Ext1_wood.emat"
FH_MLOD = "{FDDD9D3189C919A3}Assets/Structures/Houses/Farm/FarmHouse_E_1L01/Data/FarmHouse_E_1L01_EXT_wood_MLOD.emat"
FH_PREFAB = "{23ED22AC15AA9EE7}Prefabs/Structures/Houses/Farm/FarmHouse_E_1L01/FarmHouse_E_1L01_Base.et"

# Vanilla _Wood-varianten lägger till möblerna som barn; vi ärver _Base och gör likadant.
FH_FURN = ('  GenericEntity : "{3699B29980A38F7D}Prefabs/Structures/Houses/Farm/FarmHouse_E_1L01/Furniture/FarmHouse_E_1L01_furniture_01.et" {\n'
           '   ID "5B18E406282C2435"\n   coords 0 0 0\n  }\n')
FH_FURN = FH_FURN.replace("{3699B29980A38F7D}Prefabs/Structures/Houses/Farm/FarmHouse_E_1L01/Furniture/FarmHouse_E_1L01_furniture_01.et",
                          FH_FURN_SV)
# Lager 1 = brädor, 2 = slitna brädor (rostmask), 3 = grovt hyvlat trä, 4 = detaljränder.
fh_ext = emat(A + "SO_FarmHouse_E_1L01_Ext1_Falu.emat", "MatPBRMulti", FH_WOOD,
              {"Color_1": FALU, "Color_2": FALU, "Color_3": WHITE})
fh_mlod = emat(A + "SO_FarmHouse_E_1L01_EXT_MLOD_Falu.emat", "MatPBRBasic", FH_MLOD, {"Color": FALU_MLOD})
fh_dbg = emat(A + "SO_FarmHouse_E_1L01_Ext1_Debug.emat", "MatPBRMulti", FH_WOOD,
              {f"Color_{k}": v for k, v in DEBUG.items()})
# Ruinmodellen har husets eget fasadmaterial kvar på platsen Ext1, så samma .emat går på båda.
fh_ruin_mlod = emat(A + "SO_FarmHouse_E_1L01_Ruin_MLOD_Falu.emat", "MatPBRBasic", "{8075EBCA2C25F2F1}Assets/Structures/Houses/Farm/FarmHouse_E_1L01/Data/FarmHouse_E_1L01_Ruin_wood_MLOD.emat", {"Color": FALU_MLOD})
fh_ruin = write(P + "Dst/SO_FarmHouse_E_1L01_Ruin_Falu.et", (
    'StaticModelEntity : "{AE32E09A3E9BD8E5}Prefabs/Structures/Houses/Farm/FarmHouse_E_1L01/Dst/FarmHouse_E_1L01_Ruin.et" {\n'
    ' ID "5CAE9B8BF56E4173"\n components {\n  MeshObject "{5CAE9B8B9983D35F}" {\n'
    + assigns([("FarmHouse_E_1L01_Ext1", fh_ext), ("FarmHouse_E_1L01_Ruin_MLOD", fh_ruin_mlod)], "fhruin")
    + "  }\n }\n}\n"), "EntityPrefabResourceClass")
fh_falu = house(P + "SO_FarmHouse_E_1L01_Falu.et", FH_PREFAB,
                [("FarmHouse_E_1L01_Ext1", fh_ext), ("FarmHouse_E_1L01_EXT_MLOD", fh_mlod)],
                "fhfalu", fh_ruin, None, FH_FURN + utat.BONDGARD, "5F24D63EFE3057AA")
fh_debug = house(P + "SO_FarmHouse_E_1L01_Debug.et", FH_PREFAB,
                 [("FarmHouse_E_1L01_Ext1", fh_dbg)], "fhdbg", None, None, FH_FURN)

GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True))
for r in (hw_falu, hw_debug, ruin_ref, fh_falu, fh_debug):
    print(r)
