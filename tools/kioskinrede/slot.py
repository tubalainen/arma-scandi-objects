r"""Workbench-turen för korvkioskens inredning (könamn nordic-kioskinrede). Återanvänder tools\smaobjekt\run_smaobjekt.py.

    python tools\kioskinrede\slot.py forbered      allt utan Workbench: kontrollerar att byggda filer finns i .tmp\kioskinrede
    python tools\kioskinrede\slot.py kor           väntar på turen, kopierar in ändrade filer, importerar, kör gen, bilder, släpper
    python tools\kioskinrede\slot.py bilder        bara bilder (ny tur)
"""
import json, os, re, secrets, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
T = ROOT / ".tmp" / "kioskinrede"
lage = sys.argv[1]
sys.argv = ["run_smaobjekt.py", "x", "Korvkiosk"]
sys.path.insert(0, str(ROOT / "tools" / "smaobjekt"))
import run_smaobjekt as r  # noqa: E402
r.SESSION, r.TMP = "nordic-kioskinrede", T
r.TEXTURES = ["InredA_BCR", "InredA_NMO", "InredB_BCR", "InredB_NMO", "InredC_BCR", "InredC_NMO", "InredGrafik_BCR"]
TIF = [T / "ut" / f"SO_Smaobjekt_{t}.tif" for t in r.TEXTURES]
FBX = T / "bygge" / "SO_Korvkiosk.fbx"
for f in (*TIF, FBX):
    assert f.exists(), f


def meta(mal=None):
    """Kopplar materialen i .xob.meta före importen; befintliga kopplingar behåller sina ID."""
    f = r.ASSETS / "SO_Korvkiosk.xob.meta"
    t = f.read_text(encoding="utf-8")
    gl = dict(re.findall(r'(\{[0-9A-F]{16}\})"? \{\s+SourceMaterial "([^"]+)"', t))
    gl = {v: k for k, v in gl.items()}
    ut = ""
    for m in json.loads((ROOT / ".tmp/smaobjekt/smaobjekt.json").read_text())["Korvkiosk"]["mats"]:
        n, g = m.rsplit("_", 1)
        rel = f"Assets/Props/Nordic/Smaobjekt/Data/{n}.emat" if n.startswith("SO_") else f"Assets/Structures/Infrastructure/Landlines/PhoneBooth_E/Data/{n}.emat"
        ut += f'    MaterialAssignClass "{gl.get(m) or "{" + secrets.token_hex(8).upper() + "}"}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{{{g}}}{rel}"\n    }}\n'
    a, b = t.index("   MaterialAssigns {\n") + len("   MaterialAssigns {\n"), t.index("   }\n   MeshParams")
    (mal or f).write_text(t[:a] + ut + t[b:], encoding="utf-8", newline="\n")


def in_():
    for f in TIF:
        shutil.copyfile(f, r.ASSETS / "Data" / f.name)
    for f in (T / "modkopia/Assets/Props/Nordic/Smaobjekt/Data").glob("SO_Smaobjekt_Inred*.emat*"):       # nya material före modellen (kraschar annars)
        if not (r.ASSETS / "Data" / f.name).exists():
            shutil.copyfile(f, r.ASSETS / "Data" / f.name)
    meta()
    shutil.copyfile(FBX, r.ASSETS / FBX.name)
    os.utime(r.ASSETS / FBX.name, (time.time() + 20,) * 2)


def gen():
    """Generatorn skriver alla småobjekt: allt utom kiosken och dess material återställs (andra trådar kan ha ändrat dörrarna)."""
    mod = r.PROJECT
    fil = lambda: {f: f.read_bytes() for f in mod.rglob("*") if f.suffix in (".et", ".emat", ".layer", ".meta") and f.is_file()}
    fore = fil()
    r.gen()
    for f, b in fil().items():
        if fore.get(f) != b:
            ok = f.name == "SO_Korvkiosk_01.et" or f.name.startswith(("SO_Smaobjekt_Inred", "SO_Smaobjekt_Panel"))
            print("ÄNDRAD" if ok else "ÅTERSTÄLLD", f.relative_to(mod), flush=True)
            if not ok:
                f.write_bytes(fore[f]) if f in fore else print("  NY, lämnas:", f)

    subprocess.run([sys.executable, str(ROOT / "tools/ljus/dampa.py")], check=True)


STEG = {"kor": [in_, r.imp, gen, r.capture], "bilder": [r.capture], "forbered": []}[lage]
if STEG:
    while not r.my_turn():
        time.sleep(10)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with r.wb.WorkbenchLock(r.WBQ / "wb.lock", r.SESSION):
            for s in STEG:
                s()
    finally:
        r.leave_queue()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
else:
    meta(T / "prov.meta")
    print("FORBERED OK")
