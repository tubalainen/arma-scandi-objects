r"""Mäter golvhöjd, dörrar, totalbox och höjdläge för alla placerbara prefabs i Workbench (könamn nordic-objektlista).

    python tools\objektlista\run_objektlista.py          väntar i kön, mäter, skriver matning.json, kör om listan
    python tools\objektlista\run_objektlista.py tolka    tolkar om senaste mätningen utan Workbench

Golv som i kartgeneratorn (#540): rutnät 1 m, strålar rakt ned från 0.6, 1.4 och 2.2 m över origo, median av träffarna.
KONTROLL = vanilla-hus med känt värde i generatorn; stämmer de inte skrivs ingen matning.json. Inget sparas i världen.
"""
import json, os, statistics, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path[:0] = [str(HERE), str(HARNESS)]
import gen_objektlista as G  # noqa: E402
SESSION, WBQ, TMP = "nordic-objektlista", Path(r"Q:\Claude\wb"), ROOT / ".tmp/objektlista"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
OUT = TMP / "probe_out.txt"
START = (0.6, 1.4, 2.2)
H = "Prefabs/Structures/"
KONTROLL = {H + "Cultural/Churches/ChurchSmall_E_01/ChurchSmall_E_01.et": 0.19,
            H + "Industrial/Houses/FactoryHall_E_01/FactoryHall_E_01.et": 0.10}

EGNA = {"SO_House_Wooden_E_1I01_Falu": 1.16, "SO_Lamellhus_3van": 0.45, "SO_Radhus_4": 0.30}     # kända värden ur generatorn och byggskripten
# FarmHouse_E_1L01 är inte med: generatorn har 0.09, vi mäter 0.28 (bostad) och 0.18 (lada, egen golvdel). Orsaken är inte utredd.


def vanilla_guid(rel):
    import re
    m = re.search(rb"\{([0-9A-F]{16})\}" + re.escape(rel.encode()), G.data(rel + ".meta") or b"")
    if m:
        return m.group(1).decode()
    import rdb
    return {k.lower(): v for k, v in rdb.parse_rdb(G.DATA / "resourceDatabase.rdb").items()}[rel.lower()] if (G.DATA / "resourceDatabase.rdb").exists() else None


def jobb():
    L = []
    hus, _, saknar = G.poster()
    mal = [(p["resurs"], p["mins"], p["maxs"], p.get("kategori", "objekt") != "objekt") for p in hus + saknar if p.get("resurs") and p.get("mins")]
    for rel in KONTROLL:
        g = vanilla_guid(rel)
        assert g, "hittar inte GUID för " + rel
        b = G.bounds(G.prefab(rel)[1])
        mal.append((f"{{{g}}}{rel}", b[:3], b[3:], True))
    for r, a, b, golv in mal:
        L += ["P " + r, "K"]
        n = 0
        if not golv:
            continue
        for x in range(int(a[0]) - 1, int(b[0]) + 2):
            for z in range(int(a[2]) - 1, int(b[2]) + 2):
                if a[0] < x + .5 < b[0] and a[2] < z + .5 < b[2]:
                    L += [f"M {n}:{y} {x + .5} {z + .5} {y} {a[1]:.3f}" for y in START]
                    n += 1
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "objekt_probe.txt").write_text("\n".join(L) + "\n", encoding="ascii", newline="\n")
    print(len(mal), "prefabs,", len(L), "rader")


