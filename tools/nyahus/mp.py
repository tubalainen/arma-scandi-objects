r"""Server utan fönster och två klienter EFTER VARANDRA för de nya hustyperna: aldrig mer än ett spelfönster öppet (ägaren 2026-12-31). Steget heter mp i run_nyahus.py och startar själva spelet, inte Workbench.

Klient 1 är inne när dörrarna öppnas och stängs sedan. Klient 2 ansluter därefter som sen spelare, möter öppna dörrar och river husen.
Två spelare samtidigt provas alltså inte. Servern och båda klienterna
skriver vad som finns vid varje hus, och jamfor() visar skillnaderna."""
import collections, re, shutil, subprocess, time

KOD = """\tstatic ref array<vector> s_aMpPlats = {};

\t// samma plan mark hos server och klienter: räknas bara ur terrängen
\tstatic vector MpPlats(int i)
\t{
\t\twhile (s_aMpPlats.Count() <= i)
\t\t{
\t\t\tfloat bast = 9999;
\t\t\tvector val;
\t\t\tfor (int x = 700; x <= 1150; x += 10)
\t\t\t{
\t\t\t\tfor (int z = 2560; z <= 2720; z += 10)
\t\t\t\t{
\t\t\t\t\tvector p = Vector(x, 0, z);
\t\t\t\t\tbool fri = true;
\t\t\t\t\tforeach (vector a : s_aMpPlats)
\t\t\t\t\t{
\t\t\t\t\t\tif (vector.DistanceXZ(a, p) < 40)
\t\t\t\t\t\t\tfri = false;
\t\t\t\t\t}
\t\t\t\t\tif (!fri || (!s_aMpPlats.IsEmpty() && vector.DistanceXZ(s_aMpPlats[0], p) > 90))
\t\t\t\t\t\tcontinue;
\t\t\t\t\tfloat lag, hog;
\t\t\t\t\tMark(p, lag, hog);
\t\t\t\t\tif (lag > 2 && hog - lag < bast)
\t\t\t\t\t{
\t\t\t\t\t\tbast = hog - lag;
\t\t\t\t\t\tval = p;
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tif (bast > 9000)
				Say("PLATS SAKNAS " + i.ToString());
			val[1] = Y(val[0], val[2]);
\t\t\ts_aMpPlats.Insert(val);
\t\t\tSay("PLATS " + i.ToString() + " " + V(val) + " skillnad " + bast.ToString(-1, 2));
\t\t}
\t\treturn s_aMpPlats[i];
\t}

\tstatic int MpAntal()
\t{
\t\tint n;
\t\tforeach (int i, string s : OBJ)
\t\t{
\t\t\ts_aFunna.Clear();
\t\t\tGetGame().GetWorld().QueryEntitiesBySphere(MpPlats(i), 17, Samla);
\t\t\tn += s_aFunna.Count();
\t\t\tif (!Hitta(i, MpPlats(i)))
\t\t\t\treturn 0;
\t\t}
\t\treturn n;
\t}

\tstatic void MpLista(string sida, string nar)
\t{
\t\tforeach (int i, string s : OBJ)
\t\t{
\t\t\tstring namn = s.Substring(0, s.IndexOf(" "));
\t\t\ts_aFunna.Clear();
\t\t\tGetGame().GetWorld().QueryEntitiesBySphere(MpPlats(i), 17, Samla);
\t\t\tarray<string> L = {};
\t\t\tforeach (IEntity e : s_aFunna)
\t\t\t{
\t\t\t\tif (ChimeraCharacter.Cast(e) || !e.GetVObject())
\t\t\t\t\tcontinue;
\t\t\t\tstring m = FilePath.StripPath(e.GetVObject().GetResourceName());
\t\t\t\tif (!m.IsEmpty())
\t\t\t\t\tL.Insert(m);
\t\t\t}
\t\t\tL.Sort();
\t\t\tstring rad;
\t\t\tforeach (int k, string m2 : L)
\t\t\t{
\t\t\t\trad += " " + m2;
\t\t\t\tif (k % 12 == 11 || k == L.Count() - 1)
\t\t\t\t{
\t\t\t\t\tSay("NARA " + sida + " " + nar + " " + namn + rad);
\t\t\t\t\trad = "";
\t\t\t\t}
\t\t\t}
\t\t\tSay("NARA " + sida + " " + nar + " " + namn + " slut");
\t\t}
\t}

"""


def byt(c, a, b):
    assert c.count(a) == 1, (a[:70], c.count(a)); return c.replace(a, b)


