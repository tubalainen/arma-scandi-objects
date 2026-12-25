r"""Lanthandeln: hela Workbench-slotten under ETT lås (köns namn nordic-butik).

Väntar i kön (min rad först OCH go.txt nämner mig), tar låset, kör stegen i ett svep och släpper låset direkt
efter sista steget (ägaren 2026-12-22: ingen väntetid med låset i handen). Bilder och logg granskas efteråt.
Steg: import, probe, site, gen, capture, play.

    python tools\butik\run_butik.py import,probe,site,gen,capture,play
"""
from __future__ import annotations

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
SESSION = "nordic-butik"
WBQ = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "butik"
PY = sys.executable
AD = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Lanthandel"
SHOPDOOR = "{C97D2037C275C757}Prefabs/Structures/BuildingParts/Doors/DoorSet_ShopModern_E_EXT_A.et"
VILLDOOR = "{96FE174FB59A3532}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_EXT_ST_B_brown.et"
RACK = "{F6CF869062E6EDB0}Prefabs/Props/Furniture/Rack_01_Long.et"


class StegFel(Exception):
    pass


def steps(names):
    """Kör stegen i ordning; ett misslyckat steg stoppar resten och låset släpps."""
    for s in names.split(","):
        try:
            STEPS[s]()
        except StegFel as e:
            print("STEG MISSLYCKADES", s, e, flush=True)
            if s != "probe":              # bilderna går att ta utan mätningen
                return


def run(args) -> subprocess.CompletedProcess:
    """Hänger Workbench (124/127, harnessen har då redan stängt sin egen process) görs ett försök till; sedan släpps låset."""
    for n in (1, 2):
        r = run1(args)
        if r.returncode not in (124, 127):
            break
        print("WORKBENCH HÄNGDE SIG, försök", n, flush=True)
        if n == 2:
            sys.exit("hängde två gånger, släpper låset")
    if r.returncode:
        raise StegFel(f"exit {r.returncode}")
    return r


def run1(args) -> subprocess.CompletedProcess:
    print(">>", " ".join(str(a) for a in args[1:5]), "...", flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-2500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def probe():
    """Dörrarnas gångjärn och lagerhyllornas höjder. Terrängen finns redan i terrang.txt (radhusens mätning)."""
    (TMP / "butik_probe.txt").write_text("\n".join([
        "P " + SHOPDOOR, "K", "P " + VILLDOOR, "K", "P " + RACK, "M a -0.6 0.35 2.6 0", "M b -1.8 0.35 2.6 0"]) + "\n", encoding="utf-8")
    run([PY, HARNESS / "wb.py", "run", "--plugin", "SO_ButikProbePlugin", "--source", HERE / "SO_ButikProbePlugin.c",
         "--project", PROJECT, "--world", WORLD, "--input", TMP / "butik_probe.txt", "--work", TMP / "probe",
         "--tag", "[SO]", "--session", SESSION, "--timeout", "240"])
    out = TMP / "probe/profile/profile/butik_probe_out.txt"
    if out.exists():
        (TMP / "probe_out.txt").write_bytes(out.read_bytes())
        print("probe:", out.stat().st_size, "byte", flush=True)


def site():
    run([PY, HERE / "tomt.py"])


def gen():
    run([PY, HERE / "gen_butik.py", "--layer"])


def imp():
    """FBX:erna kopieras in i modden först när det är vår tur; texturerna ligger redan i Data."""
    args = [PY, HARNESS / "import_asset.py", "--project", PROJECT]
    bara = sys.argv[2].split(",") if len(sys.argv) > 2 else None      # omtag: bara de modeller som ändrats
    for f in [] if bara else sorted((AD / "Data").glob("SO_Butik_*.tif")):
        args += ["--texture", f]
    for f in sorted((TMP / "fbx").glob("*.fbx")):
        if bara and f.stem not in bara:
            continue
        d = AD / f.name
        if not d.exists() or d.read_bytes() != f.read_bytes():
            shutil.copyfile(f, d)
        args += ["--model", d]
    xob = [Path(a).with_suffix(".xob") for a in args if str(a).endswith(".fbx")]
    t0, slut = time.time(), threading.Event()

    def vakt():
        """"Build successful" i loggen räknas som klart: ny tidsstämpel på .xob får harnessen att stänga Workbench direkt."""
        while not slut.wait(3):
            logs = [f for f in (TMP / "imp").rglob("console.log") if f.stat().st_mtime > t0 and f.stat().st_ctime > t0]
            if not logs:
                continue
            txt = max(logs, key=lambda f: f.stat().st_mtime).read_text(encoding="utf-8", errors="replace")
            if all(x.exists() and f'Nordic/Lanthandel/{x.stem}.fbx"' in txt and "Build successful" in txt.rpartition(f'Nordic/Lanthandel/{x.stem}.fbx"')[2] for x in xob) and "[WBB] jobs done" in txt:
                time.sleep(4)
                for x in xob:
                    x.touch()
                print("bygget klart i loggen, tidsstämplar satta", flush=True)
                return

    threading.Thread(target=vakt, daemon=True).start()
    try:
        run(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"])
    finally:
        slut.set()


def capture():
    if len(sys.argv) > 3:                 # omtag: bara utvalda bilder
        w = sys.argv[3].split(",")
        t = [ln for ln in (TMP / "shots.txt").read_text(encoding="utf-8").splitlines() if ln.split("|")[0] in w]
        (TMP / "shots.txt").write_text("\n".join(t) + "\n", encoding="utf-8")
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt",
         "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"])


def play():
    """GM Play: öppna alla dörrar, gå genom huset med en kula, bilder, spräng huset."""
    ta = TMP / "testaddons" / "SO_ButikTest"      # slit-och-släng-addon: modded-klassen måste ligga i Scripts/Game
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_ButikTest"\n GUID "5ADA05E570000002"\n TITLE "Butik test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_ButikPlayGame.c", ta / "Scripts/Game/SO_ButikPlayGame.c")
    r = run([PY, HARNESS / "wb.py", "run", "--plugin", "SO_ButikPlayPlugin", "--source", HERE / "SO_ButikPlayPlugin.c", "--project", PROJECT,
             "--world", WORLD, "--input", TMP / "butiktest.txt", "--work", TMP / "play", "--tag", "[SO]", "--session", SESSION,
             "--timeout", "240", "--stay-open",
               "--dep", "5ADA05E570000002", "--addons-dir", ta.parent])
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
                if ln in seen or not ("[SO] BUT" in ln or "SCRIPT    (E)" in ln or "Butik" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] BUT shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] BUT done" in ln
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


STEPS = {"play": play, "probe": probe, "site": site, "gen": gen, "import": imp, "capture": capture}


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
try:
    with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
        steps(sys.argv[1])
        print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
finally:
    leave_queue()
    print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
