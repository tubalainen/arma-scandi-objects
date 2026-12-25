r"""Villa 60-70: hela Workbench-slotten under ETT lås (kön: raden "nordic-villa", go.txt).

1. Väntar tills nordic-villa är först i Q:\Claude\wb\queue.txt och go.txt säger nordic-villa.
2. gen_villa.py, placerar de fyra husen i SO_Test_GM (SO_VillaPlacePlugin, en gång), bilder ute/inne.
3. Skriver .tmp\villa\stage1.done och väntar på kommandon i .tmp\villa\cmd.txt:
   "gen" (generera om), "capture" (samma bilder igen), "capture <name|x y z|dx dy dz;...>", "stop".
4. Släpper låset och tar bort sin rad ur queue.txt.

    python tools\run_villa.py
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NAME = "nordic-villa"
QDIR = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
LAYER = ROOT / "mod" / "SkandinaviskaObjekt" / "Worlds" / "SO_Test_GM_Layers" / "default.layer"
TMP = ROOT / ".tmp" / "villa"
CMD = TMP / "cmd.txt"
DONE = TMP / "stage1.done"
PY = sys.executable
GUIDS = json.loads((ROOT / "tools" / "villa_guids.json").read_text())
P = "Prefabs/Structures/Houses/Nordic/Villa60/"
ORDER = ["TegelRod", "PanelBrun", "PanelGul", "Debug"]


def ref(name: str) -> str:
    rel = P + f"SO_Villa60_{name}.et"
    return f"{{{GUIDS[rel]}}}{rel}"


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    print(">>", " ".join(a if " " not in a else f'"{a}"' for a in args[:5]), "...", flush=True)
    r = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, **kw)
    print(r.stdout[-3000:], r.stderr[-1500:], flush=True)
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


def gen() -> None:
    run([PY, str(ROOT / "tools" / "gen_villa.py")])


def existing_xz() -> list[tuple[float, float]]:
    return [(float(m[0]), float(m[2])) for m in
            re.findall(r"coords (\S+) (\S+) (\S+)", LAYER.read_text(encoding="utf-8", errors="replace"))]


def pick_spots(n: int) -> list[tuple[float, float]]:
    taken = existing_xz()
    spots = []
    for z in (2810, 2790, 2900, 2930, 2770):
        for x in range(1440, 1740, 32):
            if all(math.hypot(x - a, z - b) > 32 for a, b in taken + spots):
                spots.append((float(x), float(z)))
                if len(spots) == n:
                    return spots
    return spots


def place() -> dict[str, tuple[float, float, float]]:
    text = LAYER.read_text(encoding="utf-8", errors="replace")
    pos = {}
    if "SO_Villa60_" in text:
        print("redan placerade", flush=True)
    else:
        spots = pick_spots(len(ORDER))
        (TMP / "villa_place.txt").write_text("".join(f"{ref(n)}|{x:g} {z:g}\n" for n, (x, z) in zip(ORDER, spots)),
                                             encoding="utf-8")
        run([PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_VillaPlacePlugin",
             "--source", str(ROOT / "tools" / "plugins" / "SO_VillaPlacePlugin.c"), "--project", PROJECT,
             "--world", WORLD, "--input", str(TMP / "villa_place.txt"), "--work", str(TMP / "place"),
             "--tag", "[SO]", "--session", NAME, "--timeout", "300", "--no-lock"])
        out = TMP / "place" / "profile" / "profile" / "villa_placed.txt"
        print(out.read_text(encoding="utf-8", errors="replace") if out.exists() else "INGEN RAPPORT", flush=True)
    # positioner ur lagret (y = terrängens höjd ur rapporten om den finns, annars 0 + capture-höjd)
    rep = TMP / "place" / "profile" / "profile" / "villa_placed.txt"
    ys = {}
    if rep.exists():
        for line in rep.read_text(encoding="utf-8", errors="replace").splitlines():
            f = line.split("|")
            if len(f) > 4 and "SO_Villa60_" in f[0]:
                x, y, z = (float(v) for v in f[4].split())
                ys[f[0].split("SO_Villa60_")[1].split(".et")[0]] = (x, y, z)
    pos.update(ys)
    (TMP / "positions.json").write_text(json.dumps(pos, indent=1), encoding="utf-8")
    return pos


def shots(pos) -> str:
    s = []
    for name, (x, y, z) in pos.items():
        s.append(f"E_{name}_SO|{x + 17:.1f} {y + 5:.1f} {z - 17:.1f}|-0.68 -0.2 0.7")
        if name == "Debug":
            s.append(f"E_{name}_NV|{x - 17:.1f} {y + 5:.1f} {z + 17:.1f}|0.68 -0.2 -0.7")
            continue
        s.append(f"E_{name}_NV|{x - 17:.1f} {y + 5:.1f} {z + 17:.1f}|0.68 -0.2 -0.7")
        s.append(f"F_{name}|{x + 90:.1f} {y + 25:.1f} {z - 110:.1f}|-0.63 -0.17 0.76")
    x, y, z = pos.get("TegelRod", next(iter(pos.values())))
    # interiör (möbleringens koordinater är husets lokala; huset står med vinkel 0)
    s += [f"I_tavla_V2|{x + 1.3:.2f} {y + 1.75:.2f} {z + 2.2:.2f}|1 -0.1 0",          # SmallV2 vid (3.77, 2.21), vetter mot väst
          f"I_tavla_Big|{x - 7.4:.2f} {y + 1.85:.2f} {z + 1.64:.2f}|-1 -0.1 0",         # Big_01 vid (-10.13, 1.64), mot öst
          f"I_tavla_V7|{x - 1.9:.2f} {y + 1.75:.2f} {z - 3.0:.2f}|1 -0.1 -0.2",         # SmallV7 vid (0.57, -3.56)
          f"I_kok_matta|{x + 1.2:.2f} {y + 2.0:.2f} {z + 1.0:.2f}|-0.75 -0.55 0.4",     # matta under bordet (-0.96, 2.72)
          f"I_byra_foto|{x - 7.6:.2f} {y + 1.9:.2f} {z + 0.6:.2f}|0 -0.45 -1"]          # fotoram på byrån (-7.76, -1.17)
    return "\n".join(s) + "\n"


def capture(text: str) -> None:
    (TMP / "shots.txt").write_text(text, encoding="utf-8")
    run([PY, str(HARNESS / "capture.py"), "--project", PROJECT, "--world", WORLD,
         "--shots", str(TMP / "shots.txt"), "--out-dir", str(TMP / "shots"), "--work", str(TMP / "cap"),
         "--session", NAME, "--timeout", "600", "--no-lock"])
    print("CAPTURE DONE", flush=True)


TMP.mkdir(parents=True, exist_ok=True)
CMD.unlink(missing_ok=True)
DONE.unlink(missing_ok=True)
t0 = time.time()
while not head_is_me():
    if time.time() - t0 > 5 * 3600:
        print("GAV UPP: inte min tur efter 5 h", flush=True)
        sys.exit(3)
    time.sleep(20)
print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
lock = wb.WorkbenchLock(QDIR / "wb.lock", NAME)
try:
    with lock:
        gen()
        pos = place()
        print("POS", pos, flush=True)
        SH = shots(pos) if pos else ""
        if SH:
            capture(SH)
        DONE.write_text("ok", encoding="utf-8")
        import os
        deadline = time.time() + (0 if os.environ.get("SO_AUTOSTOP") else 40 * 60)
        while time.time() < deadline:
            if CMD.exists():
                cmd = CMD.read_text(encoding="utf-8").strip()
                CMD.unlink()
                DONE.unlink(missing_ok=True)
                print("CMD", cmd, flush=True)
                if cmd == "gen":
                    gen()
                elif cmd.startswith("capture"):
                    capture(cmd[7:].strip().replace(";", "\n") + "\n" if cmd[7:].strip() else SH)
                elif cmd == "stop":
                    break
                DONE.write_text("ok " + cmd, encoding="utf-8")
            time.sleep(2)
finally:
    drop_queue_line()
    print("DONE, kön och låset släppta", flush=True)
