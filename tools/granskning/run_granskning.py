r"""Granskningskartan i Workbench-kön (könamn nordic-granskning). Allt under ETT lås.

    python tools\granskning\run_granskning.py kolla,bilder,packa,prov
kolla   öppnar kartan i Workbench, jämför varje objekt med platser.json (finns, plats, höjd), läser loggen efter fel om våra filer
bilder  bilder av gatorna, murarna, borden och stranden -> .tmp\granskning\shots
murar   bara murarna, staketet och fotona rakt framifrån
packa   packar kartmodden -> .tmp\granskning\packad\SwedishObjectsGranskning (och provaddonet bredvid, i en egen mapp)
prov    dedikerad server + klient 1 (stannar kvar) + klient 2 som ansluter efteråt, bara 127.0.0.1-klienter på samma dator
las     läser det senaste provet igen (utan kö)
Moddberoendet är alltid den släppta 1.0.11 i .tmp\granskning\ws\addons, aldrig mappen mod\."""
import collections, json, math, os, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import granskning as K  # noqa: E402
import capture, wb  # noqa: E401,E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION, WBQ, PY, KIT, ROOT, U = "nordic-granskning", Path("Q:/Claude/wb"), sys.executable, K.HARNESS, K.ROOT, K.U
TMP = Path(os.environ.get("GRANSK_TMP", "Q:/Claude/skandinaviska objekt/.tmp/granskning"))
MODS, PACK, PROVPACK = TMP / "ws/addons", TMP / "packad", TMP / "provpackad"
VARLD, MISSION = f"{{{K.WGUID}}}Worlds/{K.NAMN}.ent", f"{{{K.MGUID}}}Missions/{K.NAMN}.conf"
STEAM = Path("Q:/Program Files (x86)/Steam/steamapps/common")
SPEL, SRV = STEAM / "Arma Reforger/ArmaReforgerSteamDiag.exe", STEAM / "Arma Reforger Server/ArmaReforgerServerDiag.exe"
PGUID = "3B7D91E05C2A4F86"
DEP = ["--dep", "4011137F1A614505", "--addons-dir", MODS]
P = lambda: json.loads((ROOT / ".tmp/granskning/platser.json").read_text(encoding="utf-8"))  # noqa: E731
VARA = re.compile(r"SOG_|SO_|Nordic|Granskning|SkandinaviskaObjekt")
FEL = []


def run(a):
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(x) for x in a[1:5]), flush=True)
    r = subprocess.run([str(x) for x in a], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-2500:], r.stderr[-1200:], "exit", r.returncode, flush=True)
    return r


def loggfel(text):
    return sorted({re.sub(r"^\S+\s+", "", l)[:240] for l in text.splitlines() if "(E)" in l and VARA.search(l)})


def kolla():
    run([PY, KIT / "wb.py", "run", "--plugin", "WBB_InspectWorldPlugin", "--source", KIT.parent / "templates/plugins/WBB_InspectWorldPlugin.c", "--project", K.ADDON, "--world", VARLD, *DEP,
         "--work", TMP / "inspect", "--session", SESSION, "--timeout", "600", "--", "-wbbTopOnly", "1"])
    f = TMP / "inspect/profile/profile/inspect.txt"
    if not f.exists():
        return False
    E, fel = {}, []
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        v = ln.split("|")
        if v[0] == "e" and v[3].startswith("SOG_"):
            E[v[3]] = v
    d = P()
    for t in d["ting"]:
        v = E.pop(t["ent"], None)
        if not v:
            fel.append(f"SAKNAS {t['ent']} {t['namn']}")
            continue
        x, y, z, mk = (float(v[i]) for i in (6, 7, 8, 9))
        vill = mk + t["wy"] if t["rel"] else t["wy"]
        if t["res"].split("}")[1] not in v[4]:
            fel.append(f"FEL PREFAB {t['ent']} {v[4]}")
        if math.hypot(x - t["x"], z - t["z"]) > .05 or min(abs(y - vill), abs(y - t["wy"])) > .06:
            fel.append(f"PLATS {t['ent']} {x:.2f} {y:.2f} {z:.2f}, väntat {t['x']:.2f} {vill:.2f} {t['z']:.2f}")
    sp = [e for e in E if e.startswith("SOG_Spawn_")]
    ovr = [e for e in E if e not in sp]
    logg = loggfel(wb.console_log(TMP / "inspect/profile"))
    text = f"{len(d['ting'])} entiteter väntade, fel {len(fel)}, startplatser {len(sp)} av {len(d['spawn']) + 1}, okända {ovr[:5]}\n" + "\n".join(fel[:60]) + f"\nLOGGFEL om våra filer: {len(logg)}\n" + "\n".join(logg[:60])
    (TMP / "kolla.txt").write_text(text, encoding="utf-8")
    print(text, flush=True)
    return not fel and len(sp) == len(d["spawn"]) + 1


