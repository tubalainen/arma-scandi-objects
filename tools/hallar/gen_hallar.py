r"""Maskinhall i plåt och fabrik (prio 2, 2026-12-22). Bara arv och nya filer, vanilla ändras inte.

  maskinhall = Warehouse_01 (plåthall 41x19 m): egna plåtfärger, egen möblering, egen ruin
  fabrik     = FactoryHall_E_01 (tegelfabrik): egna färger, vanillans möblering + våra bilder,
               påbyggnad som egna modeller (barnentiteter), egen ruin

    python tools\hallar\gen_hallar.py --debug     material, prefabs, felsökningsfärger, lager, bildlista (slot 1)
    python tools\hallar\gen_hallar.py             färdiga prefabs, lager, bildlista

Skriver bara i tools\hallar\, mod\...\Industrial\Nordic\ och Worlds\SO_Test_GM_Layers\hallar.layer.
Tomterna väljs ur terrängmätningen (.tmp\maskin\site.json, skrivs av run_hallar.py).
"""
from __future__ import annotations

import json
import re
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inred  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
TMP = ROOT / ".tmp" / "maskin"
GUIDS = HERE / "guids.json"
guids: dict[str, str] = json.loads(GUIDS.read_text(encoding="utf-8")) if GUIDS.exists() else {}
DEBUG = "--debug" in sys.argv
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]
A = "Assets/Structures/Industrial/Nordic"
P = "Prefabs/Structures/Industrial/Nordic"
WH = "Assets/Structures/Industrial/Houses/Warehouse_01/Data/"
FA = "Assets/Structures/Industrial/Houses/FactoryHall_E_01/Data/FactoryHall_E_01_"


def gid(key: str) -> str:
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def meta(rel: str, guid: str, cls: str) -> str:
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLATFORMS):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    return "\n".join(lines + [" }", "}", ""])


def put_text(f: Path, text: str) -> None:
    """Skriver bara vid ändring och försöker igen om Workbench råkar läsa filen."""
    import time
    if f.exists() and f.read_bytes() == text.encode("utf-8"):
        return
    for n in range(20):
        try:
            f.write_bytes(text.encode("utf-8"))
            return
        except PermissionError:
            time.sleep(0.5)
    raise PermissionError(f)


def _vakt():
    """Regel i NOTES.md: skriv aldrig i mod\\ medan en annan tråd håller Workbench."""
    las = ROOT.parent / "wb" / "wb.lock"
    agare = las.read_text(encoding="utf-8", errors="replace").split("|")[0].strip() if las.exists() else ""
    if agare and agare != "nordic-maskin":
        sys.exit(f"STOPP: {agare} håller Workbench. Kör igen när låset är släppt.")


_vakt()


def write(rel: str, text: str, cls: str = "EntityPrefabResourceClass") -> str:
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parents[1] / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter
    guid = gid("res:" + rel)
    (MOD / rel).parent.mkdir(parents=True, exist_ok=True)
    put_text((MOD / rel), text)
    put_text((MOD / (rel + ".meta")), meta(rel, guid, cls))
    return f"{{{guid}}}{rel}"


def num(x: float) -> str:
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f3(v) -> str:
    return " ".join(num(x) for x in v)


def emat(rel: str, parent: str, props: dict[str, str], cls: str = "MatPBRMulti") -> str:
    body = "".join(f" {k} {v}\n" for k, v in props.items())
    return write(f"{A}/{rel}.emat", f'{cls} : "{parent}" {{\n{body}}}\n', "EMATResourceClass")


def assigns(pairs, key: str, ind: str = "   ") -> str:
    out = f"{ind}Materials {{\n"
    for src, dst in pairs:
        out += (f'{ind} MaterialAssignClass "{{{gid("ma:" + key + src)}}}" {{\n{ind}  SourceMaterial "{src}"\n'
                f'{ind}  AssignedMaterial "{dst}"\n{ind} }}\n')
    return out + f"{ind}}}\n"


DBG = {f"Color_{i}": c for i, c in ((1, "1 0 0 1"), (2, "0 1 0 1"), (3, "0 0 1 1"), (4, "1 1 0 1"))}
CLEAN = {"MudOpacity": "0.28", "DirtOpacity": "0.25"}      # bruksslitage: smutsigt men helt (ägarens önskan 2026-12-22)
COAT = '"{BB440784A103CB06}Assets/_SharedData/Metal/ST_MetalPaint_Coated_1m_BCR.edds"'

# ------------------------------------------------------------------ maskinhallen
W_BASE = "{E35EA41864A3B0ED}Prefabs/Structures/Industrial/Houses/Warehouse_01/Warehouse_01_Base.et"
W_SRC = {   # källmaterial -> förlaga (grå V2, neutralast)
    "warehouse_01_MetalWalls": "{C796D50791DCB087}" + WH + "warehouse_01_MetalWalls_Grey_V2.emat",
    "warehouse_01_metal": "{BDB0AEE3083E9B68}" + WH + "warehouse_01_metal_Grey_V2.emat",
    "warehouse_01_inner_metal": "{395CB9F1F0839857}" + WH + "warehouse_01_inner_metal_Grey.emat",
    "warehouse_01_concrete": "{055C0349645542D9}" + WH + "warehouse_01_concrete_V2.emat",
    "warehouse_01_interior": "{F54EB23211BD005C}" + WH + "warehouse_01_interior.emat",
}
W_MLOD = "{F5114D92F1B5C751}" + WH + "warehouse_01_Grey_MLod_V2.emat"
W_IMLOD = "{020AC7310AEC9A56}" + WH + "warehouse_01_int_mlod_Grey.emat"
RED, WHITE, LIGHT = "0.42 0.07 0.05 1", "0.8 0.8 0.77 1", "0.62 0.63 0.62 1"
DARK = "0.09 0.095 0.1 1"
W_COL = {   # vägg, detaljer (portar, lister), MLOD
    "Falu": (RED, WHITE, "1.5 0.36 0.28 1"),
    "Ljusgra": (LIGHT, DARK, "1.9 1.95 1.95 1"),
}
WIN_IDS = [("56E0EA16FAACCCC4", "05"), ("56E0EA16FAACCCC5", "03"), ("56E0EA16FAACCCC6", "02"), ("56E0EA16FAACCCC7", "07"),
           ("56E0EA16FAACD1B8", "06"), ("56E0EA16FAACD1B9", "09"), ("56E0EA16FAACD1BB", "08"), ("56E0EA16FAACD1BE", "01")]
