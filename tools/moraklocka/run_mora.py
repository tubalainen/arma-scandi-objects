r"""Moraklockan: hela Workbench-turen under ETT lås (könamn nordic-moraklocka). Bygget ska vara klart före (bygg.sh).

    python tools\moraklocka\run_mora.py lagg,import,gen,capture
"""
from __future__ import annotations

import os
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
SESSION = "nordic-moraklocka"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = ROOT / "mod" / "SkandinaviskaObjekt"
ASSETS = PROJECT / "Assets/Props/Nordic/Moraklocka"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "moraklocka"
PY = sys.executable
MODELS = ["Moraklocka"]


def run(args) -> subprocess.CompletedProcess:
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def must(args):
    if run(args).returncode:
        raise SystemExit("AVBRUTET: steget misslyckades")


def lagg():
    must([PY, HERE / "gen_mora.py", "lagg"])


def stampla(stopp):
    """wb.py väntar på .xob-filer yngre än sin egen start, men de får en äldre tidsstämpel (HOW.txt).
    Klart = minst en "Build successful" per modell och loggen tyst i 6 s: stämpla om de .xob som är för gamla."""
    t0 = time.time()
    while not stopp.wait(2):
        for log in (TMP / "imp").rglob("console.log"):
            m = log.stat().st_mtime
            if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(MODELS):
                continue
            gamla = [x for x in [ASSETS / f"SO_{n}.xob" for n in MODELS] if x.exists() and x.stat().st_mtime < m]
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
    for t in ("Bla", "Gra", "Rod"):
        args += ["--texture", ASSETS / f"Data/SO_Moraklocka_{t}_BCR.tif"]
    must(args + ["--model", ASSETS / "SO_Moraklocka.fbx", "--work", TMP / "imp", "--session", SESSION, "--timeout", "600"])


def gen():
    must([PY, HERE / "gen_mora.py"])


def capture():
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


STEPS = {"lagg": lagg, "import": imp, "gen": gen, "capture": capture}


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
