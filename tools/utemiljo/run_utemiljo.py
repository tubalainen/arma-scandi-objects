r"""Utemiljön: hela Workbench-turen under ETT lås (köns namn nordic-utemiljo). Bygget ska vara klart före (bygg.sh).

Väntar tills min rad är först i kön OCH go.txt nämner mig, tar låset, kör stegen i ett svep, släpper låset direkt
och tar bort bara min egen rad. Ett steg som misslyckas avbryter.

    python tools\utemiljo\run_utemiljo.py lagg,import,site,gen,sma,capture [modeller [texturer]]
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = "nordic-utemiljo"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = ROOT / "mod" / "SkandinaviskaObjekt"
ASSETS = PROJECT / "Assets/Props/Nordic/Utemiljo"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "utemiljo"
PY = sys.executable
INFO = {n: v for n, v in json.loads((TMP / "utemiljo.json").read_text()).items() if not n.startswith("Lek_")}    # lekplatsen: run_lekplats.py
MODELS = sys.argv[2].split(",") if len(sys.argv) > 2 else list(INFO)       # bara vissa modeller: då importeras inga texturer
TEXTURES = sys.argv[3].split(",") if len(sys.argv) > 3 else [] if len(sys.argv) > 2 else ["Grafik_BCR", "Flagga_BCR", "Flagga_A", "Vimpel_BCR", "Vimpel_A"]

SMA_ASSETS = PROJECT / "Assets/Props/Nordic/Smaobjekt"
SMA = [n for n in os.environ.get("SMA", "").split(",") if n]               # småobjekt som ska importeras i samma tur


def run(args) -> subprocess.CompletedProcess:
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def must(args):
    if run(args).returncode:
        raise SystemExit("AVBRUTET: steget misslyckades")


def lagg():
    must([PY, HERE / "gen_utemiljo.py", "lagg"])
    for n in SMA:                                                          # byggda till .tmp/smaobjekt/in, ändrade först nu
        shutil.copyfile(ROOT / f".tmp/smaobjekt/in/SO_{n}.fbx", SMA_ASSETS / f"SO_{n}.fbx")


def stampla(stopp):
    """wb.py väntar på .xob-filer yngre än sin egen start, men de får en äldre tidsstämpel (HOW.txt).
    Klart = minst en "Build successful" per modell och loggen tyst i 6 s: stämpla om de .xob som är för gamla."""
    t0 = time.time()
    while not stopp.wait(2):
        for log in (TMP / "imp").rglob("console.log"):
            m = log.stat().st_mtime
            if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(MODELS + SMA):
                continue
            gamla = [x for x in [ASSETS / f"SO_{n}.xob" for n in MODELS] + [SMA_ASSETS / f"SO_{n}.xob" for n in SMA] if x.exists() and x.stat().st_mtime < m]
            for x in gamla:
                os.utime(x)
            if gamla:
                print(time.strftime("%H:%M:%S"), len(gamla), "xob omstämplade", flush=True)


def imp():
    stopp = threading.Event()
    threading.Thread(target=stampla, args=(stopp,), daemon=True).start()
    try:
        imp_()
    finally:
        stopp.set()


def imp_():
    args = [PY, HARNESS / "import_asset.py", "--project", PROJECT]
    for t in TEXTURES:
        args += ["--texture", ASSETS / f"Data/SO_Utemiljo_{t}.tif"]
    for m in MODELS:
        args += ["--model", ASSETS / f"SO_{m}.fbx"]
    for m in SMA:
        args += ["--model", SMA_ASSETS / f"SO_{m}.fbx"]
    must(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"])


def site():
    must([PY, HERE / "tomt.py", "ny"])


def gen():
    must([PY, HERE / "gen_utemiljo.py"])


def sma():
    """Småobjektens färgtoner + en kontrollbild i samma svep."""
    os.environ["TAGNING"] = "kakelugnar"
    must([PY, ROOT / "tools/smaobjekt/gen_smaobjekt.py"])
    del os.environ["TAGNING"]
    rad = (ROOT / ".tmp/smaobjekt/shots.txt").read_text(encoding="utf-8").splitlines()
    with (TMP / "shots.txt").open("a", encoding="utf-8") as f:
        f.writelines(f"sma_{r}\n" for r in rad if r)


def capture():
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


STEPS = {"lagg": lagg, "import": imp, "site": site, "gen": gen, "sma": sma, "capture": capture}


def my_turn() -> bool:
    q = [ln for ln in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines()
         if ln.strip() and not ln.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION


def leave_queue():
    raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
    keep = [ln for ln in raw.splitlines(keepends=True) if ln.split("|")[0].strip() != SESSION]
    (WBQ / "queue.txt").write_bytes("".join(keep).encode("utf-8", errors="surrogateescape"))


if __name__ == "__main__":
    while not my_turn():
        time.sleep(10)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in sys.argv[1].split(","):
                STEPS[s]()
            print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
    finally:
        leave_queue()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