WIN = "{F88356BA8490D112}Prefabs/Structures/BuildingParts/Windows/Win_Warehouse_E_A/Win_Warehouse_E_A_420x142_4_B.et"
GATE = "{0BB684BD42CCD7E1}Prefabs/Structures/BuildingParts/Doors/DoorSet_Garage_E_03_EXT.et"


def socket(cls: str, ref: str, key: str, pivot: str, sub: str = "") -> str:
    return (f'  {cls} : "{ref}" {{\n   ID "{gid("ent:" + key)}"\n   components {{\n'
            f'    Hierarchy "{{{"612AE78C85563E26" if "/Doors/" in ref else gid("hier:" + key)}}}" {{\n     Enabled 1\n     PivotID "{pivot}"\n     AutoTransform 1\n    }}\n   }}\n'
            f"   coords 0 0 0\n{sub}  }}\n")


LOOSE: dict[str, bool] = {}


def child(ref: str, kid: str, pos, yaw: float = 0, cls: str = "GenericEntity", skala: float = 1) -> str:
    a = (f"   angles 0 {yaw % 360:g} 0\n" if yaw % 360 else "") + (f"   scale {skala:g}\n" if skala != 1 else "")
    if ref not in LOOSE:
        LOOSE[ref] = inred.loose(ref.split("}", 1)[1])
    h = f'   components {{\n    Hierarchy "{{{gid("hi:" + kid)}}}" {{\n    }}\n   }}\n' if LOOSE[ref] else ""
    return f'  {cls} : "{ref}" {{\n   ID "{gid("ent:" + kid)}"\n{h}   coords {f3(pos)}\n{a}  }}\n'


def dorr(range_: int, ind: str) -> str:
    return f'{ind}DoorComponent "{{221C667A9F7D4B69}}" {{\n{ind} AngleRange {range_}\n{ind}}}\n'


def over(cid: str, mesh: str, pairs, key: str, ind: str) -> str:
    return (f'{ind}GenericEntity {{\n{ind} ID "{cid}"\n{ind} components {{\n{ind}  MeshObject "{{{mesh}}}" {{\n'
            + assigns(pairs, key, ind + "   ") + f"{ind}  }}\n{ind} }}\n{ind}}}\n")


BD = "Assets/Structures/BuildingsParts/Doors/"


def gate(key: str, pivot: str, col: str, vand: bool = False) -> str:
    """Garageport med egen färg: karm + två blad (samma mönster som vanillas DoorSet_Garage_E_03_EXT_red)."""
    c = W_COL[col][1]
    p4 = {f"Color_{i}": c for i in range(1, 5)}
    e = emat(f"Maskinhall/Data/SO_Maskinhall_{col}_Port", "{00084DACA1E20AB4}" + BD + "Data/door_garage_e_02_EXT_COV_Metal_04.emat", {**p4, **CLEAN})
    i = emat(f"Maskinhall/Data/SO_Maskinhall_{col}_Port_INT", "{D99D9C0F85465684}" + BD + "Data/door_garage_e_02_EXT_COV_Metal_04_INT.emat", {**p4, **CLEAN})
    pr = [("door_garage_e_02_EXT_COV_Metal_04_handle", e), ("door_garage_e_02_EXT_COV_Metal_04_handle_INT", i)]
    leaves = "".join(over(c_, "309366462BDAFB24", pr, f"{key}:{c_}", "    ") for c_ in ("5864884E712012FA", "5864884E7120121A"))
    if vand:                                    # bladen slår annars inåt
        for c_, a in (("5864884E712012FA", 90), ("5864884E7120121A", -90)):
            leaves = leaves.replace(f'ID "{c_}"\n     components {{\n', f'ID "{c_}"\n     components {{\n' + dorr(a, "      "), 1)
    s = socket("GenericEntity", GATE, key, pivot, "   {\n" + leaves + "   }\n")
    mesh = '    MeshObject "{61B367470698533A}" {\n' + assigns(pr, key + ":karm", "     ") + "    }\n"
    return s.replace("   components {\n", "   components {\n" + mesh, 1)


def ruin(name: str, folder: str, parent: str, pairs) -> str:
    return write(f"{P}/{folder}/Dst/{name}_Ruin.et",
                 f'StaticModelEntity : "{parent}" {{\n ID "5CAE9B8BF56E4173"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n'
                 + assigns(pairs, name + "_ruin") + "  }\n }\n}\n")


def dst(cid: str, ref: str) -> str:
    return (f'  SCR_DestructibleBuildingComponent "{{{cid}}}" {{\n   m_aEffects {{\n    SCR_TimedPrefab Prefab_Ruins_01 {{\n'
            f'     m_bPersistent 1\n     m_sRuinsPrefab "{ref}"\n    }}\n   }}\n  }}\n')


VAND: dict[int, bool] = {}      # port nr -> bladen ska vändas (ur mätningen)


def maskinhall(name: str, mats, kids: str = "", extra: str = "", col: str = "") -> str:
    comps = ('  MeshObject "{506EDA9D46FC6C06}" {\n'
             '   Object "{D5D501A2DEE93E60}Assets/Structures/Industrial/Houses/Warehouse_01/Warehouse_01.xob"\n'
             + assigns(mats, "mh" + name) + "  }\n" + extra)
    body = "".join(gate(f"mh:{name}:gate{i}", f"socket_door_garage_00{i}", col, VAND.get(i - 1, False)) if col else
                   socket("GenericEntity", GATE, f"mh:{name}:gate{i}", f"socket_door_garage_00{i}") for i in (1, 2))
    body += "".join(socket("Building", WIN, f"mh:{name}:win{n}", f"socket_420x142_{n}") for _, n in WIN_IDS)
    return write(f"{P}/Maskinhall/{name}.et",
                 f'SCR_DestructibleBuildingEntity : "{W_BASE}" {{\n ID "F0DBA538AC2A0552"\n components {{\n{comps} }}\n {{\n{body}{kids} }}\n}}\n')


