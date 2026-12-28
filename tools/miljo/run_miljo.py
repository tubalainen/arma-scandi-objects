r"""Fontänen och Lommannen: prov i ett eget litet addon (könamn nordic-miljo). mod\ rörs först av "lagg".

    python tools\miljo\run_miljo.py torr                 bygger provaddonet i .tmp\miljo\addons (ingen Workbench)
    python tools\miljo\run_miljo.py slot import,spel,nat  väntar på turen och kör stegen under ett lås
Steg: import = .xob och .edds byggs, spel = Workbenchs spelläge (lutande mark som i Game Master, bilder, rivning), nat = server och två klienter"""
import hashlib, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "tools" / m) for m in ("mpprov", "gm", "ljus")]
_a, sys.argv = sys.argv, sys.argv[:1]
import run_mpprov as M, gor_e, dampa  # noqa: E401,E402
sys.argv = _a
wb, KIT, PY, WBQ, MOD, skriv = M.wb, M.KIT, M.PY, M.WBQ, M.MOD, M.skriv
SESSION = M.SESSION = "nordic-miljo"
TMP, PACKAD = ROOT / ".tmp/miljo", ROOT / ".tmp/publik_packad"
IN, SRC = TMP / "in", TMP / "addons/SO_MiljoProv"
GUID, VARLD = "5A07E57A11D1DE00", "5A07E57A11D1DE01"
A, P = "Assets/Structures/Cultural/Nordic/Miljo", "Prefabs/Structures/Cultural/Nordic/Miljo"
MODELLER = ("Fontan", "Fontan_Vatten", "Fontan_Lov", "Lommannen", "Lommannen_Lag")
OBJ = {"font": "Fontan_01", "lov": "Fontan_01_Lov", "lom": "Lommannen", "lag": "Lommannen_Lag", "lomsno": "Lommannen_Sno", "lagsno": "Lommannen_Lag_Sno"}
PLATS = [f"{k}{g} {o} {max(g, .5)} {(205 + 50 * g) % 360}" for i, (k, o) in enumerate((("f", "font"), ("l", "lom"), ("g", "lag"))) for g in (0, 8, 15, 22)] + ["v0 lov 0.5 20", "v15 lov 15 200", "s8 lomsno 8 90", "t8 lagsno 8 30", "k15 flagg 15 60"] + [f"m{i} {o} 0.5 205" for i, o in enumerate(OBJ)]
GM = {"font": ("2.2 2.5 3.3", "0 1.0 0"), "lom": ("1.0 1.9 3.9", "0 1.7 0"), "lag": ("1.0 1.6 3.2", "0 1.05 0")}
ren = lambda p: p.read_text(encoding="utf-8-sig").replace("\r", "")
gref = lambda rel, bas: re.search(r'Name "([^"]+)"', ren(bas / (rel + ".meta")))[1]
gid = lambda s: hashlib.sha256(("SO_MILJOPROV|" + s).encode()).hexdigest()[:16].upper()


def gproj(med_mod):
    dep = '  "58D0FB3206B6F859"\n' + ('  "4011137F1A614505"\n' if med_mod else "")
    skriv(SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n{dep} }}\n}}\n')


