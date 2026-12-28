r"""Lekplatsen: hela Workbench-turen under ETT lås (könamn nordic-lekplats). Bygget ska vara klart före.

    python tools\utemiljo\run_lekplats.py lagg,import,capture [modeller [texturer]]
Rör bara SO_Lek_* och SO_Utemiljo_Lek*. Samma upplägg som run_utemiljo.py.
"""
import math, os, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION, WBQ, PY = "nordic-lekplats", Path(r"Q:\Claude\wb"), sys.executable
PROJECT, TMP = ROOT / "mod/SkandinaviskaObjekt", ROOT / ".tmp/lekplats"
ASSETS = PROJECT / "Assets/Props/Nordic/Utemiljo"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
MODELS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["Lek_Gungor", "Lek_Torn", "Lek_Sandlada", "Lek_Alg", "Lek_Skylt"]
TEXTURES = sys.argv[3].split(",") if len(sys.argv) > 3 else [] if len(sys.argv) > 2 else [f"{n}_{k}" for n in ("LekTra", "LekAnde", "LekSand", "LekPlast") for k in ("BCR", "NMO")] + ["LekSkylt_BCR"]
# (kamera, mål) i lekplatsens egna koordinater; i testvärlden står den på 1602 39 2812, vriden 180 grader
SH = {"allt": ((-1, 2.4, 9.5), (-.6, .9, 0)), "gung_som_agaren": ((-6.6, 1.75, .9), (-4.6, 1.75, -1.4)), "gung_beslag": ((-6.05, 2.15, -.55), (-5.3, 2.14, -1.2)), "gung_kedja": ((-3.6, 1.0, -.1), (-4.35, .62, -1.1)), "gung_fot": ((-6.2, .6, .9), (-5.35, .15, -.15)),
      "torn_fram": ((4.9, 1.9, 1.6), (2.1, 1.3, -2.2)), "torn_bak": ((-.4, 1.8, -5.6), (1.8, 1.3, -3.0)), "torn_dack": ((2.0, 2.05, -4.3), (2.0, 1.2, -2.6)), "torn_kana": ((2.9, 1.0, 1.3), (2.0, .6, -.6)), "torn_nara": ((3.6, 1.7, -1.6), (2.65, 1.5, -2.2)),
      "sand": ((4.6, 1.6, 5.0), (2.9, .1, 3.2)), "sand_nara": ((3.0, .75, 4.2), (3.05, .1, 3.3)), "sand_horn": ((4.6, .75, 4.9), (4.05, .2, 4.35)), "alg": ((1.2, 1.3, 3.9), (-.6, .75, 2.4)), "alg_nara": ((.55, 1.35, 3.3), (-.45, 1.05, 2.7)), "alg_fjader": ((.2, .55, 3.0), (-.6, .28, 2.4)),
      "skylt": ((-4.9, 1.6, 5.2), (-5.6, 1.45, 3.6)), "skylt_bak": ((-6.3, 1.8, 2.4), (-5.6, 1.5, 3.6)), "avstand_25": ((6, 2, 25), (0, 1, 0)), "avstand_60": ((-15, 5, 58), (0, 1, 0))}


def run(args, krav=True):
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    if krav and r.returncode:
        raise SystemExit("AVBRUTET: steget misslyckades")


def lagg():
    run([PY, HERE / "gen_lekplats.py", "lagg"])
    run([PY, ROOT / "tools/ljus/dampa.py"])                                 # färgerna till spelets nivå innan materialen byggs


def imp():
    """import_asset väntar på .xob yngre än sin start; Workbench ger dem .fbx-filens tid: stämpla om när loggen tystnat (HOW.txt)."""
    stopp, t0 = threading.Event(), time.time()

    def stampla():
        while not stopp.wait(2):
            for log in (TMP / "imp").rglob("console.log"):
                m = log.stat().st_mtime
                if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(MODELS):
                    continue
                for x in (ASSETS / f"SO_{n}.xob" for n in MODELS):
                    if x.exists() and x.stat().st_mtime < m:
                        os.utime(x)
                        print(time.strftime("%H:%M:%S"), x.name, "omstämplad", flush=True)
    threading.Thread(target=stampla, daemon=True).start()
    try:
        a = [PY, HARNESS / "import_asset.py", "--project", PROJECT]
        for t in TEXTURES:
            a += ["--texture", ASSETS / f"Data/SO_Utemiljo_{t}.tif"]
        for m in MODELS:
            a += ["--model", ASSETS / f"SO_{m}.fbx"]
        run(a + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"])
    finally:
        stopp.set()
    run([PY, ROOT / "tools/ljus/dampa.py"])                                 # igen: ljusheten räknas ur .edds, som inte fanns före första importen


def capture():
    rad = []
    for k, (a, b) in SH.items():
        if "TAGNING" in os.environ and k not in os.environ["TAGNING"].split(","):
            continue
        a, b = ((1602 - p[0], 39 + p[1], 2812 - p[2]) for p in (a, b))
        n = math.dist(a, b)
        rad.append(f"{k}|{a[0]:.3f} {a[1]:.3f} {a[2]:.3f}|" + " ".join(f"{(q - p) / n:.4f}" for p, q in zip(a, b)))
    (TMP / "shots.txt").write_text("\n".join(rad) + "\n", encoding="utf-8")
    run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", WORLD, "--shots", TMP / "shots.txt", "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"], False)


def min_tur():
    q = [r for r in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if r.strip() and not r.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION and not (WBQ / "wb.lock").exists()


if __name__ == "__main__":
    while not min_tur():
        time.sleep(10)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in sys.argv[1].split(","):
                {"lagg": lagg, "import": imp, "capture": capture}[s]()
            print("STEPS DONE", time.strftime("%H:%M:%S"), flush=True)
    finally:
        raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
        (WBQ / "queue.txt").write_bytes("".join(r for r in raw.splitlines(keepends=True) if r.split("|")[0].strip() != SESSION).encode("utf-8", errors="surrogateescape"))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
