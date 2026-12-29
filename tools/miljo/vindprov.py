r"""Vindprovet (könamn nordic-miljo): vad får en egen växt att vaja? python tools\miljo\vindprov.py torr | slot"""
import json, re, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_miljo as R
sys.path.insert(0, str(R.ROOT / "tools/objektlista"))
a, sys.argv = sys.argv, sys.argv[:1]
import gen_objektlista as O
sys.argv = a
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
V, D = R.TMP / "vind", R.SRC / R.A
EGNA = []
NAMN = {"T1": (None, .1), "T2": (.02, .1), "T3": (.005, .3), "T4": (0, .1), "T5": (.02, .1), "T6": (.002, .1)}      # styvhet (None = spelets grundvärde), grenlängd
g = lambda s: R.gid("vind|" + s)
KL = "Assets/Clutter/Vegetation/Plant/Trifolium_pratense/"
SP = {}                                                                     # sökväg med små bokstäver -> resurs


def res(p):
    if not SP:
        sys.path.insert(0, str(R.KIT))
        import rdb
        for k, v in rdb.parse_rdb(R.wb.Install().game_addons / "data" / "resourceDatabase.rdb").items():
            SP[k.lower()] = f"{{{v}}}{k}"
    return SP[p.lower()]


def bygg():
    V.mkdir(exist_ok=True)
    (V / "mats.json").write_text(json.dumps({k: f"{k}_{g(k)}" for k in ("VindA", "VindB")}))
    bl = next((R.ROOT / ".tmp/blender").glob("*/blender.exe"))
    r = subprocess.run([str(bl), "-b", "--factory-startup", "--python", str(R.HERE / "vind_modell.py"), "--", str(V), str(V / "mats.json"), str(V / "ut.json")], capture_output=True, text=True, errors="replace")
    print("\n".join(l for l in r.stdout.splitlines() if re.search("MODELL|Error|line", l)), r.stderr[-600:])
    R.PLATS_TORG = R.PLATS = ["k0 flagg 0.5 60"]
    R.bygg()
    kl = O.data((KL + "Data/c_Trifolium_pratense_polyplane.emat").lower()).decode("utf-8-sig").replace("\r", "")
    rows = "".join(f"  EMATResourceClass {p}{' : PC' if i else ''} {{\n  }}\n" for i, p in enumerate(("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")))
    mall = (R.IN / R.A / "SO_Blomurna_Pense.xob.meta").read_text(encoding="utf-8")
    ut = {}
    for m, (st, gr) in NAMN.items():
        t = re.sub(r" Wind\w+ [^\n]*\n", "", kl).rstrip()[:-1] + (f" WindStiffness {st}\n" if st is not None else "") + f" WindSmoothness 1\n WindLocalBranchLength {gr}\n WindObjectScale 1\n}}\n"
        rel = f"{R.A}/Data/SO_{m}.emat"
        R.skriv(R.SRC / rel, t)
        R.skriv(R.SRC / (rel + ".meta"), f'MetaFileClass {{\n Name "{{{g(rel)}}}{rel}"\n Configurations {{\n{rows} }}\n}}\n')
        ut[m] = f"{{{g(rel)}}}{rel}"
    L = []
    for n in NAMN:
        m, rel = "VindA", f"{R.A}/SO_Vind_{n}.xob"
        shutil.copyfile(V / f"SO_Vind_{n}.fbx", D / f"SO_Vind_{n}.fbx")
        t = re.sub(r'Name "[^"]+"', f'Name "{{{g(rel)}}}{rel}"', mall, count=1).replace("SO_Blomurna_Pense", "SO_Vind_" + n).replace("Blomurna_Pense", "Vind_" + n)
        t = re.sub(r"MaterialAssigns \{.*?\n   \}\n", f'MaterialAssigns {{\n    MaterialAssignClass "{{{g("a" + n)}}}" {{\n     SourceMaterial "{m}_{g(m)}"\n     AssignedMaterial "{ut[n]}"\n    }}\n   }}\n', t, flags=re.S)
        assert t.count("{") == t.count("}"), t
        if not (R.SRC / (rel + ".meta")).exists():
            R.skriv(R.SRC / (rel + ".meta"), t)
        L.append(f"{{{g(rel)}}}{rel}")
    S = [*L, res(KL + "c_Trifolium_pratense_01.xob"), res("Assets/Vegetation/Bush/Rosa_canina/b_Rosa_canina_1s.xob"), next(v for k, v in SP.items() if re.search(r"/b_rosa_canina_1s.*\.et$", k)),
         res("Assets/Props/Decorations/FlowerpotStreet_01/FlowerpotStreet_01_rect_long_tagetes.xob"), res("Assets/Props/Decorations/FlowerpotPelargonia_01/FlowerpotPelargonia_01.xob")]
    print("\n".join(S))
    P = ["12000 ut", "1500 tid 14.5"] + [f"200 modell k0 {3 + 2 * i} 0 {x}" for i, x in enumerate(S[:6])] + [f"200 modell k0 15.5 0 {S[7]}"]
    for f in (0, 5, 14):
        P += [f"200 vind {f}", "9000 mark k0 8.5 2.5 13 8.5 4.3 0"] + [f"{700 if i else 2500} bild rad_v{f}_{i}" for i in range(4)]
    R.skriv(R.TMP / "plan.txt", "\n".join(P) + "\n")


def imp():
    return R.imp([f"Vind_{n}" for n in NAMN], [])


if __name__ == "__main__":
    bygg()
    if sys.argv[1] == "slot":
        R.imp0, R.imp = R.imp, None
        _i = R.imp0
        R.imp = lambda: _i([f"Vind_{n}" for n in NAMN] + EGNA, [])
        raise SystemExit(R.slot(["import", "spel"]))