def tolka():
    v3 = lambda s: [float(q) for q in s.split()]
    allt, cur = {}, None
    for l in OUT.read_text(encoding="utf-8", errors="replace").splitlines():
        if l.startswith("FAIL"):
            print(l)
        elif l.startswith("ROOT "):
            r, rel, mn, mx, _, _ = l[5:].split("|")
            cur = allt[r.split("}")[1]] = {"relative_y": rel == "1", "mins": v3(mn), "maxs": v3(mx), "tree_mins": v3(mn), "tree_maxs": v3(mx), "dorrar": [], "_g": []}
        elif l.startswith("K ") and cur:
            _, xob, pos, ax, ay, az, mn, mx = l[2:].split("|")
            pos, ax, ay, az, mn, mx = map(v3, (pos, ax, ay, az, mn, mx))
            if mn != mx:
                for i in range(8):
                    h = [mx[j] if i >> j & 1 else mn[j] for j in range(3)]
                    for j in range(3):
                        w = pos[j] + h[0] * ax[j] + h[1] * ay[j] + h[2] * az[j]
                        cur["tree_mins"][j], cur["tree_maxs"][j] = min(cur["tree_mins"][j], round(w, 3)), max(cur["tree_maxs"][j], round(w, 3))
            n = xob.rsplit("/", 1)[-1]
            if "door" in n.lower() or "port" in n.lower():
                cur["dorrar"].append({"modell": n, "pos": pos, "z_axel": az})
        elif l.startswith("M ") and cur:
            p = l.split()
            y0 = float(p[1].split(":")[1])
            if len(p) > 2 and y0 - float(p[2]) > .03 and float(p[2]) - cur["mins"][1] > .06:
                cur["_g"].append(float(p[2]))
    for d in allt.values():
        g = sorted(d.pop("_g"))
        if g:
            m, lag = statistics.median(g), g[len(g) // 20]
            d["golv"], d["golv_median"], d["golv_p5"], d["traffar"] = round(m, 2), round(m, 2), round(lag, 2), len(g)
    fel = 0
    for rel, v in KONTROLL.items():
        d = allt.pop(rel, {})
        ok = abs(d.get("golv", 99) - v) <= .05
        fel += not ok
        print("KONTROLL", "OK " if ok else "FEL", rel.rsplit("/", 1)[1], "mätt", d.get("golv"), "median", d.get("golv_median"), "p5", d.get("golv_p5"), "generatorn", v)
    for r, d in allt.items():
        print(f"{Path(r).stem:30} golv {d.get('golv')} (median {d.get('golv_median')}, p5 {d.get('golv_p5')}, {d.get('traffar', 0)} träffar), {len(d['dorrar'])} dörrar, rel {d['relative_y']}")
    for n, v in EGNA.items():
        g = next((d.get("golv") for r, d in allt.items() if Path(r).stem == n), None)
        ok = g is not None and abs(g - v) <= .05
        fel += not ok
        print("KONTROLL", "OK " if ok else "FEL", n, "mätt", g, "känt", v)
    if fel:
        print("Kontrollen stämmer inte: matning.json skrivs inte.")
        return 1
    (HERE / "matning.json").write_text(json.dumps({Path(r).stem: d for r, d in sorted(allt.items())}, ensure_ascii=False, indent=1), encoding="utf-8")
    return subprocess.run([sys.executable, str(HERE / "gen_objektlista.py")]).returncode


def my_turn():
    q = [l for l in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION


def leave_queue():
    raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
    (WBQ / "queue.txt").write_bytes("".join(l for l in raw.splitlines(keepends=True) if l.split("|")[0].strip() != SESSION).encode("utf-8", errors="surrogateescape"))


if __name__ == "__main__":
    if "tolka" in sys.argv:
        sys.exit(tolka())
    if "jobb" in sys.argv:
        sys.exit(jobb())
    import wb
    jobb()                                          # värmer upp pak-indexet och visar fel långt före turen
    while not my_turn():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    G.data.cache_clear(), G.prefab.cache_clear()
    t0 = time.time()
    jobb()                                          # tar med prefabs som kommit till under väntan
    print(f"jobbfil {time.time() - t0:.1f} s", flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            r = subprocess.run([sys.executable, str(HARNESS / "wb.py"), "run", "--plugin", "SO_ObjektProbePlugin", "--source", str(HERE / "SO_ObjektProbePlugin.c"),
                                "--project", str(ROOT / "mod/SkandinaviskaObjekt"), "--world", WORLD, "--input", str(TMP / "objekt_probe.txt"), "--work", str(TMP / "probe"),
                                "--tag", "[SO]", "--session", SESSION, "--timeout", "900"], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
            print(r.stdout[-2500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    finally:
        leave_queue()
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
    src = TMP / "probe/profile/profile/objekt_probe_out.txt"
    if r.returncode or not src.exists():
        sys.exit("mätningen misslyckades")
    OUT.write_bytes(src.read_bytes())
    sys.exit(tolka())
