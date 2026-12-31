r"""Byter polishusens stillastående flagga (SO_Polis_Flagga_SE) mot den fristående flaggstången (SO_Flaggstang_Flagga). Könamn nordic-flagga, issue 10.

    python tools\flagga\flagga.py torr          bygger provaddonet i .tmp\flagga med husen som de blir, rör inte mod\
    python tools\flagga\flagga.py slot          väntar på turen: prov i Workbenchs spelläge, sedan server och två klienter mot .tmp\publik_packad
    python tools\flagga\flagga.py installera    skriver bytet i mod\ (bara de berörda blocken, resten av filerna lämnas som de är)
    python tools\flagga\flagga.py las           jämför server och klient i senaste provet
"""
import hashlib, os, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "tools" / m) for m in ("mpprov", "gm", "speltest")]
_a, sys.argv = sys.argv, sys.argv[:1]
import run_mpprov as M, fonster, gm_objekt, gor_e, speltest  # noqa: E401,E402
sys.argv = _a
wb, KIT, PY, WBQ, MOD, skriv = M.wb, M.KIT, M.PY, M.WBQ, M.MOD, M.skriv
SESSION = M.SESSION = "nordic-flagga"; TMP = ROOT / ".tmp/flagga"; SRC = TMP / "SO_FlaggProv"; PACKAD = ROOT / ".tmp/publik_packad"
GUID, VARLD = "5A07E57A11D1DD00", "5A07E57A11D1DD01"
GAMMAL = "{D6081809EC29847F}Prefabs/Structures/Services/Nordic/Inredning/SO_Polis_Flagga_SE.et"
STANG = "{78EF928BD2586A3B}Prefabs/Props/Nordic/Utemiljo/SO_Flaggstang_Flagga.et"
N = "Prefabs/Structures/Services/Nordic/"; HUSET, MOBLER, VILLA = N + "SO_Polishus_SE.et", N + "Furniture/SO_Polishus_SE_furniture_01.et", N + "SO_Polishus_SE_Villa.et"
FLAGGA = GAMMAL.split("}")[1]; E_ = lambda r: "PrefabsEditable/Auto/" + r[8:].rsplit("/", 1)[0] + "/E_" + r.rsplit("/", 1)[1]
# Husets egna koordinater. Duken är 3 m lång på 7,6 till 9,1 m höjd. Villans takfot ligger på 8 m, så stången står minst 3,5 m från taket åt alla håll.
LAGE = {MOBLER: ("5.9 0 9.6", 90), VILLA: ("-7.6 0 9.4", 90)}


def byt(rel, t):
    """Bara flaggans block byts. Samma ID och samma Hierarchy, så att rivningen fungerar som förut."""
    pos, yaw = LAGE[rel]
    ut, n = re.subn(r'(  GenericEntity : ")' + re.escape(GAMMAL) + r'(" \{\n(?:   (?!coords|angles).*\n)+)   coords .*\n   angles .*\n', lambda m: f"{m[1]}{STANG}{m[2]}   coords {pos}\n   angles 0 {yaw} 0\n", t)
    assert n == 1, (rel, n)
    return ut


def egen_flagga(t):
    """Objektet i Game Master: samma fil, GUID och namn, men ärver den fristående flaggstången."""
    rid = re.search(r'^ ID "(\w+)"', t, re.M)[1]
    return f'GenericEntity : "{STANG}" {{\n ID "{rid}"\n}}\n'


ren = lambda p: p.read_text(encoding="utf-8-sig").replace("\r", "")
gid = lambda s: hashlib.sha256(("SO_FLAGGPROV|" + s).encode()).hexdigest()[:16].upper()
gref = lambda rel: re.search(r'Name "([^"]+)"', ren(MOD / (rel + ".meta")))[1]


def titel(rel):
    return re.search(r'^    Name "([^"]*)"', ren(MOD / E_(rel)), re.M)[1]


