r"""Workshop-bilder i spelläget, utan Workbenchs hjälpmarkörer (glaskulan är husens miljöprob, den syns bara i editorn).
    python tools\publicering\foto\foto.py kopia            privat kopia i .tmp\foto (utan Workbench)
    python tools\publicering\foto\foto.py gamla,nya        kör bara inifrån en slot som håller låset som nordic-gmmeny
Bilderna hamnar i .tmp\foto\<samling>\. Listorna: LISTA nedan."""
import ctypes, ctypes.wintypes as wt, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path.insert(0, str(KIT))
import capture as cap, wb  # noqa: E401,E402
SESSION, TMP, KOPIA = "nordic-gmmeny", ROOT / ".tmp/foto", ROOT / ".tmp/foto/mod/SkandinaviskaObjekt"
SKRIPT = KOPIA / "Scripts/Game/SkandinaviskaObjekt/SO_Foto.c"
T = 11.0
NYA = {k: T for k in """Systembolaget_01_fram Systembolaget_01_entre Systembolaget_01_i_butik Systembolaget_01_i_hyllor Systembolaget_01_i_kassa Alko_01_fram
Alko_01_entre Alko_01_i_butik Alko_01_i_hyllor Polishus_SE_fram Polishus_SE_entre Polishus_SE_i_reception Polishus_SE_i_kontor Polishus_SE_i_arrest Polishus_NO_fram
Polishus_NO_i_reception Polishus_NO_i_utrustning Polishus_DK_fram Polishus_DK_i_reception Polishus_FI_fram Polishus_FI_i_reception""".split()}
GAMLA = {k: T for k in """villa_tegel_1 villa_tegel_2 villa_gul_1 radhus_2 radhus_3 lamellhus_1 lamellhus_2 torp_1 gard_1 gard_2 kyrka_1 kyrka_2 skola_1 skola_2 station_1
station_2 butik_1 butik_2 mack_1 mack_2 fabrik_1 fabrik_2 gata03N gata04N gata07S gata08S SO_Sjobod_01 SO_Sjobod_01_Gul""".split()}
LISTA = {"nya": ("SO_Test_Sexhus", NYA, [ROOT / ".tmp/sexhus/shots.txt"]),
         "butiker": ("SO_Test_Utstallning", None, [TMP / "vyer.txt"]),          # vyer.py skriver listan med egen synvinkel
         "gamla": ("SO_Test_Utstallning", GAMLA, [ROOT / ".tmp/utstallning/shots.txt", ROOT / ".tmp/utstallning/shots_f.txt"])}


def kopia():
    if KOPIA.exists():
        shutil.rmtree(KOPIA)
    shutil.copytree(ROOT / "mod/SkandinaviskaObjekt", KOPIA); shutil.copyfile(HERE / "SO_Foto.c", SKRIPT); print("kopia klar")


def ta(samling):
    varld, vill, kallor = LISTA[samling]
    rader = {r.split("|")[0]: r.split("|") for k in kallor for r in k.read_text(encoding="utf-8").splitlines() if "|" in r}
    (TMP / "foto.txt").write_text("".join("|".join(r) + "\n" for r in rader.values()) if vill is None else "".join(f"{n}|{rader[n][1]}|{rader[n][2]}|{t}\n" for n, t in vill.items()), encoding="utf-8", newline="\n")
    guid = re.search(r'Name "([^"]+)"', (KOPIA / f"Worlds/{varld}.ent.meta").read_text(encoding="utf-8"))[1]
    ut, work = TMP / samling, TMP / ("wb_" + samling); ut.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(KIT / "wb.py"), "run", "--plugin", "SO_FotoPlugin", "--source", str(HERE / "SO_FotoPlugin.c"), "--project", str(KOPIA), "--world", guid,
                        "--input", str(TMP / "foto.txt"), "--work", str(work), "--tag", "[SO]", "--session", SESSION, "--timeout", "500", "--stay-open"],
                       cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-1500:], r.stderr[-800:], flush=True)
    pid, sett, t0, klar = int(re.search(r"^pid (\d+)", r.stdout, re.M)[1]), 0, time.time(), False
    log = sorted((work / "profile/logs").glob("logs_*"))[-1] / "console.log"
    fonster = lambda: [h for h, t in wb.windows(pid) if t.startswith("World Editor")]
    try:
        if fonster():
            cap.user32.MoveWindow(wt.HWND(fonster()[0]), 0, 0, 3400, 1900, True)
        while not klar and time.time() - t0 < 700 and wb.pid_alive(pid):
            alla = log.read_text(encoding="utf-8", errors="replace").splitlines()
            for ln in alla[sett:]:
                if "[SO] FOTO" in ln or "SCRIPT    (E)" in ln:
                    print(ln[-200:], flush=True)
                s = re.search(r"\[SO\] FOTO bild (\S+)", ln)
                if s and fonster():
                    print(cap.grab(fonster()[0], ut / f"{s[1]}.png"), flush=True)
                klar = klar or "[SO] FOTO klar" in ln or "[SO] FOTO FEL" in ln
            sett = len(alla); time.sleep(.3)
    finally:
        if wb.pid_alive(pid):                                   # bara den Workbench som startades här
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    for f in work.rglob("foto_*"):
        shutil.copyfile(f, ut / f.name)
    print("FOTO", samling, "KLART" if klar else "AVBRUTET", len(list(ut.glob("*.png"))), "bilder", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for s in sys.argv[1].split(","):
        kopia() if s == "kopia" else ta(s)
