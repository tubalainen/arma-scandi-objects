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
FORRAD = f"{A}/Data/SO_Skola_Forrad"                                              # hyllornas saker: färg och matthet, ingen normalkarta
PBR = {k: f"{A}/Data/SO_Skola_{k[4:].capitalize()}" for k in ("skolbok", "skolplagg", "skolverkstad")}            # egna atlaser med färg, matthet och normaler (klader\\)


def ut(rel, text, klass):
    f = MOD / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding="utf-8", newline="\n")
    rader = "".join(f"  {klass} {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(PLAT))
    (MOD / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n{rader} }}\n}}\n', encoding="utf-8", newline="\n")
    return egen(rel)


def ny_meta(f, text):
    """Bildens inställningar skrivs bara första gången: sedan hör de till tools/bantning (MaxSize)."""
    if not f.exists(): f.write_text(text, encoding="utf-8", newline="\n")


def fsk():
    """Förskolans material: slot -> resurs, ur metafilerna."""
    ut_ = {}
    for f in (MOD / FA).glob("*.xob.meta"):
        ut_.update(re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "([^"]+)"', f.read_text(encoding="utf-8-sig")))
    return ut_


if sys.argv[1] == "mats":
    M = {re.match(r"SO_Fsk_(.+)_[0-9A-F]{16}$", s)[1]: s for s in fsk() if s.startswith("SO_Fsk_")}
    M["skolgrafik"], M["skolslit"] = "SO_Skola_Grafik_" + gid(MATERIAL), "SO_Skola_Slit_" + gid(SLIT + ".emat"); M["skolforrad"] = "SO_Skola_Forrad_" + gid(FORRAD + ".emat")
    M.update({k: f"{Path(v).name}_{gid(v + '.emat')}" for k, v in PBR.items()})
    Path(sys.argv[2]).write_text(json.dumps(M)); print(len(M), "material"); GF.write_text(json.dumps(G, indent=1, sort_keys=True)); sys.exit()

