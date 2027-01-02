r"""De nya hustyperna: alla spelfiler utom .xob/.edds, som Workbench bygger. Skriver bara i .tmp\nyahus\spel\<hus>\in, aldrig i mod\.

    python tools\nyahus\gen.py brand      efter tex, pre och bygg; kör också kontrollerna
Husen ärver spelets *_base (stomme, dörrar, fönster, rivning) och kläs om med egna barn. Det som är eget för varje hus ligger i <hus>\spel.py."""
import importlib, json, os, re, secrets, shutil, sys
from fnmatch import fnmatch
from functools import lru_cache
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
MAPP = {"Bst": "brand", "Stad": "stad", "Nat": "nat", "Fyr": "fyr", "Verk": "verkstad", "Jakt": "jakt", "Loge": "loge", "Man": "mansard", "Enp": "enplan"}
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


INOMHUS = ("Nat_nbrost", "Bst_puts", "Bst_tputs", "Bst_tband", "Bst_element", "Stad_ptapet", "Fyr_finne", "Nat_ninne", "Nat_nskap", "Verk_vinne", "Verk_vslat", "Loge_linne", "Loge_lgolv")


def dov(c, tx):
    """Utomhusytor lika ljusa som spelets: puts ligger på 0,13-0,24 och det vitaste på 0,24-0,33 (textur gånger färg). Mörka ytor lämnas."""
    m = dampa.medel(tx + "_BCR.edds"); L = sum(a * b * w for a, b, w in zip(c, m, dampa.LUM)); f = (.15 + .10 * (1 - math.exp(-(L - .15) / .10))) / L if L > .15 else 1; return tuple(x * f for x in c)


KARM = ("Doors_Village_E_A2D32876C291A8BE", "Color_palette_6E0C629D056F2F0C")            # spelets innerkarm: färgen, och den på långt håll
UTE = ("Fasad", "Gavel", "Port_", "Tillbygge", "Ruin_")                            # modeller som sitter utomhus
UTSLIT = ("Bst_pputs", "Bst_pputsl", "Bst_pplat", "Bst_pmur", "Bst_pute", "Bst_ptegel", "Bst_ptegell")      # slitage som bara läggs på utsidan
utslit = lambda n, m: "Slit" in n and ((k := m[3:].rsplit("_", 1)[0]) in UTSLIT or k == "Bst_pdekal" and ("_EXT_" in n and "Inne" not in n or "Slit_Port_" in n))


@lru_cache(None)
def egen_ljus(tx, c):
    """Våra egna helfärgsbilder: ljusa ytor dämpas till spelets nivå (gånger 0,62), mörka lämnas som de är. Förskolans är redan avvägda."""
    f = TEX / f"SO_{tx}_BCR.tif"
    if tx.startswith("Fsk_") or not f.exists(): return 1
    a = [(v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4) for v in Image.open(f).convert("RGB").resize((64, 64), Image.BOX).resize((1, 1), Image.BOX).getpixel((0, 0))]
    return 1 - .38 * min(1, max(0, (sum(x * y * w for x, y, w in zip(a, c, dampa.LUM)) - .12) / .13))


