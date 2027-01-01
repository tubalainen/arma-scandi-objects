r"""Prototyp B: material, möbelprefab och byggnadsprefab för lamellhuset.

Läser tools\blender\lamellhus.json (från tools\blender\lamellhus.py) och den .xob.meta som Workbench skrev
vid importen. Emat-filerna får exakt de GUID:er som xob.meta redan pekar på. Fönster, dörrar och
möbler blir barn-entiteter med koordinater och vinklar (inga sockets i modellen).

    python tools\gen_prototyp_b.py
"""
from __future__ import annotations

import json
import os
import math
import re
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
GUIDS = Path(__file__).with_name("guids.json")
guids: dict[str, str] = json.loads(GUIDS.read_text()) if GUIDS.exists() else {}
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]

LAM = "Assets/Structures/Houses/Nordic/Lamellhus"
XOB = f"{LAM}/SO_Lamellhus_3van.xob"
INFO = json.loads((ROOT / "tools" / "blender" / "lamellhus.json").read_text(encoding="utf-8"))


def gid(key: str) -> str:
    if key not in guids:
        guids[key] = secrets.token_hex(8).upper()
    return guids[key]


def meta(rel: str, guid: str, cls: str) -> str:
    lines = ["MetaFileClass {", f' Name "{{{guid}}}{rel}"', " Configurations {"]
    for i, p in enumerate(PLATFORMS):
        lines += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
    return "\n".join(lines + [" }", "}", ""])



def _put(path, text: str) -> None:
    """Skriv bara om innehållet ändrats: en omskriven men lika .meta får en öppen Workbench att ladda om
    den, och den omladdningen ger 'Unknown class EntityPrefabResourceClass' (loggar 2026-12-21)."""
    try:
        if path.read_text(encoding="utf-8") == text:
            return
    except OSError:
        pass
    path.write_text(text, encoding="utf-8", newline="\n")

sys.path.append(str(Path(__file__).resolve().parent / "riktning"))
import riktning  # noqa: E402


def write(rel: str, text: str, guid: str, cls: str) -> str:
    text = riktning.prefab(rel, text)                       # framsidan mot +Z (pilen)
    import sys as _s; _s.path.append(str(Path(__file__).resolve().parent / "vaggsaker")); import ratta  # noqa: E401,E702
    text = ratta.satt(rel, text)                             # rättade lägen för tavlor
    (MOD / rel).parent.mkdir(parents=True, exist_ok=True)
    _put(MOD / rel, text)
    _put(MOD / (rel + ".meta"), meta(rel, guid, cls))
    return f"{{{guid}}}{rel}"


def num(x: float) -> str:
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f3(v) -> str:
    return " ".join(num(x) for x in v)


# ------------------------------------------------------------------ material
xmeta = (MOD / (XOB + ".meta")).read_text(encoding="utf-8")
EMAT_GUID = dict((m[1], m[0]) for m in re.findall(r'AssignedMaterial "\{([0-9A-F]{16})\}' + LAM + r'/Data/(SO_Lamell_\w+)\.emat"', xmeta))
assert len(EMAT_GUID) >= 8, EMAT_GUID

SD = "Assets/_SharedData"
TEX = {
    "plaster": ('{9C568F5695FC2681}' + SD + '/Plaster/ST_Plaster_Clean_White_01_BCR.edds',
                '{A48E34C44C8B741F}' + SD + '/Plaster/ST_Plaster_Clean_White_01_NMO.edds'),
    "concrete": ('{029A84113517FD09}' + SD + '/Concrete/ST_Concrete_Clean_01_BCR.edds',
                 '{3A423F83EC60AF97}' + SD + '/Concrete/ST_Concrete_Clean_01_NMO.edds'),
    "roof": ('{B742B8A2EC5827E7}' + SD + '/Roof/ST_Roofing_Tiles_Ceramic_01_BCR.edds',
             '{8F9A0330352F7579}' + SD + '/Roof/ST_Roofing_Tiles_Ceramic_01_NMO.edds'),
    "floor": ('{64B56A92B6E518E9}' + SD + '/Floor/ST_Floor_House_E_01_BCR.edds',
              '{5C6DD1006F924A77}' + SD + '/Floor/ST_Floor_House_E_01_NMO.edds'),
    "planks": ('{1DADF5196CDE6B12}' + SD + '/Wood/ST_WoodPlanks_Floor_01_BCR.edds',
               '{25754E8BB5A9398C}' + SD + '/Wood/ST_WoodPlanks_Floor_01_NMO.edds'),
    "granite": ('{A83CB1EA60A20F84}' + SD + '/Tiles/ST_Tiles_Granite_01_BCR.edds',
                '{90E40A78B9D55D1A}' + SD + '/Tiles/ST_Tiles_Granite_01_NMO.edds'),
    "metal": ('{6390F3AA091C74E1}' + SD + '/Metal/ST_MetalPaint_Mate_1m_BCR.edds',
              '{E33A5A9E39D9E660}' + SD + '/Metal/ST_MetalPaint_Mate_1m_NMO.edds'),
}
# UV i modellen: 1 enhet = 2 m. Tiling anger upprepningar per UV-enhet.
MATS = {
    "SO_Lamell_Facade": ("plaster", "0.86 0.64 0.34 1", 1.0),    # ockragul puts
    "SO_Lamell_Plinth": ("concrete", "0.62 0.61 0.58 1", 1.0),
    "SO_Lamell_Trim": ("plaster", "1 1 1 1", 1.0),
    "SO_Lamell_Roof": ("roof", "0.55 0.22 0.15 1", 1.0),          # rött tegel
    "SO_Lamell_IntWall": ("plaster", "0.95 0.95 0.92 1", 1.0),
    "SO_Lamell_Floor": ("planks", "0.75 0.6 0.45 1", 1.0),
    "SO_Lamell_Stair": ("granite", "0.85 0.85 0.85 1", 1.0),
    "SO_Lamell_Rail": ("metal", "0.2 0.22 0.24 1", 2.0),
    # avstånds-LOD: mörk fönsterruta (vanilla-fönstrens fjärrtextur är ca sRGB 56/54/53) och brunt dörrblad
    "SO_Lamell_Pane": ("metal", "0.035 0.04 0.05 1", 1.0),
    "SO_Lamell_DoorLod": ("planks", "0.30 0.16 0.08 1", 1.0),
}
for name, (tex, col, tile) in MATS.items():
    if name not in EMAT_GUID:
        print("material saknas i xob:en än (bygg om):", name)
        continue
    bcr, nmo = TEX[tex]
    body = (f' Color_1 {col}\n BCR_1 "{bcr}"\n NMO_1 "{nmo}"\n'
            f' UVTransform_1 MatUVTransform "{{{gid("uvt:" + name)}}}" {{\n  TilingU {tile}\n  TilingV {tile}\n }}\n'
            f' Metalness_1 0\n')
    write(f"{LAM}/Data/{name}.emat", "MatPBRMulti {\n" + body + "}\n", EMAT_GUID[name], "EMATResourceClass")

