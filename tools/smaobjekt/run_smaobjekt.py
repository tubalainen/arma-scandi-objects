r"""Småobjekten: hela Workbench-slotten under ETT lås (köns namn nordic-smaobjekt).

Väntar tills min rad är först i kön OCH go.txt nämner mig, tar låset, kör stegen i ett svep, släpper låset direkt
och tar bort bara min egen rad. Import eller gen som misslyckas avbryter, så att ingen tid går åt till följdfel.
probe behövs bara om .tmp\smaobjekt\probe_out.txt saknas (samma mätning som radhusens).

    python tools\smaobjekt\run_smaobjekt.py import,site,gen,capture

play körs inte i den egna turen: speltestet är samlat för alla objekt (NOTES.md, "Samlat speltest").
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
SESSION = "nordic-smaobjekt"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = ROOT / "mod" / "SkandinaviskaObjekt"
ASSETS = PROJECT / "Assets/Props/Nordic/Smaobjekt"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "smaobjekt"
PY = sys.executable
MODELS = ["Anslagstavla", "Anslagstavla_Tatort", "Anslagstavla_Sliten", "Anslagstavla_Land", "Brevlada", "Brevlada_Rad3", "Brevlada_Rad6", "Postlada_Gul", "Postlada_Bla", "Mjolkpall", "Kakelugn_Rund", "Kakelugn_Rak",
          "Telefonkiosk", "Telefonkiosk_Dorr", "Telefonkiosk_Glas", "Telefonkiosk_Ruin", "Korvkiosk", "Korvkiosk_Dorr", "Korvkiosk_Ruin"]
if len(sys.argv) > 2:                                # bara vissa modeller, t.ex. Korvkiosk,Korvkiosk_Dorr; då importeras inga texturer
    MODELS = sys.argv[2].split(",")
TEXTURES = ["Grafik_BCR", "TavlaSliten_BCR", "TavlaLand_BCR", "KakelVit_BCR", "KakelBlom_BCR", "Kakel_NMO"]
if len(sys.argv) > 2:
    TEXTURES = []
BASH = Path(r"C:\Program Files\Git\bin\bash.exe")


def run(args) -> subprocess.CompletedProcess:
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def must(args):
    if run(args).returncode:
        raise SystemExit("AVBRUTET: steget misslyckades")


def build():
    run([BASH, "tools/smaobjekt/bygg.sh"])


def stampla(stopp):
    """wb.py väntar på .xob-filer yngre än sin egen start, men de får en äldre tidsstämpel (HOW.txt): stämpla om när allt är byggt."""
    t0, n = time.time(), len(MODELS) + len(TEXTURES)
    while not stopp.wait(3):
        for log in (TMP / "imp").rglob("console.log"):
            if log.stat().st_mtime > t0 and log.read_text(encoding="utf-8", errors="replace").count("Build successful") >= n:
                for m in MODELS:
                    os.utime(ASSETS / f"SO_{m}.xob")
                print("xob omstämplade", flush=True)
                return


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
        args += ["--texture", ASSETS / f"Data/SO_Smaobjekt_{t}.tif"]
    for m in MODELS:
        args += ["--model", ASSETS / f"SO_{m}.fbx"]
    must(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"])


def plugin(name, src, inp, work, *extra):
    return run([PY, HARNESS / "wb.py", "run", "--plugin", name, "--source", src, "--project", PROJECT, "--world", WORLD,
                "--input", inp, "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "500", *extra])


def probe():
    (TMP / "hall_probe.txt").write_text("T 1400 2780 1760 3040 3\n", encoding="utf-8")
    plugin("SO_HallProbePlugin", ROOT / "tools/hallar/SO_HallProbePlugin.c", TMP / "hall_probe.txt", TMP / "probe")
    out = TMP / "probe/profile/profile/hall_probe_out.txt"
    if out.exists():
        shutil.copyfile(out, TMP / "probe_out.txt")


def site():
    must([PY, HERE / "tomt.py", "ny"])


def gen():
    must([PY, HERE / "gen_smaobjekt.py"])


def capture():
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


def play():
    """GM Play: öppna dörrarna, gå in med en kula, bilder, spräng kiosker och rekvisita."""
    ta = TMP / "testaddons" / "SO_SmaTest"          # slit-och-släng-addon: modded-klassen måste ligga i Scripts/Game
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_SmaTest"\n GUID "5ADA05E570000002"\n TITLE "Smaobjekt test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_SmaPlayGame.c", ta / "Scripts/Game/SO_SmaPlayGame.c")
    r = plugin("SO_SmaPlayPlugin", HERE / "SO_SmaPlayPlugin.c", TMP / "smatest.txt", TMP / "play", "--stay-open",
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
                if ln in seen or not ("[SO] SMA" in ln or "SCRIPT    (E)" in ln or "SO_Sma" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] SMA shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] SMA done" in ln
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
            for s in sys.argv[1].split(","):
                STEPS[s]()
            print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
    finally:
        leave_queue()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
