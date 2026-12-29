r"""Förskolan: alla spelfiler utom .xob/.edds, som Workbench bygger. Skriver bara i .tmp\forskola\in, aldrig i mod\.

    python tools\forskola\gen.py      efter tex.py och bygg.py; kör också kontrollerna
Huset ärver spelets Barracks_USSR_01_military_base (stomme, dörrar och fönster orörda) och kläs om med egna barn."""
import json, math, re, secrets, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT.parent / "workbench-api-baseline/tools"), str(HERE), str(ROOT / "tools/butik"), str(ROOT / "tools/objektlista")]
import rdb, wb  # noqa: E402,E401
import hier  # noqa: E402
import gen_objektlista as V  # noqa: E402
import plan  # noqa: E402
from fsk_mat import MAT  # noqa: E402
MOD, T = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/forskola"
IN, F = T / "in", T / "fbx"
A, P, H = "Assets/Props/Nordic/Forskola", "Prefabs/Props/Nordic/Forskola", "Prefabs/Structures/Houses/Nordic/Forskola"
GF = HERE / "guids.json"
G = json.loads(GF.read_text())
gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
egen = lambda r: f"{{{gid(r)}}}{r}"
R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
ref = lambda p: f"{{{R[p]}}}{p}"
imod = lambda rel: re.search(r'Name "([^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig"))[1]
INFO = {}
for f in ("inne", "kap", "ute", "ute2", "alla"):
    if (F / f"{f}.json").exists():
        INFO.update(json.loads((F / f"{f}.json").read_text()))
for f in sorted(F.glob("d*.json")):
    INFO.update(json.loads(f.read_text()))
INFO = {k: v for k, v in INFO.items() if (F / f"SO_{k}.fbx").exists()}
mrel, trel = lambda n: f"{A}/Data/SO_Fsk_{n}.emat", lambda t: f"{A}/Data/SO_Fsk_{t}.edds"
SLOT = json.loads((F / "mats.json").read_text())
EP = "EntityPrefabResourceClass"
YTA = {"tra": "wood", "farg": "plastic"}


def ut(rel, text, klass):
    f = IN / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8", newline="\n")
    rows = "".join(f"  {klass} {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")))
    (IN / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n{rows} }}\n}}\n', encoding="utf-8", newline="\n")
    return egen(rel)


LJUS = {"kruka": ".60 .60 .59 1", "farg": ".60 .60 .59 1", "tyg": ".62 .62 .61 1", "grafik": ".62 .62 .61 1", "bilmatta": ".6 .6 .59 1", "bjork": ".52 .50 .47 1", "lek": ".60 .60 .59 1"}     # inget kritvitt; spelets vitaste ytor ligger på 0,24-0,33


def material():
    SD, UT_ = "Assets/_SharedData/", "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_"
    PAR = {"tra": (imod(UT_ + "LekTra_BCR.edds"), imod(UT_ + "LekTra_NMO.edds")), "sand": (imod(UT_ + "LekSand_BCR.edds"), imod(UT_ + "LekSand_NMO.edds")),
           "betong": tuple(ref(f"{SD}Concrete/ST_Concrete_Clean_01_{k}.edds") for k in ("BCR", "NMO")), "plat": tuple(ref(f"{SD}Metal/ST_MetalPaint_Mate_1m_{k}.edds") for k in ("BCR", "NMO"))}
    for n, (tx, c, ti, ro, me, yta) in MAT.items():
        c = c or (1, 1, 1)
        if n in ("slit", "slit2"):                                                             # dekal: färg + täckning, som spelets DecalInterior_01
            ut(mrel(n), f'MatPBRDecal {{\n Color .62 .62 .62 1\n AlphaTest 0.02\n BlendMode AlphaBlend\n MetalnessScale 0\n BCRMap "{egen(trel(tx + "_BCR"))}"\n OpacityMap "{egen(trel(tx + "_A"))}"\n GBufferRoughness 1\n}}\n', "EMATResourceClass")
            continue
        if n == "vaxt":                                                             # blad: spelets växtmaterial, stilla luft
            ut(mrel(n), f'MatPBRTreeCrown {{\n Color .60 .60 .59 1\n Cull none\n RoughnessScale 1\n MetalnessScale 0\n BCRMap "{egen(trel("Vaxt_BCR"))}"\n OpacityMap "{egen(trel("Vaxt_A"))}"\n NTCMap "{egen(trel("Vaxt_NTC"))}"\n WindStiffness 0\n WindLocalBranchSpeed 0\n WindLocalBranchLength 0\n GeometryAOIntensity 0\n ThicknessScale 0.5\n SSSColor .30 .38 .16 1\n SSSColorMultiply 1\n}}\n', "EMATResourceClass")
            continue
        if n == "gras":                                                             # gräsmattans strån. WindStiffness 0: allt annat drar ut stråna till meterlånga taggar när plattan lutar
            ut(mrel(n), f'MatPBRTreeCrown {{\n Color .80 .80 .76 1\n Cull none\n RoughnessScale 1\n MetalnessScale 0\n BCRMap "{egen(trel("Gras_BCR"))}"\n OpacityMap "{egen(trel("Gras_A"))}"\n NTCMap "{egen(trel("Gras_NTC"))}"\n WindStiffness 0\n WindLocalBranchSpeed 0\n WindLocalBranchLength 0\n GeometryAOIntensity 0\n ThicknessScale 0.5\n SSSColor .30 .38 .16 1\n SSSColorMultiply 1\n}}\n', "EMATResourceClass")
            continue
        if n in PAR:
            b, m = PAR[n]
        elif tx is None:
            ut(mrel(n), f'MatPBRBasic {{\n Color {c[0]:g} {c[1]:g} {c[2]:g} 1\n RoughnessScale {ro:g}\n MetalnessScale {me:g}\n}}\n', "EMATResourceClass")
            continue
        elif tx.startswith("Assets/"):
            b, m = ref(tx + "_BCR.edds"), ref(tx + "_NMO.edds")
        else:
            b, m = egen(trel(tx + "_BCR")), egen(trel(tx + "_NMO")) if (IN / A / f"Data/SO_Fsk_{tx}_NMO.tif").exists() else None
        if n in ("farg", "tyg", "grafik", "bilmatta", "bjork", "kruka", "lek"):
            ut(mrel(n), f'MatPBRBasic {{\n Color {LJUS[n]}\n' + (" Cull none\n" if n == "tyg" else "") + f' BCRMap "{b}"\n RoughnessScale 1\n MetalnessScale {1 if m else 0}\n' + (f' NMOMap "{m}"\n' if m else "") + "}\n", "EMATResourceClass")
        else:
            ut(mrel(n), f'MatPBRMulti {{\n Color_1 {" ".join(f"{x:g}" for x in c)} 1\n BCR_1 "{b}"\n NMO_1 "{m}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n' + (f" Roughness_1 {ro:g}\n" if ro != 1 else "") + f" Metalness_1 {me:g}\n}}\n", "EMATResourceClass")


