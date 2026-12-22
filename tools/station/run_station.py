r"""Stationen: hela Workbench-slotten under ETT lås (köns namn nordic-station).

Väntar tills min rad är först i kön OCH go.txt nämner mig, tar låset, kör stegen i ett svep, släpper låset direkt
och tar bort bara min egen rad. Misslyckas import, tomt eller gen avbryts resten. Bilder och logg granskas efteråt.

    python tools\station\run_station.py import,site,gen,capture,play
"""
from __future__ import annotations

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
SESSION = "nordic-station"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = ROOT / "mod" / "SkandinaviskaObjekt"
ASSETS = PROJECT / "Assets/Structures/Infrastructure/Nordic/Station"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "station"
PY = sys.executable
BLENDER = ROOT / ".tmp/blender/blender-4.5.18-windows-x64/blender.exe"
FBX = [TMP / f"out/SO_{n}.fbx" for n in ("Station_01", "Station_01_Ruin", "Perrong_20m", "Perrong_Ramp", "Spar_20m", "Stoppbock")]


def run(args) -> subprocess.CompletedProcess:
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def build():
    run([BLENDER, "-b", "--factory-startup", "--python", HERE / "station.py", "--", TMP / "out", HERE / "station.json", TMP / "out/s.blend"])


def imp():
    ASSETS.mkdir(parents=True, exist_ok=True)
    args = [PY, HARNESS / "import_asset.py", "--project", PROJECT, "--texture", ASSETS / "Data/SO_Station_Grafik_BCR.tif"]
    for t in sorted((ASSETS / "Data").glob("SO_Reklam_*_BCR.tif")):
        args += ["--texture", t]
    for f in FBX:
        shutil.copyfile(f, ASSETS / f.name)
        args += ["--model", ASSETS / f.name]
    return run(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "900"])


def plugin(name, src, inp, work, *extra):
    return run([PY, HARNESS / "wb.py", "run", "--plugin", name, "--source", src, "--project", PROJECT, "--world", WORLD,
                "--input", inp, "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "500", *extra])


def probe():
    (TMP / "hall_probe.txt").write_text("T 1400 2740 1760 3040 3\n", encoding="utf-8")
    plugin("SO_HallProbePlugin", ROOT / "tools/hallar/SO_HallProbePlugin.c", TMP / "hall_probe.txt", TMP / "probe")
    out = TMP / "probe/profile/profile/hall_probe_out.txt"
    if out.exists():
        shutil.copyfile(out, TMP / "probe_out.txt")


def site():
    return run([PY, HERE / "tomt.py"])


def gen():
    return run([PY, HERE / "gen_station.py"])


def capture():
    shots = TMP / "shots.txt"
    if len(sys.argv) > 2:                          # bara de namngivna bilderna: run_station.py gen,capture ute_gata,sparet
        want = sys.argv[2].split(",")
        rows = [ln for ln in shots.read_text(encoding="utf-8").splitlines() if ln.split("|")[0] in want]
        shots = TMP / "shots_urval.txt"
        shots.write_text("\n".join(rows) + "\n", encoding="utf-8")
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", shots,
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


def play():
    """GM Play: öppna alla dörrar, gå genom huset med en kula, bilder, spräng huset."""
    ta = TMP / "testaddons" / "SO_StationTest"     # slit-och-släng-addon: modded-klassen måste ligga i Scripts/Game
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_StationTest"\n GUID "5ADA05E57000A5F1"\n TITLE "Station test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_StationPlayGame.c", ta / "Scripts/Game/SO_StationPlayGame.c")
    r = plugin("SO_StationPlayPlugin", HERE / "SO_StationPlayPlugin.c", TMP / "stationtest.txt", TMP / "play", "--stay-open",
               "--dep", "5ADA05E57000A5F1", "--addons-dir", ta.parent)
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
                if ln in seen or not ("[SO] STN" in ln or "SCRIPT    (E)" in ln or "Station" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] STN shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] STN done" in ln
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
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in sys.argv[1].split(","):           # allt i ett svep, sedan släpps låset direkt (ägaren 2026-12-22)
                r = STEPS[s]()
                if r is not None and r.returncode:
                    print("AVBRUTET: steget", s, "misslyckades", flush=True)
                    break
            print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
    finally:
        leave_queue()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
