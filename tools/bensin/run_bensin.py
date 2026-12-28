r"""Bensinstationen: hela Workbench-sloten under ETT lås (köns namn nordic-bensin).

Väntar tills raden är först i kön OCH go.txt nämner nordic-bensin. Sedan: import, mätning (dörrar, tomt), prefabs + lager,
bilder. Dörrar, gångvägar och rivning provas i den gemensamma körningen. Låset släpps direkt efteråt; rättningar tas i en ny tur: run_bensin.py gen,capture
"""
import json, math, os, re, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
HARN = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARN))
import capture as cap  # noqa: E402
import wb  # noqa: E402
import shutil  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
S = "nordic-bensin"
MOD = ROOT / "mod" / "SkandinaviskaObjekt"
A = MOD / "Assets/Structures/Commercial/Nordic/Bensin"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
T = ROOT / ".tmp" / "bensin"
WB = Path(r"Q:\Claude\wb")
CMD = T / "cmd.txt"
PY = sys.executable
OK = {}
NYTT = []


def run(n, a):
    print("==", n, time.strftime("%H:%M:%S"), flush=True)
    r = subprocess.run([str(x) for x in a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-5000:], f"\n== {n} exit {r.returncode}", flush=True)
    OK[n] = r.returncode == 0
    return OK[n]


def imp():
    a = [PY, HARN / "import_asset.py", "--project", MOD, "--texture", A / "Data/SO_Bensin_Grafik_BCR.tif", "--texture", A / "Data/SO_Bensin_Reklam_BCR.tif"]
    alla = ["Butik", "Skarmtak", "Pump", "Prisskylt", "Plan", "Butik_Ruin", "Skarmtak_Ruin", "Prisskylt_Ruin"]
    if NYTT:                                       # bara det som lades in av "lagg" i samma körning
        a = a[:4] + sum((["--texture", A / "Data" / f.name] for f in NYTT if f.suffix == ".tif"), [])
        alla = [f.stem[len("SO_Bensin_"):] for f in NYTT if f.suffix == ".fbx"]
    for n in alla:
        a += ["--model", A / f"SO_Bensin_{n}.fbx"]
    OK["import_slut"] = False
    threading.Thread(target=stampla, args=(time.time(),), daemon=True).start()
    ok = run("import", a + ["--work", T / "imp", "--session", S, "--timeout", "900"])
    OK["import_slut"] = True
    return ok


def stampla(start):
    """Workbench ger .xob samma ändringstid som sin .fbx, men wb.py --close-when-built godtar bara filer nyare än starten.
    Rör vid dem när loggen visar att alla byggen är klara."""
    while not OK.get("import_slut"):
        time.sleep(3)
        for log in (T / "imp").glob("run*/wb/profile/**/console.log"):
            if log.stat().st_mtime < start:
                continue
            t = log.read_text(encoding="utf-8", errors="replace")
            if "[WBB] jobs done" in t and t.count("Build successful") >= t.count("[WBB] step rebuild") and time.time() - log.stat().st_mtime > 4:
                for x in A.glob("*.xob"):
                    if x.stat().st_mtime < start + 10:
                        os.utime(x)


