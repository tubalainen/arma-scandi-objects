r"""Sjöbod och båthus: hela Workbench-slotten under ETT lås (köns namn nordic-sjobod).

Väntar tills min rad är först i kön OCH go.txt nämner mig, tar låset, kör stegen, väntar sedan på
.tmp\sjobod\cmd.txt (t.ex. "gen,capture", "build,import,gen,capture", "play1,play2", "stop"), högst 12 min mellan
kommandona, släpper låset och tar bort bara min egen rad.

    python tools\sjobod\run_sjobod.py import,probe,site,gen,capture
"""
from __future__ import annotations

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
SESSION = "nordic-sjobod"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = ROOT / "mod" / "SkandinaviskaObjekt"
ASSETS = PROJECT / "Assets/Structures/Infrastructure/Nordic/Sjobod"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "sjobod"
CMD = TMP / "cmd.txt"
PY = sys.executable
FBX = [TMP / f"out/SO_{n}.fbx" for n in ("Sjobod_01", "Sjobod_01_Ruin", "Bathus_01", "Bathus_01_Ruin", "Eka_01")]


def run(args) -> subprocess.CompletedProcess:
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def build():
    run(["C:/Program Files/Git/bin/sh.exe", HERE / "bygg.sh"])


def imp():
    ASSETS.mkdir(parents=True, exist_ok=True)
    args = [PY, HARNESS / "import_asset.py", "--project", PROJECT]
    for f in (x for x in FBX if re.search(os.environ.get("SJO_FBX", "."), x.name)):
        shutil.copyfile(f, ASSETS / f.name)
        t = time.time() + 20                          # .xob får FBX-filens ändringstid, och wb.py godtar bara .xob nyare än sin start
        os.utime(ASSETS / f.name, (t, t))
        args += ["--model", ASSETS / f.name]
    return run(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "500"])


def plugin(name, src, inp, work, *extra):
    return run([PY, HARNESS / "wb.py", "run", "--plugin", name, "--source", src, "--project", PROJECT, "--world", WORLD,
                "--input", inp, "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "500", *extra])


def probe():
    (TMP / "sjostrand.txt").write_text("0 0 4096 4096 4\n", encoding="utf-8")
    plugin("SO_SjoStrandPlugin", HERE / "SO_SjoStrandPlugin.c", TMP / "sjostrand.txt", TMP / "probe", "--input", TMP / "sjoytor.txt")
    out = next((TMP / "probe").rglob("sjostrand_out.txt"), None)
    if out:
        shutil.copyfile(out, TMP / "strand_out.txt")
    out = next((TMP / "probe").rglob("sjoytor_out.txt"), None)
    if out:
        shutil.copyfile(out, TMP / "sjoytor_out.txt")


def site():
    return run([PY, HERE / "tomt.py"])


def gen():
    return run([PY, HERE / "gen_sjobod.py"])


def capture():
    f = TMP / "shots.txt"
    f.write_text("".join(ln for ln in f.read_text(encoding="utf-8").splitlines(True) if re.search(os.environ.get("SJO_SHOTS", "."), ln.split("|")[0])), encoding="utf-8")
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


def play(tag):
    """GM Play: öppna alla dörrar, gå genom huset med en kula, bilder, spräng huset."""
    shutil.copyfile(TMP / f"sjotest_{tag}.txt", TMP / "sjotest.txt")
    ta = TMP / "testaddons" / "SO_SjoTest"         # slit-och-släng-addon: modded-klassen måste ligga i Scripts/Game
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_SjoTest"\n GUID "5ADA05E570000002"\n TITLE "Sjobod test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_SjoPlayGame.c", ta / "Scripts/Game/SO_SjoPlayGame.c")
    r = plugin("SO_SjoPlayPlugin", HERE / "SO_SjoPlayPlugin.c", TMP / "sjotest.txt", TMP / "play", "--stay-open",
               "--dep", "5ADA05E570000002", "--addons-dir", ta.parent)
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
                if ln in seen or not ("[SO] SJO" in ln or "SCRIPT    (E)" in ln or "/Sjobod/" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] SJO shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] SJO done" in ln
            time.sleep(1)
        shutil.copyfile(log, TMP / f"play_console_{tag}.log")
    finally:
        if wb.pid_alive(pid):                      # bara den Workbench som det här steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            for _ in range(60):
                if not wb.pid_alive(pid):
                    break
                time.sleep(1)
    print("PLAY DONE", flush=True)


STEPS = {"build": build, "import": imp, "probe": probe, "site": site, "gen": gen, "capture": capture, "play1": lambda: play("Sjobod"), "play2": lambda: play("Bathus")}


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
    CMD.unlink(missing_ok=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            todo = sys.argv[1].split(",")                 # sista steget "stop": släpp låset direkt efter sista körningen
            for s in todo:
                if s == "stop":
                    break
                t0 = time.time()
                res = STEPS[s]()
                print("STEG", s, round(time.time() - t0), "s", flush=True)
                if s in ("import", "site", "gen") and res and res.returncode:
                    print("AVBRYTER: steget", s, "misslyckades", flush=True)
                    todo.append("stop")                   # resten är meningslöst: ge turen vidare
                    break
            print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
            end = time.time() + 12 * 60
            while todo[-1] != "stop" and time.time() < end:
                if CMD.exists():
                    cmd = CMD.read_text(encoding="utf-8").strip()
                    CMD.unlink()
                    if cmd == "stop":
                        break
                    for s in cmd.split(","):
                        if s in STEPS:
                            STEPS[s]()
                    print("CMD DONE", cmd, time.strftime("%H:%M:%S"), flush=True)
                    end = time.time() + 12 * 60
                time.sleep(2)
    finally:
        leave_queue()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
