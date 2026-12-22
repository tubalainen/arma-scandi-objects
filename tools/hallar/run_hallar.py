r"""Hallarna: hela Workbench-slotten under ETT lås (köns namn nordic-maskin).

Väntar i kön (min rad först OCH go.txt nämner mig), tar låset, kör stegen, väntar sedan på
.tmp\maskin\cmd.txt ("gen", "capture", "probe", "import" ... , "stop"), släpper låset och tar bort
bara min egen rad ur kön.

    python tools\hallar\run_hallar.py probe,site,gen,capture
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = "nordic-maskin"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "maskin"
CMD = TMP / "cmd.txt"
PY = sys.executable


FEL: list[str] = []


def run(args) -> int:
    print(">>", " ".join(str(a) for a in args[1:5]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-2500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    if r.returncode:
        FEL.append(Path(str(args[1])).name)
    return r.returncode


def probe():
    run([PY, HARNESS / "wb.py", "run", "--plugin", "SO_HallProbePlugin", "--source", HERE / "SO_HallProbePlugin.c",
         "--project", PROJECT, "--world", WORLD, "--input", TMP / "hall_probe.txt", "--work", TMP / "probe",
         "--tag", "[SO]", "--session", SESSION, "--timeout", "500"])
    out = TMP / "probe/profile/profile/hall_probe_out.txt"
    if out.exists():
        (TMP / "probe_out.txt").write_bytes(out.read_bytes())
        print("probe:", out.stat().st_size, "byte", flush=True)


def site():
    run([PY, HERE / "tomt.py"])


def plan():
    """Fabrikens påbyggnad, bilder, småsaker och dörrar ur mätningen (våningarnas golv 0.1 och 6.19)."""
    env = {**os.environ, "PYTHONUTF8": "1"}
    for m in ("auto", "bilder", "detaljer"):
        r = subprocess.run([PY, HERE / "fabrik_plan.py", m, "0.1", "6.19"], cwd=ROOT, env=env, text=True, encoding="utf-8", errors="replace", capture_output=True)
        (TMP / f"plan_{m}.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
        print("plan", m, "exit", r.returncode, r.stderr[-600:], flush=True)      # ett fel här stoppar inte bilderna


def gen():
    run([PY, HERE / "gen_hallar.py", *os.environ.get("HALL_ARGS", "").split()])


def imp():
    base = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Industrial/Nordic"
    args = [PY, HARNESS / "import_asset.py", "--project", PROJECT]
    for f in sorted((base / "Skyltar").rglob("*.tif")):      # bara det som är nytt; Vattentorn tillhör en annan tråd
        args += ["--texture", f]
    for f in sorted((base / "Skyltar").rglob("*.fbx")):
        args += ["--model", f]
    run(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "500"])


def capture():
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


STEPS = {"probe": probe, "site": site, "plan": plan, "gen": gen, "import": imp, "capture": capture}


def my_turn() -> bool:
    q = [ln for ln in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines()
         if ln.strip() and not ln.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION


def leave_queue():
    raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
    keep = [ln for ln in raw.splitlines(keepends=True) if ln.split("|")[0].strip() != SESSION]
    (WBQ / "queue.txt").write_bytes("".join(keep).encode("utf-8", errors="surrogateescape"))


while not my_turn():
    time.sleep(10)
print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
CMD.unlink(missing_ok=True)
try:
    with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
        for s in sys.argv[1].split(","):
            STEPS[s]()
            if FEL:
                print("STEG FEL", s, flush=True)
                break
        print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
finally:
    leave_queue()
    print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
