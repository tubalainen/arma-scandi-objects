r"""Tegelskolan: en Workbench-slot under ETT lås (kö-namn nordic-skola).

Väntar tills nordic-skola står först i Q:\Claude\wb\queue.txt OCH go.txt namnger nordic-skola,
tar sedan låset för hela slotten och kör:
  1. SO_SkolaPlugin: mät möblernas mått, placera skolan i SO_Test_GM (om den inte redan står där),
     skanna rummen -> .tmp\skola\run\skola_out.txt, tools\skola\bounds.json
  2. kommandon i .tmp\skola\cmd.txt (en rad i taget):
       gen                       python tools\skola\gen_skola.py
       capture NAME|x y z|dx dy dz;NAME2|...   bilder (capture.py)
       scan                      steg 1 igen (placerar inte om)
       import A.tif B.tif        import_asset.py (texturer), under slottens lås
     SO_SKIP_STEP1=1 hoppar över steg 1
       play                      GM Play, låset följer Workbench (slotten slutar)
       stop                      släpp låset
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NAME = "nordic-skola"
WBDIR = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "skola" / "run"
TMP.mkdir(parents=True, exist_ok=True)
CMD = ROOT / ".tmp" / "skola" / "cmd.txt"
PY = sys.executable
HERE = Path(__file__).resolve().parent
SKOLA = (ROOT / "mod/SkandinaviskaObjekt/Prefabs/Structures/Houses/Nordic/SO_Skola_Tegel.et.meta")

PROBE = [
    "{30A3B16FEE9783B4}Prefabs/Props/Services/ChalkBoard_01/ChalkBoard_01.et",
    "{6B7B7CCC74AACA67}Prefabs/Props/Furniture/Desk_01_short.et",
    "{D19D5E8950BC4DD1}Prefabs/Props/Furniture/ChairOffice_01.et",
    "{AD31622B73944B43}Prefabs/Props/Furniture/DeskSchool_01.et",
    "{91430024EE427EF3}Prefabs/Props/Furniture/ChairSchool_01.et",
    "{451120716704276F}Prefabs/Props/Decorations/Paintings/PaintingSmall_01_V2.et",
    "{E0A5A913B93AC7AA}Prefabs/Props/Decorations/Paintings/PaintingBig_01_V3.et",
]


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    print(">>", " ".join(args[:4]), "...", flush=True)
    r = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, **kw)
    print(r.stdout[-3000:], r.stderr[-1500:], flush=True)
    return r


def skola_ref() -> str:
    g = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', SKOLA.read_text(encoding="utf-8")).group(1)
    return g


def plugin(place: bool) -> None:
    lines = [f"probe|{p}" for p in PROBE]
    if place:
        lines.append(f"place|{skola_ref()}|SO_SKOLA|{os.environ.get('SO_SKOLA_AT', '1575 2930')}|58 16|0")
    lines.append("scan|SO_SKOLA")
    (TMP / "skola_in.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_SkolaPlugin",
         "--source", str(HERE / "SO_SkolaPlugin.c"), "--project", PROJECT,
         "--world", WORLD, "--input", str(TMP / "skola_in.txt"), "--work", str(TMP / "plug"),
         "--tag", "[SO]", "--session", NAME, "--timeout", "600"])
    out = TMP / "plug" / "profile" / "profile" / "skola_out.txt"
    if not out.exists():
        print("NO PLUGIN OUTPUT", flush=True)
        return
    (TMP / "skola_out.txt").write_bytes(out.read_bytes())
    bounds = {}
    for line in out.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"BOUNDS \{[0-9A-F]+\}\S*/([^/]+)\.et \| (\S+) (\S+) (\S+) \| (\S+) (\S+) (\S+)", line)
        if m:
            bounds[m.group(1)] = [round(float(v), 3) for v in m.groups()[1:]]
        if line.startswith(("PLACED", "SCAN", "SAVED")):
            print(line, flush=True)
    (HERE / "bounds.json").write_text(json.dumps(bounds, indent=1, sort_keys=True), encoding="utf-8")
    print("bounds:", json.dumps(bounds), flush=True)


def capture(shots: str) -> None:
    (TMP / "shots.txt").write_text(shots.replace(";", "\n") + "\n", encoding="utf-8")
    run([PY, str(HARNESS / "capture.py"), "--project", PROJECT, "--world", WORLD,
         "--shots", str(TMP / "shots.txt"), "--out-dir", str(TMP / "shots"), "--work", str(TMP / "cap"),
         "--session", NAME, "--timeout", "500"])
    print("CAPTURE DONE", flush=True)


def play(lock: wb.WorkbenchLock, cam: str) -> bool:
    (TMP / "cam.txt").write_text(cam + "\n", encoding="utf-8")
    r = run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_PlayGMPlugin",
             "--source", str(ROOT / "tools" / "plugins" / "SO_PlayGMPlugin.c"), "--project", PROJECT,
             "--world", WORLD, "--input", str(TMP / "cam.txt"), "--work", str(TMP / "play"), "--stay-open",
             "--timeout", "400", "--tag", "[SO]", "--session", NAME])
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode == 0 and m and wb.pid_alive(int(m.group(1))):
        lock.hand_over(int(m.group(1)))
        print("PLAY STARTED, lock handed to Workbench pid", m.group(1), flush=True)
        return True
    print("PLAY FAILED", flush=True)
    return False


def my_turn() -> bool:
    head = None
    for l in (WBDIR / "queue.txt").read_text(encoding="utf-8-sig").splitlines():
        if l.strip() and not l.lstrip().startswith("#"):
            head = l.split("|")[0].strip()
            break
    go = (WBDIR / "go.txt").read_text(encoding="utf-8-sig").split("|")[0].strip() if (WBDIR / "go.txt").exists() else ""
    return head == NAME and go == NAME


print("waiting for queue head + go.txt ...", flush=True)
while not my_turn():
    time.sleep(10)
print("MY TURN", time.strftime("%H:%M:%S"), flush=True)
CMD.unlink(missing_ok=True)
lock = wb.WorkbenchLock(WBDIR / "wb.lock", NAME)
with lock:
    print("LOCK TAKEN", flush=True)
    if not os.environ.get("SO_SKIP_STEP1"):
        plugin(place=True)
    print("STEP1 DONE", flush=True)
    deadline = time.time() + 30 * 60
    while time.time() < deadline:
        if CMD.exists():
            cmd = CMD.read_text(encoding="utf-8").strip()
            CMD.unlink()
            print("CMD", cmd, flush=True)
            deadline = time.time() + 30 * 60
            if cmd == "gen":
                run([PY, str(HERE / "gen_skola.py")])
                print("GEN DONE", flush=True)
            elif cmd.startswith("import "):   # import <tif> [<tif> ...] (relativt mod-mappen)
                args = [PY, str(HARNESS / "import_asset.py"), "--project", PROJECT, "--work", str(TMP / "imp"), "--no-lock"]
                for t in cmd.split()[1:]:
                    args += ["--texture", t]
                r = run(args)
                print("IMPORT", "OK" if r.returncode == 0 else f"FAILED {r.returncode}", flush=True)
            elif cmd == "scan":
                plugin(place=False)
                print("SCAN DONE", flush=True)
            elif cmd.startswith("capture"):
                capture(cmd[7:].strip())
            elif cmd.startswith("play"):
                play(lock, cmd[4:].strip() or "1575 48 2900|0 -0.3 1")
                break
            elif cmd == "stop":
                break
        time.sleep(2)
    print("DONE", flush=True)
