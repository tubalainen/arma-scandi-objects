r"""Mäter och fotograferar alla väggsaker i spelläget, på en privat kopia av modden. Bedömningen görs i bedom.py.

    python tools\vaggsaker\vagg.py kopia              ny kopia i .tmp\vaggsaker\mod (utan Workbench)
    python tools\vaggsaker\vagg.py mat <omgång> [hus,hus:3+7+12]    könamn nordic-tavlor, väntar på sin tur
Utdata: .tmp\vaggsaker\<omgång>\vagg_<hus>.txt och bilder."""
import re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(KIT), str(ROOT / "tools/sexhus")]
import wb, run_sexhus as R  # noqa: E401,E402
SESSION = R.SESSION = "nordic-tavlor"
TMP = ROOT / ".tmp/vaggsaker"; MOD = TMP / "mod/SkandinaviskaObjekt"
VARLD, GUID = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent", "5A07E57A11D1DAE1"
MONSTER = "/SO_Tavla_|/SO_Affisch_|/SO_Skola_Text_|/SO_Skola_Anslag|/SO_Kyrkkonst_|/SO_Reklam_|/SO_Skylt_|Painting|NoticeBoard|WallMap|ClockWall|ChalkBoard|Whiteboard|SignIndustrial|MirrorBathroom|Poster"
# gemensam inredning räknas en gång: Villa60_PanelBrun, Garage_Gul, Skola_UtanKlotter och Mackapar har samma lägen
HUS = """SO_Forrad_Liten_Falu SO_Polishus_SE SO_Radhus_4 SO_Lamellhus_3van SO_FarmHouse_E_1L01_Falu SO_House_Wooden_E_1I01_Falu SO_Villa60_PanelGul SO_Villa60_TegelRod SO_Garage_Vit SO_Friggebod_Falu SO_Forrad_Falu
SO_Ladugard_01 SO_Maskinhall_Falu SO_Fabrik SO_Vattentorn_Svamp SO_Vattentorn_Tegel SO_Skola_Tegel SO_Kyrka_Landsort SO_Lanthandel_01 SO_Bensinstation_Butik
SO_Station_01 SO_Sjobod_01 SO_Bathus_01 SO_Systembolaget_01 SO_Polishus_SE_Villa""".split()


def ref(n):
    p = next((MOD / "Prefabs").rglob(n + ".et"))
    return re.search(r'Name "([^"]+)"', p.with_name(p.name + ".meta").read_text(encoding="utf-8"))[1]


def kopia():
    if MOD.exists():
        shutil.rmtree(MOD)
    shutil.copytree(ROOT / "mod/SkandinaviskaObjekt", MOD, ignore=shutil.ignore_patterns("*.tif", "*.fbx", "*.psd")); print("kopia klar")


