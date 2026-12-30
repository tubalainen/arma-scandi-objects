r"""Prov av tankning vid bensinpumparna, med server och två klienter (könamn nordic-tankning, ärende 42).

    python tools\bensin\tankning\tankprov.py torr        skriver bara provaddonet
    python tools\bensin\tankning\tankprov.py [mapp]      väntar på turen, packar provaddonet och kör. mapp = packad mod (standard .tmp\publik_packad, bara läsning)
    ... bara=mack_lut,var_pump_lut                       bara de uppställningarna
    python tools\bensin\tankning\tankprov.py las         tabell ur senaste körningen
Spelets egen pump står i samma lägen som kontroll. Modden ändras inte. Rör bara processer som provet startat."""
import re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
HEM = next(p for p in HERE.parents if (p.parent / "workbench-api-baseline").is_dir())      # projektmappen, även när filen ligger i en worktree
KIT = HEM.parent / "workbench-api-baseline/tools"; sys.path[:0] = [str(KIT), str(ROOT / "tools/mpprov")]
import run_mpprov as M  # noqa: E402
wb, PY, WBQ, skriv = M.wb, sys.executable, M.WBQ, M.skriv
SESSION = M.SESSION = "nordic-tankning"; TMP = HEM / ".tmp/tankning"; MOD = ROOT / "mod/SkandinaviskaObjekt"
GUID, VARLD, ZON = "5A07E57A11D1DE10", "5A07E57A11D1DE11", "{5A07E57A11D1DE12}Prefabs/SO_TankPump_Zon.et"
GM = "{77C41EA429B6AC35}worlds/GameMaster/GM_Arland.ent"
N = "Prefabs/Structures/Commercial/Nordic/"; E = "PrefabsEditable/Auto/Structures/Commercial/Nordic/E_"
ref = lambda r: re.search(r'Name "([^"]+)"', (MOD / (r + ".meta")).read_text(encoding="utf-8"))[1]
PUMP, MACK, EPUMP, EMACK = ref(N + "SO_Bensinpump_01.et"), ref(N + "SO_Bensinstation_Mackapar.et"), ref(E + "SO_Bensinpump_01.et"), ref(E + "SO_Bensinstation_Mackapar.et")
SPUMP = "{A4D0B331414901A5}Prefabs/Structures/Commercial/FuelStations/FuelStation_E_01/HouseAddons/FuelStation_E_01_tankpistol.et"
SMACK = "{9269BD1B6BF3A441}Prefabs/Structures/Commercial/FuelStations/FuelStation_E_01/FuelStation_E_01_V1.et"
# namn, läge, resurs, x, z, vridning, pumpar där klienten också tankar
RIGGAR = [("spel_pump", "S", SPUMP, 700, 2575, 0, "0"), ("var_pump", "S", EPUMP, 750, 2600, 0, "0"), ("var_pump_gm97", "R", EPUMP, 800, 2600, 97, "0"), ("zon_pump", "S", ZON, 850, 2625, 0, "0"),
          ("mack", "S", EMACK, 900, 2625, 0, "0,1"), ("mack_gm97", "R", EMACK, 960, 2625, 97, "2,3"), ("mack_karta", "K", MACK, 1025, 2675, 180, "0"), ("spel_mack", "S", SMACK, 1075, 2675, 0, "0"), ("var_pump_karta", "K", PUMP, 1125, 2700, 30, "-"),
          ("spel_pump_lut", "L", SPUMP, 0, 0, 0, "0"), ("var_pump_lut", "L", EPUMP, 0, 0, 0, "0"), ("mack_lut", "L", EMACK, 0, 0, 0, "-")]
BARA = next((a[5:].split(",") for a in sys.argv if a.startswith("bara=")), None); sys.argv = [a for a in sys.argv if not a.startswith("bara=")]
RIGGAR = [r for r in RIGGAR if not BARA or r[0] in BARA]
KLASS = {"et": "EntityPrefab", "ent": "ENT"}


def meta(namn):
    k = KLASS[namn.rsplit(".", 1)[1]]
    return f'MetaFileClass {{\n Name "{namn}"\n Configurations {{\n' + "".join(f"  {k}ResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")) + " }\n}\n"


def zonpump():
    """Vår pump plus zonobjektet som spelets pump har. Bara i provet."""
    barn = ('  GenericEntity {\n   ID "5A07E57A11D1DE20"\n   components {\n    SCR_ShowHideInEditorComponent "{5A07E57A11D1DE21}" {\n    }\n    SCR_SupportStationAreaMeshComponent "{5A07E57A11D1DE22}" {\n     m_fHeight 3\n     m_vResolution 48\n     m_bStretchMaterial 1\n'
            '     m_Material "{0A8FAD171DB3DC49}Assets/Editor/VirtualArea/VirtualArea_01_Focused.emat"\n     m_bHideInWorkbench 1\n     m_fRadius 6\n    }\n    RplComponent "{5A07E57A11D1DE23}" {\n    }\n    Hierarchy "{5A07E57A11D1DE24}" {\n    }\n   }\n   coords 0 0 0\n  }\n')
    return f'GenericEntity : "{PUMP}" {{\n ID "F0DBA538AC2A0552"\n {{\n{barn} }}\n}}\n'


