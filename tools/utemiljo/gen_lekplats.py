r"""Lekplatsens material, texturer och modeller in i modden. Rör bara SO_Lek_* och SO_Utemiljo_Lek*; prefaberna är oförändrade.

    python tools\utemiljo\gen_lekplats.py pre     före Blender: GUID:er och mats.json, rör inte modden
    python tools\utemiljo\gen_lekplats.py dry     efter Blender: kontroller
    python tools\utemiljo\gen_lekplats.py lagg    först i Workbench-turen: .tif, .fbx, .emat och kopplingarna i .xob.meta
"""
import json, re, secrets, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT.parent / "workbench-api-baseline" / "tools"), str(HERE)]
import rdb, wb  # noqa: E402
from lek_mat import MAT  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MOD, T = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/lekplats"
A, AS = "Assets/Props/Nordic/Utemiljo", "Assets/Props/Nordic/Smaobjekt"
GF = HERE / "lek_guids.json"
G = json.loads(GF.read_text()) if GF.exists() else {}
GS = json.loads((ROOT / "tools/smaobjekt/guids.json").read_text())
gid = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
SMA = ("Svart", "Papper", "Betong", "Tra")                                  # småobjektens material, används oförändrade
MODELLER = ("Lek_Gungor", "Lek_Torn", "Lek_Sandlada", "Lek_Alg", "Lek_Skylt")
TEX = [f"{s}_{k}" for s in dict.fromkeys(v[0] for v in MAT.values() if v[0].startswith("SO_")) for k in ("BCR", "NMO")] + ["SO_Utemiljo_LekSkylt_BCR"]
mrel = lambda n: f"{A}/Data/SO_Utemiljo_{n}.emat"
MF = {n: f"{{{gid(mrel(n))}}}{mrel(n)}" for n in [*MAT, "LekSkylt"]} | {n: f"{{{GS[p]}}}{p}" for n in SMA for p in [f"{AS}/Data/SO_Smaobjekt_{n}.emat"]}
SLOT = {n: f"SO_{'Smaobjekt' if n in SMA else 'Utemiljo'}_{n}_{v[1:17]}" for n, v in MF.items()}
trel = lambda t: f"{A}/Data/{t}.edds"
[gid(trel(t)) for t in TEX]
LI = HERE / "lek_info.json"                                                 # mått och material per modell, läses också av gen_utemiljo.py


def ut():
    """Nyaste bygget i .tmp, annars det sparade."""
    I = json.loads(LI.read_text()) if LI.exists() else {}
    for n in MODELLER:
        f = T / n[4:] / "ut.json"
        I |= json.loads(f.read_text()) if f.exists() else {}
    return I



def put(path, text):
    if not path.exists() or path.read_bytes() != text.encode("utf-8"):
        path.write_text(text, encoding="utf-8", newline="\n")
        print("  skrev", path.name)


def kopia(a, b):
    """Bara om innehållet skiljer: annars bygger Workbench om i onödan."""
    if not b.exists() or a.read_bytes() != b.read_bytes():
        shutil.copyfile(a, b)
        print("  kopierade", b.name)


def kontroll():
    I, fel = ut(), 0
    GAMLA = {"Lek_Alg": (-.24, -.30, -.42, .24, 1.47, .76), "Lek_Gungor": (-2, -.521, -1.179, 2, 2.35, 1.179), "Lek_Sandlada": (-1.27, -.3, -1.27, 1.27, .295, 1.27), "Lek_Skylt": (-.275, -.6, -.035, .275, 1.965, .049), "Lek_Torn": (-.908, -.6, -1.21, .908, 2.825, 3.37)}
    for n, v in I.items():
        b, g = v["bounds"], GAMLA[n]
        ok = all(b[i] >= g[i] - 1e-3 and b[i + 3] <= g[i + 3] + 1e-3 for i in range(3))
        cp = v["coplanar"][:2]
        print("  OK " if ok and not any(cp) else "  FEL", n, "trianglar", v["tris"], "inom gamla måtten" if ok else f"mått {b}", "ytor i samma plan", cp)
        fel += not ok or any(cp)
    return fel