# ------------------------------------------------------------------ barn: fönster och dörrar
WIN = "{5264A6B356447D10}Prefabs/Structures/BuildingParts/Windows/Win_WoodenHouse_E/Win_woodenhouse_130x142_0_B.et"
DOOR_EXT = "{96FE174FB59A3532}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_EXT_ST_B_brown.et"
DOOR_INT = "{1623DE74CC2B83E5}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_INT_ST_B.et"


sys.path.insert(0, str(Path(__file__).parent / "radhus"))
import matt as _matt  # noqa: E402   (läser vanilla-prefabs ur paken, utan Workbench)
_LOOSE: dict[str, bool] = {}


def chain_has_hier(ref: str) -> bool:
    path, t = re.sub(r"^\{[0-9A-F]+\}", "", ref), ""
    while path:
        f = MOD / path
        x = f.read_text(encoding="utf-8-sig") if f.exists() else _matt.text(path)
        t += x + "\n"
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
        path = m and m[1]
    return re.search(r"^  Hierarchy\b", t, re.M) is not None


def loose(ref: str) -> bool:
    """Behöver barnet en egen Hierarchy för att följa med när huset rivs? (NOTES.md, Radhus): ja om ingen i
    baskedjan har en och barnet saknar fysik, är vårt eget (SO_) eller är en SCR_DestructibleEntity.
    Aldrig där baskedjan redan har en (affischer): dubbla gör att de blir kvar."""
    if ref in _LOOSE:
        return _LOOSE[ref]
    path, t, own = re.sub(r"^\{[0-9A-F]+\}", "", ref), "", "/SO_" in ref
    while path:
        f = MOD / path
        x = f.read_text(encoding="utf-8-sig") if f.exists() else _matt.text(path)
        t += x + "\n"
        m = re.match(r'[^{]*"\{\w+\}([^"]+)"', x)
        path = m and m[1]
    _LOOSE[ref] = not re.search(r"^  Hierarchy\b", t, re.M) and (
        own or not re.search(r"^  RigidBody\b", t, re.M) or re.search(r"^SCR_DestructibleEntity\b", t, re.M) is not None)
    return _LOOSE[ref]


def child(cls: str, prefab: str, key: str, pos, yaw: float, ind: str = "  ", pitch: float = 0, hier=None) -> str:
    s = f'{ind}{cls} : "{prefab}" {{\n{ind} ID "{gid("ent:" + key)}"\n'
    if hier is None:
        hier = cls != "StaticModelEntity" and loose(prefab)
    if hier:   # stabil GUID per barn (nyckeln), så filen inte ändras mellan körningar
        s += f'{ind} components {{\n{ind}  Hierarchy "{{{gid("hier:" + key)}}}" {{\n{ind}  }}\n{ind} }}\n'
    s += f"{ind} coords {f3(pos)}\n"
    if yaw % 360 or pitch:
        s += f"{ind} angles {pitch:g} {yaw:g} 0\n"
    return s + f"{ind}}}\n"


BAL = "{F38930DC06BC7778}Prefabs/Structures/BuildingParts/Doors/DoorSet_Office_E_Balcony_R_SPE.et"
_BF = Path(__file__).with_name("furniture_bounds.json")
_B = json.loads(_BF.read_text(encoding="utf-8")) if _BF.exists() else {}
kids = []
DOORS = []
for n, o in enumerate(INFO["openings"], 1):
    if o["kind"] == "door_ext" and o["wall"] == "back" and "DoorSet_Office_E_Balcony_R_SPE" in _B:
        # balkongdörr med glas (speltest 2026-12-21: ytterdörr på balkongen såg fel ut); centreras i hålet
        x0, y0, z0, x1, y1, z1 = _B["DoorSet_Office_E_Balcony_R_SPE"]
        t = math.radians(o["yaw"])
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        rx, rz = cx * math.cos(t) + cz * math.sin(t), -cx * math.sin(t) + cz * math.cos(t)
        kids.append(child("GenericEntity", BAL, f"lam:door{n}", (o["x"] - rx, o["y"] - y0, o["z"] - rz), o["yaw"], hier=not chain_has_hier(BAL)))
        continue
    if o["kind"] != "window":
        # Ytterdörrar slår utåt (speltest 2026-12-21). DoorSet öppnar mot sin lokala +Z (entrédörren med
        # yaw 0 slog inåt): entrédörren vänds mot gatan, lägenhetsdörrarna mot trapphuset (x = 0).
        if o["kind"] == "door_ext" and o["wall"] == "front":
            o = dict(o, yaw=180)
        elif o["wall"] == "sx":
            # lägenhetsdörrarna slår INÅT i lägenheten (speltest 2026-12-21: utåt stängde trappan)
            o = dict(o, yaw=90 if o["x"] > 0 else 270)
        DOORS.append(o)
    if o["kind"] == "window":
        kids.append(child("Building", WIN, f"lam:win{n}", (o["x"], o["y"] + o["h"] / 2, o["z"]), o["yaw"], hier=not chain_has_hier(WIN)))
    else:
        pref = DOOR_EXT if o["kind"] == "door_ext" else DOOR_INT
        kids.append(child("GenericEntity", pref, f"lam:door{n}", (o["x"], o["y"], o["z"]), o["yaw"], hier=not chain_has_hier(pref)))

# ------------------------------------------------------------------ möbler
# lokala gränser (x0, x1, z0, z1) uppmätta med SO_SocketProbePlugin
FURN = {
    "Armchair_01": ("{CFB893B8084ECD2B}Prefabs/Props/Furniture/Armchair_01.et", (-0.354, 0.354, -0.470, 0.397)),
    "BedDouble_01": ("{8A6DD31A4FF94E48}Prefabs/Props/Furniture/BedDouble_01.et", (-1.130, 1.128, -1.210, 1.197)),
    "Bed_01": ("{0164749D6EAA4518}Prefabs/Props/Furniture/Bed_01.et", (-0.562, 0.562, -1.150, 1.150)),
    "Fridge_01": ("{FF8BD8E8A95DB3D2}Prefabs/Props/Furniture/Fridge_01.et", (-0.017, 0.789, -0.009, 0.697)),
    "Kitchen_02": ("{E1D3E7F0A1833454}Prefabs/Props/Furniture/Kitchen_02.et", (-2.220, 0.001, -0.001, 0.744)),
    "Sofa_01": ("{9FE49438E0414334}Prefabs/Props/Furniture/Sofa_01.et", (-1.423, 1.469, -0.526, 0.520)),
    "TableCoffee_01": ("{E3382F292BA2A27D}Prefabs/Props/Furniture/TableCoffee_01.et", (-0.750, 0.750, -0.275, 0.275)),
    "TableKitchen_01": ("{2CD0BA0D32115DD2}Prefabs/Props/Furniture/TableKitchen_01.et", (-0.668, 0.668, -0.430, 0.430)),
    "Wardrobe_01": ("{FD47FF9699A52E82}Prefabs/Props/Furniture/Wardrobe_01.et", (-1.500, 0.001, 0.000, 0.764)),
}