class Hus:
    """Allt för ett hus. c = <hus>/spel.py."""

    def __init__(s, namn):
        s.namn, s.H = namn, HERE / namn; sys.path.insert(0, str(s.H)); s.c = c = importlib.import_module("spel"); s.plan = getattr(c, "plan", None)
        s.pre, s.A, s.P, s.IN = c.PRE, c.A, c.P, T / f"spel/{namn}/in"; s.GF = s.H / "guids.json"; s.G = json.loads(s.GF.read_text()); s.SLOT = json.loads((F / "mats.json").read_text())
        s.INFO = {k[len(s.pre) + 1:]: v for k, v in ALLT.items() if k.startswith(s.pre + "_") and (F / f"SO_{k}.fbx").exists() and not any(fnmatch(k, f"{s.pre}_{b}") for b in getattr(c, "EJ", ()))}; s.MATT = {}
        for n, v in s.INFO.items(): v["mats"] = sorted({m.decode() for m in re.findall(rb"SO_(?:Bst|Stad|Nat|Fyr|Verk|Jakt|Loge|Man|Enp|Fsk)_[A-Za-z_0-9]+?_[0-9A-F]{16}", (F / f"SO_{s.pre}_{n}.fbx").read_bytes())}); assert v["mats"], n                # facit är modellen själv: saknas ett material här lägger Workbench dit ett vitt

    gid = lambda s, k: s.G.setdefault(k, secrets.token_hex(8).upper())
    egen = lambda s, r: f"{{{s.gid(r)}}}{r}"
    prel = lambda s, n: f"{s.P}/Delar/SO_{s.pre}_{n}.et"
    xob = lambda s, n: s.egen(f"{s.A}/SO_{s.pre}_{n}.xob")

    def ut(s, rel, text, klass=EP):
        sys.path.append(str(Path(__file__).resolve().parents[1] / "vaggsaker")); import ratta; text = ratta.satt(rel, text)  # noqa: E401,E702  rättade lägen (#53)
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
        if stam.startswith("Fsk_"): r = f"Assets/Props/Nordic/Forskola/Data/SO_{stam}_{k}.edds"; return imod(r) if (MOD / (r + ".meta")).exists() else None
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
            elif k.endswith("_frost"): t = f'MatPBRBasic {{\n Cull none\n Color .80 .82 .80 1\n BCRMap "{s.texref(tx, "BCR")}"\n RoughnessScale 1\n MetalnessScale 0\n}}\n'          # frostad dörruta: spelets räfflade glas blir svart när rummet bakom är mörkt
            elif tx is None: t = f"MatPBRBasic {{\n Color {fr(c)}\n RoughnessScale {ro:g}\n MetalnessScale {me:g}\n}}\n"
            elif tx.startswith("Assets/"):
                c = c if k in INOMHUS or c is None else dov(c, tx); t = f'MatPBRMulti {{\n Color_1 {fr(c or (1, 1, 1))}\n BCR_1 "{ref(tx + "_BCR.edds")}"\n NMO_1 "{ref(tx + "_NMO.edds")}"\n UVTransform_1 MatUVTransform "{{{s.gid("uvt:" + k)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n Roughness_1 {ro:g}\n Metalness_1 {me:g}\n}}\n'
            elif (a := s.texref(tx, "A")): t = f'MatPBRDecal {{\n Color .62 .62 .62 1\n AlphaTest 0.02\n AlphaMul {STYRKA.get(k, 1):g}\n BlendMode AlphaBlend\n MetalnessScale 0\n BCRMap "{s.texref(tx, "BCR")}"\n OpacityMap "{a}"\n GBufferRoughness 1\n}}\n'      # slitage
            else: n = s.texref(tx, "NMO"); t = f'MatPBRBasic {{\n Color {fr(c or (1, 1, 1), egen_ljus(tx, tuple(c or (1, 1, 1))))}\n BCRMap "{s.texref(tx, "BCR")}"\n RoughnessScale {ro:g}\n MetalnessScale {me:g}\n' + (f' NMOMap "{n}"\n' if n else "") + "}\n"                                          # inget kritvitt; spelets vitaste ytor ligger på 0,24-0,33
            g = GUIDS[rel]; f = s.IN / rel; sp = s.G.get(rel); s.G[rel] = g; s.ut(rel, t, "EMATResourceClass")
            if sp is None: s.G.pop(rel); s.lan[rel] = g

    def texturer(s):
        U = MOD / "Assets/Props/Nordic/Utemiljo/Data"; mall = {k: (U / f"SO_Utemiljo_LekTra_{k}.edds.meta").read_bytes().decode("utf-8") for k in ("BCR", "NMO")}; mall["A"] = (MOD / "Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_KlotterB_A.edds.meta").read_bytes().decode("utf-8")
        mall["MCR"] = re.sub(r'"\{\w+\}(Configs/System/ResourceTypes/\w+/)TextureColorMap\.conf"', lambda m: f'"{ref(m[1] + "TextureMask.conf")}"', mall["BCR"])          # färgkarta för hela rummet: lagras oförändrad, utan omräkning av färgrymd
        for rel, f, g in sorted(s.tex):
            m = s.IN / rel; m.parent.mkdir(parents=True, exist_ok=True); t = m.with_suffix(".tif"); Image.open(f).convert("RGB").save(t) if f.stem.endswith("_A") else shutil.copy2(f, t); s.lan[rel] = g                      # Workbench läser inte TIFF med en kanal
            (s.IN / (rel + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{{{g}}}{rel}"', mall[f.stem.rsplit("_", 1)[1]], count=1).encode("utf-8"))

    def arv(s, rel, far, p):
        """Spelets material med andra värden."""
        return s.ut(rel, f'{re.match(r"(\w+)", van(far))[1]} : "{ref(far)}" {{\n' + "".join(f" {a} {b}\n" for a, b in p.items()) + "}\n", "EMATResourceClass")

    def eget(s, k): return s.matref(f"SO_{k}_x")

    def ute(s, slot):
        """Materialet för en yta utomhus. DisableInteriorProbes: annars lyses den av rummets mörka ljus och blir svart så fort den hamnar i skugga."""
        k, r = slot.rsplit("_", 1)[0][3:], s.matref(slot)
        if k.endswith(("_glas", "_lyse")) or k in INOMHUS or k in getattr(s.c, "INNEYTOR", ()) or k.split("_")[1][0] == "p" and s.arslit(k) and k[:5] != "Bst_p": return r
        klass = "MatPBRDecal" if not k.startswith("Fsk_") and s.arslit(k) else re.match(r"\ufeff?(\w+)", (MOD / r.split("}")[1]).read_text(encoding="utf-8"))[1] if k.startswith("Fsk_") else "MatPBRMulti" if (YTOR[k][0] or "").startswith("Assets/") else "MatPBRBasic"
        return s.ut(f"{s.A}/Data/SO_{s.pre}_Ute_{k}.emat", f'{klass} : "{r}" {{\n DisableInteriorProbes 1\n}}\n', "EMATResourceClass")

    def arslit(s, k): return bool(YTOR[k][0]) and (TEX / f"SO_{YTOR[k][0]}_A.tif").exists()

    def lager(s, i, k, m=1, tab=None):
        """Lager i i ett av spelets MatPBRMulti får en av våra ytor (Nat_ntegel). tab = (guid, upprepning) när lagrets skala ska ändras."""
        tx, c, _, ro, me, _ = YTOR[k]; c = c or (1, 1, 1); d = {} if i == 1 else {f"Enabled_{i}": 1}; vart = not tx.startswith("Assets/"); c = tuple(x * egen_ljus(tx, tuple(c)) for x in c) if vart else c if k in INOMHUS else dov(c, tx); bild = (lambda b: s.texref(tx, b)) if vart else (lambda b: ref(f"{tx}_{b}.edds"))
        d.update({f"Color_{i}": " ".join(f"{x * m:.4g}" for x in c) + " 1", f"BCR_{i}": f'"{bild("BCR")}"', f"NMO_{i}": f'"{bild("NMO")}"', f"Roughness_{i}": ro, f"Metalness_{i}": me})
        if bild("NMO") is None: d.pop(f"NMO_{i}")
        if tab: d[f"UVTransform_{i}"] = f'MatUVTransform "{{{tab[0]}}}" {{\n  TilingU {tab[1]}\n  TilingV {tab[1]}\n }}'
        return d

    def uv(s, fil, i, n):
        """GUID för lagrets UVTransform i spelets fil; saknas den blir det en egen."""
        m = re.search(rf'^ UVTransform_{i} MatUVTransform "\{{(\w+)\}}"', van(fil), re.M); return m[1] if m else s.gid(f"uv:{fil}:{i}"), n

    def smuts(s, mud, dirt, c=(.16, .15, .13)): f = lambda m: " ".join(f"{x * m:.4g}" for x in c) + " 1"; return {"MudOpacity": mud, "MudColor": f(1), "DirtOpacity": dirt, "DirtColor": f(.8)}

    def dorrfarg(s, namn, fil, k, malat=(1, 2, 3), farg=False):
        """Spelets dörrmaterial med vår färg i de målade lagren; beslagen i lager 4 är kvar. farg: även färgytans bild, när spelets omålade trä annars mörkar kulören."""
        c = dov(YTOR[k][1], YTOR[k][0]); t = van(fil); return s.arv(f"{s.A}/Data/SO_{s.pre}_{namn}.emat", fil, {**{f"Color_{i}": " ".join(f"{x * q:.4g}" for x in c) + " 1" for i, q in ((1, 1), (2, 1.05), (3, .95)) if i in malat and i == 1 or i in malat and f" Color_{i} " in t}, "MudOpacity": .2, "DirtOpacity": .15, **({f"BCR_{i}": f'"{ref(YTOR[k][0] + "_BCR.edds")}"' for i in malat} if farg else {})})

    # ------------------------------------------------------------ modeller och delar
    def modeller(s):
        for n, v in s.INFO.items():
            k = f"{s.pre}_{n}"; rel = f"{s.A}/SO_{k}.xob"; (s.IN / s.A).mkdir(parents=True, exist_ok=True); shutil.copyfile(F / f"SO_{k}.fbx", s.IN / s.A / f"SO_{k}.fbx")
            rad = "".join(f'    MaterialAssignClass "{{{s.gid(f"ma:{n}:{m.rsplit("_", 1)[0]}")}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{(s.ute if n.startswith(UTE + getattr(s.c, "UTESAKER", ())) or utslit(n, m) else s.matref)(m)}"\n    }}\n' for m in v["mats"])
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
                occ = "   ClutterOccluder 1\n   ClutterOccluderClipPlane 1\n" if stomme and not n.startswith("Slit") else ""                                          # inget gräs genom våra golv
                rb = f'  RigidBody "{{{s.gid("rb:" + n)}}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n' if v["col"] else ""
                s.ut(s.prel(n), f'GenericEntity {{\n ID "{s.gid("root:" + n)}"\n components {{\n  MeshObject "{{{s.gid("mo:" + n)}}}" {{\n   Object "{s.xob(n)}"\n   LODFactors {{\n    {lod}\n   }}\n{occ}  }}\n{rb}  Hierarchy "{{{s.gid("hi:" + n)}}}" {{\n  }}\n }}\n}}\n')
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

    def ljus(s, namn, radie, lv=(10.4, 5.7), farg="1 .953 .87", skugga=1, dygn=1):
        """Bara ljuset, utan armatur. SO_LampComponent följer dygnet: samma styrka som är lagom på dagen bländar på natten."""
        return s.ut(s.prel(namn), f'LightEntity : "{ref("Prefabs/Structures/Core/Lamp_LightEntity_base.et")}" {{\n ID "{s.gid("root:" + namn)}"\n components {{\n{s.lampkomp(namn, lv, dygn=dygn)} }}\n Color {farg} 1\n LV {lv[1]}\n CastShadow {skugga}\n ClipEV -10\n Type Point\n Radius {radie:g}\n NearPlane .1\n LensFlareType Disabled\n}}\n')

    def sken(s, namn, storlek, lv=10, farg="1 .80 .52"):
        """Ett ljussken som syns på långt håll i mörker, som på spelets sjömärken och varningsljus. Lyser inte upp något."""
        return s.ut(s.prel(namn), f'GenericEntity : "{ref("Prefabs/Structures/Core/LightSourceVisualization_base.et")}" {{\n ID "{s.gid("root:" + namn)}"\n components {{\n  LightSourceVisualizationObject "{{5A02839A0D5BE210}}" {{\n   Size {storlek:g}\n   Color {farg} 1\n   LV {lv:g}\n  }}\n  Hierarchy "{{{s.gid("hier:" + namn)}}}" {{\n  }}\n }}\n}}\n')

    def lampkomp(s, k, lv, tab="  ", dygn=1):
        t = f'StreetLampComponent "{{55A0954A909C9109}}" {{\n Enabled 0\n}}\nSO_LampComponent "{{{s.gid("lamp:" + k)}}}" {{\n m_fDay {lv[0]}\n m_fNight {lv[1]}\n}}\n'
        if not dygn: t = t[:t.index("SO_LampComponent")]                                   # fast styrka och egen färg, för svaga lampor som inte märks på dagen
        return "".join(tab + r + "\n" for r in t.splitlines())

    # ------------------------------------------------------------ barn
    def spelfiler(s, fil): return sorted(p for p in R if p.endswith("/" + fil) and not p.startswith("PrefabsEditable"))

    def spelfiler_i(s, fil): return sorted((p for p in R if p.lower().endswith("/" + fil.lower()) and p.startswith("Prefabs/")), key=lambda p: p.count("/"))[0]

    def hela(s, n): return ref(s.spelfiler(n + ".et")[0])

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
            s.hid = h[1] if h else ""; s.lage = c[1] if c else "0 0 0"
            s.rest = rest = s.ovrigt(b); rest = (rest[0], "" if "DoorSet" in n else rest[1], rest[2])
            eget = over(n, piv, i)
            if eget is not None: ut += eget; continue
            k = "".join(f'    GenericEntity {{\n     ID "{bi}"\n     {{\n' + s.barn(s.egen(s.prel(sn)), f"slit:{i}:{bi}", tab="      ") + "     }\n    }\n" for bi, bn in s.dorrblad(r).items() if (sn := "Slit_" + sort(n, piv) + bn.replace("_red", "").replace("_brown", "")) in s.INFO) if "DoorSet" in n else ""
            for bi, bn in s.dorrblad(r).items() if "DoorSet_Village" in n else ():
                gl = next((m for m in re.finditer(r'  GenericEntity : "[^"]*/Glass_[^"]+" \{\n   ID "(\w+)"\n   components \{\n    MeshObject "(\{\w+\})" \{\n     Materials \{\n      MaterialAssignClass "(\{\w+\})" \{\n       SourceMaterial "([^"]+)"', van(next(q for q in R if q.endswith(f"/Doors/{bn}.et"))))), None)
                if gl and "_INT_" in n: k += f'    GenericEntity {{\n     ID "{bi}"\n     {{\n      GenericEntity {{\n       ID "{gl[1]}"\n       components {{\n        MeshObject "{gl[2]}" {{\n         Materials {{\n          MaterialAssignClass "{gl[3]}" {{\n           SourceMaterial "{gl[4]}"\n           AssignedMaterial "{s.matref("SO_Stad_frost_x")}"\n          }}\n         }}\n        }}\n       }}\n      }}\n     }}\n    }}\n'
            k = rest[1] + k; karm = f'    MeshObject "{{61B367470698533A}}" {{\n{s.assigns({q: s.matref("SO_Bst_fonster_x") for q in KARM}, f"karm:{i}:")}    }}\n' if n.startswith("DoorSet_Village_E_01_") and "_INT_" in n and "MeshObject" not in rest[2] else ""          # innerkarmar i brutet vitt i stället för svart
            ut += f'  {kl} : "{r}" {{\n   ID "{i}"\n   components {{\n' + karm + rest[2] + (f'    Hierarchy "{h[1]}" {{\n     Enabled 1\n     PivotID "{piv}"\n     AutoTransform 1\n    }}\n' if h else "") + f"   }}\n   coords {c[1] if c else '0 0 0'}\n{rest[0]}" + (f"   {{\n{k}   }}\n" if k else "") + "  }\n"
        return ut

    def ovrigt(s, b):
        """Det i ett barn som inte är ID, läge eller Hierarchy: (vridning och egenskaper, barnbarn). Och komponenterna utom Hierarchy."""
        b = re.sub(r"^    ", "   ", b, flags=re.M) if re.match(r"    ID", b) else b; kvar, barn, komp, hop, d = "", "", "", False, None
        for r in b.splitlines(True):
            if d is None:
                if re.match(r"   (ID|coords) ", r): continue
                if r == "   components {\n": d = "k"; continue
                if r == "   {\n": d = "b"; continue
                if r.rstrip().endswith("{"): d = "e"
                kvar += r
            elif r == "   }\n": kvar += r if d == "e" else ""; d = None
            elif d == "k":
                if m := re.match(r"    (\w+) ", r): hop = m[1] == "Hierarchy"
                komp += "" if hop else r
            elif d == "b": barn += r
            else: kvar += r
        return kvar, barn, komp

    def flytta(s, t, lagen):
        """Enstaka möbler ur spelet på en annan plats."""
        for n, p in lagen.items(): t, a = re.subn(rf'(^  \w+ : "[^"]+/{n}\.et" \{{\n(?:   .*\n)*?   coords )\S+ \S+ \S+', rf"\g<1>{f3(p)}", t, flags=re.M); assert a == 1, n
        return t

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
        if (h := k.split("_")[0]) in (*MAPP, "Sta") and h != s.pre: r = next(r for r in ANDRAS if r.endswith(f"/Delar/SO_{k}.et")); return f"{{{ANDRAS[r]}}}{r}"
        return s.egen(s.prel(k))

    def inredning(s, namn, spelets, extra="", inne=None, pynt=None):
        p, n, t = s.plan, {}, spelets
        for d in inne if inne is not None else getattr(p, "INNE", ()):
            k, x, y, z, yaw = d[:5]; n[k] = n.get(k, 0) + 1; t += s.barn(s.sak(k), f"inne:{namn}:{Path(k).stem}:{n[k]}", (x, y, z), yaw)
        for f, x, y, z, yaw in getattr(p, "ANDRA", ()): k = Path(f).stem; n[k] = n.get(k, 0) + 1; t += s.barn(imod(f"Prefabs/Props/Nordic/Forskola/{k}.et"), f"andra:{namn}:{k}:{n[k]}", (x, y, z), yaw)
        for f, x, y, z, yaw in pynt if pynt is not None else getattr(p, "PYNT", ()): k = Path(f).stem; n[k] = n.get(k, 0) + 1; t += s.barn(ref(f), f"pynt:{namn}:{k}:{n[k]}", (x, y, z), yaw)
        sys.path.append(str(Path(__file__).resolve().parents[1] / "feedback")); import grasskydd; extra += grasskydd.barn(namn)          # inget gräs genom golvet
        return s.ut(f"{s.P}/Delar/{namn}_Inredning.et", f'GenericEntity {{\n ID "{s.gid("root:inne:" + namn)}"\n components {{\n  Hierarchy "{{{s.gid("hi:inne:" + namn)}}}" {{\n  }}\n }}\n {{\n{t}{extra} }}\n}}\n')

    def kedja(s, p):
        """Prefabens text och föräldrarnas, närmast först."""
        ut = []
        while p: t = van(p); ut.append(t); m = re.match(r'\s*\w+ : "\{\w+\}([^"]+)"', t); p = m and m[1]
        return ut

    def malad(s, r, i, piv, mat, sort=""):
        """En av spelets saker (dörr, dörruppsättning, fönster, skåp) med vår färg och vårt slitage, på samma plats. mat: spelets materialnamn -> vårt."""
        def byt(p, key, tab):
            idn, comp = {}, None
            for t in reversed(s.kedja(p)):
                idn.update({m[2]: m[1] for m in re.finditer(r'MaterialAssignClass "\{(\w+)\}" \{\s+SourceMaterial "([^"]+)"', t)}); m = re.search(r'^  MeshObject "\{(\w+)\}"', t, re.M); comp = m[1] if m else comp
            finns = V.data(next(m[1] for t in s.kedja(p) if (m := re.search(r'^  MeshObject .*?Object "\{\w+\}([^"]+)"', t, re.S | re.M))))
            rad = "".join(f'{tab}  MaterialAssignClass "{{{idn.get(a) or s.gid(key + a)}}}" {{\n{tab}   SourceMaterial "{a}"\n{tab}   AssignedMaterial "{m}"\n{tab}  }}\n' for a, m in mat.items() if finns.count(a.encode() + b"\0") > sum(finns.count(q.encode() + b"\0") for q in mat if q.endswith("/" + a)))
            return f'{tab}MeshObject "{{{comp}}}" {{\n{tab} Materials {{\n{rad}{tab} }}\n{tab}}}\n' if rad else ""

        def slit(n, key, tab):
            k = s.prel("Slit_" + n) if "Slit_" + n in s.INFO else next((q for q in ANDRAS if q.endswith(f"/Delar/SO_Bst_Slit_{n}.et")), None)
            return s.barn(f"{{{s.gid(k) if k.startswith(s.P) else ANDRAS[k]}}}{k}", key, tab=tab) if k else ""
        p = r.split("}")[1]; L = {}
        for t in reversed(s.kedja(p)): L.update({b_: q for q, b_ in re.findall(r'^  GenericEntity : "\{\w+\}([^"]+/(?:Door|HatchDoor)_[^"]+)" \{\n   ID "(\w+)"', t, re.M)})
        k = slit(sort + Path(p).stem, f"slit:{i}", "    ")
        sats = "/DoorSet" in p; blad = {} if sats else dict(re.findall(r'ID "(\w+)"\n     components \{\n(.*?)^     \}\n', s.rest[1], re.S | re.M))          # luckornas öppningsvinkel följer med; dörrarnas är lika i hela huset
        k += "" if sats or blad else s.rest[1]
        for b_, q in L.items(): x = slit(sort + Path(q).stem, f"slit:{i}:{b_}", "      "); k += f'    GenericEntity {{\n     ID "{b_}"\n     components {{\n' + blad.get(b_, "") + byt(q, "dorr:" + q, "      ") + "     }\n" + (f"     {{\n{x}     }}\n" if x else "") + "    }\n"
        h = "{" + s.hid.strip("{}") + "}"
        return f'  {s.klass(r)} : "{r}" {{\n   ID "{i}"\n   components {{\n' + s.rest[2] + byt(p, "karm:" + p, "    ") + (f'    Hierarchy "{h}" {{\n     Enabled 1\n     PivotID "{piv}"\n     AutoTransform 1\n    }}\n' if piv else "") + f"   }}\n   coords {s.lage}\n{s.rest[0]}" + (f"   {{\n{k}   }}\n" if k else "") + "  }\n"

    def assigns(s, par, key, tab="   "):
        return f"{tab}Materials {{\n" + "".join(f'{tab} MaterialAssignClass "{{{s.gid(key + a)}}}" {{\n{tab}  SourceMaterial "{a}"\n{tab}  AssignedMaterial "{m}"\n{tab} }}\n' for a, m in par.items()) + f"{tab}}}\n"

    def ruin(s, namn, far, mat, kids=""):
        finns = V.data(next(m[1] for t in s.kedja(far) if (m := re.search(r'^  MeshObject .*?Object "\{\w+\}([^"]+)"', t, re.S | re.M)))); fel = [k for k in mat if k.encode() + b"\0" not in finns]; assert not fel, ("ruinens modell saknar", fel)
        return s.ut(f"{s.P}/Delar/{namn}_Ruin.et", f'StaticModelEntity : "{ref(far)}" {{\n ID "5CAE9B8BF56E4173"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n{s.assigns(mat, "ruin:" + namn)}  }}\n }}\n' + (f" {{\n{kids} }}\n" if kids else "") + "}\n")

    def hus(s, namn, far, mat, komp, ruin, inne, kids, lador=(), matt=None, helt=False, extra=""):
        """far = spelets *_base, komp = GUID för SCR_DestructibleBuildingComponent, lador = extra rum som ska tömmas vid rivning ((mitt), (storlek))."""
        L = "".join(f'    SCR_InteriorBoundingBox "{{{s.gid(f"box:{namn}:{i}")}}}" {{\n     m_vCenter PointInfo "{{{s.gid(f"boxp:{namn}:{i}")}}}" {{\n      Offset {f3(a)}\n     }}\n     m_vScale {f3(b)}\n    }}\n' for i, (a, b) in enumerate(lador))
        s.MATT[namn] = matt
        if helt:                                                                     # basen har barn som ska bort: kopiera den i stället för att ärva
            t = van(far); k = re.search(r"^ components \{\n(.*?)^ \}\n", t, re.S | re.M)[1]; k, a = re.subn(r'(m_sRuinsPrefab )"[^"]+"', lambda m: f'{m[1]}"{ruin}"', k); k, b = re.subn(r'(^  MeshObject "[^"]+" \{\n   Object "[^"]+"\n)', lambda m: m[1] + s.assigns(mat, "hus:" + namn), k, flags=re.M); k = re.sub(r"(^   Materials \{\n)((?:    .*\n)*?)   \}\n   Materials \{\n", r"\1\2", k, flags=re.M); rot = "".join(re.findall(r"^ (?!ID |coords |components|SlotBone)\w+ [^{\n]*\n", t, re.M)); assert (a, b) == (1, 1) and not lador
            return s.ut(f"{s.P}/{namn}.et", f'SCR_DestructibleBuildingEntity : "{ref("Prefabs/Structures/Core/Building_Base.et")}" {{\n ID "F0DBA538AC2A0552"\n components {{\n{k} }}\n{rot} {{\n{kids}  GenericEntity : "{inne}" {{\n   ID "{s.gid("ent:inne:" + namn)}"\n   coords 0 0 0\n  }}\n }}\n}}\n')
        return s.ut(f"{s.P}/{namn}.et", f'''SCR_DestructibleBuildingEntity : "{ref(far)}" {{
 ID "F0DBA538AC2A0552"
 components {{
{extra}  MeshObject "{{506EDA9D46FC6C06}}" {{
{s.assigns(mat, "hus:" + namn)}  }}
  SCR_DestructibleBuildingComponent "{{{komp}}}" {{
''' + (f"""   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
""" if ruin else "") + (f"   m_aInteriorQueryBoundingBoxes {{\n{L}   }}\n" if L else "") + f'''  }}
 }}
 {{
{kids}''' + (f"""  GenericEntity : "{inne}" {{
   ID "{s.gid("ent:inne:" + namn)}"
   coords 0 0 0
  }}
""" if inne else "") + f''' }}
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
        s.bladid = {i for f in s.IN.rglob("*.et") for i in re.findall(r'^(?:    |      )GenericEntity \{\n +ID "(\w+)"', f.read_text(encoding="utf-8"), re.M)}                      # spelets egna blad-ID, samma i varje karm
        (T / f"spel/{s.namn}/matt_rader.txt").write_text("".join(f'M|{s.egen(f"{s.P}/{n}.et")}|SCR_DestructibleBuildingEntity|1|{f3(a)}|{f3(b)}\n' for n, (a, b) in s.MATT.items()), encoding="utf-8"); fel = s.kontroll()
        s.GF.write_text(json.dumps(s.G, indent=1, sort_keys=True), encoding="utf-8"); GEMF.write_text(json.dumps(GEM, indent=1, sort_keys=True), encoding="utf-8"); return fel


GEMF = HERE / "gem_guids.json"; GEM = json.loads(GEMF.read_text()) if GEMF.exists() else {}                                     # filer som hör till en annan hustyps mapp
if __name__ == "__main__": sys.exit(bool(Hus(sys.argv[1]).kor()))