def vyer(bara_murar=False):
    S, d = [], P()

    def vy(namn, s, q, upp, s2, q2, upp2):
        (x, z), (a, c) = U.varld(s, q), U.varld(s2, q2)
        y = U.mark(x, z) + upp
        v = (a - x, U.mark(a, c) + upp2 - y, c - z)
        n = math.hypot(*v)
        S.append(f"{namn}|{x:.2f} {y:.2f} {z:.2f}|" + " ".join(f"{i / n:.3f}" for i in v))
    vy("omslag", -243, 40, 14, -150, 40, 2)
    for i, (a, x, z, _) in enumerate(d["spawn"][:-1], 1):
        s, q = U.till_sq([(x, z)])[0]
        vy(f"start{i:02d}", s, q, 1.8, s + 30, q, 1.8)
    for s in range(-225, 390, 60):
        vy(f"norr{s + 1000}", s, 40, 5, s + 28, 60, 2)
        vy(f"soder{s + 1000}", s, 40, 5, s + 28, 20, 2)
    for i, q in enumerate((3, 32, 58)):
        vy(f"ute{i}", 388, q, 4, 430, q + 6, 0)
    if bara_murar:
        S.clear()
        S.append("efter_forskola|1661.03 40.70 2845.63|-0.267 -0.053 0.962")      # samma läge som ägarens skärmbild
    remsa = {}
    for t in d["ting"]:                                       # murarna rakt framifrån, två fält per bild
        if t["res"] == U.VAGG or "SilageWall" in t["res"]:
            remsa.setdefault(tuple(t["ruta"]), []).append(t)
    for i, (r, m) in enumerate(remsa.items()):
        for k in range(0, len(m), 2):
            mitt = r[0] + min(3.0 * k + 3.0, (r[2] - r[0]) - 1.5 if len(m) > 1 else (r[2] - r[0]) / 2)
            vy(f"mur{[a for a, *_ in K.AVD].index(m[0]['avd']) + 1}_{i:02d}_{k // 2}", mitt, r[1] - 5.6, 1.7, mitt, r[1], 1.4)
    st = next(t for t in d["ting"] if t["namn"] == "SO_Fsk_Grind")["ruta"]
    vy("staket", (st[0] + st[2]) / 2 - 1, st[1] - 5.0, 1.9, (st[0] + st[2]) / 2, st[1] + 1, .6)
    fo = next(t for t in d["ting"] if t["namn"].startswith("SO_Foto_"))["ruta"]
    vy("foton", (fo[0] + fo[2]) / 2 + 1, fo[1] - 2.0, 1.7, (fo[0] + fo[2]) / 2 + 1, fo[1] + .5, .9)
    if bara_murar:
        (TMP / "shots.txt").write_text("\n".join(S) + "\n", encoding="utf-8")
        print(len(S), "bilder planerade", flush=True)
        return
    for (a, s0, s1) in [(a, min(t["ruta"][0] for t in d["ting"] if t["avd"] == a), max(t["ruta"][2] for t in d["ting"] if t["avd"] == a)) for a, _, typ in K.AVD if typ == "sma"]:
        for i in range(0, 10, 3):
            vy(f"sma_{[x for x, *_ in K.AVD].index(a) + 1}_{i}", (s0 + s1) / 2, 1 + 7.8 * i - 6, 6.5, (s0 + s1) / 2, 1 + 7.8 * i + 9, 0)
    for t in d["ting"]:
        if t["avd"].startswith("Sjö"):
            w = math.radians(t["yaw"] + 35)
            x, z = t["x"] - 16 * math.sin(w), t["z"] - 16 * math.cos(w)
            y = max(U.mark(x, z), 0) + 5
            v = (t["x"] - x, 1.5 - y, t["z"] - z)
            n = math.hypot(*v)
            S.append(f"strand{t['nr']}|{x:.2f} {y:.2f} {z:.2f}|" + " ".join(f"{i / n:.3f}" for i in v))
    (TMP / "shots.txt").write_text("\n".join(S) + "\n", encoding="utf-8")
    print(len(S), "bilder planerade", flush=True)


