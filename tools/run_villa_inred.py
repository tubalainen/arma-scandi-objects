r"""Villa 60-70, inredning: hela Workbench-slotten under ETT lås (kön: raden "nordic-villa", go.txt).

1. Väntar tills nordic-villa är först i Q:\Claude\wb\queue.txt och go.txt säger nordic-villa.
2. Mäter huset och möblerna (SO_VillaProbePlugin), ritar planen (villa_inred.py plan),
   skriver .tmp\villa\inred\probe.done.
   Sedan i samma svep: villa_inred.py check --fix (flyttar/utelämnar det som krockar), gen_villa.py och
   bilderna ur json:ens "shots". Inget väntar på kommandon: rättningar samlas till en ny kort tur.
4. Släpper låset och tar bort sin rad ur queue.txt.

    python tools\run_villa_inred.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NAME = "nordic-villa"
QDIR = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "villa" / "inred"
CMD, DONE, PDONE = TMP / "cmd.txt", TMP / "cmd.done", TMP / "probe.done"
PY = sys.executable


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    print(">>", " ".join(a if " " not in a else f'"{a}"' for a in args[:5]), "...", flush=True)
    r = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, **kw)
    print(r.stdout[-4000:], r.stderr[-1500:], flush=True)
    return r


def head_is_me() -> bool:
    lines = [l for l in (QDIR / "queue.txt").read_text(encoding="utf-8", errors="replace").splitlines()
             if l.strip() and not l.lstrip().startswith("#")]
    go = (QDIR / "go.txt").read_text(encoding="utf-8-sig", errors="replace").strip() if (QDIR / "go.txt").exists() else ""
    return bool(lines) and lines[0].split("|")[0].strip() == NAME and go.split("|")[0].strip() == NAME


def drop_queue_line() -> None:
    q = QDIR / "queue.txt"
    lines = q.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    q.write_text("".join(l for l in lines if l.split("|")[0].strip() != NAME), encoding="utf-8")


def probe() -> bool:
    run([PY, str(ROOT / "tools" / "villa_inred.py"), "input"])
    out = TMP / "probe" / "profile" / "profile" / "villa_probe_out.txt"
    out.unlink(missing_ok=True)
    run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_VillaProbePlugin",
         "--source", str(ROOT / "tools" / "plugins" / "SO_VillaProbePlugin.c"), "--project", PROJECT,
         "--world", WORLD, "--input", str(TMP / "villa_probe.txt"), "--work", str(TMP / "probe"),
         "--tag", "[SO]", "--session", NAME, "--timeout", "900", "--no-lock"])
    text = out.read_text(encoding="utf-8", errors="replace") if out.exists() else ""
    ok = text.count("\nG ") > 1000 and "SO_Villa60_t_Sv" in text
    print("MÄTNING", "OK" if ok else "MISSLYCKAD", text.count("\nG "), "rutnätspunkter", flush=True)
    if ok:
        run([PY, str(ROOT / "tools" / "villa_inred.py"), "plan"])
    return ok


def shots() -> str:
    """bilder ur villa_inred.json "shots": [namn, x, y, z, dx, dy, dz] i husets lokala koordinater (TegelRod)"""
    pos = json.loads((ROOT / ".tmp" / "villa" / "positions.json").read_text(encoding="utf-8"))["TegelRod"]
    L = json.loads((ROOT / "tools" / "villa_inred.json").read_text(encoding="utf-8"))
    return "".join(f"{n}|{pos[0] + x:.2f} {pos[1] + y:.2f} {pos[2] + z:.2f}|{dx} {dy} {dz}\n"
                   for n, x, y, z, dx, dy, dz in L.get("shots", []))


def capture(text: str) -> None:
    (TMP / "shots.txt").write_text(text, encoding="utf-8")
    run([PY, str(HARNESS / "capture.py"), "--project", PROJECT, "--world", WORLD,
         "--shots", str(TMP / "shots.txt"), "--out-dir", str(TMP / "shots"), "--work", str(TMP / "cap"),
         "--session", NAME, "--timeout", "600", "--no-lock"])


TMP.mkdir(parents=True, exist_ok=True)
for f in (CMD, DONE, PDONE):
    f.unlink(missing_ok=True)
LOCK = QDIR / "wb.lock"


def take_lock() -> bool:
    """wb.lock tas BARA när raden står först OCH go.txt nämner nordic-villa, och bara om ingen låsfil finns.
    Skapas atomärt (O_EXCL) med innehållet i samma skrivning; misslyckas skrivningen tas filen bort igen.
    Andras låsfiler rörs aldrig."""
    if not head_is_me() or LOCK.exists():
        return False
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return False
    try:
        os.write(fd, f"{NAME}|{os.getpid()}|{time.strftime('%Y-%m-%dT%H:%M:%S')}".encode())
        os.close(fd)
        return True
    except OSError as e:
        print("LÅSFILEN GICK INTE ATT SKRIVA:", e, flush=True)
        try:
            os.close(fd)
        except OSError:
            pass
        LOCK.unlink(missing_ok=True)
        return False


def release_lock() -> None:
    try:
        if LOCK.read_text(encoding="utf-8", errors="replace").startswith(NAME + "|"):
            LOCK.unlink()
    except OSError as e:
        print("LÅSET KUNDE INTE TAS BORT:", e, flush=True)


t0 = time.time()
while not take_lock():
    if time.time() - t0 > 12 * 3600:
        print("GAV UPP: inte min tur efter 12 h", flush=True)
        sys.exit(3)
    time.sleep(20)
print("MIN TUR, låset taget", time.strftime("%H:%M:%S"), flush=True)
try:
    # allt i ett svep (ägaren: maximera WB-tiden, minimera ställtiden); granskning och rättningar efteråt
    ok = True if "--bilder" in sys.argv else probe()   # --bilder: bara gen + provbilder (mätningen finns redan)
    if ok:
        run([PY, str(ROOT / "tools" / "villa_inred.py"), "check", "--fix"])
        run([PY, str(ROOT / "tools" / "villa_inred.py"), "speltest"])
        run([PY, str(ROOT / "tools" / "gen_villa.py")])
        if shots():
            capture(shots())
    PDONE.write_text("ok" if ok else "MÄTNINGEN MISSLYCKADES", encoding="utf-8")
finally:
    release_lock()
    drop_queue_line()
    print("DONE, kön och låset släppta", time.strftime("%H:%M:%S"), flush=True)