def w_mats(col: str):
    wall, trim, mlod = W_COL[col]
    d = f"Maskinhall/Data/SO_Maskinhall_{col}_"
    s = W_SRC
    return [
        ("warehouse_01_MetalWalls", emat(d + "Plat", s["warehouse_01_MetalWalls"], {"Color_1": wall, "Color_2": wall, "Color_3": wall, "BCR_3": COAT, "Metalness_3": "0", **CLEAN})),
        ("warehouse_01_metal", emat(d + "Detaljer", s["warehouse_01_metal"], {"Color_1": trim, "Color_2": trim, "BCR_2": COAT, "Metalness_2": "0", **CLEAN})),
        ("warehouse_01_inner_metal", emat("Maskinhall/Data/SO_Maskinhall_Invandig", s["warehouse_01_inner_metal"],
                                          {"Color_1": "0.3 0.31 0.32 1", "Color_2": "0.55 0.56 0.55 1", "MudOpacity": "0.3", "DirtOpacity": "0.3"})),
        ("warehouse_01_concrete", emat("Maskinhall/Data/SO_Maskinhall_Betong", s["warehouse_01_concrete"], CLEAN)),
        ("warehouse_01_interior", emat("Maskinhall/Data/SO_Maskinhall_Golv", s["warehouse_01_interior"], {"MudOpacity": "0.45", "DirtOpacity": "0.4"})),
        ("warehouse_01_MLod", emat(d + "MLOD", W_MLOD, {"Color": mlod}, "MatPBRBasic")),
        ("warehouse_01_int_mlod", W_IMLOD),
    ]


# ------------------------------------------------------------------ fabriken
F_PREFAB = "{B1F1B1BEB21102A7}Prefabs/Structures/Industrial/Houses/FactoryHall_E_01/FactoryHall_E_01.et"
F_SRC = {
    "Ext_01": "{A9036C1C09B301C2}" + FA + "Ext_01.emat", "Ext_02": "{E8C4114B3C867BDE}" + FA + "Ext_02.emat",
    "Ext_03": "{1CCC56D3315B13AA}" + FA + "Ext_03.emat", "Ext_04": "{4A3B17D8C92593D1}" + FA + "Ext_04.emat",
}
BRICK = ('"{63A5BA526E991FD8}Assets/_SharedData/Brick/ST_Bricks_Clean_01_BCR.edds"',
         '"{5B7D01C0B7EE4D46}Assets/_SharedData/Brick/ST_Bricks_Clean_01_NMO.edds"')
GREYM = "0.13 0.14 0.15 1"
PUTS = '"{D4D5106E34010D1A}Assets/_SharedData/Plaster/ST_Plaster_Bare_04_BCR.edds"'


def fabrik(name: str, mats, kids: str = "", extra: str = "") -> str:
    comps = '  MeshObject "{506EDA9D46FC6C06}" {\n' + assigns(mats, "fa" + name) + "  }\n" + extra
    kid = f" {{\n{kids} }}\n" if kids else ""
    return write(f"{P}/Fabrik/{name}.et",
                 f'SCR_DestructibleBuildingEntity : "{F_PREFAB}" {{\n ID "F0DBA538AC2A0552"\n components {{\n{comps} }}\n{kid}}}\n')


def f_mats():
    d = "Fabrik/Data/SO_Fabrik_"
    n = lambda s: "FactoryHall_E_01_" + s   # noqa: E731
    return [
        (n("Ext_01"), emat(d + "Ext_01", F_SRC["Ext_01"], {"BCR_2": BRICK[0], "NMO_2": BRICK[1], "Color_2": "0.617 0.617 0.617 1",
                                                          "Color_3": "0.8 0.79 0.76 1", **CLEAN})),
        (n("Ext_02"), emat(d + "Ext_02", F_SRC["Ext_02"], {"BCR_1": COAT, "Color_1": GREYM, "Color_2": GREYM, "Color_3": GREYM, **CLEAN})),
        (n("Ext_03"), emat(d + "Ext_03", F_SRC["Ext_03"], {"Color_1": GREYM, "Color_2": GREYM, "BCR_2": COAT, "Color_3": GREYM, "BCR_3": COAT, **CLEAN})),
        (n("Ext_04"), emat(d + "Ext_04", F_SRC["Ext_04"], {"Color_2": "0.8 0.79 0.76 1", "Color_3": "0.8 0.79 0.76 1", "Color_4": "0.8 0.79 0.76 1", "BCR_2": PUTS, "BCR_3": PUTS, "MudOpacity": "0.15", "DirtOpacity": "0.06"})),
        (n("Ext_mLOD"), emat(d + "MLOD", "{8259A847F9465172}" + FA + "Ext_mLOD.emat", {"Color": "1.05 1.03 1 1"}, "MatPBRBasic")),
    ]


# ------------------------------------------------------------------ påbyggnadens material (importören gör tomma .emat)
PAB = f"{A}/Fabrik/Pabyggnad"
SD = "Assets/_SharedData/"
PMAT = {
    "SO_HA_Vit": f' Color_1 0.78 0.79 0.78 1\n BCR_1 {COAT}\n NMO_1 "{{839CBC1678749998}}{SD}Metal/ST_MetalPaint_Coated_1m_NMO.edds"\n Metalness_1 0\n',
    "SO_HA_Stal": f' Color_1 0.10 0.11 0.12 1\n BCR_1 {COAT}\n NMO_1 "{{839CBC1678749998}}{SD}Metal/ST_MetalPaint_Coated_1m_NMO.edds"\n Metalness_1 0\n',
    "SO_HA_Plat": f' Color_1 0.42 0.43 0.44 1\n BCR_1 {COAT}\n NMO_1 "{{5F13F5432D84B427}}{SD}Roof/ST_Roof_01_NMO.edds"\n Metalness_1 0.1\n',
}


def pab(name: str) -> str | None:
    """Prefab för en påbyggnadsdel (statisk modell med kollision)."""
    xm = MOD / PAB / f"{name}.xob.meta"
    if not xm.exists() or not (MOD / PAB / f"{name}.xob").exists():
        return None
    g = re.search(r'Name "\{([0-9A-F]{16})\}', xm.read_text(encoding="utf-8")).group(1)
    return write(f"{P}/Fabrik/Pabyggnad/{name}.et",
                 'StaticModelEntity {\n ID "' + gid("id:" + name) + '"\n components {\n  MeshObject "{' + gid("mo:" + name) + '}" {\n'
                 f'   Object "{{{g}}}{PAB}/{name}.xob"\n  }}\n  RigidBody "{{{gid("rb:" + name)}}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n'
                 f'  Hierarchy "{{{gid("hi:" + name)}}}" {{\n  }}\n }}\n}}\n')


def pab_mats():
    for n, body in PMAT.items():
        f = MOD / PAB / "Data" / f"{n}.emat"
        if f.exists():
            put_text(f, "MatPBRMulti {\n" + body + "}\n")
    f = MOD / PAB / "Data/SO_HA_Skylt.emat"
    tm = MOD / A / "Fabrik/Data/SO_Fabrik_Skylt_BCR.edds.meta"
    if f.exists() and tm.exists():
        g = re.search(r"\{[0-9A-F]{16}\}[^\"]+", tm.read_text(encoding="utf-8")).group(0)
        put_text(f, f'MatPBRBasic {{\n RoughnessScale 0.7\n MetalnessScale 0\n BCRMap "{g}"\n}}\n')


