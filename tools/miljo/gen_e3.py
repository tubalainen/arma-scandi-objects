r"""Etapp 3 (ärende 17): material, texturkort, modellkort och prefabs för de åtta nya objekten, och inget annat.

    python tools\miljo\gen_e3.py pre     före saga_spel.py: GUID:er och .tmp\miljo\e3spel\mats.json
    python tools\miljo\gen_e3.py in      efter saga_spel.py och saga_tex.py: hela filträdet i .tmp\miljo\in3 och kontroller. Rör inte modden
Vill ha i .tmp\miljo\e3spel: SO_<modell>.fbx och ut_<karta>.json (saga_spel.py), Data\SO_Miljo_*.tif (saga_tex.py).
Med E3_BARA=Gravljus,... tas bara de kartorna med, så att ett objekt kan gå hela vägen först. GUID:erna ligger i samma guids.json som resten av Miljo."""
import json, os, re, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_miljo as g  # noqa: E402
import e3_texter as X  # noqa: E402
gid, egen, ref, ut, mrel, trel, A, P, PP = g.gid, g.egen, g.ref, g.ut, g.mrel, g.trel, g.A, g.P, g.PP
g.F, g.IN = g.T / os.environ.get("E3_FRAN", "e3spel"), g.T / os.environ.get("E3_TILL", "in3")
ET, EM = "EntityPrefabResourceClass", "EMATResourceClass"
KARTOR = ("Gravljus", "Kraftlyktor", "Kummel", "Sjojungfru", "Sjosten", "Minne", "Troll", "Vardkas", "Glasskiosk", "Glassvaror")
BARA = tuple(os.environ.get("E3_BARA", ",".join(KARTOR)).split(","))
assert set(BARA) <= set(KARTOR), BARA
LYSER = ("Gravljus", "Kraftlyktor")                                         # har en _EM-karta
NYA = [*(f"Sg{k}" for k in KARTOR), "SgGlas", "SgSotglas"]
g.SLOT = {**{n: f"SO_Miljo_{n}_{gid(mrel(n))}" for n in NYA}, **{n: g.SLOT[n] for n in ("VxGras", "TorgJarn")}}
STEN, TRA, MET = ("concrete",), ("wood",), ("metal",)
g.YTOR = {"Gravlykta_Jarn": MET, "Gravlykta_Rund": MET, "Gravljus_Vitt": MET, "Gravljus_Rott": MET, **{f"Kraftkrok_{i}": TRA for i in range(1, 6)}, "Kraftlina_Stolpar": TRA, "Kraftlina_Andar": TRA, "Kraftkapp": MET,
          "Kummel": STEN, "Sjojungfru": ("concrete", "metal"), "Sjomansminne": ("concrete", "metal"), "Skogstroll": ("concrete", "wood"), "Vardkas": TRA, "Glasskiosk": ("wood", "metal"), "Glasskiosk_Oppen": TRA, "Glasskiosk_Stangd": TRA}
# lågornas höjd: samma mått som laga() i gravljus.py. Lyktornas platser: LX, HO, SAG och KROKH som i saga_spel.py
LAGA = {"Gravlykta_Jarn": .1275, "Gravlykta_Rund": .063, "Gravljus_Vitt": .105, "Gravljus_Rott": .075}
LX, HO, SAG, LL, KROKH = (-1.86, -1.02, -.06, .92, 1.80), 2.42, .34, 2.6, .60
KAPP = (.322, 1.467)                                                        # lyktans trådögla ovanpå järnkroken: KROK i kraftkapp.py + krokens och trådens radie
RACKVIDD, RACKVIDD_ELD = 40, 260                                            # m: så långt bort lyser ljuskällan