def e_text(rel, kalla):
    """Game Master-filen räknad ur kalla (gor_e), med samma namn, bild, etiketter och mått som i mod\\."""
    gor_e.kalla(kalla); g = ren(MOD / E_(rel)); mm = {l.split("|")[1]: l.split("|") for l in (ROOT / "tools/gm/matt.txt").read_text(encoding="utf-8").splitlines() if l.startswith("M|")}
    v = mm[gref(rel)]; tema = re.search(r"m_aAuthoredLabels \{\n\s*(\d+) (\d+)", g)
    return gor_e.gor(gref(rel), titel(rel), tema[2], re.search(r'm_Image "([^"]+)"', g)[1], [float(x) for x in v[4].split()], [float(x) for x in v[5].split()], tema[1])


PLATS = [(860, 2620), (920, 2625), (980, 2650), (1040, 2675), (1090, 2690)]


def hus(ny):
    L = [("se_karta", "K", ny[HUSET], 0), ("villa_S97", "S", ny[E_(VILLA)], 97), ("se_S97", "S", ny[E_(HUSET)], 97), ("villa_R180", "R", ny[E_(VILLA)], 180), ("objekt_S30", "S", ny[E_(FLAGGA)], 30)]
    kam = {"se": ("-6 2 27", "3 5 9"), "villa": ("6 2 27", "-6 6 8"), "objekt": ("6 2 14", "0 6 0")}
    return [f"{n} {l} {r} {x} {z} {v} " + " ".join(kam[n.split("_")[0]]) for (n, l, r, v), (x, z) in zip(L, PLATS)]


def bygg():
    """Provaddonet: kopior av husen med nya GUID, räknade ur mod\\ som den är just nu plus bytet."""
    shutil.rmtree(SRC, ignore_errors=True); ny, text = {}, {}
    for rel in (MOBLER, HUSET, VILLA, FLAGGA):
        t = ren(MOD / rel); text[rel] = byt(rel, t) if rel in LAGE else egen_flagga(t) if rel == FLAGGA else t
    sp = TMP / "spegel"; shutil.rmtree(sp, ignore_errors=True)                       # gor_e läser här: husen som de blir, resten ur mod\
    for rel, t in text.items():
        skriv(sp / rel, t)
    urdata = gor_e.G.data
    gor_e.G.data = lambda r: (sp / r).read_bytes() if (sp / r).exists() else ((MOD / r).read_bytes() if (MOD / r).exists() else urdata(r))
    gor_e.G.data.cache_clear = lambda: None
    for rel in (HUSET, VILLA, FLAGGA):
        text[E_(rel)] = e_text(rel, sp)
    byten = {}
    for rel in text:
        byten[gref(rel)] = ny[rel] = f"{{{gid(rel)}}}" + rel.replace("/SO_", "/FP_").replace("/E_SO_", "/E_FP_")
    for rel, t in text.items():
        for a, b in byten.items():
            t = t.replace(a, b)
        nr = ny[rel][18:]; skriv(SRC / nr, t); skriv(SRC / (nr + ".meta"), ren(MOD / (rel + ".meta")).replace(gref(rel), ny[rel]))
        assert t.count("{") == t.count("}"), rel
    H = hus(ny); G = []
    for h in speltest.las()[0]:
        k = {"SO_Polishus_SE.et": "se", "SO_Polishus_SE_Villa.et": "villa"}.get(h["prefab"])
        G += [f"{k} " + r.split(" ", 1)[1] for r in h["rader"] if k and r[0] == "W"]
    # fram till entréerna utifrån, tvärs framför huset (bakom stången) och runt stången
    G += ["se fram_entre 0 1.36 24 0 1.36 7.6", "se langs_huset 5.9 1.2 8.3 1 1.2 8.3", "villa fram_entre -0.5 1.2 24 -0.5 1.2 4.6", "villa bakom_stangen -7.6 1.2 8.3 1.5 1.2 8.3", "villa vanster_sida -9.2 1.2 14 -9.2 1.2 -3"]
    c = (HERE / "SO_FlaggProv.c").read_text(encoding="utf-8").replace("@HUS@", ", ".join(f'"{x}"' for x in H)).replace("@GANG@", ", ".join(f'"{x}"' for x in G)).replace("@GUBBPLATS@", "980 0 2690")
    skriv(SRC / "Scripts/Game/SO_FlaggProv.c", c)
    skriv(SRC / "addon.gproj", f'GameProject {{\n ID "SO_FlaggProv"\n GUID "{GUID}"\n TITLE "Flaggprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', ren(MOD / "Worlds/SO_Test_GM.ent"))[1]
    skriv(SRC / "Worlds/SO_Flagg.ent", f'SubScene {{\n Parent "{gm}"\n}}\n'); skriv(SRC / "Worlds/SO_Flagg.ent.meta", f'MetaFileClass {{\n Name "{{{VARLD}}}Worlds/SO_Flagg.ent"\n Configurations {{\n{k} }}\n}}\n')
    v = H[0].split(); skriv(SRC / "Worlds/SO_Flagg_Layers/default.layer", f'SCR_DestructibleBuildingEntity SO_K_se : "{v[2]}" {{\n coords {v[3]} 0 {v[4]}\n angles 0 {v[5]} 0\n}}\n')
    P = ["6000 ut", "4000 vrid", "3000 logg ut"]
    for i, (a, b) in enumerate((("-6 3 27", "3 5 9"), ("7 3 27", "-5 6 8"))):
        P += [f"3000 kam {i} {a} {b}", f"1500 bild fram{i}_a", f"1500 bild fram{i}_b"]
    for gr in (0, 90, 180, 270):                                                      # vrider sig duken med vinden, och når den huset?
        P += [f"7000 vind {gr} 12", f"700 logg vind{gr}_a", f"700 logg vind{gr}_b"]
        for i, (a, b) in enumerate((("3 26 16", "4 7 8"), ("-4 28 16", "-6 8 7"))):
            P += [f"1500 kam {i} {a} {b}", f"1200 bild vind{gr}_{i}"]
    P += ["5000 oppna", "300 gang", "1500 kam 4 6 2 14 0 6 0", "1200 bild objekt", "300 kvar fore", "3000 radera 2", "300 kvar raderat", "500 riv 0", "500 riv 1", "48000 riv 3", "300 kvar rivet"]
    P += ["3000 kam 0 -6 3 27 3 5 9", "1200 bild ruin0", "3000 kam 1 7 3 27 -5 6 8", "1200 bild ruin1"]
    skriv(TMP / "plan.txt", "\n".join(P) + "\n"); print("provaddon", SRC, len(H), "hus", len(G), "gångar", len(P), "steg,", round(sum(int(p.split()[0]) for p in P) / 1000), "s"); return ny


