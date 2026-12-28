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
from mil_mat import MAT  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MOD, T = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/miljo"
IN, F = T / "in", T / "fbx"
A, P = "Assets/Structures/Cultural/Nordic/Miljo", "Prefabs/Structures/Cultural/Nordic/Miljo"
GF = HERE / "guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
egen = lambda r: f"{{{gid(r)}}}{r}"
TEX = [f"Lom{n}_{k}" for n in ("Brons", "BronsSno", "Berg", "BergSno", "Skylt") for k in ("BCR", "NMO")]
TEXMAT = {"LomBrons": "LomBrons", "LomBronsSno": "LomBronsSno", "LomBerg": "LomBerg", "LomBergSno": "LomBergSno", "LomSkylt": "LomSkylt"}
mrel = lambda n: f"{A}/Data/SO_Miljo_{n}.emat"
trel = lambda t: f"{A}/Data/SO_Miljo_{t}.edds"
ALLA = [*MAT, "FontVatten", "FontStrale", *TEXMAT]
SLOT = {n: f"SO_Miljo_{n}_{gid(mrel(n))}" for n in ALLA}
PTC, ACP = "Particles/Nordic/SO_Fontan.ptc", "Sounds/Nordic/SO_Fontan.acp"
R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
ref = lambda p: f"{{{R[p]}}}{p}"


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
    brus = ref("Assets/_SharedData/Noises/ST_PerlinNoise_02_NMO.edds")
    for n, farg, alfa, stravt, npow, ti in (("FontVatten", ".050 .062 .050", .60, .04, .09, 1.5), ("FontStrale", ".42 .47 .50", .32, .15, .3, 3)):
        ut(mrel(n), f'MatPBRBasic {{\n ZWrite 0\n Sort translucent\n CastShadow 0\n SurfaceProperties "{ref("Common/Materials/Game/Core/default.gamemat")}"\n BlendMode AlphaBlend\n AlphaMul {alfa:g}\n Color {farg} 1\n RoughnessScale {stravt:g}\n MetalnessScale 0\n NormalPower {npow}\n NMOMap "{brus}"\n'
           f' GlobalMapsUVTransform MatUVTransform "{{{gid("uvg:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n}}\n', "EMATResourceClass")


def texturer():
    mall = {"BCR": MOD / "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_LekTra_BCR.edds.meta", "NMO": MOD / "Assets/Props/Nordic/Utemiljo/Data/SO_Utemiljo_LekTra_NMO.edds.meta"}
    for t in TEX:
        (IN / A / "Data").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(F / f"Data/SO_Miljo_{t}.tif", IN / A / f"Data/SO_Miljo_{t}.tif")
        m = mall[t[-3:]].read_bytes().decode("utf-8")
        (IN / (trel(t) + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{egen(trel(t))}"', m, count=1).encode("utf-8"))


INFO = {}


def modeller():
    for f in ("ut.json", "ut_export.json"):
        INFO.update(json.loads((F / f).read_text()))
    for n, v in INFO.items():
        rel = f"{A}/SO_{n}.xob"
        shutil.copyfile(F / f"SO_{n}.fbx", IN / A / f"SO_{n}.fbx")
        inv = {s: k for k, s in SLOT.items()}
        rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{inv[s]}")}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{egen(mrel(inv[s]))}"\n    }}\n' for s in v["mats"])
        geo = "".join(f'    GeometryParam UTM_{n}{s} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n      "{{1A05231C3FD1627A}}Common/Materials/Game/concrete.gamemat"\n      "{{CE9253778DD8FBDE}}Common/Materials/Game/metal.gamemat"\n     }}\n     Mass 0\n     Margin 0\n    }}\n' for s, l in (("", "Building"), ("_FireGeo", "FireGeo"))) if v["col"] else ""
        t = f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {n} {{\n    }}\n   }}\n' + (f"   GeometryParams {{\n{geo}   }}\n" if geo else "") + "  }\n" + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")) + " }\n}\n"
        (IN / (rel + ".meta")).write_text(t, encoding="utf-8", newline="\n")


