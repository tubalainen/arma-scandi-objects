r"""Fontänen och Lommannen: alla spelfiler utom .xob/.edds, som Workbench bygger.

    python tools\miljo\gen_miljo.py pre     före Blender: GUID:er och mats.json
    python tools\miljo\gen_miljo.py in      efter Blender: hela filträdet i .tmp\miljo\in (rör inte modden) och kontroller
    python tools\miljo\gen_miljo.py lagg    bara i Workbench-turen: kopierar trädet till mod\
Båda ligger under Prefabs/Structures: då väljer tools\gm\gor_e.py spelets husmall, som håller dem lodräta i Game Master."""
import json, math, re, secrets, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT.parent / "workbench-api-baseline" / "tools"), str(HERE)]
import rdb, wb  # noqa: E402
from mil_mat import MAT, LYKTGLAS, VAXT, STYV, BAKAT, GOLV  # noqa: E402
import slitage  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MOD, T = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/miljo"
IN, F = T / "in", T / "fbx"
A, P = "Assets/Structures/Cultural/Nordic/Miljo", "Prefabs/Structures/Cultural/Nordic/Miljo"
GF = HERE / "guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
egen = lambda r: f"{{{gid(r)}}}{r}"
TEX = [f"Lom{n}_{k}" for n in ("Brons", "BronsSno", "Berg", "BergSno", "Skylt") for k in ("BCR", "NMO")] + ["Blom_BCR", "Blom_A", "FontRing_BCR", "Blom3_BCR", "Blom3_A", "Blom4_BCR", "Blom4_A", "Syren_BCR", "Syren_A", "LindLov_BCR", "LindLov_A", "ByVara_BCR", "ByVara_NMO", "Grav_BCR", "Grav_NMO", *(f"Nack{n}_{k}" for n in ("Brons", "Berg") for k in ("BCR", "NMO"))] + [f"{n}_{k}" for n in BAKAT for k in ("BCR", "NMO")]
TEXMAT = {"Grav": "Grav", **{n: n for n in ("NackBrons", "NackBerg")}, "LomBrons": "LomBrons", "LomBronsSno": "LomBronsSno", "LomBerg": "LomBerg", "LomBergSno": "LomBergSno", "LomSkylt": "LomSkylt", **{n: n for n in BAKAT}}
TEX += [f"{n}_{k}" for n in GOLV for k in ("BCR", "NMO")] + ["ResTorg_MCR"]
SLIT = {f"{t}_{g}": (t, g) for g in slitage.GRUPP for t in [*MAT, "Grav"]}         # samma ytor med gruppens egen väderkarta
TEX += [f"{g}_{k}" for g in slitage.GRUPP for k in ("MCR", "MASK")]
mrel = lambda n: f"{A}/Data/SO_Miljo_{n}.emat"
trel = lambda t: f"{A}/Data/SO_Miljo_{t}.edds"
ALLA = [*MAT, "FontVatten", "FontStrale", "FontFilm", *TEXMAT, *GOLV, LYKTGLAS, *(n + k for n in VAXT for k in STYV), *SLIT]
PP = "Prefabs/Props/Nordic/Miljo"                                              # soffa och pollare: följer markens lutning i Game Master
PROPS = ("Parksoffa", "Pollare", "Gardesgard", "Rabatt", "Hack_Rak", "Hack_Horn", "Langbord", "Eldstad", "Natstall", "Syrenbersa")
mapp = lambda n: PP if n.startswith(PROPS) else P
STORLEK, VARIANT = 1., {"b": 1.8, "c": 2.8}                                    # dropparnas storlek, och de som provas bredvid
SLOT = {n: f"SO_Miljo_{n}_{gid(mrel(n))}" for n in ALLA}
PTC2, PTC3 = "Particles/Nordic/SO_Fontan_Granit.ptc", "Particles/Nordic/SO_Torgfontan.ptc"
PTC, ACP = "Particles/Nordic/SO_Fontan.ptc", "Sounds/Nordic/SO_Fontan.acp"
R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
ref = lambda p: f"{{{R[p]}}}{p}"


def folj(t):
    """Ger varje barn som är en egen prefab ett Hierarchy om det saknar components. Utan det blir barnet kvar i luften när föräldern tas bort."""
    return re.sub(r'(  (?:GenericEntity|StaticModelEntity) : "[^"]+" \{\n   ID "(\w+)"\n)(?!   components)', lambda m: f'{m[1]}   components {{\n    Hierarchy "{{{gid("hi:" + m[2])}}}" {{\n    }}\n   }}\n', t)


def ut(rel, text, klass):
    f = IN / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8", newline="\n")
    rows = "".join(f"  {klass} {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")))
    (IN / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n{rows} }}\n}}\n', encoding="utf-8", newline="\n")


