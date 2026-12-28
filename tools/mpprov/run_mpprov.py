r"""Server- och klientprov: sätt ut hus under spelet och se om klienten klarar det (könamn nordic-fabrik).

    python tools\mpprov\run_mpprov.py bygg            provaddon med varianter, packas (Workbench)
    python tools\mpprov\run_mpprov.py slot a,b,v1   väntar på kön, bygger och kör; "slot ratta" valde och provade rättningen av fabriken
    python tools\mpprov\run_mpprov.py kor a,b,v1      ett fall i taget: klient med vid utsättningen, sedan en ny klient som ansluter efteråt
Kräver Workbench-kön. Modden läses från mappen i MODDIR (.tmp\mpprov\mod, en packad kopia). Rör bara processer som provet startat."""
import hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(KIT), str(ROOT / "tools/utstallning")]
import wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
LAGEN = {"v1": (1, 1), "v0": (0, 0), "v2": (1, 0)}      # hissdörrarna nere, uppe
MODDIR = [None]
SESSION = "nordic-fabrik"; WBQ = Path(r"Q:\Claude\wb"); MOD = ROOT / "mod/SkandinaviskaObjekt"; TMP = ROOT / ".tmp/mpprov"; PY = sys.executable
GUID, VARLD, PLATS = "5A07E57A11D1DB00", "5A07E57A11D1DB01", (1215.0, 2715.0)
STEAM = Path(r"Q:\Program Files (x86)\Steam\steamapps\common"); SPEL = STEAM / "Arma Reforger/ArmaReforgerSteamDiag.exe"; SRV = STEAM / "Arma Reforger Server/ArmaReforgerServerDiag.exe"
GUBBE = "{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et"
FAB, EFAB = "Prefabs/Structures/Industrial/Nordic/Fabrik/SO_Fabrik.et", "PrefabsEditable/Auto/Structures/Industrial/Nordic/Fabrik/E_SO_Fabrik.et"
HISSAR, BLAD = ("57132DCB367C8608", "57132DCB367C866A"), ("568C838F54E32476", "568C838F54E3245F")


def ref(rel):
    return re.search(r'Name "([^"]+)"', (MOD / (rel + ".meta")).read_text(encoding="utf-8"))[1]


def hissar(lagen):
    """Överskrivning som ger hissdörrarna (nere, uppe) ett uttryckligt läge: 1 går att öppna, 0 går inte."""
    ut = ""
    for h, lage in zip(HISSAR, lagen):
        ut += f'  GenericEntity {{\n   ID "{h}"\n   {{\n'
        for b in BLAD:
            ut += f'    GenericEntity {{\n     ID "{b}"\n     components {{\n      DoorComponent "{{221C667A9F7D4B69}}" {{\n       Enabled {lage}\n      }}\n     }}\n    }}\n'
        ut += "   }\n  }\n"
    return ut


def med_hissar(t, lage):
    m = '  GenericEntity {\n   ID "57132DCB5CEA6D51"\n'
    if t.count(m) != 1 or HISSAR[0] in t:
        raise ValueError("hittar inte platsen i SO_Fabrik.et")
    return t.replace(m, hissar(lage) + m)


def skriv(p, t):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8", newline="\n")


def gid(s):
    return hashlib.sha256(("SO_MPPROV|" + s).encode()).hexdigest()[:16].upper()


def fall():
    ser = lambda n: next(ref(p.relative_to(MOD).as_posix()) for p in (MOD / "PrefabsEditable").rglob(f"E_{n}.et"))
    f = {"a": ref(EFAB), "b": "{B1F1B1BEB21102A7}Prefabs/Structures/Industrial/Houses/FactoryHall_E_01/FactoryHall_E_01.et"}
    for v in LAGEN:
        f[v] = f"{{{gid('E' + v)}}}PrefabsEditable/MpProv/E_SO_Fabrik_{v}.et"
    f.update(kyrka=ser("SO_Kyrka_Landsort"), skola=ser("SO_Skola_Tegel"), skola2=ser("SO_Skola_Tegel_UtanKlotter"), radhus=ser("SO_Radhus_4"), friggebod=ser("SO_Friggebod_Falu"), systemet=ser("SO_Systembolaget_01"))
    return f