def partiklar():
    lag = json.loads((F / "fontan_lage.json").read_text())["lag"]
    ut_ = []
    kurva = lambda *k: " ".join(f"{x:g}" for x in k)

    def e(namn, **k):
        ut_.append(f"  EmitterDef {namn} {{\n" + "".join(f"   {a} {{\n    {v}\n   }}\n" if a in ("Color", "Alpha", "Size", "AlphaMast") else f"   {a} {v}\n" for a, v in k.items()) + "  }\n")
    spl = [ref(f"Particles/_Materials/Fluid/Water_Base_Splash_0{i}.emat") for i in (4, 5)]
    ring = ref("Particles/_Materials/Solid/Ring_Base_01.emat")
    for i, (r, y0, y1, v, a) in enumerate(lag):
        rl = r + v * math.sqrt(2 * (y0 - y1) / 9.81)
        p = f"{rl * math.sin(a):.3f} {y1 + .015:.3f} {rl * math.cos(a):.3f}"
        nere = y1 < 1
        e(f"Plask_{i}", ConeAngle="360 0 38", MaxNum=16, BirthRate=22 if nere else 12, Offset=p, LodMin=0, LodMax=1, Material=f'"{spl[i % 2]}"', SizeMultiplier=.13 if nere else .07, SizeRND=.05, RotRND=30, RandomRotDir=1, RandomAngle=1,
          FlipU="Random", Velocity=.95 if nere else .55, VelocityRND=.3, AirResistance=1, GravityMultiply=1, Lifetime=.34 if nere else .24, LifetimeRND=.06, Alpha=kurva(0, 0, .12, .5, .6, .35, 1, 0), Size=kurva(0, .35, 1, 1))
        e(f"Ring_{i}", ConeAngle="360 0 0", MaxNum=6, BirthRate=2.4, BirthRateRND=.6, Angles="90 0 0", Offset=p, LodMin=0, LodMax=0, Material=f'"{ring}"', SizeMultiplier=.55 if nere else .28, SizeRND=.1, BillboardingType="None", Velocity=0, GravityMultiply=0,
          Lifetime=1.1, Color=kurva(0, .16, .17, .17, 1, .1, .1, .1), Alpha=kurva(0, 0, .15, .22, 1, 0), Size=kurva(0, .12, 1, 1))
    e("Topp", ConeAngle="360 0 9", MaxNum=40, BirthRate=55, Offset="0 2.36 0", LodMin=0, LodMax=1, Material=f'"{spl[0]}"', SizeMultiplier=.075, SizeRND=.03, RotRND=40, RandomRotDir=1, RandomAngle=1, FlipU="Random",
      Velocity=1.9, VelocityRND=.35, GravityMultiply=1, Lifetime=.46, Alpha=kurva(0, 0, .1, .5, .7, .35, 1, 0), Size=kurva(0, .5, 1, 1))
    ut(PTC, "EffectDef {\n Version 2\n Emitters {\n" + "".join(ut_) + " }\n}\n", "PTCResourceClass")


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