# ------------------------------------------------------------------ svenska skyltar (skyltar.py) i stället för vanillas tjeckiska
SI = "Prefabs/Props/Signs/Industrial/SignIndustrial_"
SK30, SK10, SK02 = "SignIndustrial_01_Vertical_46BD5E84F69AAB12", "SignIndustrial_01_4002D253584655EF", "SignIndustrial_02"
SVENSKA = {**{"30x20_1_" + a: (SK30, b) for a, b in (("Electricity", "El"), ("ExitLeft", "Utgang"), ("FireHazard", "Brand"), ("Glasses", "Glasogon"), ("Gloves", "Handskar"),
                                                     ("Helmet", "Hjalm"), ("NoExtinguish", "EjVatten"), ("NoSmoking", "Rokning"), ("Headset", "Horselskydd"), ("Infirmary", "ForstaHjalpen"), ("NoEntry", "Obehoriga"))},
           "10x30_1_ExitLeft": (SK10, "UtgangLang"), "10x30_1_NoEntry": (SK10, "Tilltrade"),
           **{a: (SK02, "Text") for a in ("20x20_1_WC", "25x40_1_Alcohol", "25x40_1_Cleanliness", "30x100_1_NoParking", "30x100_1_Weight", "50x70_1_Energy", "50x70_1_NoClimbing", "50x70_1_Security")}}


def skyltbyte(vanilla: str, ind: str) -> str | None:
    """MeshObject-överskrivning som byter vanillaskyltens material mot vårt svenska."""
    import matt
    src, namn = SVENSKA[vanilla]
    tm = MOD / A / f"Skyltar/Data/SO_Skylt_{namn}_BCR.edds.meta"
    if not tm.exists():
        return None
    tex = re.search(r"\{[0-9A-F]{16}\}[^\"]+", tm.read_text(encoding="utf-8")).group(0)
    mat = write(f"{A}/Skyltar/Data/SO_Skylt_{namn}.emat", f'MatPBRBasic {{\n RoughnessScale 0.6\n MetalnessScale 0\n BCRMap "{tex}"\n}}\n', "EMATResourceClass")
    m = re.search(r'MaterialAssignClass "\{(\w+)\}"', matt.get(SI + vanilla + ".et").read_text(encoding="utf-8", errors="replace"))      # skriv över vanillas eget byte, inte ett till
    return (f'{ind}MeshObject "{{5872F0EB7FA40561}}" {{\n{ind} Materials {{\n{ind}  MaterialAssignClass "{{{m[1] if m else gid("sk:" + vanilla)}}}" {{\n'
            f'{ind}   SourceMaterial "{src}"\n{ind}   AssignedMaterial "{mat}"\n{ind}  }}\n{ind} }}\n{ind}}}\n')


def svensk_skylt(vanilla: str) -> str:
    """Egen prefab av en skylt (vanillas skylt om texturen inte är importerad än)."""
    b = skyltbyte(vanilla, "  ")
    if not b:
        return inred.MATT["SignIndustrial_" + vanilla]["ref"]
    ref = inred.MATT["SignIndustrial_" + vanilla]["ref"]
    return write(f"{P}/Skyltar/SO_Skylt_{SVENSKA[vanilla][1]}.et", f'GenericEntity : "{ref}" {{\n ID "F0DBA538AC2A0552"\n components {{\n{b} }}\n}}\n')


def fabriksskyltar() -> str:
    """Byter alla vanillaskyltar i fabrikens möbelprefabs till svenska (samma ID = överskrivning)."""
    ut, n = "", 0
    for fil, eid in zip(inred.FABRIKSMOBLER, ("57132DCB5CEA6D51", "57132DCB5DE81741")):
        s = ""
        for k in inred.vanillamobler(fil):
            b = skyltbyte(k["m"][15:], "      ") if k["m"].startswith("SignIndustrial_") and k["m"][15:] in SVENSKA else None
            if b:
                s += f'    GenericEntity {{\n     ID "{k["id"]}"\n     components {{\n{b}     }}\n    }}\n'
                n += 1
            elif k["m"].startswith("Sign"):
                KONTROLL.append(f"skylt kvar som vanilla: {k['m']}")
        if s:
            ut += f'  GenericEntity {{\n   ID "{eid}"\n   {{\n{s}   }}\n  }}\n'
    KONTROLL.append(f"svenska skyltar i fabriken: {n}")
    return ut


# ------------------------------------------------------------------ inredning maskinhall
def own(kind: str, name: str) -> str:
    m = (MOD / "Prefabs/Props/Decorations" / kind / f"SO_{name}.et.meta").read_text(encoding="utf-8")
    return re.search(r'Name "([^"]+)"', m).group(1)


def frame_of(name: str) -> str:
    t = (MOD / "Prefabs/Props/Decorations/Tavlor" / f"SO_{name}.et").read_text(encoding="utf-8")
    return re.search(r"Paintings/(Painting(?:Big|Small)_0\d)", t).group(1)


KONTROLL: list[str] = []