def kalla():
    import utstallning as U
    src = TMP / "SO_MpProv"; shutil.rmtree(src, ignore_errors=True)
    skriv(src / "addon.gproj", f'GameProject {{\n ID "SO_MpProv"\n GUID "{GUID}"\n TITLE "MP-prov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    x, z = PLATS
    skriv(src / "Scripts/Game/SO_MpProv.c", (HERE / "SO_MpProv.c").read_text(encoding="utf-8").replace("@GUBBE@", GUBBE).replace("@PLATS@", f"{x:g} 0 {z:g}"))
    orig = subprocess.run(["git", "-C", str(ROOT / ".tmp/github/arma-scandi-objects"), "show", f"d473896:mod/SkandinaviskaObjekt/{FAB}"], capture_output=True, check=True).stdout.decode("utf-8-sig").replace("\r", "")
    e = (MOD / EFAB).read_text(encoding="utf-8-sig"); meta, emeta = [(MOD / (r + ".meta")).read_text(encoding="utf-8") for r in (FAB, EFAB)]
    for v, lage in LAGEN.items():
        r = f"{{{gid(v)}}}Prefabs/MpProv/SO_Fabrik_{v}.et"; er = fall()[v]
        skriv(src / r[18:], med_hissar(orig, lage)); skriv(src / (r[18:] + ".meta"), meta.replace(ref(FAB), r))
        skriv(src / er[18:], e.replace(ref(FAB), r)); skriv(src / (er[18:] + ".meta"), emeta.replace(ref(EFAB), er))
        assert r in (src / er[18:]).read_text(encoding="utf-8")
    klasser = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    skriv(src / "Worlds/SO_MpProv.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n')
    skriv(src / "Worlds/SO_MpProv.ent.meta", f'MetaFileClass {{\n Name "{{{VARLD}}}Worlds/SO_MpProv.ent"\n Configurations {{\n{klasser} }}\n}}\n')
    skriv(src / "Worlds/SO_MpProv_Layers/default.layer", "")
    return src


def bygg():
    src = kalla(); ut = TMP / "packad/SO_MpProv"; shutil.rmtree(ut, ignore_errors=True); ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(src), str(ut), "--session", SESSION, "--addons-dir", str(MODDIR[0] or TMP / "mod")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-3500:]); return r.returncode


