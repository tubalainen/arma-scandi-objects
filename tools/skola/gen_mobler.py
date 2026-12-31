r"""Spelfiler för skolans möbler: material, .xob.meta, prefabs. Körs efter grafik.py och mobler.py.

    python tools\skola\gen_mobler.py mats <mats.json>       materialnamnen till mobler.py
    python tools\skola\gen_mobler.py <ut.json>              kopierar .fbx och skriver filerna i mod\
Materialen är förskolans (redan i modden) och ett eget för skolgrafik. GUID i guids_skola.json."""
import json, re, secrets, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "mod/SkandinaviskaObjekt"
FA, FP = "Assets/Props/Nordic/Forskola", "Prefabs/Props/Nordic/Forskola"
A, P = "Assets/Structures/Houses/Nordic/Skola/Inredning", "Prefabs/Props/Nordic/Skola"
GF = HERE / "guids_skola.json"
G = json.loads(GF.read_text())
gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
egen = lambda r: f"{{{gid(r)}}}{r}"
PLAT = ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")
MATERIAL, TEX = f"{A}/Data/SO_Skola_Grafik.emat", f"{A}/Data/SO_Skola_Grafik_BCR.edds"
SLIT = f"{A}/Data/SO_Skola_Slit"
PBR = {k: f"{A}/Data/SO_Skola_{k[4:].capitalize()}" for k in ("skolbok", "skolplagg")}            # egna atlaser med färg, matthet och normaler (klader\\)


def ut(rel, text, klass):
    f = MOD / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding="utf-8", newline="\n")
    rader = "".join(f"  {klass} {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(PLAT))
    (MOD / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n{rader} }}\n}}\n', encoding="utf-8", newline="\n")
    return egen(rel)


def fsk():
    """Förskolans material: slot -> resurs, ur metafilerna."""
    ut_ = {}
    for f in (MOD / FA).glob("*.xob.meta"):
        ut_.update(re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "([^"]+)"', f.read_text(encoding="utf-8-sig")))
    return ut_


if sys.argv[1] == "mats":
    M = {re.match(r"SO_Fsk_(.+)_[0-9A-F]{16}$", s)[1]: s for s in fsk() if s.startswith("SO_Fsk_")}
    M["skolgrafik"], M["skolslit"] = "SO_Skola_Grafik_" + gid(MATERIAL), "SO_Skola_Slit_" + gid(SLIT + ".emat")
    M.update({k: f"{Path(v).name}_{gid(v + '.emat')}" for k, v in PBR.items()})
    Path(sys.argv[2]).write_text(json.dumps(M)); print(len(M), "material"); GF.write_text(json.dumps(G, indent=1, sort_keys=True)); sys.exit()

INFO, F = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[1]).parent
SLOT = {**fsk(), "SO_Skola_Grafik_" + gid(MATERIAL): egen(MATERIAL), "SO_Skola_Slit_" + gid(SLIT + ".emat"): egen(SLIT + ".emat"), **{f"{Path(v).name}_{gid(v + '.emat')}": egen(v + ".emat") for v in PBR.values()}}
ut(MATERIAL, f'MatPBRBasic {{\n Color .62 .62 .61 1\n BCRMap "{egen(TEX)}"\n RoughnessScale 1\n MetalnessScale 0\n}}\n', "EMATResourceClass")
m = (MOD / FA / "Data/SO_Fsk_Grafik_BCR.edds.meta").read_text(encoding="utf-8")
(MOD / (TEX + ".meta")).write_text(re.sub(r'Name "[^"]+"', f'Name "{egen(TEX)}"', m, count=1), encoding="utf-8", newline="\n")
s = (MOD / FA / "Data/SO_Fsk_slit.emat").read_text(encoding="utf-8-sig")                 # samma sorts dekal som förskolans
ut(SLIT + ".emat", re.sub(r'OpacityMap "[^"]+"', f'OpacityMap "{egen(SLIT + "_A.edds")}"', re.sub(r'BCRMap "[^"]+"', f'BCRMap "{egen(SLIT + "_BCR.edds")}"', s)).replace("\r", ""), "EMATResourceClass")
for x in ("BCR", "A"):
    m = (MOD / FA / f"Data/SO_Fsk_Slit_{x}.edds.meta").read_text(encoding="utf-8"); (MOD / f"{SLIT}_{x}.edds.meta").write_text(re.sub(r'Name "[^"]+"', f'Name "{egen(f"{SLIT}_{x}.edds")}"', m, count=1), encoding="utf-8", newline="\n")
for v in PBR.values():
    ut(v + ".emat", f'MatPBRBasic {{\n Color .92 .92 .91 1\n BCRMap "{egen(v + "_BCR.edds")}"\n RoughnessScale 1\n MetalnessScale 1\n NMOMap "{egen(v + "_NMO.edds")}"\n}}\n', "EMATResourceClass")
    for x in ("BCR", "NMO"): m = (MOD / FA / f"Data/SO_Fsk_Bilmatta_{x}.edds.meta").read_text(encoding="utf-8"); (MOD / f"{v}_{x}.edds.meta").write_text(re.sub(r'Name "[^"]+"', f'Name "{egen(f"{v}_{x}.edds")}"', m, count=1), encoding="utf-8", newline="\n")