def inred_maskinhall(roots, rays) -> str:
    root = next(v for k, v in roots.items() if "/SO_Maskinhall_Falu.et" in k)
    x0, x1, z0, z1, fl = MH_RUM
    pts = {w: [] for w in inred.WALL_YAW}
    for (t, x, y, z, dx, dz), d in rays.items():
        if t != "mh" or d is None or not (x0 < x < x1 and z0 < z < z1):
            continue
        w = ("+" if dx + dz > 0 else "-") + ("x" if dx else "z")
        p, u = (x + dx * d, z) if dx else (z + dz * d, x)
        if abs(p - {"-x": x0, "+x": x1, "-z": z0, "+z": z1}[w]) < 1.3:
            pts[w].append((u, y - fl, p))
    op = inred.openings(root["kids"], x0, x1, z0, z1, fl)
    r = inred.Room(x0, x1, z0, z1, fl, pts, op, child)
    gates = [o for o in op if re.search("Door", o[5]) and o[3] < 0.5]
    KONTROLL.append(f"maskinhall portar {[(o[0], round(o[1], 2), round(o[2], 2)) for o in gates]} fönster {len(op) - len(gates)}")
    ut = {"-x": (-1, 0), "+x": (1, 0), "-z": (0, -1), "+z": (0, 1)}
    sv_ = inred.sving(root["kids"], lambda k: next((ut[o[0]] for o in gates if o[5] == k["m"] and abs((o[1] + o[2]) / 2 - (k["lo"][2 if o[0][1] == "x" else 0] + k["hi"][2 if o[0][1] == "x" else 0]) / 2) < .3
                                                    and abs((k["lo"][0 if o[0][1] == "x" else 2] + k["hi"][0 if o[0][1] == "x" else 2]) / 2 - r.plane(o[0], o[1], o[2])) < 1.5), None))
    for nr, _, blad, utat in sv_:
        VAND[nr] = not utat
        KONTROLL.append(f"port {nr} {blad}: {'slår ut' if utat else 'slog in, vänd'}")
    # körbana: portens bredd rakt in till andra sidan (porten) eller 6 m in
    for w, u0, u1, *_ in gates:
        r.foot.append((x0 + 2.7, x1, u0, u1, "KÖRBANA") if w[1] == "x" else (u0, u1, -2.4, z1, "KÖRBANA"))      # långsidans port svänger in i körbanan
    k = iter(range(1000))
    K = lambda n: f"mhf:{next(k)}:{n}"   # noqa: E731
    al = lambda w, n, st, sp, **a: r.along(w, n, K(n), st, sp, **a)   # noqa: E731
    on = lambda s, n, h, **a: r.on(s, n, K(n), h, **a)   # noqa: E731
    e, v = x1, x0
    # verkstaden i nordöstra hörnet, från öster mot väster
    for n in ("CabinetMetal_01_grey_V1", "CabinetMetal_01_grey_V3"):
        al("+z", n, e, -1, gap=0.0)
    smatt = lambda s, h, *ts: [on(s, n, h, dx=dx, dz=dz, turn=t) for n, dx, dz, t in ts]   # noqa: E731
    fram = lambda s, n, dx, dz, t=0: s and r.put(  # noqa: E731
        n, s[0] + inred.rot(dx, dz, s[2])[0], s[1] + inred.rot(dx, dz, s[2])[1], (s[2] + t) % 360, K(n))
    b1 = al("+z", "Workbench_02", e, -1, gap=0.3)
    smatt(b1, 1.0, ("Notebook_01_Open", 0.0, 0.1, 12), ("SodaBottle_01", 0.42, -0.15, 40), ("ScrubBrush_01", 0.35, 0.18, 65), ("PaintCan_01", -0.2, -0.15, 20))
    on(b1, "Workbench_Vice_01", 1.0, dx=0.95, dz=0.12)
    on(b1, "ToolBox_01_red", 1.0, dx=-0.7)
    b2 = al("+z", "TableWorkshop_01", e, -1, gap=0.02)
    on(b2, "ToolBox_02_lightblue", 1.004, dx=-0.3)
    on(b2, "RadioSmall_01_red", 1.004, dx=0.3)
    smatt(b2, 1.004, ("Ashtray_01_Full_clear", 0.02, 0.25, 0), ("BeerBottle_01_empty_brown", 0.52, -0.25, 0), ("Notebook_01_Stack", -0.45, -0.25, 15))
    fram(b2, "Stool_01", -0.1, 0.75, 25)
    al("+z", "BenchDrill_01_set", e, -1, gap=0.3)
    sv = al("+z", "Lathe_01", e, -1, gap=0.5)
    al("+z", "BinInterior_01_green", e, -1, gap=0.1)
    al("+z", "AirCompressor_01", e, -1, gap=0.3)
    al("+z", "GasWelder_01", e, -1, gap=0.3)
    for _ in range(2):
        s = al("+z", "Rack_03", e, -1, gap=0.4)
        # hyllplan 0.136 0.645 1.155 1.663 (vanillas placeringar i furniture_03, minus golvet)
        kistor = ("Crate_01_orange", "Crate_01_green", "Crate_01_red", "Crate_01_yellow")
        for m, (dx, h, n, t) in enumerate((
                (-1.45, 0.136, kistor[_], 4), (-0.8, 0.136, "PaintCan_01", 0), (-0.45, 0.136, "PaintCan_01", 70), (0.1, 0.136, "Bucket_02", 0),
                (0.65, 0.136, "Jerrycan_01", 85), (1.35, 0.136, kistor[_ + 2], -5), (-1.4, 0.645, "BoxWooden_01", 6), (-0.75, 0.645, "CardboardBox_01", 92),
                (0.0, 0.645, kistor[3 - _], 3), (0.6, 0.645, "PotOld_01", 30), (1.3, 0.645, "CardboardBox_03", 86), (-1.35, 1.155, "BasketWicker_01" if _ else "Suitcase_01", 0),
                (-0.6, 1.155, "PaintCan_01", 15), (-0.2, 1.155, "PaintCan_01", 200), (0.35, 1.155, "LampKerosene_01_blue", 0), (0.9, 1.155, "ToolBox_01_red", 8),
                (1.45, 1.155, "PaintCan_01", 90), (-1.2, 1.663, "CardboardBox_05", 95), (0.2, 1.663, "CardboardBox_07", 84), (1.1, 1.663, "WoodKindling_Crate_01", 5))):
            on(s, n, h + 0.002, dx=dx * (1 if _ else -1), turn=t)
    al("+z", "StepladderWooden_01", e, -1, gap=0.3)
    al("+z", "RakeManure_01", e, -1, gap=0.05)
    al("+z", "Broom_01", e, -1, gap=0.1)
    al("+z", "CableReelWooden_01", e, -1, gap=0.3)
    # potatislådor och pallar i nordvästra hörnet
    for _ in range(4):
        s = al("+z", "WoodenPalletBox_01", v, 1, gap=0.12)
        on(s, "WoodenPalletBox_01", 1.0)
    al("+z", "Pallet_01_Pile", v, 1, gap=0.2)
    al("-x", "PalletJack_01", 0.2, -1, gap=0.2)
    al("-x", "CableReelMetal_01", 1.0, 1, gap=0.2)
    # hö i sydvästra hörnet: två lager stora fyrkantsbalar
    # Balarnas mått utan löst strå: stor 0.03 till 1.12, liten 0.08 till 0.44 över origo. Lådan (put/on) räknar från stråets
    # underkant, 0.359 och 0.069 under origo. Staplingen är 1.10 och 0.36 mellan balarnas origo.
    H = 1.10 - 0.03 - 0.359
    for n in range(3):
        s = al("-z", "HayBale_01_square_big", v, 1, gap=0.05, back=0.12)
        if s and n < 2:
            r.put("HayBale_01_square_big", s[0] + 0.9, s[1], s[2], K("bale"), y=H, block=False)
    for _ in range(2):
        s = al("-z", "HayBale_01_square_small", v, 1, gap=0.1)
        on(s, "HayBale_01_square_small", 0.36 - 0.07 - 0.069)
    al("-z", "Scythe_01", v, 1, gap=0.1)
    al("-z", "Wheelbarrow_01", v, 1, gap=0.3, turn=0)
    # södra väggen från öster: säckar, kannor, dunkar, däck; båttrailern vinterförvaras i mitten
    al("-z", "FireExtinguisherBox_01", e, -1, gap=0.3)
    # fikahörna intill dörren: bord, två pallar, kaffehämtare och ett foto från sommarstugan
    fb = al("-z", "TableWorkshop_01", e, -1, gap=0.5)
    smatt(fb, 1.004, ("CarrierFood_01", -0.45, -0.1, 0), ("SodaBottle_01", 0.15, 0.1, 30), ("Ashtray_01_Full_clear", -0.1, 0.2, 0),
          ("GlassBeer_01", 0.35, 0.2, 60), ("Notebook_01_Stack", 0.45, -0.2, -20))
    # egna bordstavlor (origo vid underkanten, motiv mot lokal +Z = ut i rummet)
    for s, nm, dx, dz, t in ((fb, "Foto_Sommarstugan", 0.1, -0.25, 8), (fb, "Foto_Eka", -0.12, -0.27, -10), (b1, "Foto_Algen", 0.68, -0.2, 5)):
        if s:
            ox, oz = inred.rot(dx, dz, s[2])
            r.items.append(child(own("Rekvisita", nm), K(nm), (s[0] + ox, fl + 1.004, s[1] + oz), s[2] + t))
    fram(fb, "Stool_01", -0.35, 0.8, 10)
    fram(fb, "Stool_02", 0.4, 0.8, -30)
    al("-z", "SackUniversal_01_Pile", e, -1, gap=0.3)
    for _ in range(3):
        al("-z", "MilkCan_01", e, -1, gap=0.05)
    for _ in range(2):
        al("-z", "Jerrycan_01", e, -1, gap=0.1)
    al("-z", "SackTruck_01", e, -1, gap=0.3)
    al("-z", "TirePile_01_small", e, -1, gap=0.3)
    s = al("-z", "TireTractor_01_single", e, -1, gap=0.3)
    on(s, "TireTractor_01_single", 0.38)
    al("-z", "BoatTrailer_01", e, -1, gap=0.9, turn=90, back=0.3)
    al("-z", "LawnMower_01", e, -1, gap=0.3, back=0.1)
    al("-z", "WateringCan_01", e, -1, gap=0.1)
    al("-z", "Bucket_01", e, -1, gap=0.1)
    al("-z", "TableSaw_01", e, -1, gap=0.6, turn=90, back=0.3)
    # slitage på golvet: oljefläckar vid svarven och i körbanan, hjulspår in från portarna
    d = lambda ref, x, z, yaw: r.items.append(child(ref, K("dekal"), (x, fl + 0.02, z), yaw, "DecalEntity"))   # noqa: E731
    OLJA = "{%s}Prefabs/Decals/Fluids/Decal_OilStain_01_%s.et"
    if sv:
        d(OLJA % ("091747817467C504", "medium"), sv[0] + 0.5, sv[1] - 1.0, 40)
    d(OLJA % ("B38FBA56FA69E392", "large"), x1 - 6, 0.5, 15)
    d(OLJA % ("EE58596A0C85394E", "small"), x1 - 9.5, -0.9, 80)
    d(OLJA % ("091747817467C504", "medium"), x0 + 8, 0.3, 200)
    for x in (x1 - 5, x0 + 5):
        d("{25AB7FF81B8EDEF9}Prefabs/Decals/Dirt/Decal_Dirt_Tracks_01.et", x, 0.0, 90)
    # lampor som i vanilla
    for n, x in enumerate((-15.551, -11.145, -6.484, -1.878, 2.783, 7.315, 11.975)):
        r.items.append(child(inred.MATT["LampFluorescent_01"]["ref"], f"mhf:lampa{n}", (x, 5.64, -0.086)))
    # skyltar och bilder på hela väggytor
    steg = lambda a, b: [a + (b - a) * i / 80 for i in range(81)]   # noqa: E731
    T = lambda n: (own("Tavlor", "Tavla_" + n), frame_of("Tavla_" + n))   # noqa: E731
    for n, (ref, fr), w, us, yc in (
            ("Norrland", (own("Rekvisita", "Affisch_Norrland"), "A1"), "+x", steg(z1 - .5, z0 + .5), 1.7),
            ("Dansband", (own("Rekvisita", "Affisch_Dansband"), "A1"), "+x", steg(z0 + .5, z1 - .5), 1.7),
            ("Allemansratten", (own("Rekvisita", "Affisch_Allemansratten"), "A3"), "+z", steg(x1 - .5, x0 + .5), 1.75),
            ("Loppis", (own("Rekvisita", "Affisch_Loppis"), "A3"), "+z", steg(x1 - 3, x0 + .5), 1.75),
            ("BonadHallTruten", T("Big_BonadHallTruten"), "+z", steg(x1 - 2, x0 + .5), 1.75),
            ("Midsommar", (own("Rekvisita", "Affisch_Midsommar"), "A1"), "-x", steg(z0 + .5, z1 - .5), 1.7),
            ("AlgSkogsbryn", T("Small_AlgSkogsbryn"), "-z", steg(x1 - .5, x0 + .5), 1.75),
            ("Fika", (own("Rekvisita", "Affisch_Fika"), "A3"), "-z", steg(x1 - 1.5, x0 + .5), 1.75),
            ("Nationaldag", (own("Rekvisita", "Affisch_Nationaldag"), "A1"), "-z", steg(x1 - 3, x0 + .5), 1.75),
            ("Kraftskiva", (own("Rekvisita", "Affisch_Kraftskiva"), "A3"), "+x", steg(z1 - .5, z0 + .5), 1.7),
            ("Rokforbud", (svensk_skylt("30x20_1_NoSmoking"), "SKYLT"), "-z", steg(x0 + 5, x1 - .5), 2.0),
            ("Skyddsglasogon", (svensk_skylt("30x20_1_Glasses"), "SKYLT"), "+z", steg(x1 - 6, x0 + .5), 1.9),
            ("Klocka", (inred.MATT["ClockWall_01"]["ref"], "KLOCKA"), "+z", steg(x1 - 2.5, x0 + .5), 2.35)):
        if n in ("Dansband", "Loppis", "Midsommar", "Fika", "Nationaldag"):      # för många affischer (ärende 53)
            continue
        any(r.hang(ref, fr, w, us, h, "mhf:bild:" + n, n, flat=0.07) for h in (yc, yc + .15, yc - .15, yc + .3))      # väggarna är korrugerad plåt med reglar
    KONTROLL.extend(r.log)
    KONTROLL.extend(f"  {f[4]:26} x {f[0]:6.2f}..{f[1]:6.2f} z {f[2]:6.2f}..{f[3]:6.2f}" for f in r.foot)
    sys.path.append(str(Path(__file__).resolve().parents[1] / "feedback")); import grasskydd          # inget gräs genom golvet
    ref = write(f"{P}/Maskinhall/Furniture/SO_Maskinhall_furniture.et",
                'GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n'
                f' ID "{gid("id:mhfurn")}"\n {{\n{"".join(r.items)}{grasskydd.barn("SO_Maskinhall_Falu")} }}\n}}\n')
    return child(ref, "mh:furn", (0, 0, 0))


