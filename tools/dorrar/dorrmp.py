r"""Dörrprov med server och två klienter (könamn nordic-dorrmp). Startar själva spelet: Workbench kan inte prova skillnaden mellan server och klient.

    python tools\dorrar\dorrmp.py [mapp]     mapp = packad mod (standard .tmp\publik_packad, bara läsning)
    python tools\dorrar\dorrmp.py jamfor     spelets hus bredvid våra, hus i kartan och varianter av dörrsatsen (.tmp\dorrmp\...), kortare
    python tools\dorrar\dorrmp.py fix <SO_DoorFix.c>   samma prov med rättningen i provaddonet, hus i kartan, sen anslutning och radering av husen
    ... bara=villa_S97,dass_S97              tillsammans med fix: bara de husen (samma ord till las)
    ... fix mod                              rättningen finns redan i den packade modden
    python tools\dorrar\dorrmp.py torr       skriver bara provaddonet
    python tools\dorrar\dorrmp.py las        jämför server och klient ur loggarna i .tmp\dorrmp
Klient 2 ansluter när klient 1 är klar och möter öppna dörrar. Rör bara processer som provet startat."""
import collections, math, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools/mpprov")]; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
import run_mpprov as M, fonster  # noqa: E402,E401
wb, KIT, PY, WBQ, MOD = M.wb, M.KIT, M.PY, M.WBQ, M.MOD
SESSION = M.SESSION = "nordic-dorrmp2" if "jamfor" in ARG else "nordic-dorrfix" if "fix" in ARG else "nordic-dorrmp"; TMP = ROOT / ".tmp/dorrmp"; GUID, VARLD = "5A07E57A11D1DC10", "5A07E57A11D1DC11"
Y = 39.0
E = lambda n: re.search(r'Name "([^"]+)"', next((MOD / "PrefabsEditable").rglob(f"E_{n}.et.meta")).read_text(encoding="utf-8"))[1]
H = lambda n: re.search(r'Name "([^"]+)"', next((MOD / "Prefabs").rglob(f"{n}.et.meta")).read_text(encoding="utf-8"))[1]
PLATSER = [(700, 2575), (750, 2600), (800, 2600), (850, 2625), (900, 2625), (950, 2625), (1025, 2675), (1075, 2675), (1125, 2700)]


JAMFOR = "jamfor" in ARG; ARG = [a for a in ARG if a != "jamfor"]
BARA = next((a[5:].split(",") for a in ARG if a.startswith("bara=")), None); ARG = [a for a in ARG if not a.startswith("bara=")]
FIX = ARG.pop(ARG.index("fix") + 1) if "fix" in ARG else None          # filen, eller "mod" när rättningen redan ligger i modden som provas
FIX = Path(FIX).resolve() if FIX and FIX != "mod" else FIX; ARG = [a for a in ARG if a != "fix"]
SPEL_HALL = "{12310677867A85D4}Prefabs/Structures/Industrial/Houses/Warehouse_01/Warehouse_01.et"
GAR = "{0BB684BD42CCD7E1}Prefabs/Structures/BuildingParts/Doors/DoorSet_Garage_E_03_EXT.et"
BLADEN = (("{B8592AD38C663410}Prefabs/Structures/BuildingParts/Doors/Door_Garage_E_03_A_RIGHT_EXT_COV_B.et", "5864884E712012FA"), ("{D3E6BB6CF61CCEB4}Prefabs/Structures/BuildingParts/Doors/Door_Garage_E_03_A_LEFT_EXT_COV_B.et", "5864884E7120121A"))
# varianter: tomt hus med spelets portsats vriden 90 grader. A = som i spelet, B = bladens Rpl RuntimeOnly 0, C = satsen har egen Rpl, D = bladen direkt i huset utan sats
VAR = {k: f"{{5A07E57A11D1DC{0x20 + i:02X}}}Prefabs/DorrVar_{k}.et" for i, k in enumerate("ABCD")}


# fler hustyper till fix, väljs med bara=
ANDRA = {"fabrik": "SO_Fabrik", "ladugard": "SO_Ladugard_01", "kyrka": "SO_Kyrka_Landsort", "villa60": "SO_Villa60_PanelGul", "lamell": "SO_Lamellhus_3van", "bondgard": "SO_FarmHouse_E_1L01_Falu", "bensin": "SO_Bensinstation_Butik", "bolaget": "SO_Systembolaget_01", "skola": "SO_Skola_Tegel", "kiosk": "SO_Korvkiosk_01", "telefon": "SO_Telefonkiosk_01", "bathus": "SO_Bathus_01", "trahus": "SO_House_Wooden_E_1I01_Falu"}


