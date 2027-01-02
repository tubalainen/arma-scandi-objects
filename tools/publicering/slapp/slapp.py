"""Slapp av modden: python tools/publicering/slapp/slapp.py <steg,...> fran ett eget arbetstrad i .tmp/<namn>/repo, under ko-namnet nordic-publik. torr = bara provaddonet."""
import hashlib, os, re, shutil, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[3]; L = R.parent; S = L.parents[1]; KIT = Path("Q:/Claude/workbench-api-baseline/tools"); WBQ = Path("Q:/Claude/wb"); Q = WBQ / "queue.txt"
os.environ["WBB_LOCK"] = str(WBQ / "wb.lock"); os.environ["PYTHONIOENCODING"] = "utf-8"
sys.path[:0] = [str(KIT), str(R / "tools/utstallning"), str(R / "tools/publicering"), str(R / "tools/mpprov")]
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.dont_write_bytecode = True
import wb, pak, fonster
ME = "nordic-publik" if sys.argv[1:2] == ["publicera"] else "nordic-publik-prov"; PY = sys.executable; MOD = R / "mod/SkandinaviskaObjekt"; UT = R / ".tmp/publik/SkandinaviskaObjekt"; PACK = R / ".tmp/publik_packad/SkandinaviskaObjekt"; GAMMAL = S / ".tmp/publik_packad/SkandinaviskaObjekt"
P = L / "prov"; GUID, VARLD = "5A07E57A11D1DB10", "5A07E57A11D1DB11"
VER = "1.0.14"; ANT = 484; FORRA = "8148216"
ren = lambda p: p.read_text(encoding="utf-8-sig").replace("\r", "")
def skriv(p, t): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8", newline="\n")
def sub(*a, env=None):
    r = subprocess.run([PY, *map(str, a)], cwd=R, text=True, encoding="utf-8", errors="replace", capture_output=True, env={**os.environ, **(env or {})})
    print((r.stdout + r.stderr)[-5000:], "exit", r.returncode, flush=True); return r
sha = lambda: hashlib.sha256((PACK / "data.pak").read_bytes()).hexdigest()
conf = lambda t: re.findall(r'"(\{[0-9A-F]{16}\}[^"]+)"', t)
CONF = "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"
HUS = ["SO_Polishus_SE", "SO_Korvkiosk_01", "SO_Systembolaget_01", "SO_Bensinstation_Mackapar", "SO_Lanthandel_01", "SO_Station_01", "SO_Lekplats_01", "SO_Fabrik",
       "SO_Skola_Tegel", "SO_Kyrka_Landsort", "SO_Villa60_PanelGul", "SO_Radhus_4", "SO_Ladugard_01", "SO_Lamellhus_3van", "SO_Vattentorn_Tegel", "SO_Garage_Gul", "SO_Forskola_01",
       "SO_Maskinhall_Falu", "SO_Friggebod_Falu", "SO_Garage_Vit", "SO_Bathus_01", "SO_Sjobod_01", "SO_Vattentorn_Svamp", "SO_FarmHouse_E_1L01_Falu", "SO_Skola_Tegel_UtanKlotter", "SO_Polishus_SE_Villa", "SO_Lek_Sandlada"]      # hus som ändrats sedan förra versionen
BORTA = re.compile(r"forskola.*backe|_fsk_.*backe|/so_fsk_trappa_(bak|fram)\.(xob|et)$")                       # borttaget med flit (ägaren 2026-12-30: inget särskilt för sluttning)

def nya():
    g = subprocess.run(["git", "-C", str(R), "show", f"{FORRA}:mod/SkandinaviskaObjekt/{CONF}"], capture_output=True, check=True).stdout.decode("utf-8")
    return [x for x in conf(ren(MOD / CONF)) if x not in set(conf(g))]

