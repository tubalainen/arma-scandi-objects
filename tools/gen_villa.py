r"""Villa 60-70-tal: svenska varianter av vanilla House_Village_E_1I04 (enplanshus med garage), bara arv.

Ägaren 2026-12-21: "återanvänd vanilla-objekten och re-skinna dem för snabbast väg framåt" och
"dom ska dukas med de tavlorna som vi tagit fram". Samma recept som prototyp A (gen_prototyp_a.py):

- Väggmaterialet (MatPBRMulti, 4 lager med global mask) ärvs och lagren byts:
  lager 1 = husets bas (hela gavlar och väggar; vanilla _red byter bara detta lager), lager 2 = ljusa
  fält kring fönstren (gör "fönsterband"), lager 3-4 = flagnande puts/tegel (stängs av, 2000-talsskick).
- Fjärrmodellen (MLOD, bakad textur) ärvs med färgton.
- Möbleringen kopieras med svenska tavlor i vanillans tavelplatser + fotoram på byrån + trasmatta
  under bordet (samma logik som gen_prototyp_a.py:svensk_moblering).
- Husets prefab per modell (t, sf, sr) kopieras som bas (förälder _base) med vår möblering, och varje
  skal ärver basen och byter material.

    python tools\gen_villa.py

Egna GUID:er i tools\villa_guids.json (rör inte guids.json, som andra trådar skriver i).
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

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
GUIDS = Path(__file__).with_name("villa_guids.json")
guids: dict[str, str] = json.loads(GUIDS.read_text()) if GUIDS.exists() else {}
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]
HARN = ROOT.parent / "workbench-api-baseline" / "tools"
DATA = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger\addons\data")
VSRC = ROOT / ".tmp" / "villa" / "v"


def gid(key: str) -> str:
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def meta(rel: str, cls: str) -> str:
    lines = ["MetaFileClass {", f' Name "{{{gid(rel)}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLATFORMS):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    return "\n".join(lines + [" }", "}", ""])


DRY = os.environ.get("SO_DRYRUN")      # torrkörning: skriv i den mappen i stället för i modden


def write(rel: str, text: str, cls: str) -> str:
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parents[0] / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter
    path = (Path(DRY) if DRY else MOD) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    path.with_name(path.name + ".meta").write_text(meta(rel, cls), encoding="utf-8", newline="\n")
    return f"{{{gid(rel)}}}{rel}"


def vanilla(path: str) -> str:
    f = VSRC / path
    if not f.exists():
        pak = subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "find", str(DATA), path],
                             capture_output=True, text=True).stdout.split()[0]
        subprocess.run([sys.executable, "-I", str(HARN / "pak.py"), "extract", str(DATA / pak), path, str(VSRC)],
                       check=True, capture_output=True)
    return f.read_text(encoding="utf-8")


def uvt(key: str, tile: float) -> str:
    return f'MatUVTransform "{{{gid("uvt:" + key)}}}" {{\n  TilingU {tile:g}\n  TilingV {tile:g}\n }}'


def emat(rel: str, cls: str, parent: str, props: dict[str, str]) -> str:
    body = "".join(f" {k} {v}\n" for k, v in props.items())
    return write(rel, f'{cls} : "{parent}" {{\n{body}}}\n', "EMATResourceClass")


# ------------------------------------------------------------------ vanilla
V = "Assets/Structures/Houses/Village/House_Village_E_1I04/Data/"
WALLS = "{7CCAEF7A9E5DF5CA}" + V + "House_Village_E_1I04_walls.emat"
MLOD = "{3BD1E4A345B5A8DE}" + V + "House_Village_E_1I04_mlod.emat"
MLOD_RED = "{910B6724C0D8EECD}" + V + "House_Village_E_1I04_mlod_red.emat"
PV = "Prefabs/Structures/Houses/Village/House_Village_E_1I04/"
MODELS = {   # modell -> vanilla-prefab (förälder _base för alla)
    "t": PV + "House_Village_E_1I04t.et",
    "sf": PV + "House_Village_E_1I04sf.et",
    "sr": PV + "House_Village_E_1I04sr.et",
}
OLD_FURN = "{BE689B4628B0BA1B}" + PV + "Furniture/House_Village_E_1I04_furniture_01.et"

SD = "Assets/_SharedData/"
BRICK = ('"{ABF409BE2A5CFA20}' + SD + 'Brick/ST_Bricks_02_BCR.edds"', '"{932CB22CF32BA8BE}' + SD + 'Brick/ST_Bricks_02_NMO.edds"')
PLANK = ('"{2F62948847C4D093}' + SD + 'Wood/ST_WoodPlanks_01_Paint_BCR.edds"', '"{32129ACB7B31034F}' + SD + 'Wood/ST_WoodPlanks_01_NMO.edds"')

# ------------------------------------------------------------------ skal
# Färgerna multiplicerar texturen. Tiling justeras efter bilder (tegel ska ha ca 7,5 cm skift).
CLEAN = {"Enabled_3": "0", "Enabled_4": "0", "DirtOpacity": "0.05", "MudOpacity": "0.12"}
SKINS = {
    # namn: (modell, lager1 (tex, färg, tiling), lager2 (tex, färg, tiling), MLOD-förälder, MLOD-färg)
    "TegelRod": ("t", (BRICK, "1.05 0.82 0.74 1", 0.5), (PLANK, "0.92 0.92 0.88 1", 1.0), MLOD_RED, "1 1 1 1"),
    "PanelBrun": ("sf", (PLANK, "0.2 0.11 0.06 1", 1.0), (PLANK, "0.92 0.92 0.88 1", 1.0), MLOD_RED, "0.62 0.5 0.42 1"),
    "PanelGul": ("sr", (PLANK, "0.9 0.7 0.36 1", 1.0), (PLANK, "0.95 0.95 0.92 1", 1.0), MLOD, "1.15 1.05 0.75 1"),
}
DEBUG = {"Color_1": "1 0 0 1", "Color_2": "0 1 0 1", "Color_3": "0 0 1 1", "Color_4": "1 1 0 1",
         "BCR_1": PLANK[0], "BCR_2": PLANK[0], "BCR_3": PLANK[0], "BCR_4": PLANK[0]}

A = "Assets/Structures/Houses/Nordic/Villa60/Data/"
P = "Prefabs/Structures/Houses/Nordic/Villa60/"


def layer(n: int, spec, key: str) -> dict[str, str]:
    (bcr, nmo), col, tile = spec
    return {f"Color_{n}": col, f"BCR_{n}": bcr, f"NMO_{n}": nmo, f"UVTransform_{n}": uvt(f"{key}{n}", tile)}


mats = {}
for name, (model, l1, l2, mp, mc) in SKINS.items():
    w = emat(A + f"SO_Villa60_{name}_walls.emat", "MatPBRMulti", WALLS, {**layer(1, l1, name), **layer(2, l2, name), **CLEAN})
    m = emat(A + f"SO_Villa60_{name}_mlod.emat", "MatPBRBasic", mp, {"Color": mc})
    mats[name] = (w, m)
# ruinen (vanilla sf_Ruin, samma 4-lagersmaterial; källnamn lästa ur xob:en)
RUIN = "{33C1244FFB940CDF}Prefabs/Structures/Houses/Village/House_Village_E_1I04/Dst/House_Village_E_1I04sf_Ruin.et"
RUIN_WALLS = "{391807C51B402038}" + V + "House_Village_E_1I04sf_Ruin_walls.emat"
RUIN_MLOD = {MLOD: "{8E8908414BA5D7D2}" + V + "House_Village_E_1I04sf_Ruin_MLOD.emat",
             MLOD_RED: "{CDC0AF0ABD3725FE}" + V + "House_Village_E_1I04sf_Ruin_Red_MLOD.emat"}
ruins = {}
for name, (model, l1, l2, mp, mc) in SKINS.items():
    rw = emat(A + f"SO_Villa60_{name}_Ruin_walls.emat", "MatPBRMulti", RUIN_WALLS, {**layer(1, l1, name + "R"), **layer(2, l2, name + "R"), **CLEAN})
    rm = emat(A + f"SO_Villa60_{name}_Ruin_mlod.emat", "MatPBRBasic", RUIN_MLOD[mp], {"Color": mc})
    t = (f'StaticModelEntity : "{RUIN}" {{\n ID "5CAE9B8BF56E4173"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n   Materials {{\n')
    for src_, dst_ in (("House_Village_E_1I04_walls_Ruin", rw), ("House_Village_E_1I04sf_Ruin_MLOD", rm)):
        t += (f'    MaterialAssignClass "{{{gid("id:ruin" + name + src_)}}}" {{\n     SourceMaterial "{src_}"\n'
              f'     AssignedMaterial "{dst_}"\n    }}\n')
    ruins[name] = write(P + f"Dst/SO_Villa60_{name}_Ruin.et", t + "   }\n  }\n }\n}\n", "EntityPrefabResourceClass")

# ytterdörrar som slår utåt: egna DoorSet som ärver vanilla och vänder dörrbladets AngleRange.
# Uppmätt i lamellhuset (speltest 2026-12-21): DoorSet_Village_E_01_R_EXT med lokal +Z in i huset slog inåt,
# och vanillas dörrsocklar har +Z in i huset. R-bladet har AngleRange -90 (L-bladet motorns standard, +90).
DOORS = {  # vanilla-dörrset -> (bladets ID i dörrsetet, bladets prefab, ny AngleRange)
    "{DCBFFCA88A5635E6}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_L_EXT_COV_M1_brown.et":
        ("568ABA4E8BCF4191", "{A460E80C7AB3A1B4}Prefabs/Structures/BuildingParts/Doors/Door_Village_E_A_LEFT_EXT_COV_B.et", -90),
    "{CC6B92AEE60F0AAC}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_EXT_COV_B_brown.et":
        ("5564931ADBF597B6", "{93962A19B53541DE}Prefabs/Structures/BuildingParts/Doors/Door_Village_E_A_RIGHT_EXT_COV_B.et", 90),
    "{3F9C5D8889FB5EC2}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_EXT_COV_M1_brown.et":
        ("5564931B76D833CD", "{93962A19B53541DE}Prefabs/Structures/BuildingParts/Doors/Door_Village_E_A_RIGHT_EXT_COV_B.et", 90),
}
DOOR_SWAP = {}
for vref, (leaf_id, leaf, ang) in DOORS.items():
    stem = vref.split("/")[-1][:-3]
    t = (f'GenericEntity : "{vref}" {{\n {{\n  GenericEntity : "{leaf}" {{\n   ID "{leaf_id}"\n   components {{\n'
         f'    DoorComponent "{{221C667A9F7D4B69}}" {{\n     AngleRange {ang}\n    }}\n'
         f'    Hierarchy "{{7642683606C70747}}" {{\n     PivotID "{"socket_door_LEFT" if "_L_" in stem else "socket_door_right"}"\n    }}\n'
         f'   }}\n  }}\n }}\n}}\n')
    # Hierarchy med PivotID: utan den hamnar det överskrivna bladet på karmens origo, mitt i dörrhålet
    # (speltest 2026-12-22 18:07; samma fel som i hallarna och sjöboden). Sockelnamnen är spelets egna.
    DOOR_SWAP[vref] = write(P + f"Doors/SO_{stem}_Ut.et", t, "EntityPrefabResourceClass")

mats["Debug"] = (emat(A + "SO_Villa60_Debug_walls.emat", "MatPBRMulti", WALLS, DEBUG), None)

# ------------------------------------------------------------------ möblering med svenska tavlor
TAV = MOD / "Prefabs/Props/Decorations/Tavlor"
REKV = MOD / "Prefabs/Props/Decorations/Rekvisita"


def ref_of(folder: Path, stem: str, sub: str) -> str | None:
    m = folder / f"{stem}.et.meta"
    if not m.exists():
        return None
    g = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}Prefabs/Props/Decorations/{sub}/{stem}.et" if g else None


SV = {   # vanilla-ram -> våra motiv (andra än lamellhuset och trähusen använder först, där det går)
    "PaintingBig_01": ["Big_BonadHjarterum", "Big_Stadshuset", "Big_AlgarVinter"],
    "PaintingBig_02": ["Big_Tuvstarr", "Big_Molnet"],
    "PaintingSmall_01": ["Small_Midsommardans", "Small_BonadSvenskTiger", "Small_Dalahast"],
    "PaintingSmall_02": ["Small_BonadEgenHard", "Small_RottHus"],
}
BOUNDS = json.loads((Path(__file__).with_name("furniture_bounds.json")).read_text(encoding="utf-8"))


def rot(lx, lz, yaw):
    t = math.radians(yaw)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


INRED = json.loads(Path(__file__).with_name("villa_inred.json").read_text(encoding="utf-8")) \
    if Path(__file__).with_name("villa_inred.json").exists() else {}


def inred_refs() -> dict[str, str]:
    sys.path.insert(0, str(Path(__file__).parent))
    import villa_inred
    return villa_inred.refs()


def remove_items(text: str, rem: list[dict]) -> tuple[str, int]:
    """tar bort vanilla-möbler ur kopian: {"p": namndel, "x": .., "z": ..} (husets lokala, ±0.06 m)"""
    def hit(name, block):
        m = re.search(r"coords (\S+) \S+ (\S+)", block)
        if not m:
            return False
        x, z = float(m.group(1)), float(m.group(2))
        return any(r["p"] in name and abs(x - r["x"]) < 0.06 and abs(z - r["z"]) < 0.06 for r in rem)
    lines = text.split("\n")
    out, i, n = [], 0, 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r'  (\$grp )?GenericEntity : "([^"]+)" \{$', ln)
        if not m:
            out.append(ln)
            i += 1
            continue
        name = Path(m.group(2)).stem
        j = i + 1
        while lines[j] != "  }":
            j += 1
        body = lines[i + 1:j]
        if not m.group(1):
            if hit(name, "\n".join(body)):
                n += 1
            else:
                out += lines[i:j + 1]
        else:
            subs, k, cur = [], 0, None
            while k < len(body):
                if body[k] == "   {":
                    cur = [body[k]]
                elif body[k] == "   }":
                    cur.append(body[k])
                    subs.append(cur)
                    cur = None
                elif cur is not None:
                    cur.append(body[k])
                k += 1
            keep = [b for b in subs if not hit(name, "\n".join(b))]
            n += len(subs) - len(keep)
            if keep:
                out.append(ln)
                for b in keep:
                    out += b
                out.append("  }")
        i = j + 1
    return "\n".join(out), n


def moblering(rel: str) -> tuple[str, list[str]]:
    text = vanilla(PV + "Furniture/House_Village_E_1I04_furniture_01.et")
    used = {k: 0 for k in SV}
    log: list[str] = []

    def sub(m):
        frame = m.group(2)
        lst = SV[frame]
        stem = "SO_Tavla_" + lst[used[frame] % len(lst)]
        r = ref_of(TAV, stem, "Tavlor")
        if not r:
            log.append(f"{m.group(1)}: {stem} saknas, vanilla kvar")
            return m.group(0)
        used[frame] += 1
        log.append(f"{m.group(1)} -> {stem}")
        return f'"{r}"'
    text = re.sub(r'"\{[0-9A-F]{16}\}Prefabs/Props/Decorations/Paintings/((Painting(?:Big|Small)_0[12])_[A-Za-z0-9]+)\.et"',
                  sub, text)
    # fotoram på byrån, trasmatta under köksbordet (som gen_prototyp_a.py:extra_rekvisita)
    pat = re.compile(r'\n  GenericEntity : "\{[0-9A-F]{16}\}Prefabs/Props/Furniture/(Dresser_01|Table_01)\.et" \{\n'
                     r'   ID "[0-9A-F]+"\n   coords (\S+) (\S+) (\S+)\n(?:   angles (\S+) (\S+) (\S+)\n)?  \}')
    add = []
    for n, m in enumerate(pat.finditer(text)):
        kind = m.group(1)
        x, y, z = (float(v) for v in m.group(2, 3, 4))
        yaw = float(m.group(6) or 0)
        if kind == "Dresser_01":
            b, f = BOUNDS["Dresser_01"], BOUNDS["TablePhotoFrame_01_base"]
            stem, extra_y, turn = "SO_Foto_Sommarstugan", b[4] - f[1], 15
        else:
            b, f = BOUNDS["Table_01"], BOUNDS["Carpet_03_base"]
            stem, extra_y, turn = "SO_Matta_BlaVit", b[1] - f[1] + 0.005, 0
        r = ref_of(REKV, stem, "Rekvisita")
        if not r:
            log.append(f"{stem} saknas")
            continue
        dx, dz = rot((b[0] + b[3]) / 2 - (f[0] + f[3]) / 2, (b[2] + b[5]) / 2 - (f[2] + f[5]) / 2, yaw)
        add.append((r, (x + dx, y + extra_y, z + dz), yaw + turn, stem))
    kids = "".join(f'  GenericEntity : "{r}" {{\n   ID "{gid("id:rekv:" + rel + str(i))}"\n'
                   f'   coords {p[0]:.3f} {p[1]:.3f} {p[2]:.3f}\n   angles 0 {yw:g} 0\n  }}\n'
                   for i, (r, p, yw, _) in enumerate(add))
    log += [f"+ {s}" for *_, s in add]
    # inredning 2026-12-22 (tools\villa_inred.json, prövad med tools\villa_inred.py check)
    text, nrem = remove_items(text, INRED.get("remove", []))
    log.append(f"inredning: {nrem} borttagna")
    rr = dict(INRED.get("refs", {}))      # check skriver in referenserna, så gen klarar sig utan .tmp
    if any(a["p"] not in rr for a in INRED.get("placed", INRED.get("add", []))):
        rr = {**inred_refs(), **rr}
    ADDS = INRED.get("placed", INRED.get("add", []))   # "placed" = prövat och rättat av villa_inred.py check --fix
    for i, a in enumerate(ADDS):
        r = rr.get(a["p"])
        if not r:
            log.append(f'inredning: {a["p"]} saknar ref')
            continue
        key = a.get("id") or f'{a["p"]}@{a["x"]:.2f},{a["z"]:.2f}'
        kids += (f'  GenericEntity : "{r}" {{\n   ID "{gid("id:inred:" + key)}"\n'
                 f'   coords {a["x"]:.3f} {a.get("y", 0.19):.3f} {a["z"]:.3f}\n   angles {a.get("pitch", 0):g} {a.get("yaw", 0):g} {a.get("roll", 0):g}\n'
                 + (f'   components {{\n    Hierarchy "{{{gid("hier:inred:" + key)}}}" {{\n    }}\n   }}\n' if a.get("hierarchy") else "")
                 + '  }\n')
    log.append(f'inredning: {len(ADDS)} tillagda')
    # eget betonggolv i garagedelen (tools\\smahus\\garagegolv.py): allt som står där höjs lika mycket
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parent / "smahus")); import garagegolv  # noqa: E401,E702
    upp = lambda m: m[0] if float(m[2]) < garagegolv.GOLV["Villa"][0][0] else f"{m[1]}{m[2]} {float(m[3]) + garagegolv.HOJD:g} {m[4]}"  # noqa: E731
    text, kids = (re.sub(r"(\n\s*coords )(\S+) (\S+) (\S+)", upp, q) for q in (text, kids))
    kids += f'  GenericEntity : "{garagegolv.filer()["Villa"]}" {{\n   ID "{gid("id:garagegolv")}"\n   coords 0 0 0\n  }}\n'
    t = text.rstrip()
    i = t.rfind("}")
    j = t[:i].rstrip().rfind("}")
    text = t[:j] + kids + t[j:] + "\n"
    return write(rel, text, "EntityPrefabResourceClass"), log


FURN, FLOG = moblering(P + "Furniture/SO_Villa60_furniture_sv.et")

# ------------------------------------------------------------------ hus
bases = {}
sys.path.append(str(Path(__file__).resolve().parent / "smahus"))
import snorasskydd  # noqa: E402
SNO = snorasskydd.filer()
for model, src in MODELS.items():
    t = vanilla(src)
    assert OLD_FURN in t, src
    t = t.replace(OLD_FURN, FURN)
    for vref, new in DOOR_SWAP.items():
        # Bara ytterdörrarna: samma dörrset på en innersockel (huset -> garaget i sf/sr) ska slå in i huset,
        # annars står den öppna dörren framför garageporten (dörrmätningen 2026-12-26, tools\dorrar).
        d = t.split(vref)
        t = d[0] + "".join((vref if re.search(r'PivotID "(socket_\w+)"', x)[1].startswith("socket_door_internal") else new) + x for x in d[1:])
    t = re.sub(r"AngleRange (-?)1[01]0\b", r"AngleRange \g<1>90", t)          # ägaren 2026-12-28: alla dörrar öppnar 90 grader
    # rören i snörasskydden: spelets tak har bara fästena (tools\\smahus\\snorasskydd.py)
    ref = SNO["Snoras_Villa60_Lang" if model == "sr" else "Snoras_Villa60"]
    i = t.rstrip().rfind("\n }\n}")
    t = t[:i] + f'\n  GenericEntity : "{ref}" {{\n   ID "{gid("id:snoras:" + model)}"\n   coords 0 0 0\n  }}' + t[i:]
    bases[model] = write(P + f"Base/SO_Villa60_{model}_Sv.et", t, "EntityPrefabResourceClass")


def uid(key: str) -> str:
    return "{" + gid("id:" + key) + "}"


def house(rel: str, parent: str, walls: str, mlod: str | None, key: str, ruin: str | None = None) -> str:
    pairs = [("House_Village_E_1I04_walls", walls)] + ([("House_Village_E_1I04_mlod", mlod)] if mlod else [])
    t = f'SCR_DestructibleBuildingEntity : "{parent}" {{\n ID "3A2A66C270AC77FE"\n components {{\n'
    t += '  MeshObject "{506EDA9D46FC6C06}" {\n   Materials {\n'
    for s, d in pairs:
        t += f'    MaterialAssignClass "{uid(key + s)}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{d}"\n    }}\n'
    t += "   }\n  }\n"
    if ruin:
        t += ('  SCR_DestructibleBuildingComponent "{5D7AD090437C9795}" {\n   m_aEffects {\n'
              f'    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_bPersistent 1\n     m_sRuinsPrefab "{ruin}"\n    }}\n   }}\n  }}\n')
    t += " }\n}\n"
    return write(rel, t, "EntityPrefabResourceClass")


out = {}
for name, (model, *_rest) in SKINS.items():
    out[name] = house(P + f"SO_Villa60_{name}.et", bases[model], *mats[name], name, ruins[name])
out["Debug"] = house(P + "SO_Villa60_Debug.et", bases["t"], mats["Debug"][0], None, "Debug")

GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
print("möblering:", FURN)
for line in FLOG:
    print("  ", line)
for k, v in out.items():
    print(k, v)