def probe():
    refs = json.loads((HERE / "matt.json").read_text(encoding="utf-8"))
    L0 = ["{C97D2037C275C757}Prefabs/Structures/BuildingParts/Doors/DoorSet_ShopModern_E_EXT_A.et", refs["DoorSet_Metal_01_A_EXT_B"]["ref"],
         "{1623DE74CC2B83E5}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_INT_ST_B.et",
         "{4E4C59F2CFB726B0}Prefabs/Structures/BuildingParts/Windows/Win_ShopModern_E_A_305x240_1_B.et",
         "{9269BD1B6BF3A441}Prefabs/Structures/Commercial/FuelStations/FuelStation_E_01/FuelStation_E_01_V1.et",
         "{A4D0B331414901A5}Prefabs/Structures/Commercial/FuelStations/FuelStation_E_01/HouseAddons/FuelStation_E_01_tankpistol.et",
         refs["ShelfUniversal_01_wide"]["ref"] + "|L -0.4 0.25 2.8",
         "SITE|1380 2700 1800 3000 4"]
    L = L0 if not (HERE / "tomt.json").exists() else [L0[6]]      # tomten är vald: mät bara hyllan
    (T / "bensin_probe.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    if not run("probe", [PY, HARN / "wb.py", "run", "--plugin", "SO_BensinProbePlugin", "--source", HERE / "SO_BensinProbePlugin.c",
                         "--project", MOD, "--world", WORLD, "--input", T / "bensin_probe.txt", "--work", T / "probe", "--tag", "[SO]",
                         "--session", S, "--timeout", "300"]):
        return False
    t = (T / "probe/profile/profile/bensin_probe_out.txt").read_text(encoding="utf-8", errors="replace")
    (T / "probe_raw.txt").write_text(t, encoding="utf-8")
    print("\n".join(l for l in t.splitlines() if not l.startswith(" H ")), flush=True)
    lv = [float(v) for v in re.findall(r"^ LEVEL (\S+)", t, re.M)]
    print("HYLLPLAN", lv, flush=True)
    if lv:
        (HERE / "hyllplan.json").write_text(json.dumps(sorted(lv)))
    if not (HERE / "tomt.json").exists():
        site(t)
    return True


def site(t):
    """Planaste fria rutan 29 x 32 m (plan x -13.5..13.5, z -21.5..9), minst 12 m från andra objekt i lagren."""
    H = {}
    for m in re.finditer(r"^ H (\S+) (\S+) (\S+) (\S+)", t, re.M):
        x, z, y, f = map(float, m.groups())
        H[(round(x), round(z))] = (y, f)
    others = []
    for f in (MOD / "Worlds/SO_Test_GM_Layers").glob("*.layer"):
        if f.name != "bensin.layer":
            others += [(float(a), float(b)) for a, b in re.findall(r"^ coords (\S+) \S+ (\S+)", f.read_text(encoding="utf-8"), re.M)]
    best = []
    for cx in range(1400, 1780, 4):
        for cz in range(2728, 2984, 4):
            c = [H.get((x, z)) for x in range(cx - 20, cx + 21, 4) for z in range(cz - 28, cz + 17, 4)]
            if None in c or any(v[1] >= 0 for v in c):
                continue
            if any(abs(x - cx) < 38 and -46 < z - cz < 34 for x, z in others):
                continue
            ys = [v[0] for v in c]
            best.append((round(max(ys) - min(ys), 2), abs(cx - 1575) + abs(cz - 2860), cx, cz, max(ys)))
    best.sort()
    print("TOMT kandidater", len(best), best[:5], flush=True)
    if best and not (HERE / "tomt.json").exists():
        d, _, x, z, y = best[0]
        (HERE / "tomt.json").write_text(json.dumps({"x": x, "z": z, "y": y, "lutning": d}))


def stada(fbx, meta):
    """Tar bort MaterialAssigns för material som den nya FBX:en saknar: annars öppnar Workbench en dialog och importen stannar (project-files.md)."""
    if not meta.exists():
        return
    t, data = meta.read_text(encoding="utf-8"), fbx.read_bytes()
    bort = []

    def byt(m):
        if m[1].encode() in data:
            return m[0]
        bort.append(m[1])
        return ""
    ny = re.sub(r'^[ \t]*MaterialAssignClass "[^"]*" \{\s*?\n[ \t]*SourceMaterial "([^"]+)"[^{}]*?(?:"\{[0-9A-F]{16}\}[^"]*"[^{}]*)?\}[ \t]*\r?\n', byt, t, flags=re.M)
    if bort:
        meta.write_text(ny, encoding="utf-8", newline="")
        print("MATERIAL BORT", meta.name, bort, flush=True)