def prov(namn, hus, dedikerad=True):
    bas = TMP / "kor" / f"{time.strftime('%H%M%S')}_{namn}"; procs, prof = [], {}
    gem = ["-addonsDir", f"{TMP / 'packad'},{MODDIR[0] or TMP / 'mod'}", "-addons", GUID, "-soMpProv"]

    def start(n, exe, extra):
        prof[n] = bas / n; prof[n].mkdir(parents=True)
        p = subprocess.Popen([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); return p

    las = lambda n: wb.console_log(prof[n])

    def vanta(p, n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and p.poll() is None and not re.search(ok, las(n)):
            time.sleep(1)
        return bool(re.search(ok, las(n)))
    res = {}
    try:
        s = start("server", SRV if dedikerad else SPEL, ["-server", "Worlds/SO_MpProv.ent", "-maxFPS", "60", *([] if dedikerad else ["-noSound"]), "-soMpHus", hus])
        if not vanta(s, "server", r"\[SO\] MP start server", 150):
            print(f"{namn}: servern startade inte\n" + "\n".join(las("server").splitlines()[-25:])[:3000]); return None
        time.sleep(5)
        for k in ("klient1", "klient2"):                    # klient2 ansluter när huset redan står där
            c = start(k, SPEL, ["-client", "-window", "-noSound", "-username", "SO_" + k])
            vanta(c, k, r"MP KLIENT klar|Client L2 connection destroyed|Client event Disconnected|RplCreationError", 150); time.sleep(2)
            t = las(k); fel = sorted(set(re.findall(r"RplCreationError.*", t))); sist = re.findall(r"\[SO\] MP KLIENT \d+.*", t)
            res[k] = {"klar": "MP KLIENT klar" in t, "fel": fel, "gm": len(re.findall(r"GM oppen true", t)), "hus2": max([int(x) for x in re.findall(r"hus2 (\d+)", t)] or [0]), "sist": sist[-1][:150] if sist else "ingen rad", "mest": max([int(x) for x in re.findall(r"dorrar (\d+)", "\n".join(sist))] or [0])}
            if c.poll() is None:
                c.kill(); c.wait()
            time.sleep(4)
        res["server"] = re.findall(r"\[SO\] MP SERVER.*", las("server"))
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill(); p.wait()
    skriv(bas / "resultat.json", json.dumps(res, indent=1, ensure_ascii=False)); print(f"== {namn} ({bas.name})\n" + json.dumps(res, indent=1, ensure_ascii=False), flush=True)
    return res


def min_tur():
    q = [r for r in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if r.strip() and not r.startswith("#")]
    if not any(r.split("|")[0].strip() == SESSION for r in q):
        raise SystemExit("köraden är borta, avbryter")
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace")
    return q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION and not (WBQ / "wb.lock").exists()


def ok(r):
    """Båda klienterna klara, inga fel, samma antal dörrar som servern, och hus 2 (utsatt med GM öppet) syns hos klient 2."""
    if not r:
        return False
    d = re.search(r"dorrar (\d+)", " ".join(r["server"]))
    return all(r[k]["klar"] and not r[k]["fel"] and d and r[k]["mest"] == int(d[1]) for k in ("klient1", "klient2")) and r["klient2"]["gm"] > 0 and r["klient2"]["hus2"] > 0


def ratta(lagen):
    """Skriver hissdörrarnas läge i moddens SO_Fabrik.et. Ger tillbaka den gamla filens innehåll."""
    f = MOD / FAB; fore = f.read_bytes()
    f.write_bytes(med_hissar(fore.decode("utf-8"), lagen).encode("utf-8")); return fore


def ratt_och_prov():
    """Provar v2, väljer läge, ändrar modden, packar den och provar den riktiga fabriken. Faller provet läggs den gamla filen tillbaka."""
    lista = fall(); r = prov("v2", lista["v2"])
    nere = [float(x) for x in re.findall(r"HISS ([-\d.]+)", " ".join(r["server"]))] if r else []
    val = LAGEN["v2"] if ok(r) and nere and max(nere) < 1 else LAGEN["v0"]
    print("hissdörrar som går att öppna i v2, höjd:", nere, "v2 ok:", ok(r), "valt läge (nere, uppe):", val, flush=True)
    fore = ratta(val); klart = False
    try:
        ny = TMP / "mod_ny"; shutil.rmtree(ny, ignore_errors=True); ny.mkdir(parents=True)
        p = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(MOD), str(ny / "SkandinaviskaObjekt"), "--session", SESSION], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((p.stdout + p.stderr)[-1800:], flush=True)
        if p.returncode == 0:
            MODDIR[0] = ny; klart = ok(prov("riktig", lista["a"]))
            k = subprocess.run([PY, str(KIT / "wb.py"), "check", "--project", str(MOD), "--session", SESSION], capture_output=True, text=True, encoding="utf-8", errors="replace")
            print("wb.py check exit", k.returncode, (k.stdout + k.stderr)[-1800:], flush=True)
    finally:
        if not klart:
            (MOD / FAB).write_bytes(fore)
        print("RIKTIGA FABRIKEN", "GODKÄND" if klart else "FÖLL, gamla filen tillbaka", flush=True)
    return klart


def slot(namn, med_bygg):
    """Väntar på turen, håller låset hela vägen, tar bort sin egen körad efteråt. Första fallet a måste återskapa felet, annars avbryts resten."""
    while not min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower().count("armareforger"):
            print("Spelet eller Workbench kör redan, avbryter"); return 2
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            if med_bygg and bygg():
                print("bygget föll"); return 1
            if namn == ["ratta"]:
                return 0 if ratt_och_prov() else 4
            lista, ded = fall(), True
            for n in namn:
                r = prov(n, lista[n], ded)
                if r is None and ded:
                    ded = False; print("byter till spelets Diag som server"); r = prov(n, lista[n], ded)
                if r is None or (n == "a" and not any(r[k]["fel"] for k in ("klient1", "klient2"))):
                    print(f"{n}: felet återskapades inte, avbryter"); return 3
        return 0
    finally:
        q = WBQ / "queue.txt"; q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "torr":
        print(kalla()); raise SystemExit
    if sys.argv[1] == "bygg":
        raise SystemExit(bygg())
    if sys.argv[1] == "slot":
        raise SystemExit(slot(sys.argv[2].split(","), "--utanbygg" not in sys.argv))
    lista = fall()
    for n in sys.argv[2].split(","):
        prov(n, lista[n], "--spelserver" not in sys.argv)
