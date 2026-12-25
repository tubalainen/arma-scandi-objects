r"""Ladugården: hela Workbench-slotten under ETT lås (köns namn nordic-ladugard).

Väntar i kön (min rad först OCH go.txt nämner mig), tar låset, kör stegen, väntar sedan på
.tmp\ladugard\cmd.txt ("gen", "capture", "probe", "import" ... , "stop"), släpper låset och tar bort
bara min egen rad ur kön.

    python tools\ladugard\run_ladugard.py probe,site,gen,capture
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import capture as cap  # noqa: E402
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = "nordic-ladugard"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "ladugard"
CMD = TMP / "cmd.txt"
PY = sys.executable


def run(args) -> int:
    print(">>", " ".join(str(a) for a in args[1:5]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-2500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r.returncode


def probe():
    run([PY, HARNESS / "wb.py", "run", "--plugin", "SO_HallProbePlugin", "--source", ROOT / "tools/hallar/SO_HallProbePlugin.c",
         "--project", PROJECT, "--world", WORLD, "--input", TMP / "hall_probe.txt", "--work", TMP / "probe",
         "--tag", "[SO]", "--session", SESSION, "--timeout", "500"])
    out = TMP / "probe/profile/profile/hall_probe_out.txt"
    if out.exists():
        (TMP / "probe_out.txt").write_bytes(out.read_bytes())
        print("probe:", out.stat().st_size, "byte", flush=True)


def site():
    run([PY, HERE / "tomt.py"])


def gen():
    run([PY, HERE / "gen_ladugard.py",])


def imp():
    dst = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Agriculture/Nordic/Ladugard/SO_Ladugard_01.fbx"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes((TMP / "SO_Ladugard_01.fbx").read_bytes())
    tif = []
    for k in ("MASK", "VFX"):
        t = dst.parent / "Data" / f"SO_Ladugard_01_{k}.tif"
        src = (TMP / t.name).read_bytes()
        if not t.exists() or t.read_bytes() != src:
            t.write_bytes(src)
        tif += ["--texture", t]
    red = []
    rd = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Redskap"
    rd.mkdir(parents=True, exist_ok=True)
    for f in sorted((TMP / "redskap").glob("SO_*.fbx")):
        if not (rd / f.name).exists() or (rd / f.name).read_bytes() != f.read_bytes():
            (rd / f.name).write_bytes(f.read_bytes())
        red += ["--model", rd / f.name]
    run([PY, HARNESS / "import_asset.py", "--project", PROJECT, *tif, "--model", dst, *red, "--work", TMP / "imp",
         "--session", SESSION, "--timeout", "500"])



def impruin():
    d = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Agriculture/Nordic/Ladugard/SO_Ladugard_01_Ruin.fbx"
    d.write_bytes((TMP / d.name).read_bytes())
    # Workbench avslutar sig inte alltid efter klar import (sett 09:20), därför kort tidsgräns
    run([PY, HARNESS / "import_asset.py", "--project", PROJECT, "--model", d, "--work", TMP / "impruin", "--session", SESSION, "--timeout", "240"])


def ruinbild():
    """Byter tillfälligt huset mot ruinen i testlagret, tar bilder och lägger tillbaka huset."""
    lay = ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM_Layers/ladugard.layer"
    ruin = ROOT / "mod/SkandinaviskaObjekt/Prefabs/Structures/Agriculture/Nordic/Ladugard/Dst/SO_Ladugard_01_Ruin.et"
    old = lay.read_bytes()
    x, z, y = json.loads((TMP / "site.json").read_text())
    g = re.search(r"\{[0-9A-F]{16}\}", ruin.with_suffix(".et.meta").read_text(encoding="utf-8-sig"))[0]
    S = {"R_sydvast": ((-20, 7, -17), (0, 0, 0)), "R_nordost": ((19, 6, 16), (1, 0, 0)), "R_inne": ((-1.5, 2.2, 0.3), (-9, .8, -1)), "R_loge": ((9, 1.9, -8), (6, .8, 2))}
    rows = []
    for n, (c, t) in S.items():
        d = [t[i] - c[i] for i in range(3)]
        ln = sum(v * v for v in d) ** .5
        rows.append(f"{n}|{x + c[0]:.2f} {y + c[1]:.2f} {z + c[2]:.2f}|" + " ".join(f"{v / ln:.3f}" for v in d))
    (TMP / "shots.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    try:
        lay.write_text(f'StaticModelEntity SO_LADUGARD_RUIN : "{g}Prefabs/Structures/Agriculture/Nordic/Ladugard/Dst/SO_Ladugard_01_Ruin.et" {{\n coords {x:g} {y:g} {z:g}\n}}\n',
                       encoding="utf-8", newline="\n")
        capture()
    finally:
        lay.write_bytes(old)


def capture():
    """Tar bilderna i shots.txt; kameramenyn försvinner ibland, så saknade bilder tas om (högst fyra varv)."""
    allsh = (TMP / "shots.txt").read_text(encoding="utf-8").splitlines()
    out = TMP / "shots"
    for f in out.glob("*.png") if out.exists() else ():
        f.unlink()
    for _ in range(4):
        left = [s for s in allsh if s.strip() and not (out / (s.split("|")[0] + ".png")).exists()]
        if not left:
            break
        (TMP / "shots_kvar.txt").write_text("\n".join(left) + "\n", encoding="utf-8")
        run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots_kvar.txt",
             "--out-dir", out, "--work", TMP / "cap", "--session", SESSION, "--timeout", "400"])
    print("BILDER", len(list(out.glob("*.png"))), "av", len(allsh), flush=True)


def play():
    """GM Play: öppna alla dörrar, gå genom huset med en kula, bilder, spräng huset."""
    ta = TMP / "testaddons" / "SO_LadugardTest"
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_LadugardTest"\n GUID "5ADA05E5700000A7"\n TITLE "Ladugard test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_LadugardPlayGame.c", ta / "Scripts/Game/SO_LadugardPlayGame.c")
    r = subprocess.run([str(v) for v in [PY, HARNESS / "wb.py", "run", "--plugin", "SO_LadugardPlayPlugin", "--source", HERE / "SO_LadugardPlayPlugin.c",
                        "--project", PROJECT, "--world", WORLD, "--input", TMP / "ladugardtest.txt", "--work", TMP / "play", "--tag", "[SO]",
                        "--session", SESSION, "--timeout", "500", "--stay-open", "--dep", "5ADA05E5700000A7", "--addons-dir", ta.parent]], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-2500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        print("PLAY startade inte", flush=True)
        return
    pid, seen, t0 = int(m[1]), set(), time.time()
    log = sorted((TMP / "play/profile/logs").glob("logs_*"))[-1] / "console.log"
    shots = TMP / "shots_play"
    shots.mkdir(exist_ok=True)
    try:
        done = False
        while not done and time.time() - t0 < 480 and wb.pid_alive(pid):
            for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
                if ln in seen or not ("[SO] LAD" in ln or "SCRIPT    (E)" in ln or "Ladugard" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] LAD shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] LAD done" in ln
            time.sleep(1)
        shutil.copyfile(log, TMP / "play_console.log")
    finally:
        if wb.pid_alive(pid):                      # bara den Workbench som det här steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            for _ in range(60):
                if not wb.pid_alive(pid):
                    break
                time.sleep(1)
    print("PLAY DONE", flush=True)


STEPS = {"probe": probe, "site": site, "gen": gen, "import": imp, "capture": capture, "play": play, "impruin": impruin, "ruinbild": ruinbild}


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
        print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
        deadline = time.time() + (0 if "direkt" in sys.argv else 12 * 60)   # direkt = släpp Workbench genast
        while time.time() < deadline:
            if CMD.exists():
                cmd = CMD.read_text(encoding="utf-8").strip()
                CMD.unlink()
                if cmd == "stop":
                    break
                for s in cmd.split(","):
                    if s in STEPS:
                        STEPS[s]()
                print("CMD DONE", cmd, time.strftime("%H:%M:%S"), flush=True)
                deadline = time.time() + (0 if "direkt" in sys.argv else 12 * 60)   # direkt = släpp Workbench genast
            time.sleep(2)
finally:
    leave_queue()
    print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
