r"""Moraklockan: material, .xob.meta med ben, prefabs, testlager, bildlista och testpunkter.

    python tools\moraklocka\gen_mora.py pre     före Blender: GUID:er och mats.json, rör inte modden
    python tools\moraklocka\gen_mora.py dry     efter Blender: kontrollerna och speltest\moraklocka.txt
    python tools\moraklocka\gen_mora.py lagg    först i Workbench-turen: .emat, .tif, .fbx och .xob.meta in i modden
    python tools\moraklocka\gen_mora.py         efter import: texturer i .emat, prefabs, lager, bilder

Visarna drivs av vanillas anims/proc/Clock_hands.pap (spelets tid) och tickandet av vanillas Props_ClockFloor_01.acp.
"""
from __future__ import annotations
import json, math, os, re, secrets, shutil, struct, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT.parent / "workbench-api-baseline" / "tools"))
import rdb, wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MOD = Path(os.environ.get("MORA_MOD") or ROOT / "mod" / "SkandinaviskaObjekt")
TMP = ROOT / ".tmp" / "moraklocka"
IN = TMP / "in"
GF = HERE / "guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
GS = json.loads((ROOT / "tools/smaobjekt/guids.json").read_text())           # mässing och svart lånas, läses bara
A, AS = "Assets/Props/Nordic/Moraklocka", "Assets/Props/Nordic/Smaobjekt"
PP = "Prefabs/Props/Nordic/Moraklocka"
R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
ref = lambda p: f"{{{R[p]}}}{p}"
ARG = sys.argv[1:]
VAR = ("Bla", "Gra", "Rod")


def gid(k):
    return G.setdefault(k, secrets.token_hex(8).upper())


def put(path, text):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write(rel, text, cls):
    put(MOD / rel, text)
    if not (MOD / (rel + ".meta")).exists():
        m = ["MetaFileClass {", f' Name "{{{gid(rel)}}}{rel}"', " Configurations {"]
        for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]):
            m += [f"  {cls} {p}{'' if i == 0 else ' : PC'} {{", "  }"]
        put(MOD / (rel + ".meta"), "\n".join(m + [" }", "}", ""]))
    return f"{{{gid(rel)}}}{rel}"


save = lambda: GF.write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8")
refof = lambda rel: re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8-sig")).group(1)
mrel = lambda n: f"{A}/Data/SO_Moraklocka_{n}.emat"
MF = {n: f"{{{gid(mrel(n))}}}{mrel(n)}" for n in VAR}
MF |= {n: f"{{{GS[p]}}}{p}" for n in ("Massing", "Svart") for p in [f"{AS}/Data/SO_Smaobjekt_{n}.emat"]}
SLOT = {n: f"SO_{'Moraklocka' if n in VAR else 'Smaobjekt'}_{n}_{v[1:17]}" for n, v in MF.items()}


def materials():
    for n, c in zip(VAR, ("0.72", "0.70", "0.80")):
        rel = f"{A}/Data/SO_Moraklocka_{n}_BCR.edds"
        b = f' BCRMap "{refof(rel)}"\n' if (MOD / (rel + ".meta")).exists() else ""
        write(mrel(n), f"MatPBRBasic {{\n Color {c} {c} {c} 1\n MetalnessScale 0\n{b}}}\n", "EMATResourceClass")


if "pre" in ARG:
    (IN / "Data").mkdir(parents=True, exist_ok=True)
    (TMP / "mats.json").write_text(json.dumps({"Mora": SLOT["Bla"], "Massing": SLOT["Massing"], "Svart": SLOT["Svart"], "Mork": SLOT["Svart"]}), encoding="utf-8")
    save()
    sys.exit(print("PRE OK"))