def kalla():
    src = TMP / "SO_TankProv"; shutil.rmtree(src, ignore_errors=True)
    skriv(src / "addon.gproj", f'GameProject {{\n ID "SO_TankProv"\n GUID "{GUID}"\n TITLE "Tankprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    skriv(src / "Scripts/Game/SO_Tank.c", (HERE / "SO_Tank.c").read_text(encoding="utf-8").replace("@RIGGAR@", ", ".join('"' + " ".join(map(str, r)) + '"' for r in RIGGAR)))
    skriv(src / ZON[18:], zonpump()); skriv(src / (ZON[18:] + ".meta"), meta(ZON))
    v = f"{{{VARLD}}}Worlds/SO_TankProv.ent"
    skriv(src / v[18:], f'SubScene {{\n Parent "{GM}"\n}}\n'); skriv(src / (v[18:] + ".meta"), meta(v))
    typ = lambda r: "SCR_DestructibleBuildingEntity" if r == MACK else "GenericEntity"
    skriv(src / "Worlds/SO_TankProv_Layers/default.layer", "".join(f'{typ(r)} SO_K_{n} : "{r}" {{\n coords {x} 39 {z}\n angles 0 {a} 0\n}}\n' for n, l, r, x, z, a, _ in RIGGAR if l == "K"))
    return src


def kor(mod):
    src = kalla(); ut = TMP / "packad/SO_TankProv"; shutil.rmtree(ut, ignore_errors=True); ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(src), str(ut), "--session", SESSION, "--addons-dir", str(mod), "--work", str(TMP / "wbb")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-2500:], flush=True)
    if r.returncode:
        return 1
    bas = TMP / "kor" / time.strftime("%m%d_%H%M%S"); procs, prof = [], {}; gem = ["-addonsDir", f"{TMP / 'packad'},{mod}", "-addons", GUID, "-soTank"]
    skriv(TMP / "senaste.txt", str(bas)); logg = lambda n: wb.console_log(prof[n]) or ""

    def start(n, exe, extra):
        prof[n] = bas / n; prof[n].mkdir(parents=True)
        p = subprocess.Popen([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); print(time.strftime("%H:%M:%S"), n, "pid", p.pid, flush=True); return p

    def vanta(p, n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and p.poll() is None and not re.search(ok, logg(n)):
            time.sleep(1)
        return bool(re.search(ok, logg(n)))
    try:
        s = start("server", M.SRV, ["-server", "Worlds/SO_TankProv.ent", "-maxFPS", "60"])
        if not vanta(s, "server", r"TK chef|SCRIPT +\(E\)", 150):
            print("servern startade inte\n" + "\n".join(logg("server").splitlines()[-25:])[:3000]); return 2
        c = start("klient1", M.SPEL, ["-client", "-window", "-noSound", "-username", "SO_klient1"])      # med redan när bilarna ställs ut
        print("servermätning klar", vanta(s, "server", r"TK server klar", 240), time.strftime("%H:%M:%S"), flush=True)
        for n in ("klient1", "klient2"):
            if n == "klient2":
                c = start(n, M.SPEL, ["-client", "-window", "-noSound", "-username", "SO_klient2"])
            print(n, "klar", vanta(c, n, r"TC KLIENT klar|Client event Disconnected", 260), time.strftime("%H:%M:%S"), flush=True)
            if c.poll() is None:
                c.kill(); c.wait()
            time.sleep(3)
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill(); p.wait()
    las(); return 0


def las():
    bas = Path((TMP / "senaste.txt").read_text(encoding="utf-8"))
    for n in ("server", "klient1", "klient2"):
        t = (wb.console_log(bas / n) or "") if (bas / n).exists() else ""; print(f"== {n}: {len(t.splitlines())} rader"); sedda = set()
        for l in t.splitlines():
            if re.search(r"\[SO\] T[KMC]|SCRIPT +\(E\)|SupportStation|RplCreationError|event Disconnected|Virtual Machine Exception|is missing SCR_Fuel", l):
                k = l.split(" : ", 1)[-1].strip()[:420]
                if k not in sedda:
                    sedda.add(k); print("  ", k)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["torr"]:
        print(kalla()); raise SystemExit
    if a[:1] == ["las"]:
        las(); raise SystemExit
    mm = Path(a[0]).resolve() if a else HEM / ".tmp/publik_packad"; assert (mm / "SkandinaviskaObjekt/data.pak").exists(), mm
    q = WBQ / "queue.txt"
    try:
        while not M.min_tur():
            time.sleep(3)
        print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter"); raise SystemExit(3)
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            raise SystemExit(kor(mm))
    finally:
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode())); print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