# ---------------------------------------------------------------- huset: spelets material med nya färger
BV = "Assets/Structures/Military/Houses/Barracks_01/Data/Barracks_01_"
PUTS = {"Color_1": ".22 .215 .20 1", "Color_2": ".22 .215 .20 1", "Color_3": ".20 .195 .18 1", "Color_4": ".19 .185 .17 1", "DirtOpacity": ".45"}      # redan spelets ljushet: undantaget i dampa.py
TAK = {"Color_1": ".095 .097 .10 1", "Color_2": ".085 .086 .088 1", "Color_3": ".36 .34 .29 1", "Color_4": ".34 .32 .27 1", "DirtOpacity": ".4"}
VAGG = {"Color_1": ".82 .77 .66 1", "Color_2": ".76 .71 .60 1", "BCR_2": '"{9C568F5695FC2681}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_BCR.edds"', "NMO_2": '"{A48E34C44C8B741F}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_NMO.edds"', "Color_4": ".78 .73 .62 1", "Color_3": ".82 .77 .66 1", "BCR_3": '"{9C568F5695FC2681}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_BCR.edds"', "NMO_3": '"{A48E34C44C8B741F}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_NMO.edds"', "DirtOpacity": ".03", "Roughness_1": "1.5", "Roughness_2": "1.5", "Roughness_3": "1.5"}       # fläckarna ljusa: använt, inte mögligt
HUSMAT = {"EXT_Walls": ("Multi", "EXT_Walls", PUTS), "EXT_Roof": ("Multi", "EXT_Roof", TAK), "EXT_Details": ("Basic", "EXT_Details", {"Color": ".62 .59 .52 1"}), "INT_Walls": ("Multi", "INT_Walls", VAGG), "MLOD": ("Basic", "MLOD", {"Color": ".26 .12 .10 1"}),
          "EXT_Walls_Ruin": ("Multi", "EXT_Walls_Ruin", {k: v for k, v in PUTS.items() if "Color" in k}), "INT_Walls_Ruin": ("Multi", "INT_Walls_Ruin", {k: v for k, v in VAGG.items() if k in ("Color_1", "Color_2")}), "Ruin_MLOD": ("Basic", "Ruin_MLOD", {"Color": ".5 .25 .2 1"})}
HA = "Assets/Structures/Houses/Nordic/Forskola/Data"
hrel = lambda n: f"{HA}/SO_Forskola_{n}.emat"


def husmaterial():
    for n, (k, far, p) in HUSMAT.items():
        ut(hrel(n), f'MatPBR{k} : "{ref(BV + far + ".emat")}" {{\n' + "".join(f" {a} {b}\n" for a, b in p.items()) + "}\n", "EMATResourceClass")


DB = "Assets/Structures/BuildingsParts/Doors/Data/Door_Barracks_01_"
DORR = {"ut": ("brown_B", {"Color_1": ".085 .17 .215 1", "Color_2": ".08 .16 .205 1", "MudOpacity": ".10", "MudColor": ".19 .23 .24 1", "DirtOpacity": ".12"}),          # målade dörrar: nött vid handtaget, inte avflagade
        "inne": ("white_B", {"Color_1": ".50 .465 .385 1", "Color_2": ".48 .445 .37 1", "MudOpacity": ".10", "MudColor": ".40 .36 .29 1", "DirtOpacity": ".10"})}
KARM = {"ut": ("6628992655B65BD4", "58689E18FD140018", "58689E18F1BDA6F8"), "inne": ("515C8827DA812D92", "5868C2D4C32CF230", "58689E18E2DA29D4")}     # spelets egna tilldelningar skrivs över, inga dubbletter


