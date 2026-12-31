r"""Låsbara celldörrar: hela Workbench-turen under ETT lås (könamn nordic-celler).

    python tools\celler\run_celler.py install,check,celltest,speltest,mp
install   SO_CellLock.c och celldörren in i modden (säkerhetskopia i .tmp\celler\fore)
celltest  spelläget i SO_Test_Sexhus: varje celldörr låses, dyrkas och öppnas, sist som spelare med inhållen knapp
speltest  de vanliga proven (dörrar, gångvägar, rivning) på de hus som ändrats
mp        litet addon med bara dörren: dedikerad server + spelets klient på samma dator, dörr i kartan och dörr utsatt i spelet
Var för sig utan kö: ingen, allt kräver Workbench-låset."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(ROOT / "tools/sexhus"), str(KIT), str(ROOT / "tools/utstallning"), str(ROOT / "tools/speltest"), str(ROOT / "tools/mpprov")]
import fonster, wb, capture as cap, run_sexhus as R  # noqa: E401,E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = R.SESSION = "nordic-celler"; os.environ["SO_SLOT"] = SESSION
MOD, TMP, PY, WBQ = R.MOD, ROOT / ".tmp/celler", sys.executable, R.WBQ
SKRIPT = "Scripts/Game/SkandinaviskaObjekt/SO_CellLock.c"; PD = "Prefabs/Structures/Services/Nordic"; DORR = f"{PD}/Doors/SO_DoorSet_Cell.et"
GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et"
TESTGUID, MPGUID, MPVARLD, PLATS = "5A07E57A11D1DACE", "5A07E57A11D1DACF", "5A07E57A11D1DAD0", (1215.0, 2715.0)
HUSREF = "{5A07E57A11D1DAD1}Prefabs/SO_CellMpHus.et"
HUS = [f"SO_Polishus_{l}" for l in ("SE",)]


def skriv(p, t):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8", newline="\n")


def install():
    fore = TMP / "fore"
    if not fore.exists():
        for f in (MOD / PD).glob("SO_*.et"):
            (fore / PD).mkdir(parents=True, exist_ok=True); shutil.copy2(f, fore / PD / f.name)
    shutil.copyfile(HERE / "SO_CellLock.c", MOD / SKRIPT); R.must([PY, ROOT / "tools/sexhus/gen.py", "--prefab"]); R.must([PY, ROOT / "tools/ljus/dampa.py"])     # gen.py skriver skyltarna odämpade
    n = {h: (MOD / PD / f"{h}.et").read_text(encoding="utf-8").count("SO_DoorSet_Cell.et") for h in HUS}; print(n)
    if set(n.values()) != {2}:
        raise RuntimeError("fel antal celldörrar i husen")


def check():
    R.must([PY, KIT / "wb.py", "check", "--project", MOD, "--session", SESSION])


def testkod(hus):
    y = 0
    return (HERE / "SO_CellTest.c").read_text(encoding="utf-8").replace("@GUBBE@", GUBBE).replace("@HUS@", hus).replace("@PLATS@", f"{PLATS[0]:g} {y} {PLATS[1]:g}")


def dorr_ref():
    return re.search(r'Name "([^"]+)"', (MOD / (DORR + ".meta")).read_text(encoding="utf-8"))[1]


def celltest():
    ta = TMP / "addons/SO_CellTest"; shutil.rmtree(ta, ignore_errors=True)
    skriv(ta / "addon.gproj", f'GameProject {{\n ID "SO_CellTest"\n GUID "{TESTGUID}"\n TITLE "Celltest"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    skriv(ta / "Scripts/Game/SO_CellTest.c", testkod(""))
    plats = {p["namn"]: p for p in json.loads((R.TMP / "platser.json").read_text(encoding="utf-8"))}
    skriv(TMP / "celltest.txt", "".join(f"H {h} {plats[h]['x']:.3f} {plats[h]['z']:.3f} 2 Z\n" for h in HUS))
    r = R.run([PY, KIT / "wb.py", "run", "--plugin", "SO_SpeltestPlugin", "--source", ROOT / "tools/speltest/SO_SpeltestPlugin.c", "--project", MOD, "--world", R.VARLD, "--input", TMP / "celltest.txt", "--work", TMP / "play",
               "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open", "--dep", TESTGUID, "--addons-dir", ta.parent])
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        raise RuntimeError("Workbench startade inte provet")
    pid, t0, last, rader = int(m[1]), time.time(), 0, []; log = sorted((TMP / "play/profile/logs").glob("logs_*"))[-1] / "console.log"; shots = TMP / "shots"; shots.mkdir(parents=True, exist_ok=True)
    try:
        while time.time() - t0 < 200 and wb.pid_alive(pid) and not any("CT done" in x for x in rader):
            L = log.read_text(encoding="utf-8", errors="replace").splitlines(True)
            for x in (x for x in L[last:] if x.endswith("\n")):
                last += 1
                if "[SO] CT" in x or "Virtual Machine Exception" in x or re.search(r"SCRIPT +\(E\)", x):
                    rader.append(x.strip()); print(x.strip()[-230:], flush=True)
                if s := re.search(r"CT shot (\w+)", x):
                    al = wb.windows(pid); hw = [a for a, n in al if n.startswith("World Editor")] or [a for a, _ in al]
                    if hw:
                        cap.grab(hw[0], shots / f"{s[1]}.png")
            time.sleep(.25)
        shutil.copyfile(log, TMP / "celltest_console.log")
    finally:
        if wb.pid_alive(pid):                                       # bara den Workbench som steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    ok, fel = sum("CT OK" in x for x in rader), [x for x in rader if "CT FEL" in x or "Exception" in x]
    print(f"CELLTEST: {ok} OK, {len(fel)} FEL, klart {any('CT done' in x for x in rader)}", flush=True)
    if fel or not ok or not any("CT done" in x for x in rader):
        raise RuntimeError("celltestet har fel")


def mp():
    import utstallning as U
    src, ut = TMP / "mp/SO_CellMp", TMP / "mp/packad/SO_CellMp"; shutil.rmtree(TMP / "mp", ignore_errors=True)
    skriv(src / "addon.gproj", f'GameProject {{\n ID "SO_CellMp"\n GUID "{MPGUID}"\n TITLE "Cellprov MP"\n Dependencies {{\n  "58D0FB3206B6F859"\n }}\n}}\n')
    skriv(src / "Scripts/Game/SO_CellLock.c", (HERE / "SO_CellLock.c").read_text(encoding="utf-8")); skriv(src / "Scripts/Game/SO_CellTest.c", testkod(HUSREF))
    dorr = MOD / "Scripts/Game/SkandinaviskaObjekt/SO_DoorFix.c"
    if dorr.exists():                                           # klientens dörrblad sätts tillbaka i karmen, låset ska fungera ändå
        skriv(src / "Scripts/Game/SO_DoorFix.c", dorr.read_text(encoding="utf-8"))
    for e in ("", ".meta"):
        (src / DORR).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(MOD / (DORR + e), src / (DORR + e))
    # en byggnad med spelets byggnadsbas, som polishusen: roten är replikerad, dörren är barn. Så sätter en Game Master ut dörren.
    skriv(src / HUSREF[18:], f'SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n  MeshObject "{{506EDA9D46FC6C06}}" {{\n   Object "{{584641244C59988A}}Assets/Structures/BuildingsParts/Doors/Door_PrisonCell_E/DoorFrame_PrisonCell_E_A_INT_ST_B.xob"\n  }}\n }}\n {{\n  GenericEntity : "{dorr_ref()}" {{\n   ID "5A07E57A11D1DAD2"\n   coords 0 0 0\n  }}\n }}\n}}\n')
    skriv(src / (HUSREF[18:] + ".meta"), (MOD / (DORR + ".meta")).read_text(encoding="utf-8").replace(dorr_ref(), HUSREF))
    klasser = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); x, z = PLATS
    skriv(src / "Worlds/SO_CellMp.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n'); skriv(src / "Worlds/SO_CellMp.ent.meta", f'MetaFileClass {{\n Name "{{{MPVARLD}}}Worlds/SO_CellMp.ent"\n Configurations {{\n{klasser} }}\n}}\n')
    skriv(src / "Worlds/SO_CellMp_Layers/default.layer", "".join(f'GenericEntity SO_D{i} : "{dorr_ref()}" {{\n coords {x + 4 * i:g} {U.mark(x + 4 * i, z):.3f} {z:g}\n}}\n' for i in (0, 1)))
    R.must([PY, KIT / "wb.py", "pack", src, ut, "--session", SESSION])
    # Diag på båda sidor: den vanliga servern nekar spelets Diag-klient (isDevBinary). Serverns eget program har inget fönster.
    spel = Path(r"Q:\Program Files (x86)\Steam\steamapps\common\Arma Reforger") / "ArmaReforgerSteamDiag.exe"
    srv = spel.parents[1] / "Arma Reforger Server/ArmaReforgerServerDiag.exe"
    gem = ["-addonsDir", str(ut.parent), "-addons", MPGUID, "-soCellMp"]; procs, logg = [], {}

    def start(namn, exe, extra):
        prof = TMP / f"mp/{namn}"; prof.mkdir(parents=True)
        p = fonster.starta([str(exe), *extra, "-profile", str(prof), *gem], cwd=Path(exe).parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); logg[namn] = prof; print(namn, "pid", p.pid, flush=True); return p

    las = lambda n: wb.console_log(logg[n]) if n in logg else ""
    try:
        s = start("server", srv, ["-server", "Worlds/SO_CellMp.ent", "-maxFPS", "60"]); t0 = time.time()
        while "d0=last1" not in las("server") and "d0=lasttrue" not in las("server"):
            if time.time() - t0 > 120 or s.poll() is not None:
                raise RuntimeError("servern kom inte igång:\n" + "\n".join(x for x in las("server").splitlines() if "[SO]" in x or "(F)" in x)[-1500:])
            time.sleep(1)
        k = start("klient", spel, ["-client", "-window", "-noSound", "-username", "SO_Provklient"]); t0 = time.time()
        while "CT done" not in las("klient") and time.time() - t0 < 110 and k.poll() is None and "Client event Disconnected" not in las("klient"):
            time.sleep(1)
        time.sleep(3)
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill(); p.wait()
        for n in logg:
            print(f"---- {n}"); t = las(n).splitlines(); r = [x[-200:] for x in t if "[SO] CT" in x or "Exception" in x or "(F)" in x or re.search(r"disconnect|kicked|connected|SCRIPT +\(E\)", x, re.I)]
            print("\n".join(y for i, y in enumerate(r) if i == 0 or y.split("[SO]")[-1] != r[i - 1].split("[SO]")[-1])[:7000], flush=True)


STEG = {"install": install, "check": check, "celltest": celltest, "speltest": R.test, "mp": mp}
if __name__ == "__main__":
    steg = sys.argv[1].split(","); assert all(s in STEG for s in steg)
    while not R.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True); kvar = "--behall" in sys.argv
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in steg:
                t0 = time.time()
                try:
                    STEG[s](); print(f"== {s}: OK, {time.time() - t0:.0f} s", flush=True)
                except Exception as ex:
                    print(f"== {s}: FEL {ex!r}, {time.time() - t0:.0f} s", flush=True)
                    if s in ("install", "check"):
                        break
    finally:
        if not kvar:
            q = WBQ / "queue.txt"; raw = q.read_bytes().splitlines(keepends=True); q.write_bytes(b"".join(r for r in raw if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