def variant(k):
    rpl0 = '    components {\n     RplComponent "{9532A705752C8DA8}" {\n      RuntimeOnly 0\n     }\n    }\n'
    if k == "D":
        barn = "".join(f'  GenericEntity : "{r}" {{\n   ID "{i}"\n   coords 0 0 {z}\n   angles 0 {a} 0\n  }}\n' for (r, i), z, a in zip(BLADEN, (2.15, -2.15), (90, 270)))
    else:
        inre = "   {\n" + "".join(f'    GenericEntity {{\n     ID "{i}"\n{re.sub("(?m)^", " ", rpl0).rstrip(" ")}    }}\n' for _, i in BLADEN) + "   }\n" if k == "B" else ""
        egen = '   components {\n    RplComponent "{5A07E57A11D1DC30}" {\n    }\n   }\n' if k == "C" else ""
        barn = f'  GenericEntity : "{GAR}" {{\n   ID "5A07E57A11D1DC31"\n{egen}   coords 0 0 0\n   angles 0 90 0\n{inre}  }}\n'
    return f'SCR_DestructibleBuildingEntity : "{{A43A100E3C377DB2}}Prefabs/Structures/Core/Building_Base.et" {{\n ID "F0DBA538AC2A0552"\n components {{\n  MeshObject "{{506EDA9D46FC6C06}}" {{\n   Object "{{584641244C59988A}}Assets/Structures/BuildingsParts/Doors/Door_PrisonCell_E/DoorFrame_PrisonCell_E_A_INT_ST_B.xob"\n  }}\n }}\n {{\n{barn} }}\n}}\n'


def hus():
    if FIX:
        L = [("hall_S97", "S", E("SO_Maskinhall_Falu"), 97), ("cipca_R180", "R", E("SO_Lanthandel_01"), 180), ("polis_S0", "S", E("SO_Polishus_SE"), 0), ("villa_S97", "S", E("SO_Polishus_SE_Villa"), 97), ("station_S0", "S", E("SO_Station_01"), 0),
             ("radhus_S97", "S", E("SO_Radhus_4"), 97), ("dass_S97", "S", E("SO_Dass_01"), 97), ("cipca_karta", "K", H("SO_Lanthandel_01"), 97), ("polis_karta", "K", H("SO_Polishus_SE"), 180),
             *((k + "_S97", "S", E(n), 97) for k, n in ANDRA.items())]
        L = [h for h in L if not BARA or h[0] in BARA]
        return [(n, l, r, x, Y + (.18 if "hall" in n else 0), z, v) for (n, l, r, v), (x, z) in zip(L, PLATSER)]
    if JAMFOR:
        L = [("spel_karta", "K", SPEL_HALL, 97), ("spel_S0", "S", SPEL_HALL, 0), ("hall_karta", "K", H("SO_Maskinhall_Falu"), 97), ("hall_S97", "S", E("SO_Maskinhall_Falu"), 97), *((f"var{k}", "S", VAR[k], 0) for k in "ABCD")]
        return [(n, l, r, x, Y + (.18 if "hall" in n else .05), z, v) for (n, l, r, v), (x, z) in zip(L, PLATSER)]
    L = [("hall_karta", "K", H("SO_Maskinhall_Falu"), 97), ("hall_S0", "S", E("SO_Maskinhall_Falu"), 0), ("hall_R180", "R", E("SO_Maskinhall_Falu"), 180), ("cipca_S97", "S", E("SO_Lanthandel_01"), 97),
         ("cipca_R180", "R", E("SO_Lanthandel_01"), 180), ("polis_S0", "S", E("SO_Polishus_SE"), 0), ("polis_R97", "R", E("SO_Polishus_SE"), 97), ("polis_karta", "K", H("SO_Polishus_SE"), 180),
         ("spel_karta", "K", "{12310677867A85D4}Prefabs/Structures/Industrial/Houses/Warehouse_01/Warehouse_01.et", 97)]
    return [(n, l, r, x, Y + (.18 if "hall" in n else 0), z, v) for (n, l, r, v), (x, z) in zip(L, PLATSER)]


