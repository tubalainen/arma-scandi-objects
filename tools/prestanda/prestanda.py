"""Prestandatest: en by med våra hus mot en lika stor by med spelets egna, på samma platser och med samma kameror.

    python tools\\prestanda\\prestanda.py plan      kontroll och planskiss, utan Workbench
    python tools\\prestanda\\prestanda.py kor       väntar på sin tur (nordic-prestanda) och kör båda starterna
    python tools\\prestanda\\prestanda.py rapport   prestanda\\rapport.md ur loggarna

Byarna sätts ut av skript i spelläget på Arlands flygfält (GM_Arland) och sparas aldrig. Inget skrivs i mod\\.
Två starter: den första mäter spelets by först, den andra vår, så att uppvärmning och cache inte gynnar någon.
"""
from __future__ import annotations

import json
import math
import random
import re
import shutil
import statistics as st
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(HERE), str(ROOT / "tools/utstallning"), str(ROOT / "tools/objektlista"), str(KIT)]
import rdb  # noqa: E402
import utstallning as U  # noqa: E402
import wb  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP, WBQ, SESSION, ADDON = ROOT / ".tmp/prestanda", Path("Q:/Claude/wb"), "nordic-prestanda", "5A07E57A11D1DA7E"
UT = ROOT / "prestanda"

# (vårt objekt, spelets motsvarighet, antal i byn)
BY = [("SO_Villa60_TegelRod", "House_Village_E_1I04t_red", 5), ("SO_Villa60_PanelGul", "House_Village_E_1I04sr_green", 5), ("SO_Villa60_PanelBrun", "House_Village_E_1I04sf_red", 4),
      ("SO_House_Wooden_E_1I01_Falu", "House_Wooden_E_1I01_panels", 7), ("SO_FarmHouse_E_1L01_Falu", "FarmHouse_E_1L01", 5), ("SO_Radhus_4", "House_Town_E_2I01", 3),
      ("SO_Lamellhus_3van", "ApartmentBuilding_USSR_5I01", 2), ("SO_Skola_Tegel", "MunicipalOffice_E_01_school", 1), ("SO_Kyrka_Landsort", "ChurchSmall_E_01", 1),
      ("SO_Lanthandel_01", "ShopModern_USSR_01_shop", 1), ("SO_Bensinstation_Mackapar", "FuelStation_E_01_V1", 1), ("SO_Station_01", "PubVillage_E_2L01_V1", 1),
      ("SO_Fabrik", "FactoryHall_E_01", 1), ("SO_Ladugard_01", "Barn_E_01", 2), ("SO_Maskinhall_Falu", "Warehouse_01", 1), ("SO_Vattentorn_Tegel", "WaterTower_USSR_02_tall", 1),
      ("SO_Garage_Vit", "Garage_E_01", 4), ("SO_Friggebod_Falu", "Shed_02_square", 4), ("SO_Forrad_Falu", "Shed_02_small", 4), ("SO_Vedbod_Falu", "Shed_03", 3)]
SMA = [("SO_Brevlada_01_Svart", "Mailbox_02", 14), ("SO_Telefonkiosk_01", "PhoneBooth_E_01", 2), ("SO_Busskur_Glas_01", "BusShed_E_01_blue", 2), ("SO_Flaggstang_Flagga", "FlagPole_02_V1", 5),
       ("SO_Atervinningsstation_01", "GarbageContainer_01", 2), ("SO_Lekplats_01", "PlaygroundSwing_01", 1), ("SO_Anslagstavla_Tatort_01", "NoticeBoardCork_01", 2)]
# mäts ett och ett, nio av varje
ENSKILT = [a for a, _, _ in BY] + ["SO_Vattentorn_Svamp", "SO_Sjobod_01", "SO_Bathus_01", "SO_Lekplats_01", "SO_Atervinningsstation_01", "SO_Perrong_20m", "SO_Korvkiosk_01",
                                   "House_Village_E_1I04t_red", "FarmHouse_E_1L01", "House_Town_E_2I01", "ApartmentBuilding_USSR_5I01", "MunicipalOffice_E_01_school", "FactoryHall_E_01"]
RADER = [(8, 164.5), (52, -15.5), (100, 164.5), (150, -15.5)]      # (q, vridning): fronten mot gatan mellan raderna


