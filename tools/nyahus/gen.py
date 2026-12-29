r"""De nya hustyperna: alla spelfiler utom .xob/.edds, som Workbench bygger. Skriver bara i .tmp\nyahus\spel\<hus>\in, aldrig i mod\.

    python tools\nyahus\gen.py brand      efter tex, pre och bygg; kör också kontrollerna
Husen ärver spelets *_base (stomme, dörrar, fönster, rivning) och kläs om med egna barn. Det som är eget för varje hus ligger i <hus>\spel.py."""
import importlib, json, os, re, secrets, shutil, sys
from fnmatch import fnmatch
from pathlib import Path
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT.parent / "workbench-api-baseline/tools"), str(HERE), str(ROOT / "tools/butik"), str(ROOT / "tools/objektlista"), str(ROOT / "tools/ljus")]
import math
import dampa, hier, rdb, wb  # noqa: E401,E402
from PIL import Image  # noqa: E402
import vanilj as V  # noqa: E402
MOD, T = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/nyahus"; F, TEX = T / "fbx", T / "in"
R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
imod = lambda rel: re.search(r'Name "([^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig"))[1]
van = lambda rel: V.data(rel).decode("utf-8").replace("\r", "")
EP = "EntityPrefabResourceClass"
f3 = lambda v: " ".join(f"{x:.3f}".rstrip("0").rstrip(".") if abs(x) > 5e-4 else "0" for x in v)
MAPP = {"Bst": "brand", "Stad": "stad", "Nat": "nat", "Fyr": "fyr", "Verk": "verkstad", "Jakt": "jakt"}
YTOR = {}                                                                            # materialets hela tabell: Bst_tegel -> rad
STYRKA, GUIDS = {}, {}
for pre, d in MAPP.items():
    s = importlib.util.spec_from_file_location("m_" + d, HERE / d / "mat.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    YTOR.update({f"{pre}_{n}": v for n, v in m.MAT.items()}); STYRKA.update({f"{pre}_{n}": v for n, v in getattr(m, "STYRKA", {}).items()})
    GUIDS.update({k: v for k, v in json.loads((HERE / d / "guids.json").read_text()).items()})
ANDRAS = {k: v for k, v in GUIDS.items() if k.startswith(("Prefabs/", "Assets/"))}                  # filer hos de andra hustyperna
ALLT = {}
for f in sorted(F.glob("info*.json"), key=os.path.getmtime): ALLT.update(json.loads(f.read_text()))


def ref(p):
    """Referens till en fil i spelet eller i modden."""
    return f"{{{R[p]}}}{p}" if p in R else imod(p)


INOMHUS = ("Bst_puts", "Bst_element", "Stad_ptapet", "Fyr_finne", "Nat_ninne", "Nat_nskap", "Verk_vinne", "Verk_vslat")


def dov(c, tx):
    """Utomhusytor lika ljusa som spelets: puts ligger på 0,13-0,24 och det vitaste på 0,24-0,33 (textur gånger färg). Mörka ytor lämnas."""
    m = dampa.medel(tx + "_BCR.edds"); L = sum(a * b * w for a, b, w in zip(c, m, dampa.LUM)); f = (.15 + .10 * (1 - math.exp(-(L - .15) / .10))) / L if L > .15 else 1; return tuple(x * f for x in c)


class Hus:
    """Allt för ett hus. c = <hus>/spel.py."""

    def __init__(s, namn):
        s.namn, s.H = namn, HERE / namn; sys.path.insert(0, str(s.H)); s.c = c = importlib.import_module("spel"); s.plan = getattr(c, "plan", None)
        s.pre, s.A, s.P, s.IN = c.PRE, c.A, c.P, T / f"spel/{namn}/in"; s.GF = s.H / "guids.json"; s.G = json.loads(s.GF.read_text()); s.SLOT = json.loads((F / "mats.json").read_text())
        s.INFO = {k[len(s.pre) + 1:]: v for k, v in ALLT.items() if k.startswith(s.pre + "_") and (F / f"SO_{k}.fbx").exists() and not any(fnmatch(k, f"{s.pre}_{b}") for b in getattr(c, "EJ", ()))}; s.MATT = {}

    gid = lambda s, k: s.G.setdefault(k, secrets.token_hex(8).upper())
    egen = lambda s, r: f"{{{s.gid(r)}}}{r}"
    prel = lambda s, n: f"{s.P}/Delar/SO_{s.pre}_{n}.et"
    xob = lambda s, n: s.egen(f"{s.A}/SO_{s.pre}_{n}.xob")

    def ut(s, rel, text, klass=EP):
        f = s.IN / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding="utf-8", newline="\n")
        rows = "".join(f"  {klass} {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")))
        (s.IN / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{s.egen(rel)}"\n Configurations {{\n{rows} }}\n}}\n', encoding="utf-8", newline="\n"); return s.egen(rel)

    # ------------------------------------------------------------ material och texturer
    def matref(s, slot):
        """slot 'SO_Bst_tegel_GUID' -> vårt material, förskolans eller spelets."""
        k = slot[3:].rsplit("_", 1)[0]
        if k.startswith("Fsk_"): return imod(f"Assets/Props/Nordic/Forskola/Data/SO_{k}.emat")
        if k.endswith("_glas"): return ref("Assets/Structures/BuildingsParts/Windows/Data/window_glass.emat")
        s.anv.add(k); rel = next(r for r in GUIDS if r.endswith(f"/SO_{k}.emat")); return f"{{{GUIDS[rel]}}}{rel}"

    def texref(s, stam, k):
        """Vår textur ligger hos huset den hör till: SO_Bst_ i brandstationens mapp och så vidare."""
        if stam.startswith("Fsk_"): return imod(f"Assets/Props/Nordic/Forskola/Data/SO_{stam}_{k}.edds")
        rel = f"{s.hemma(stam)}/Data/SO_{stam}_{k}.edds"; f = TEX / f"SO_{stam}_{k}.tif"
        if not f.exists(): return None
        gf = s.G if rel.startswith(s.A) else GEM; g = gf.setdefault(rel, GUIDS.get(rel) or GEM.get(rel) or secrets.token_hex(8).upper()); s.tex.add((rel, f, g)); return f"{{{g}}}{rel}"

    def hemma(s, stam):
        k = stam.split("_")[0]; return next(r for r in GUIDS if f"/SO_{k}_" in r).split("/Data/")[0]

    def material(s):
        for k in sorted(s.anv):
            tx, c, ti, ro, me, yta = YTOR[k]; rel = next(r for r in GUIDS if r.endswith(f"/SO_{k}.emat")); s.G.setdefault(rel, GUIDS[rel]) if rel.startswith(s.A) else GEM.setdefault(rel, GUIDS[rel])
            fr = lambda c, m=1: " ".join(f"{x * m:.4g}" for x in c) + " 1"
            if k.endswith("_lyse"): t = f"MatPBRBasic {{\n Color {fr(c)}\n Emissive 1 .93 .80 1\n EmissiveLV 4\n RoughnessScale .6\n MetalnessScale 0\n}}\n"
            elif tx is None: t = f"MatPBRBasic {{\n Color {fr(c)}\n RoughnessScale {ro:g}\n MetalnessScale {me:g}\n}}\n"
            elif tx.startswith("Assets/"):
                c = c if k in INOMHUS or c is None else dov(c, tx); t = f'MatPBRMulti {{\n Color_1 {fr(c or (1, 1, 1))}\n BCR_1 "{ref(tx + "_BCR.edds")}"\n NMO_1 "{ref(tx + "_NMO.edds")}"\n UVTransform_1 MatUVTransform "{{{s.gid("uvt:" + k)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n Roughness_1 {ro:g}\n Metalness_1 {me:g}\n}}\n'
            elif (a := s.texref(tx, "A")): t = f'MatPBRDecal {{\n Color .62 .62 .62 1\n AlphaTest 0.02\n AlphaMul {STYRKA.get(k, 1):g}\n BlendMode AlphaBlend\n MetalnessScale 0\n BCRMap "{s.texref(tx, "BCR")}"\n OpacityMap "{a}"\n GBufferRoughness 1\n}}\n'      # slitage
            else: n = s.texref(tx, "NMO"); t = f'MatPBRBasic {{\n Color {fr(c or (1, 1, 1), .62)}\n BCRMap "{s.texref(tx, "BCR")}"\n RoughnessScale {ro:g}\n MetalnessScale {me:g}\n' + (f' NMOMap "{n}"\n' if n else "") + "}\n"                                          # inget kritvitt; spelets vitaste ytor ligger på 0,24-0,33
            g = GUIDS[rel]; f = s.IN / rel; sp = s.G.get(rel); s.G[rel] = g; s.ut(rel, t, "EMATResourceClass")
            if sp is None: s.G.pop(rel); s.lan[rel] = g

    def texturer(s):
        U = MOD / "Assets/Props/Nordic/Utemiljo/Data"; mall = {k: (U / f"SO_Utemiljo_LekTra_{k}.edds.meta").read_bytes().decode("utf-8") for k in ("BCR", "NMO")}; mall["A"] = (MOD / "Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_KlotterB_A.edds.meta").read_bytes().decode("utf-8")
        for rel, f, g in sorted(s.tex):
            m = s.IN / rel; m.parent.mkdir(parents=True, exist_ok=True); t = m.with_suffix(".tif"); Image.open(f).convert("RGB").save(t) if f.stem.endswith("_A") else shutil.copy2(f, t); s.lan[rel] = g                      # Workbench läser inte TIFF med en kanal
            (s.IN / (rel + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{{{g}}}{rel}"', mall[f.stem.rsplit("_", 1)[1]], count=1).encode("utf-8"))

    def arv(s, rel, far, p):
        """Spelets material med andra värden."""
        return s.ut(rel, f'{re.match(r"(\w+)", van(far))[1]} : "{ref(far)}" {{\n' + "".join(f" {a} {b}\n" for a, b in p.items()) + "}\n", "EMATResourceClass")

    # ------------------------------------------------------------ modeller och delar
    def modeller(s):
        for n, v in s.INFO.items():
            k = f"{s.pre}_{n}"; rel = f"{s.A}/SO_{k}.xob"; (s.IN / s.A).mkdir(parents=True, exist_ok=True); shutil.copyfile(F / f"SO_{k}.fbx", s.IN / s.A / f"SO_{k}.fbx")
            rad = "".join(f'    MaterialAssignClass "{{{s.gid(f"ma:{n}:{m.rsplit("_", 1)[0]}")}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{s.matref(m)}"\n    }}\n' for m in v["mats"])
            ytor = "".join(f'      "{ref(f"Common/Materials/Game/{y}.gamemat")}"\n' for y in v["yta"])
            geo = "".join(f'    GeometryParam UTM_{k}{a} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n{ytor}     }}\n     Mass 0\n     Margin 0\n    }}\n' for a, l in (("", "Building"), ("_FireGeo", "FireGeo"))) if v["col"] else ""
            t = f'MetaFileClass {{\n Name "{s.egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {k} {{\n    }}\n   }}\n' + (f"   GeometryParams {{\n{geo}   }}\n" if geo else "") + "  }\n" + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in ("XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")) + " }\n}\n"
            (s.IN / (rel + ".meta")).write_text(t, encoding="utf-8", newline="\n")

    def prefabar(s):
        skrap = lambda L: " ".join(f'"{ref(x)}"' for x in L); PL = "Assets/Props/Furniture/Table_01/dst/Table_01_dst_0"
        tra, metall = skrap(f"{PL}{i}.xob" for i in (3, 4, 5, 2, 1)), skrap(f"Assets/Props/Debris/Metal/FragmentMetal_dbr_0{i}.xob" for i in (1, 2, 3, 1))
        for n, v in sorted(s.INFO.items()):
            stomme = len(v["tris"]) == 3                                             # husets egna delar har tre nivåer, lösa saker fyra
            if n in getattr(s.c, "BLAD", ()): continue
            if not v["col"] or stomme:
                lod = "160 30 6 1 1" if n.startswith("Fasad") else "14 5 2 1 1" if stomme else "5 2 1.5 1 1 1"
                rb = f'  RigidBody "{{{s.gid("rb:" + n)}}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n' if v["col"] else ""
                s.ut(s.prel(n), f'GenericEntity {{\n ID "{s.gid("root:" + n)}"\n components {{\n  MeshObject "{{{s.gid("mo:" + n)}}}" {{\n   Object "{s.xob(n)}"\n   LODFactors {{\n    {lod}\n   }}\n  }}\n{rb}  Hierarchy "{{{s.gid("hi:" + n)}}}" {{\n  }}\n }}\n}}\n')
            else: m = v["yta"] == ["metal"]; s.ut(s.prel(n), s.forstorbar(n, s.xob(n), 600 if v["bounds"][4] < 1.3 else 2000, metall if m else tra, m))

    def forstorbar(s, k, xob, halsa, bitar, metall):
        return f'''GenericEntity : "{ref("Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et")}" {{
 ID "{s.gid("root:" + k)}"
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
    SCR_HitZone Default : "{ref("Configs/Destruction/MultiphaseDestruction/HitZone/HitZone_Wood_Planks.conf")}" {{
    }}
   }}
   m_fBaseHealth {halsa}
   m_bPassDamageToChildren 1
   m_DestroySpawnObjects {{
    SCR_DebrisSpawnable "{{{s.gid("deb:" + k)}}}" : "{ref("Configs/Destruction/MultiphaseDestruction/FX_Debris/FX_Debris_Wood_Planks_Small.conf")}" {{
     m_ModelPrefabs {{
      {bitar}
     }}
     m_eMaterialSoundType {"METAL_LIGHT" if metall else "WOOD_PLANK_SMALL"}
    }}
    SCR_ParticleSpawnable "{{{s.gid("par:" + k)}}}" {{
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

    def ljus(s, namn, radie, lv=(10.4, 5.7)):
        """Bara ljuset, utan armatur. SO_LampComponent följer dygnet: samma styrka som är lagom på dagen bländar på natten."""
        return s.ut(s.prel(namn), f'LightEntity : "{ref("Prefabs/Structures/Core/Lamp_LightEntity_base.et")}" {{\n ID "{s.gid("root:" + namn)}"\n components {{\n{s.lampkomp(namn, lv)} }}\n Color 1 .953 .87 1\n LV {lv[1]}\n CastShadow 1\n ClipEV -10\n Type Point\n Radius {radie:g}\n NearPlane .1\n LensFlareType Disabled\n}}\n')

    def lampkomp(s, k, lv, tab="  "):
        t = f'StreetLampComponent "{{55A0954A909C9109}}" {{\n Enabled 0\n}}\nSO_LampComponent "{{{s.gid("lamp:" + k)}}}" {{\n m_fDay {lv[0]}\n m_fNight {lv[1]}\n}}\n'
        return "".join(tab + r + "\n" for r in t.splitlines())

    # ------------------------------------------------------------ barn
    def barn(s, r, key, pos=(0, 0, 0), yaw=0, tab="  ", extra="", kids="", id=None):
        m = re.search(r"/Delar/SO_(\w+)\.et$", r); v = m and ALLT.get(m[1]); los = bool(v["col"]) and len(v["tris"]) == 4 if v else False if m or f"{s.P}/" in r else hier.loose(r)
        k = (f'{tab}  Hierarchy "{{{s.gid("hier:" + key)}}}" {{\n{tab}  }}\n' if los else "") + extra
        return f'{tab}{s.klass(r)} : "{r}" {{\n{tab} ID "{id or s.gid("ent:" + key)}"\n' + (f"{tab} components {{\n{k}{tab} }}\n" if k else "") + f"{tab} coords {f3(pos)}\n" + (f"{tab} angles 0 {yaw:g} 0\n" if yaw else "") + (f"{tab} {{\n{kids}{tab} }}\n" if kids else "") + f"{tab}}}\n"

    def klass(s, r):
        """Instansen ska ha samma klass som prefaben: LightEntity, StaticModelEntity, Building ..."""
        p = r.split("}")[1]; f = next((x for x in (s.IN / p, MOD / p) if x.exists()), None)
        if not f and p not in R: return "GenericEntity"                               # en annan hustyps del
        return re.match(r"\s*(\w+)", (f.read_text(encoding="utf-8-sig") if f else van(p)))[1]

    def delar(s, namn): return "".join(s.barn(s.egen(s.prel(n)), "hus:" + n) for n in namn)

    def dorrblad(s, ref_):
        """Bladens (namn, ID) i en av spelets dörruppsättningar."""
        p, ut = ref_.split("}")[1], {}
        while p:
            t = van(p); ut.update({i: Path(q).stem for q, i in re.findall(r'^  GenericEntity : "\{\w+\}([^"]+/(?:Door|HatchDoor)_[^"]+)" \{\n   ID "(\w+)"', t, re.M)}); m = re.match(r'\w+ : "\{\w+\}([^"]+)"', t); p = m and m[1]
        return ut

    def spelets_barn(s, rel, bort=(), sort=lambda n, piv: "", over=lambda n, piv, i: None, byt=lambda n: n):
        """Dörrar, fönster och trappor ur spelets husprefab. over() ger egen text för en sak, sort() väljer dörrslitage ('' eller 'Inne_')."""
        t = van(rel); L = []; ut = ""
        for m in re.finditer(r'^  \$grp (\w+) : "([^"]+)" \{\n(.*?)^  \}\n', t, re.S | re.M): L += [(m[1], m[2], b) for b in re.findall(r"^   \{\n(.*?)^   \}\n", m[3], re.S | re.M)]
        L += [(m[1], m[2], re.sub("^ ", " ", m[3], flags=re.M)) for m in re.finditer(r'^  (\w+) : "([^"]+)" \{\n(.*?)^  \}\n', t, re.S | re.M)]
        for kl, r, b in L:
            n = Path(r).stem; i = re.search(r'ID "(\w+)"', b)[1]; h = re.search(r'Hierarchy "(\{\w+\})" \{(.*?)\}', b, re.S); piv = h and re.search(r'PivotID "([^"]+)"', h[2]); piv = piv and piv[1]; c = re.search(r"^\s+coords (.+)$", b, re.M)
            if any(fnmatch(n, x) for x in bort): continue
            if byt(n) != n: r = ref(byt(n)); kl = s.klass(r)
            eget = over(n, piv, i)
            if eget is not None: ut += eget; continue
            k = "".join(f'    GenericEntity {{\n     ID "{bi}"\n     {{\n' + s.barn(s.egen(s.prel(sn)), f"slit:{i}:{bi}", tab="      ") + "     }\n    }\n" for bi, bn in s.dorrblad(r).items() if (sn := "Slit_" + sort(n, piv) + bn.replace("_red", "").replace("_brown", "")) in s.INFO) if "DoorSet" in n else ""
            ex = "".join(x for x in re.findall(r'^ {3,4} DoorSlotComponent .*?^ {4} ?\}\n', b, re.S | re.M))
            ut += f'  {kl} : "{r}" {{\n   ID "{i}"\n   components {{\n' + ex + (f'    Hierarchy "{h[1]}" {{\n     Enabled 1\n     PivotID "{piv}"\n     AutoTransform 1\n    }}\n' if h else "") + f"   }}\n   coords {c[1] if c else '0 0 0'}\n" + (f"   {{\n{k}   }}\n" if k else "") + "  }\n"
        return ut

    def spelets_mobler(s, rel, bort, byt={}, borta=lambda n, p: False):
        """Spelets möblering utan det som tagits bort, som text."""
        t = van(rel); namn = lambda r: Path(r.split("}")[1]).stem; n0 = len(re.findall(r'^ {3,4}ID "', t, re.M)); kvar = []

        def f(m):
            n = namn(m[1])
            if any(fnmatch(n, b) for b in bort): return ""
            b = m[0]
            for q in re.findall(r"^   \{\n.*?^   \}\n", b, re.S | re.M) if "$grp" in b else [b]:                        # enstaka exemplar, efter läge
                c = re.search(r"coords (\S+) (\S+) (\S+)", q)
                if c and borta(n, tuple(float(x) for x in c.groups())): b = b.replace(q, "")
            if " ID " not in b.replace('ID "', ' ID "'): return ""
            kvar.append(n); return b.replace(m[1], byt[n]) if n in byt else b
        t = re.sub(r'^  (?:\$grp )?\w+ : "([^"]+)" \{\n(?:   .*\n)+?  \}\n', f, t, flags=re.M); print("  möbler ur spelet:", n0, "->", len(re.findall(r'^ {3,4}ID "', t, re.M)), sorted(set(kvar))); return re.search(r"^ \{\n(.*)^ \}\n\}", t, re.S | re.M)[1]

    def sak(s, k):
        """Namnet i planen -> prefab: egen del, brandstationens (Bst_), förskolans eller spelets (spel:)."""
        if k.startswith("spel:"): n = k[5:]; return next(ref(q) for q in sorted(R) if q.endswith(f"/{n}.et") and not q.startswith("PrefabsEditable"))
        if k.endswith(".blend") or k.startswith("Fsk_"): return imod(f"Prefabs/Props/Nordic/Forskola/SO_Fsk_{Path(k).stem.split('Fsk_')[1]}.et")
        if k.startswith("Bst_") and s.pre != "Bst": r = next(r for r in ANDRAS if r.endswith(f"/Delar/SO_{k}.et")); return f"{{{ANDRAS[r]}}}{r}"
        return s.egen(s.prel(k))

    def inredning(s, namn, spelets, extra="", inne=None, pynt=None):
        p, n, t = s.plan, {}, spelets
        for d in inne if inne is not None else getattr(p, "INNE", ()):
            k, x, y, z, yaw = d[:5]; n[k] = n.get(k, 0) + 1; t += s.barn(s.sak(k), f"inne:{namn}:{Path(k).stem}:{n[k]}", (x, y, z), yaw)
        for f, x, y, z, yaw in getattr(p, "ANDRA", ()): k = Path(f).stem; n[k] = n.get(k, 0) + 1; t += s.barn(imod(f"Prefabs/Props/Nordic/Forskola/{k}.et"), f"andra:{namn}:{k}:{n[k]}", (x, y, z), yaw)
        for f, x, y, z, yaw in pynt if pynt is not None else getattr(p, "PYNT", ()): k = Path(f).stem; n[k] = n.get(k, 0) + 1; t += s.barn(ref(f), f"pynt:{namn}:{k}:{n[k]}", (x, y, z), yaw)
        return s.ut(f"{s.P}/Delar/{namn}_Inredning.et", f'GenericEntity {{\n ID "{s.gid("root:inne:" + namn)}"\n components {{\n  Hierarchy "{{{s.gid("hi:inne:" + namn)}}}" {{\n  }}\n }}\n {{\n{t}{extra} }}\n}}\n')

    def dorr(s, r, i, piv, mat, sort="", bort=False):
        """En av spelets dörruppsättningar med vår färg på karm och blad, och slitaget på bladen. mat: spelets materialnamn -> vårt."""
        def kedja(p):
            ut = []
            while p: t = van(p); ut.append(t); m = re.match(r'\s*\w+ : "\{\w+\}([^"]+)"', t); p = m and m[1]
            return ut

        def byt(p, comp, key, tab):
            idn = {}
            for t in reversed(kedja(p)): idn.update({m[2]: m[1] for m in re.finditer(r'MaterialAssignClass "\{(\w+)\}" \{\s+SourceMaterial "([^"]+)"', t)})
            rad = "".join(f'{tab}  MaterialAssignClass "{{{idn.get(a) or s.gid(key + a)}}}" {{\n{tab}   SourceMaterial "{a}"\n{tab}   AssignedMaterial "{m}"\n{tab}  }}\n' for a, m in mat.items())
            return f'{tab}MeshObject "{{{comp}}}" {{\n{tab} Materials {{\n{rad}{tab} }}\n{tab}}}\n'
        p = r.split("}")[1]; L = {}
        for t in reversed(kedja(p)): L.update({b_: q for q, b_ in re.findall(r'^  GenericEntity : "\{\w+\}([^"]+/(?:Door|HatchDoor)_[^"]+)" \{\n   ID "(\w+)"', t, re.M)})
        karm = s.INFO.get("Slit_" + Path(p).stem); k = s.barn(s.egen(s.prel("Slit_" + Path(p).stem)), f"slit:{i}", tab="    ") if karm else ""
        for b_, q in L.items():
            n = "Slit_" + sort + Path(q).stem; k += f'    GenericEntity {{\n     ID "{b_}"\n     components {{\n' + byt(q, "309366462BDAFB24", "dorr:" + q, "      ") + "     }\n" + (f"     {{\n{s.barn(s.egen(s.prel(n)), f'slit:{i}:{b_}', tab='      ')}     }}\n" if n in s.INFO else "") + "    }\n"
        return f'  GenericEntity : "{r}" {{\n   ID "{i}"\n   components {{\n' + byt(p, "61B367470698533A", "karm:" + p, "    ") + f'    Hierarchy "{{612AE78C85563E26}}" {{\n     Enabled 1\n     PivotID "{piv}"\n     AutoTransform 1\n    }}\n   }}\n   coords 0 0 0\n   {{\n{k}   }}\n  }}\n'

    def assigns(s, par, key, tab="   "):
        return f"{tab}Materials {{\n" + "".join(f'{tab} MaterialAssignClass "{{{s.gid(key + a)}}}" {{\n{tab}  SourceMaterial "{a}"\n{tab}  AssignedMaterial "{m}"\n{tab} }}\n' for a, m in par.items()) + f"{tab}}}\n"

    def ruin(s, namn, far, mat, kids=""):
        return s.ut(f"{s.P}/Delar/{namn}_Ruin.et", f'StaticModelEntity : "{ref(far)}" {{\n ID "5CAE9B8BF56E4173"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n{s.assigns(mat, "ruin:" + namn)}  }}\n }}\n' + (f" {{\n{kids} }}\n" if kids else "") + "}\n")

    def hus(s, namn, far, mat, komp, ruin, inne, kids, lador=(), matt=None):
        """far = spelets *_base, komp = GUID för SCR_DestructibleBuildingComponent, lador = extra rum som ska tömmas vid rivning ((mitt), (storlek))."""
        L = "".join(f'    SCR_InteriorBoundingBox "{{{s.gid(f"box:{namn}:{i}")}}}" {{\n     m_vCenter PointInfo "{{{s.gid(f"boxp:{namn}:{i}")}}}" {{\n      Offset {f3(a)}\n     }}\n     m_vScale {f3(b)}\n    }}\n' for i, (a, b) in enumerate(lador))
        s.MATT[namn] = matt
        return s.ut(f"{s.P}/{namn}.et", f'''SCR_DestructibleBuildingEntity : "{ref(far)}" {{
 ID "F0DBA538AC2A0552"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
{s.assigns(mat, "hus:" + namn)}  }}
  SCR_DestructibleBuildingComponent "{{{komp}}}" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
''' + (f"   m_aInteriorQueryBoundingBoxes {{\n{L}   }}\n" if L else "") + f'''  }}
 }}
 {{
{kids}  GenericEntity : "{inne}" {{
   ID "{s.gid("ent:inne:" + namn)}"
   coords 0 0 0
  }}
 }}
}}
''')

    # ------------------------------------------------------------ kontroller
    def kontroll(s):
        fel, egna = [], {**{k: v for k, v in s.G.items() if ":" not in k and "/" in k}, **s.lan}
        for f in s.IN.rglob("*"):
            if f.suffix not in (".et", ".emat", ".meta"): continue
            t = f.read_text(encoding="utf-8")
            if t.count("{") != t.count("}"): fel.append(f"{f.name}: klamrar")
            ids = [i for i in re.findall(r'^\s*ID "(\w+)"', t, re.M)]; dub = {i for i in ids if ids.count(i) > 1 and not (i in s.bladid)}
            if dub: fel.append(f"{f.name}: dubbla ID {dub}")
            for g, p in re.findall(r'"\{([0-9A-F]{16})\}([^"]+)"', t):
                ok = R[p] == g if p in R else ANDRAS.get(p) == g if p in ANDRAS and not p.startswith((s.A, s.P)) else egna[p] == g and ((s.IN / p).exists() or p.endswith((".edds", ".xob")) and (s.IN / (p + ".meta")).exists()) if p in egna else (MOD / (p + ".meta")).exists() and imod(p) == f"{{{g}}}{p}"
                if not ok: fel.append(f"{f.name}: {{{g}}}{p}")
        if len(set(s.G.values())) != len(s.G): fel.append("dubbla GUID")
        print("KONTROLL", "FEL" if fel else "OK", sum(1 for _ in s.IN.rglob("*")), "filer,", len(s.INFO), "modeller,", len(s.anv), "material,", len(s.tex), "texturfiler", *sorted(set(fel))[:25], sep="\n  "); return fel

    def kor(s):
        s.anv, s.tex, s.lan, s.bladid = set(), set(), {}, {i for d in R if "/Doors/DoorSet_" in d and d.endswith(".et") for i in ()}
        for d in ("Assets", "Prefabs"): shutil.rmtree(s.IN / d, ignore_errors=True)
        s.modeller(), s.prefabar(), s.c.bygg(s); s.material(), s.texturer()
        s.bladid = {i for f in s.IN.rglob("*.et") for i in re.findall(r'^    GenericEntity \{\n     ID "(\w+)"', f.read_text(encoding="utf-8"), re.M)}                      # spelets egna blad-ID, samma i varje karm
        (T / f"spel/{s.namn}/matt_rader.txt").write_text("".join(f'M|{s.egen(f"{s.P}/{n}.et")}|SCR_DestructibleBuildingEntity|1|{f3(a)}|{f3(b)}\n' for n, (a, b) in s.MATT.items()), encoding="utf-8"); fel = s.kontroll()
        s.GF.write_text(json.dumps(s.G, indent=1, sort_keys=True), encoding="utf-8"); GEMF.write_text(json.dumps(GEM, indent=1, sort_keys=True), encoding="utf-8"); return fel


GEMF = HERE / "gem_guids.json"; GEM = json.loads(GEMF.read_text()) if GEMF.exists() else {}                                     # filer som hör till en annan hustyps mapp
if __name__ == "__main__": sys.exit(bool(Hus(sys.argv[1]).kor()))
