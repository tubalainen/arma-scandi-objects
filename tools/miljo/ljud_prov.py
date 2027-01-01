r"""Ärende 50: låter kyrkan, moraklockan och ställverket kvar på den gamla platsen när de flyttas i Game Master? (könamn nordic-miljo)

    python tools\miljo\ljud_prov.py bygg    provaddonet i .tmp\miljo\addons_ljud (skriver inte i mod\)
    python tools\miljo\ljud_prov.py slot ljud,server    väntar på sin tur och kör
    python tools\miljo\ljud_prov.py tabell <slotlogg> <niva_HHMM.txt>
Ljuden är för tysta för att mäta. Provet har därför egna kopior av spelets ljudprojekt, med samma händelse och samma typ (Timer, One shot) men starkare."""
from pathlib import Path
import os, re, shutil, statistics, subprocess, sys
import e3_kontroll as V  # noqa: E401
import e3_prov as E
K = E.K
K.SRC = K.TMP / "addons_ljud/SO_MiljoProv"
K.MOD = V.R.KOPIA      # grenens version (e3_kontroll.py bygg), inte den delade mappen
K.PACKAD = K.MOD.parent
UT = K.TMP / "ljud50/ut"
E_ = "PrefabsEditable/Auto/"
# namn: (Game Master-fil, spelets ljudprojekt, händelse, ljudkomponentens id i prefaben, lyssnarens höjd och avstånd)
SAK = {"kyrka": (E_ + "Structures/Cultural/Nordic/E_SO_Kyrka_Landsort.et", "Structures/Cultural/Churches/ChurchSmall_E_01/Structures_ChurchSmall_E_01.acp", "SOUND_WINDOWSHUTTER_MOVEMENT", "627D5123B6B7902E", "3 2 14"),
       "klocka": (E_ + "Props/Nordic/Moraklocka/E_SO_Moraklocka_Bla.et", "Props/Furniture/ClockFloor_01/Props_ClockFloor_01.acp", "SOUND_CLOCK", "6636B9D19713CFBB", ".5 1.6 1"),
       "stallverk": (E_ + "Structures/Houses/Nordic/Nat/E_SO_Stallverk_01.et", "Structures/Infrastructure/Power/TransformerStation_E_01/Structures_TransformerStation_E_01.acp", "SOUND_SPARK", "56FC8B5BC252D66F", "-4 2 -7")}
LANGT = 150
GREN = Path(r"Q:\Claude\worktrees\miljo3")
KYRKA = "Prefabs/Structures/Cultural/Nordic/SO_Kyrka_Landsort"