def plan():
    L = ["9000 ut", "1500 tid 14.5"]
    for p in PLATS:
        n, o, g, _ = p.split()
        if n[0] == "m":
            L += ["3500 kam %s %s %s" % (n, *GM["font" if o in ("font", "lov") else o[:3]]), f"700 bild gm_{o}"]
            continue
        if o == "flagg":
            L += [f"3500 ned {n} 12 25 2 4", f"700 bild lut_{n}"]
            continue
        hog = o.startswith("lom")
        avst, mal = (6.2, 1.1) if o in ("font", "lov") else (7.0, 1.6) if hog else (5.6, 1.1)
        L += [f"3000 ned {n} {avst} 25 1.3 {mal}", f"700 bild lut_{n}"]
        if float(g) > 1:
            L += [f"1800 ned {n} 3.4 -30 .6 .1", f"700 bild fot_{n}"]
    for namn, obj, a, b in (("font_fram", "f0", "2.6 1.75 5.2", "0 1.15 0"), ("font_nara", "f0", "1.5 1.9 2.3", "0 1.3 0"), ("font_vatten", "f0", "2.3 1.35 1.5", "0 .55 0"), ("font_ovan", "f0", "1.0 3.6 3.2", "0 .9 0"), ("font_kant", "f0", "2.9 .8 1.2", "1.8 .3 .4"),
                            ("lov_fram", "v0", "2.4 1.9 4.6", "0 1.0 0"), ("lov_nara", "v0", "1.6 1.7 2.0", "0.2 .5 0"),
                            ("lom_fram", "l0", "1.6 1.6 6.6", "0 1.6 0"), ("lom_bak", "l0", "-2.6 2.2 -5.8", "0 1.6 0"), ("lom_sida", "l0", "6.4 1.7 .8", "0 1.6 0"), ("lom_ansikte", "l0", "-.7 3.0 1.75", ".05 2.92 .2"), ("lom_skylt", "l0", "-.25 .8 2.0", "0 .35 .5"), ("lom_skor", "l0", "-1.6 1.45 1.4", "0 1.05 .1"),
                            ("lom_vinge", "l0", "-1.6 2.6 2.6", "-.8 2.4 0"), ("lag_fram", "g0", "-1.5 1.7 5.0", "0 1.2 0"), ("lag_nara", "g0", "-1.6 1.2 2.2", "0 .4 0"), ("sno_fram", "s8", "-2.4 2.4 5.0", "0 1.6 0"), ("sno_nara", "s8", "-1.2 3.3 1.9", "0 2.7 0"), ("lagsno_fram", "t8", "2 1.6 4.6", "0 1.2 0"),
                            ("lom_25m", "l0", "5 2 24", "0 1.6 0"), ("lom_60m", "l0", "8 3 58", "0 1.6 0"), ("font_25m", "f0", "5 2 24", "0 1 0"), ("font_60m", "f0", "8 3 58", "0 1 0")):
        L += [f"3200 kam {obj} {a} {b}", f"700 bild {namn}"]
    L += ["9000 kam f0 1.5 1.9 2.3 0 1.3 0", "300 bild ljud_pa", "9000 kam v0 1.6 1.7 2.0 .2 .5 0", "300 bild ljud_av", "2500 kam f0 1.5 1.9 2.3 0 1.3 0"] + [f"250 bild ror_{i}" for i in range(6)]
    L += [f"300 lista {n} ute" for n in ("f0", "v0", "l0", "g0", "s8")] + ["300 kollision", "35000 lista f0 ute2", "1500 kam f0 1.5 1.9 2.3 0 1.3 0", "700 bild font_efter"]
    L += ["2500 kam f0 2.6 1.75 5.2 0 1.15 0", "300 kvar f0 fore", "300 riv f0", "300 riv l0", "6000 radera f8", "300 bild riven", "300 kvar f0 rivet", "300 kvar l0 rivet", "300 kvar f8 raderat"]
    return L