def prefabar():
    bas = lambda xob, halsa, extra="": f'''StaticModelEntity : "{ref("Prefabs/Structures/Cultural/Statues/Statue_base.et")}" {{
 ID "56ACD1C4DB91DB10"
 components {{
  MeshObject "{{56ACD1C4DC78C87B}}" {{
   Object "{egen(f"{A}/SO_{xob}.xob")}"
   ClutterOccluder 1
   ClutterOccluderClipPlane 1
  }}
  RigidBody "{{56ACD1C4D3E9DDF0}}" {{
   ResponseIndex "LargeDestructible"
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructionMultiPhaseComponent "{{616277EFC20B4829}}" : "{{76DA308CC9E2AB84}}Prefabs/Props/Core/DestructionMultiPhase_Base.ct" {{
   Enabled 1
   "Additional hit zones" {{
    SCR_HitZone Default : "{{53034A066A6C7989}}Configs/Destruction/MultiphaseDestruction/HitZone/HitZone_BrickWall.conf" {{
     "Kinetic multiplier" 1
    }}
   }}
   m_fBaseHealth {halsa}
   m_DestroySpawnObjects {{
    SCR_DebrisSpawnable "{{{gid("deb:" + xob)}}}" {{
     m_vOffsetPosition 0 1 0
     m_ModelPrefabs {{
      "{ref("Assets/Props/Debris/Concrete/FragmentConcrete_dbr_01.xob")}" "{ref("Assets/Props/Debris/Concrete/FragmentConcrete_dbr_02.xob")}" "{ref("Assets/Props/Debris/Concrete/FragmentConcrete_dbr_03.xob")}" "{ref("Assets/Props/Debris/Concrete/FragmentConcrete_dbr_04.xob")}" "{ref("Assets/Props/Debris/Concrete/FragmentConcrete_dbr_02.xob")}"
     }}
     m_fMass 2
     m_fRandomVelocityLinear 2
     m_eMaterialSoundType ROCK_SMALL
    }}
    SCR_ParticleSpawnable "{{{gid("par:" + xob)}}}" {{
     m_Particle "{{BAD5F1D312113A1F}}Particles/Props/Dest_Prop_Stone_Medium.ptc"
    }}
   }}
   m_eMaterialSoundType BREAK_ROCK
  }}
  RplComponent "{{616277EFC09BF41F}}" : "{{3B686EF5E3C610B9}}Prefabs/Props/Core/DestructionMultiPhase_Rpl_Base.ct" {{
   Enabled 1
  }}
{extra} }}
}}
'''
    pr = lambda n: f"{P}/SO_{n}.et"
    karta = f'  SCR_MapDescriptorComponent "{{{gid("karta")}}}" {{\n   MainType Fountain\n  }}\n'
    ut(pr("Fontan_01_Torr"), bas("Fontan", 4000, karta), "EntityPrefabResourceClass")

    def barn(n, xob, k):
        return f'  GenericEntity {{\n   ID "{gid(f"id:{n}:{k}")}"\n   components {{\n    MeshObject "{{{gid(f"mo:{n}:{k}")}}}" {{\n     Object "{egen(f"{A}/SO_{xob}.xob")}"\n    }}\n    Hierarchy "{{{gid(f"hi:{n}:{k}")}}}" {{\n    }}\n   }}\n   coords 0 0 0\n  }}\n'
    arv = lambda n, inre: f'StaticModelEntity : "{egen(pr("Fontan_01_Torr"))}" {{\n ID "56ACD1C4DB91DB10"\n {{\n{inre} }}\n}}\n'
    effekt = (f'  ParticleEffectEntity : "{ref("Prefabs/Particles/EnvironmentParticle_Base.et")}" {{\n   ID "{gid("id:effekt")}"\n   coords 0 0 0\n   UseFrameEvent 1\n   EffectPath "{egen(PTC)}"\n  }}\n'
              f'  GenericEntity : "{ref("Prefabs/Sounds/Sources/SoundSource_Base.et")}" {{\n   ID "{gid("id:ljud")}"\n   components {{\n    StaticSoundComponent "{{56B7086A4B90F246}}" {{\n     Filenames {{\n      "{egen(ACP)}"\n     }}\n    }}\n'
              f'    Hierarchy "{{{gid("hi:ljud")}}}" {{\n    }}\n   }}\n   coords 0 .8 0\n  }}\n')
    ut(pr("Fontan_01"), arv("Fontan_01", barn("Fontan_01", "Fontan_Vatten", "vatten") + effekt), "EntityPrefabResourceClass")
    ut(pr("Fontan_01_Lov"), arv("Fontan_01_Lov", barn("Fontan_01_Lov", "Fontan_Lov", "lov")), "EntityPrefabResourceClass")
    for n in ("Lommannen", "Lommannen_Lag"):
        ut(pr(n), bas(n, 4000), "EntityPrefabResourceClass")
        rad = "".join(f'    MaterialAssignClass "{{{gid(f"sno:{n}:{m}")}}}" {{\n     SourceMaterial "{SLOT[m]}"\n     AssignedMaterial "{egen(mrel(m + "Sno"))}"\n    }}\n' for m in ("LomBrons", "LomBerg"))
        ut(pr(n + "_Sno"), f'StaticModelEntity : "{egen(pr(n))}" {{\n ID "56ACD1C4DB91DB10"\n components {{\n  MeshObject "{{56ACD1C4DC78C87B}}" {{\n   Materials {{\n{rad}   }}\n  }}\n }}\n}}\n', "EntityPrefabResourceClass")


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


s = sys.argv[1]
if s == "pre":
    (F / "mats.json").write_text(json.dumps(SLOT), encoding="utf-8")
if s == "in":
    shutil.rmtree(IN, ignore_errors=True)
    material(), texturer(), modeller(), partiklar(), ljud(), prefabar()
    rader = [f'M|{egen(f"{P}/SO_{n}.et")}|StaticModelEntity|1|{" ".join(f"{x:.4f}" for x in INFO[m]["bounds"][:3])}|{" ".join(f"{x:.4f}" for x in INFO[m]["bounds"][3:])}'
             for n, m in (("Fontan_01", "Fontan"), ("Fontan_01_Lov", "Fontan"), ("Lommannen", "Lommannen"), ("Lommannen_Sno", "Lommannen"), ("Lommannen_Lag", "Lommannen_Lag"), ("Lommannen_Lag_Sno", "Lommannen_Lag"))]
    (T / "matt_rader.txt").write_text("\n".join(rader) + "\n", encoding="utf-8")
    (HERE / "info.json").write_text(json.dumps(INFO, indent=1, sort_keys=True), encoding="utf-8")
    fel = kontroll()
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
print("OK", *sys.argv[1:2])