MH_RUM = (-20.29, 16.71, -7.2, 7.0, 0.048)      # vanillas interiörbox och möbelhöjd; ersätts av mätningen
pab_mats()
PROBED = (TMP / "probe_out.txt").exists()
ROOTS, RAYS, MULTI = inred.parse() if PROBED else ({}, {}, {})


def matt_rum():
    """Rummets väggplan = vanligaste träffplanet i mätningen från hallens mitt; golvet ur lodstrålarna."""
    from collections import Counter
    h = {"-x": Counter(), "+x": Counter(), "-z": Counter(), "+z": Counter()}
    for (t, x, y, z, dx, dz), d in RAYS.items():
        if t == "mh" and d and 0.5 < y < 2.2 and ((dx and abs(x - .1) < .01) or (dz and abs(z - .1) < .01)):
            p = x + dx * d if dx else z + dz * d
            h[("+" if dx + dz > 0 else "-") + ("x" if dx else "z")][round(p, 2)] += 1
    fl = Counter(round(y, 3) for (t, x, z), ys in MULTI.items() if t == "mh" and abs(x) < 14 and abs(z) < 5 for y in ys if abs(y) < .3)
    KONTROLL.append(f"plan {[(k, c.most_common(4)) for k, c in h.items()]} golv {fl.most_common(3)}")
    return (*(h[w].most_common(1)[0][0] for w in ("-x", "+x", "-z", "+z")), fl.most_common(1)[0][0])