def resurser():
    ut = {}
    for p, g in rdb.parse_rdb(wb.Install().game_addons / "data/resourceDatabase.rdb").items():
        if p.endswith(".et") and p.lower().startswith("prefabs/"):
            ut.setdefault(p.rsplit("/", 1)[1][:-3].lower(), f"{{{g}}}{p}")
    hus, delar, saknar = U.G.poster()
    for p in hus + delar + saknar:
        if p.get("guid"):
            ut[p["namn"].lower()] = p["resurs"]
    return ut


def lada(res):
    return U.totalbox(res.split("}")[1]) or (-5, 0, -5, 5, 5, 5)


def plan():
    """-> (platser [(vårt, spelets, x, y, z, yaw)], fel)"""
    R, fel = resurser(), []
    for a, b, _ in BY + SMA:
        fel += [f"finns inte: {n}" for n in (a, b) if n.lower() not in R]
    fel += [f"finns inte: {n}" for n in ENSKILT if n.lower() not in R]
    if fel:
        return R, [], fel
    slump, lista = random.Random(5), [(a, b) for a, b, n in BY for _ in range(n)]
    slump.shuffle(lista)
    fyllt, platser = [15.0] * len(RADER), []
    for a, b in lista:
        la, lb = lada(R[a.lower()]), lada(R[b.lower()])
        bredd = max(la[3] - la[0], lb[3] - lb[0], 6)
        i = min(range(len(RADER)), key=lambda k: fyllt[k])
        q, yaw = RADER[i]
        s = fyllt[i] + bredd / 2 + 6
        fyllt[i] += bredd + 12
        x, z = U.varld(s, q)
        platser.append((a, b, x, U.mark(x, z), z, yaw % 360))
    for a, b, n in SMA:
        for k in range(n):
            s, q = slump.uniform(15, max(fyllt) - 15), slump.choice((27, 33, 121, 127))
            x, z = U.varld(s, q)
            platser.append((a, b, x, U.mark(x, z), z, slump.choice((74.5, 164.5, 254.5, 344.5))))
    if max(fyllt) > 660:
        fel.append(f"byn är för lång: {max(fyllt):.0f} m")
    return R, platser, fel


def kameror(platser):
    """Ute: två översikter och fyra i ögonhöjd. Inne: hus med samma stomme i båda byarna."""
    lang = max(U.till_sq([(p[2], p[4])])[0][0] for p in platser)
    ut = []

    def k(namn, s, q, h, s2, q2, h2):
        (x, z), (x2, z2) = U.varld(s, q), U.varld(s2, q2)
        y, y2 = U.mark(x, z) + h, U.mark(x2, z2) + h2
        ut.append((namn, (x, y, z), (x2 - x, y2 - y, z2 - z)))
    k("oversikt_vast", -60, 80, 45, lang * .5, 80, 0)
    k("oversikt_syd", lang * .5, -190, 60, lang * .5, 80, 0)
    k("gata_vast", 5, 30, 1.8, 200, 32, 2)
    k("gata_mitt", lang * .5, 30, 1.8, lang * .5 + 200, 34, 3)
    k("gata_norr", lang * .4, 125, 1.8, lang * .4 + 200, 123, 3)
    k("gata_ost", lang - 5, 125, 1.8, lang - 200, 123, 2)
    inne = {"SO_Villa60_TegelRod": (-0.6, 1.9, 0.5, 0.6, -0.3, 0.75), "SO_Villa60_PanelGul": (-0.6, 1.8, -3.9, 0.25, -0.45, 0.9)}
    for n, (a, b, c, dx, dy, dz) in inne.items():
        p = next(p for p in platser if p[0] == n)
        t = math.radians(p[5])
        rot = lambda u, w: (u * math.cos(t) + w * math.sin(t), -u * math.sin(t) + w * math.cos(t))     # noqa: B023,E731
        (ox, oz), (rx, rz) = rot(a, c), rot(dx, dz)
        ut.append((f"inne_{n[3:]}", (p[2] + ox, p[3] + b, p[4] + oz), (rx, dy, rz)))
    return ut