def rot(lx: float, lz: float, yaw: float):
    t = math.radians(yaw)       # yaw = kompassriktning för lokal +Z (x öst, z nord)
    return lx * math.cos(t) + lz * math.sin(t), -lx * math.sin(t) + lz * math.cos(t)


def place(item: str, wx: float, wz: float, yaw: float, wall: bool):
    """wall=True: (wx, wz) är punkten på väggytan där möblens baksida (lokal z0) mitt ska sitta;
    annars är det mitten av möbeln. Lokal +Z pekar då in i rummet (yaw = väggens inåtriktning)."""
    x0, x1, z0, z1 = FURN[item][1]
    if wall and item in FRONT_MINUS_Z:      # framsidan är lokal -Z: baksidan (z1) mot väggen, vänd 180°
        yaw = (yaw + 180) % 360
        ax, az = (x0 + x1) / 2, z1
    else:
        ax, az = (x0 + x1) / 2, (z0 if wall else (z0 + z1) / 2)
    rx, rz = rot(ax, az, yaw)
    return wx - rx, wz - rz, yaw


# Möbler vars framsida är lokal -Z (speltest 2026-12-21: kylen stod med dörren mot väggen).
FRONT_MINUS_Z = {"Fridge_01"}


# Nya möbler: mått (x0, y0, z0, x1, y1, z1) uppmätta med SO_SocketProbePlugin, sparade i
# tools\furniture_bounds.json. Saknas ett mått hoppas möbeln över (med en rad i utskriften).
NEW = {
    "ChairOld_01": "{261F10BDC068BB35}Prefabs/Props/Furniture/ChairOld_01.et",
    "TVSet_01": "{313CC1F195E06A6E}Prefabs/Props/Furniture/TVSet_01.et",
    "Dresser_01": "{A319C11D446D88B3}Prefabs/Props/Furniture/Dresser_01.et",
    "Nightstand_02": "{D21DAFB24F46D64C}Prefabs/Props/Furniture/Nightstand_02.et",
    "Carpet_01": "{473922A1279485A9}Prefabs/Props/Furniture/Carpet_01.et",
    "PaintingBig_01_V3": "{E0A5A913B93AC7AA}Prefabs/Props/Decorations/Paintings/PaintingBig_01_V3.et",
    "PaintingBig_02_V5": "{32A8909F76A32A71}Prefabs/Props/Decorations/Paintings/PaintingBig_02_V5.et",
    "PaintingSmall_01_V2": "{451120716704276F}Prefabs/Props/Decorations/Paintings/PaintingSmall_01_V2.et",
    "PaintingSmall_02_V7": "{FB482D1D1459459A}Prefabs/Props/Decorations/Paintings/PaintingSmall_02_V7.et",
    "LampInterior_01": "{FA81E4DDBA1189AF}Prefabs/Props/Furniture/LampInterior_01.et",
    "FlowerpotPelargonia_01_red": "{0BE3BDE3910436F2}Prefabs/Props/Decorations/Flowerpots/FlowerpotPelargonia_01_red.et",
    "FlowerpotPelargonia_01_white": "{397B34254E55F7B6}Prefabs/Props/Decorations/Flowerpots/FlowerpotPelargonia_01_white.et",
    "Notebook_01_Stack": "{C2C1CEA73A4D8779}Prefabs/Props/Civilian/Notebook_01_Stack.et",
    # vanilla-föräldrar till rekvisita-sessionens omgång 2 (affischer, fotoramar, trasmattor): måtten mäts på dem
    "PosterSingle_A1": "{335D3C121AF1A613}Prefabs/Props/Commercial/Posters/PosterSingle_A1.et",
    "PosterSingle_A3": "{BA95440BAAD0BE56}Prefabs/Props/Commercial/Posters/PosterSingle_A3.et",
    "TablePhotoFrame_01_base": "{1A08789B13DFBAB5}Prefabs/Props/Civilian/TablePhotoFrame_01/TablePhotoFrame_01_base.et",
    "Carpet_03_base": "{56FB185A7697E02A}Prefabs/Props/Furniture/Carpet_03_base.et",
}
BOUNDS_FILE = Path(__file__).with_name("furniture_bounds.json")
BOUNDS = json.loads(BOUNDS_FILE.read_text(encoding="utf-8")) if BOUNDS_FILE.exists() else {}
HEIGHT = {n: (b[1], b[4]) for n, b in BOUNDS.items()}
for name, ref in NEW.items():
    if name in BOUNDS:
        x0, y0, z0, x1, y1, z1 = BOUNDS[name]
        FURN[name] = (ref, (x0, x1, z0, z1))
        HEIGHT[name] = (y0, y1)