def murar():
    return bilder(True)


def strand():
    """Bara sjöbodarna och båthusen: landsidan, och vattensidan (+Z) där porten ska synas."""
    S = []
    for t in P()["ting"]:
        if t["avd"].startswith("Sjö") and "Eka" not in t["namn"]:
            for sida, plus in (("vatten", 0), ("land", 180)):
                w = math.radians(t["yaw"] + plus + 25)
                x, z = t["x"] + 17 * math.sin(w), t["z"] + 17 * math.cos(w)
                y = max(U.mark(x, z), 0) + 4
                v = (t["x"] - x, 2 - y, t["z"] - z)
                n = math.hypot(*v)
                S.append(f"{sida}{t['nr']}|{x:.2f} {y:.2f} {z:.2f}|" + " ".join(f"{i / n:.3f}" for i in v))
    return bilder(rader=S)


def bilder(bara_murar=False, rader=None):
    if rader:
        (TMP / "shots.txt").write_text("\n".join(rader) + "\n", encoding="utf-8")
    else:
        vyer(bara_murar)
    shutil.rmtree(TMP / "shots", ignore_errors=True)
    return not run([PY, KIT / "capture.py", "--project", K.ADDON, "--world", VARLD, *DEP, "--shots", TMP / "shots.txt", "--out-dir", TMP / "shots", "--work", TMP / "cap", "--settle", "20", "--settle-next", "2",
                    "--session", SESSION, "--timeout", "900"]).returncode


HUS = [2, 5, 7, 19, 22, 23, 25, 28, 26, 27, 30, 31, 36, 38]    # här öppnas dörrar; i alla andra hus jämförs bara öppningshållet


def provaddon():
    d, src = P(), TMP / "prov_src/SO_GranskProv"
    shutil.rmtree(src, ignore_errors=True)
    hus = {t["nr"]: t for t in d["ting"][::-1] if t["nr"] and t["hus"]}
    rader = []
    for nr in HUS + [n for n in sorted(hus) if n not in HUS]:
        t = hus[nr]
        x, z = next((x, z) for a, x, z, _ in d["spawn"] if a == t["avd"] or (a.startswith("Sjö") and t["avd"].startswith("Sjö")))
        rader.append(f'"SOG_{nr:03d} K - {x:.1f} {U.mark(x, z):.2f} {z - 24:.1f} 0"')
    k = (ROOT / "tools/dorrar/SO_DorrMp.c").read_text(encoding="utf-8")
    for a, b in (("@HUS@", ", ".join(rader)), ("MAX = 8", "MAX = 3"), ('"ABAABBA"', '"ABB"'), ('"SO_K_" + v[0]', "v[0]"), ("if (s_bStart || !System.IsCLIParam(\"soDorrMp\"))", "if (s_bStart || !System.IsCLIParam(\"soDorrMp\") || (Replication.IsServer() && !FileIO.FileExists(\"$profile:bytt.txt\")))"),
                 ("if (f != 10)", "if (f != -1)"), ("s_iHus > HUS.Count()", f"s_iHus > {len(HUS)}"),
                 ("s_iHus == HUS.Count()", f"s_iHus == {len(HUS)}"), ("\tstatic void Starta()", f"\tstatic bool Klar()\n\t{{\n\t\treturn s_iHus > {len(HUS)};\n\t}}\n\n\tstatic void Starta()")):
        assert k.count(a) == 1, (a, k.count(a))
        k = k.replace(a, b)
    U.skriv(src / "Scripts/Game/SO_DorrMp.c", k)
    g = (HERE / "SO_GranskProv.c").read_text(encoding="utf-8").replace("@MISSION@", MISSION).replace("@RIKT@", f"{U.US[0]:.3f} 0 {U.US[1]:.3f}")
    U.skriv(src / "Scripts/Game/SO_GranskProv.c", g.replace("@PLATSER@", ", ".join(f'"{x:.1f} {U.mark(x, z) + .1:.2f} {z:.1f}"' for _, x, z, _ in d["spawn"])))
    U.skriv(src / "addon.gproj", f'GameProject {{\n ID "SO_GranskProv"\n GUID "{PGUID}"\n TITLE "Prov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n  "{K.AGUID}"\n }}\n}}\n')
    return src