R = rdb.parse_rdb(wb.Install().game_addons / "data" / "resourceDatabase.rdb")
ref = lambda p: f"{{{R[p]}}}{p}"
if "pre" in sys.argv:
    T.mkdir(parents=True, exist_ok=True)
    (T / "mats.json").write_text(json.dumps(SLOT), encoding="utf-8")
if "dry" in sys.argv:
    if kontroll():
        sys.exit("KONTROLL FEL")
if "lagg" in sys.argv:
    if kontroll():
        sys.exit("KONTROLL FEL")
    D = MOD / A / "Data"
    for t in TEX:
        if not (MOD / (trel(t) + ".meta")).exists():                        # samma innehåll som Workbench själv skriver, med vårt GUID
            mall = (D / "SO_Utemiljo_Grafik_BCR.edds.meta" if t.endswith("BCR") else MOD / AS / "Data/SO_Smaobjekt_Kakel_NMO.edds.meta").read_bytes().decode("utf-8")
            (MOD / (trel(t) + ".meta")).write_bytes(re.sub(r'Name "[^"]+"', f'Name "{{{gid(trel(t))}}}{trel(t)}"', mall, count=1).encode("utf-8"))
        kopia(T / f"in/Data/{t}.tif", D / f"{t}.tif")
    egen = lambda t: f"{{{gid(trel(t))}}}{trel(t)}"
    for n, (stam, c, ti, ro, me) in MAT.items():
        b, nm = (egen(f"{stam}_{k}") if stam.startswith("SO_") else ref(f"{stam}_{k}.edds") for k in ("BCR", "NMO"))
        put(MOD / mrel(n), f'MatPBRMulti {{\n Color_1 {" ".join(f"{x:g}" for x in c)} 1\n BCR_1 "{b}"\n NMO_1 "{nm}"\n UVTransform_1 MatUVTransform "{{{gid("uvt:" + n)}}}" {{\n  TilingU {ti}\n  TilingV {ti}\n }}\n'
            + (f" Roughness_1 {ro:g}\n" if ro != 1 else "") + f" Metalness_1 {me:g}\n}}\n")
    put(MOD / mrel("LekSkylt"), f'MatPBRBasic {{\n Color 0.7 0.7 0.7 1\n MetalnessScale 0\n BCRMap "{egen("SO_Utemiljo_LekSkylt_BCR")}"\n}}\n')
    for n in [*MAT, "LekSkylt"]:
        f = MOD / (mrel(n) + ".meta")
        if not f.exists():
            put(f, "\n".join(["MetaFileClass {", f' Name "{MF[n]}"', " Configurations {"] + [x for i, p in enumerate(["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]) for x in (f"  EMATResourceClass {p}{' : PC' if i else ''} {{", "  }")] + [" }", "}", ""]))
    for n, v in ut().items():
        f = MOD / f"{A}/SO_{n}.xob.meta"
        t = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in t else "\n"
        inv = {s: k for k, s in SLOT.items()}
        rad = "".join(f'    MaterialAssignClass "{{{gid(f"ma:{n}:{inv[s]}")}}}" {{\n     SourceMaterial "{s}"\n     AssignedMaterial "{MF[inv[s]]}"\n    }}\n' for s in v["mats"])
        ny, k = re.subn(r"   MaterialAssigns \{\r?\n.*?\n   \}\r?\n", lambda m: ("   MaterialAssigns {\n" + rad + "   }\n").replace("\n", nl), t, count=1, flags=re.S)
        assert k == 1, n
        if ny != t:
            f.write_bytes(ny.encode("utf-8"))
        kopia(T / f"in/SO_{n}.fbx", MOD / f"{A}/SO_{n}.fbx")
LI.write_text(json.dumps(ut(), indent=1, sort_keys=True), encoding="utf-8")
GF.write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8")
print("OK", *sys.argv[1:])