# Rum i lägenheten på +x-sidan (speglas för -x). A = kök + vardagsrum x 1.75..7.225, B = sovrum x 7.375..11.7.
# Öppningar att hålla fria: lägenhetsdörr stambyggnadsvägg x 1.75 z -4.11..-2.69, mellandörr x 7.3
# z 0.29..1.71, balkongdörr bakvägg x 3.49..4.91, fönster fram x 3.0/5.2/9.4, bak x 2.4/9.4, gavel z 1.5.
# (möbel, x, z, yaw för +x-sidan, läge, höjd över golv)
#   läge "wall": (x, z) på väggytan, baksidan mot väggen, yaw = väggens inåtriktning
#   läge "free": (x, z) är möbelns mitt
#   höjd: "floor", ett tal (underkant över golv) eller ("center", h) = mitten på höjd h (tavlor)
LAYOUT = [
    # kök längs mellanväggen, kyl närmast fönstret
    ("Kitchen_02", 7.225, -1.4, 270, "wall", "floor"),
    ("Fridge_01", 7.225, -2.866, 270, "wall", "floor"),   # tätt intill bänken (z -2.51)
    # matplats mitt i rummet, norr om gången från entrédörren (stambyggnadsväggen z -4.11..-2.69) till köket.
    # (speltest 2026-12-21: bordet stod precis innanför entrédörren)
    ("TableKitchen_01", 4.1, -1.2, 0, "free", "floor"),
    ("ChairOld_01", 3.75, -0.3, 180, "free", "floor"),
    ("ChairOld_01", 4.45, -0.3, 180, "free", "floor"),
    ("ChairOld_01", 3.75, -2.1, 0, "free", "floor"),
    ("ChairOld_01", 4.45, -2.1, 0, "free", "floor"),
    # vardagsrum mot gården: soffa mot trapphusväggen, soffbord, fåtölj snett mot bordet, TV mitt emot
    ("Carpet_01", 3.6, 2.2, 90, "free", "floor"),
    ("Sofa_01", 1.75, 2.2, 90, "wall", "floor"),
    ("TableCoffee_01", 3.5, 2.2, 90, "free", "floor"),   # balkongdörrens slagyta z 3.28..4.7 fri
    ("Armchair_01", 4.5, 1.5, 328, "free", "floor"),
    ("Dresser_01", 7.225, 3.1, 270, "wall", "floor"),
    ("TVSet_01", 7.225, 3.1, 270, "wall", ("on", "Dresser_01")),
    ("PaintingBig_01_V3", 1.75, 2.2, 90, "wall", ("center", 1.65)),
    ("PaintingSmall_01_V2", 1.75, -1.0, 90, "wall", ("center", 1.5)),
    ("PaintingBig_01_V3", 1.75, 0.45, 90, "wall", ("center", 1.6)),     # bonad vid matplatsen
    # sovrum: dubbelsäng med huvudänden mot gaveln, nattduksbord på båda sidor, garderob, byrå
    ("BedDouble_01", 11.7, -2.5, 270, "wall", "floor"),
    ("Nightstand_02", 11.7, -4.05, 270, "wall", "floor"),
    ("Nightstand_02", 11.7, -0.95, 270, "wall", "floor"),
    ("Carpet_01", 8.9, -2.5, 0, "free", "floor"),
    ("Wardrobe_01", 7.375, 3.0, 90, "wall", "floor"),
    ("Dresser_01", 11.0, 4.7, 180, "wall", "floor"),
    ("PaintingBig_02_V5", 11.7, -2.5, 270, "wall", ("center", 1.6)),
    ("PaintingSmall_02_V7", 11.0, 4.7, 180, "wall", ("center", 1.75)),   # över byrån, inte på fönstret (x 8.75..10.05)
    # småsaker: lampor (bordslampa på sängborden eller golvlampa vid soffan, efter uppmätt höjd),
    # pelargoner på matbordet och byrån, böcker på soffbordet
    ("LampInterior_01", 11.7, -4.05, 270, "wall", ("on", "Nightstand_02")),
    ("LampInterior_01", 11.7, -0.95, 270, "wall", ("on", "Nightstand_02")),
    ("LampInterior_01", 1.75, 4.45, 90, "wall", "floorlamp"),
    # (pelargonerna är balkonglådor 1.37 m breda: inte på borden)
    ("Notebook_01_Stack", 3.5, 2.5, 20, "free", ("on", "TableCoffee_01")),
    # omgång 2 (ägaren 2026-12-21): trasmatta under matbordet, fotoramar på byrån och nattygsbordet,
    # affisch A1 i sovrummet (mittemot sängen), affisch A3 mellan fönstren i vardagsrummet
    ("Carpet_03_base", 4.1, -1.2, 90, "free", "rug"),
    ("TablePhotoFrame_01_base", 10.7, 4.7, 200, "wall", ("on", "Dresser_01")),
    ("TablePhotoFrame_01_base", 11.7, -0.95, 250, "wall", ("on", "Nightstand_02")),
    ("PosterSingle_A1", 7.375, -2.5, 90, "wall", ("center", 1.55)),
    ("PosterSingle_A3", 4.1, -4.7, 0, "wall", ("center", 1.5)),
]
# Egna tavlor och bonader (rekvisita-sessionen, Prefabs/Props/Decorations/Tavlor). De ärver vanilla-ramarna,
# så måtten är desamma. Motiv per lägenhet (index 0..5) och plats; saknas prefaben blir det vanilla.
TAVLOR_DIR = MOD / "Prefabs/Props/Decorations/Tavlor"
def tavla(name):
    m = TAVLOR_DIR / f"SO_Tavla_{name}.et.meta"
    if not m.exists():
        return None
    g = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}Prefabs/Props/Decorations/Tavlor/SO_Tavla_{name}.et" if g else None
MOTIV = {   # (vanilla-plats) -> motiv per lägenhet
    ("PaintingBig_01_V3", 2.2): ["Big_AlgarVinter", "Big_Stadshuset"] * 3,                       # över soffan
    ("PaintingBig_01_V3", 0.45): ["Big_BonadBortaBra", "Big_BonadHjarterum", "Big_BonadHallTruten",
                                  "Big_BonadHallTrutenNabb", "Big_BonadHjarterum", "Big_BonadBortaBra"],  # matplatsen
    ("PaintingSmall_01_V2", -1.0): ["Small_BonadSvenskTiger", "Small_Dalahast", "Small_Midsommardans"] * 2,
    ("PaintingBig_02_V5", -2.5): ["Big_AffischNorrland", "Big_Tuvstarr", "Big_BonadVantar"] * 2,   # inte Molnet (tom ram i spel)             # över sängen
    ("PaintingSmall_02_V7", 4.7): ["Small_AlgSkogsbryn", "Small_RottHus", "Small_BonadEgenHard",
                                   "Small_BonadMorgonstund", "Small_RottHus", "Small_AlgSkogsbryn"],  # över byrån
}
REKV_DIR = MOD / "Prefabs/Props/Decorations/Rekvisita"
def rekv(name):
    m = REKV_DIR / f"SO_{name}.et.meta"
    if not m.exists():
        return None
    g = re.search(r'Name "\{([0-9A-F]{16})\}', m.read_text(encoding="utf-8"))
    return f"{{{g.group(1)}}}Prefabs/Props/Decorations/Rekvisita/SO_{name}.et" if g else None