if PROBED:
    MH_RUM = matt_rum()
FURN = inred_maskinhall(ROOTS, RAYS) if PROBED else ""
FA_KIDS = ""
if (HERE / "fabrik_plac.json").exists():      # [namn, x, y, z, yaw] ur mätningen
    # borttaget 2026-12-30 (ärende 53): för många affischer, och det som stängde trapphuset och två kontor. [namn, x, z]; GUID:erna följer numret i listan
    FA_BORT = [("Affisch_Dansband", 13.5, 9.172), ("Affisch_Midsommar", -5.5, 9.403), ("Affisch_Fika", 15, -6.496), ("Affisch_Loppis", 12.995, 15), ("Affisch_Kraftskiva", 12.996, 14.25),
               ("WoodenPalletBox_01", 12, 8.462), ("WoodenPalletBox_01", 11.999, 8.465), ("TableWorkshop_01", 6, 7.89), ("CarrierFood_01", 5.55, 7.79), ("SodaBottle_01", 6.15, 7.99),
               ("Ashtray_01_Full_clear", 5.9, 8.09), ("GlassBeer_01", 6.35, 8.09), ("Foto_Norrsken", 6.1, 7.64), ("Stool_02", 6.1, 8.69), ("Pallet_01", -7.5, 2.328), ("CardboardBoxStack_01", -7.492, 2.316),
               ("Pallet_01", 1.5, 10.831), ("CardboardBoxStack_01", 1.508, 10.819)]
    FA_FLYTT = {("PalletJack_01", 10.266): (-5.5, .1, 10.9)}      # skaftet stod inne i lastkajen
    for n, (nm, x, y, z, yaw, *sk) in enumerate(json.loads((HERE / "fabrik_plac.json").read_text(encoding="utf-8"))):
        if any(nm == a and abs(x - bx) < .01 and abs(z - bz) < .01 for a, bx, bz in FA_BORT):
            continue
        x, y, z = FA_FLYTT.get((nm, z), (x, y, z))
        ref = pab(nm) if nm.startswith("SO_Fabrik_") else inred.MATT[nm]["ref"] if nm in inred.MATT else own("Tavlor" if nm.startswith("Tavla_") else "Rekvisita", nm)
        if ref:
            FA_KIDS += child(ref, f"fa:kid{n}:{nm}", (x, y, z), yaw, skala=sk[0] if sk else 1)
FA_DORR = {"garage": (("57132DCB367C8C2D", "57132DCB367C8C48", "57132DCB367C8C63"), (("5D627BD4F3FA84AB", 90), ("5D627BD4F3FA854B", -90))),
           "metal": (("58C87882355526E6", "58C87882DD2714AF"), (("568AF712D1ABDA6B", 90),)),
           "village": (("57132DCB367C84E6",), (("5564931ADBF597B6", -90),))}
if (HERE / "fabrik_dorr.json").exists():      # [typ, nr] för dörrar som slår inåt
    for typ, nr in json.loads((HERE / "fabrik_dorr.json").read_text()):
        ids, blad = FA_DORR[typ]
        if nr >= len(ids):
            KONTROLL.append(f"dörr utan ID: {typ} {nr}")
            continue
        FA_KIDS += (f'  GenericEntity {{\n   ID "{ids[nr]}"\n   {{\n' + "".join(
            f'    GenericEntity {{\n     ID "{b}"\n     components {{\n{dorr(-a, "      ")}     }}\n    }}\n' for b, a in blad) + "   }\n  }\n")
import sys as _sd; _sd.path.insert(0, str(HERE.parent / "dorrar")); import utat  # noqa: E401,E402,E702
assert utat.FABRIK_TAK in FA_KIDS; FA_KIDS += utat.FABRIK_VARV          # avsatsen vid trappan, spärrade gången. Aldrig olika AngleRange på samma blad i ett hus (issue #1)
# Hissdörrarna: spelet slår på dörrkomponenten per dörrsats (nere på, uppe av), och då räknar server och klient olika: klienten kastas ut
# (RplCreationError) när fabriken sätts ut. Alla fyra bladen måste ha SAMMA läge (nere 1, uppe 0 faller också). Av, för uppe är schaktet tomt.
# Provat med tools\mpprov.
HISS = (("57132DCB367C8608", 0), ("57132DCB367C866A", 0))      # dörrsats nere vid korgen, dörrsats uppe mot tomt schakt
for sats, lage in HISS:
    FA_KIDS += f'  GenericEntity {{\n   ID "{sats}"\n   {{\n' + "".join(
        f'    GenericEntity {{\n     ID "{b}"\n     components {{\n      DoorComponent "{{221C667A9F7D4B69}}" {{\n       Enabled {lage}\n      }}\n     }}\n    }}\n'
        for b in ("568C838F54E32476", "568C838F54E3245F")) + "   }\n  }\n"