def material():
    basmat = lambda n, extra="": f'MatPBRBasic {{\n BCRMap "{egen(trel(n + "_BCR"))}"\n RoughnessScale 1\n MetalnessScale 1\n NMOMap "{egen(trel(n + "_NMO"))}"\n{extra}}}\n'
    lys = lambda n, lv: f' Emissive 1 1 1 1\n EmissiveLV {lv:g}\n EmissiveMap "{egen(trel(n + "_EM"))}"\n'
    for k in BARA:
        ut(mrel("Sg" + k), basmat("Sg" + k, lys("Sg" + k, -1.25) if k == "Kraftlyktor" else ""), EM)
    genomskin = f' ZWrite 0\n Sort translucent\n CastShadow 0\n SurfaceProperties "{ref("Common/Materials/Game/glass.gamemat")}"\n BlendMode AlphaBlend\n'
    if "Gravljus" in BARA:
        ut(mrel("SgGravljusTand"), basmat("SgGravljus", lys("SgGravljus", -1)), EM)
        ut(mrel("SgSotglas"), f'MatPBRBasic {{\n{genomskin} OpacityMap "{egen(trel("SgSotglas_A"))}"\n BCRMap "{egen(trel("SgSotglas_BCR"))}"\n RoughnessScale 1\n MetalnessScale 0\n}}\n', EM)
    if "Glasskiosk" in BARA:
        ut(mrel("SgGlas"), f'MatPBRBasic {{\n{genomskin} AlphaMul .20\n Color .085 .098 .094 1\n RoughnessScale .16\n MetalnessScale 0\n}}\n', EM)