REKV = {   # vanilla-förälder -> egna varianter per lägenhet
    "Carpet_03_base": ["Matta_BlaVit", "Matta_RodGra"] * 3,
    "TablePhotoFrame_01_base": ["Foto_Sommarstugan", "Foto_Norrsken", "Foto_Dalarna", "Foto_Fyren", "Foto_Midsommar",
                                "Foto_Algen", "Foto_Skargarden", "Foto_Lucia", "Foto_GodJul", "Foto_Blabar",
                                "Foto_Bjorkar", "Foto_Fjall", "Foto_Eka"],          # omgång 3 (bordstavlor) 2026-12-22
    "PosterSingle_A1": ["Affisch_Midsommar", "Affisch_Norrland", "Affisch_Dansband", "Affisch_Nationaldag",
                        "Affisch_Midsommar", "Affisch_Arvikafestivalen2004"],
    "PosterSingle_A3": ["Affisch_Kraftskiva", "Affisch_Allemansratten", "Affisch_Loppis", "Affisch_Fika",
                        "Affisch_Kraftskiva", "Affisch_Loppis"],
}
TAVLOR_ANV, TAVLOR_SAKNAS = set(), set()
furn = []
PLACED = []
skipped = set()
for li, F in enumerate(INFO["levels"]):
    for s in (1, -1):
        for i, (item, x, z, yaw, mode, h) in enumerate(LAYOUT):
            if item == "PosterSingle_A1" and (li * 2 + (s > 0)) % 3:      # affisch i vart tredje sovrum (ärende 53: för många)
                continue
            if item not in FURN:
                skipped.add(item)
                continue
            if item == "LampInterior_01" and item in HEIGHT:
                tall = HEIGHT[item][1] - HEIGHT[item][0] > 1.0
                if tall != (h == "floorlamp"):
                    continue
                h = "floor" if tall else h
            wx, wz, y = s * x, z, yaw
            if s < 0:
                y = (360 - yaw) % 360
            # Kylen: dörren är lokal +X (bilder 2026-12-21: med yaw 270 pekade dörren norrut, mot diskbänken).
            # Vänd +X mot rummet (yaw = väggens inåtriktning - 90) och lägg sidan x0 mot väggen.
            if item == "Fridge_01":
                x0, x1, z0, z1 = FURN[item][1]
                y = (y - 90) % 360
                rx, rz = rot(x0, (z0 + z1) / 2, y)
                ox, oz = wx - rx, wz - rz
            else:
                ox, oz, y = place(item, wx, wz, y, mode == "wall")
                if item.startswith("Poster") and mode == "wall":       # affischen är ett plan (z 0): 5 mm från väggen
                    dx_, dz_ = rot(0, 0.005, y)
                    ox, oz = ox + dx_, oz + dz_
            oy = F
            if isinstance(h, tuple) and h[0] == "center" and item in HEIGHT:
                oy = F + h[1] - sum(HEIGHT[item]) / 2
            elif isinstance(h, tuple) and h[0] == "on" and h[1] in HEIGHT and item in HEIGHT:
                oy = F + HEIGHT[h[1]][1] - HEIGHT[item][0]
            elif item in HEIGHT:
                oy = F - HEIGHT[item][0] + (0.005 if h == "rug" else 0.0)    # matta 5 mm över golvet
            PLACED.append(((li, s), item, ox, oz, y))
            key = f"lam:furn2:{li}:{s}:{i}"
            ref = FURN[item][0]
            mv = MOTIV.get((item, z))
            if item in REKV:
                nm = REKV[item][(li * 2 + (s > 0) + i) % len(REKV[item])]
                r_ = rekv(nm)
                if r_:
                    ref = r_
                    TAVLOR_ANV.add(nm)
                else:
                    TAVLOR_SAKNAS.add(nm)
            if mv:
                name = mv[li * 2 + (s > 0)]
                r_ = tavla(name)
                if r_:
                    ref = r_
                    TAVLOR_ANV.add(name)
                else:
                    TAVLOR_SAKNAS.add(name)
            furn.append(child("GenericEntity", ref, key, (ox, oy, oz), y))
if skipped:
    print("utan mått, överhoppade:", ", ".join(sorted(skipped)))
print(f"tavlor: {len(TAVLOR_ANV)} egna motiv använda" + (f", ej importerade än (vanilla i stället): {', '.join(sorted(TAVLOR_SAKNAS))}" if TAVLOR_SAKNAS else ""))


# ------------------------------------------------------------------ framkomlighet
# Rutnät 5 cm per rum. Hinder = möblernas fotavtryck (mattor och tavlor räknas inte) + väggar.
# En person är 90 cm bred: hinder blåses upp 45 cm och vägen söks på mittlinjen.
# Mål: från varje dörr (50 cm in i rummet) till rummets mitt, fönstren, balkongdörren och köket.
# Dessutom: dörrarnas slagyta (dörrbredd x 1.0 m) och 1.0 m framför bänk/kyl helt fria.
import collections
FOOT = []    # (lägenhet-nyckel, namn, x0, x1, z0, z1)
NOT_OBST = {"Carpet_01", "Carpet_03_base", "PosterSingle_A1", "PosterSingle_A3", "TablePhotoFrame_01_base", "PaintingBig_01_V3", "PaintingBig_02_V5", "PaintingSmall_01_V2", "PaintingSmall_02_V7",
            "TVSet_01", "Notebook_01_Stack"}


def footprint(item, ox, oz, yaw):
    x0, x1, z0, z1 = FURN[item][1]
    pts = [rot(a, b, yaw) for a in (x0, x1) for b in (z0, z1)]
    xs = [ox + p[0] for p in pts]
    zs = [oz + p[1] for p in pts]
    return min(xs), max(xs), min(zs), max(zs)


