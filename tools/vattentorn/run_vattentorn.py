r"""Vattentornen: hela Workbench-slotten under ETT lås (köns namn nordic-vattentorn).

Väntar tills min rad är först i kön OCH go.txt nämner mig, tar låset, kör stegen, väntar sedan på
.tmp\vattentorn\cmd.txt (t.ex. "gen,capture", "build,import,gen,capture", "play", "stop"), högst 12 min mellan
kommandona, släpper låset och tar bort bara min egen rad.

    python tools\vattentorn\run_vattentorn.py import,site,gen,capture,stop
"""
from __future__ import annotations

import os
import re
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
import capture as cap  # noqa: E402
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = "nordic-vattentorn"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = ROOT / "mod" / "SkandinaviskaObjekt"
ASSETS = PROJECT / "Assets/Structures/Industrial/Nordic/Vattentorn"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "vattentorn"
CMD = TMP / "cmd.txt"
PY = sys.executable
BLENDER = ROOT / ".tmp/blender/blender-4.5.18-windows-x64/blender.exe"
FBX = [TMP / f"SO_Vattentorn_{k}.fbx" for k in ("Svamp", "Tegel", "Svamp_Ruin", "Tegel_Ruin")]


def run(args) -> subprocess.CompletedProcess:
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def build():
    for f, k in zip(FBX, ("svamp", "tegel", "svamp_ruin", "tegel_ruin")):
        run([BLENDER, "-b", "--factory-startup", "--python", HERE / "vattentorn.py", "--", k, f, TMP / f"{k}.json"])


def klara(log: str) -> set[str]:
    """Modellerna vars SENASTE "Rebuilding" i loggen följs av "Build successful"."""
    ok, cur = set(), None
    for ln in log.splitlines():
        m = re.search(r'Rebuilding @"[^"]*/([^/"]+)"', ln)
        if m:
            cur = m[1]
            ok.discard(cur)
        elif cur and "Build successful" in ln:
            ok.add(cur)
    return ok


def vakta(t0: float, stop: threading.Event):
    """wb.py kräver .xob nyare än start - 2 s och kan annars vänta till tidsgränsen: när loggen säger att alla är byggda
    får .xob-filerna en ny tidsstämpel (HOW.txt, sjöboden väntade 8 min i onödan 2026-12-22)."""
    want = {f.name for f in FBX}
    while not stop.wait(3):
        logs = [g for g in (TMP / "imp").glob("run*/wb/profile/logs/logs_*/console.log") if g.stat().st_mtime > t0]
        if not logs:
            continue
        log = max(logs, key=lambda g: g.stat().st_mtime)
        if time.time() - log.stat().st_mtime > 4 and want <= klara(log.read_text(encoding="utf-8", errors="replace")):
            xob = [(ASSETS / f.name).with_suffix(".xob") for f in FBX]
            if all(x.is_file() for x in xob):
                for x in xob:
                    os.utime(x)
                print("alla modeller byggda enligt loggen, tidsstämplar satta", time.strftime("%H:%M:%S"), flush=True)
                return


def imp():
    ASSETS.mkdir(parents=True, exist_ok=True)
    args = [PY, HARNESS / "import_asset.py", "--project", PROJECT]
    for t in ("SO_VTorn_Copper_BCR", "SO_VTorn_Streak_A"):
        args += ["--texture", ASSETS / "Data" / (t + ".tif")]
    for f in FBX:
        shutil.copyfile(f, ASSETS / f.name)
        args += ["--model", ASSETS / f.name]
    if run([PY, HERE / "gen_vattentorn.py", "--mat"]).returncode:
        return 1
    stop = threading.Event()
    threading.Thread(target=vakta, args=(time.time(), stop), daemon=True).start()
    try:
        return run(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "300"]).returncode
    finally:
        stop.set()


def plugin(name, src, inp, work, *extra):
    return run([PY, HARNESS / "wb.py", "run", "--plugin", name, "--source", src, "--project", PROJECT, "--world", WORLD,
                "--input", inp, "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "500", *extra])


def probe():
    (TMP / "hall_probe.txt").write_text("T 1380 2700 1860 3120 4\n", encoding="utf-8")
    plugin("SO_HallProbePlugin", ROOT / "tools/hallar/SO_HallProbePlugin.c", TMP / "hall_probe.txt", TMP / "probe")
    out = TMP / "probe/profile/profile/hall_probe_out.txt"
    if out.exists():
        shutil.copyfile(out, TMP / "probe_out.txt")


def site():
    return run([PY, HERE / "tomt.py"]).returncode


def gen():
    return run([PY, HERE / "gen_vattentorn.py"]).returncode


def capture():
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


def play():
    """GM Play: öppna alla dörrar, gå hela vägen upp med en kula, bilder."""
    ta = TMP / "testaddons" / "SO_VattentornTest"      # slit-och-släng-addon: modded-klassen måste ligga i Scripts/Game
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_VattentornTest"\n GUID "5ADA05E5700000A7"\n TITLE "Vattentorn test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_VattentornPlayGame.c", ta / "Scripts/Game/SO_VattentornPlayGame.c")
    r = plugin("SO_VattentornPlayPlugin", HERE / "SO_VattentornPlayPlugin.c", TMP / "vtorntest.txt", TMP / "play", "--stay-open",
               "--dep", "5ADA05E5700000A7", "--addons-dir", ta.parent)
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
                if ln in seen or not ("[SO] VT" in ln or "SCRIPT    (E)" in ln or "Vattentorn" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] VT shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] VT done" in ln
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


STEPS = {"build": build, "import": imp, "probe": probe, "site": site, "gen": gen, "capture": capture, "play": play}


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
            wait = True
            for s in sys.argv[1].split(","):              # "stop" sist: släpp låset direkt, granska efteråt
                if s == "stop":
                    wait = False
                elif STEPS[s]():
                    print("STEGET MISSLYCKADES, avbryter:", s, flush=True)
                    wait = False
                    break
            print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
            end = time.time() + 12 * 60
            while wait and time.time() < end:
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