def dorrar():
    """Husets egna dubbeldörrar med ny färg. Bara materialet ändras, dörrarnas funktion är orörd."""
    for k, (far, p) in DORR.items():
        ut(hrel("Dorr_" + k), f'MatPBRMulti : "{ref(DB + far + ".emat")}" {{\n' + "".join(f" {a} {b}\n" for a, b in p.items()) + "}\n", "EMATResourceClass")
    t = ""
    for i, k in (("64F4855215743A73", "ut"), ("64F4855215743A9C", "ut"), ("64F4855215743A5F", "inne")):
        m = lambda g: f'Materials {{ MaterialAssignClass "{{{g}}}" {{ SourceMaterial "Barracks_01_Door" AssignedMaterial "{egen(hrel("Dorr_" + k))}" }} }}'
        a, b, c = KARM[k]
        rad = f'''  GenericEntity {{
   ID "{i}"
   components {{
    MeshObject "{{61B367470698533A}}" {{
     {m(a)}
    }}
   }}
   {{
    GenericEntity {{
     ID "58689E19F6D84399"
     components {{
      MeshObject "{{309366462BDAFB24}}" {{
       {m(b)}
      }}
     }}
    }}
    GenericEntity {{
     ID "58689E19F6D843D7"
     components {{
      MeshObject "{{309366462BDAFB24}}" {{
       {m(c)}
      }}
     }}
    }}
   }}
  }}
'''
        nr = iter("abc")
        def byt(q, i=i, k=k, nr=nr):
            p = q[1]
            insida = "" if k != "ut" else f'{p} MaterialAssignClass "{{{gid(f"dorrinsida:{i}:{next(nr)}")}}}" {{\n{p}  SourceMaterial "Barracks_01_Door_INT"\n{p}  AssignedMaterial "{egen(hrel("Dorr_inne"))}"\n{p} }}\n'      # ytterdörrens insida är en egen plats i modellen
            return f"{p}Materials {{\n{p} {q[2]}\n{p}  {q[3]}\n{p}  {q[4]}\n{p} }}\n{insida}{p}}}"
        t += re.sub(r"( *)Materials \{ (MaterialAssignClass \S+ \{) (SourceMaterial \S+) (AssignedMaterial \S+) \} \}", byt, rad)
    return t


def utan_spelets_trappor():
    """Spelets egna entrétrappor ligger under marken på plan mark men syntes under vår platta i brant backe. Samma delar, utan modell."""
    return "".join(f'''  StaticModelEntity {{
   ID "{i}"
   components {{
    MeshObject "{{547A8804AA50F719}}" {{
     Object ""
    }}
   }}
  }}
''' for i in ("64F4855215743A27", "64F4855215743A2A"))


def lysror():
    """Spelets lysrörsarmatur är bara en attrapp. Vår är tänd: ett svagt varmt ljus utan skuggor, med kort räckvidd så att det inte når marken utanför."""
    ut(f"{P}/SO_Fsk_Lysror.et", f'''GenericEntity : "{ref("Prefabs/Props/Furniture/LampFluorescent/LampFluorescent_01.et")}" {{
 ID "{gid("root:Lysror")}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Materials {{
    MaterialAssignClass "{{{gid("ma:Lysror")}}}" {{
     SourceMaterial "LampFluorescent_01_cover"
     AssignedMaterial "{ref("Assets/Props/Furniture/LampFluorescent_01/Data/LampFluorescent_01_cover_lit.emat")}"
    }}
   }}
  }}
 }}
 {{
  LightEntity : "{ref("Prefabs/Structures/Core/Lamp_LightEntity_base.et")}" {{
   ID "{gid("id:Lysror:ljus")}"
   components {{
    StreetLampComponent "{{55A0954A909C9109}}" {{
     Enabled 0
    }}
    SO_LampComponent "{{{gid("lamp:Lysror")}}}" {{
     m_fDay {LV_DAG}
     m_fNight {LV}
    }}
   }}
   coords 0 -0.55 0
   Color 1 .953 .87 1
   LV {LV}
   CastShadow 1
   ClipEV -10
   Type Point
   Radius 7
   NearPlane .1
   LensFlareType Disabled
  }}
 }}
}}
''', EP)


LV_DAG = 10.4                                                                       # SO_LampComponent följer solen: samma styrka som är lagom på dagen bländar på natten
LV = 5.7                                                                             # ljusstyrkan väljs efter prov i Workbench (steget ljus)


def assigns(par, key, fast={}):
    return "   Materials {\n" + "".join(f'    MaterialAssignClass "{{{fast.get(s) or gid(key + s)}}}" {{\n     SourceMaterial "Barracks_01_{s}"\n     AssignedMaterial "{egen(hrel(d))}"\n    }}\n' for s, d in par) + "   }\n"