LADA = (MOD / FP / "SO_Fsk_Bord.et").read_text(encoding="utf-8")
GM = {y: re.search(r'"(\{\w+\}Common/Materials/Game/%s\.gamemat)"' % y, (MOD / FA / "SO_Fsk_Bord.xob.meta").read_text(encoding="utf-8"))[1] for y in ("wood",)}
H_ = "Assets/Characters/HeadGear/Hat_Knitted_01/"; MOSSA = "{21D4DB3CA0B5913F}" + H_ + "Hat_Knitted_01_item.xob"
MOSSOR = {"Krokrad_A": [("{D1709E05186FA7A9}" + H_ + "Data/Hat_Knitted_01_blue.emat", "-0.34 1.709 0.15", 35)], "Krokrad_B": [("{BD8F9DE2660F5639}" + H_ + "Data/Hat_Knitted_01_brown.emat", "0.41 1.709 0.14", 160)]}
for n, v in INFO.items():
    rel, k = f"{A}/SO_{n}.xob", n[6:]
    shutil.copyfile(F / f"SO_{n}.fbx", MOD / A / f"SO_{n}.fbx")
    rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{s}")}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{SLOT[s]}"\n    }}\n' for s in v["mats"])
    ytor = "".join(f'      "{GM[y]}"\n' for y in v["yta"])
    geo = "".join(f'    GeometryParam UTM_{n}{s} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n{ytor}     }}\n     Mass 0\n     Margin 0\n    }}\n' for s, l in (("", "Building"), ("_FireGeo", "FireGeo"))) if v["col"] else ""
    (MOD / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {n} {{\n    }}\n   }}\n'
        + (f"   GeometryParams {{\n{geo}   }}\n" if geo else "") + "  }\n" + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in PLAT[1:]) + " }\n}\n", encoding="utf-8", newline="\n")
    if v["col"]:                                                                    # går sönder som spelets möbler, samma mall som förskolans bord
        t = re.sub(r'(?<!Mesh)Object "[^"]+"', f'Object "{egen(rel)}"', LADA, count=1)
        t = re.sub(r'^ ID "\w+"', f' ID "{gid("root:" + n)}"', t, count=1, flags=re.M)
        for kl in ("SCR_DebrisSpawnable", "SCR_ParticleSpawnable"):
            t = re.sub(kl + r' "\{\w+\}"', f'{kl} "{{{gid(kl + n)}}}"', t, count=1)
        t = t.replace("m_fBaseHealth 600", f"m_fBaseHealth {1500 if v['bounds'][4] > 1.3 or k in ('Hyvelbank', 'Serveringsdisk') else 600}")
        t = t.replace(f'   Object "{egen(rel)}"\n', f'   Object "{egen(rel)}"\n   LODFactors {{\n    5 2 1.5 1 1 1\n   }}\n')
    else:                                                                           # skyltar och anslag: följer huset, bara att se på
        t = f'GenericEntity {{\n ID "{gid("root:" + n)}"\n components {{\n  MeshObject "{{{gid("mo:" + n)}}}" {{\n   Object "{egen(rel)}"\n   LODFactors {{\n    5 2 1.5 1 1 1\n   }}\n  }}\n  Hierarchy "{{{gid("hi:" + n)}}}" {{\n  }}\n }}\n}}\n'
    if k in MOSSOR:                                                                 # spelets stickade mössa på hatthyllan, bara att se på (går inte att ta upp), följer hängaren
        q = "".join(f""" GenericEntity {{
  ID "{gid(f"mossa:{n}:{i}")}"
  components {{
   MeshObject "{{{gid(f"mossamo:{n}:{i}")}}}" {{
    Object "{MOSSA}"
    Materials {{
     MaterialAssignClass "{{{gid(f"mossama:{n}:{i}")}}}" {{
      SourceMaterial "Hat_Knitted_01_item"
      AssignedMaterial "{m}"
     }}
    }}
   }}
   Hierarchy "{{{gid(f"mossahi:{n}:{i}")}}}" {{
   }}
  }}
  coords {c}
  angleY {a}
 }}
""" for i, (m, c, a) in enumerate(MOSSOR[k])); t = t.rstrip()[:-1].rstrip() + "\n {\n" + "".join(" " + r + "\n" for r in q.rstrip().split("\n")) + " }\n}\n"
    ut(f"{P}/SO_{n}.et", t, "EntityPrefabResourceClass")
(HERE / "mobler.json").write_text(json.dumps({"SO_" + n: v["bounds"] for n, v in sorted(INFO.items())}, indent=1))
GF.write_text(json.dumps(G, indent=1, sort_keys=True))
print(len(INFO), "prefabs", sum(v["tris"][0] for v in INFO.values()), "trianglar i LOD0")