INFO = json.loads((TMP / "mora.json").read_text())["Moraklocka"]
XM = f"{A}/SO_Moraklocka.xob"
if "lagg" in ARG:
    materials()
    for f in [IN / "SO_Moraklocka.fbx"] + [IN / f"Data/SO_Moraklocka_{t}_BCR.tif" for t in VAR]:
        mal = MOD / A / f.relative_to(IN)
        mal.parent.mkdir(parents=True, exist_ok=True)
        if not mal.exists() or mal.read_bytes() != f.read_bytes():
            shutil.copyfile(f, mal)
    if not (MOD / (XM + ".meta")).exists():                                  # ben och material klara före importen
        rad = "".join(f'    MaterialAssignClass "{{{gid("ma:" + n)}}}" {{\n     SourceMaterial "{SLOT[n]}"\n     AssignedMaterial "{MF[n]}"\n    }}\n' for n in ("Bla", "Massing", "Svart"))
        put(MOD / (XM + ".meta"), f'MetaFileClass {{\n Name "{{{gid(XM)}}}{XM}"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n{rad}   }}\n   ExportSceneHierarchy 1\n   ExportSkinning 1\n  }}\n }}\n}}\n')
    save()
    sys.exit(print("LAGG OK"))

bad = 0


def chk(ok, t):
    global bad
    bad += not ok
    print("  OK " if ok else "  FEL", t)


b = INFO["bounds"]
chk(not any(INFO["coplanar"]), f"inga ytor i samma plan {INFO['coplanar']}")
chk(b[3] - b[0] <= .5, f"högst 0,50 m bred: {b[3] - b[0]:.3f}")
chk(abs(b[1]) < 1e-3 and b[2] >= -.2001, f"står på golvet, ryggen i z = -0,20: {b}")
put(ROOT / "speltest/moraklocka.txt", """# moraklocka: visarna ska visa spelets tid, tickljud, rivning
H SO_Moraklocka_Bla.et
C mora 0 1.35 2.2 0 -0.1 -0.995
C mora_tavla 0 1.745 0.75 0 0 -1
B
""")
if "dry" in ARG:
    save()
    print("KONTROLL", "OK" if not bad else f"{bad} FEL")
    sys.exit(bool(bad))

# ------------------------------------------------------------------ efter import
materials()
x = (MOD / XM).read_bytes()
for n in ("HourHand", "MinuteHand"):
    chk(n.encode() + b"\0" in x, f"benet {n} finns i .xob")
BEN = [struct.unpack("<7f", x[m.start():m.start() + 28]) for m in re.finditer(re.escape(struct.pack("<2f", 0, 1.745)), x)][:2]
chk(len(BEN) == 2 and all(max(abs(abs(a) - c) for a, c in zip(q[3:], (0, .7071, .7071, 0))) < .001 and q[4] * q[5] > 0 for q in BEN),
    f"visarnas ben är vridna som i vanillas ClockFloor_01 (0 .7071 .7071 0): {[[round(v, 4) for v in q] for q in BEN]}")
t = (MOD / (XM + ".meta")).read_text(encoding="utf-8-sig")
for n in ("Bla", "Massing", "Svart"):
    chk(SLOT[n] in t and MF[n] in t, f"material {n} kopplat")