def bygg():
    """PROV[namn] = (resurs, sista steget): kyrkan som den är på main (nu) och grenens, från Game Master-filen och grundfilen."""
    shutil.rmtree(K.SRC.parent, ignore_errors=True)
    amp = "{6AF012E167B3F145}Sounds/_SharedData/Configs/Amplitude/_SharedData/Amplitude_-25LUFS_to_-20LUFS.conf"
    res = lambda rel: re.search(r'Name "([^"]+)"', K.ren(K.MOD / (rel + ".meta")))[1]

    def ny(rel, t, fran):
        r = f"{{{K.gid(rel)}}}{rel}"
        K.skriv(K.SRC / rel, t)
        K.skriv(K.SRC / (rel + ".meta"), re.sub(r'Name "[^"]+"', f'Name "{r}"', K.ren(K.MOD / (fran + ".meta")), count=1))
        return r

    def arv(namn, rel, komp):
        """En egen prefab som ärver en av moddens filer och får komponenterna komp."""
        e = K.ren(K.MOD / rel)
        return ny(f"Prefabs/Prov/SO_{namn}.et", f'{re.match(r"(\w+) ", e)[1]} : "{res(rel)}" {{\n ID "{re.search(r"^ ID .(\w+)", e, re.M)[1]}"\n components {{\n{komp} }}\n}}\n', rel)

    acp = {}
    for n, (_, a, *_) in SAK.items():
        t = K.ren(UT / "Sounds" / a)
        t, x = re.subn(r'"\{\w+\}Sounds/_SharedData/Configs/Amplitude/_SharedData/[^"]+"', f'"{amp}"', t)
        t, y = re.subn(r"^(   Volume )-\d+$", r"\g<1>0", t, count=1, flags=re.M)
        assert x == 2 and y == 1, (n, x, y)
        acp[n] = ny(f"Sounds/Prov/SO_Prov_{n}.acp", t, "Sounds/Nordic/SO_Fontan.acp")
    filer = lambda a: f'   Filenames {{\n    "{a}"\n   }}\n'
    e_, _, _, kid, _ = SAK["kyrka"]
    hog = f'  StaticSoundComponent "{{{kid}}}" {{\n{filer(acp["kyrka"])}  }}\n'
    gammal = subprocess.run(["git", "-C", str(GREN), "show", f"origin/main:mod/SkandinaviskaObjekt/{KYRKA}.et"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    gammal, n_ = re.subn(r'"\{\w+\}Sounds/Structures/Cultural/[^"]+"', f'"{acp["kyrka"]}"', gammal)
    assert n_ == 1 and "Offsets" not in gammal
    PROV = {"kyrka_nu": (ny("Prefabs/Prov/SO_kyrka_nu.et", gammal, KYRKA + ".et"), "radera"), "kyrka_ny": (arv("kyrka_ny", e_, hog), "tabort"),
            "kyrka_grund": (arv("kyrka_grund", KYRKA + ".et", hog), "radera"), "kyrka_riv": (arv("kyrka_riv", e_, hog), "riv")}
    x0, z0 = E.HART
    L = ["12000 ut", "1500 tid 12", "3000 vader Clear", "500 vind 0", "6000 plats T1 %d %d" % E.HART, "8000 mark T1 2 1.7 4 0 1 0", f"300 rest tomt {x0} {z0}", f"300 rest tomt_nya {x0 + LANGT} {z0}"]
    x, y, z = (float(q) for q in SAK["kyrka"][4].split())
    for k, (r, slut) in PROV.items():
        if k in os.environ.get("UTAN", "").split(","):
            continue
        def lyssna(vad, px, py, pz):
            L.extend([f"300 mark T1 {px} {py} {pz} {px} {py} {pz - 5}", f"200 fps {k}|{vad}|17", "17000 fps vantar"])
        L += ["300 plats T1 %d %d" % E.HART, f"1500 stall T1 0 {r}"]
        lyssna("fore", x, y, z)
        if k in ("kyrka_nu", "kyrka_ny"):                                    # sitter ljudet på (0 14 8.7), eller läggs läget på två gånger?
            lyssna("vid_ljudet", 0, 14, 10.7)
            lyssna("dubbelt", 0, 28, 19.4)
        if slut != "riv":
            L.append(f"1500 flytta T1 {LANGT} 0 {90 if k == 'kyrka_ny' else 0}")
            L.append(f"300 rest {k}_gamla {x0} {z0}")
            lyssna("gamla", x - LANGT, y, z)
            if k == "kyrka_ny":                                              # vriden 90 grader: framåt är nu +x
                lyssna("nya", z, y, -x)
                lyssna("nya_ljudet", 10.7, 14, 0)
            else:
                lyssna("nya", x, y, z)
        L.append(f"200 bild ljud_{k}")
        L.append(f"1500 stall T1 0 {TOM}" if slut == "radera" else f"{14000 if slut == 'riv' else 1500} {slut} T1 {k}")      # raset låter i tio sekunder
        L.append(f"300 rest {k}_borta {x0 + LANGT * (slut != 'riv')} {z0}")
        lyssna("borta", x, y, z)
    c = (K.HERE / "SO_MiljoProv.c").read_text(encoding="utf-8").replace("@OBJ@", f'"tom {TOM}"').replace("@PLATS@", '"T1 tom 0.6 205"')
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", c)
    k = "".join(f"  ENTResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    gm = re.search(r'Parent "([^"]+)"', K.ren(K.ROOT / "mod/SkandinaviskaObjekt/Worlds/SO_Test_GM.ent"))[1]
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent", f'SubScene {{\n Parent "{gm}"\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo.ent.meta", f'MetaFileClass {{\n Name "{{{K.VARLD}}}Worlds/SO_Miljo.ent"\n Configurations {{\n{k} }}\n}}\n')
    K.skriv(K.SRC / "Worlds/SO_Miljo_Layers/default.layer", "")
    K.skriv(K.SRC / "addon.gproj", f'GameProject {{\n ID "SO_MiljoProv"\n GUID "{K.GUID}"\n TITLE "Miljoprov"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    K.skriv(K.TMP / "plan.txt", "\n".join(L) + "\n")
    print("byggt", len(PROV), "varianter,", round(sum(int(r.split()[0]) for r in L) / 1000), "s")


TOM = re.search(r'Name "([^"]+)"', K.ren(K.ROOT / "mod/SkandinaviskaObjekt/Prefabs/Props/Nordic/Moraklocka/SO_Moraklocka_Bla.et.meta"))[1]      # något litet och tyst på 20 m håll


def server():
    """Kyrkan på server: packar grenens modd och provaddonet, tre besök med en klient i taget."""
    ut = K.TMP / "packad_mod/SkandinaviskaObjekt"
    shutil.rmtree(ut.parent, ignore_errors=True)
    ut.parent.mkdir(parents=True)
    with K.fonster.ensam():
        r = subprocess.run([K.PY, str(K.KIT / "wb.py"), "pack", str(K.MOD), str(ut), "--session", K.SESSION], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("PACKAD", r.returncode, (r.stdout + r.stderr)[-300:], flush=True)
    if r.returncode:
        return False
    namn = lambda n: re.search(r'Name "([^"]+)"', K.ren(K.SRC / f"Prefabs/Prov/SO_{n}.et.meta"))[1]
    K.skriv(K.SRC / "Scripts/Game/SO_MiljoProv.c", (K.HERE / "SO_LjudServer.c").read_text(encoding="utf-8").replace("@GM@", namn("kyrka_ny")).replace("@GRUND@", namn("kyrka_grund")))
    K.PACKAD, K.BESOK = ut.parent, [("klient1", []), ("klient2", ["-soRiv"]), ("klient3", ["-soEfter"])]
    return jamfor(K.nat())


def jamfor(bra):
    """Går också att köra i efterhand på det senaste serverprovets loggar."""
    K.BESOK = [("klient1", []), ("klient2", ["-soRiv"]), ("klient3", ["-soEfter"])]
    bas = max((K.TMP / "kor").iterdir(), key=lambda p: p.stat().st_mtime)
    S, ok = {}, True
    for p in sorted(bas.iterdir()):
        for sida, nar, i, d in re.findall(r"MI LISTA (\w+) (\w+) (\d+)((?: \S+\*\d+)*)", K.wb.console_log(p)):
            if i == "0":
                S.setdefault((sida, nar), []).append({})
            S[sida, nar][-1].update((a, int(b)) for a, b in (x.rsplit("*", 1) for x in d.split()))
    tomt = S["SERVER", "tomt"][0]
    bar = lambda D: {a: b for a, b in D.items() if a not in tomt}            # utan flygfältets egna saker
    kyrka = bar(S["SERVER", "ute_1"][0])
    for (sida, nar), V_ in S.items():
        for D in map(bar, V_):
            vill = kyrka if nar.startswith("ute") else {}
            fel = {a: (D.get(a, 0), vill.get(a, 0)) for a in kyrka if D.get(a, 0) != vill.get(a, 0)}      # bara kyrkans egna delar: fjärilar, bin och banans linjer kommer och går av sig själva
            print("LISTA", sida, nar, sum(D.values()), "skillnad", fel or 0, flush=True)
            ok &= not fel or nar == "borttagen_3"                            # grundfilens inredning sitter inte fast i huset, så var det före ärendet också
    for n, _ in K.BESOK:
        if not (bas / n).exists():
            continue
        N = nivaer(K.TMP / f"niva_mp_{n}.txt")
        F = [(tid(a), b) for a, b in re.findall(r"(\d\d:\d\d:[\d.]+).*MI FAS \w+ (\w+)", K.wb.console_log(bas / n))]
        for (a, f), (b, _) in zip(F, F[1:]):
            v = [y for x, y in N if a + 2 <= x <= b - .5]
            print(f"LJUD {n} {f:9} {b - a:4.0f} s  högst {max(v, default=-1):.3f}, över .05: {sum(y > .05 for y in v)}", flush=True)
    return bra and ok


tid = lambda x: sum(float(a) * b for a, b in zip(x.split(":"), (3600, 60, 1)))
nivaer = lambda f: [(tid(a), float(b)) for a, b in (r.split() for r in open(f, encoding="utf-8-sig"))]


def tabell(logg, niva):
    N, R, FAS = nivaer(niva), {}, ("fore", "vid_ljudet", "dubbelt", "gamla", "nya", "nya_ljudet", "borta")
    for r in open(logg, encoding="utf-8", errors="replace"):
        if "MI REST" in r:
            print(r[r.index("MI REST") + 3:].strip()[:200])
        if (m := re.search(r"(\d\d:\d\d:[\d.]+).*MI FPS WB (\S+?)\|(\w+)\|(\d+) ", r)) and N[0][0] <= tid(m[1]) <= N[-1][0]:
            v = [y for x, y in N if tid(m[1]) + 1 <= x <= tid(m[1]) + int(m[4])]
            if v:
                R.setdefault(m[2], {})[m[3]] = f"{max(v):.3f} ({sum(y > .03 for y in v)})"
    print(f"{'':18}" + "".join(f"{q:>14}" for q in FAS) + "   högsta nivå (antal mätningar över .03)")
    for k, d in R.items():
        print(f"{k:18}" + "".join(f"{d.get(q, '-'):>14}" for q in FAS))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "tabell":
        tabell(*sys.argv[2:4])
    elif sys.argv[1] == "jamfor":
        print("SERVER", "OK" if jamfor(True) else "FEL")
    elif sys.argv[1] == "bygg":
        bygg()
    else:
        E.TEXT = "kyrkans ljud vid flytt (#50), omprov av enklare rattning: en start i Workbench, sedan server utan fonster med en klient i taget, skriver inte i mod: "
        E.STEG.update(ljud=lambda: (bygg(), K.spel(rensa=False))[1], server=server)
        raise SystemExit(E.slot(sys.argv[2].split(","), int(os.environ.get("MIN", 25))))