# ---------------------------------------------------------------- modeller
def texturer():
    U = MOD / "Assets/Props/Nordic/Utemiljo/Data"
    mall = {k: (U / f"SO_Utemiljo_LekTra_{k}.edds.meta").read_bytes().decode("utf-8") for k in ("BCR", "NMO")}
    mall["t_A"] = next(U.parents[4].glob("Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_KlotterB_A.edds.meta")).read_bytes().decode("utf-8")
    (IN / A / "Data").mkdir(parents=True, exist_ok=True)
    for f in sorted((T / "tex").glob("*.tif")):                                    # tex.py lägger dem här
        shutil.copy2(f, IN / A / "Data" / f.name)
    for f in sorted((IN / A / "Data").glob("*.tif")):
        t = f.stem[7:]
        (IN / (trel(t) + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{egen(trel(t))}"', mall["t_A" if t.endswith("_A") else "NMO" if t.endswith("_NTC") else t[-3:]], count=1).encode("utf-8"))


def modeller():
    for n, v in INFO.items():
        rel = f"{A}/SO_{n}.xob"
        shutil.copyfile(F / f"SO_{n}.fbx", IN / A / f"SO_{n}.fbx")
        inv = {s: k for k, s in SLOT.items()}
        rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{inv[s]}")}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{egen(mrel(inv[s]))}"\n    }}\n' for s in v["mats"])
        ytor = "".join(f'      "{ref(f"Common/Materials/Game/{y}.gamemat")}"\n' for y in v["yta"])
        geo = "".join(f'    GeometryParam UTM_{n}{s} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n{ytor}     }}\n     Mass 0\n     Margin 0\n    }}\n' for s, l in (("", "Building"), ("_FireGeo", "FireGeo"))) if v["col"] else ""
        t = f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {n} {{\n    }}\n   }}\n' + (f"   GeometryParams {{\n{geo}   }}\n" if geo else "") + "  }\n" + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")) + " }\n}\n"
        (IN / (rel + ".meta")).write_text(t, encoding="utf-8", newline="\n")


TITEL = {}                                                                          # prefab -> modellens namn, för mått och Game Master
UTE_ = ("Staket", "Grind", "Barnvagn", "Trehjuling", "Barncykel", "Sandleksaker", "Picknickbord", "Cykelstall", "Forrad", "Vagntak")
HUSDEL = ("Fasad", "Entre", "Altan", "Rum", "Fonster", "Trappa_Fram", "Trappa_Bak")
prel = lambda n: f"{H if n in HUSDEL + ('Forrad', 'Vagntak') else P}/SO_Fsk_{n}.et"
skrap = lambda k: " ".join(f'"{ref(x)}"' for x in k)
PLANK = f"Assets/Props/Furniture/Table_01/dst/Table_01_dst_0"


def prefabar():
    tra, metall = skrap(f"{PLANK}{i}.xob" for i in (3, 4, 5, 2, 1)), skrap(f"Assets/Props/Debris/Metal/FragmentMetal_dbr_0{i}.xob" for i in (1, 2, 3, 1))
    for n, v in sorted(INFO.items()):
        k = n[4:]
        if k in ("Grind_Blad", "Grind_Stolpar") or k.startswith("Grasmatta"):
            continue
        x = egen(f"{A}/SO_{n}.xob")
        if not v["col"]:                                                            # mattor, bilder, små leksaker: bara att se på
            ut(prel(k), f'GenericEntity {{\n ID "{gid("root:" + k)}"\n components {{\n  MeshObject "{{{gid("mo:" + k)}}}" {{\n   Object "{x}"\n   LODFactors {{\n    5 2 1.5 1 1 1\n   }}\n  }}\n  Hierarchy "{{{gid("hi:" + k)}}}" {{\n  }}\n }}\n}}\n', EP)
        elif k in HUSDEL:                                                           # följer huset, med kollision men utan egen rivning
            ut(prel(k), f'GenericEntity {{\n ID "{gid("root:" + k)}"\n components {{\n  MeshObject "{{{gid("mo:" + k)}}}" {{\n   Object "{x}"\n   LODFactors {{\n    {"160 30 6 1 1" if k == "Fasad" else "12 6 2 1 1"}\n   }}\n  }}\n  RigidBody "{{{gid("rb:" + k)}}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n  Hierarchy "{{{gid("hi:" + k)}}}" {{\n  }}\n }}\n}}\n', EP)
        else:
            m = v["yta"] == ["metal"]
            if "Fsk_vaxt" in "".join(v["mats"]):                                    # krukväxt: går sönder som spelets egna, utan plankor
                ut(prel(k), krossbar(k, x), EP)
                TITEL[prel(k)] = n
                continue
            ut(prel(k), forstorbar(k, x, 600 if v["bounds"][4] < 1.3 else 2000, metall if m else tra, m), EP)
        TITEL[prel(k)] = n
    blad = f'''GenericEntity : "{ref("Prefabs/Structures/BuildingParts/Doors/Door_Base.et")}" {{
 ID "{gid("root:Grindblad")}"
 components {{
  DoorComponent "{{221C667A9F7D4B69}}" {{
   SoundFilename "{ref("Sounds/Structures/_ShaderData/Doors/Structures_Door_Wooden_NoHandle.acp")}"
   SoundPoints {{
    SoundPointEventInfo "{{197FCD376D23C996}}" {{
     Offset 1.1 1.2 0
    }}
    SoundPointEventInfo "{{0772F6C1878324A9}}" {{
     Offset 1.1 1.2 0
     Event SOUND_OPEN_FINISH
    }}
    SoundPointEventInfo "{{CA26AEF05B22201A}}" {{
     Offset 1.1 1.2 0
     Event SOUND_CLOSE_START
    }}
    SoundPointEventInfo "{{C536FC13836B67D2}}" {{
     Offset 1.1 1.2 0
     Event SOUND_CLOSE_FINISH
    }}
    SoundPointEventInfo "{{1001E657DC25CC0D}}" {{
     Offset 0 .9 0
     Event SOUND_MOVEMENT
    }}
   }}
   AngleRange 90
  }}
  MeshObject "{{309366462BDAFB24}}" {{
   Object "{egen(f"{A}/SO_Fsk_Grind_Blad.xob")}"
  }}
  NavmeshCustomLinkComponent "{{559E7AC91AFA25BA}}" {{
   LinkType NavmeshDoorLink "{{559E7AC9151D5867}}" {{
   }}
  }}
  ActionsManagerComponent "{{F32B667C3C823800}}" {{
   ActionContexts {{
    UserActionContext "{{50888D37F529F720}}" {{
     Position PointInfo "{{50888D37F0EB77E0}}" {{
      Offset 1.12 1.38 0
     }}
    }}
   }}
  }}
 }}
 {{
 }}
}}
'''
    b = ut(f"{P}/Delar/SO_Fsk_Grindblad.et", blad, EP)
    t = forstorbar("Grind", egen(f"{A}/SO_Fsk_Grind_Stolpar.xob"), 1500, tra, False).replace("   m_bPassDamageToChildren 1\n", "   m_bPassDamageToChildren 1\n   m_bDestroyChildrenWhenDestroyed 1\n")
    ut(prel("Grind"), t.rstrip()[:-1] + f' {{\n  GenericEntity : "{b}" {{\n   ID "{gid("id:grindblad")}"\n   coords -0.598 0 0\n  }}\n }}\n}}\n', EP)
    TITEL[prel("Grind")] = "Fsk_Grind_Stolpar"