def gor(c):
    """Provskriptet från förskolan med hela hus på plan mark i stället för rutnätet."""
    for namn in ("static vector MpPlats(int i)", "static void MpLista(string sida, string nar)"):
        a = c.index("\t" + namn); c = c[:a] + c[c.index("\n\t}\n", a) + 3:]
    c = byt(c, "\tstatic void MpUt()", KOD + "\tstatic void MpUt()")
    c = byt(c, 'if (!e || (k != "Grind" && k != "hus" && k != "gard"))', "if (!e)")
    c = byt(c, 'vector p = MpPlats(0) + "-7 0 -3";', 'vector p = MpPlats(0) + "-17 0 -8" + Vector(-1.5 * id, 0, 2 * id);          // en plats per spelare')
    c = byt(c, "int delar = Gardsdelar(MpPlats(OBJ.Count() - 2));", "int delar = MpAntal();")
    c = byt(c, '\t\t\tMpExtra("SERVER", true);\n', '\t\t\tMpExtra("SERVER", true);\n\t\t\tGetGame().GetCallqueue().CallLater(MpExtra, 8000, false, "SERVER", false);          // läget när dörrarna har öppnats färdigt\n')
    c = byt(c, 'CallLater(MpLista, 5000, false, "SERVER", "rivet")', 'CallLater(MpLista, 40000, false, "SERVER", "rivet")')          # stora hus tas bort först efter en stund på servern
    c = byt(c, "s_iNasta = nu + 13000;", "s_iNasta = nu + 38000;")          # klienten läser av lika långt efter rivningen som servern
    return byt(c, "(delar < 60 || delar != s_iDelar)", "(delar == 0 || delar != s_iDelar)")


def spelfonster():
    """Spelklienter som är öppna på datorn, även ägarens och andra trådars. Workbench och den dedikerade servern räknas inte."""
    ut = subprocess.run(["tasklist", "/NH", "/FO", "CSV"], capture_output=True, text=True, errors="replace").stdout
    return [r for r in ut.splitlines() if re.match(r'"ArmaReforger(?!Workbench|Server)', r, re.I)]


def vanta_fonster(tid=600):
    """Vänta tills inget spelfönster är öppet. Stänger aldrig någon annans."""
    t0 = time.time()
    while f := spelfonster():
        if time.time() - t0 > tid: print("ett annat spelfönster är öppet, avstår:", f, flush=True); return False
        time.sleep(2)
    return True


