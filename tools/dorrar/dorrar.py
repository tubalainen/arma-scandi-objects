r"""Mäter varje dörr i varje hus i spelläget: stängt och öppet dörrblad, golv, trappor och hinder. Bedömningen görs i bedom.py.

    python tools\dorrar\dorrar.py [hus,hus,...]     (könamn nordic-dorrar; väntar på sin tur, ett lås)
Utdata: .tmp\dorrar\matt\dorr_<hus>.txt. Modden ändras inte. Husen sätts ut i luften, en i taget, så ingen testvärld behövs."""
import re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(KIT), str(ROOT / "tools/sexhus")]
import wb, run_sexhus as R  # noqa: E401,E402
SESSION = R.SESSION = "nordic-dorrar"
MOD, TMP, PY = R.MOD, ROOT / ".tmp/dorrar", sys.executable
VARLD, GUID = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent", "5A07E57A11D1DAD5"
HUS = """SO_Radhus_4 SO_Lamellhus_3van SO_FarmHouse_E_1L01_Falu SO_House_Wooden_E_1I01_Falu SO_Villa60_PanelGul SO_Villa60_PanelBrun SO_Villa60_TegelRod
SO_Garage_Vit SO_Friggebod_Falu SO_Forrad_Falu SO_Forrad_Liten_Falu SO_Vedbod_Falu SO_Dass_01 SO_Ladugard_01 SO_Maskinhall_Falu SO_Fabrik SO_Vattentorn_Svamp SO_Vattentorn_Tegel
SO_Skola_Tegel SO_Kyrka_Landsort SO_Lanthandel_01 SO_Bensinstation_Butik SO_Bensinstation_Mackapar SO_Korvkiosk_01 SO_Station_01 SO_Telefonkiosk_01 SO_Sjobod_01 SO_Bathus_01
SO_Systembolaget_01 SO_Alko_01 SO_Polishus_SE SO_Polishus_NO SO_Polishus_DK SO_Polishus_FI SO_Polishus_SE_Villa""".split()


def ref(n):
    p = next((MOD / "Prefabs").rglob(n + ".et"))
    return re.search(r'Name "([^"]+)"', p.with_name(p.name + ".meta").read_text(encoding="utf-8"))[1]


def mat(hus):
    ta = TMP / "addons/SO_Dorrar"; (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text(f'GameProject {{\n ID "SO_Dorrar"\n GUID "{GUID}"\n TITLE "Dorrar"\n Dependencies {{\n  "58D0FB3206B6F859"\n }}\n}}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_DorrGame.c", ta / "Scripts/Game/SO_DorrGame.c")
    (TMP / "dorrar.txt").write_text("".join(f"{n} {ref(n)}\n" for n in hus), encoding="ascii", newline="\n")
    r = R.run([PY, KIT / "wb.py", "run", "--plugin", "SO_SpeltestPlugin", "--source", ROOT / "tools/speltest/SO_SpeltestPlugin.c", "--project", MOD, "--world", VARLD, "--input", TMP / "dorrar.txt", "--work", TMP / "play",
               "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open", "--dep", GUID, "--addons-dir", ta.parent])
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        raise RuntimeError("Workbench startade inte")
    pid, t0, last, klar = int(m[1]), time.time(), 0, False; log = sorted((TMP / "play/profile/logs").glob("logs_*"))[-1] / "console.log"
    try:
        while not klar and time.time() - t0 < 120 + 40 * len(hus) and wb.pid_alive(pid):
            L = log.read_text(encoding="utf-8", errors="replace").splitlines(True)
            for x in (x for x in L[last:] if x.endswith("\n")):
                last += 1
                if "[SO] DM" in x or "Virtual Machine Exception" in x or re.search(r"SCRIPT +\(E\)", x):
                    print(time.strftime("%H:%M:%S"), x.strip()[-200:], flush=True)
                klar |= "DM done" in x
            time.sleep(.5)
        shutil.copyfile(log, TMP / "console.log")
    finally:
        if wb.pid_alive(pid):                                       # bara den Workbench som steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    (TMP / "matt").mkdir(exist_ok=True); n = 0
    for f in (TMP / "play/profile").rglob("dorr_*.txt"):
        if f.stat().st_mtime > t0 - 60:
            shutil.copyfile(f, TMP / "matt" / f.name); n += 1
    print("filer", n, "av", len(hus), "klart", klar, flush=True)


if __name__ == "__main__":
    hus = sys.argv[1].split(",") if len(sys.argv) > 1 else HUS
    for n in hus:
        ref(n)
    if "--torr" in sys.argv:
        raise SystemExit
    q = R.WBQ / "queue.txt"
    if SESSION.encode() not in q.read_bytes():
        raw = q.read_bytes(); q.write_bytes(raw + (b"" if raw.endswith(b"\n") else b"\n") + f"{SESSION} | Skandinaviska objekt: mata hur alla dorrar oppnas (bara lasning) | 15\n".encode())
    while not R.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(R.WBQ / "wb.lock", SESSION):
            mat(hus)
    finally:
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