def material():
    for n, (stam, c, ti, ro, me) in MAT.items():
        ut(mrel(n), f'MatPBRMulti {{\n Color_1 {" ".join(f"{x:g}" for x in c)} 1\n BCR_1 "{ref(stam + "_BCR.edds")}"\n NMO_1 "{ref(stam + "_NMO.edds")}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n'
           + (f" Roughness_1 {ro:g}\n" if ro != 1 else "") + f" Metalness_1 {me:g}\n}}\n", "EMATResourceClass")
    for n in TEXMAT:
        ut(mrel(n), f'MatPBRBasic {{\n BCRMap "{egen(trel(n + "_BCR"))}"\n RoughnessScale 1\n MetalnessScale 1\n NMOMap "{egen(trel(n + "_NMO"))}"\n}}\n', "EMATResourceClass")
    for n in GOLV:                                                           # färdiga färger, provade 2026-12-30: undantagna i dampa.py, som annars räknar en textur som inte ligger i mod\ som vit
        ut(mrel(n), f'MatPBRMulti {{\n Color_1 0.227 0.2162 0.1902 1\n BCR_1 "{egen(trel(n + "_BCR"))}"\n NMO_1 "{egen(trel(n + "_NMO"))}"\n Roughness_1 1\n Metalness_1 0\n UVSrcGlobalMaps "UV set 2"\n GlobalMCRMap "{egen(trel("ResTorg_MCR"))}"\n OverlayBlackPower 1\n OverlayWhitePower 0\n}}\n', "EMATResourceClass")
    anv = {m for g in slitage.GRUPP for f in [F / f"ut_slit_{g}.json"] if f.exists() for v in json.loads(f.read_text()).values() for m in v}
    LAG = {"sten": (("Assets/Rocks/Granite/Data/Granite_Lichen_DT_01", (1.15, 1.13, 1.0), 2, 2.), ("Assets/_SharedData/Moss/ST_Moss_Green_01", (.34, .42, .27), 2, 2.)),
           "grav": (("Assets/Rocks/Granite/Data/Granite_Lichen_DT_01", (2.3, 2.25, 1.75), 3, 2.), ("Assets/_SharedData/Moss/ST_Moss_Green_01", (.42, .50, .30), 3, 2.)),
           "jarn": (("Assets/_SharedData/Metal/ST_Metal_Rust_01", (1.2, 1.08, 1.0), 3, 1.),), "tra": (("Assets/_SharedData/Wood/ST_WoodPlain_Rough_01", (.84, .80, .76), 1, 2.), ("Assets/_SharedData/Moss/ST_Moss_Green_01", (.34, .42, .27), 2, 2.))}
    for n, (t, g) in SLIT.items():
        if SLOT[n] not in anv:
            continue
        if t == "Grav":
            lager1 = f' Color_1 .50 .53 .57 1\n BCR_1 "{egen(trel("Grav_BCR"))}"\n NMO_1 "{egen(trel("Grav_NMO"))}"\n Metalness_1 1\n'
        else:
            stam, c, ti, ro, me = MAT[t]
            lager1 = f' Color_1 {" ".join(f"{x * slitage.LJUS(t):g}" for x in c)} 1\n BCR_1 "{ref(stam + "_BCR.edds")}"\n NMO_1 "{ref(stam + "_NMO.edds")}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n Roughness_1 {ro:g}\n Metalness_1 {me:g}\n'
        lager = "".join(f' Enabled_{i} 1\n Color_{i} {" ".join(f"{x * slitage.LJUS(t) * (.42 if t == "Grav" else 1):g}" for x in c)} 1\n BCR_{i} "{ref(stam + "_BCR.edds")}"\n NMO_{i} "{ref(stam + "_NMO.edds")}"\n UVTransform_{i} MatUVTransform "{{{gid(f"uvt{i}:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n MaskSharpness_{i} {sh:g}\n Metalness_{i} 0\n'
                        for i, (stam, c, ti, sh) in enumerate(LAG["grav" if t == "Grav" else "jarn" if t in slitage.JARN else "tra" if t in slitage.TRA else "sten"], 2))
        ut(mrel(n), f'MatPBRMulti {{\n{lager1} UVSrcGlobalMaps "UV set 2"\n GlobalMCRMap "{egen(trel(g + "_MCR"))}"\n OverlayBlackPower 1\n OverlayWhitePower 0\n MaskMap "{egen(trel(g + "_MASK"))}"\n{lager}}}\n', "EMATResourceClass")
    # den slitna soffan: samma slitagekarta som SoffaTra_Park, men blekt färg på ohyvlat trä i första lagret
    (ps, pc, *_), (ss, sc, _, sr, _) = MAT["SoffaTra"], MAT["SoffaTraSliten"]; t = (IN / mrel("SoffaTra_Park")).read_text(encoding="utf-8"); a, b = t.split(" UVTransform_1", 1)
    a = f' Color_1 {" ".join(f"{x * slitage.LJUS("SoffaTraSliten"):g}" for x in sc)} 1\n BCR_1 "{ref(ss + "_BCR.edds")}"\n NMO_1 "{ref(ss + "_NMO.edds")}"\n'
    ut(mrel("SoffaTraSliten"), "MatPBRMulti {\n" + a + " UVTransform_1" + b.replace(f" Roughness_1 {MAT["SoffaTra"][3]:g}\n", f" Roughness_1 {sr:g}\n"), "EMATResourceClass")
    brus = ref("Assets/_SharedData/Noises/ST_PerlinNoise_02_NMO.edds")
    for n, farg, alfa, stravt, npow, ti in (("FontVatten", ".050 .062 .050", .60, .04, .09, 1.5), ("FontStrale", ".42 .47 .50", .32, .15, .3, 3), ("FontFilm", ".060 .068 .066", .26, .05, .22, 3)):
        ut(mrel(n), f'MatPBRBasic {{\n ZWrite 0\n Sort translucent\n CastShadow 0\n SurfaceProperties "{ref("Common/Materials/Game/Core/default.gamemat")}"\n BlendMode AlphaBlend\n AlphaMul {alfa:g}\n Color {farg} 1\n RoughnessScale {stravt:g}\n MetalnessScale 0\n NormalPower {npow}\n NMOMap "{brus}"\n'
           f' GlobalMapsUVTransform MatUVTransform "{{{gid("uvg:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n}}\n', "EMATResourceClass")
    ut(mrel("KlockVisare"), "MatPBRBasic {\n Color .030 .030 .029 1\n RoughnessScale .55\n MetalnessScale 0\n}\n", "EMATResourceClass")
    ut(mrel(LYKTGLAS), f'MatPBRBasic {{\n Color .20 .19 .165 1\n Emissive 1 .70 .42 1\n EmissiveLV 2\n CastShadow 0\n SurfaceProperties "{ref("Common/Materials/Game/glass.gamemat")}"\n RoughnessScale .35\n MetalnessScale 0\n}}\n', "EMATResourceClass")
    roll = next(p for p in R if p.lower().endswith("achillea_millefolium_bcr.edds") and "_aut" not in p.lower())[:-8]
    vag = lambda m: f'"{ref(m[1].replace("ROLL", roll[:-1] if roll.endswith("_") else roll))}"'
    for n, (arv, rader) in VAXT.items():
        rader = re.sub(r'"#(\w+)"', lambda m: f'"{egen(trel(m[1]))}"', re.sub(r'"@([^"]+)"', vag, rader))
        for k, (styv, gren) in STYV.items():
            ut(mrel(n + k), "MatPBRTreeCrown " + (f': "{ref(arv)}" ' if arv else "") + f"{{\n{rader} WindStiffness {styv:g}\n WindLocalBranchSpeed 0.5\n WindLocalBranchLength {gren:g}\n WindSmoothness 1\n WindObjectScale 1\n ObstacleFlatten 0\n}}\n", "EMATResourceClass")