DEKALSKRIPT = lambda k: f'  SO_GroundDecalsComponent "{{{gid("gd:" + k)}}}" {{\n  }}\n'


def dekal(nyckel, emat, xyz, sk, djup, yaw=0, ind=" "):
    """Dekal som ligger på marken och bara där (TerrainOnly), och som tar bort kartans gräs (ClutterOccluder). djup räknas nedåt från xyz.
    Varje sort är en egen prefab: SO_GroundDecalsComponent skapar dem på nytt när huset flyttas, och då följer bara läge, vridning och skala med."""
    n = f"{P}/Delar/SO_Fsk_Dekal_{emat}_{djup:g}.et".replace("1.", "1_")
    ut(n, f'DecalEntity : "{ref("Prefabs/Decals/Dirt/Decal_Dirt_Patch_01.et")}" {{\n ID "{gid("root:" + n)}"\n components {{\n  Hierarchy "{{{gid("hi:" + n)}}}" {{\n  }}\n }}\n scale 1\n FarPlane {djup:g}\n TerrainOnly 1\n ClutterOccluder 1\n Mat "{egen(mrel(emat))}"\n}}\n', EP)
    t = f'DecalEntity : "{egen(n)}" {{\n ID "{gid("id:" + nyckel)}"\n coords {f3(xyz)}\n angles -90 {yaw} 0\n scale {sk}\n}}\n'
    return "".join(ind + r + "\n" for r in t.splitlines())


def barmark():
    """Nött gräs och klippt gräsmatta. Dekalerna följer marken också i slänt."""
    ut(mrel("barmark"), f'MatPBRDecal : "{ref("Assets/Decals/Dirt/Patch/Data/Decal_DirtPatch_01.emat")}" {{\n SortBias 2\n}}\n', "EMATResourceClass")
    for n, a, c in (("matta", "Matta_A", ".55 .68 .50 1"),):
        ut(mrel(n), f'MatPBRDecal {{\n Color {c}\n AlphaTest 0.02\n AlphaMul 1\n BlendMode AlphaBlend\n MetalnessScale 0\n BCRMap "{egen(trel("Matta_BCR"))}"\n OpacityMap "{egen(trel(a))}"\n NormalPower 1\n NMOMap "{egen(trel("Matta_NMO"))}"\n}}\n', "EMATResourceClass")
    ut(f"{P}/SO_Fsk_Barmark.et", f'GenericEntity {{\n ID "{gid("root:barmark")}"\n components {{\n  Hierarchy "{{{gid("hi:barmark")}}}" {{\n  }}\n{DEKALSKRIPT("barmark")} }}\n {{\n{dekal("barmark", "barmark", (0, .3, 0), 1.9, 1.5)} }}\n}}\n', EP)
    for i, n in enumerate(("Grasmatta_01", "Grasmatta_02")):
        k = "g:" + n
        ut(f"{P}/SO_Fsk_{n}.et", f'GenericEntity {{\n ID "{gid("root:" + k)}"\n components {{\n  MeshObject "{{{gid("mo:" + k)}}}" {{\n   Object "{egen(f"{A}/SO_Fsk_{n}.xob")}"\n  }}\n  Hierarchy "{{{gid("hi:" + k)}}}" {{\n  }}\n{DEKALSKRIPT(k)} }}\n {{\n{dekal(k, "matta", (0, .6, 0), 5.4, 1.7, 90 * i) + (dekal(k + ":nott", "barmark", (.5, .6, -.4), 1.7, 1.7, 40) if i else "")} }}\n}}\n', EP)

    k = "g:Grasmatta_03"                                                            # utan strån: under golv, ramper och sandlåda
    ut(f"{P}/SO_Fsk_Grasmatta_03.et", f'GenericEntity {{\n ID "{gid("root:" + k)}"\n components {{\n  Hierarchy "{{{gid("hi:" + k)}}}" {{\n  }}\n{DEKALSKRIPT(k)} }}\n {{\n{dekal(k, "matta", (0, .6, 0), 5.4, 1.7, 90)} }}\n}}\n', EP)