def rimligt(hus):
    """Andra husets mätning och bilder: strålarna ska träffa vägg och bilderna får inte vara svarta. Annars avbryts turen."""
    import numpy as np
    from PIL import Image
    prof = TMP / "play/profile"; f = next(prof.rglob(f"vagg_{hus}.txt"), None)
    if not f:
        return "ingen mätfil"
    L = f.read_text(encoding="utf-8").splitlines(); S = [x for x in L if x.startswith("S ")]; v = [x for r in L if r.startswith("R ") for x in r.split()[4:]]
    tr = [float(x.split("*")[0]) for x in v if x != "x"]; nara = sum(-.12 < x < .1 for x in tr) / max(1, len(v)); b = [p for p in prof.rglob(f"vagg_{hus}_*") if p.suffix != ".txt"]
    ljus = [float(np.asarray(Image.open(p).convert("L").resize((64, 40))).std()) for p in b]
    print("PROV", hus, "saker", len(S), "strålar", len(v), f"nära väggen {nara:.0%}", "bilder", len(b), "kontrast", [round(x) for x in ljus][:20], flush=True)
    return None if S and nara > .3 and len(b) == len(S) and sorted(ljus)[len(ljus) // 2] > 6 else "orimlig mätning"


def mat(omg, hus, val={}):
    ut = TMP / omg; ut.mkdir(parents=True, exist_ok=True)
    ta = TMP / "addons/SO_Vagg"; (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text(f'GameProject {{\n ID "SO_Vagg"\n GUID "{GUID}"\n TITLE "Vagg"\n Dependencies {{\n  "58D0FB3206B6F859"\n }}\n}}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_Vagg.c", ta / "Scripts/Game/SO_Vagg.c")
    (TMP / "vagg.txt").write_text(MONSTER + "\n" + "".join(f"{n} {ref(n)}{' ' + val[n] if val.get(n) else ''}\n" for n in hus), encoding="ascii", newline="\n")
    for _ in range(4):                                              # kompileringsfel: vänta kort på en rättad fil medan turen är vår
        shutil.copyfile(HERE / "SO_Vagg.c", ta / "Scripts/Game/SO_Vagg.c"); stamp = (HERE / "SO_Vagg.c").stat().st_mtime
        r = R.run([sys.executable, KIT / "wb.py", "run", "--plugin", "SO_SpeltestPlugin", "--source", ROOT / "tools/speltest/SO_SpeltestPlugin.c", "--project", MOD, "--world", VARLD, "--input", TMP / "vagg.txt",
                   "--work", TMP / "play", "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open", "--dep", GUID, "--addons-dir", ta.parent])
        if r.returncode != 125:
            break
        print("KOMPILERINGSFEL, väntar 4 min på en rättad SO_Vagg.c", flush=True); t1 = time.time()
        while time.time() - t1 < 240 and (HERE / "SO_Vagg.c").stat().st_mtime == stamp:
            time.sleep(1)
        if (HERE / "SO_Vagg.c").stat().st_mtime == stamp:
            break
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        raise RuntimeError("Workbench startade inte")
    pid, t0, last, klar, fel = int(m[1]), time.time(), 0, False, 0; sag = t0; antal, provat = 0, len(hus) < 3 or bool(val); log = sorted((TMP / "play/profile/logs").glob("logs_*"))[-1] / "console.log"
    try:
        for h, t in wb.windows(pid):
            if t.startswith("World Editor"):
                import capture as cap, ctypes.wintypes as wt
                cap.user32.MoveWindow(wt.HWND(h), 0, 0, 1900, 1250, True)
        while not klar and time.time() - t0 < 1700 and wb.pid_alive(pid):
            L = log.read_text(encoding="utf-8", errors="replace").splitlines(True)
            for x in (x for x in L[last:] if x.endswith("\n")):
                last += 1
                if "[SO] VA" in x or "Virtual Machine Exception" in x or re.search(r"SCRIPT +\(E\)", x):
                    fel += "[SO]" not in x
                    if fel < 15:
                        print(time.strftime("%H:%M:%S"), x.strip()[-220:], flush=True)
                klar |= "VA klar" in x; antal += " saker " in x; sag = time.time() if "[SO] VA" in x else sag
            if antal >= 3 and not provat:
                provat = True
                if varfor := rimligt(hus[1]):
                    print("AVBRYTER:", varfor, flush=True); break
            if time.time() - sag > 330:                             # stannat eller aldrig startat: håll inte låset i onödan
                print("AVBRYTER, inget nytt på 330 s", flush=True); break
            if t := max((p.stat().st_mtime for p in (TMP / "play/profile/profile").glob("vagg_*")), default=0):
                sag = max(sag, t)
            time.sleep(.5)
        shutil.copyfile(log, ut / "console.log")
    finally:
        if wb.pid_alive(pid):                                       # bara den Workbench som steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
            time.sleep(3)
    n = 0
    for f in (TMP / "play/profile").rglob("vagg_*"):
        if f.is_file() and f.stat().st_mtime > t0 - 5:
            shutil.move(f, ut / f.name); n += 1
    print("filer", n, "klart", klar, f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "kopia":
        kopia(); raise SystemExit
    omg, hus = sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else HUS
    val = {n.split(":")[0]: n.split(":")[1].replace("+", ",") for n in hus if ":" in n}; hus = [n.split(":")[0] for n in hus]
    for n in hus:
        ref(n)
    q = R.WBQ / "queue.txt"
    if SESSION.encode() not in q.read_bytes():
        raw = q.read_bytes(); q.write_bytes(raw + (b"" if raw.endswith(b"\n") else b"\n") + f"{SESSION} | Swedish Objects: mata och fota tavlor/klotter, privat kopia (mod\\ rors inte) | {5 + len(hus)}\n".encode())
    while not R.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(R.WBQ / "wb.lock", SESSION):
            if "--farsk" in sys.argv:                               # ny kopia av modden med rättningarna inlagda, tagen medan ingen annan skriver
                kopia(); subprocess.run([sys.executable, HERE / "ratta.py", MOD, "--skriv"], check=True)
            mat(omg, hus, val)
    finally:
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