def check_rooms(placed, s, label):
    """placed: [(item, ox, oz, yaw)] för en lägenhet; s = +1/-1. Returnerar rader (rum, mål, OK/FEL)."""
    rows = []
    rooms = {"A": (1.75, 7.225), "B": (7.375, 11.7)}
    G = 0.05
    for rn, (ra, rb) in rooms.items():
        xa, xb = sorted((s * ra, s * rb))
        za, zb = -4.7, 4.7
        nx, nz = int(round((xb - xa) / G)), int(round((zb - za) / G))
        occ = [[False] * nz for _ in range(nx)]
        hard = [[False] * nz for _ in range(nx)]
        obst = []
        for item, ox, oz, yaw in placed:
            if item in NOT_OBST:
                continue
            fx0, fx1, fz0, fz1 = footprint(item, ox, oz, yaw)
            if fx1 < xa or fx0 > xb:
                continue
            obst.append((item, fx0, fx1, fz0, fz1))
        R = 0.45
        for i in range(nx):
            x = xa + (i + 0.5) * G
            for k in range(nz):
                z = za + (k + 0.5) * G
                if x - xa < R or xb - x < R or z - za < R or zb - z < R:
                    occ[i][k] = True
                for _, fx0, fx1, fz0, fz1 in obst:
                    if fx0 - R < x < fx1 + R and fz0 - R < z < fz1 + R:
                        occ[i][k] = True
                    if fx0 < x < fx1 and fz0 < z < fz1:
                        hard[i][k] = True

        def cell(x, z):
            return min(nx - 1, max(0, int((x - xa) / G))), min(nz - 1, max(0, int((z - za) / G)))

        def near_free(p, rad=1.0):
            c = cell(*p)
            best = None
            r = int(rad / G)
            for i in range(max(0, c[0] - r), min(nx, c[0] + r + 1)):
                for k in range(max(0, c[1] - r), min(nz, c[1] + r + 1)):
                    if not occ[i][k]:
                        d = (i - c[0]) ** 2 + (k - c[1]) ** 2
                        if d <= r * r and (best is None or d < best[0]):
                            best = (d, (i, k))
            return best[1] if best else None

        def reach(p, q):
            a, b = near_free(p, 0.3), near_free(q)
            if a is None or b is None:
                return False
            seen = {a}
            dq = collections.deque([a])
            while dq:
                c = dq.popleft()
                if c == b:
                    return True
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (c[0] + d[0], c[1] + d[1])
                    if 0 <= n[0] < nx and 0 <= n[1] < nz and n not in seen and not occ[n[0]][n[1]]:
                        seen.add(n)
                        dq.append(n)
            return False

        def free_rect(x0, x1, z0, z1):
            return not any(fx0 < x1 and fx1 > x0 and fz0 < z1 and fz1 > z0 for _, fx0, fx1, fz0, fz1 in obst)

        doors, goals, rects = [], [], []
        if rn == "A":
            doors.append(("entrédörr", (s * 2.25, -3.4)))
            doors.append(("dörr sovrum", (s * 6.72, 1.0)))
            goals += [("mitt", (s * 4.5, 0.0)), ("fönster 1", (s * 3.0, -4.1)), ("fönster 2", (s * 5.2, -4.1)),
                      ("fönster gård", (s * 2.4, 4.1)), ("balkongdörr", (s * 4.2, 4.1)),
                      ("framför bänken", (s * 5.9, -1.4)), ("framför kylen", (s * 5.9, -2.87))]
            # Slagytor: bladet räknas som hela öppningens bredd (1.42 m) och gångjärnssidan är okänd,
            # så hela bredden x bladlängden ska vara fri. (Speltest 2026-12-21: balkongdörren slog i
            # soffbordet; kontrollen räknade då bara 1.0 m djup.)
            rects += [("entrédörrens slagyta (inåt)", sorted((s * 1.75, s * (1.75 + 1.42))) + [-4.11, -2.69]),
                      ("1.0 m framför bänk+kyl", sorted((s * 5.40, s * 6.40)) + [-3.22, -0.29]),
                      ("balkongdörrens slagyta", sorted((s * 3.49, s * 4.91)) + [4.7 - 1.42, 4.7]),
                      ("sovrumsdörrens slagyta (vardagsrumssidan)", sorted((s * (7.225 - 1.42), s * 7.225)) + [0.29, 1.71])]
        else:
            doors.append(("dörr vardagsrum", (s * 7.9, 1.0)))
            goals += [("mitt", (s * 9.5, 0.0)), ("fönster gata", (s * 9.4, -4.1)), ("fönster gård", (s * 9.4, 4.1)),
                      ("gavelfönster", (s * 11.1, 1.5)), ("sängens fotände", (s * 8.6, -2.5))]
            rects += [("dörrens slagyta (sovrumssidan)", sorted((s * 7.375, s * (7.375 + 1.42))) + [0.29, 1.71])]
        # tavlor: bara på hel vägg, minst 15 cm från varje fönster/dörr i samma vägg (samma våning)
        for item, ox, oz, yaw in placed:
            if not item.startswith(("Painting", "Poster")):
                continue
            fx0, fx1, fz0, fz1 = footprint(item, ox, oz, yaw)
            if not (xa - 0.1 <= (fx0 + fx1) / 2 <= xb + 0.1):
                continue
            hit = []
            for o in INFO["openings"]:
                if o["level"] != LEVEL_NOW:
                    continue
                if o["wall"] in ("front", "back"):
                    if abs(o["z"] - (fz0 + fz1) / 2) < 0.4 and fz1 - fz0 < 0.2 and \
                            fx0 < o["x"] + o["w"] / 2 + 0.15 and fx1 > o["x"] - o["w"] / 2 - 0.15:
                        hit.append(o["kind"])
                elif abs(o["x"] - (fx0 + fx1) / 2) < 0.4 and fx1 - fx0 < 0.2 and \
                        fz0 < o["z"] + o["w"] / 2 + 0.15 and fz1 > o["z"] - o["w"] / 2 - 0.15:
                    hit.append(o["kind"])
            rows.append((label, rn, f"tavla {item} på hel vägg" + (f" (krockar: {', '.join(hit)})" if hit else ""), not hit))
        for dn, dp in doors:
            for gn, gp in goals:
                rows.append((label, rn, f"{dn} -> {gn}", reach(dp, gp)))
        for rn2, r in rects:
            rows.append((label, rn, rn2 + " fri", free_rect(*r)))
    return rows


report = []
for li, F in enumerate(INFO["levels"]):
    for s_ in (1, -1):
        placed = [p for p in PLACED if p[0] == (li, s_)]
        LEVEL_NOW = li
        report += check_rooms([p[1:] for p in placed], s_, f"plan {li} {'öst' if s_ > 0 else 'väst'}")
# dörrarnas slagytor i trapphuset (bladet räknas som hela öppningens bredd, 1.42 m): får inte
# överlappa varandra och ska hålla sig inne i trapphuset (x -1.5..1.5) eller ute (z < -5.0)
for li in range(len(INFO["levels"])):
    rects = []
    for o in DOORS:
        if o["level"] != li or o["wall"] not in ("sx", "front"):
            continue
        if o["wall"] == "sx" and (o["yaw"] == 90) == (o["x"] > 0):
            report.append((f"plan {li} trapphus", "-", f"lägenhetsdörr x {o['x']:+.1f} slår inåt (trappan fri)", True))
            continue
        w = o["w"]
        if o["wall"] == "front":
            r = (o["x"] - w / 2, o["x"] + w / 2, o["z"] - 0.15 - w, o["z"] - 0.15) if o["yaw"] == 180 else \
                (o["x"] - w / 2, o["x"] + w / 2, o["z"] + 0.15, o["z"] + 0.15 + w)
        else:
            d = 1 if o["yaw"] == 90 else -1
            f = o["x"] + d * 0.1
            r = tuple(sorted((f, f + d * w))) + (o["z"] - w / 2, o["z"] + w / 2)
        rects.append((o, r))
    for i, (o, r) in enumerate(rects):
        inside = (-1.5 <= r[0] and r[1] <= 1.5) or r[3] <= -5.0
        out = "utåt (trapphus)" if o["wall"] == "sx" else "utåt (gatan)"
        rows_ok = inside and (r[3] <= -5.0 or o["wall"] == "sx")
        report.append((f"plan {li} trapphus", "-", f"dörr x {o['x']:+.1f} slår {out}, inom fri yta", rows_ok))
        for o2, r2 in rects[i + 1:]:
            ov = r[0] < r2[1] and r2[0] < r[1] and r[2] < r2[3] and r2[2] < r[3]
            report.append((f"plan {li} trapphus", "-", f"dörr x {o['x']:+.1f} och x {o2['x']:+.1f} slår inte i varandra", not ov))
bad = [r for r in report if not r[3]]
CHECK_OUT = Path(__file__).with_name("lamellhus_framkomlighet.txt")
CHECK_OUT.write_text("\n".join(f"{a:12} {b}  {'OK ' if ok else 'FEL'}  {c}" for a, b, c, ok in report) + "\n", encoding="utf-8")
with CHECK_OUT.open("a", encoding="utf-8") as f:
    f.write("\nFotavtryck plan 0 (x0 x1 z0 z1):\n")
    for p in PLACED:
        if p[0][0] == 0:
            f.write(f"  {p[0][1]:+d} {p[1]:22} " + " ".join(f"{v:7.2f}" for v in footprint(*p[1:])) + "\n")