def kring_huset():
    """Klippt gräs 1 m utanför väggarna: annars sticker kartans gräs in genom väggen."""
    L, ut_ = 5.4, ""
    for sida in (-1, 1):
        for i in range(8):
            ut_ += dekal(f"kring:{sida}:{i}", "matta", (sida * 6.35, 3, -14.9 + i * 3.93), L, 10, 90 * (i % 4), "  ")
        for i in range(3):
            ut_ += dekal(f"kring2:{sida}:{i}", "matta", ((i - 1) * 3.6, 3, 12.65 if sida > 0 else -15.05), L, 10, 90 * (i % 4), "  ")
    for i, z in enumerate((17.3, 20.6)):                                            # rampen vid entrén och gången fram till den
        ut_ += dekal(f"kringfram:{i}", "matta", (0, 3, z), L, 10, 90 * i, "  ")
    ut_ += dekal("kringbak", "matta", (0, 3, -19.4), L, 10, 90, "  ")                # altanens trall och ramp
    for i, (x, z, sk, yaw) in enumerate(((.15, 18.9, 2.6, 10), (-.2, 20.7, 2.4, 100), (.1, 22.4, 2.2, 200), (0, -20.2, 2.4, 60))):
        ut_ += dekal(f"kringstig:{i}", "barmark", (x, 3.02, z), sk, 10, yaw, "  ")     # upptrampat där alla går
    return ut_


def forstorbar(k, xob, halsa, bitar, metall):
    zon = "HitZone_Wood_Planks"
    return f'''GenericEntity : "{ref("Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et")}" {{
 ID "{gid("root:" + k)}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object "{xob}"
  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   ResponseIndex "TinyDestructible"
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructionMultiPhaseComponent "{{5624A88D86EFE8BA}}" : "{{76DA308CC9E2AB84}}Prefabs/Props/Core/DestructionMultiPhase_Base.ct" {{
   "Additional hit zones" {{
    SCR_HitZone Default : "{ref(f"Configs/Destruction/MultiphaseDestruction/HitZone/{zon}.conf")}" {{
    }}
   }}
   m_fBaseHealth {halsa}
   m_bPassDamageToChildren 1
   m_DestroySpawnObjects {{
    SCR_DebrisSpawnable "{{{gid("deb:" + k)}}}" : "{ref("Configs/Destruction/MultiphaseDestruction/FX_Debris/FX_Debris_Wood_Planks_Small.conf")}" {{
     m_ModelPrefabs {{
      {bitar}
     }}
     m_eMaterialSoundType {"METAL_LIGHT" if metall else "WOOD_PLANK_SMALL"}
    }}
    SCR_ParticleSpawnable "{{{gid("par:" + k)}}}" {{
     m_Particle "{ref(f"Particles/Props/Dest_Prop_{'Metal' if metall else 'Wood'}_Medium.ptc")}"
    }}
   }}
   m_eMaterialSoundType {"BREAK_METAL" if metall else "BREAK_WOOD_SOLID"}
  }}
  RplComponent "{{5624A88DC2D9928D}}" {{
   Enabled 1
  }}
 }}
}}
'''


def krossbar(k, xob):
    t = re.sub(r'   "Additional hit zones" \{\n.*?\n   \}\n', "", forstorbar(k, xob, 200, "", False), flags=re.S)
    t = re.sub(r'    SCR_DebrisSpawnable .*?\n    \}\n', "", t, flags=re.S)
    return t.replace("BREAK_WOOD_SOLID", "BREAK_CERAMIC").replace(ref("Particles/Props/Dest_Prop_Wood_Medium.ptc"), ref("Particles/Props/Dest_Prop_Default_Small.ptc"))


f3 = lambda v: " ".join(f"{x:.3f}".rstrip("0").rstrip(".") if abs(x) > 5e-4 else "0" for x in v)
_los = {}


def barn(r, key, pos, yaw=0, tab="  "):
    los = True if "SO_Fsk_" in r else _los.setdefault(r, hier.loose(r))
    if "Lysror" in r:
        los = _los.setdefault("lampa", hier.loose(ref(plan.V["lampa"])))
    elif "SO_Fsk_" in r and not INFO[TITEL[r.split("}")[1]]]["col"] or "SO_Fsk_" in r and r.split("SO_Fsk_")[1][:-3] in HUSDEL:
        los = False                                                                 # har Hierarchy i sin egen prefab
    h = f'{tab} components {{\n{tab}  Hierarchy "{{{gid("hier:" + key)}}}" {{\n{tab}  }}\n{tab} }}\n' if los else ""
    return f'{tab}GenericEntity : "{r}" {{\n{tab} ID "{gid("ent:" + key)}"\n{h}{tab} coords {f3(pos)}\n' + (f"{tab} angles 0 {yaw:g} 0\n" if yaw else "") + f"{tab}}}\n"