chk("ExportSkinning 1" in t and "ExportSceneHierarchy 1" in t, "benen exporteras")
P = {}
for n in VAR:
    byt = "" if n == "Bla" else f'   Materials {{\n    MaterialAssignClass "{{{gid("byt:" + n)}}}" {{\n     SourceMaterial "{SLOT["Bla"]}"\n     AssignedMaterial "{MF[n]}"\n    }}\n   }}\n'
    P[n] = write(f"{PP}/SO_Moraklocka_{n}.et", f'''GenericEntity : "{{4CC2C69DE1AEF103}}Prefabs/Props/Core/DestructibleMultiPhase_Props_Base.et" {{
 ID "F0DBA538AC2A0552"
 components {{
  SignalsManagerComponent "{{5A52B1907A0C86D7}}" {{
  }}
  MeshObject "{{5872F0EB7FA40561}}" {{
   Object "{refof(XM)}"
{byt}  }}
  RigidBody "{{5872F0EB7DFB5A9D}}" {{
   ResponseIndex "MediumDestructible"
   ModelGeometry 1
   Mass 45
   Static 1
  }}
  ProcAnimComponent "{{5A52B1907D4A2C1B}}" {{
   Parameters {{
    ProcAnimParams "{{5A52B19006A8A1DE}}" {{
     ResourceName "{ref("anims/proc/Clock_hands.pap")}"
     BoneNames {{
      "HourHand" "MinuteHand" ""
     }}
     SimulateOnDedicatedServer 0
    }}
   }}
  }}
  SCR_DestructionMultiPhaseComponent "{{5624A88D86EFE8BA}}" {{
   Enabled 1
   m_fBaseHealth 500
   m_DestroySpawnObjects {{
    SCR_ParticleSpawnable "{{{gid("ptc")}}}" {{
     m_Particle "{{63D673751320F318}}Particles/Props/Dest_Prop_Wood_Medium.ptc"
    }}
   }}
   m_eMaterialSoundType BREAK_WOOD_SOLID
  }}
  StaticSoundComponent "{{6636B9D19713CFBB}}" {{
   Filenames {{
    "{ref("Sounds/Props/Furniture/ClockFloor_01/Props_ClockFloor_01.acp")}"
   }}
   Offsets {{
    BaseStaticSoundOffsetInfo "{{669AB37673C8C866}}" {{
     EventName "SOUND_CLOCK"
     "Position Offset Pi" AttachPoint "{{669AB37675135D0C}}" {{
      Offset 0 1.6 0
     }}
    }}
   }}
   Signals 0x46 0
  }}
  RplComponent "{{5624A88DC2D9928D}}" {{
   Enabled 1
  }}
 }}
}}
''', "EntityPrefabResourceClass")
print("KONTROLL 2", "OK" if not bad else f"{bad} FEL", *P.values(), sep="\n  ")

# ------------------------------------------------------------------ testlager (bredvid kakelugnarna) och bilder
S = json.loads((ROOT / "tools/smaobjekt/tomt.json").read_text())
HJ = {tuple(map(float, k.split())): v for k, v in S["hojd"].items()}


def mark(x, z):
    x0, z0 = S["gx"] + math.floor((x - S["gx"]) / 3) * 3, S["gz"] + math.floor((z - S["gz"]) / 3) * 3
    u, v = (x - x0) / 3, (z - z0) / 3
    h = lambda a, b: HJ[(x0 + a * 3, z0 + b * 3)]
    return (h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v


put(MOD / "Worlds/SO_Test_GM_Layers/moraklocka.layer", "".join(
    f'GenericEntity SO_MORA_{n.upper()} : "{P[n]}" {{\n coords {S["x"] + dx:.3f} {mark(S["x"] + dx, S["z"] + 5.5):.3f} {S["z"] + 5.5:.3f}\n angles 0 180 0\n}}\n' for n, dx in (("Bla", .4), ("Gra", 1.5), ("Rod", 2.6))))
SH = {"alla": ((1.5, 1.5, 2.7), (1.5, 1.08, 5.5)), "bla": ((.0, 1.5, 3.9), (.42, 1.05, 5.5)), "sida": ((4.3, 1.6, 4.1), (2.4, 1.05, 5.5)), "tavla": ((.4, 1.75, 4.75), (.4, 1.745, 5.5)), "gra": ((1.5, 1.3, 3.8), (1.5, 1.05, 5.5))}
out = []
for k, (a, b) in SH.items():
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    out.append(f"{k}|{S['x'] + a[0]:.2f} {S['y'] + a[1]:.2f} {S['z'] + a[2]:.2f}|" + " ".join(f"{v / n:.3f}" for v in d))
(TMP / "shots.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
save()
sys.exit(bool(bad))