def bygg():
    """Provaddonet: exakt de filer som ska in i mod\\, plus Game Master-varianterna och provskriptet."""
    for d in ("Prefabs", "PrefabsEditable", "Scripts", "Worlds", "Particles", "Sounds"):
        shutil.rmtree(SRC / d, ignore_errors=True)
    for f in IN.rglob("*"):
        if f.is_file():
            m = SRC / f.relative_to(IN)
            b = f.read_bytes()
            if f.suffix == ".emat":                                          # samma ljushet som dampa.py ger när filen ligger i mod\
                r = dampa.rakna(f.relative_to(IN).as_posix(), b.decode("utf-8"))
                b = (r or b.decode("utf-8")).encode("utf-8")
            if m.exists() and (m.read_bytes() == b or f.name.endswith((".xob.meta", ".edds.meta"))):
                continue
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_bytes(b)
    urdata = gor_e.G.data
    gor_e.G.data = lambda r: (IN / r).read_bytes() if (IN / r).exists() else urdata(r)
    gor_e.G.data.cache_clear = lambda: None
    gor_e.las.cache_clear()
    rader = {r.split("|")[1]: r.split("|") for r in (TMP / "matt_rader.txt").read_text(encoding="utf-8").splitlines()}
    res = {}
    for k, n in OBJ.items():
        rel = f"{P}/SO_{n}.et"
        r = gref(rel, IN)
        v = rader[r]
        t = gor_e.gor(r, n, "401102", "", [float(x) for x in v[4].split()], [float(x) for x in v[5].split()], 401100)
        e = f"PrefabsEditable/Auto/Structures/Cultural/Nordic/Miljo/E_SO_{n}.et"
        res[k] = f"{{{gid(e)}}}{e}"
        skriv(SRC / e, t)
        skriv(SRC / (e + ".meta"), ren(IN / (rel + ".meta")).replace(r, res[k]).replace("EntityPrefabResourceClass", "EntityTemplateResourceClass"))
        assert t.count("{") == t.count("}"), e
    flagg = gref("PrefabsEditable/Auto/Props/Nordic/Utemiljo/E_SO_Flaggstang_Flagga.et", MOD)
    lista = lambda L: ", ".join(f'"{x}"' for x in L)
    c = (HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", lista([f"{k} {r}" for k, r in res.items()] + [f"flagg {flagg}"])).replace("@PLATS@", lista(PLATS))
    skriv(SRC / "Scripts/Game/SO_MiljoProv.c", c)
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', ren(MOD / "Worlds/SO_Test_GM.ent"))[1]
    skriv(SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    skriv(SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    skriv(SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    gproj(True)
    L = plan()
    skriv(TMP / "plan.txt", "\n".join(L) + "\n")
    print("provaddon", SRC, len(list(SRC.rglob("*"))), "filer,", len(L), "steg", round(sum(int(p.split()[0]) for p in L) / 1000), "s")
    return True


def imp(modeller=MODELLER, texturer=None):
    gproj(False)                                                             # modden behövs inte för importen
    data = SRC / A
    tex = texturer if texturer is not None else sorted((data / "Data").glob("*.tif"))
    a = [PY, str(KIT / "import_asset.py"), "--project", str(SRC)]
    for t in tex:
        a += ["--texture", str(t)]
    for m in modeller:
        a += ["--model", str(data / f"SO_{m}.fbx")]
    stopp, t0 = threading.Event(), time.time()

    def stampla():                                                           # se HOW.txt: Workbench ger .xob samma tid som .fbx
        while not stopp.wait(2):
            for log in (TMP / "imp").rglob("console.log"):
                m = log.stat().st_mtime
                if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(modeller):
                    continue
                for n in modeller:
                    x = data / f"SO_{n}.xob"
                    if x.exists() and x.stat().st_mtime < m:
                        os.utime(x)
                        print("omstämplad", x.name, flush=True)
    threading.Thread(target=stampla, daemon=True).start()
    try:
        r = subprocess.run(a + ["--work", str(TMP / "imp"), "--session", SESSION, "--timeout", "600"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        stopp.set()
        gproj(True)
    print(r.stdout[-3500:], r.stderr[-1500:], "import exit", r.returncode, flush=True)
    return r.returncode == 0


EGNA = {}                                                                    # objektens Game Master-filer i mod\, fylls av in_i_mod.py
FONSTER, VY = (2356, 1119), (354, 122, 1895, 777)


def prov_mod():
    r"""Samma utsättning, men med filerna som ligger i mod\ och Game Master-listans egna objekt."""
    global SRC, PACKAD
    ny = TMP / "addons2/SO_MiljoProv"
    shutil.rmtree(ny, ignore_errors=True)
    for d in ("Scripts", "Worlds"):
        shutil.copytree(SRC / d, ny / d)
    for f in ("addon.gproj",):
        shutil.copyfile(SRC / f, ny / f)
    s = ny / "Scripts/Game/SO_MiljoProv.c"
    c = s.read_text(encoding="utf-8")
    for k, n in OBJ.items():
        c, x = re.subn(rf'"{k} [^"]+"', f'"{k} {EGNA["SO_" + n]}"', c, count=1)
        assert x == 1
    skriv(s, c)
    L = [r for r in plan() if not re.search(r"bild ror|lom_60|font_60|_25m", r)]
    skriv(TMP / "plan.txt", "\n".join(L) + "\n")
    spara, SRC, PACKAD = (SRC, PACKAD), ny, MOD.parent
    try:
        return spel()
    finally:
        SRC, PACKAD = spara


def grip(pid, start, ut):
    import capture
    al = wb.windows(pid)
    hw = [h for h, t in al if t.startswith(start)] or [h for h, _ in al]
    if hw:
        ut.parent.mkdir(parents=True, exist_ok=True)
        capture.grab(hw[0], ut)


def dod(pid):
    if wb.pid_alive(pid):                                                    # bara den process som provet startade
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
        for _ in range(60):
            if not wb.pid_alive(pid):
                break
            time.sleep(1)


VISA = r"\[SO\] MI (?!shot)|SCRIPT +\(E\)|Hierarchy cannot|SO_Fontan|SO_Lommannen|SO_Miljo|RplCreationError|\(E\).*([Pp]article|[Ss]ound|acp|ptc)"


def spel():
    r = subprocess.run([PY, str(KIT / "wb.py"), "run", "--plugin", "SO_SpeltestPlugin", "--source", str(ROOT / "tools/speltest/SO_SpeltestPlugin.c"), "--project", str(SRC), "--world", f"{{{VARLD}}}Worlds/SO_Miljo.ent", "--addons-dir", str(PACKAD),
                        "--input", str(TMP / "plan.txt"), "--work", str(TMP / "wb"), "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    print(r.stdout[-1500:], r.stderr[-800:], flush=True)
    if r.returncode or not m:
        return False
    pid, sett, t0, klar = int(m[1]), 0, time.time(), False
    shutil.rmtree(TMP / "shots", ignore_errors=True)
    subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "niva.ps1"), str(pid), str(TMP / "niva.txt"), "500"])      # slutar själv när Workbench stängs
    try:
        while not klar and time.time() - t0 < 600 and wb.pid_alive(pid):
            rader = wb.console_log(TMP / "wb/profile").splitlines()
            for l in rader[sett:]:
                if s := re.search(r"\[SO\] MI shot (\S+?)'?$", l):
                    grip(pid, "World Editor", TMP / f"shots/{s[1]}.png")
                klar = klar or "[SO] MI klar" in l
            sett = len(rader)
            time.sleep(.1)
        skriv(TMP / "wb.log", wb.console_log(TMP / "wb/profile"))
    finally:
        dod(pid)
    print("\n".join(l[-420:] for l in (TMP / "wb.log").read_text(encoding="utf-8").splitlines() if re.search(VISA, l)), flush=True)
    return klar


def nat():
    ut = TMP / "packad/SO_MiljoProv"
    shutil.rmtree(ut, ignore_errors=True)
    ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(SRC), str(ut), "--session", SESSION, "--addons-dir", str(PACKAD)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-900:], flush=True)
    if r.returncode:
        return False
    bas, procs, prof = TMP / "kor" / time.strftime("%m%d_%H%M%S"), [], {}
    gem = ["-addonsDir", f"{TMP / 'packad'},{PACKAD}", "-addons", GUID, "-soMiljoMp"]

    def start(n, exe, extra):
        prof[n] = bas / n
        prof[n].mkdir(parents=True)
        p = subprocess.Popen([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        procs.append(p)
        print(time.strftime("%H:%M:%S"), n, "pid", p.pid, flush=True)
        return p

    def vanta(p, n, ok, tid):
        t0, sett = time.time(), 0
        while time.time() - t0 < tid and p.poll() is None:
            rader = wb.console_log(prof[n]).splitlines()
            for l in rader[sett:]:
                if s := re.search(r"\[SO\] MI shot (\S+?)'?$", l):
                    grip(p.pid, "Arma", TMP / f"shots/{s[1]}.png")
            sett = len(rader)
            if re.search(ok, "\n".join(rader)):
                return True
            time.sleep(.3)
        return False
    bra = True
    try:
        s = start("server", M.SRV, ["-server", "Worlds/SO_Miljo.ent", "-maxFPS", "60"])
        if not vanta(s, "server", r"MI SERVER satt objekt", 150):
            print("servern startade inte\n" + "\n".join(wb.console_log(prof["server"]).splitlines()[-25:])[:3000])
            return False
        for n in ("klient1", "klient2"):                                     # klient 2 ansluter efteråt och river allt
            c = start(n, M.SPEL, ["-client", "-window", "-username", "SO_" + n, *(["-soRiv"] if n == "klient2" else [])])
            k = vanta(c, n, r"MI KLIENT klar|Client event Disconnected|RplCreationError", 260)
            bra = bra and k and not re.search("RplCreationError|Disconnected", wb.console_log(prof[n]))
            print(n, "klar", k, time.strftime("%H:%M:%S"), flush=True)
            if c.poll() is None:
                c.kill()
                c.wait()
            time.sleep(4)
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill()
                p.wait()
    for n in prof:
        for l in wb.console_log(prof[n]).splitlines():
            if re.search(VISA, l):
                print(n, l[-420:])
    return bra


def slot(steg):
    while not M.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter")
            return 3
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in steg:
                ok = {"import": imp, "spel": spel, "nat": nat}[s]()
                print("STEG", s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
                if not ok:
                    return 1
        return 0
    finally:
        q = WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(slot(sys.argv[2].split(",")) if sys.argv[1] == "slot" else not bygg())
