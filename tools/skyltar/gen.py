r"""Skyltseriens spelfiler: modeller, material, texturer och prefabar. Skriver bara i .tmp\nyahus\spel\skyltar\in, aldrig i mod\.

    python tools\skyltar\gen.py <arbetsmapp med fbx, tex, matt.json och matt2.json>
Skyltarna bygger på spelets Signs_Base: stolpen går av när ett fordon kör på den."""
import json, re, secrets, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
if __name__ == "__main__": S, sys.argv = Path(sys.argv[1]), ["gen"]
sys.path[:0] = [str(ROOT / "tools/nyahus"), str(HERE)]
import importlib.util as _u; _s = _u.spec_from_file_location("gen_nyahus", ROOT / "tools/nyahus/gen.py"); N = _u.module_from_spec(_s); _s.loader.exec_module(N)  # noqa: E401,E402,E702
import serie as D  # noqa: E402
import spel  # noqa: E402
UT = ROOT / ".tmp/nyahus/spel/skyltar"; IN = UT / "in"; GF = HERE / "guids.json"; G = json.loads(GF.read_text()) if GF.exists() else {}
A, P, ref = spel.A, spel.P, N.ref
gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
egen = lambda r: f"{{{gid(r)}}}{r}"
PL = ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")


def ut(rel, t, klass=N.EP):
    f = IN / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, encoding="utf-8", newline="\n")
    k = "".join(f"  {klass} {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(PL)); (IN / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n{k} }}\n}}\n', encoding="utf-8", newline="\n"); return egen(rel)


def material():
    """Samma tre texturer som i bilderna: färg med råhet i alfakanalen, och normaler med metall."""
    U = N.MOD / "Assets/Props/Nordic/Utemiljo/Data"
    for t in ("", "_V", "_U"):
        for k in ("BCR", "NMO"):
            r = f"{A}/Data/SO_Vagskylt{t}_{k}.edds"; f = IN / r; f.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(S / f"tex/SO_Vagskylt{t}_{k}.tif", f.with_suffix(".tif"))
            (IN / (r + ".meta")).write_bytes(re.sub(r' *MaxSize "2048"\r?\n' if k == "BCR" else "$^", "", re.sub(r'Name "[^"]+"', f'Name "{egen(r)}"', (U / f"SO_Utemiljo_LekTra_{k}.edds.meta").read_bytes().decode("utf-8"), count=1)).encode("utf-8"))          # färgen behåller 4096: märkena läses på nära håll
        ut(f"{A}/Data/SO_Vagskylt{t}.emat", f'MatPBRBasic {{\n Color .8 .8 .8 1\n BCRMap "{egen(f"{A}/Data/SO_Vagskylt{t}_BCR.edds")}"\n RoughnessScale 1\n MetalnessScale 1\n NMOMap "{egen(f"{A}/Data/SO_Vagskylt{t}_NMO.edds")}"\n}}\n', "EMATResourceClass")


def modell(n, v):
    rel = f"{A}/SO_{n}.xob"; shutil.copyfile(S / f"fbx/SO_{n}.fbx", IN / A / f"SO_{n}.fbx")
    rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{m}")}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{egen(f"{A}/Data/{m}.emat")}"\n    }}\n' for m in v["mats"]); yta = f'      "{ref("Common/Materials/Game/metal.gamemat")}"\n'
    geo = "".join(f'    GeometryParam UTM_{n}{a} {{\n     LayerPreset "{l}"\n     SurfaceProperties {{\n{yta}     }}\n     Mass 0\n     Margin 0\n    }}\n' for a, l in (("", "Building"), ("_FireGeo", "FireGeo")))
    (IN / (rel + ".meta")).write_text(f'MetaFileClass {{\n Name "{egen(rel)}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   MeshParams {{\n    MeshParam {n} {{\n    }}\n   }}\n   GeometryParams {{\n{geo}   }}\n  }}\n' + "".join(f"  FBXResourceClass {p} : PC {{\n  }}\n" for p in PL[1:]) + " }\n}\n", encoding="utf-8", newline="\n")
    return egen(rel)


def prefab(n, xob):
    bit = " ".join(f'"{ref(f"Assets/Props/Debris/Metal/FragmentMetal_dbr_0{i}.xob")}"' for i in (2, 3, 2)); stolpe = "".join(f'''    SCR_DebrisSpawnable "{{{gid(f"stolpe{i}:{n}")}}}" {{
{f"     m_vOffsetPosition {x} 0 0{chr(10)}" if x else ""}     m_ModelPrefabs {{
      "{ref("Assets/Structures/Signs/Generic/Dst/SignGeneric_01_dst_02.xob")}"
     }}
     m_eMaterialSoundType METAL_POLE
    }}
''' for i, x in enumerate((-.38, .38) if "Tatort" in n else (0,)))
    return ut(f"{P}/SO_{n}.et", f'''GenericEntity : "{ref("Prefabs/Structures/Signs/Signs_Base.et")}" {{
 ID "{gid("root:" + n)}"
 components {{
  MeshObject "{{54969A6AAAADA251}}" {{
   Object "{xob}"
  }}
  SCR_DestructionMultiPhaseComponent "{{5496C1EF00137501}}" {{
   Enabled 1
   m_fBaseHealth 500
   m_fForceToDamageScale 450
   m_fDamageThresholdMaximum 30000
   m_DestroySpawnObjects {{
{stolpe}    SCR_DebrisSpawnable "{{{gid("platbit:" + n)}}}" {{
     m_vOffsetPosition 0 1.7 0
     m_ModelPrefabs {{
      {bit}
     }}
     m_fMass 1
     m_eMaterialSoundType METAL_LIGHT
    }}
   }}
  }}
 }}
}}
''')


def main():
    M = {k: v for f in ("matt.json", "matt2.json") for k, v in json.loads((S / f).read_text()).items()}; vill = {f"Vagskylt_{n}" for n in (*D.SERIE, *D.FLER, "Kryssmarke")}; assert set(M) == vill, set(M) ^ vill
    shutil.rmtree(IN, ignore_errors=True); material(); rader = []
    for n, v in sorted(M.items()):
        b = [round(x, 2) for x in v["bounds"]]; fb = (S / f"fbx/SO_{n}.fbx").read_bytes(); assert all(m.encode() in fb for m in v["mats"]) and f"UTM_{n}_FireGeo".encode() in fb, n
        rader.append(f"M|{prefab(n, modell(n, v))}|GenericEntity|1|{N.f3(b[:3])}|{N.f3(b[3:])}\n")
    (UT / "matt_rader.txt").write_text("".join(rader), encoding="utf-8"); GF.write_text(json.dumps(G, indent=1, sort_keys=True) + "\n", newline="\n")
    fel = [f.name for f in IN.rglob("*") if f.suffix in (".et", ".emat", ".meta") and (t := f.read_text(encoding="utf-8")).count("{") != t.count("}")]; ids = [x for x in G.values()]; assert len(ids) == len(set(ids))
    for f in IN.rglob("*.et"):
        for g, r in re.findall(r'"\{(\w+)\}([^"]+/[^"]+)"', f.read_text(encoding="utf-8")):
            if N.R.get(r) != g and G.get(r) != g: fel.append((f.name, r))
    print("KONTROLL", "OK" if not fel else fel[:5], len(rader), "skyltar", sum(1 for _ in IN.rglob("*.*")), "filer"); return bool(fel)


if __name__ == "__main__": raise SystemExit(main())