def lagg():
    """Lägger in det som byggts färdigt i .tmp\\bensin\\in (fbx, tif) och material före importen: mod\\ rörs bara under eget lås."""
    if not (T / "fore").exists():                          # läget före, om något måste backas
        shutil.copytree(A, T / "fore/Bensin")
        shutil.copytree(MOD / "Prefabs/Structures/Commercial/Nordic", T / "fore/Prefabs")
    for f in sorted((T / "in").iterdir()):
        mal = A / ("Data" if f.suffix == ".tif" else "") / f.name
        if not mal.exists() or mal.read_bytes() != f.read_bytes() or "alla" in sys.argv[2:]:      # "alla": ta om en avbruten import
            shutil.copyfile(f, mal)
            NYTT.append(f)
            if f.suffix == ".fbx":
                stada(f, mal.with_suffix(".xob.meta"))
    print("LAGT IN", [f.name for f in NYTT], flush=True)
    return run("pre", [PY, HERE / "gen_bensin.py", "pre"])


def gen():
    return run("gen", [PY, HERE / "gen_bensin.py"]) and run("dampa", [PY, ROOT / "tools/ljus/dampa.py"])


def capture():
    return run("capture", [PY, HARN / "capture.py", "--project", MOD, "--world", WORLD, "--shots", T / "shots.txt", "--out-dir", T / "shots",
                           "--work", T / "cap", "--session", S, "--timeout", "500"])