print(f"framkomlighet: {len(report) - len(bad)}/{len(report)} OK")
for r in bad:
    print("  FEL", r)

# ------------------------------------------------------------------ takåtkomst
# Stege från översta vilplanet upp genom vindsbjälklaget och ut på södra takfallet, taklucka i takfallet.
RA = INFO.get("roof_access")
LADDER_CHECK = []
LADDER = "{2E247F7D33F93A1E}Prefabs/Structures/BuildingParts/Ladders/Ladder_ApartmentBuilding_5I01/Ladder_ApartmentPrefab_5I01_400_B.et"
LADDER_CLIMB = 3.5192      # LadderComponent BottomFrontPositionInfo (origo = stegens topp)
HATCH = "{04572DA0DF43AC12}Prefabs/Structures/BuildingParts/Doors/HatchDoor_Roof_01/HatchSet_Roof_01_EXT_COV_B.et"
HATCH_PITCH = float(os.environ.get("SO_HATCH_PITCH", "-1"))     # tecken verifieras med SO_SocketProbePlugin
# Med fyrens lucka (stängd i takets plan) får stegen inte sticka upp genom taket: 2.94 m-stegen
# (Ladder_ApartmentBuilding_5I01_294_B) slutar strax under takfallets undersida (speltest 2026-12-21).
if RA and RA.get("vanilla_hatch") and "Ladder_ApartmentBuilding_5I01_294_B" in BOUNDS:
    LADDER = "{6020D7B8D466821A}Prefabs/Structures/BuildingParts/Ladders/Ladder_ApartmentBuilding_5I01/Ladder_ApartmentBuilding_5I01_294_B.et"
    LKEY = "Ladder_ApartmentBuilding_5I01_294_B"
else:
    LKEY = "Ladder_ApartmentPrefab_5I01_400_B"
if RA and LKEY in BOUNDS:
    lb = BOUNDS[LKEY]
    # stegens mesh (lb[1]..lb[4] = -4.006..0.023) ska stå på golvet: förut räknades höjden från
    # klättringens nedre punkt (3.52 m) och stegen stack 0.47 m genom vilplanet (speltest 2026-12-21)
    ytop = RA["floor"] - lb[1] + 0.005
    LADDER_CHECK = [("stegens underkant på golvet", abs(ytop + lb[1] - RA["floor"]) < 0.01),
                    ("stegen inom hålet i x", RA["hole_x"][0] <= RA["ladder_x"] + lb[0] - (lb[0] + lb[3]) / 2 and
                     RA["ladder_x"] + lb[3] - (lb[0] + lb[3]) / 2 <= RA["hole_x"][1]),
                    ("stegen inom hålet i z", RA["wall_z"] - 0.001 <= RA["wall_z"] + 0.02 and
                     RA["wall_z"] + 0.02 + (lb[5] - lb[2]) <= -3.60),
                    ]
    _yr = lambda zz: RA["roof_y_at"][0] + (zz - RA["roof_y_at"][1]) / (0 - RA["roof_y_at"][1]) * (RA["roof_y_at"][2] - RA["roof_y_at"][0])
    _zl = RA["wall_z"] + 0.02 + (lb[5] - lb[2])         # stegens norra kant (högsta takpunkten den möter)
    if RA.get("vanilla_hatch"):
        LADDER_CHECK += [("stegens topp under stängda luckan (takytan i hålet)", ytop + lb[4] < _yr(RA["wall_z"]) - 0.05),
                         ("stegens topp når upp till hålet (< 0.6 m kvar)", _yr(RA["wall_z"]) - (ytop + lb[4]) < 0.6)]
    else:
        LADDER_CHECK += [("stegens topp över takytan", ytop + lb[4] > _yr(RA["wall_z"]))]
    kids.append(child("GameEntity", LADDER, "lam:ladder", (RA["ladder_x"] - (lb[0] + lb[3]) / 2, ytop, RA["wall_z"] - lb[2] + 0.02), 0, hier=not chain_has_hier(LADDER)))
# Fyrens lucka (HatchSet_Lightbeacon, 1.48 x 1.48 m, öppningsbar; ägaren 2026-12-21: hellre vanilla än egen).
# Luckan ligger i lokalt XY-plan (tunn i Z, uppmätt). Den läggs i takfallets plan över hålet: lokal +Z ska
# peka längs takets normal (0, cos 22, -sin 22), dvs pitch ~ 90 + 22 grader; tecknet kontrolleras med probe2.
LB_HATCH = "{2CF0D32718E0FDF7}Prefabs/Structures/BuildingParts/Doors/HatchSet_Lightbeacon.et"
LB_PITCH = float(os.environ.get("SO_LB_PITCH", "112"))
if RA and "HatchSet_Lightbeacon" in BOUNDS and RA.get("vanilla_hatch"):
    hb = BOUNDS["HatchSet_Lightbeacon"]
    ye, za, ridge = RA["roof_y_at"]
    hz = sum(RA["hole_z"]) / 2
    hx = sum(RA["hole_x"]) / 2
    yroof = ye + (hz - za) / (0 - za) * (ridge - ye)
    p_ = math.radians(LB_PITCH)
    # lokal punkt (cx, cy, 0) ska hamna i hålets mitt på takytan. Rotation kring x med pitch p:
    # (y, z) -> (y cos p + z sin p ... ) beror på konventionen; vi lägger origo i hålets mitt och mäter.
    cx, cy = (hb[0] + hb[3]) / 2, (hb[1] + hb[4]) / 2
    kids.append(child("GenericEntity", LB_HATCH, "lam:roofhatch_lb", (hx - cx, yroof, hz), 0, pitch=LB_PITCH, hier=not chain_has_hier(LB_HATCH)))
# HatchSet_Roof_01 är 2.1 x 1.85 m och står i lokalt XY-plan (uppmätt): för stor för hålet 1.0 x 1.4 m.
if RA and "HatchSet_Roof_01_EXT_COV_B" in BOUNDS and os.environ.get("SO_ROOF_HATCH"):
    hb = BOUNDS["HatchSet_Roof_01_EXT_COV_B"]
    ye, za, ridge = RA["roof_y_at"]
    hz = sum(RA["hole_z"]) / 2
    hx = sum(RA["hole_x"]) / 2
    yroof = ye + (hz - za) / (0 - za) * (ridge - ye)
    pitch = HATCH_PITCH * RA["pitch"]
    t = math.radians(RA["pitch"])
    cx, cz = (hb[0] + hb[3]) / 2, (hb[2] + hb[5]) / 2
    # lokal punkt (cx, 0, cz) i hålets mitt på takytan; lokal +Z uppför takfallet (norr), +Y takets normal
    pos = (hx - cx, yroof - cz * math.sin(t), hz - cz * math.cos(t))
    kids.append(child("GenericEntity", HATCH, "lam:roofhatch", pos, 0, pitch=pitch))

