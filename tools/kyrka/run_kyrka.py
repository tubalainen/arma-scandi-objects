r"""Kyrkan: hela Workbench-slotten under ETT lås (köns regler: Q:\Claude\wb\HOW.txt).

Väntar tills kön har nordic-kyrka först OCH go.txt namnger nordic-kyrka, tar låset och kör stegen i
SO_STEPS (standard probe,tex,gen,capture). Sedan väntar den på kommandon i .tmp\kyrka\cmd.txt:
"probe", "tex", "gen", "capture [namn|x y z|dx dy dz;...]", "play", "stop". Släpper låset när den
är klar och tar då bort sin rad ur kön.

    python tools\kyrka\run_kyrka.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
KY = ROOT / "tools" / "kyrka"
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

NAME = "nordic-kyrka"
WBDIR = Path(r"Q:\Claude\wb")
PROJECT = str(ROOT / "mod" / "SkandinaviskaObjekt")
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
TMP = ROOT / ".tmp" / "kyrka"
TMP.mkdir(parents=True, exist_ok=True)
CMD = TMP / "cmd.txt"
PY = sys.executable
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
TEX = MOD / "Assets/Structures/Cultural/Nordic/Kyrka/Data/SO_Kyrka_EXT_MLOD_BCR.tif"

PROBE = [
    "{0FD764569422DBA7}Prefabs/Structures/Cultural/Churches/ChurchSmall_E_01/ChurchSmall_E_01.et|rays",
    "{6D9E298A75CC9188}Prefabs/Props/Furniture/BenchChurch_Small_01.et",
    "{3EFC4D60641C6DD8}Prefabs/Structures/BuildingParts/Cultural/AltarChurch_01_small.et",
    "{811DAFCBCF0ECBEF}Prefabs/Structures/BuildingParts/Cultural/ChurchFont_01_decor.et",
    "{F7BB38C6DC5BF74B}Prefabs/Structures/BuildingParts/Cultural/OrganChurch_01.et",
    "{14DCD9110C113CA2}Prefabs/Structures/BuildingParts/Cultural/Crucifix_01.et",
    "{0BB4B21E4F560431}Prefabs/Props/Furniture/Chest_01.et",
    "{29BA0E995E24468D}Prefabs/Props/Furniture/PlantRoom_03.et",
    "{8D02D72F4E79F36C}Prefabs/Props/Furniture/Chandelier_01.et",
    "{F5B5608E37C75332}Prefabs/Props/Civilian/CandleHolderDecorative_01/CandleHolderDecorative_01.et",
    "{9E939BD958DD48D1}Prefabs/Props/Decorations/Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_begonia_white.et",
    "{D59EB33D6E33BAD5}Prefabs/Props/Civilian/SheetMusicBook_E_01_open_V1.et",
    "{D5C3CF5996B43A27}Prefabs/Props/Civilian/BasketWicker_01.et",
    "{0692BB439764BB1E}Prefabs/Props/Civilian/Notebook_01_base.et",
    "{C7350AA441D944CA}Prefabs/Structures/BuildingParts/Cultural/PaintingCalvary_01/PaintingCalvary_01_v03.et",
    "{672B49902D484FBE}Prefabs/Structures/BuildingParts/Doors/Door_ChurchSmall_E_01_left_EXT_COV.et",
    "{EAE10A0BD7754047}Prefabs/Structures/BuildingParts/Doors/Door_ChurchSmall_E_01_right_EXT_COV.et",
    "{56FB185A7697E02A}Prefabs/Props/Furniture/Carpet_03_base.et",
    "{E0A5A913B93AC7AA}Prefabs/Props/Decorations/Paintings/PaintingBig_01_V3.et",
    "{32A8909F76A32A71}Prefabs/Props/Decorations/Paintings/PaintingBig_02_V5.et",
    "{451120716704276F}Prefabs/Props/Decorations/Paintings/PaintingSmall_01_V2.et",
    "{FB482D1D1459459A}Prefabs/Props/Decorations/Paintings/PaintingSmall_02_V7.et",
]


def rays() -> str:
    out = []
    for i in range(-26, 22):
        z = i * 0.5
        out.append(f"up_{z:g} 0 1.6 {z:g} 0 1 0 30")
        out.append(f"dn_{z:g} 0 1.6 {z:g} 0 -1 0 6")
        for y in (1.6, 2.6):
            out.append(f"xp_{y:g}_{z:g} 0 {y:g} {z:g} 1 0 0 15")
            out.append(f"xn_{y:g}_{z:g} 0 {y:g} {z:g} -1 0 0 15")
    for x in (-3, -1.5, 0, 1.5, 3):
        for y in (1.0, 2.0, 5.0):
            out.append(f"zp_{x:g}_{y:g} {x:g} {y:g} 0 0 0 1 25")
            out.append(f"zn_{x:g}_{y:g} {x:g} {y:g} 0 0 0 -1 25")
    # läktare/tornvåningar: nedåt och uppåt från 6 m höjd
    for x in (-3, -1.5, 0, 1.5, 3):
        for i in range(0, 21):
            z = i * 0.5
            out.append(f"gd_{x:g}_{z:g} {x:g} 6 {z:g} 0 -1 0 6")
            out.append(f"gu_{x:g}_{z:g} {x:g} 6 {z:g} 0 1 0 20")
    # tvärs i koret/absiden och vapenhuset
    for z in (-12, -11, -10, -9, -8, 5, 6, 7, 8):
        out.append(f"ap_{z:g} 0 1.6 {z:g} 1 0 0 10")
        out.append(f"an_{z:g} 0 1.6 {z:g} -1 0 0 10")
    return "\n".join(out) + "\n"


def cands() -> str:
    return "\n".join(f"{x} {z}" for x in range(1440, 1741, 20) for z in range(2790, 2931, 15)) + "\n"


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    print(">>", " ".join(a if " " not in a else f'"{a}"' for a in args[:5]), "...", flush=True)
    r = subprocess.run(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, **kw)
    print(r.stdout[-3000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def probe() -> None:
    w = TMP / "probe"
    (TMP / "probe_in").mkdir(exist_ok=True)
    (TMP / "probe_in" / "probe.txt").write_text("\n".join(PROBE) + "\n", encoding="utf-8")
    (TMP / "probe_in" / "rays.txt").write_text(rays(), encoding="utf-8")
    (TMP / "probe_in" / "cands.txt").write_text(cands(), encoding="utf-8")
    args = [PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_KyrkaProbePlugin",
            "--source", str(KY / "SO_KyrkaProbePlugin.c"), "--project", PROJECT, "--world", WORLD,
            "--work", str(w), "--tag", "[SO]", "--session", NAME, "--timeout", "400"]
    for f in ("probe.txt", "rays.txt", "cands.txt"):
        args += ["--input", str(TMP / "probe_in" / f)]
    run(args)
    out = w / "profile" / "profile" / "probe_out.txt"
    if out.exists():
        (KY / "kyrka_probe.txt").write_text(out.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
        print("PROBE OK", sum(1 for _ in out.open(encoding="utf-8", errors="replace")), "rader", flush=True)
    else:
        print("PROBE: ingen utfil", flush=True)


def probe2() -> None:
    """Laddar den nya kyrkan själv: barnen (väntat: vanillans minus 6 fönsterluckor plus möbleringen)
    och fel i loggen som nämner kyrkans filer."""
    meta = MOD / "Prefabs/Structures/Cultural/Nordic/SO_Kyrka_Landsort.et.meta"
    ref = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', meta.read_text(encoding="utf-8")).group(1)
    w = TMP / "probe2"
    (TMP / "probe2_in").mkdir(exist_ok=True)
    (TMP / "probe2_in" / "probe.txt").write_text(ref + "\n", encoding="utf-8")
    (TMP / "probe2_in" / "rays.txt").write_text("", encoding="utf-8")
    (TMP / "probe2_in" / "cands.txt").write_text("", encoding="utf-8")
    args = [PY, str(HARNESS / "wb.py"), "run", "--plugin", "SO_KyrkaProbePlugin",
            "--source", str(KY / "SO_KyrkaProbePlugin.c"), "--project", PROJECT, "--world", WORLD,
            "--work", str(w), "--tag", "[SO]", "--session", NAME, "--timeout", "400"]
    for f in ("probe.txt", "rays.txt", "cands.txt"):
        args += ["--input", str(TMP / "probe2_in" / f)]
    run(args)
    out = w / "profile" / "profile" / "probe_out.txt"
    if out.exists():
        txt = out.read_text(encoding="utf-8", errors="replace")
        (KY / "kyrka_probe2.txt").write_text(txt, encoding="utf-8")
        kids = [ln for ln in txt.splitlines() if ln.startswith(" CHILD")]
        print("PROBE2", "FAIL" if "FAIL" in txt else "OK", len(kids), "barn;",
              sum("shutter" in k for k in kids), "luckor;", sum("Kyrka_Landsort_furniture" in k for k in kids), "möblering", flush=True)
    for lg in w.rglob("*.log"):
        for ln in lg.read_text(encoding="utf-8", errors="replace").splitlines():
            if "Kyrka" in ln and re.search(r"(?i)error|warn|fail|cannot|missing", ln):
                print("LOG", lg.name, ln[:300], flush=True)


def tex() -> None:
    run([PY, str(KY / "make_mlod.py"), str(TMP / "ext_mlod.png"), str(TEX)])
    run([PY, str(HARNESS / "import_asset.py"), "--project", PROJECT, "--texture", str(TEX),
         "--work", str(TMP / "imp"), "--session", NAME, "--timeout", "400"])


def gen() -> None:
    run([PY, str(KY / "gen_kyrka.py")])


def konst() -> None:
    """Kyrkkonsten (tools/kyrka/kyrkkonst.py): importera de TIF som saknar .edds eller är nyare,
    skriv material och prefabs, möblera om kyrkan."""
    run([PY, str(KY / "kyrkkonst.py"), "tex"])
    data = MOD / "Assets/Props/Decorations/Kyrka/Data"
    tifs = [p for p in sorted(data.glob("SO_Kyrkkonst_*_BCR.tif"))
            if not p.with_suffix(".edds").exists() or p.stat().st_mtime > p.with_suffix(".edds").stat().st_mtime]
    if tifs:
        args = [PY, str(HARNESS / "import_asset.py"), "--project", PROJECT, "--work", str(TMP / "imp_konst"),
                "--timeout", "600"]
        for p in tifs:
            args += ["--texture", str(p)]
        run(args)
    print("KONST importerade", len(tifs), flush=True)
    run([PY, str(KY / "kyrkkonst.py"), "gen"])
    gen()


# bilder i kyrkans egen ram (altaret mot lokal -z, tornet mot +z), y över marken vid origo
SHOTS_LOCAL = [
    ("K_ute_sida", (-24, 2.5, -2), (1, -0.1, 0.15)),
    ("K_ute_torn", (14, 6, 26), (-0.5, -0.2, -1)),
    ("K_ute_kor", (8, 3, -30), (-0.25, -0.08, 1)),
    ("K_fjarran", (-150, 30, 150), (1, -0.18, -1)),
    ("K_skepp_mot_altare", (0, 1.9, 3.0), (0, -0.12, -1)),
    ("K_skepp_mot_torn", (0, 1.9, -6.5), (0, -0.05, 1)),
    ("K_skepp_vagg", (1.2, 1.8, -1.5), (-1, -0.05, 0.35)),
    ("K_vapenhus", (0, 1.8, 7.0), (0.2, -0.1, -1)),
    ("K_altartavla", (0, 1.8, -6.5), (0, 0.02, -1)),
    ("K_psalmtavla", (0.4, 1.9, -3.5), (1, 0.05, -0.9)),
    ("K_bokbord", (-0.6, 1.7, 5.4), (1, -0.25, 0.9)),
    ("K_norra_vaggen", (0.8, 1.8, 2.5), (-1, -0.05, -0.6)),
]


def to_world(pl: dict, p, d=None):
    import math
    t = math.radians(pl.get("yaw", 0))
    def r(x, z):
        return x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)
    wx, wz = r(p[0], p[2])
    pos = (pl["x"] + wx, pl["ground"] + p[1], pl["z"] + wz)
    if d is None:
        return pos
    dx, dz = r(d[0], d[2])
    return pos, (dx, d[1], dz)


def capture(shots: str | None = None) -> None:
    pl = json.loads((KY / "kyrka_placering.json").read_text(encoding="utf-8")) if (KY / "kyrka_placering.json").exists() else None
    if shots is None:
        if not pl:
            print("capture: ingen placering", flush=True)
            return
        rows = []
        for n, p, d in SHOTS_LOCAL:
            wp, wd = to_world(pl, p, d)
            rows.append(f"{n}|{wp[0]:.2f} {wp[1]:.2f} {wp[2]:.2f}|{wd[0]:.3f} {wd[1]:.3f} {wd[2]:.3f}")
        shots = "\n".join(rows) + "\n"
    (TMP / "shots.txt").write_text(shots, encoding="utf-8")
    run([PY, str(HARNESS / "capture.py"), "--project", PROJECT, "--world", WORLD,
         "--shots", str(TMP / "shots.txt"), "--out-dir", str(TMP / "shots"), "--work", str(TMP / "cap"),
         "--session", NAME, "--timeout", "500"])


def play(lock: wb.WorkbenchLock) -> bool:
    pl = json.loads((KY / "kyrka_placering.json").read_text(encoding="utf-8"))
    wp, wd = to_world(pl, (-26, 3, 0), (1, -0.08, 0))
    (TMP / "cam.txt").write_text(f"{wp[0]:.2f} {wp[1]:.2f} {wp[2]:.2f}|{wd[0]:.3f} {wd[1]:.3f} {wd[2]:.3f}\n", encoding="utf-8")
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


def go_is_me() -> bool:
    try:
        return (WBDIR / "go.txt").read_text(encoding="utf-8-sig").split("|")[0].strip() == NAME
    except OSError:
        return False


def drop_queue_line() -> None:
    q = WBDIR / "queue.txt"
    lines = q.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    keep = [ln for ln in lines if ln.split("|")[0].strip() != NAME]
    if len(keep) != len(lines):
        q.write_text("".join(keep), encoding="utf-8", newline="")
        print("köraden borttagen", flush=True)


lock = wb.WorkbenchLock(WBDIR / "wb.lock", NAME)
print("väntar på kön och go.txt ...", flush=True)
shown = 0.0
while not (lock.is_me(lock.queue_head() or "") and go_is_me()):
    if time.time() - shown > 300:
        print(time.strftime("%H:%M:%S"), "head", lock.queue_head(), "| go", (WBDIR / "go.txt").read_text(encoding="utf-8-sig").strip() if (WBDIR / "go.txt").exists() else "-", flush=True)
        shown = time.time()
    time.sleep(10)
CMD.unlink(missing_ok=True)
handed = False
with lock:
    print("SLOT START", time.strftime("%H:%M:%S"), flush=True)
    for step in os.environ.get("SO_STEPS", "probe,tex,gen,probe2,capture").split(","):
        {"probe": probe, "tex": tex, "gen": gen, "probe2": probe2, "capture": capture, "konst": konst}[step]()
    print("STEPS DONE, väntar på", CMD, flush=True)
    deadline = time.time() + int(os.environ.get("SO_WAIT_MIN", "30")) * 60
    while time.time() < deadline:
        if CMD.exists():
            cmd = CMD.read_text(encoding="utf-8").strip()
            CMD.unlink()
            print("CMD", cmd, flush=True)
            if cmd == "probe":
                probe()
            elif cmd == "probe2":
                probe2()
            elif cmd == "tex":
                tex()
            elif cmd == "konst":
                konst()
            elif cmd.startswith("gen"):
                if cmd[3:].strip() in ("0", "1"):
                    os.environ["SO_DOOR_FLIP"] = cmd[3:].strip()
                gen()
            elif cmd.startswith("capture"):
                capture(cmd[7:].strip().replace(";", "\n") + "\n" if cmd[7:].strip() else None)
            elif cmd == "play":
                handed = play(lock)
                break
            elif cmd == "stop":
                break
            print("CMD DONE", cmd, flush=True)
            deadline = time.time() + int(os.environ.get("SO_WAIT_MIN", "30")) * 60
        time.sleep(2)
if not handed:
    drop_queue_line()       # med Workbench öppet (play) står raden kvar tills ägaren stänger
print("DONE", "(Workbench lämnad öppen med låset)" if handed else "", flush=True)
