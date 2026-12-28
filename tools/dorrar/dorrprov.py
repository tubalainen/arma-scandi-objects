r"""Dörrprov med en spelfigur på båda sidor om varje dörr (spelets egen dörrhandling, inte tvingat läge).

    python tools\dorrar\dorrprov.py [hus,hus,...]      (könamn nordic-dorrprov; väntar på sin tur, ett lås)
    python tools\dorrar\dorrprov.py las [hus ...]      sammanfattar .tmp\dorrprov\matt utan Workbench
Modden ändras inte. SPEL = spelets egna hus som jämförelse, PROV = dörrsatser med OpenBothWays uttryckligt satt."""
import collections, math, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import dorrar as A  # noqa: E402
R, wb, KIT, PY = A.R, A.wb, A.KIT, sys.executable
SESSION = R.SESSION = A.SESSION = "nordic-dorrvrid" if sys.argv[1:2] == ["vridning"] else "nordic-dorrprov"; TMP = ROOT / ".tmp" / SESSION[7:]; MOD = A.MOD
SPEL = {"SPEL_House_Village_E_1I04sf": "{230EB641379A24C0}Prefabs/Structures/Houses/Village/House_Village_E_1I04/House_Village_E_1I04sf.et",
        "SPEL_Villa_Police": "{151CFDB2968ADB77}Prefabs/Structures/Houses/Villa/Villa_E_2I01/Villa_E_2I01_Police.et",
        "SPEL_Warehouse_01": "{12310677867A85D4}Prefabs/Structures/Industrial/Houses/Warehouse_01/Warehouse_01.et"}
INT = ("{1623DE74CC2B83E5}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_R_INT_ST_B.et", [("{AFA2D68D932004AD}Prefabs/Structures/BuildingParts/Doors/Door_Village_E_A_RIGHT_INT_ST_B.et", "566A72C5C4238190", "socket_door_RIGHT")])
GAR = ("{0BB684BD42CCD7E1}Prefabs/Structures/BuildingParts/Doors/DoorSet_Garage_E_03_EXT.et", [("{B8592AD38C663410}Prefabs/Structures/BuildingParts/Doors/Door_Garage_E_03_A_RIGHT_EXT_COV_B.et", "5864884E712012FA", "Socket_Door_right"),
       ("{D3E6BB6CF61CCEB4}Prefabs/Structures/BuildingParts/Doors/Door_Garage_E_03_A_LEFT_EXT_COV_B.et", "5864884E7120121A", "Socket_Door_left")])
PROV = {"PROV_int_0": (INT, 0), "PROV_int_1": (INT, 1), "PROV_garage_0": (GAR, 0), "PROV_garage_1": (GAR, 1)}


def huslista():
    L = [n for n in A.HUS if any((MOD / "Prefabs").rglob(n + ".et"))]
    for p in sorted((MOD / "Prefabs/Structures").rglob("SO_*.et")):       # hus med egna dörrsatser som listan saknar
        if not {"Dst", "Doors", "Delar", "Base", "Furniture", "Inredning"} & set(p.parts) and p.stem not in L and "SCR_DestructibleBuildingEntity" in p.read_text(encoding="utf-8")[:60] and re.search(r"DoorSet|_Dorr", p.read_text(encoding="utf-8")) and not re.search(r"Gra$|Gul$|Vit$|Ljusgra$", p.stem):
            L.append(p.stem)
    return L


def addon():
    ta = TMP / "addons/SO_DorrProv"; shutil.rmtree(ta, ignore_errors=True); (ta / "Scripts/Game").mkdir(parents=True); (ta / "Prefabs").mkdir()
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_DorrProv"\n GUID "5A07E57A11D1DAD6"\n TITLE "DorrProv"\n Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_DorrSpelare.c", ta / "Scripts/Game/SO_DorrSpelare.c"); ut = {}
    for i, (n, ((satt, blad), v)) in enumerate(PROV.items()):
        t = f'GenericEntity : "{satt}" {{\n ID "26326831C74F1A1C"\n {{\n'
        for b, bid, piv in blad:
            t += f'  GenericEntity : "{b}" {{\n   ID "{bid}"\n   components {{\n    DoorComponent "{{221C667A9F7D4B69}}" {{\n     OpenBothWays {v}\n    }}\n    Hierarchy "{{7642683606C70747}}" {{\n     PivotID "{piv}"\n    }}\n   }}\n  }}\n'
        name = f"{{5A07E57A11D1DB{16 + i:02X}}}Prefabs/{n}.et"; (ta / f"Prefabs/{n}.et").write_text(t + " }\n}\n", encoding="utf-8", newline="\n")
        k = "".join(f"  EntityPrefabResourceClass {x} {{\n  }}\n" for x in ("PC", "XBOX_ONE : PC", "XBOX_SERIES : PC", "PS4 : PC", "PS5 : PC", "HEADLESS : PC"))
        (ta / f"Prefabs/{n}.et.meta").write_text(f'MetaFileClass {{\n Name "{name}"\n Configurations {{\n{k} }}\n}}\n', encoding="utf-8", newline="\n"); ut[n] = name
    return ta, ut