INFO, F = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[1]).parent
SLOT = {**fsk(), "SO_Skola_Grafik_" + gid(MATERIAL): egen(MATERIAL), "SO_Skola_Slit_" + gid(SLIT + ".emat"): egen(SLIT + ".emat"), "SO_Skola_Forrad_" + gid(FORRAD + ".emat"): egen(FORRAD + ".emat"), **{f"{Path(v).name}_{gid(v + '.emat')}": egen(v + ".emat") for v in PBR.values()}}
ut(MATERIAL, f'MatPBRBasic {{\n Color .62 .62 .61 1\n BCRMap "{egen(TEX)}"\n RoughnessScale 1\n MetalnessScale 0\n}}\n', "EMATResourceClass")
m = (MOD / FA / "Data/SO_Fsk_Grafik_BCR.edds.meta").read_text(encoding="utf-8")
ny_meta(MOD / (TEX + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{egen(TEX)}"', m, count=1))
s = (MOD / FA / "Data/SO_Fsk_slit.emat").read_text(encoding="utf-8-sig")                 # samma sorts dekal som förskolans
ut(SLIT + ".emat", re.sub(r'OpacityMap "[^"]+"', f'OpacityMap "{egen(SLIT + "_A.edds")}"', re.sub(r'BCRMap "[^"]+"', f'BCRMap "{egen(SLIT + "_BCR.edds")}"', s)).replace("\r", ""), "EMATResourceClass")
for x in ("BCR", "A"):
    m = (MOD / FA / f"Data/SO_Fsk_Slit_{x}.edds.meta").read_text(encoding="utf-8"); ny_meta(MOD / f"{SLIT}_{x}.edds.meta", re.sub(r'Name "[^"]+"', f'Name "{egen(f"{SLIT}_{x}.edds")}"', m, count=1))
ut(FORRAD + ".emat", f'MatPBRBasic {{\n Color .88 .87 .85 1\n BCRMap "{egen(FORRAD + "_BCR.edds")}"\n RoughnessScale 1\n MetalnessScale 0\n}}\n', "EMATResourceClass")
m = (MOD / FA / "Data/SO_Fsk_Grafik_BCR.edds.meta").read_text(encoding="utf-8"); ny_meta(MOD / f"{FORRAD}_BCR.edds.meta", re.sub(r'Name "[^"]+"', f'Name "{egen(FORRAD + "_BCR.edds")}"', m, count=1))
for v in PBR.values():
    ut(v + ".emat", f'MatPBRBasic {{\n Color {".52 .50 .47" if v.endswith("Verkstad") else ".92 .92 .91"} 1\n BCRMap "{egen(v + "_BCR.edds")}"\n RoughnessScale 1\n MetalnessScale 1\n NMOMap "{egen(v + "_NMO.edds")}"\n}}\n', "EMATResourceClass")
    for x in ("BCR", "NMO"): m = (MOD / FA / f"Data/SO_Fsk_Bilmatta_{x}.edds.meta").read_text(encoding="utf-8"); ny_meta(MOD / f"{v}_{x}.edds.meta", re.sub(r'Name "[^"]+"', f'Name "{egen(f"{v}_{x}.edds")}"', m, count=1))
LADA = (MOD / FP / "SO_Fsk_Bord.et").read_text(encoding="utf-8")
GM = {y: re.search(r'"(\{\w+\}Common/Materials/Game/%s\.gamemat)"' % y, (MOD / FA / "SO_Fsk_Bord.xob.meta").read_text(encoding="utf-8"))[1] for y in ("wood",)}
H_ = "Assets/Characters/HeadGear/Hat_Knitted_01/"; MOSSA = "{21D4DB3CA0B5913F}" + H_ + "Hat_Knitted_01_item.xob"
# spelets stickade mössor, bara att se på. Egna föremål i huset: enklare att flytta och följer huset genom Game Master-filen som allt annat
for x_, m_ in (("A", "{D1709E05186FA7A9}" + H_ + "Data/Hat_Knitted_01_blue.emat"), ("B", "{BD8F9DE2660F5639}" + H_ + "Data/Hat_Knitted_01_brown.emat")):
    n = f"Skola_Mossa_{x_}"; ut(f"{P}/SO_{n}.et", f'GenericEntity {{\n ID "{gid("root:" + n)}"\n components {{\n  MeshObject "{{{gid("mo:" + n)}}}" {{\n   Object "{MOSSA}"\n   Materials {{\n    MaterialAssignClass "{{{gid("ma:" + n)}}}" {{\n     SourceMaterial "Hat_Knitted_01_item"\n     AssignedMaterial "{m_}"\n    }}\n   }}\n  }}\n  Hierarchy "{{{gid("hi:" + n)}}}" {{\n  }}\n }}\n}}\n', "EntityPrefabResourceClass")
RACK = {"Long": ("{B9300D91C0050901}Assets/Props/Furniture/Rack_01/Rack_01_Long.xob", 4000), "Short": ("{B56C3CC773283220}Assets/Props/Furniture/Rack_01/Rack_01_Short.xob", 3500)}
HYLLOR = dict(re.findall(r'"(\w+)": \(\w+, "(Long|Short)"\)', (HERE / "forrad.py").read_text(encoding="utf-8"))); PAPPER = "{AC1A1CDEE58FEE27}Common/Materials/Game/paper.gamemat"


def forstorbar(n, modell, halsa):
    """Mallen för det som går sönder: förskolans bord, utan mellansteg."""
    t = re.sub(r'(?<!Mesh)Object "[^"]+"', f'Object "{modell}"', LADA, count=1); t = re.sub(r'^ ID "\w+"', f' ID "{gid("root:" + n)}"', t, count=1, flags=re.M)
    for kl in ("SCR_DebrisSpawnable", "SCR_ParticleSpawnable"): t = re.sub(kl + r' "\{\w+\}"', f'{kl} "{{{gid(kl + n)}}}"', t, count=1)
    return t.replace("m_fBaseHealth 600", f"m_fBaseHealth {halsa}")


def forradshylla(k, v):
    """Spelets hylla med våra saker på, som en enda sak. Spelets egen hylla har ett trasigt mellansteg (Rack_01_*_dst) där sakerna skulle hänga kvar i luften.
    Den här försvinner hel, och sakerna är barn med Hierarchy och följer med."""
    n = "Skola_Forradshylla_" + k; modell, halsa = RACK[HYLLOR[k]]; t = forstorbar(n, modell, halsa).replace("TinyDestructible", "SmallDestructible"); i = t.rstrip().rindex("\n}")
    barn = f' {{\n  GenericEntity : "{egen(f"{P}/SO_Skola_Hyllsaker_{k}.et")}" {{\n   ID "{gid("barn:" + n)}"\n   coords 0 0 0\n  }}\n }}\n'
    ut(f"{P}/SO_{n}.et", t[:i + 1] + barn + "}\n", "EntityPrefabResourceClass")
    a = json.loads((HERE / "matt_spel.json").read_text(encoding="utf-8"))["Rack_01_" + HYLLOR[k]][1]; b = v["bounds"]; return [*(min(p, q) for p, q in zip(a[:3], b[:3])), *(max(p, q) for p, q in zip(a[3:], b[3:]))]


EXTRA = {}
for n, v in INFO.items():
    rel, k = f"{A}/SO_{n}.xob", n[6:]
    shutil.copyfile(F / f"SO_{n}.fbx", MOD / A / f"SO_{n}.fbx")
    rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{s}")}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{SLOT[s]}"\n    }}\n' for s in v["mats"])
    hyllsak = k.startswith("Hyllsaker_"); ytor = f'      "{PAPPER}"\n' if hyllsak else "".join(f'      "{GM[y]}"\n' for y in v["yta"])
    geo = "".join(f'    GeometryParam UTM_{n}{s} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n{ytor}     }}\n     Mass 0\n     Margin 0\n    }}\n' for s, l in (("", "Building"), ("_FireGeo", "FireGeo"))) if v["col"] else ""
    (MOD / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {n} {{\n    }}\n   }}\n'
        + (f"   GeometryParams {{\n{geo}   }}\n" if geo else "") + "  }\n" + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in PLAT[1:]) + " }\n}\n", encoding="utf-8", newline="\n")
    if hyllsak:                                                                     # ligger på hyllan och följer den
        t = f'GenericEntity {{\n ID "{gid("root:" + n)}"\n components {{\n  MeshObject "{{{gid("mo:" + n)}}}" {{\n   Object "{egen(rel)}"\n   LODFactors {{\n    5 2 1.5 1 1 1\n   }}\n  }}\n  RigidBody "{{{gid("rb:" + n)}}}" {{\n   ModelGeometry 1\n   Static 1\n  }}\n  Hierarchy "{{{gid("hi:" + n)}}}" {{\n  }}\n }}\n}}\n'
        EXTRA["SO_Skola_Forradshylla_" + k[10:]] = forradshylla(k[10:], v)
    elif v["col"]:                                                                    # går sönder som spelets möbler, samma mall som förskolans bord
        t = re.sub(r'(?<!Mesh)Object "[^"]+"', f'Object "{egen(rel)}"', LADA, count=1)
        t = re.sub(r'^ ID "\w+"', f' ID "{gid("root:" + n)}"', t, count=1, flags=re.M)
        for kl in ("SCR_DebrisSpawnable", "SCR_ParticleSpawnable"):
            t = re.sub(kl + r' "\{\w+\}"', f'{kl} "{{{gid(kl + n)}}}"', t, count=1)
        t = t.replace("m_fBaseHealth 600", f"m_fBaseHealth {1500 if v['bounds'][4] > 1.3 or k in ('Hyvelbank', 'Serveringsdisk') else 600}")
        t = t.replace(f'   Object "{egen(rel)}"\n', f'   Object "{egen(rel)}"\n   LODFactors {{\n    5 2 1.5 1 1 1\n   }}\n')
    else:                                                                           # skyltar och anslag: följer huset, bara att se på
        t = f'GenericEntity {{\n ID "{gid("root:" + n)}"\n components {{\n  MeshObject "{{{gid("mo:" + n)}}}" {{\n   Object "{egen(rel)}"\n   LODFactors {{\n    5 2 1.5 1 1 1\n   }}\n  }}\n  Hierarchy "{{{gid("hi:" + n)}}}" {{\n  }}\n }}\n}}\n'
    ut(f"{P}/SO_{n}.et", t, "EntityPrefabResourceClass")
(HERE / "mobler.json").write_text(json.dumps(dict(sorted({**json.loads((HERE / "mobler.json").read_text()), **{"SO_" + n: v["bounds"] for n, v in INFO.items()}, **EXTRA}.items())), indent=1))
GF.write_text(json.dumps(G, indent=1, sort_keys=True))
print(len(INFO), "prefabs", sum(v["tris"][0] for v in INFO.values()), "trianglar i LOD0")