def texturer():
    TEX = [f"Sg{k}_{q}" for k in BARA for q in ("BCR", "NMO", *(("EM",) if k in LYSER else ()))] + (["SgSotglas_BCR", "SgSotglas_A"] if "Gravljus" in BARA else [])
    D = g.MOD / "Assets/Props/Nordic/Utemiljo/Data"
    mall = {"A": D / "SO_Utemiljo_Flagga_A.edds.meta", "BCR": D / "SO_Utemiljo_LekTra_BCR.edds.meta", "EM": D / "SO_Utemiljo_LekTra_BCR.edds.meta", "NMO": D / "SO_Utemiljo_LekTra_NMO.edds.meta"}
    (g.IN / A / "Data").mkdir(parents=True, exist_ok=True)
    for t in TEX:
        shutil.copyfile(g.F / f"Data/SO_Miljo_{t}.tif", g.IN / A / f"Data/SO_Miljo_{t}.tif")
        m = mall[t.rsplit("_", 1)[1]].read_bytes().decode("utf-8")
        (g.IN / (trel(t) + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{egen(trel(t))}"', m, count=1).encode("utf-8"))


def modeller():
    g.INFO.clear()
    for k in BARA + (("Kraftkapp",) if "Kraftlyktor" in BARA else ()):
        for n, v in json.loads((g.F / f"ut_{k}.json").read_text()).items():
            g.INFO[n] = v
    g.skriv_modeller()


def prefabar():
    bas, skrap, metall, tra, LATT = g.mall()
    har = lambda *k: set(k) <= set(BARA)
    TRA_ = dict(bitar=tra, bitljud="WOOD_PLANK_SMALL", moln="Wood_Medium", brott="BREAK_WOOD_SOLID", zon=LATT)
    LITEN = dict(bitar=skrap(("Assets/Props/Debris/Metal/FragmentMetal_dbr_01.xob",)), bitljud="METAL_LIGHT", moln="Glass_Small", brott="BREAK_GLASS", zon=LATT, stor="SmallDestructible")
    PAPPER = dict(bitar=skrap(("Assets/Props/Debris/Metal/FragmentMetal_dbr_01.xob",)), bitljud="WOOD_PLANK_SMALL", moln="Default_Small", brott="BREAK_WOOD_SOLID", zon=LATT, stor="SmallDestructible")
    pr, pp = lambda n: f"{P}/SO_{n}.et", lambda n: f"{PP}/SO_{n}.et"
    med_barn = lambda t: re.sub(r"(   m_eMaterialSoundType BREAK_\w+\n)", r"   m_bDestroyChildrenWhenDestroyed 1\n\1", t, count=1)

    def med(t, inre, komp=""):
        """Lägger till komponenter och barn sist i en färdig prefab."""
        t = med_barn(t).rstrip()
        assert t.endswith(" }\n}"), t[-20:]
        return t[:-4] + komp + " }\n" + (f" {{\n{inre} }}\n" if inre else "") + "}\n"

    def modell(k, xob, plats=(0, 0, 0), kropp=False, komp=""):
        """Barn med egen modell. kropp: modellen har egen kollision."""
        rb = f'    RigidBody "{{{gid("rb:" + k)}}}" {{\n     ModelGeometry 1\n     Static 1\n    }}\n' if kropp else ""
        return (f'  GenericEntity {{\n   ID "{gid("id:" + k)}"\n   components {{\n    MeshObject "{{{gid("mo:" + k)}}}" {{\n     Object "{egen(f"{A}/SO_{xob}.xob")}"\n    }}\n{rb}{komp}    Hierarchy "{{{gid("hi:" + k)}}}" {{\n    }}\n   }}\n'
                f'   coords {" ".join(f"{x:g}" for x in plats)}\n  }}\n')

    def foremal(k, rel, plats, vrid=0):
        return f'  StaticModelEntity : "{egen(rel)}" {{\n   ID "{gid("id:" + k)}"\n   components {{\n    Hierarchy "{{{gid("hi:" + k)}}}" {{\n    }}\n   }}\n   coords {" ".join(f"{x:g}" for x in plats)}\n' + (f"   angles 0 {vrid:g} 0\n" if vrid else "") + "  }\n"

    def effekt(k, ptc, plats):
        return f'  ParticleEffectEntity : "{ref("Prefabs/Particles/EnvironmentParticle_Base.et")}" {{\n   ID "{gid("id:" + k)}"\n   coords {" ".join(f"{x:g}" for x in plats)}\n   UseFrameEvent 1\n   EffectPath "{ref(ptc)}"\n  }}\n'

    def ljus(k, plats, lv, radie, farg):
        """Bara en ljuskälla utan skugga. Ingen gatlyktekomponent och inget eget i nätverket, så att trettio ljus inte kostar något på servern."""
        return (f'  LightEntity {{\n   ID "{gid("id:" + k)}"\n   components {{\n    Hierarchy "{{{gid("hi:" + k)}}}" {{\n    }}\n   }}\n   coords {" ".join(f"{x:g}" for x in plats)}\n'
                f'   Color {farg} 1\n   LV {lv:g}\n   CastShadow 0\n   ClipEV -10\n   Type Point\n   Radius {radie:g}\n   NearPlane 0.02\n   LensFlareType Disabled\n  }}\n')

    def rackvidd(k, m):
        return f'  SO_LightRangeComponent "{{{gid("lr:" + k)}}}" {{\n   m_fRange {m:g}\n  }}\n'

    VARM = "1 0.62 0.30"
    if har("Gravljus"):
        for n, h in LAGA.items():
            b = bas(n, 60, **LITEN).replace("m_vOffsetPosition 0 1 0", "m_vOffsetPosition 0 0.1 0")
            ut(pp(n), b, ET)
            byt = f'   Materials {{\n    MaterialAssignClass "{{{gid("tand:" + n)}}}" {{\n     SourceMaterial "{g.SLOT["SgGravljus"]}"\n     AssignedMaterial "{egen(mrel("SgGravljusTand"))}"\n    }}\n   }}\n'
            obj = f'   Object "{egen(f"{A}/SO_{n}.xob")}"\n'
            assert b.count(obj) == 1
            ut(pp(n + "_Tand"), med(b.replace(obj, obj + byt), effekt("laga:" + n, "Particles/Enviroment/Lamp_fire_small.ptc", (0, h, 0)) + ljus("ljus:" + n, (0, h + .03, 0), .5, 2.2, VARM), rackvidd(n, RACKVIDD)), ET)
    if har("Kraftlyktor"):
        for i in range(1, 6):
            gunga = f'    SO_LanternSwayComponent "{{{gid(f"sw:{i}")}}}" {{\n    }}\n'
            n = f"Kraftlykta_{i}"
            ut(pr(f"Kraftlykta_Hang_{i}"), med(bas(f"Kraftkrok_{i}", 40, **PAPPER), modell("papp:" + n, n, (0, KROKH, 0), komp=gunga) + ljus("ljus:" + n, (0, KROKH - .30, 0), 1, 3, "1 0.70 0.42"), rackvidd(n, RACKVIDD)), ET)
            ut(pr(n), med(bas("Kraftkapp", 60, bitar=metall, bitljud="METAL_LIGHT", moln="Metal_Medium", brott="BREAK_METAL", zon=LATT, stor="SmallDestructible"), foremal(f"kapp:{i}", pr(f"Kraftlykta_Hang_{i}"), (KAPP[0], KAPP[1] - KROKH, 0))), ET)      # en lös lykta hänger i en järnkrok, aldrig fritt i luften
        hang = lambda k: "".join(foremal(f"{k}:l{i}", pr(f"Kraftlykta_Hang_{i + 1}"), (-x, HO - SAG * (1 - (x / LL) ** 2) - KROKH, 0)) for i, x in enumerate(LX))
        ut(pr("Kraftlyktor"), med(bas("Kraftlina_Stolpar", 900, **TRA_), modell("lina:stolpar", "Kraftlina") + hang("stolpar")), ET)
        ut(pr("Kraftlyktor_Lina"), med(bas("Kraftlina_Andar", 200, **{**TRA_, "moln": "Wood_Small", "stor": "MediumDestructible"}), modell("lina:fri", "Kraftlina") + hang("fri")), ET)
    if har("Kummel"):
        ut(pr("Kummel"), bas("Kummel", 7000), ET)
    if har("Sjojungfru", "Sjosten"):
        ut(pr("Sjojungfru"), med(bas("Sjojungfru", 6000), modell("sjo:figur", "Sjojungfru_Figur")), ET)
    if har("Minne"):
        ut(pr("Sjomansminne"), bas("Sjomansminne", 6000), ET)
    if har("Troll"):
        ut(pr("Skogstroll"), bas("Skogstroll", 6000, **{**TRA_, "moln": "Wood_Large"}), ET)
    if har("Vardkas"):
        ved = bas("Vardkas", 2500, **{**TRA_, "moln": "Wood_Large"})
        ut(pr("Vardkas"), ved, ET)
        E, AMM = "Particles/Enviroment/", "Particles/Logistics/Fire/Ammunition_Fire/Ammunition_Fire_"
        eld = "".join(effekt(f"eld:fot{i}", E + "Campfire_medium_normal.ptc", p) for i, p in enumerate(((.75, .25, .55), (-.80, .25, .45), (.05, .25, -.90))))
        eld += effekt("eld:mitt", AMM + "Medium.ptc", (0, 1.2, 0)) + effekt("eld:rok", E + "Smoke_Smokestack_Medium.ptc", (0, 4.4, 0))      # storlekarna väljs bredvid varandra i Workbench
        ljud = (f'  GenericEntity {{\n   ID "{gid("id:eld:ljud")}"\n   components {{\n    SO_SoundFollowComponent "{{{gid("sf:eld")}}}" {{\n     m_rSound "{ref("Sounds/Compositions/Misc/Campfire/Compositions_Campfire.acp")}"\n     m_sEvent "SOUND_CAMPFIRE_LP"\n    }}\n'
                f'    Hierarchy "{{{gid("hi:eld:ljud")}}}" {{\n    }}\n   }}\n   coords 0 1 0\n  }}\n')
        ut(pr("Vardkas_Brinner"), med(ved, eld + ljud + ljus("eld:ljus", (0, 3.2, 0), 6, 22, "1 0.50 0.20"), rackvidd("eld", RACKVIDD_ELD)), ET)
    if har("Glasskiosk", "Glassvaror"):
        for n, lucka in (("Glasskiosk", "Glasskiosk_Oppen"), ("Glasskiosk_Stangd", "Glasskiosk_Stangd")):
            ut(pr(n), med(bas("Glasskiosk", 6000, **{**TRA_, "moln": "Wood_Large"}), modell("kiosk:" + n, lucka, kropp=True) + modell("varor:" + n, "Glasskiosk_Varor")), ET)


def kontroll():
    fel, egna = [], {k: v for k, v in g.G.items() if ":" not in k and "/" in k}
    filer = [f for f in g.IN.rglob("*") if f.suffix in (".et", ".emat", ".meta")]
    for f in filer:
        t = f.read_text(encoding="utf-8")
        if t.count("{") != t.count("}"):
            fel.append(f"{f.name}: klamrar")
        ids = re.findall(r'\bID "([0-9A-F]{16})"', t)
        if len(ids) != len(set(ids)):
            fel.append(f"{f.name}: samma ID två gånger")
        if f.suffix == ".et":                                               # ett barn utan Hierarchy blir kvar i luften när objektet flyttas eller tas bort (grundobjekten har ingen)
            fel += [f"{f.name}: barn utan Hierarchy" for b in re.findall(r"\n  (?=\w).*?\{\n(.*?)\n  \}", t[t.find("\n {\n"):] if "\n {\n" in t else "", re.S) if "Hierarchy" not in b and "EffectPath" not in b]
        for q, p in re.findall(r'"\{([0-9A-F]{16})\}([^"]+)"', t):
            finns = lambda rot: (rot / p).exists() or p.endswith((".edds", ".xob")) and (rot / (p + ".meta")).exists()
            if not (g.R[p] == q if p in g.R else egna.get(p) == q and (finns(g.IN) or finns(g.MOD))):
                fel.append(f"{f.name}: {{{q}}}{p}")
    if len(set(g.G.values())) != len(g.G):
        fel.append("dubbla GUID")
    for n, v in g.INFO.items():
        fel += [f"{n}: material {s}" for s in v["mats"] if s not in g.SLOT.values()]
    byggda = {f.stem for f in filer if f.suffix == ".et"}
    if set(BARA) == set(KARTOR):                                            # allt i listan ska finnas, och tvärtom
        fel += [f"saknas: {n}" for n in {**X.STRUCTURES, **X.PROPS} if n not in byggda] + [f"inget namn: {n}" for n in byggda if n not in {**X.STRUCTURES, **X.PROPS} and "_Hang_" not in n]
    for n in X.PROPS:
        if n in byggda and not (g.IN / PP / f"{n}.et").exists():
            fel.append(f"fel mapp: {n}")
    print("KONTROLL", "FEL" if fel else "OK", len(filer), "filer", len(byggda), "prefabs", *sorted(set(fel))[:25], sep="\n  ")
    return fel


if __name__ == "__main__":
    fel, s = [], sys.argv[1]
    if s == "pre":
        g.F.mkdir(parents=True, exist_ok=True)
        (g.F / "mats.json").write_text(json.dumps(g.SLOT), encoding="utf-8")
    elif s == "in":
        shutil.rmtree(g.IN, ignore_errors=True)
        material(), texturer(), modeller(), prefabar()
        fel = kontroll()
    else:
        sys.exit("pre eller in")
    if "E3_FRAN" not in os.environ:                                         # torrprovet ska inte dela ut GUID:er på riktigt
        g.GF.write_text(json.dumps(g.G, indent=1, sort_keys=True), encoding="utf-8")
    sys.exit(1 if fel else 0)