def texturer():
    mall = {"m_A": MOD / "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_Flagga_A.edds.meta", "BCR": MOD / "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_LekTra_BCR.edds.meta", "NMO": MOD / "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_LekTra_NMO.edds.meta"}
    for t in TEX:
        (IN / A / "Data").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(F / f"Data/SO_Miljo_{t}.tif", IN / A / f"Data/SO_Miljo_{t}.tif")
        m = mall["m_A" if t.endswith("_A") else "BCR" if t.endswith(("_MCR", "_MASK")) else t[-3:]].read_bytes().decode("utf-8")
        if t.endswith(("_MCR", "_MASK")):
            typ = "TextureMCRMap" if t.endswith("_MCR") else "TextureMask"
            m = re.sub(r'"\{[0-9A-F]+\}(Configs/System/ResourceTypes/\w+/)TextureColorMap\.conf"', lambda q: f'"{ref(q[1] + typ + ".conf")}"', m)
        (IN / (trel(t) + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{egen(trel(t))}"', m, count=1).encode("utf-8"))


INFO = {}


def stad(bas, pr, barn, metall, tra, LATT):
    """Etapp 2, omgång 1: stadsparken och kyrkogården."""
    ET = "EntityPrefabResourceClass"
    TRA = dict(bitar=tra, bitljud="WOOD_PLANK_SMALL", moln="Wood_Medium", brott="BREAK_WOOD_SOLID", zon=LATT)
    JARN = dict(bitar=metall, bitljud="METAL_LIGHT", moln="Metal_Medium", brott="BREAK_METAL")
    pp = lambda n: f"{PP}/SO_{n}.et"
    med_barn = lambda t: re.sub(r"(   m_eMaterialSoundType BREAK_\w+\n)", r"   m_bDestroyChildrenWhenDestroyed 1\n\1", t, count=1)
    ut(pr("Musikpaviljong"), bas("Musikpaviljong", 9000, **{**TRA, "moln": "Wood_Large"}), ET)
    ut(pr("Trabro"), bas("Trabro", 5000, **{**TRA, "moln": "Wood_Large"}), ET)
    ut(pr("Nacken"), bas("Nacken", 5000), ET)
    ut(pr("Damm_Tom"), med_barn(bas("Damm", 9000)), ET)
    inre = barn("Damm_Nackros", "Damm_Vatten", "vatten") + barn("Damm_Nackros", "Damm_Vaxter", "vaxt")
    arv = lambda rel, inre: f'StaticModelEntity : "{egen(rel)}" {{\n ID "56ACD1C4DB91DB10"\n {{\n{inre} }}\n}}\n'
    ut(pr("Damm_Nackros"), arv(pr("Damm_Tom"), inre), ET)
    ut(pr("Damm_Nacken"), folj(arv(pr("Damm_Nackros"), f'  StaticModelEntity : "{egen(pr("Nacken"))}" {{\n   ID "{gid("id:dammnacken")}"\n   coords 0 .33 -.35\n  }}\n')), ET)
    for n, f in (("Rak", pp), ("Horn", pp), ("Port", pr)):
        ut(f("Hack_" + n), bas("Hack_" + n, 900, stor="MediumDestructible", **TRA), ET)
    for i in range(1, 7):
        ut(pr(f"Gravsten_0{i}"), bas(f"Gravsten_0{i}", 2500, stor="MediumDestructible"), ET)
    for n in ("Kyrkogardsmur_Rak", "Kyrkogardsmur_Horn"):
        ut(pr(n), bas(n, 8000), ET)
    ut(pr("Minneslund"), bas("Minneslund", 6000), ET)
    for n in ("Jarnkors", "Gravstaket"):
        ut(pr(n), bas(n, 3000, stor="MediumDestructible", **JARN), ET)
    ut(pr("Vattenpost"), bas("Vattenpost", 3500, stor="MediumDestructible"), ET)
    ut(pr("Kannstall"), bas("Kannstall", 900, stor="MediumDestructible", **TRA), ET)
    for n in ("Grundlaggaren", "Torgtanten"):
        ut(pr(n), bas(n, 6000), ET)
    # omgång 3: byn, forntiden och vattnet
    for n in ("Bautasten_01", "Bautasten_02", "Domarsten_01", "Domarsten_02", "Domarsten_03", "Milsten", "Brunn"):
        ut(pr(n), bas(n, 6000), ET)
    ut(pr("Vindskydd"), bas("Vindskydd", 7000, **{**TRA, "moln": "Wood_Large"}), ET)
    ut(pr("Badbrygga"), bas("Badbrygga", 6000, **{**TRA, "moln": "Wood_Large"}), ET)
    ut(pr("Ankare"), bas("Ankare", 5000, **JARN), ET)
    ut(pp("Eldstad"), bas("Eldstad", 2500, stor="MediumDestructible"), ET)
    ut(pp("Langbord"), bas("Langbord", 1500, **TRA), ET)
    ut(pp("Natstall"), bas("Natstall", 900, stor="MediumDestructible", **TRA), ET)
    ut(pp("Syrenbersa"), bas("Syrenbersa", 2500, **TRA), ET)
    # visarna: ett par på var tavla, vrids efter spelets tid av samma animation som moraklockans
    visare = "".join(f'  GenericEntity {{\n   ID "{gid("id:klockvisare" + k)}"\n   components {{\n    SignalsManagerComponent "{{{gid("sm:klockvisare" + k)}}}" {{\n    }}\n    MeshObject "{{{gid("mo:klockvisare" + k)}}}" {{\n     Object "{egen(f"{A}/SO_Torgklocka_Visare.xob")}"\n    }}\n'
                     f'    RigidBody "{{{gid("rb:klockvisare" + k)}}}" {{\n     ModelGeometry 1\n     Static 1\n    }}\n    Hierarchy "{{{gid("hi:klockvisare" + k)}}}" {{\n    }}\n    ProcAnimComponent "{{{gid("pa:klockvisare" + k)}}}" {{\n     Parameters {{\n      ProcAnimParams "{{{gid("pp:klockvisare" + k)}}}" {{\n       ResourceName "{ref("anims/proc/Clock_hands.pap")}"\n       BoneNames {{\n        "HourHand" "MinuteHand" ""\n       }}\n       SimulateOnDedicatedServer 0\n      }}\n     }}\n    }}\n   }}\n   coords 0 3.47 0\n{v}  }}\n'
                     for k, v in (("fram", ""), ("bak", "   angles 0 180 0\n")))
    t = med_barn(bas("Torgklocka", 3000, stor="MediumDestructible", **JARN))
    ut(pr("Torgklocka"), t.rstrip()[:-1] + f" {{\n{visare} }}\n}}\n", ET)
    for n in ("Torgstand", "Torgstand_Tomt", "Torgstand_Rod", "Torgstand_Bla"):
        ut(pr(n), bas(n, 1200, stor="MediumDestructible", **TRA), ET)
    for n in ("Cykelstall", "Cykelstall_Tomt"):
        ut(pr(n), bas(n, 1500, stor="MediumDestructible", **JARN), ET)
    # grinden: två blad med samma uppbyggnad som dassets dörr, åt var sitt håll så att båda öppnas inåt
    d0 = (MOD / "Prefabs/Structures/Houses/Nordic/Dass/SO_Dass_Dorr.et").read_text(encoding="utf-8-sig").replace("\r", "")
    grind = ref("Sounds/Structures/_ShaderData/Doors/Structures_Gate_Metal_Handle.acp")
    for blad, v in (("V", 90), ("H", -90)):
        d = d0
        for a, c, k in ((egen_dass(d), egen(f"{A}/SO_Kyrkogrind_Blad.xob"), 1), (re.search(r'SoundFilename "([^"]+)"', d)[1], grind, 1), ("Offset 0.85 1.03 0", "Offset 1.15 1.05 0", 4), ("Offset 0 1.03 0", "Offset 0 0.8 0", 1), ("Offset 0.83 1.03 0", "Offset 1.12 1.05 0", 1), ("AngleRange 90", f"AngleRange {v}", 1)):
            assert d.count(a) == k, (a, d.count(a))
            d = d.replace(a, c)
        ut(pr("Kyrkogrind_Blad_" + blad), d, ET)
    t = med_barn(bas("Kyrkogrind", 6000))
    inre = "".join(f'  GenericEntity : "{egen(pr("Kyrkogrind_Blad_" + b))}" {{\n   ID "{gid("id:kyrkogrind" + b)}"\n   coords {x:g} 0 0\n{r}  }}\n' for b, x, r in (("V", -1.3, ""), ("H", 1.3, "   angles 0 180 0\n")))
    ut(pr("Kyrkogrind"), t.rstrip()[:-1] + f" {{\n{inre} }}\n}}\n", ET)


RESID = (*(f"Lind_Klippt_0{i}" for i in (1, 2, 3)), "Stenbank", "Vagbank", "Torgkiosk", "Papperskorg", "Blomtrad", "Torglykta", "Torgfontan", "Residens_Golv", *(("Svardsbryterskan", "Svardsbryterskan_Hog") if (F / "ut_staty_svh.json").exists() else ()))
STAD = (("Musikpaviljong",) * 2, ("Trabro",) * 2, ("Nacken",) * 2, ("Damm_Nackros", "Damm"), ("Damm_Nacken", "Damm"), *((f"Hack_{n}",) * 2 for n in ("Rak", "Horn", "Port")), *((f"Gravsten_0{i}",) * 2 for i in range(1, 7)),
        *((n,) * 2 for n in ("Kyrkogardsmur_Rak", "Kyrkogardsmur_Horn", "Kyrkogrind", "Minneslund", "Jarnkors", "Gravstaket", "Vattenpost", "Kannstall", "Grundlaggaren", "Torgtanten", "Torgklocka", "Torgstand", "Torgstand_Tomt", "Torgstand_Rod", "Torgstand_Bla", "Cykelstall", "Cykelstall_Tomt", "Bautasten_01", "Bautasten_02", "Domarsten_01", "Domarsten_02", "Domarsten_03", "Milsten", "Langbord", "Brunn", "Vindskydd", "Eldstad", "Badbrygga", "Ankare", "Natstall", "Syrenbersa", *RESID)), *((("Svardsbryterskan_Torg", "Residens_Steg"),) if "Svardsbryterskan" in RESID else ()))


YTOR = {**{f"Lind_Klippt_0{i}": ("wood",) for i in (1, 2, 3)}, **{n: ("concrete",) for n in ("Residens_Steg", "Stenbank", "Vagbank", "Torgfontan", "Residens_Golv")}, "Torgkiosk": ("concrete", "wood", "metal"), **{n: ("metal",) for n in ("Torglykta", "Blomtrad", "Papperskorg", "Stralkastare")}, "Torglykta_Glas": ("glass",), "Stralkastare_Glas": ("glass",), **{n: ("concrete", "metal") for n in ("Svardsbryterskan", "Svardsbryterskan_Hog")},
        "Fontan_Granit": ("concrete",), "Gatlykta_01": ("metal",), "Gatlykta_02": ("metal",), "Gatlykta_Glas": ("glass",), "Parksoffa": ("metal", "wood"), "Pollare": ("metal",), "Pollare_Kedja": ("metal",), "Dalahast": ("concrete", "wood"), "Runsten_01": ("concrete",), "Runsten_02": ("concrete",), "Runsten_03": ("concrete",),
        **{n: ("concrete", "wood") for n in ("Midsommarstang", "Midsommarstang_Kal")}, **{n: ("wood",) for n in ("Gardesgard_Rak", "Gardesgard_Horn", "Gardesgard_Grind", "Gardesgard_Grindblad", "Gardesgard_Ande_V", "Gardesgard_Ande_H", "Gardesgard_Kort")}, **{f"Rabatt_{n}": ("concrete",) for n in ("Rund", "Rak", "Horn", "Ande")},
        "Musikpaviljong": ("concrete", "wood", "metal"), "Damm": ("concrete",), "Trabro": ("concrete", "wood"), "Kannstall": ("wood", "metal"), "Kyrkogrind_Blad": ("metal",), "Torgklocka": ("metal",), "Cykelstall": ("metal",), "Cykelstall_Tomt": ("metal",), "Torgstand": ("metal", "wood"), "Torgstand_Tomt": ("metal", "wood"), "Torgstand_Rod": ("metal", "wood"), "Torgstand_Bla": ("metal", "wood"),
        **{n: ("concrete",) for n in ("Bautasten_01", "Bautasten_02", "Domarsten_01", "Domarsten_02", "Domarsten_03", "Milsten")}, "Langbord": ("wood",), "Brunn": ("concrete", "wood", "metal"), "Vindskydd": ("concrete", "wood"), "Eldstad": ("concrete", "wood"), "Badbrygga": ("wood", "metal"), "Natstall": ("wood", "metal"), "Syrenbersa": ("wood",),
        **{f"Hack_{n}": ("wood",) for n in ("Rak", "Horn", "Port")}, **{n: ("concrete",) for n in (*(f"Gravsten_0{i}" for i in range(1, 7)), "Kyrkogardsmur_Rak", "Kyrkogardsmur_Horn", "Kyrkogrind")}}


RESUT = [f"ut_residens_delar_{x}.json" for x in ("lind", "steg", "stenbank", "vagbank", "kiosk", "fontan", "lykta", "blomtrad", "korg", "golv", "stralk")] + [f"ut_staty_{x}.json" for x in ("sv", "svh") if (F / f"ut_staty_{x}.json").exists()]


def modeller():
    for f in ("ut.json", "ut_export.json", "ut_torget.json", "ut_alg.json", "ut_dala.json", "ut_park.json", "ut_ande.json", "ut_vaxter.json", *(f"ut_stadspark_{x}.json" for x in ("paviljong", "damm", "vaxter", "bro", "hack")), *(f"ut_kyrkogard_{x}.json" for x in ("sten", "mur", "grind", "jarn", "minne", "post")), "ut_nacken.json", "ut_staty_grund.json", "ut_staty_tant.json", "ut_torg2_klocka.json", "ut_torg2_visare.json", "ut_torg2_stand.json", "ut_torg2_cykel.json", *(f"ut_byn_{x}.json" for x in ("stenar", "milsten", "langbord", "brunn")), *(f"ut_vatten_{x}.json" for x in ("vindskydd", "eldstad", "brygga", "ankare", "nat", "bersa")), *RESUT):
        INFO.update(json.loads((F / f).read_text()))
    for g in slitage.GRUPP:
        for n, mm in json.loads((F / f"ut_slit_{g}.json").read_text()).items():
            INFO[n]["mats"] = [m for m in mm if m in SLOT.values()]
    skriv_modeller()


def skriv_modeller():
    for n, v in INFO.items():
        rel = f"{A}/SO_{n}.xob"
        shutil.copyfile(F / f"SO_{n}.fbx", IN / A / f"SO_{n}.fbx")
        inv = {s: k for k, s in SLOT.items()}
        rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{inv[s]}")}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{egen(mrel(inv[s] + ("Mark" if inv[s] in VAXT and n.startswith(("Rabatt", "Blomurna_", "Hack_", "Kyrkogardsmur", "Gravsten", "Gravstaket", "Minneslund", "Damm_", "Vindskydd", "Eldstad", "Ankare", "Milsten", "Langbord", "Brunn", "Syrenbersa", "Bautasten", "Domarsten", "Sjomansminne")) else "")))}"\n    }}\n' for s in v["mats"])
        ytor = "".join(f'      "{ref(f"Common/Materials/Game/{y}.gamemat")}"\n' for y in YTOR.get(n, ("concrete", "metal")))
        geo = "".join(f'    GeometryParam UTM_{n}{s} {{\n     LayerPreset "{l if n not in ("Gardesgard_Grindblad", "Kyrkogrind_Blad") else DORR.get(l, l)}"\n     SurfaceProperties {{\n{ytor}     }}\n     Mass 0\n     Margin 0\n    }}\n' for s, l in (("", "Building"), ("_FireGeo", "FireGeo"))) if v["col"] else ""
        t = f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {n} {{\n    }}\n   }}\n' + (f"   GeometryParams {{\n{geo}   }}\n" if geo else "") + "  }\n" + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")) + " }\n}\n"
        if n == "Torgklocka_Visare":                                             # benen måste med, annars står visarna still
            t = t.replace("  FBXResourceClass PC {\n", "  FBXResourceClass PC {\n   ExportSkinning 1\n   ExportSceneHierarchy 1\n", 1)
        (IN / (rel + ".meta")).write_text(t, encoding="utf-8", newline="\n")