def mat(rader, ta):
    TMP.mkdir(parents=True, exist_ok=True); (TMP / "dorrprov.txt").write_text("".join(f"{a} {b}\n" for a, b in rader), encoding="ascii", newline="\n")
    r = R.run([PY, KIT / "wb.py", "run", "--plugin", "SO_SpeltestPlugin", "--source", ROOT / "tools/speltest/SO_SpeltestPlugin.c", "--project", MOD, "--world", A.VARLD, "--input", TMP / "dorrprov.txt", "--work", TMP / "play",
               "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open", "--dep", "5A07E57A11D1DAD6", "--addons-dir", ta.parent])
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        raise RuntimeError("Workbench startade inte")
    pid, t0, last, klar = int(m[1]), time.time(), 0, False; log = sorted((TMP / "play/profile/logs").glob("logs_*"))[-1] / "console.log"
    try:
        while not klar and time.time() - t0 < 120 + 35 * len(rader) and wb.pid_alive(pid):
            L = log.read_text(encoding="utf-8", errors="replace").splitlines(True)
            for x in (x for x in L[last:] if x.endswith("\n")):
                last += 1
                if "[SO] DS" in x or "Virtual Machine Exception" in x or re.search(r"SCRIPT +\(E\)", x):
                    print(time.strftime("%H:%M:%S"), x.strip()[-200:], flush=True)
                klar |= "DS done" in x
            time.sleep(.5)
        shutil.copyfile(log, TMP / "console.log")
    finally:
        if wb.pid_alive(pid):                                       # bara den Workbench som steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    (TMP / "matt").mkdir(exist_ok=True); n = 0
    for f in (TMP / "play/profile").rglob("prov_*.txt"):
        if f.stat().st_mtime > t0 - 60:
            shutil.copyfile(f, TMP / "matt" / f.name); n += 1
    print("filer", n, "av", len(rader), "klart", klar, flush=True)


def las(namn=()):
    """Läget efter varje steg A B A A B B: 0 stängd, + rätt håll, - bakåt."""
    for f in sorted((TMP / "matt").glob("prov_*.txt")):
        if namn and f.stem[5:] not in namn:
            continue
        D, S = {}, collections.defaultdict(list)
        for l in f.read_text(encoding="utf-8").splitlines():
            v = l.split()
            if v[0] == "D": D[int(v[1])] = (Path(v[2].split("}")[-1]).stem, float(v[3]), [float(x) for x in l.split("|")[1].split()])
            elif v[0] == "S": S[int(v[2])].append(float(v[5]))
        g = collections.Counter((D[i][0], round(math.degrees(D[i][1])), " ".join(f"{x:+.2f}" for x in S[i])) for i in D)
        print(f"== {f.stem[5:]}: {len(D)} dörrar"); [print(f"   {n} x {a[:46]:46s} {b:5d}  {c}") for (a, b, c), n in g.items()]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["las"]:
        las(a[1:]); raise SystemExit
    ta, prov = addon(); alla = {**prov, **SPEL, **{n: A.ref(n) for n in huslista()}}
    if a[:1] == ["vridning"]:                                   # samma hus i flera vridningar, utsatta vridna (S), vridna efteråt (R) och med öppna dörrar (O)
        E = {"polis": "SO_Polishus_SE", "cipca": "SO_Lanthandel_01", "hall": "SO_Maskinhall_Falu"}
        red = {k: re.search(r'Name "([^"]+)"', next((MOD / "PrefabsEditable").rglob(f"E_{n}.et.meta")).read_text(encoding="utf-8"))[1] for k, n in E.items()}
        alla = {f"VRID_{k}_{l}{v}": f"{red[k]} {l} {v}" for k in E for l, v in (("S", 0), ("S", 97), ("S", 180), ("R", 97), ("R", 180), ("O", 180))}
        alla |= {f"VRID_spel_{l}{v}": f"{SPEL['SPEL_House_Village_E_1I04sf']} {l} {v}" for l, v in (("S", 0), ("S", 180), ("R", 180), ("O", 180))}; a = []
    rader = [(n, alla[n] if n in alla else A.ref(n)) for n in (a[0].split(",") if a and a[0][:2] != "--" else alla)]
    print(len(rader), [n for n, _ in rader], flush=True)
    if "--torr" in a:
        raise SystemExit
    q = R.WBQ / "queue.txt"
    if SESSION.encode() not in q.read_bytes():
        raw = q.read_bytes(); q.write_bytes(raw + (b"" if raw.endswith(b"\n") else b"\n") + f"{SESSION} | Skandinaviska objekt: prova dorrar med spelfigur (bara lasning) | 15\n".encode())
    while not R.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(R.WBQ / "wb.lock", SESSION):
            mat(rader, ta)
    finally:
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
    las([n for n, _ in rader])