with CHECK_OUT.open("a", encoding="utf-8") as f_:
    for n_, ok_ in LADDER_CHECK:
        f_.write(f"takstege     -  {'OK ' if ok_ else 'FEL'}  {n_}\n")
print("takstege:", ", ".join(f"{n_} {'OK' if ok_ else 'FEL'}" for n_, ok_ in LADDER_CHECK))

FURN_REL = "Prefabs/Structures/Houses/Nordic/Furniture/SO_Lamellhus_3van_furniture_01.et"
furn_ref = write(FURN_REL,
                 'GenericEntity : "{28411B0C79460DF8}Prefabs/Structures/Core/BuildingFurniture_base.et" {\n'
                 f' ID "{gid("ent:lam:furnroot")}"\n'
                 f' components {{\n  Hierarchy "{{{gid("hier:lam:furnroot")}}}" {{\n  }}\n }}\n'   # basen saknar en
                 ' {\n' + "".join(furn) + " }\n}\n",
                 gid("res:" + FURN_REL), "EntityPrefabResourceClass")
kids.append(child("GenericEntity", furn_ref, "lam:furnchild", (0, 0, 0), 0, hier=False))

# ------------------------------------------------------------------ ruinen (2026-12-22)
# Som vanilla ApartmentBuilding_5I01: ruinprefab = StaticModelEntity : BuildingRuin_base med ruinens xob
# och vanilla-rasmassor (DebrisPile_*) som barn; huset pekar på den med SCR_TimedPrefab Prefab_Ruins_01
# (m_bPersistent 1). Ruinens xob görs av tools\blender\lamellhus.py --ruin.
RUIN_XOB = f"{LAM}/SO_Lamellhus_3van_Ruin.xob"
RUIN_REL = "Prefabs/Structures/Houses/Nordic/Dst/SO_Lamellhus_3van_Ruin.et"
RUIN_JSON = Path(__file__).parent / "blender" / "lamellhus_ruin.json"
DEBRIS = {   # GUID:er ur vanilla ApartmentBuilding_5I01_Ruin.et
    "DebrisPile_HouseVillage_01_Huge": "{2D0FEDF121395411}Prefabs/Structures/Debris/DebrisPile_HouseVillage/DebrisPile_HouseVillage_01_Huge.et",
    "DebrisPile_HouseVillage_01_Large": "{11B789B5F476A4B5}Prefabs/Structures/Debris/DebrisPile_HouseVillage/DebrisPile_HouseVillage_01_Large.et",
    "DebrisPile_Concrete_01_Debris_V4": "{5D0248A228159B01}Prefabs/Structures/Debris/DebrisPile/DebrisPile_Concrete_01_Debris_V4.et",
}
ruin_ref = None
_rmeta = MOD / (RUIN_XOB + ".meta")
if _rmeta.exists() and RUIN_JSON.exists():
    RJ = json.loads(RUIN_JSON.read_text(encoding="utf-8"))
    RXG = re.search(r'Name "\{([0-9A-F]{16})\}', _rmeta.read_text(encoding="utf-8")).group(1)
    rkids, skipped, seen = [], [], set()
    order = ["DebrisPile_HouseVillage_01_Huge", "DebrisPile_HouseVillage_01_Large", "DebrisPile_Concrete_01_Debris_V4"]
    for i, pl in enumerate(sorted(RJ["piles"], key=lambda q: q["h"])):
        name = order[0] if pl["h"] < 2.2 else order[1] if pl["h"] < 3.5 else order[2]
        if name not in _B:
            skipped.append(name)
            continue
        x0, y0, z0, x1, y1, z1 = _B[name]
        # Högen inom husets kontur där den får plats; är den större än huset (Huge 21x17 m, Large 15x16 m)
        # centreras den i den ledden och får välla ut som rasmassor gör. En hög per sort och plats.
        hx, hz = (x1 - x0) / 2, (z1 - z0) / 2
        def _fit(v, half, size):
            return max(-half + size + 0.3, min(half - size - 0.3, v)) if size + 0.3 < half else 0.0
        cx = _fit(pl["x"], RJ["L"] / 2, hx) - (x0 + x1) / 2
        cz = _fit(pl["z"], RJ["D"] / 2, hz) - (z0 + z1) / 2
        key = (name, round(cx), round(cz))
        if key in seen:
            continue
        seen.add(key)
        rkids.append(child("StaticModelEntity", DEBRIS[name], f"ruin:debris{i}", (cx, RJ["floor"] - y0, cz), (i * 67) % 360 if hx == hz else (i % 2) * 180))
    if skipped:
        print("rasmassor utan mått, överhoppade:", ", ".join(sorted(set(skipped))))
    ruin_text = (f'StaticModelEntity : "{{A7C1BCA45681EB56}}Prefabs/Structures/Core/BuildingRuin_base.et" {{\n'
                 f' ID "{gid("ent:lam:ruin")}"\n components {{\n'
                 f'  MeshObject "{{5CAE9B8B9983D35F}}" {{\n   Object "{{{RXG}}}{RUIN_XOB}"\n  }}\n }}\n'
                 f' coords 0 0 0\n {{\n' + "".join(rkids) + " }\n}\n")
    ruin_ref = write(RUIN_REL, ruin_text, gid("res:" + RUIN_REL), "EntityPrefabResourceClass")
    print("ruin:", ruin_ref, len(rkids), "rasmassor")
else:
    print("ruin: ingen ruin-xob än (", RUIN_XOB, ")")
EFFECTS = (f'    SCR_TimedPrefab Prefab_Ruins_01 {{\n     m_bPersistent 1\n     m_sRuinsPrefab "{ruin_ref}"\n    }}\n'
           if ruin_ref else "")

# ------------------------------------------------------------------ byggnaden
XOB_GUID = re.search(r'Name "\{([0-9A-F]{16})\}', xmeta).group(1)
REL = "Prefabs/Structures/Houses/Nordic/SO_Lamellhus_3van.et"
text = f'''SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{
 ID "F0DBA538AC2A0552"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{{{XOB_GUID}}}{XOB}"
   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{gid("cmp:lam:dst")}}}" : "{{809BE3CAD3BB1141}}Prefabs/Structures/Core/Destruction/DestructibleBuildingComponent_Brick_Huge.ct" {{
   m_aEffects {{
{EFFECTS}   }}
  }}
 }}
 {{
{"".join(kids)} }}
}}
'''
print(write(REL, text, gid("res:" + REL), "EntityPrefabResourceClass"))
print(furn_ref, len(kids) - 1, "fönster/dörrar,", len(furn), "möbler")
GUIDS.write_text(json.dumps(guids, indent=1, sort_keys=True), encoding="utf-8")