def grip(pid, titelstart, ut):
    import capture
    al = wb.windows(pid); hw = [h for h, t in al if t.startswith(titelstart)] or [h for h, _ in al]
    if hw:
        ut.parent.mkdir(parents=True, exist_ok=True); capture.grab(hw[0], ut)


def workbench():
    with fonster.ensam():
        r = subprocess.run([PY, str(KIT / "wb.py"), "run", "--plugin", "SO_SpeltestPlugin", "--source", str(ROOT / "tools/speltest/SO_SpeltestPlugin.c"), "--project", str(SRC), "--world", f"{{{VARLD}}}Worlds/SO_Flagg.ent", "--addons-dir", str(PACKAD),
                        "--input", str(TMP / "plan.txt"), "--work", str(TMP / "wb"), "--tag", "[SO]", "--session", SESSION, "--timeout", "400", "--stay-open"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    m = re.search(r"^pid (\d+)", r.stdout, re.M); print(r.stdout[-1500:], r.stderr[-800:], flush=True)
    if r.returncode or not m:
        return False
    pid, sett, t0, klar = int(m[1]), 0, time.time(), False
    try:
        while not klar and time.time() - t0 < 420 and wb.pid_alive(pid):
            rader = wb.console_log(TMP / "wb/profile").splitlines()
            for l in rader[sett:]:
                if s := re.search(r"\[SO\] FL shot (\S+?)'?$", l):
                    grip(pid, "World Editor", TMP / f"shots/{s[1]}.png")
                klar = klar or "[SO] FL klar" in l
            sett = len(rader); time.sleep(.2)
        skriv(TMP / "wb.log", wb.console_log(TMP / "wb/profile"))
    finally:
        if wb.pid_alive(pid):                                                         # bara den Workbench som provet startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            for _ in range(60):
                if not wb.pid_alive(pid):
                    break
                time.sleep(1)
    print("\n".join(l[-330:] for l in (TMP / "wb.log").read_text(encoding="utf-8").splitlines() if re.search(r"\[SO\] FL (?!shot)|SCRIPT +\(E\)|Hierarchy cannot|FP_", l)), flush=True)
    return klar


def natverk():
    ut = TMP / "packad/SO_FlaggProv"; shutil.rmtree(ut, ignore_errors=True); ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(SRC), str(ut), "--session", SESSION, "--addons-dir", str(PACKAD)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-900:], flush=True)
    if r.returncode:
        return False
    bas = TMP / "kor" / time.strftime("%m%d_%H%M%S"); procs, prof = [], {}; gem = ["-addonsDir", f"{TMP / 'packad'},{PACKAD}", "-addons", GUID, "-soFlaggMp"]

    def start(n, exe, extra):
        prof[n] = bas / n; prof[n].mkdir(parents=True)
        p = fonster.starta([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); print(time.strftime("%H:%M:%S"), n, "pid", p.pid, flush=True); return p

    def vanta(p, n, ok, tid):
        t0, sett = time.time(), 0
        while time.time() - t0 < tid and p.poll() is None:
            rader = wb.console_log(prof[n]).splitlines()
            for l in rader[sett:]:
                if s := re.search(r"\[SO\] FL shot (\S+?)'?$", l):
                    grip(p.pid, "Arma", TMP / f"shots/{s[1]}.png")
            sett = len(rader)
            if re.search(ok, "\n".join(rader)):
                return True
            time.sleep(.3)
        return False
    try:
        s = start("server", M.SRV, ["-server", "Worlds/SO_Flagg.ent", "-maxFPS", "60"])
        if not vanta(s, "server", r"FL SERVER satt objekt", 150):
            print("servern startade inte\n" + "\n".join(wb.console_log(prof["server"]).splitlines()[-25:])[:3000]); return False
        for n in ("klient1", "klient2"):                                              # klient 2 ansluter efteråt och river husen
            c = start(n, M.SPEL, ["-client", "-window", "-noSound", "-username", "SO_" + n, *(["-soRiv"] if n == "klient2" else [])])
            print(n, "klar", vanta(c, n, r"FL KLIENT klar|Client event Disconnected|RplCreationError", 260), time.strftime("%H:%M:%S"), flush=True)
            if c.poll() is None:
                c.kill(); c.wait()
            time.sleep(4)
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill(); p.wait()
    skriv(TMP / "senaste.txt", str(bas)); return las()


def gmbilder():
    """Nya bilder till Game Master-fliken, på flikens privata kopia (.tmp\\gmmeny) med husen som de blir. mod\\ rörs inte."""
    if not (TMP / "mod_hel.txt").exists():      # kopian byggs ur mod\: inte medan någon annans import är halvfärdig
        print("GM-BILDER HOPPAS ÖVER: mod\\ är inte klar", flush=True); return
    gm = [PY, str(ROOT / "tools/gm/run_gm.py"), "nu"]; kop = ROOT / ".tmp/gmmeny/mod/SkandinaviskaObjekt"
    miljo = {**os.environ, "GM_BARA": "SO_Polishus_SE,SO_Polishus_SE_Villa"}
    for steg in ("kopia", "bilder,import"):
        r = subprocess.run(gm + [steg], cwd=ROOT, env=miljo, capture_output=True, text=True, encoding="utf-8", errors="replace"); print(r.stdout[-1500:], r.stderr[-500:], flush=True)
        if steg == "kopia":
            for f in (TMP / "spegel").rglob("*.et"):
                shutil.copyfile(f, kop / f.relative_to(TMP / "spegel"))


def las():
    """Samma steg hos klient och server: stångens läge och riktning och dukens fäste ska vara lika. Dukens ben får skilja, de rör sig."""
    bas = Path((TMP / "senaste.txt").read_text(encoding="utf-8")); fel = n = 0; T = {}
    for k in ("server", "klient1", "klient2"):
        for l in wb.console_log(bas / k).splitlines():
            if m := re.search(r"\[SO\] FL (SERVER|KLIENT\d+) (steg\d+) (\S+) stang (.*?) duk (.*?) ben (.*?) rpl", l):
                T.setdefault((m[2], m[3]), {}).setdefault("S" if m[1] == "SERVER" else m[1], []).append(([float(x) for x in (m[4].replace(" x ", " ") + " " + m[5]).split()], m[6]))
            elif re.search(r"\[SO\] FL (SERVER|KLIENT).*(saknas|stang false|duk false|kvar|gav|vred|satt)|RplCreationError|SCRIPT +\(E\)|Disconnected", l):
                print(k, l[-230:])
    for (st, h), r in sorted(T.items()):
        for k in [x for x in r if x != "S"]:
            for i, (a, ben) in enumerate(r[k]):
                n += 1; s = r.get("S", []); d = min((max(abs(p - q) for p, q in zip(a, b)) for b, _ in s), default=9); fel += d > .05
                print(f"{'OK ' if d <= .05 else 'FEL'} {k} {st} {h}: skillnad {d:.2f}, klient {a[:3]}, duk {ben}")
    print("jämförelser", n, "fel", fel); return n > 0 and not fel


def slot():
    while not M.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter"); return 3
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            bygg(); a = workbench(); print("WORKBENCH", a, flush=True)
            if a:
                print("NÄTVERK", natverk(), flush=True); gmbilder()
        return 0 if a else 1
    finally:
        q = WBQ / "queue.txt"; q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode())); print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