def objekt():
    """Alla nya objekt och husen i HUS, packade i rader efter storlek. Sista kolumnerna: 1 = flyttas, 2 = färdig plats med så många delar."""
    alla = conf(ren(MOD / CONF)); nam = lambda r: Path(r.split("}")[1]).stem[2:]; N = nya(); M = {}
    for x in (R / "tools/gm/matt.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        v = x.split("|")
        if v[0] == "M": a = [abs(float(q)) for i in (4, 5) for q in v[i].split()[::2]]; M[Path(v[1]).stem] = max(a)
    val = [r for r in alla if nam(r) in HUS or r in N or "Flaggstang" in r]; assert not set(HUS) - {nam(r) for r in val}, set(HUS) - {nam(r) for r in val}
    val = [r for r in val if nam(r) != "SO_Torg_Residensstaden"]                # samma delar som i _Sten
    rad = {}
    for r in val:
        t = ren(MOD / r.split("}")[1]); rad[r] = len(re.findall(r"SCR_EditorLinkEntry", t))
    PL = {"SO_Torg_Residensstaden_Sten": 70, "SO_Torg_Stortorget": 19, "SO_Torg_Torgdagen": 14, "SO_Torg_Lilla": 9, "SO_Domarring_01": 7}
    okant = [nam(r) for r in val if nam(r) not in M and not rad[r]]; assert not okant, okant
    rr = lambda r: PL[nam(r)] if rad[r] else M[nam(r)]
    ut, x, z, h = [], 1395.0, 2700.0, 0.0
    for r in sorted(val, key=lambda r: -rr(r)):
        flytt = not rad[r] and bool(rr(r) < 25 and re.search("Flaggstang|Fontan|Forskol|Fyr|Jakt|Nat|Musik|Damm|Svards|Tegel|Kiosk|kiosk|Brunn|Verkstad_02|Kraftlykt|Gravlykta_Rund|Vardkas|Skogstroll|Sjomans", nam(r))); b = 2 * rr(r) + 5 + 9 * flytt
        if x + b > 1700: x, z, h = 1395.0, z + h, 0.0
        ut.append(f"{nam(r)} {r} {x + rr(r) + 2:.0f} {z + rr(r) + 2:.0f} {rr(r) if rad[r] else min(max(3, rr(r) * .6), 14):.0f} {2 if rad[r] else int(flytt)} {rad[r]}"); x += b; h = max(h, 2 * rr(r) + 5)
    objekt.z = z + h; print("yta", 1395, 2700, "till z", z + h); return ut

def grund(o):
    """Grundfilen bakom varje objekt i Game Master, pa samma plats. Fardiga platser har ingen."""
    ut = []
    for v in (x.split() for x in o):
        m = re.search(r': "(\{[0-9A-F]{16}\}[^"]+\.et)"', ren(MOD / v[1].split("}")[1]))
        if v[5] != "2" and m: ut.append(f"{v[0]} {m[1]} {v[2]} {v[3]}")
    return ut
def torr():
    import utstallning as U
    o = objekt(); src = P / "SO_Slapp"; shutil.rmtree(src, ignore_errors=True)
    skriv(src / "addon.gproj", f'GameProject {{\n ID "SO_Slapp"\n GUID "{GUID}"\n TITLE "Slapprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    skriv(src / "Scripts/Game/SO_Slapp.c", ren(Path(__file__).with_name("SO_Slapp.c")).replace("@OBJ@", ",\n".join(f'"{x}"' for x in o)).replace("@GRUND@", ",\n".join(f'"{x}"' for x in grund(o))).replace("@GUBBPLATS@", "1390 0 2800").replace("@HORN@", f"1715 400 {objekt.z + 10:.0f}"))
    k = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    skriv(src / "Worlds/SO_Slapp.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n'); skriv(src / "Worlds/SO_Slapp.ent.meta", f'MetaFileClass {{\n Name "{{{VARLD}}}Worlds/SO_Slapp.ent"\n Configurations {{\n{k} }}\n}}\n'); skriv(src / "Worlds/SO_Slapp_Layers/default.layer", "")
    print(len(o), "objekt i provet,", len(nya()), "nya"); return True

def bild():
    """Menybild som slutar pa _H blir gra vid import. Importera under annat namn i ett litet eget addon och ta over filen och fargtypen."""
    n, d = "SO_Gardesgard_Ande_H", "UI/Textures/EditorPreviews/SkandinaviskaObjekt"; a = P / "SO_BildImp"; shutil.rmtree(a, ignore_errors=True)
    skriv(a / "addon.gproj", 'GameProject {\n ID "SO_BildImp"\n GUID "5A07E57A11D1DB20"\n TITLE "Bildimport"\n Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n')
    t = a / d / (n + "_Farg.tif"); t.parent.mkdir(parents=True); shutil.copyfile(MOD / d / (n + ".tif"), t)
    r = sub(KIT / "import_asset.py", "--project", a, "--texture", t, "--work", P / "imp", "--session", ME, "--timeout", "300")
    b = t.with_suffix(".edds").read_bytes(); ref = (MOD / d / "SO_Gardesgard_Ande_V.edds").read_bytes(); assert len(b) == len(ref) and b[128] == ref[128], (len(b), len(ref), b[128], ref[128])
    mf = MOD / d / (n + ".edds.meta"); g, ny = ren(mf), ren(Path(str(t.with_suffix(".edds")) + ".meta")); assert "OneChannel" not in ny
    ny = re.sub(r'Name "[^"]+"', lambda _: re.search(r'Name "[^"]+"', g)[0], ny, count=1); mf.write_text(ny, encoding="utf-8", newline="\n"); (MOD / d / (n + ".edds")).write_bytes(b); return True

def pack():
    g = sub(R / "tools/publicering/bygg_publik.py"); (L / "bygg.log").write_text(g.stdout + g.stderr, encoding="utf-8")
    if g.returncode or "ej importerad" in g.stdout: return False
    return sub(KIT / "wb.py", "pack", UT, PACK, "--session", ME).returncode == 0 and jamfor()

def jamfor():
    ext = {".et", ".xob", ".edds", ".c", ".conf", ".emat", ".layout", ".ptc", ".acp"}; las = lambda d: pak.entries(str(d / "data.pak")); m, o = las(PACK); m0, o0 = las(GAMMAL); norm = lambda e: e[0].replace("\\", "/").lower()
    ip, i0 = {norm(e): e for e in o}, {norm(e): e for e in o0}; disk = {p.relative_to(UT).as_posix().lower(): p for p in UT.rglob("*") if p.is_file()}
    fel = ["ej pa disk " + n for n in ip if n not in disk] + ["ej i pak " + n for n in disk if n not in ip and Path(n).suffix in ext]
    fel += ["olika " + n for n, e in ip.items() if n in disk and Path(n).suffix in ext and pak.read(m, *e[1:4]) != disk[n].read_bytes()]
    fel += ["namn " + n for n in ip if re.search(r"so_alko|polishus_(no|dk|fi)|(?<!skola_bank)_(no|dk|fi)\.|so_test|debug", n)] + ["FORSVUNNEN " + n for n in i0 if n not in ip and not BORTA.search(n)]
    andrad = [n for n, e in i0.items() if n in ip and pak.read(m0, *e[1:4]) != pak.read(m, *ip[n][1:4])]; skriv(L / "andrade.txt", "\n".join(andrad)); skriv(L / "nyfiler.txt", "\n".join(n for n in ip if n not in i0))
    g = (PACK / "addon.gproj").read_text(encoding="utf-8-sig"); fel += [] if 'TITLE "Swedish Objects"' in g and '"4011137F1A614505"' in g else ["gproj"]
    n = len(list((UT / "PrefabsEditable").rglob("E_*.et"))); fel += [] if n == ANT else [f"E_ {n}"]
    print("JAMFOR", len(ip), "filer, forra", len(i0), "andrade", len(andrad), andrad[:25], round((PACK / "data.pak").stat().st_size / 1e6, 1), "MB fel", len(fel), fel[:12], "sha", sha(), flush=True); return not fel

def mot13():
    """Jamfor paketet med det provade 1.0.13. Bantningen ska bara gora bilder mindre: inget far forsvinna, ingen bild far vaxa och listan over allt annat som andrats ska lasas igenom."""
    import struct
    norm = lambda e: e[0].replace("\\", "/").lower(); (m, o), (m0, o0) = (pak.entries(str(d / "data.pak")) for d in (PACK, L / "ref_1013/SkandinaviskaObjekt"))
    ny, ga = {norm(e): e for e in o}, {norm(e): e for e in o0}; matt = lambda b: struct.unpack("<II", b[12:20])[::-1]; G = {"mindre": [], "storre": [], "samma storlek": [], "ovrigt": []}
    for n in sorted(ny.keys() & ga.keys()):
        a, b = pak.read(m0, *ga[n][1:4]), pak.read(m, *ny[n][1:4])
        if a == b: continue
        if n.endswith(".edds"): x, y = matt(a), matt(b); G["mindre" if y[0] * y[1] < x[0] * x[1] else "storre" if y[0] * y[1] > x[0] * x[1] else "samma storlek"].append(f"{n} {x[0]}x{x[1]} -> {y[0]}x{y[1]}")
        else: G["ovrigt"].append(n)
    bort, nytt = sorted(ga.keys() - ny.keys()), sorted(ny.keys() - ga.keys())
    skriv(L / "mot13.txt", "\n".join(f"== {k} {len(v)}\n" + "\n".join(v) for k, v in {**G, "borta": bort, "nya": nytt}.items()))
    vantat = {x.split("SkandinaviskaObjekt/", 1)[1].strip().lower() for x in ren(R / "tools/bantning/andrade.txt").splitlines() if "SkandinaviskaObjekt/" in x}
    utom = [x for k in ("mindre", "storre", "samma storlek") for x in G[k] if x.split(" ")[0] not in vantat]; print("bilder som inte star i bantningens lista:", len(utom), *utom[:40], sep="\n  ")
    print("MOT13", {k: len(v) for k, v in G.items()}, "borta", len(bort), bort[:10], "nya", len(nytt), "storre", G["storre"][:10], f"{(L / 'ref_1013/SkandinaviskaObjekt/data.pak').stat().st_size / 1e6:.1f} -> {(PACK / 'data.pak').stat().st_size / 1e6:.1f} MB", flush=True); return not bort and not G["storre"]

def gmkopia():
    v = MOD / "Worlds"; v.mkdir(exist_ok=True); f = v / "SO_Test_GM.ent"; shutil.copyfile(S / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent", f)
    try: r = sub(R / "tools/gm/run_gm.py", "nu", "kopia,gen")
    finally: f.unlink(); v.rmdir()
    return r.returncode == 0 and "STEG FEL" not in r.stdout and "inga fel" in r.stdout

GMSPEL = "|".join(["Nordic/Miljo", "Torg_", "Domarring", "Brandstation", "Stadshus", "Stallverk", "Natstation", "Fyr_", "Verkstad", "Jakttorn", "Flaggstang", *[h + "$" for h in HUS]])
def gm():
    r = sub(R / "tools/gm/run_gm.py", "nu", "spel", env={"GM_SPEL": GMSPEL}); (L / "gm.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    for pid in set(re.findall(r"^pid (\d+)", r.stdout, re.M)):              # vart eget Workbench far inte sta kvar infor uppladdningen
        subprocess.run(["powershell", "-NoProfile", "-Command", f"$p=Get-CimInstance Win32_Process -Filter 'ProcessId={pid}'; if($p -and $p.CommandLine -like '*1012*gmmeny*'){{Stop-Process -Id {pid} -Force; Wait-Process -Id {pid} -Timeout 90 -ErrorAction SilentlyContinue}}"])
    t = r.stdout; f = R / ".tmp/gmmeny/spel_console.log"; c = f.read_text(encoding="utf-8", errors="replace") if f.exists() else "SCRIPT    (E)"; m = re.search(r"GMT resultat (\d+) av (\d+)", t)
    ok = bool(m and m[1] == m[2] and "GMT tab count OK" in t and "BEROENDE OK" in t and "SPEL KLART" in t and "SCRIPT    (E)" not in c); print("GM", "GODKANT" if ok else "FOLL", m and m[0]); return ok

SIDOR = {"server": "SERVER", "klient1": "KLIENT1", "server2": "SERVER2", "klient2": "KLIENT2"}
def las(bas, n):
    """Loggen med varvets egna sidnamn: spelaren ar nummer 1 i bada varven."""
    t = wb.console_log(bas / n)
    return re.sub(r"(SL (?:BILD|DEL|BILDKLAR) )(?:SERVER|KLIENT\d+)", lambda m: m[1] + SIDOR[n], t)

def nat():
    import run_mpprov as M
    h0 = sha(); ut = P / "packad/SO_Slapp"; shutil.rmtree(ut, ignore_errors=True); ut.parent.mkdir(parents=True, exist_ok=True); torr()
    if sub(KIT / "wb.py", "pack", P / "SO_Slapp", ut, "--session", ME, "--addons-dir", PACK.parent).returncode: return False
    bas, procs, prof = P / "kor" / time.strftime("%H%M%S"), {}, {}
    logg = lambda n: wb.console_log(prof[n])
    def start(n, exe, extra):
        prof[n] = bas / n; prof[n].mkdir(parents=True)
        procs[n] = fonster.starta([str(exe), *extra, "-profile", str(prof[n]), "-addonsDir", f"{P / 'packad'},{PACK.parent}", "-addons", GUID, "-soSlapp"], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print(time.strftime("%H:%M:%S"), n, "pid", procs[n].pid, flush=True)
    def vanta(n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and all(p.poll() is None for p in procs.values()):
            if re.search(ok, logg(n)): return True
            time.sleep(1)
        return bool(re.search(ok, logg(n)))
    fel = []
    try:
        for srv, n in (("server", "klient1"), ("server2", "klient2")):          # ett varv per spelare med egen server: aldrig tva spelfonster samtidigt
            start(srv, M.SRV, ["-server", "Worlds/SO_Slapp.ent", "-maxFPS", "60"])
            if not vanta(srv, r"\[SO\] SL start server", 180): print("servern startade inte\n", logg(srv)[-3000:]); return False
            time.sleep(10)
            try: start(n, M.SPEL, ["-client", "-window", "-screenwidth", "960", "-screenheight", "540", "-noSound", "-maxFPS", "30", "-forceupdate", "-username", "SO_" + n])
            except fonster.Upptaget as x: fel.append(f"{n} startades inte: {x}"); break
            if not vanta(n, "SL KLIENT redo|Client event Disconnected|RplCreationError", 480) or "KLIENT redo" not in logg(n): fel.append(n + " blev inte redo"); break
            if not vanta(srv, "SL SERVER ALLT KLART", 420): fel.append("faserna blev inte klara for " + n); break
            time.sleep(5); fel += [m + " avslutades" for m, p in procs.items() if p.poll() is not None]
            for m in (n, srv): procs[m].kill(); procs[m].wait(); del procs[m]
    finally:
        for p in list(procs.values())[::-1]:
            if p.poll() is None: p.kill(); p.wait()
    fel += doma(bas); fel += [] if sha() == h0 else ["paketet andrades"]
    print("NAT", "FEL " + "; ".join(fel)[:3000] if fel else "GODKANT", "sha256", h0, bas.name, flush=True); print("NAT GODKANT innehall " + innehall() if not fel else "", flush=True); return not fel

# Forklarade skillnader (2026-12-29), allt annat ar fortfarande fel:
# ruinen: spelets ruin av baracken saknar tva av husets materialplatser, spelet hoppar over bytet
# fontanerna: vattnets partiklar har ingen modell pa en server utan skarm, antalet delar ar lika
# stationen: en del som bara finns hos klienter, exakt samma 421 mot 420 i de godkanda proven av 1.0.9
# verkstaderna (2026-12-31): spelets dorrkarm Door_Village_E_A har inget material Doors_Village_E, karmen behaller sin egen farg
RUIN = re.compile(r"Can't remap '\S+(Barracks_01_Ruin\.xob' material from 'Barracks_01_EXT_(Roof|Details)'|DoorFrame_Village_E_A_EXT_B\.xob' material from 'Doors_Village_E' to '\S+/SO_Verk_Dorr_(Bla|Gron)\.emat')")
OFARLIG = re.compile(r"/ParticleEffectEntity/\S+\.ptc$|^/GenericEntity/ToolRack_01_Tool_02\.xob$")   # partiklar ritas inte av en server utan skarm; ett verktyg i spelets eget stall
FONTAN = {"SO_Torg_Lilla", "SO_Torg_Residensstaden_Sten", "SO_Torg_Stortorget"}           # torg med en fontan, delarna raknas inte upp: exakt en partikel
def kand(o, x, D):
    """Skillnaden godtas bara om klienterna ar lika, servrarna ar lika, dorrarna ar lika och antalet stammer exakt med de upprakade ofarliga delarna."""
    k1, k2, s, s2 = (re.findall(r"-?\d+\.?\d*", x[n]) for n in ("KLIENT1", "KLIENT2", "SERVER", "SERVER2"))
    if k1 != k2 or s != s2 or k1[2:4] != s[2:4]: return False
    if o in FONTAN: return int(k1[0]) - int(s[0]) == 1 and k1[1] == s[1]
    if not any(h == o for h, k in D):                            # delarna raknas inte upp for sma saker (gravljus): skillnaden maste vara exakt lagorna i objektets egen fil
        f = list((R / "mod/SkandinaviskaObjekt/Prefabs").rglob(o + ".et")); n = len(re.findall(r"^\s*ParticleEffectEntity\b", f[0].read_text(encoding="utf-8"), re.M)) if len(f) == 1 else 0
        return n > 0 and int(k1[0]) - int(s[0]) == n and k1[1] == s[1]
    d = {k: v.get("KLIENT1", 0) - v.get("SERVER", 0) for (h, k), v in D.items() if h == o and v.get("KLIENT1", 0) != v.get("SERVER", 0)}
    return bool(d) and all(OFARLIG.search(k) for k in d) and int(k1[0]) - int(s[0]) == sum(d.values())
def kvar(bas):
    """Delar som star kvar nar Game Master har tagit bort allt (fas 4): lossa barn utan Hierarchy. Jamfors med det som stod dar fore utsattningen."""
    ut, plats = [], [(float(v[2]), float(v[3]), v[0]) for v in re.findall(r'"([^"\n]+)"', ren(P / "SO_Slapp/Scripts/Game/SO_Slapp.c")) for v in [v.split()] if len(v) == 7 and v[1][0] == "{"]
    miljo = {v[0] for v in (x.split() for x in re.findall(r'"([^"\n]+)"', ren(P / "SO_Slapp/Scripts/Game/SO_Slapp.c"))) if len(v) == 4 and "/Miljo/" in v[1]}
    for srv, n in (("server", "klient1"), ("server2", "klient2")):
        if not (bas / srv).exists(): continue
        fore = set(re.findall(r"SL BAS SERVER (\S+ \S+ \S+)", wb.console_log(bas / srv)))
        for k in (srv, n):
            t = wb.console_log(bas / k); M = {}
            if "SL KVARKLAR" not in t: ut.append(f"{k}: raknade inte delar som blir kvar"); continue
            for x in re.findall(r"SL KVAR \S+ (\S+ \S+ \S+)", t):
                if x not in fore: a, c, d = x.split(); nara = min(plats, key=lambda q: (q[0] - float(a)) ** 2 + (q[1] - float(c)) ** 2)[2]; M.setdefault(nara, []).append(d)
            ut += [f"{k}: {o} lamnar kvar {len(d)}: {sorted(set(d))[:6]}" for o, d in sorted(M.items())]
        t, G = wb.console_log(bas / srv), {}; g0 = set(re.findall(r"SL GBAS SERVER (\S+ \S+ \S+)", t))
        if "SL GKVARKLAR" not in t: ut.append(f"{srv}: grundfilerna raknades inte"); continue
        for x in re.findall(r"SL GKVAR SERVER (\S+ \S+ \S+)", t):
            if x not in g0: a, c, d = x.split(); nara = min(plats, key=lambda q: (q[0] - float(a)) ** 2 + (q[1] - float(c)) ** 2)[2]; G.setdefault(nara, []).append(d)
        for o, d in sorted(G.items()): print("GRUNDFIL", srv, o, "lamnar kvar", len(d), sorted(set(d))[:6])
        ut += [f"{srv}: grundfilen {o} lamnar kvar {sorted(set(d))[:6]}" for o, d in sorted(G.items()) if o in miljo]      # husens mobler ar losa i spelets egna hus ocksa: bara upplysning
    print("KVAR", len(ut), *ut, sep="\n  "); return ut
def doma(bas):
    fel, B = kvar(bas), {}
    for n in SIDOR:
        if not (bas / n).exists(): continue
        t = las(bas, n); fel += [f"{n}: {x}" for x in ("RplCreationError", "Client event Disconnected", "Virtual Machine Exception", "NULL pointer") if x in t] + [f"{n}: {x[:160]}" for x in sorted(set(re.findall(r"SL (FEL .*)", t)))]
        v = sorted({x.split("  ", 1)[-1][:230] for x in t.splitlines() if "(E)" in x and re.search(r"SO_|Nordic|4011137F1A614505", x) and not RUIN.search(x)}); print("LOGG", n, len(v), v[:8]); fel += [f"{n}: {len(v)} loggfel"] if v else []
        for s, f, o, r in re.findall(r"SL BILD (\S+) (\d) (\S+) (saknas|delar.*)", t): B.setdefault((int(f), o), {})[s] = r
    sid = sorted({s for x in B.values() for s in x}); print("sidor", sid, "rader", len(B))
    if len(sid) != 4: return fel + ["inte fyra sidor i jamforelsen"]
    D = {}
    for n in SIDOR:
        if (bas / n).exists():
            for s, o, a, k in re.findall(r"SL DEL (\S+) (\S+) (\d+) (\S+)", las(bas, n)): D.setdefault((o, k), {})[s] = int(a)
    for (o, k), x in sorted(D.items()):
        if len({x.get(s, 0) for s in sid}) > 1: print("DELSKILLNAD", o, k, x)
    tal = lambda r: None if r == "saknas" else [float(x) for x in re.findall(r"-?\d+\.?\d*", r)]
    fel += [f"ofullstandig plats {k} {v}" for k, v in B.items() if any("OFULL" in y for y in v.values())]; B = {k: v for k, v in B.items() if not any("OFULL" in y for y in v.values())}
    for (f, o), x in sorted(B.items()):
        a = [tal(x.get(s, "saknas")) for s in sid]
        if f in (1, 2, 3, 4) and any(y is None for y in a): fel.append(f"fas {f} {o}: saknas hos {[s for s, y in zip(sid, a) if y is None]}"); continue
        if f == 6 and any(y is not None for y in a): fel.append(f"fas 6 {o} kvar hos {[s for s, y in zip(sid, a) if y is not None]}"); continue
        if f == 5 or None in a: continue
        if kand(o, x, D): print('FORKLARAD', f, o); continue
        for y in a[1:]:                                             # delar, (alla), dorrar, lage, mitt
            if any(abs(y[i] - a[0][i]) > .11 for i in (0, 2, 3, 4, 5, 6)): fel.append(f"fas {f} {o} olika: {x}"); break
    return fel

def innehall():
    """Summa av filernas innehall i paketet. Uppladdningen packar om projektet, sa data.pak far en ny summa fast innehallet ar detsamma."""
    import hashlib
    m, o = pak.entries(str(PACK / "data.pak"))
    return hashlib.sha256("\n".join(sorted(e[0].replace("\\", "/").lower() + " " + hashlib.sha256(pak.read(m, *e[1:4])).hexdigest() for e in o)).encode()).hexdigest()

def publicera():
    import run_provpack as RP
    d = re.findall(r"^NAT GODKANT (?:sha256|innehall) (\w+)", "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in L.glob("slot*.log")), re.M)
    if sha() not in d and innehall() not in d: print("paketet ar inte det provade"); return False
    import urllib.request, random                                  # syns versionen redan behovs inget nytt forsok
    h = urllib.request.urlopen(urllib.request.Request(f"https://reforger.armaplatform.com/workshop/4011137F1A614505?x={random.randint(1, 10**8)}", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
    if f'"version":"{VER}"' in h: print("versionen syns redan pa sidan"); return True
    if re.search(r"^\s*- \[|X GB", ren(R / f"publicering_{VER}/andringar.txt"), re.M): print("andringar.txt ar inte fardigskriven"); return False
    if not jamfor(): return False
    RP.UT, RP.PACK = UT, PACK; return RP.publicera(VER, str(R / f"publicering_{VER}/andringar.txt")) == 0

def rader(): return [r.lstrip("\ufeff").split("|")[0].strip() for r in Q.read_text(encoding="utf-8-sig", errors="replace").splitlines() if r.strip() and not r.startswith("#")]
if __name__ == "__main__":
    if sys.argv[1] in ("torr", "jamfor", "mot13"): raise SystemExit(not globals()[sys.argv[1]]())
    if sys.argv[1] == "doma": f = doma(P / "kor" / sys.argv[2]); print("NAT", "FEL " + "; ".join(f)[:3000] if f else "GODKANT", "sha256", sha(), sys.argv[2], "(omdomd)"); raise SystemExit
    steg = sys.argv[1].split(","); assert all(s in globals() for s in steg); t0 = time.time() - 2
    try:
        while True:
            r = rader(); go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace").split("|")[0].strip()
            if ME not in r: raise SystemExit("koraden ar borta")
            if r[0] == ME and go == ME and (WBQ / "go.txt").stat().st_mtime > t0 and not (WBQ / "wb.lock").exists(): break
            time.sleep(3)
        print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower(): raise SystemExit("spelet eller Workbench kor redan")
        with (__import__("contextlib").nullcontext() if steg == ["publicera"] else wb.WorkbenchLock(WBQ / "wb.lock", ME)):
            for s in steg:
                t = time.time()
                try: ok = globals()[s]()
                except Exception as ex: print("STEG FEL", s, repr(ex)); ok = False
                print(f"== {s}: {'OK' if ok else 'INTE GODKANT'} {time.time() - t:.0f} s", flush=True)
                if not ok and s in ("bild", "pack", "gmkopia"): break
    finally:
        Q.write_bytes(b"".join(x for x in Q.read_bytes().splitlines(keepends=True) if x.split(b"|")[0].strip() != ME.encode())); print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