def hus():
    antal, L = {}, ""
    for n, x, y, z, yaw in plan.INNE:
        antal[n] = antal.get(n, 0) + 1
        r = egen(f"{P}/SO_Fsk_Lysror.et") if n == "lampa" else ref(plan.V[n]) if n in plan.V else egen(prel(n))
        L += barn(r, f"inne:{n}:{antal[n]}", (x, y, z), yaw)
    inne = ut(f"{H}/Delar/SO_Forskola_01_Inredning.et", f'GenericEntity {{\n ID "{gid("root:inne")}"\n components {{\n  Hierarchy "{{{gid("hi:inne")}}}" {{\n  }}\n }}\n {{\n{L} }}\n}}\n', EP)
    ruin = ut(f"{H}/Delar/SO_Forskola_01_Ruin.et", f'StaticModelEntity : "{ref("Prefabs/Structures/Military/Houses/Barracks_01/Barracks_01_Ruin.et")}" {{\n ID "5CAE9B8BF56E4173"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n'
              + assigns([("EXT_Walls", "EXT_Walls_Ruin"), ("EXT_Details", "EXT_Details"), ("EXT_Roof", "EXT_Roof"), ("INT_Walls", "INT_Walls_Ruin"), ("Ruin_MLOD", "Ruin_MLOD")], "ruin:") + "  }\n }\n}\n", EP)
    kids = barn(egen(prel("Fasad")), "hus:fasad", (0, 0, 0)) + barn(egen(prel("Entre")), "hus:entre", (0, 0, 13.80)) + barn(egen(prel("Altan")), "hus:altan", (0, 0, -16.225), 180) + barn(egen(prel("Trappa_Fram")), "hus:trappa_fram", (0, 0, 18.0)) + barn(egen(prel("Trappa_Bak")), "hus:trappa_bak", (0, 0, -19.405), 180) + barn(egen(prel("Rum")), "hus:rum", (0, 0, 0)) + barn(egen(prel("Fonster")), "hus:fonster", (0, 0, 0))
    kids += f'  GenericEntity : "{inne}" {{\n   ID "{gid("ent:inne")}"\n   coords 0 0 0\n  }}\n' + kring_huset() + dorrar() + utan_spelets_trappor()
    t = f'''SCR_DestructibleBuildingEntity : "{ref("Prefabs/Structures/Military/Houses/Barracks_01/Barracks_USSR_01_military_base.et")}" {{
 ID "F0DBA538AC2A0552"
 components {{
{DEKALSKRIPT("hus")}
  MeshObject "{{506EDA9D46FC6C06}}" {{
{assigns([(k, k) for k in ("EXT_Walls", "EXT_Roof", "EXT_Details", "INT_Walls", "MLOD")], "hus:", {"EXT_Walls": "64F48555C6277A45", "MLOD": "64F48555C6277A3A"})}  }}
  SCR_DestructibleBuildingComponent "{{5D7E937B62062DE5}}" {{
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
'''
    ut(f"{H}/SO_Forskola_01.et", t, EP)


# ---------------------------------------------------------------- Game Master: huset och gården som en komposition där varje del får sin egen markhöjd
KOMP = {"E_SO_Forskola_01_Gard": ("Förskolan Älgkalven med gård (preschool with yard)", True), "E_SO_Forskolegard_01": ("Förskolegård med staket (preschool yard, no house)", False),
        "E_SO_Forskola_01_Backe": ("Förskolan Älgkalven, för backe (preschool, for slopes)", True), "E_SO_Forskola_01_Gard_Backe": ("Förskolan Älgkalven med gård, för backe (preschool with yard, for slopes)", True)}
HOJD = 2.7                                                                          # backe: huset höjt så att dörren uppför är i markhöjd vid 8 grader, trapporna når ner på andra sidan
EK = "PrefabsEditable/SkandinaviskaObjekt"


BANK = "PrefabsEditable/Auto/Props/Civilian/BenchStreet/StreetBench_01/E_BenchStreet_01_green.et"
LEK = (("SO_Lek_Gungor", -3.6, -1.2, 0), ("SO_Lek_Torn", 2, -2.8, 0), ("SO_Lek_Sandlada", 2.9, 3.2, 0), ("SO_Lek_Alg", -.6, 2.4, 25), ("SO_Lek_Alg", -2.1, 3, 340),
       ("SO_Lek_Skylt", -5.6, 3.6, 20), (BANK, 5.6, 3.2, 270))                     # samma lägen som i SO_Lekplats_01, men var sak för sig: då följer varje redskap marken där det står