def kor(K, TMP):
    ut = TMP / "packad/SO_MiljoProv"; shutil.rmtree(ut, ignore_errors=True); ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "pack", str(K.SRC), str(ut), "--session", K.SESSION, "--addons-dir", str(K.PACKAD)], capture_output=True, text=True, encoding="utf-8", errors="replace"); print((r.stdout + r.stderr)[-500:], flush=True)
    if r.returncode: return False
    bas, procs, prof, sett, fel = TMP / "kor" / time.strftime("%m%d_%H%M%S"), {}, {}, {}, []; gem = ["-addonsDir", f"{TMP / 'packad'},{K.PACKAD}", "-addons", K.GUID, "-soMiljoMp"]; logg = lambda n: K.wb.console_log(prof[n])

    def start(n, exe, extra):
        prof[n], sett[n] = bas / n, 0; prof[n].mkdir(parents=True)
        procs[n] = subprocess.Popen([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW if n == "server" else 0); print(time.strftime("%H:%M:%S"), n, "pid", procs[n].pid, flush=True)

    def vanta(n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and procs[n].poll() is None:
            for m in prof:
                rader = logg(m).splitlines()
                for l in rader[sett[m]:]:
                    if x := re.search(r"\[SO\] MI shot (\S+?)'?$", l): K.grip(procs[m].pid, "Arma", TMP / f"shots/mp_{x[1]}.png")
                sett[m] = len(rader)
            if re.search(ok, logg(n)): return True
            time.sleep(.3)
        return False
    try:
        start("server", K.M.SRV, ["-server", "Worlds/SO_Miljo.ent", "-maxFPS", "60"])
        if not vanta("server", "MI SERVER satt objekt", 150): print("servern startade inte\n" + "\n".join(logg("server").splitlines()[-25:])[:3000]); return False
        for n in ("klient1", "klient2"):
            if not vanta_fonster(): fel.append(n + " startades inte: ett annat spelfönster var öppet"); break
            start(n, K.M.SPEL, ["-client", "-window", *(["-screenwidth", "1920", "-screenheight", "1080"] if n == "klient1" else ["-screenwidth", "1280", "-screenheight", "720"]), "-maxFPS", "30", "-forceupdate", "-username", "SO_" + n, *(["-soRiv"] if n == "klient2" else [])])
            if not vanta(n, "MI KLIENT klar|Client event Disconnected|RplCreationError", 480) or "MI KLIENT klar" not in logg(n): fel.append(n + " blev inte klar"); break
            if n == "klient1": time.sleep(2); procs[n].kill(); procs[n].wait(); sett[n] = len(logg(n).splitlines()); print(time.strftime("%H:%M:%S"), "klient1 stängd", flush=True)          # före klient 2
        if not fel and not vanta("server", f"MI NARA SERVER rivet {re.findall(r'MI NARA SERVER ute (.+) slut', logg('server'))[-1]} slut", 90): fel.append("servern skrev inte listan efter rivningen")
        time.sleep(2); fel += [f"{n} avslutades" for n, p in procs.items() if n != "klient1" and p.poll() is not None]
    finally:
        for p in list(procs.values())[::-1]:
            if p.poll() is None: p.kill(); p.wait()
    T = {n: logg(n) for n in prof}; [(TMP / f"mp_{n}.log").write_text(t, encoding="utf-8") for n, t in T.items()]
    return jamfor(T, fel)


# figurernas kläder och packning hamnar i husets radie och skiljer sig alltid mellan server och klient
UTRUSTNING = re.compile(r"(Bayonet_M9|Canteen_US|CombatBoots_US|Dogtags|FlashHider_M16|Flashlight_MX991|Head_|Helmet_PASGT|Jacket_BDU|M16A2_|Magazine_30rnd_STANAG|Pants_BDU|Papers_Personal|Pictures_Personal|Pouch_ALICE|Scabbard_M9|Vest_ALICE|Vest_PASGT)")


def jamfor(T, fel=()):
    fel = list(fel); fel += [f"{n}: {x}" for n, t in T.items() for x in ("RplCreationError", "Client event Disconnected", "Virtual Machine Exception", "NULL pointer", "PLATS SAKNAS") if x in t and not (n == "server" and "Disconnected" in x)]; N, D = collections.defaultdict(collections.Counter), {}
    for n, t in T.items():
        oppen = set()
        for nar, hus, rad in re.findall(r"MI NARA \S+ (\S+) (\S+) (.*)", t):          # servern skriver listan en gång per spelare: den sista gäller
            if (nar, hus) not in oppen: N[n, nar, hus].clear(); oppen.add((nar, hus))
            rad = rad.strip("' ").split()
            if rad == ["slut"]: oppen.discard((nar, hus)); continue
            N[n, nar, hus].update(x for x in rad if x.endswith(".xob") and x not in ("Apis.xob",) and not UTRUSTNING.match(x))          # rök och insekter finns bara där det finns en bild
        for hus, plats, spets, lage, d in re.findall(r"MI DORR \S+ (\S+) (.+?) spets (.+?) lage (\S+) ?([^\s']*)", t):
            p = [float(x) for x in plats.split()]; k = next((k for k in D if k[0] == hus and all(abs(a - b) < .03 for a, b in zip(k[1], p))), (hus, tuple(p)))          # samma dörr kan skilja en millimeter
            D.setdefault(k, {})[n] = (spets, float(lage), d)          # sista raden gäller
    for hus in sorted({h for _, _, h in N}):
        rad = []
        for a, na, b, nb in (("server", "ute", "klient1", "ute"), ("server", "ute", "klient2", "ute"), ("server", "rivet", "klient2", "slut")):
            A, B = N[a, na, hus], N[b, nb, hus]; rad.append(f"{b} {nb}: {sum(B.values())} mot serverns {sum(A.values())}")
            if A - B or B - A: rad.append(f"   saknas {dict(A - B)}  extra {dict(B - A)}"); 
        print(hus, *rad, sep="\n  ", flush=True); kvar = N["klient2", "slut", hus]; print("   kvar efter rivning hos klienten:", dict(kvar.most_common(14)), flush=True)
        if not N["klient2", "ute", hus]: fel.append(f"{hus}: inget hos klient 2")
        for n, nar in (("server", "rivet"), ("klient2", "slut")):
            egna = {x: v for x, v in N[n, nar, hus].items() if x.startswith("SO_") and "Ruin" not in x}
            if egna: fel.append(f"{hus}: våra delar kvar efter rivning hos {n}: {egna}")
            if N[n, nar, hus] == N[n, "ute", hus]: fel.append(f"{hus}: revs inte hos {n}")
        for a, na, b, nb in (("server", "ute", "klient1", "ute"), ("server", "ute", "klient2", "ute"), ("server", "rivet", "klient2", "slut")):
            if N[a, na, hus] != N[b, nb, hus]: fel.append(f"{hus}: {b} {nb} skiljer sig från servern")
    tal = lambda s: [float(x) for x in re.findall(r"-?\d+\.?\d*", s)]; ok = 0
    for (hus, plats), v in sorted(D.items()):
        s = v.get("server"); k = [v.get(x) for x in ("klient1", "klient2") if x in T]
        if not s or None in k: fel.append(f"dörr {hus} {plats}: finns bara hos {sorted(v)}"); continue
        skev = max(abs(a - b) for x in k for a, b in zip(tal(s[0]), tal(x[0]))); bra = skev < .08 and all(abs(x[1] - s[1]) < .05 for x in k); ok += bra
        if not bra: fel.append(f"dörr {hus} {plats} {s[2]}: läge server {s[1]}, klienter {[x[1] for x in k]}, skiljer {skev:.2f} m")
    print("dörrar lika:", ok, "av", len(D)); print("MP", "FEL\n  " + "\n  ".join(fel) if fel else "OK", flush=True); return not fel