def installera():
    fore = TMP / "fore"; filer = [MOBLER, VILLA, FLAGGA, E_(VILLA), E_(HUSET), E_(FLAGGA)]
    for rel in filer:
        if not (fore / rel).exists():
            (fore / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(MOD / rel, fore / rel)

    def lagg(rel, f):
        raw = (MOD / rel).read_bytes(); bom, cr = raw.startswith(b"\xef\xbb\xbf"), b"\r\n" in raw; t = f(ren(MOD / rel))
        ny = (b"\xef\xbb\xbf" if bom else b"") + (t.replace("\n", "\r\n") if cr else t).encode("utf-8")
        if ny != raw:
            (MOD / rel).write_bytes(ny); print("ändrad", rel)
    for rel in (MOBLER, VILLA):
        lagg(rel, lambda t, rel=rel: byt(rel, t) if GAMMAL in t else t)
    lagg(FLAGGA, egen_flagga)
    for rel in (HUSET, VILLA, FLAGGA):
        lagg(E_(rel), lambda _, rel=rel: e_text(rel, MOD))


def bilder_in():
    """Husens nya menybilder ur flikens kopia; objektets är flaggstångens egen. .meta rörs inte."""
    B = "UI/Textures/EditorPreviews/SkandinaviskaObjekt/"; kop = ROOT / ".tmp/gmmeny/mod/SkandinaviskaObjekt"
    for mal, kalla in (("SO_Polishus_SE", kop / B / "SO_Polishus_SE"), ("SO_Polishus_SE_Villa", kop / B / "SO_Polishus_SE_Villa"), ("SO_Polis_Flagga_SE", MOD / B / "SO_Flaggstang_Flagga")):
        for a in (".tif", ".edds"):
            rel = B + mal + a; spar = TMP / "fore" / rel
            if not spar.exists():
                spar.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(MOD / rel, spar)
            shutil.copyfile(str(kalla) + a, MOD / rel); print("bild", rel)


def inlagg():
    """Väntar på sin tur, tar låset och lägger in filerna i mod\\ (ingen Workbench)."""
    while not M.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            installera(); bilder_in()
    finally:
        q = WBQ / "queue.txt"; q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode())); print("KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    k = sys.argv[1]
    raise SystemExit(slot() if k == "slot" else {"torr": bygg, "las": las, "installera": installera, "inlagg": inlagg}[k]() and 0)