def program(R, platser, ordning, enskilt):
    kam, L = kameror(platser), []
    lada_ = "1000 -20 2450 2100 200 3250"
    f = lambda t: " ".join(f"{v:.3f}" for v in t)                        # noqa: E731

    def runda(namn, bild):
        for n, pos, rikt in kam:
            L.append(f"K {f(pos)} {f(rikt)}")
            L.extend(["W 4000", f"M {namn}/{n} 3000"] + ([f"B {namn}_{n}"] if bild else []))
    n0 = kam[0]
    L.extend([f"K {f(n0[1])} {f(n0[2])}", "W 6000", f"T tom {lada_}"])
    runda("tom", False)
    for namn in ordning:
        i = 0 if namn == "var" else 1
        L.append(f"K {f(n0[1])} {f(n0[2])}")
        L.extend(f"S {R[p[i].lower()]} {p[2]:.3f} {p[3]:.3f} {p[4]:.3f} {p[5]:.1f}" for p in platser)
        L.append("W 8000")
        runda(namn, True)
        L.extend([f"T {namn} {lada_}", "D", f"T efter_{namn} {lada_}"])
    if enskilt:
        (x, z), (x2, z2) = U.varld(180, 30), U.varld(300, 32)
        L.append(f"K {x:.2f} {U.mark(x, z) + 12:.2f} {z:.2f} {x2 - x:.2f} -14 {z2 - z:.2f}")
        L.extend(["W 4000", "M en/tom 3000"])
        for j, n in enumerate(enskilt):
            for a in range(3):
                for b in range(3):
                    X, Z = U.varld(235 + a * 62, -10 + b * 42)
                    L.append(f"S {R[n.lower()]} {X:.3f} {U.mark(X, Z):.3f} {Z:.3f} 344.5")
            L.extend(["W 3500", f"M en/{n} 2000", f"T en/{n} {lada_}", "D"])
            if j % 10 == 9:
                L.extend(["W 1000", f"M en/tom{j} 2000"])
    return L


def ensamma(R):
    """Nio av varje objekt och dess motsvarighet i spelet, ett slag i taget, med nollmätning före varje."""
    lada_ = "1000 -20 2450 2100 200 3250"
    (x, z), (x2, z2) = U.varld(180, 30), U.varld(300, 32)
    L = [f"K {x:.2f} {U.mark(x, z) + 12:.2f} {z:.2f} {x2 - x:.2f} -14 {z2 - z:.2f}", "W 8000", f"G {lada_}", f"T tom {lada_}"]
    namn = list(dict.fromkeys([n for a, b, _ in BY for n in (a, b)] + ENSKILT))
    for n in namn:
        L.append(f"M noll/{n} 1500")
        for a in range(3):
            for b in range(3):
                X, Z = U.varld(235 + a * 62, -10 + b * 42)
                L.append(f"S {R[n.lower()]} {X:.3f} {U.mark(X, Z):.3f} {Z:.3f} 344.5")
        L.extend(["W 3500", f"M en/{n} 2000", f"T en/{n} {lada_}", "D"])
    return L + ["M noll/slut 1500", f"T slut {lada_}"]


def tid(L):
    t = 20000
    for r in L:
        v = r.split()
        t += {"W": lambda: int(v[1]), "M": lambda: int(v[2]), "D": lambda: 2500, "T": lambda: 700, "B": lambda: 900, "S": lambda: 60}.get(v[0], lambda: 0)()
    return t / 1000


def minne(pid):
    import psutil
    m = psutil.Process(pid).memory_info()
    g = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    return dict(privat_mb=round(m.private / 1048576), arbets_mb=round(m.rss / 1048576), gpu_mb=int(g) if g.isdigit() else None)