FA_KIDS += fabriksskyltar()
_m = '   ID "57132DCB5DE81741"\n   {\n'; assert FA_KIDS.count(_m) == 1      # spelets askkopp på taket flyttas till entrén i väster
FA_KIDS = FA_KIDS.replace(_m, _m + '    GenericEntity {\n     ID "55547DC596BFE49A"\n     coords -19.2 0 2.35\n     angles 0 0 0\n    }\n')
WD = "Maskinhall/Data/SO_Maskinhall_"
PREFABS: dict[str, str] = {}
for col in W_COL:
    trim = W_COL[col][1]
    rr = ruin("SO_Maskinhall_" + col, "Maskinhall", "{7F96B9CA8347BD28}Prefabs/Structures/Industrial/Houses/Warehouse_01/Dst/Warehouse_01_Ruin.et", [
        ("warehouse_01_metal", emat(WD + col + "_Ruin_Detaljer", "{8650A17B476DCCAF}" + WH + "warehouse_01_metal_Ruin.emat", {"Color_1": trim, "Color_2": trim})),
        ("warehouse_01_inner_metal", emat(WD + "Ruin_Invandig", "{02BCB669BFD0CF91}" + WH + "warehouse_01_inner_metal_Ruin.emat",
                                          {"Color_1": "0.3 0.31 0.32 1", "Color_2": "0.5 0.51 0.5 1"}))])
    PREFABS["mh_" + col] = maskinhall("SO_Maskinhall_" + col, w_mats(col), FURN, dst("5D7AD0958CE7D71F", rr), col)
fr = ruin("SO_Fabrik", "Fabrik", "{735A5F89B907F214}Prefabs/Structures/Industrial/Houses/FactoryHall_E_01/Dst/FactoryHall_E_01_Ruin.et", [
    (f"FactoryHall_E_01_{m}", d) for m, d in ((q[0][17:], q[1]) for q in f_mats()) if m in ("Ext_01", "Ext_03")])
PREFABS["fabrik"] = fabrik("SO_Fabrik", f_mats(), FA_KIDS, dst("5DA867F6F16D6C15", fr))
if DEBUG:
    PREFABS["mh_dbg"] = maskinhall("Debug/SO_Maskinhall_Debug", [(k, emat(f"Maskinhall/Data/Debug_{k}", v, DBG)) for k, v in W_SRC.items()])
    PREFABS["fabrik_dbg"] = fabrik("Debug/SO_Fabrik_Debug", [("FactoryHall_E_01_" + k, emat(f"Fabrik/Data/Debug_{k}", v, DBG)) for k, v in F_SRC.items()])

# ------------------------------------------------------------------ lager och bilder
SITES = TMP / "site.json"
if SITES.exists():
    sites = json.loads(SITES.read_text(encoding="utf-8"))
    ents, shots = [], []
    order = ["mh_Falu", "fabrik", "mh_Ljusgra"] + (["mh_dbg", "fabrik_dbg"] if DEBUG else [])
    for key, (x, z, y) in zip(order, sites):
        ents.append(f'SCR_DestructibleBuildingEntity SO_HA_{key} : "{PREFABS[key]}" {{\n coords {num(x)} {num(y) if key.startswith("fabrik") else 0} {num(z)}\n}}\n')     # fabriken följer inte marken: absolut höjd
        d = 34 if key.startswith("fabrik") else 27
        for n, sx, sz in (("sv", -1, -1), ("no", 1, 1), ("so", 1, -1), ("nv", -1, 1)):
            if key == "mh_dbg" or (key.startswith("mh_") and "--fabrik" in sys.argv):      # hallen är redan granskad utifrån
                continue
            if (key == "mh_Ljusgra" or key.endswith("_dbg")) and n in ("so", "nv"):
                continue
            shots.append(f"{key}_{n}|{x + sx * d * .75:.1f} {y + (11 if d == 34 else 6):.1f} {z + sz * d * .8:.1f}|{-sx * .68:.2f} -0.2 {-sz * .7:.2f}")
        if key == "mh_Falu":
            shots.append(f"{key}_inne1|{x - 16:.1f} {y + 2.4:.1f} {z - 1:.1f}|0.97 -0.1 0.15")
            if key == "mh_Falu":
                shots.append(f"{key}_inne2|{x + 14:.1f} {y + 2.4:.1f} {z + 5:.1f}|-0.94 -0.1 -0.3")
        if key == "fabrik" and (HERE / "fabrik_bilder.json").exists():
            for nm, a, b, c, dx, dy, dz in json.loads((HERE / "fabrik_bilder.json").read_text()):
                shots.append(f"fabrik_{nm}|{x + a:.2f} {y + b:.2f} {z + c:.2f}|{dx} {dy} {dz}")
        if key == "mh_Falu":
            for nm, a, b, c, d3 in (("verkstad", 9, 2.2, 1.5, "0.35 -0.25 0.9"), ("fika", 14.3, 2.0, -2.6, "0.05 -0.35 -0.93"), ("hylla", -1, 2.0, 2.5, "0 -0.15 1"),
                                    ("ho", -13, 2.6, -1, "-0.6 -0.25 -0.75"), ("lador", -13, 2.6, 1.5, "-0.65 -0.25 0.7"), ("golv", 11, 3.6, 0, "-0.8 -0.6 0"), ("gavel", 11, 2, 0, "1 0 0")):
                shots.append(f"mh_{nm}|{x + a:.2f} {y + b:.2f} {z + c:.2f}|{d3}")
    (MOD / "Worlds/SO_Test_GM_Layers/hallar.layer").write_text("".join(ents), encoding="utf-8", newline="\n")
    if "--fabrik" in sys.argv:      # hallen är granskad: bara det som ändrats
        shots = [q for q in shots if q.startswith("fabrik_") or q.split("|")[0] in ("mh_ho", "mh_verkstad")]
    (TMP / "shots.txt").write_text("\n".join(shots) + "\n", encoding="utf-8")
    print("lager:", len(ents), "bilder:", len(shots))
(TMP / "kontroll.txt").write_text("\n".join(KONTROLL) + "\n", encoding="utf-8")
GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
(HERE / "prefabs.json").write_text(json.dumps(PREFABS, indent=1), encoding="utf-8")
for k, v in PREFABS.items():
    print(k, v)