def partiklar():
    lag = json.loads((F / "fontan_lage.json").read_text())["lag"]
    kurva = lambda *k: " ".join(f"{x:g}" for x in k)

    def skriv(rel, E):
        rad = lambda k: "".join(f"   {a} {{\n    {v}\n   }}\n" if a in ("Color", "Alpha", "Size", "AlphaMast") else f"   {a} {v}\n" for a, v in k.items())
        ut(rel, "EffectDef {\n Version 2\n Emitters {\n" + "".join(f"  EmitterDef {n} {{\n{rad(k)}  }}\n" for n, k in E) + " }\n}\n", "PTCResourceClass")
    # Water_Base_Splash_05 är helt vit utan genomskinlighet och såg ut som bomullstussar. 01 är fina stänk (8 rutor), droppen är vår egen lilla runda.
    stank, droppe, ring = (f"Particles/Nordic/Data/SO_Fontan_{n}.emat" for n in ("Stank", "Droppe", "Ring"))
    blank = ref("Particles/_Textures/1x1_blank_N.edds")
    vt = lambda x: ref(f"Particles/_Textures/{x}.edds")
    for rel, tex, rad in ((stank, vt("Water_splash_01_BC"), "Diffuse 0.2 0.21 0.21 1\n AlphaMul 0.28\n TileU 4\n TileV 2\n Softness 0.2"), (droppe, vt("Sparks_06_BC"), "Diffuse 0.3 0.32 0.33 1\n AlphaMul 0.6\n Softness 0.05"),
                          (ring, egen(trel("FontRing_BCR")), "Diffuse 0.3 0.33 0.34 1\n AlphaMul 0.5\n BlendMode Additive_AlphaModulate\n Softness 0.05")):      # ringens textur har svart botten: måste läggas på additivt
        ut(rel, f'Particle {{\n AlbedoMap "{tex}"\n NormalMap "{blank}"\n ReceiveShadow 1\n ReceiveProbesLighting 1\n ReceiveLights 1\n {rad}\n SphereSizeMultiplier 0\n OverdrawWater 1\n NormalMapPower 0\n}}\n', "EMATResourceClass")
    M_ = lambda r: f'"{egen(r)}"'
    platt = dict(ConeAngle="360 0 0", Angles="90 0 0", LodMin=0, LodMax=0, Material=M_(ring), BillboardingType="None", Velocity=0, GravityMultiply=0)

    def fontan(s=1.):
        E = []
        for i, (r, y0, y1, v, a) in enumerate(lag):
            rl = r + v * math.sqrt(2 * (y0 - y1) / 9.81)
            p = f"{rl * math.sin(a):.3f} {y1 + .015:.3f} {rl * math.cos(a):.3f}"
            nere = y1 < 1
            E += [(f"Droppar_{i}", dict(ConeAngle="360 0 42", MaxNum=20, BirthRate=42 if nere else 24, Offset=p, LodMin=0, LodMax=0, Material=M_(droppe), SizeMultiplier=round((.013 if nere else .009) * s, 4), SizeRND=round(.006 * s, 4),
                                        Velocity=1.05 if nere else .65, VelocityRND=.4, GravityMultiply=1, Lifetime=.26 if nere else .18, LifetimeRND=.06, Alpha=kurva(0, .7, .7, .6, 1, 0))),
                  (f"Stank_{i}", dict(ConeAngle="360 0 6", MaxNum=6, BirthRate=11 if nere else 6, Offset=p, LodMin=0, LodMax=1, Material=M_(stank), SizeMultiplier=round((.10 if nere else .05) * s ** .4, 4), SizeRND=.03, RandomFrame=1,
                                      FlipU="Random", Velocity=.25, VelocityRND=.1, GravityMultiply=.4, Lifetime=.22, LifetimeRND=.05, Alpha=kurva(0, 0, .2, .5, 1, 0), Size=kurva(0, .4, 1, 1))),
                  (f"Ring_{i}", dict(platt, MaxNum=8, BirthRate=3.2, BirthRateRND=.6, Offset=p, SizeMultiplier=.50 if nere else .24, SizeRND=.1, Lifetime=1.3, Alpha=kurva(0, 0, .12, .55, .5, .25, 1, 0), Size=kurva(0, .08, 1, 1)))]
        E.append(("Topp", dict(ConeAngle="360 0 9", MaxNum=40, BirthRate=55, Offset="0 2.36 0", LodMin=0, LodMax=1, Material=M_(droppe), SizeMultiplier=round(.016 * s, 4), SizeRND=round(.006 * s, 4),
                               Velocity=1.9, VelocityRND=.35, GravityMultiply=1, Lifetime=.46, Alpha=kurva(0, .6, .7, .5, 1, 0))))
        return E
    skriv(PTC, fontan())
    for k, s in VARIANT.items():                                            # bara för provet: samma effekt med större droppar
        skriv(PTC, fontan(s))
        shutil.copyfile(IN / PTC, T / f"variant_{k}.ptc")
    skriv(PTC, fontan(STORLEK))
    skriv(PTC2, [("Bubbel", dict(ConeAngle="360 0 26", MaxNum=30, BirthRate=46, Offset="0 .640 0", LodMin=0, LodMax=0, Material=M_(droppe), SizeMultiplier=round(.012 * STORLEK, 4), SizeRND=round(.005 * STORLEK, 4), Velocity=.75, VelocityRND=.35, GravityMultiply=1,
                                 Lifetime=.20, LifetimeRND=.05, Alpha=kurva(0, .7, .7, .6, 1, 0))),
                 ("Ring", dict(platt, MaxNum=8, BirthRate=2.2, BirthRateRND=.4, Offset="0 .584 0", SizeMultiplier=1.05, SizeRND=.2, Lifetime=2.1, Alpha=kurva(0, 0, .1, .5, .5, .25, 1, 0), Size=kurva(0, .12, 1, 1)))])

    # torgfontänen: en bubbla på var sten, små stänk och ringar där vattnet rinner ned i bassängen
    q = json.loads((F / "torgfontan_lage.json").read_text())
    E, y = [], q["yta"] + .006
    for i, (x, z, r, h) in enumerate(q["kallor"]):
        E.append((f"Bubbel_{i}", dict(ConeAngle="360 0 24", MaxNum=26, BirthRate=40, Offset=f"{x:.3f} {h + .02:.3f} {z:.3f}", LodMin=0, LodMax=0, Material=M_(droppe), SizeMultiplier=.012, SizeRND=.005, Velocity=.7, VelocityRND=.3, GravityMultiply=1,
                                       Lifetime=.19, LifetimeRND=.05, Alpha=kurva(0, .7, .7, .6, 1, 0))))
        nara = [p for p in q["rann"] if math.hypot(p[0] - x, p[1] - z) < r * 1.8 + .15]
        for j, (px, pz, _) in enumerate(nara[::max(1, len(nara) // 6)][:6]):
            p = f"{px:.3f} {y:.3f} {pz:.3f}"
            E.append((f"Droppar_{i}_{j}", dict(ConeAngle="360 0 40", MaxNum=9, BirthRate=22, Offset=p, LodMin=0, LodMax=0, Material=M_(droppe), SizeMultiplier=.010, SizeRND=.005, Velocity=.6, VelocityRND=.3, GravityMultiply=1, Lifetime=.16, LifetimeRND=.05, Alpha=kurva(0, .7, .7, .6, 1, 0))))
            if j % 2 == 0:
                E.append((f"Ring_{i}_{j}", dict(platt, MaxNum=6, BirthRate=2.4, BirthRateRND=.5, Offset=p, SizeMultiplier=.42, SizeRND=.12, Lifetime=1.5, Alpha=kurva(0, 0, .12, .5, .5, .22, 1, 0), Size=kurva(0, .08, 1, 1))))
    skriv(PTC3, E)


def ljud():
    v = Path(sys.argv[sys.argv.index("--vanilla") + 1]) if "--vanilla" in sys.argv else None
    kalla = HERE / "fontan_mall.acp"                                        # spelets Environment_Waterfall_Medium.acp, omgjord nedan
    if v and not kalla.exists():
        kalla.write_bytes((v / "Sounds/Environment/Misc/Waterfall/Environment_Waterfall_Medium.acp").read_bytes())
    t = kalla.read_text(encoding="utf-8").replace("\r", "")

    def b(a, c, n=1):
        nonlocal t
        assert t.count(a) == n, (a, t.count(a))
        t = t.replace(a, c)
    b("SOUND_WATERFALL_MEDIUM_LP", "SOUND_SO_FONTAN_LP")
    b(ref("Sounds/Environment/Misc/Waterfall/Samples/Environment_Waterfall_Medium_LP.wav"), ref(LJUD))
    b(ref(AMP % "-35LUFS_to_-30LUFS"), ref(AMP % "-45LUFS_to_-40LUFS"), 2)
    b('"Waterfall Medium"', '"SO Fontan"')
    b("     X 60\n", "     X 25\n")
    b("     X 30\n", "     X 15\n")
    b("     X 10\n", "     X 3\n", 2)
    ut(ACP, t, "AudioProjectResourceClass")


LJUD = "Sounds/Environment/Ambients2D/Samples/Panned/Environment_River_Slow_LP.wav"
AMP = "Sounds/_SharedData/Configs/Amplitude/_SharedData/Amplitude_%s.conf"


def mall():
    """Grundprefaben med förstörelse, och skräpbitarna. Används också av gen_e3.py."""
    skrap = lambda k: " ".join(f'"{ref(x)}"' for x in k)
    sten = skrap(f"Assets/Props/Debris/Concrete/FragmentConcrete_dbr_0{i}.xob" for i in (1, 2, 3, 4, 2))
    metall = skrap(f"Assets/Props/Debris/Metal/FragmentMetal_dbr_0{i}.xob" for i in (1, 2, 3, 1))
    tra = skrap(f"Assets/Props/Civilian/BenchStreet/dst/BenchStreet_01_dst_0{i}.xob" for i in (1, 2, 3, 4))
    TUNG = ' : "{53034A066A6C7989}Configs/Destruction/MultiphaseDestruction/HitZone/HitZone_BrickWall.conf" {\n     "Kinetic multiplier" 1\n    }'
    LATT = ' {\n     DamageReduction 10\n     DamageThreshold 10\n    }'
    bas = lambda xob, halsa, extra="", bitar=sten, bitljud="ROCK_SMALL", moln="Stone_Medium", brott="BREAK_ROCK", zon=TUNG, stor="LargeDestructible": f'''StaticModelEntity : "{ref("Prefabs/Structures/Cultural/Statues/Statue_base.et")}" {{
 ID "56ACD1C4DB91DB10"
 components {{
  MeshObject "{{56ACD1C4DC78C87B}}" {{
   Object "{egen(f"{A}/SO_{xob}.xob")}"
   ClutterOccluder 1
   ClutterOccluderClipPlane 1
  }}
  RigidBody "{{56ACD1C4D3E9DDF0}}" {{
   ResponseIndex "{stor}"
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructionMultiPhaseComponent "{{616277EFC20B4829}}" : "{{76DA308CC9E2AB84}}Prefabs/Props/Core/DestructionMultiPhase_Base.ct" {{
   Enabled 1
   "Additional hit zones" {{
    SCR_HitZone Default{zon}
   }}
   m_fBaseHealth {halsa}
   m_DestroySpawnObjects {{
    SCR_DebrisSpawnable "{{{gid("deb:" + xob)}}}" {{
     m_vOffsetPosition 0 1 0
     m_ModelPrefabs {{
      {bitar}
     }}
     m_fMass 2
     m_fRandomVelocityLinear 2
     m_eMaterialSoundType {bitljud}
    }}
    SCR_ParticleSpawnable "{{{gid("par:" + xob)}}}" {{
     m_Particle "{ref(f"Particles/Props/Dest_Prop_{moln}.ptc")}"
    }}
   }}
   m_eMaterialSoundType {brott}
  }}
  RplComponent "{{616277EFC09BF41F}}" : "{{3B686EF5E3C610B9}}Prefabs/Props/Core/DestructionMultiPhase_Rpl_Base.ct" {{
   Enabled 1
  }}
{extra} }}
}}
'''
    return bas, skrap, metall, tra, LATT


def prefabar():
    bas, skrap, metall, tra, LATT = mall()
    pr = lambda n: f"{P}/SO_{n}.et"
    karta = f'  SCR_MapDescriptorComponent "{{{gid("karta")}}}" {{\n   MainType Fountain\n  }}\n'
    ut(pr("Fontan_01_Torr"), bas("Fontan", 4000, karta), "EntityPrefabResourceClass")

    def barn(n, xob, k, y=0):
        return f'  GenericEntity {{\n   ID "{gid(f"id:{n}:{k}")}"\n   components {{\n    MeshObject "{{{gid(f"mo:{n}:{k}")}}}" {{\n     Object "{egen(f"{A}/SO_{xob}.xob")}"\n    }}\n    Hierarchy "{{{gid(f"hi:{n}:{k}")}}}" {{\n    }}\n   }}\n   coords 0 {y:g} 0\n  }}\n'
    arv = lambda n, inre: f'StaticModelEntity : "{egen(pr("Fontan_01_Torr"))}" {{\n ID "56ACD1C4DB91DB10"\n {{\n{inre} }}\n}}\n'
    effekt = (f'  ParticleEffectEntity : "{ref("Prefabs/Particles/EnvironmentParticle_Base.et")}" {{\n   ID "{gid("id:effekt")}"\n   coords 0 0 0\n   UseFrameEvent 1\n   EffectPath "{egen(PTC)}"\n  }}\n'
              f'  GenericEntity {{\n   ID "{gid("id:ljud")}"\n   components {{\n    SO_SoundFollowComponent "{{{gid("sf:ljud")}}}" {{\n     m_rSound "{egen(ACP)}"\n    }}\n'
              f'    Hierarchy "{{{gid("hi:ljud")}}}" {{\n    }}\n   }}\n   coords 0 .8 0\n  }}\n')
    ut(pr("Fontan_01"), arv("Fontan_01", barn("Fontan_01", "Fontan_Vatten", "vatten") + effekt), "EntityPrefabResourceClass")
    ut(pr("Fontan_01_Lov"), arv("Fontan_01_Lov", barn("Fontan_01_Lov", "Fontan_Lov", "lov")), "EntityPrefabResourceClass")
    for n in ("Lommannen", "Lommannen_Lag"):
        ut(pr(n), bas(n, 4000), "EntityPrefabResourceClass")
        rad = "".join(f'    MaterialAssignClass "{{{gid(f"sno:{n}:{m}")}}}" {{\n     SourceMaterial "{SLOT[m]}"\n     AssignedMaterial "{egen(mrel(m + "Sno"))}"\n    }}\n' for m in ("LomBrons", "LomBerg"))
        ut(pr(n + "_Sno"), f'StaticModelEntity : "{egen(pr(n))}" {{\n ID "56ACD1C4DB91DB10"\n components {{\n  MeshObject "{{56ACD1C4DC78C87B}}" {{\n   Materials {{\n{rad}   }}\n  }}\n }}\n}}\n', "EntityPrefabResourceClass")
    torget(bas, pr, barn, skrap, metall, tra, LATT)
    park(bas, pr, barn, metall, tra, LATT)
    stad(bas, pr, barn, metall, tra, LATT)
    residens(bas, pr, barn, metall, tra, LATT)


def torget(bas, pr, barn, skrap, metall, tra, LATT):
    ET = "EntityPrefabResourceClass"
    JARN = dict(bitar=metall, bitljud="METAL_LIGHT", moln="Metal_Medium", brott="BREAK_METAL")
    pp = lambda n: f"{PP}/SO_{n}.et"
    arv = lambda rel, inre, komp="": f'StaticModelEntity : "{egen(rel)}" {{\n ID "56ACD1C4DB91DB10"\n' + (f" components {{\n{komp} }}\n" if komp else "") + (f" {{\n{inre} }}\n" if inre else "") + "}\n"
    # granitfontänen
    ut(pr("Fontan_02_Torr"), bas("Fontan_Granit", 6000, f'  SCR_MapDescriptorComponent "{{{gid("karta2")}}}" {{\n   MainType Fountain\n  }}\n'), ET)
    ut(pr("Fontan_02"), arv(pr("Fontan_02_Torr"), barn("Fontan_02", "Fontan_Granit_Vatten", "vatten")
       + f'  ParticleEffectEntity : "{ref("Prefabs/Particles/EnvironmentParticle_Base.et")}" {{\n   ID "{gid("id:effekt2")}"\n   coords 0 0 0\n   UseFrameEvent 1\n   EffectPath "{egen(PTC2)}"\n  }}\n'
       + f'  GenericEntity {{\n   ID "{gid("id:ljud2")}"\n   components {{\n    SO_SoundFollowComponent "{{{gid("sf:ljud2")}}}" {{\n     m_rSound "{egen(ACP)}"\n    }}\n'
         f'    Hierarchy "{{{gid("hi:ljud2")}}}" {{\n    }}\n   }}\n   coords 0 .5 0\n  }}\n'), ET)
    # gatlyktan: spelets StreetLampComponent tänder glaset och ljuset när det blir mörkt
    ut(pr("Gatlykta_Glas"), f'''GenericEntity : "{ref("Prefabs/Structures/Core/DestructibleGlass_Base.et")}" {{
 ID "51C4DA20FAD8904E"
 components {{
  ParametricMaterialInstanceComponent "{{{gid("pmi:lykta")}}}" {{
  }}
  MeshObject "{{51C4DA208DB0E200}}" {{
   Object "{egen(f"{A}/SO_Gatlykta_Glas.xob")}"
  }}
  RigidBody "{{51C4DA2091875CD5}}" {{
   ResponseIndex "SmallDestructible"
  }}
  SCR_DestructionMultiPhaseComponent "{{51C4DA20F6C21A24}}" {{
   m_bPassDamageToChildren 1
   m_bDeleteAfterFinalPhase 1
   m_aDamagePhases {{
    SCR_DamagePhaseData "{{52B6E4A66D596523}}" {{
     m_fPhaseHealth 0.01
    }}
   }}
   m_eMaterialSoundType BREAK_GLASS
  }}
 }}
 {{
  LightEntity : "{ref("Prefabs/Structures/Core/Lamp_LightEntity_base.et")}" {{
   ID "{gid("id:ljus")}"
   components {{
    SCR_DestructionMultiPhaseComponent "{{55AAFED3CA70E245}}" {{
     Enabled 1
     m_bDeleteAfterFinalPhase 0
    }}
    StreetLampComponent "{{55A0954A909C9109}}" {{
     "Emissive Color" 1 0.70 0.42 1
    }}
    RplComponent "{{585699AC653DD54C}}" {{
     Enabled 1
    }}
   }}
   coords 0 -0.03 0
   Color 1 0.72 0.45 1
   LV 8
   CastShadow 0
   ClipEV -10
   Type Point
   Radius 14
   NearPlane 0.2
   LensFlareType Disabled
  }}
 }}
}}
''', ET)
    lage = json.loads((F / "torget_lage.json").read_text())
    for n in ("Gatlykta_01", "Gatlykta_02"):
        t = bas(n, 5000, **JARN).replace("   m_eMaterialSoundType BREAK_METAL\n", "   m_bDestroyChildrenWhenDestroyed 1\n   m_eMaterialSoundType BREAK_METAL\n")
        assert "m_bDestroyChildren" in t
        inre = "".join(f'  GenericEntity : "{egen(pr("Gatlykta_Glas"))}" {{\n   ID "{gid(f"id:{n}:glas{i}")}"\n   coords {x:g} {y:g} {z:g}\n  }}\n' for i, (x, y, z) in enumerate(lage[n]))
        ut(pr(n), t.rstrip()[:-1] + f" {{\n{inre} }}\n}}\n", ET)
    # parksoffan
    ut(pp("Parksoffa_01"), bas("Parksoffa", 1000, bitar=tra, bitljud="WOOD_PLANK_SMALL", moln="Wood_Medium", brott="BREAK_WOOD_SOLID", zon=LATT, stor="MediumDestructible"), ET)
    ut(pp("Parksoffa_01_Sliten"), arv(pp("Parksoffa_01"), "", f'  MeshObject "{{56ACD1C4DC78C87B}}" {{\n   Materials {{\n    MaterialAssignClass "{{{gid("sliten")}}}" {{\n     SourceMaterial "{SLOT["SoffaTra_Park"]}"\n     AssignedMaterial "{egen(mrel("SoffaTraSliten"))}"\n    }}\n   }}\n  }}\n'), ET)
    # blomurnan
    ut(pr("Blomurna_Tom"), bas("Blomurna", 2500, stor="MediumDestructible", **JARN).replace("   m_eMaterialSoundType BREAK_METAL\n", "   m_bDestroyChildrenWhenDestroyed 1\n   m_eMaterialSoundType BREAK_METAL\n"), ET)
    for n in ("Pense", "Pelargon", "Ljung"):
        ut(pr("Blomurna_" + n), arv(pr("Blomurna_Tom"), barn("Blomurna_" + n, "Blomurna_" + n, "blom", .8)), ET)
    ut(pp("Pollare_01"), bas("Pollare", 3000, stor="MediumDestructible", **JARN), ET)
    ut(pp("Pollare_01_Kedja"), bas("Pollare_Kedja", 3000, stor="MediumDestructible", **JARN), ET)


def park(bas, pr, barn, metall, tra, LATT):
    ET = "EntityPrefabResourceClass"
    TRA = dict(bitar=tra, bitljud="WOOD_PLANK_SMALL", moln="Wood_Medium", brott="BREAK_WOOD_SOLID", zon=LATT)
    pp = lambda n: f"{PP}/SO_{n}.et"
    ut(pr("Alg_Brons"), bas("Alg_Brons", 5000), ET)
    for k in ("01", "02", "03"):
        ut(pr("Runsten_" + k), bas("Runsten_" + k, 5000), ET)
    ut(pr("Dalahast"), bas("Dalahast", 3000, **{**TRA, "moln": "Wood_Large"}), ET)
    for n in ("Midsommarstang", "Midsommarstang_Kal"):
        ut(pr(n), bas(n, 1500, **{**TRA, "moln": "Wood_Large"}), ET)
    for n in ("Gardesgard_Rak", "Gardesgard_Horn", "Gardesgard_Ande_V", "Gardesgard_Ande_H", "Gardesgard_Kort"):
        ut(pp(n), bas(n, 600, stor="MediumDestructible", **TRA), ET)
    # grinden: bladet är en dörr med samma uppbyggnad som dassets, som är provad med klienter
    d = (MOD / "Prefabs/Structures/Houses/Nordic/Dass/SO_Dass_Dorr.et").read_text(encoding="utf-8-sig").replace("\r", "")
    for a, b, k in ((egen_dass(d), egen(f"{A}/SO_Gardesgard_Grindblad.xob"), 1), ("Offset 0.85 1.03 0", "Offset 2.2 0.9 0", 4), ("Offset 0 1.03 0", "Offset 0 0.7 0", 1), ("Offset 0.83 1.03 0", "Offset 2.15 1 0", 1)):
        assert d.count(a) == k, (a, d.count(a))
        d = d.replace(a, b)
    ut(pp("Gardesgard_Grindblad"), d, ET)
    t = bas("Gardesgard_Grind", 900, stor="MediumDestructible", **TRA).replace("   m_eMaterialSoundType BREAK_WOOD_SOLID\n", "   m_bDestroyChildrenWhenDestroyed 1\n   m_eMaterialSoundType BREAK_WOOD_SOLID\n")
    ut(pp("Gardesgard_Grind"), t.rstrip()[:-1] + f' {{\n  GenericEntity : "{egen(pp("Gardesgard_Grindblad"))}" {{\n   ID "{gid("id:grindblad")}"\n   coords -1.2 0 0\n  }}\n }}\n}}\n', ET)
    for n in ("Rund", "Rak", "Horn", "Ande"):
        ut(pp(f"Rabatt_{n}_Tom"), bas("Rabatt_" + n, 2500, stor="MediumDestructible").replace("   m_eMaterialSoundType BREAK_ROCK\n", "   m_bDestroyChildrenWhenDestroyed 1\n   m_eMaterialSoundType BREAK_ROCK\n"), ET)
        for k in ("Var", "Sommar", "Host"):
            v = f"Rabatt_{n}_{k}"
            ut(pp(v), f'StaticModelEntity : "{egen(pp(f"Rabatt_{n}_Tom"))}" {{\n ID "56ACD1C4DB91DB10"\n {{\n{barn(v, v, "vaxt")} }}\n}}\n', ET)


def residens(bas, pr, barn, metall, tra, LATT):
    """Residensstadens torg: klippta lindar, lykta, kiosk, fontän, bänkar, steg med statyn och det plana stengolvet."""
    ET = "EntityPrefabResourceClass"
    TRA = dict(bitar=tra, bitljud="WOOD_PLANK_SMALL", moln="Wood_Medium", brott="BREAK_WOOD_SOLID", zon=LATT)
    JARN = dict(bitar=metall, bitljud="METAL_LIGHT", moln="Metal_Medium", brott="BREAK_METAL")
    med_barn = lambda t: re.sub(r"(   m_eMaterialSoundType BREAK_\w+\n)", r"   m_bDestroyChildrenWhenDestroyed 1\n\1", t, count=1)
    inuti = lambda t, inre: t.rstrip()[:-1] + f" {{\n{inre} }}\n}}\n"
    foremal = lambda n, k, y: f'  GenericEntity : "{egen(pr(n))}" {{\n   ID "{gid(f"id:{k}")}"\n   coords 0 {y:g} 0\n  }}\n'
    for i in (1, 2, 3):
        ut(pr(f"Lind_Klippt_0{i}"), bas(f"Lind_Klippt_0{i}", 2500, **{**TRA, "moln": "Wood_Large"}), ET)
    ut(pr("Stenbank"), bas("Stenbank", 5000, stor="MediumDestructible"), ET)
    ut(pr("Vagbank"), bas("Vagbank", 8000), ET)
    ut(pr("Torgkiosk"), bas("Torgkiosk", 6000, **{**TRA, "moln": "Wood_Large"}), ET)
    ut(pr("Papperskorg"), bas("Papperskorg", 900, stor="MediumDestructible", **JARN), ET)
    ut(pr("Blomtrad"), inuti(med_barn(bas("Blomtrad", 2500, stor="MediumDestructible", **JARN)), barn("Blomtrad", "Blomtrad_Blom", "blom")), ET)
    g = (IN / pr("Gatlykta_Glas")).read_text(encoding="utf-8")
    for a, c in ((egen(f"{A}/SO_Gatlykta_Glas.xob"), egen(f"{A}/SO_Torglykta_Glas.xob")), (gid("pmi:lykta"), gid("pmi:torglykta")), (gid("id:ljus"), gid("id:torgljus")), ("   Radius 14\n", "   Radius 11\n")):
        assert g.count(a) == 1, a
        g = g.replace(a, c)
    ut(pr("Torglykta_Glas"), g, ET)
    ut(pr("Torglykta"), inuti(med_barn(bas("Torglykta", 5000, **JARN)), foremal("Torglykta_Glas", "torglykta:glas", 4.27)), ET)
    # markstrålkastarna vid statyns trappsteg: samma lykta, men ljuset är en svag strålkastare snett uppåt
    p = gid("id:stralkljus")
    for a, c in ((egen(f"{A}/SO_Torglykta_Glas.xob"), egen(f"{A}/SO_Stralkastare_Glas.xob")), (gid("pmi:torglykta"), gid("pmi:stralk")), (gid("id:torgljus"), p), ("   coords 0 -0.03 0\n", "   coords 0 0.186 0.079\n   angles 51 0 0\n"),
                 ("   LV 8\n", "   LV 6.6\n"), ("   Type Point\n   Radius 11\n", "   Type Spot\n   Radius 9\n   SpotAngle 32\n"), ("   NearPlane 0.2\n", "   NearPlane 0.05\n")):
        assert g.count(a) == 1, a
        g = g.replace(a, c)
    ut(pr("Stralkastare_Glas"), g, ET)
    ut(pr("Stralkastare"), inuti(med_barn(bas("Stralkastare", 300, stor="SmallDestructible", **JARN)), foremal("Stralkastare_Glas", "stralk:glas", 0)), ET)
    ljud = (f'  GenericEntity {{\n   ID "{gid("id:ljud3")}"\n   components {{\n    SO_SoundFollowComponent "{{{gid("sf:ljud3")}}}" {{\n     m_rSound "{egen(ACP)}"\n    }}\n    Hierarchy "{{{gid("hi:ljud3")}}}" {{\n    }}\n   }}\n   coords 0 .6 0\n  }}\n')
    effekt = f'  ParticleEffectEntity : "{ref("Prefabs/Particles/EnvironmentParticle_Base.et")}" {{\n   ID "{gid("id:effekt3")}"\n   coords 0 0 0\n   UseFrameEvent 1\n   EffectPath "{egen(PTC3)}"\n  }}\n'
    ut(pr("Torgfontan"), inuti(med_barn(bas("Torgfontan", 9000)), barn("Torgfontan", "Torgfontan_Vatten", "vatten") + effekt + ljud), ET)
    # statyn: fristående på låg sten, och på torget med hög sockel på granitstegen (en enda prefab, så att den aldrig glider isär)
    if "Svardsbryterskan" in INFO:
        ut(pr("Svardsbryterskan"), bas("Svardsbryterskan", 6000), ET)
        ut(pr("Svardsbryterskan_Hog"), bas("Svardsbryterskan_Hog", 6000), ET)
        ut(pr("Svardsbryterskan_Torg"), folj(inuti(med_barn(bas("Residens_Steg", 9000)), foremal("Svardsbryterskan_Hog", "steg:staty", STEGTOPP) + "".join(
            f'  GenericEntity : "{egen(pr("Stralkastare"))}" {{\n   ID "{gid(f"id:steg:ljus{i}")}"\n   coords {x:g} 0 2.62\n   angles 0 {v:g} 0\n  }}\n' for i, (x, v) in enumerate(((-1.7, 147), (1.7, 213)))))), ET)
    # golvet är bara mark att gå och köra på: går inte att spränga bort, men en Game Master kan ta bort det
    ut(pr("Residens_Golv"), f'''StaticModelEntity {{
 ID "56ACD1C4DB91DB10"
 components {{
  MeshObject "{{56ACD1C4DC78C87B}}" {{
   Object "{egen(f"{A}/SO_Residens_Golv.xob")}"
   ClutterOccluder 1
   ClutterOccluderClipPlane 1
  }}
  RigidBody "{{56ACD1C4D3E9DDF0}}" {{
   ModelGeometry 1
   Static 1
  }}
  Hierarchy "{{{gid("hi:golv")}}}" {{
  }}
  RplComponent "{{{gid("rpl:golv")}}}" {{
  }}
 }}
}}
''', ET)


STEGTOPP = .335                                                             # stegens översta yta, residens_delar.py
egen_dass = lambda d: re.search(r'\n   Object "([^"]+)"', d)[1]
DORR = {"Building": "DoorFireView", "FireGeo": "DoorFireView"}


def kontroll():
    fel = []
    egna = {k: v for k, v in G.items() if ":" not in k and "/" in k}
    for f in IN.rglob("*"):
        if f.suffix in (".et", ".emat", ".ptc", ".acp", ".meta"):
            t = f.read_text(encoding="utf-8")
            if t.count("{") != t.count("}"):
                fel.append(f"{f.name}: klamrar")
            for g, p in re.findall(r'"\{([0-9A-F]{16})\}([^"]+)"', t):
                if p in R:
                    ok = R[p] == g
                elif p in egna:
                    ok = egna[p] == g and ((IN / p).exists() or p.endswith((".edds", ".xob")) and (IN / (p + ".meta")).exists())
                else:
                    ok = False
                if not ok:
                    fel.append(f"{f.name}: {{{g}}}{p}")
    if len(set(G.values())) != len(G):
        fel.append("dubbla GUID")
    for n, v in INFO.items():
        for s in v["mats"]:
            if s not in SLOT.values():
                fel.append(f"{n}: material {s}")
    print("KONTROLL", "FEL" if fel else "OK", len(list(IN.rglob("*"))), "filer", *sorted(set(fel))[:20], sep="\n  ")
    return fel


TORGET = (("Fontan_02", "Fontan_Granit"), ("Fontan_02_Torr", "Fontan_Granit"), ("Gatlykta_01", "Gatlykta_01"), ("Gatlykta_02", "Gatlykta_02"), ("Parksoffa_01", "Parksoffa"), ("Parksoffa_01_Sliten", "Parksoffa"),
          ("Blomurna_Pense", "Blomurna"), ("Blomurna_Pelargon", "Blomurna"), ("Blomurna_Ljung", "Blomurna"), ("Pollare_01", "Pollare"), ("Pollare_01_Kedja", "Pollare_Kedja"))
PARK = (("Alg_Brons",) * 2, ("Dalahast",) * 2, *((f"Runsten_0{i}",) * 2 for i in (1, 2, 3)), ("Midsommarstang",) * 2, ("Midsommarstang_Kal",) * 2, *((f"Gardesgard_{n}",) * 2 for n in ("Rak", "Horn", "Grind", "Ande_V", "Ande_H", "Kort")),
        *((f"Rabatt_{n}_{k}", f"Rabatt_{n}") for n in ("Rund", "Rak", "Horn", "Ande") for k in ("Var", "Sommar", "Host")))
s = sys.argv[1] if __name__ == "__main__" else ""
if s == "pre":
    (F / "mats.json").write_text(json.dumps(SLOT), encoding="utf-8")
if s == "in":
    shutil.rmtree(IN, ignore_errors=True)
    material(), texturer(), modeller(), partiklar(), ljud(), prefabar()
    rader = [f'M|{egen(f"{mapp(n)}/SO_{n}.et")}|StaticModelEntity|1|{" ".join(f"{x:.4f}" for x in INFO[m]["bounds"][:3])}|{" ".join(f"{x:.4f}" for x in INFO[m]["bounds"][3:])}'
             for n, m in (("Fontan_01", "Fontan"), ("Fontan_01_Lov", "Fontan"), ("Lommannen", "Lommannen"), ("Lommannen_Sno", "Lommannen"), ("Lommannen_Lag", "Lommannen_Lag"), ("Lommannen_Lag_Sno", "Lommannen_Lag"), *TORGET, *PARK, *STAD)]
    (T / "matt_rader.txt").write_text("\n".join(rader) + "\n", encoding="utf-8")
    (HERE / "info.json").write_text(json.dumps(INFO, indent=1, sort_keys=True), encoding="utf-8")
    fel = kontroll()
if s:
    GF.write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8")
if s == "in" and fel:
    sys.exit(1)
if s == "lagg":
    n = 0
    for f in sorted(IN.rglob("*")):
        if f.is_file():
            m = MOD / f.relative_to(IN)
            if m.exists() and (m.read_bytes() == f.read_bytes() or f.name.endswith((".xob.meta", ".edds.meta"))):
                continue                                                    # .meta för modeller och texturer skrivs om av Workbench
            m.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, m)
            n += 1
    print("lade", n, "filer i mod")
if s:
    print("OK", s)