def raw(a):
    print(">>", time.strftime("%H:%M:%S"), flush=True)
    r = subprocess.run([str(x) for x in a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout[-3000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def plugin(name, src, inp, work, *extra):
    return raw([PY, HARN / "wb.py", "run", "--plugin", name, "--source", src, "--project", MOD, "--world", WORLD,
                "--input", inp, "--work", work, "--tag", "[SO]", "--session", S, "--timeout", "240", *extra])


def play():
    """GM Play: öppna alla dörrar, gå genom huset med en kula, bilder, spräng huset."""
    ta = T / "testaddons" / "SO_BensinTest"      # slit-och-släng-addon: modded-klassen måste ligga i Scripts/Game
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_BensinTest"\n GUID "5ADA05E5700000B5"\n TITLE "Bensin test"\n'
                                    ' Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_BensinPlayGame.c", ta / "Scripts/Game/SO_BensinPlayGame.c")
    r = plugin("SO_BensinPlayPlugin", HERE / "SO_BensinPlayPlugin.c", T / "radtest.txt", T / "play", "--stay-open",
               "--dep", "5ADA05E5700000B5", "--addons-dir", ta.parent)
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        print("PLAY startade inte", flush=True)
        return
    pid, seen, t0 = int(m[1]), set(), time.time()
    log = sorted((T / "play/profile/logs").glob("logs_*"))[-1] / "console.log"
    shots = T / "shots_play"
    shots.mkdir(exist_ok=True)
    try:
        done = False
        while not done and time.time() - t0 < 480 and wb.pid_alive(pid):
            for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
                if ln in seen or not ("[SO] RAD" in ln or "SCRIPT    (E)" in ln or "Bensin" in ln and "(E)" in ln):
                    continue
                seen.add(ln)
                print("LOG", ln[-260:], flush=True)
                s = re.search(r"\[SO\] RAD shot (\S+)", ln)
                if s:
                    al = wb.windows(pid)
                    hw = [h for h, t in al if t.startswith("World Editor")] or [h for h, _ in al]
                    if hw:
                        print("bild", s[1], cap.grab(hw[0], shots / f"{s[1]}.png"), flush=True)
                done = done or "[SO] RAD done" in ln
            time.sleep(1)
        shutil.copyfile(log, T / "play_console.log")
    finally:
        if wb.pid_alive(pid):                      # bara den Workbench som det här steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            for _ in range(60):
                if not wb.pid_alive(pid):
                    break
                time.sleep(1)
    print("PLAY DONE", flush=True)


def leave_queue():
    raw = (WB / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
    keep = [ln for ln in raw.splitlines(keepends=True) if ln.split("|")[0].strip() != S]
    (WB / "queue.txt").write_bytes("".join(keep).encode("utf-8", errors="surrogateescape"))


def mini(torr=False):
    """Nya bilder i Game Master-menyn för mackens fem objekt: menyns eget verktyg (run_gm.py) på en privat kopia, sedan byts bara de fem i mod\\."""
    sys.path.insert(0, str(ROOT / "tools/gm"))
    import run_gm as g
    namn = ["SO_Bensinstation_Butik", "SO_Bensinstation_Skarmtak", "SO_Bensinstation_Prisskylt", "SO_Bensinpump_01", "SO_Bensinstation_Mackapar"]
    g.TMP, g.KOPIA, g.SESSION = T / "gm", T / "gm/mod/SkandinaviskaObjekt", S
    if not g.KOPIA.exists():
        shutil.copytree(MOD, g.KOPIA)
    for d in ("Assets/Structures/Commercial/Nordic/Bensin", "Prefabs/Structures/Commercial/Nordic"):
        shutil.copytree(MOD / d, g.KOPIA / d, dirs_exist_ok=True)
    alla, m0 = g.objekt, g.matt

    def matt():                                            # skylten har fått fot och svängd topp sedan mätningen
        m, mark = m0()
        for k, v in m.items():
            if "SO_Bensinstation_Prisskylt" in k:
                v["mins"], v["maxs"] = [-1.47, -.5, -.65], [1.47, 6.35, .65]
            if "SO_Bensinstation_Mackapar" in k:
                v["maxs"][1] = 6.35
        return m, mark
    g.matt = matt
    g.objekt = lambda mod=None: [o for o in alla(mod) if o["namn"] in namn]
    os.environ["GM_BARA"] = ",".join(namn)
    g.varldar()
    if torr:
        return True
    shutil.rmtree(g.TMP / "ra", ignore_errors=True)
    if not run("mini", [PY, HARN / "capture.py", "--project", g.KOPIA, "--shots", g.TMP / "shots.txt", "--out-dir", g.TMP / "ra", "--work", g.TMP / "cap",
                        "--session", S, "--timeout", "600", "--settle", "12", "--settle-next", "3"]):
        return False
    g.beskar()
    B = MOD / g.BILD
    a = [PY, HARN / "import_asset.py", "--project", MOD]
    for n in namn:
        spar = T / "fore/mini" / (n + ".tif")
        if not spar.exists():
            spar.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(B / (n + ".tif"), spar)
        shutil.copyfile(g.KOPIA / g.BILD / (n + ".tif"), B / (n + ".tif"))
        a += ["--texture", B / (n + ".tif")]
    return run("mini_import", a + ["--work", T / "imp", "--session", S, "--timeout", "600"])


STEPS = {"mini": mini, "lagg": lagg, "play": play, "import": imp, "probe": probe, "gen": gen, "capture": capture}
if __name__ == "__main__":
    CMD.unlink(missing_ok=True)
    end = time.time() + 5 * 3600
    while True:
        q = [l for l in (WB / "queue.txt").read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.startswith("#")]
        g = (WB / "go.txt").read_text(encoding="utf-8-sig").strip() if (WB / "go.txt").exists() else ""
        if q and q[0].split("|")[0].strip() == S and g.split("|")[0].strip() == S:
            break
        if not any(l.startswith(S) for l in q) or time.time() > end:
            sys.exit("raden saknas i kön eller väntan tog slut")
        time.sleep(4)
    print("GO", g, flush=True)
    with wb.WorkbenchLock(WB / "wb.lock", S):
        for st in (sys.argv[1] if len(sys.argv) > 1 else "import,probe,gen,capture").split(","):
            if STEPS[st]() is False and st != "capture":
                print("STOPP vid", st, flush=True)
                break
    leave_queue()
    print("WB KLAR", flush=True)