def kalla():
    import utstallning as U
    src = TMP / "SO_DorrMp"; shutil.rmtree(src, ignore_errors=True); L = hus(); skriv = M.skriv
    skriv(src / "addon.gproj", f'GameProject {{\n ID "SO_DorrMp"\n GUID "{GUID}"\n TITLE "Dorrprov MP"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    skriv(src / "Scripts/Game/SO_DorrMp.c", (HERE / "SO_DorrMp.c").read_text(encoding="utf-8").replace(*(("MAX = 8", "MAX = 4") if JAMFOR else ("@", "@"))).replace(*(("ABAABBA", "ABB") if JAMFOR or FIX else ("@", "@"))).replace("@HUS@", ", ".join(f'"{n} {l} {r} {x} {y:g} {z} {v}"' for n, l, r, x, y, z, v in L)))
    if FIX and FIX != "mod":
        skriv(src / "Scripts/Game/SO_DoorFix.c", FIX.read_text(encoding="utf-8"))
    k = "".join(f"  ENTResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    skriv(src / "Worlds/SO_DorrMp.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n')
    skriv(src / "Worlds/SO_DorrMp.ent.meta", f'MetaFileClass {{\n Name "{{{VARLD}}}Worlds/SO_DorrMp.ent"\n Configurations {{\n{k} }}\n}}\n')
    skriv(src / "Worlds/SO_DorrMp_Layers/default.layer", "".join(f'SCR_DestructibleBuildingEntity SO_K_{n} : "{r}" {{\n coords {x} {y:g} {z}\n angles 0 {v} 0\n}}\n' for n, l, r, x, y, z, v in L if l == "K"))
    pk = "".join(f"  EntityPrefabResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    for v, r in VAR.items() if JAMFOR else ():
        skriv(src / r[18:], variant(v)); skriv(src / (r[18:] + ".meta"), f'MetaFileClass {{\n Name "{r}"\n Configurations {{\n{pk} }}\n}}\n')
    return src


def kor(modmapp):
    src = kalla(); ut = TMP / "packad/SO_DorrMp"; shutil.rmtree(ut, ignore_errors=True); ut.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, str(KIT / "wb.py"), "pack", str(src), str(ut), "--session", SESSION, "--addons-dir", str(modmapp)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print((r.stdout + r.stderr)[-1500:], flush=True)
    if r.returncode:
        return 1
    bas = TMP / "kor" / time.strftime("%m%d_%H%M%S"); procs, prof = [], {}; gem = ["-addonsDir", f"{TMP / 'packad'},{modmapp}", "-addons", GUID, "-soDorrMp"]

    def start(n, exe, extra):
        prof[n] = bas / n; prof[n].mkdir(parents=True)
        p = fonster.starta([str(exe), *extra, "-profile", str(prof[n]), *gem], cwd=exe.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); procs.append(p); print(time.strftime("%H:%M:%S"), n, "pid", p.pid, flush=True); return p

    def vanta(p, n, ok, tid):
        t0 = time.time()
        while time.time() - t0 < tid and p.poll() is None and not re.search(ok, wb.console_log(prof[n])):
            time.sleep(1)
        return bool(re.search(ok, wb.console_log(prof[n])))
    try:
        s = start("server", M.SRV, ["-server", "Worlds/SO_DorrMp.ent", "-maxFPS", "60"])
        if not vanta(s, "server", r"DM SERVER hus %d" % (len(hus()) - 1), 150):
            print("servern startade inte\n" + "\n".join(wb.console_log(prof["server"]).splitlines()[-25:])[:3000]); return 2
        for n in ("klient1", "klient2"):
            c = start(n, M.SPEL, ["-client", "-window", "-noSound", "-username", "SO_" + n, *(["-soRadera"] if n == "klient2" else [])])
            if vanta(c, n, r"DM KLIENT hus 0|Client event Disconnected|SCRIPT +\(E\)", 150):
                print(n, "klar", vanta(c, n, r"DM KLIENT klar|Client event Disconnected", 700), time.strftime("%H:%M:%S"), flush=True)
            else:
                print(n, "kom inte igång\n" + "\n".join(x[-180:] for x in wb.console_log(prof[n]).splitlines()[-12:]), flush=True)
            if c.poll() is None:
                c.kill(); c.wait()
            time.sleep(4)
    finally:
        for p in procs[::-1]:
            if p.poll() is None:
                p.kill(); p.wait()
    (TMP / "senaste.txt").write_text(str(bas), encoding="utf-8"); las(); return 0


def las():
    """Per dörr: lägen som setts hos klienten och servern, om de skiljer sig, och om bladet någon gång gått bakåt."""
    bas = Path((TMP / "senaste.txt").read_text(encoding="utf-8")); N = [h[0] for h in hus()]; T = collections.defaultdict(dict); KARM = collections.defaultdict(set)
    for n in ("server", "klient1", "klient2"):
        for l in wb.console_log(bas / n).splitlines() if (bas / n).exists() else []:
            m = re.search(r"\[SO\] DM (SERVER|KLIENT) (\d+) (\d+) (\d+) (\S) (.*)", l)
            if m:
                v = [float(x) for x in m[6].split()]
                k = tuple(v[:3]); G = KARM[int(m[3])]                    # klientens hus ligger några cm fel: närmaste gångjärn är samma dörr
                k = next((g for g in G if math.dist(g, k) < .12), k); G.add(k)
                T[(int(m[2]), int(m[3]), k)][(int(m[4]), m[1][0])] = (m[5], v[3], v[4], round(math.degrees(math.atan2(v[7], v[5]))))
            elif re.search(r"\[SO\] DM (KLIENT (fel|hus)|SERVER (gav|vred|rader)|KLIENT efter radering)|SCRIPT +\(E\)|saknas|RplCreationError|Client event Disconnected", l):
                print(n, l[-170:])
    # öppningshållet för varje dörr, även de som inte öppnas i provet
    A = {n: {} for n in ("server", "klient1", "klient2")}
    for n in A:
        for m in re.finditer(r"\[SO\] DA (?:SERVER|KLIENT efter) (\d+) (\S+) (\S+) (\S+) (\S+)", wb.console_log(bas / n)) if (bas / n).exists() else []:
            A[n][(int(m[1]), *(float(m[i]) for i in (2, 3, 4)))] = float(m[5])
    for n in ("klient1", "klient2"):
        lika = 0
        for k, v in A[n].items():
            s = min((q for q in A["server"] if q[0] == k[0]), key=lambda q: math.dist(q[1:], k[1:]), default=None)
            if s and math.dist(s[1:], k[1:]) < .12 and abs(A["server"][s] - v) < .1:
                lika += 1
            else:
                print("HÅLL FEL", n, N[k[0]], k[1:], "klient", v, "server", s and A["server"][s])
        print("HÅLL", n, lika, "av", len(A[n]), "lika")
    for (sp, h, k), r in sorted(T.items()):
        steg = sorted({s for s, _ in r}); g = lambda s, x: r.get((s, x))
        skil = [s for s in steg if g(s, "S") and g(s, "K") and (abs(g(s, "S")[2] - g(s, "K")[2]) > .1 or abs((g(s, "S")[3] - g(s, "K")[3] + 180) % 360 - 180) > 8)]
        bak = any(v[2] < -.05 for v in r.values())
        print(f"spelare {sp} {N[h]:11s} {k!s:22s} K " + " ".join(f"{g(s, 'K')[2]:+.1f}" if g(s, "K") else "  - " for s in steg) + " | S " + " ".join(f"{g(s, 'S')[2]:+.1f}" if g(s, "S") else "  - " for s in steg) + (f"  SKILJER i steg {skil}" if skil else "") + ("  BAKÅT" if bak else ""))


if __name__ == "__main__":
    if ARG[:1] == ["torr"]:
        print(kalla()); raise SystemExit
    if ARG[:1] == ["las"]:
        las(); raise SystemExit
    q = WBQ / "queue.txt"; mm = Path(ARG[0]).resolve() if ARG else ROOT / ".tmp/publik_packad"; assert (mm / "SkandinaviskaObjekt/data.pak").exists(), mm
    if SESSION.encode() not in q.read_bytes():
        b = q.read_bytes(); q.write_bytes(b + (b"" if b.endswith(b"\n") else b"\n") + f"{SESSION} | Swedish Objects: dorrar med server och 2 klienter (startar spelet, bara lasning), issue #1 | 20\n".encode())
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