def kompositioner(eref, bild):
    """eref(namn) -> resursen för en E_-fil, bild(namn) -> menybilden eller ''."""
    ut_ = {}
    for namn, (titel, medhus) in KOMP.items():
        rader_, n = "", 0
        G_ = ([("HUS", 0, 0, 0)] if medhus else []) + [g for g in plan.GARD if medhus or g[2] < -15]
        backe = namn.endswith("_Backe")
        if namn == "E_SO_Forskola_01_Backe":
            G_ = G_[:1]
        if backe:                                                                   # lekplatsen flyttas undan för altanens trappa
            G_ = [(g, x + .6, z - 2.5, w) if g in ("LEKPLATS", "Sandleksaker") or g == "Barmark" and z < -23 else (g, x, z, w) for g, x, z, w in G_]
        G_ = [d for g in G_ for d in ([(n_, g[1] + x, g[2] + z, w) for n_, x, z, w in LEK] if g[0] == "LEKPLATS" else [g])]
        dz = 0 if medhus else 25.5                                                 # gården ensam: origo mitt i
        for g, x, z, yaw in G_:
            e = {"HUS": "SO_Forskola_01", "BREVLADA": "SO_Brevlada_01_Gron", "VIMPEL": "SO_Flaggstang_Vimpel"}.get(g, g if g.startswith("SO_") or g == BANK else "SO_Fsk_" + g)
            e = ref(BANK) if e == BANK else eref(e)
            rader_ += f'    SCR_EditorLinkEntry "{{{gid(f"link:{namn}:{n}")}}}" {{\n     m_Prefab "{e}"\n     m_vPosition {f3((x, HOJD if backe and g == 'HUS' else 0, z + dz))}\n     m_vAngles 0 {yaw:g} 0\n     m_fScale 1\n    }}\n'
            n += 1
        b = bild(namn)
        t = f'''GenericEntity {{
 ID "{gid("root:" + namn)}"
 components {{
  SCR_EditableEntityComponent "{{{gid("ec:" + namn)}}}" : "{ref("Prefabs/Editor/Components/Compositions_SCR_EditableEntityComponent.ct")}" {{
   m_UIInfo SCR_EditableEntityUIInfo "{{5298E609432D192D}}" {{
    Name "{titel}"
{f'    m_Image "{b}"' + chr(10) if b else ""}    m_aAuthoredLabels {{
     ENTITYTYPE_COMPOSITION 401100 103
    }}
    m_aAutoLabels {{
    }}
   }}
  }}
  SCR_EditorLinkComponent "{{{gid("lc:" + namn)}}}" {{
   m_aEntries {{
{rader_}   }}
  }}
  Hierarchy "{{{gid("hi:" + namn)}}}" {{
  }}
  RplComponent "{{{gid("rpl:" + namn)}}}" : "{{B193E926C1935A4C}}Prefabs/Editor/Components/Default_RplComponent.ct" {{
  }}
 }}
}}
'''
        ut_[f"{EK}/{namn}.et"] = t
    return ut_


# ---------------------------------------------------------------- kontroller
def kontroll():
    fel = []
    egna = {k: v for k, v in G.items() if ":" not in k and "/" in k}
    for f in IN.rglob("*"):
        if f.suffix in (".et", ".emat", ".meta"):
            t = f.read_text(encoding="utf-8")
            if t.count("{") != t.count("}"):
                fel.append(f"{f.name}: klamrar")
            ids = [i for i in re.findall(r'^\s*ID "(\w+)"', t, re.M) if not i.startswith("58689E19F6D8")]      # dörrbladen: samma ID i varje karm, som i spelet
            if len(ids) != len(set(ids)):
                fel.append(f"{f.name}: dubbla ID")
            for g, p in re.findall(r'"\{([0-9A-F]{16})\}([^"]+)"', t):
                if p in R:
                    ok = R[p] == g
                elif p in egna:
                    ok = egna[p] == g and ((IN / p).exists() or p.endswith((".edds", ".xob")) and (IN / (p + ".meta")).exists())
                else:
                    ok = (MOD / (p + ".meta")).exists() and imod(p) == f"{{{g}}}{p}"
                if not ok:
                    fel.append(f"{f.name}: {{{g}}}{p}")
    if len(set(G.values())) != len(G):
        fel.append("dubbla GUID")
    print("KONTROLL", "FEL" if fel else "OK", sum(1 for _ in IN.rglob("*")), "filer", *sorted(set(fel))[:25], sep="\n  ")
    return fel


def rader():
    ut_ = []
    for rel, n in sorted(TITEL.items()):
        b = INFO[n]["bounds"]
        ut_.append(f'M|{egen(rel)}|GenericEntity|1|{" ".join(f"{x:.4f}" for x in b[:3])}|{" ".join(f"{x:.4f}" for x in b[3:])}')
    ut_.append(f'M|{egen(f"{P}/SO_Fsk_Barmark.et")}|GenericEntity|1|-0.9500 -0.0500 -0.9500|0.9500 0.0500 0.9500')
    ut_.append(f'M|{egen(f"{P}/SO_Fsk_Lysror.et")}|GenericEntity|1|-0.6600 -0.0860 -0.1050|0.6600 -0.0030 0.1050')
    for n in ("Grasmatta_01", "Grasmatta_02", "Grasmatta_03"):
        ut_.append(f'M|{egen(f"{P}/SO_Fsk_{n}.et")}|GenericEntity|1|-2.1000 -0.0200 -2.1000|2.1000 0.0600 2.1000')
    ut_.append(f'M|{egen(f"{H}/SO_Forskola_01.et")}|SCR_DestructibleBuildingEntity|1|-7.9700 -5.8800 -19.5000|7.9700 4.1600 18.0000')
    (T / "matt_rader.txt").write_text("\n".join(ut_) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for d in ("Assets", "Prefabs"):
        shutil.rmtree(IN / d, ignore_errors=True)
    texturer(), material(), husmaterial(), modeller(), prefabar(), barmark(), lysror(), hus(), rader()
    fel = kontroll()
    GF.write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8")
    (HERE / "info.json").write_text(json.dumps(INFO, indent=1, sort_keys=True), encoding="utf-8")
    sys.exit(bool(fel))