def packa():
    ut = PACK / K.ADDON.name
    for m in (ut, PROVPACK):
        shutil.rmtree(m, ignore_errors=True)
    PACK.mkdir(parents=True, exist_ok=True)
    PROVPACK.mkdir(parents=True, exist_ok=True)
    if run([PY, KIT / "wb.py", "pack", K.ADDON, ut, "--session", SESSION, "--work", TMP / "packwork", "--addons-dir", MODS]).returncode:
        return False
    print("storlek", sum(f.stat().st_size for f in ut.rglob("*") if f.is_file()) // 1024, "kB", [f.name for f in ut.rglob("*")])
    src = provaddon()
    return not run([PY, KIT / "wb.py", "pack", src, PROVPACK / src.name, "--session", SESSION, "--work", TMP / "packwork2", "--addons-dir", f"{MODS},{PACK}"]).returncode


def fonster(pid, fil):
    try:
        w = [h for h, t in wb.windows(pid) if t]
        return bool(w) and capture.grab(w[0], fil)[0]
    except Exception as ex:                                   # bilden är en bonus
        print("bild misslyckades", repr(ex))


def provciv():
    """Kort: US ansluter, sedan en civil till plats 12 medan den första är kvar. Ingen klient stängs före, annars får nästa
    klient (samma konto) den stängda klientens figur tillbaka."""
    return prov((("klient1", "US", "US", "60"), ("klient3", "CIV", "12", "60")))


def provgm():
    """En klient går in, servern gör den till admin, Game Master öppnas och fliken "Swedish Objects" räknas. Packar bara om provaddonet."""
    src = provaddon()
    shutil.rmtree(PROVPACK, ignore_errors=True)
    PROVPACK.mkdir(parents=True)
    if run([PY, KIT / "wb.py", "pack", src, PROVPACK / src.name, "--session", SESSION, "--work", TMP / "packwork2", "--addons-dir", f"{MODS},{PACK}"]).returncode:
        return False
    ok = prov((("klient1", "US", "US", "60"),), ["-soGm"])
    t = wb.console_log(Path((TMP / "senaste.txt").read_text(encoding="utf-8")) / "klient1")
    n = re.search(r"gm objekt i fliken (-?\d+)", t)
    ok &= bool(n) and int(n[1]) > 300 and "gm oppen true" in t
    print("GAME MASTER", "GODKÄNT" if ok else "INTE GODKÄNT", "objekt i fliken", n and n[1], flush=True)
    return ok


def prov(kort=None, extra=()):
    bas = TMP / "kor" / time.strftime("%m%d_%H%M%S")
    procs, prof, tider = [], {}, {}
    gem = ["-addonsDir", f"{MODS},{PACK},{PROVPACK}", "-addons", PGUID, "-soDorrMp", *extra]

    def start(n, exe, arg):
        prof[n] = bas / n
        prof[n].mkdir(parents=True)
        p = subprocess.Popen([str(exe), *arg, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        procs.append(p)
        print(time.strftime("%H:%M:%S"), n, "pid", p.pid, flush=True)
        return p

    def vanta(p, n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and p.poll() is None and not re.search(ok, wb.console_log(prof[n])):
            time.sleep(1)
        return bool(re.search(ok, wb.console_log(prof[n])))
    TMP.joinpath("senaste.txt").write_text(str(bas), encoding="utf-8")
    try:
        s = start("server", SRV, ["-server", f"Worlds/{K.NAMN}.ent", "-maxFPS", "60"])
        if not vanta(s, "server", r"GP SERVER header", 240):
            print("servern kom inte igång med uppdraget\n" + "\n".join(l[-200:] for l in wb.console_log(prof["server"]).splitlines()[-25:]))
            return False
        time.sleep(6)
        for n, frakt, plats, tak in kort or (("klient1", "US", "US", "120"), ("klient3", "CIV", "12", "30"), ("klient2", "US", "US", "30")):   # 2 och 3 ansluter sent
            t0 = time.time()
            c = start(n, SPEL, ["-client", "-window", "-noSound", "-username", "SO_" + n, "-screenwidth", "1280", "-screenheight", "720", "-maxFPS", tak, "-forceupdate", "-soFrakt", frakt, "-soPlats", plats, *(["-soBaraIn"] if kort or n == "klient3" else [])])
            slut = r"Client event Disconnected|SCRIPT +\(E\)"
            if vanta(c, n, r"GP KLIENT meny visar|" + slut, 240):
                fonster(c.pid, bas / f"{n}_meny.png")
            inne = vanta(c, n, r"GP KLIENT fick figur|" + slut, 240)
            tider[n] = round(time.time() - t0)
            print(n, "inne", inne, tider[n], "s från start av spelet", flush=True)
            time.sleep(5)
            fonster(c.pid, bas / f"{n}_inne.png")
            print(n, "klar", vanta(c, n, r"GP KLIENT klar|" + slut, 600), time.strftime("%H:%M:%S"), flush=True)
            fonster(c.pid, bas / f"{n}_slut.png")
            if n == "klient2" and c.poll() is None:             # klient 1 stannar kvar hela provet
                c.kill()
                c.wait()
        kvar = [n for n, p in zip(prof, procs) if p.poll() is None]
        print("lever fortfarande:", kvar)
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill()
                p.wait()
    (bas / "tider.json").write_text(json.dumps(tider), encoding="utf-8")
    return las(len(kort) if kort else False)


def las(kort=False):
    bas = Path((TMP / "senaste.txt").read_text(encoding="utf-8"))
    L = {n: wb.console_log(bas / n) for n in ("server", "klient1", "klient2", "klient3") if (bas / n).exists()}
    ok, T, A = len(L) == (kort + 1 if kort else 4), collections.defaultdict(dict), collections.defaultdict(dict)
    ALLVAR = re.compile(r"RplCreationError|Number of items mismatch|Client event Disconnected|SCRIPT +\(E\)|DM KLIENT fel|GP KLIENT fel|JIP error|kicked", re.I)
    if "server" in L:                                         # spelets förrådsstation kan starta just när provet river den första världen; en vanlig server byter aldrig
        fore, byt, resten = L["server"].partition("GP SERVER byter uppdrag")
        mellan, hdr, efter = resten.partition("GP SERVER header")
        rensat = [l for l in mellan.splitlines() if "'SCR_BaseResupplySupportStationComponent' needs a entity catalog manager!" not in l]
        print("bortsett från rader vid världsbytet:", len(mellan.splitlines()) - len(rensat))
        L["server"] = fore + byt + "\n".join(rensat) + hdr + efter
        # spelets eget fel när en spelare blir admin och Game Master i samma anrop (UpdateLimited ger en roll inne i OnPlayerRoleChange)
        L["server"], antal = re.subn(r"SCRIPT +\(E\): Virtual Machine Exception(?=\s+Reason: ScriptInvoker: Recursive call of Invoke!.{0,400}?OnPlayerRoleChange\s+\S+SCR_EditorManagerEntity\.c:\d+ Function UpdateLimited)", "vanilla", L["server"], flags=re.S)
        print("bortsett från spelets rollfel:", antal)
    for n, t in L.items():
        for l in t.splitlines():
            if "[SO] GP" in l:
                print(n, l[l.index("[SO]"):][:200])
        illa, eget = sorted({l[-220:] for l in t.splitlines() if ALLVAR.search(l)}), loggfel(t)
        print(f"{n}: allvarliga {len(illa)}, loggfel om våra filer {len(eget)}", *illa[:15], *eget[:15], sep="\n   ")
        ok &= not illa
        if n != "server":
            m = re.search(r"GP KLIENT fick figur .* fraktion (\S+), (\S+) m fran startplatsen", t)
            inne = bool(m) and m[1] == ("CIV" if n == "klient3" else "US") and float(m[2]) < 12
            print(f"{n}: {'kom in rätt' if inne else 'KOM INTE IN RÄTT'}")
            meny = re.search(r"GP KLIENT meny visar:(.*)", t)
            valbar = bool(meny) and {"US", "CIV"} <= set(meny[1].split())
            print(f"{n}: startmenyn visar {meny[1].strip() if meny else 'okänt'}, {'rätt' if valbar else 'FEL'}")
            ok &= inne and valbar and "GP KLIENT klar" in t
        for m in re.finditer(r"\[SO\] DA (?:SERVER|KLIENT fore) (\d+) (\S+) (\S+) (\S+) (\S+)", t):
            A[n][(int(m[1]), *(float(m[i]) for i in (2, 3, 4)))] = float(m[5])
        for m in re.finditer(r"\[SO\] DM (SERVER|KLIENT) (\d+) (\d+) (\d+) \S (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+) (\S+)", t):
            T[(int(m[2]), int(m[3]), round(float(m[5]), 1), round(float(m[6]), 1), round(float(m[7]), 1))][(int(m[4]), m[1][0])] = float(m[9])
    if kort:
        print("PROVET GODKÄNT" if ok else "PROVET INTE GODKÄNT")
        return ok
    for n in ("klient1", "klient2"):
        lika = [k for k, v in A[n].items() if any(q[0] == k[0] and math.dist(q[1:], k[1:]) < .12 and abs(w - v) < .1 for q, w in A["server"].items())]
        print(f"{n}: {len(lika)} av {len(A[n])} dörrar lika på servern ({len(A['server'])} där), hus med dörrar {len({k[0] for k in A[n]})}")
        ok &= bool(A[n]) and len(lika) == len(A[n]) == len(A["server"])
    per = collections.defaultdict(lambda: [0, 0, 0])
    for (sp, h, *_), r in T.items():
        rorda = max(abs(v) for (st, sida), v in r.items() if sida == "K") if any(s == "K" for _, s in r) else 0
        skil = any((st, "S") in r and abs(r[st, "S"] - v) > .1 for (st, sida), v in r.items() if sida == "K")
        per[sp, h][0] += 1
        per[sp, h][1] += rorda > .5
        per[sp, h][2] += skil
    for (sp, h), (a, o, s) in sorted(per.items()):
        if h < len(HUS):
            print(f"spelare {sp} hus nr {HUS[h]}: {a} dörrar i loggen, {o} öppnades, {s} skiljer mellan klient och server")
            ok &= not s and (o > 0)
    print("PROVET", "GODKÄNT" if ok else "INTE GODKÄNT")
    return ok


def min_tur():
    q = [l for l in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    if not any(l.split("|")[0].strip() == SESSION for l in q):
        raise SystemExit("köraden är borta, avbryter")
    return q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION and not (WBQ / "wb.lock").exists()


STEG = dict(kolla=kolla, bilder=bilder, murar=murar, strand=strand, provciv=provciv, provgm=provgm, packa=packa, prov=prov, slutprov=lambda: __import__("slutprov").main())


def main():
    if sys.argv[1] in ("las", "vyer", "provaddon"):
        return 0 if globals()[sys.argv[1]](*([2] if sys.argv[2:] == ["kort"] else [])) is not False else 1
    steg = sys.argv[1].split(",")
    assert all(s in STEG for s in steg)
    while not min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        if "armareforger" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower():
            print("spelet eller Workbench kör redan, avbryter")
            return 3
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in steg:
                t0 = time.time()
                try:
                    ok = STEG[s]()
                except Exception as ex:
                    print("STEG FEL", s, repr(ex), flush=True)
                    ok = False
                print(f"== {s}: {'OK' if ok else 'INTE GODKÄNT'}, {time.time() - t0:.0f} s", flush=True)
                if not ok:
                    FEL.append(s)
                    if s in ("kolla", "packa"):
                        break
    finally:
        q = WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), "fel i:", FEL or "inget", flush=True)
    return bool(FEL)


if __name__ == "__main__":
    sys.exit(main())