def start(nr, L):
    import capture as cap
    ta = TMP / "addons/SO_Prestanda"
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text(f'GameProject {{\n ID "SO_Prestanda"\n GUID "{ADDON}"\n TITLE "Prestanda"\n Dependencies {{\n  "58D0FB3206B6F859"\n }}\n}}\n', encoding="utf-8", newline="\n")
    shutil.copyfile(HERE / "SO_PrestandaGame.c", ta / "Scripts/Game/SO_PrestandaGame.c")
    fil, work = TMP / "prestanda.txt", TMP / f"play{nr}"
    fil.write_text("\n".join(L) + "\n", encoding="ascii", newline="\n")
    r = subprocess.run([sys.executable, str(KIT / "wb.py"), "run", "--plugin", "SO_SpeltestPlugin", "--source", str(ROOT / "tools/speltest/SO_SpeltestPlugin.c"), "--project", str(ROOT / "mod/SkandinaviskaObjekt"),
                        "--world", U.GM, "--input", str(fil), "--work", str(work), "--tag", "[SO]", "--session", SESSION, "--timeout", "600", "--stay-open", "--dep", ADDON, "--addons-dir", str(ta.parent)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    print(r.stdout[-1500:], flush=True)
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m:
        return False
    pid, last, klar, t0 = int(m[1]), 0, False, time.time()
    shots, mem = TMP / f"shots{nr}", {}
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir(parents=True)
    log = sorted((work / "profile/logs").glob("logs_*"))[-1] / "console.log"
    try:
        while not klar and time.time() - t0 < tid(L) * 1.6 + 120 and wb.pid_alive(pid):
            text = log.read_text(encoding="utf-8", errors="replace")
            rader = text.splitlines()
            rader = rader if text.endswith("\n") else rader[:-1]
            for ln in rader[last:]:
                if "[SO] PR done" in ln:
                    klar = True
                elif s := re.search(r"\[SO\] PR antal (\S+)", ln):
                    mem[s[1]] = minne(pid)
                elif s := re.search(r"\[SO\] PR shot (\S+?)'?$", ln):
                    al = wb.windows(pid)
                    hw = [x for x, n in al if n.startswith("World Editor")] or [x for x, _ in al]
                    if hw:
                        cap.grab(hw[0], shots / f"{s[1]}.png")
                elif "SCRIPT    (E)" in ln or "PR saknas" in ln or "PR gick_ej" in ln or "kamera saknas" in ln:
                    print("LOG", ln[-240:], flush=True)
            last = len(rader)
            if time.time() - t0 > 90 and "[SO] PR start" not in text:
                print("mätskriptet startade inte, avbryter", flush=True)
                break
            time.sleep(.2)
        shutil.copyfile(log, TMP / f"logg{nr}.log")
        (TMP / f"minne{nr}.json").write_text(json.dumps(mem, indent=1))
    finally:
        if wb.pid_alive(pid):                                            # bara den Workbench som det här steget startade
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            while wb.pid_alive(pid):
                time.sleep(1)
    print(f"START {nr}: {'klar' if klar else 'AVBRUTEN'} {time.time() - t0:.0f} s", flush=True)
    return klar


def kor(bara_ensamma=False):
    R, platser, fel = plan()
    if fel:
        sys.exit("\n".join(fel))
    P = [ensamma(R)] if bara_ensamma else [program(R, platser, ("spel", "var"), []), program(R, platser, ("var", "spel"), [])]
    import run_utstallning as RU
    RU.SESSION = SESSION
    while not RU.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            ok = []
            for i, L in enumerate(P):
                ok.append(start(3 if bara_ensamma else i + 1, L))
                if not ok[-1]:
                    break
    finally:
        RU.lamna_kon()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
    if not ok[0]:
        return
    print("OK" if all(ok) else "INTE KLAR", ok)
    if bara_ensamma:
        ensamrapport()
    else:
        rapport()


def rapport():
    """Varje by ur den start där den mättes först, på ren mark, mot samma starts tomma plats."""
    mat, ant, mem = {}, {}, {}
    for nr in (1, 2):
        for ln in (TMP / f"logg{nr}.log").read_text(encoding="utf-8", errors="replace").splitlines():
            if m := re.search(r"PR (mat|antal) (\S+) (.*)", ln):
                v = m[3].strip("' ").split()
                (mat if m[1] == "mat" else ant)[nr, m[2]] = {v[i]: float(v[i + 1]) for i in range(0, len(v) - 1, 2)}
        mem[nr] = json.loads((TMP / f"minne{nr}.json").read_text())
    par = (("spel", 1), ("var", 2))
    ut = ["# Prestandatest: vår by mot spelets egen by", "", "Arlands flygfält, 84 föremål per by varav 56 hus. Workbench i spelläge, värden i ms per bild. Byn minus tom plats i samma start.", "",
          "| Kamera | spelets by | vår by | spelets fps | vår fps |", "|---|---|---|---|---|"]
    for k in [k[1][4:] for k in mat if k[0] == 1 and k[1].startswith("tom/")]:
        d = [mat[n, f"{b}/{k}"]["bild"] - mat[n, f"tom/{k}"]["bild"] for b, n in par]
        ut.append(f"| {k} | +{d[0]:.2f} | +{d[1]:.2f} | " + " | ".join(f"{mat[n, f'{b}/{k}']['fps']:.0f}" for b, n in par) + " |")
    ut += ["", "| Ökning mot tom plats | spelets by | vår by |", "|---|---|---|",
           "| entiteter | " + " | ".join(f"{ant[n, b]['entiteter'] - ant[n, 'tom']['entiteter']:.0f}" for b, n in par) + " |"]
    ut += [f"| {t_} (MB) | " + " | ".join(str(mem[n][b][f] - mem[n]["tom"][f]) for b, n in par) + " |" for t_, f in (("minne", "privat_mb"), ("grafikminne", "gpu_mb"))]
    UT.mkdir(exist_ok=True)
    (UT / "rapport.md").write_text("\n".join(ut) + "\n", encoding="utf-8")
    print("\n".join(ut))


def ensamrapport():
    mat, ant, ordn = {}, {}, []
    for ln in (TMP / "logg3.log").read_text(encoding="utf-8", errors="replace").splitlines():
        if m := re.search(r"PR (mat|antal) (\S+) (.*)", ln):
            v = m[3].strip("' ").split()
            (mat if m[1] == "mat" else ant)[m[2]] = {v[i]: float(v[i + 1]) for i in range(0, len(v) - 1, 2)}
            if m[2].startswith("noll/"):
                ordn.append(m[2])
    kost, rest = {}, []
    for k in mat:
        if k.startswith("en/"):
            i = ordn.index("noll/" + k[3:])
            fore, efter = mat[ordn[i]], mat[ordn[i + 1]]
            kost[k[3:]] = [mat[k][f] - (fore[f] + efter[f]) / 2 for f in ("bild", "rita")] + [abs(fore["bild"] - efter["bild"])]
    print("nollmätningar, bild ms:", [mat[k]["bild"] for k in ordn])
    print("entiteter tom/slut:", ant.get("tom", {}).get("entiteter"), ant.get("slut", {}).get("entiteter"))
    mot = {a: b for a, b, _ in BY}
    ut = ["", "## Objekt för objekt", "", "Nio av varje i bild, ms per bild utöver tom plats (medel av nollmätningen före och efter).", "", "| Objekt | bild ms | rita ms | nollans drift | spelets motsvarighet | dess bild ms |", "|---|---|---|---|---|---|"]
    for n, (b, r, d) in sorted(kost.items(), key=lambda x: -x[1][0]):
        m = mot.get(n)
        ut.append(f"| {n} | {b:.2f} | {r:.2f} | {d:.2f} | {m or ''} | {f'{kost[m][0]:.2f}' if m in kost else ''} |")
    (UT / "ensamma.md").write_text("\n".join(ut) + "\n", encoding="utf-8")
    print("\n".join(ut))


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if c == "plan":
        R, platser, fel = plan()
        print("ensamma:", round(tid(ensamma(R)) / 60, 1), "min") if not fel else None
        print("\n".join(fel) or f"KONTROLL OK: {len(platser)} föremål per by, {sum(n for *_, n in BY)} hus")
        if not fel:
            P = [program(R, platser, ("spel", "var"), []), program(R, platser, ("var", "spel"), [])]
            print("längd", round(max(U.till_sq([(p[2], p[4])])[0][0] for p in platser)), "m, tid i spelet", [round(tid(p) / 60, 1) for p in P], "min")
            sys.path.insert(0, str(HERE))
            import tyngd
            for i, n in ((1, "spelets"), (0, "vår")):
                r = [tyngd.rakna(R[p[i].lower()].split("}")[1]) for p in platser]
                print(n, "by: delar", sum(x["delar"] for x in r), "trianglar nära", sum(x["tri0"] for x in r), "långt bort", sum(x["sist"] for x in r), "ljus", sum(x["ljus"] for x in r))
    else:
        {"ensamma": lambda: kor(True), "ensamrapport": ensamrapport, "kor": kor, "rapport": rapport}[c]()
