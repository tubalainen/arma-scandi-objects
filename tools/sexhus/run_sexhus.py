r"""De sex husen: hela Workbench-turen under ETT lås (könamn nordic-sexhus). Bygget och de torra kontrollerna ska vara klara före.

    python tools\sexhus\run_sexhus.py mat,import,prefab,ljus,varld,bilder,test
varld   egen testvärld Worlds\SO_Test_Sexhus (delvärld av GM_Arland, undantas ur den publika modden): de sex husen på landningsbanan
bilder  .tmp\sexhus\shots; test = det samlade speltestet men bara dessa hus -> .tmp\sexhus\resultat.md"""
import json, math, os, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(HERE), str(KIT), str(ROOT / "tools/utstallning"), str(ROOT / "tools/speltest"), str(ROOT / "tools/riktning")]
import wb, data as D, affischer, riktning  # noqa: E401,E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION, WBQ, TMP, PY, MOD = "nordic-sexhus", Path(r"Q:\Claude\wb"), ROOT / ".tmp/sexhus", sys.executable, ROOT / "mod/SkandinaviskaObjekt"
VNAMN, VGUID = "SO_Test_Sexhus", "5A07E57A11D1DA90"
VARLD = f"{{{VGUID}}}Worlds/{VNAMN}.ent"
A, R = MOD / D.ASSET, MOD / "Assets/Props/Decorations/Rekvisita/Data"
MODELLER = [n for h in D.HUS for n in (h, h + "_Ruin")] + D.PROPS


def run(args):
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:5])[:200], flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3000:], r.stderr[-1500:], "exit", r.returncode, flush=True); return r


def must(args):
    if run(args).returncode:
        raise RuntimeError("steget misslyckades")


def inaktuell(k, b):
    return not b.exists() or b.stat().st_mtime < k.stat().st_mtime


def imp():
    mod = [A / f"{n}.fbx" for n in MODELLER]; tex = [A / f"Data/{f.name}" for f in (TMP / "in/Data").glob("*.tif")] + [R / f"SO_Affisch_{a}_BCR.tif" for a in affischer.A]
    mod = [m for m in mod if inaktuell(m, m.with_suffix(".xob"))]; tex = [t for t in tex if inaktuell(t, t.with_suffix(".edds"))]
    if not mod + tex:
        print("inget att importera"); return
    stopp, t0 = threading.Event(), time.time()

    def stampla():
        """Importen väntar på .xob yngre än starten, men de får en äldre tidsstämpel: stämpla om när alla är byggda och loggen är tyst."""
        while not stopp.wait(2):
            for log in (TMP / "imp").rglob("console.log"):
                m = log.stat().st_mtime
                if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(mod):
                    continue
                for x in (f.with_suffix(".xob") for f in mod):
                    if x.exists() and x.stat().st_mtime < m:
                        os.utime(x)
    threading.Thread(target=stampla, daemon=True).start()
    try:
        args = [PY, KIT / "import_asset.py", "--project", MOD]
        for t in tex:
            args += ["--texture", t]
        for m in mod:
            args += ["--model", m]
        must(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "1200"])
    finally:
        stopp.set()
    saknas = [f.name for f in mod if not f.with_suffix(".xob").exists()] + [t.name for t in tex if not t.with_suffix(".edds").exists()]
    if saknas:
        raise RuntimeError(f"saknas efter importen: {saknas}")


def varld():
    import utstallning as U
    P = json.loads((TMP / "prefabs.json").read_text()); g = U.Gata(); lager, plats, S = [], [], []
    for n, h in D.HUS.items():
        x, z, yaw, r = g.stall((-h["L"] / 2 - 3, -.4, -h["D"] / 2 - 4, h["L"] / 2 + 3, 8, h["D"] / 2 + 3), 180, 12.0); lo, hi = U.markspann(r); lyft = round(max(0, hi - U.mark(x, z) - .02), 3)
        lager.append(f'SCR_DestructibleBuildingEntity SO_S6_{n[3:]} : "{P["hus"][n]}" {{\n coords {x:.3f} {lyft} {z:.3f}\n angles 0 {yaw:.3f} 0\n}}\n')
        plats.append(dict(nr=len(plats) + 1, namn=n, kv="handel", x=x, z=z, y=lyft, rel=True, yaw=yaw, ruta=[float(v) for v in r])); y0 = U.mark(x, z) + lyft; t = math.radians(yaw); s = h["sida"]

        def bild(b, p, d):
            v = lambda q: (q[0] * math.cos(t) + q[2] * math.sin(t), q[1], -q[0] * math.sin(t) + q[2] * math.cos(t)); a, e = v((p[0] * s, *p[1:])), v((d[0] * s, *d[1:]))
            S.append(f"{n[3:]}_{b}|{x + a[0]:.2f} {y0 + a[1]:.2f} {z + a[2]:.2f}|{e[0]:.3f} {e[1]:.3f} {e[2]:.3f}")
        if h["typ"] == "butik":
            for q in (("fram", (-12, 2.8, -18), (.55, 0, .8)), ("entre", (9.5, 1.9, -14), (-.38, .06, .9)), ("bak", (-14, 4, 15), (.65, -.12, -.75)), ("i_butik", (7.8, 2.5, -5.2), (-.9, -.16, .42)), ("i_hyllor", (-1.2, 1.9, 1.8), (-.95, -.1, -.45)), ("i_kassa", (1.8, 1.9, 1.2), (.12, -.14, -1)),
                      ("i_ostvagg", (4.8, 1.9, -2.6), (1, -.02, .1)), ("i_lager", (-6.3, 1.9, 3.1), (.85, -.08, .5)), ("i_personal", (5.2, 1.9, 3.4), (-.85, -.12, .5)), ("i_wc", (6.0, 1.9, 5.3), (.8, -.25, -.35))):
                bild(*q)
        else:
            for q in (("fram", (-14, 3, -20), (.55, -.02, .8)), ("entre", (6.5, 1.9, -15), (-.42, .03, .9)), ("bak", (15, 4, 16), (-.65, -.12, -.75)), ("i_reception", (-3.6, 1.95, -5.9), (.55, -.08, .8)), ("i_disk", (3.6, 1.95, -.4), (-.9, -.12, -.35)), ("i_kontor", (-4.8, 2.0, -.5), (-.75, -.18, -.7)),
                      ("i_forhor", (4.6, 1.95, -.4), (.35, -.16, -1)), ("i_utrustning", (8.1, 1.95, -.4), (.4, -.12, -1)), ("i_omkladning", (-4.7, 1.95, 2.5), (-1, -.12, .55)), ("i_personal", (-3.8, 1.95, 2.5), (.85, -.12, .6)), ("i_arrest", (10.3, 1.95, 2.4), (-.4, -.2, 1)), ("i_korridor", (-10.2, 1.9, 1.0), (1, -.06, 0))):
                bild(*q)
    klasser = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")); W = MOD / "Worlds"
    U.skriv(W / f"{VNAMN}.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n'); U.skriv(W / f"{VNAMN}.ent.meta", f'MetaFileClass {{\n Name "{VARLD}"\n Configurations {{\n{klasser} }}\n}}\n'); U.skriv(W / f"{VNAMN}_Layers/default.layer", riktning.lager("".join(lager)))
    (TMP / "platser.json").write_text(json.dumps(plats), encoding="utf-8"); (TMP / "shots.txt").write_text("\n".join(S) + "\n", encoding="utf-8"); print(len(plats), "hus,", len(S), "bilder")


def bilder():
    f = TMP / "shots.txt"; bara = os.environ.get("BILD")
    if bara:
        import re
        f = TMP / "shots_bara.txt"; f.write_text("\n".join(r for r in (TMP / "shots.txt").read_text(encoding="utf-8").splitlines() if re.search(bara, r.split("|")[0])) + "\n", encoding="utf-8")
    must([PY, KIT / "capture.py", "--project", MOD, "--world", VARLD, "--shots", f, "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "900", "--settle-next", "2"])


def test():
    import speltest
    speltest.PLATSER = TMP / "platser.json"; res = ROOT / "speltest/resultat.md"; gammal = res.read_bytes() if res.exists() else None

    def starta(namn, kalla, indata, work, *extra):
        return run([PY, KIT / "wb.py", "run", "--plugin", namn, "--source", kalla, "--project", MOD, "--world", VARLD, "--input", indata, "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "600", "--stay-open", *extra])
    ok = speltest.kor(starta, None); shutil.copyfile(res, TMP / "resultat.md")
    if gammal is not None:
        res.write_bytes(gammal)                                     # det stora speltestets rapport rörs inte
    print((TMP / "resultat.md").read_text(encoding="utf-8")[:6000], flush=True)
    if not ok:
        raise RuntimeError("speltestet har anmärkningar")


NYA = r"SO_(Systembolaget|Alko_|Bolag_|Polis)|SO_Affisch_(" + "|".join(affischer.A) + ")[.]et"


def gmrader():
    """Objektlistan och måttraderna som Game Master-flikens bilder behöver (tools/gm/matt.txt), räknade ur modellerna."""
    must([PY, ROOT / "tools/objektlista/gen_objektlista.py"]); sys.path.insert(0, str(ROOT / "tools/gm"))
    import gm_objekt, gor_e
    gor_e.kalla(MOD); f = ROOT / "tools/gm/matt.txt"; t = f.read_text(encoding="utf-8"); nya = ""; lista, saknas = gm_objekt.lista(MOD)
    for o in lista:
        if o["res"] in t or not (o["namn"] in D.HUS or o["namn"] in D.PROPS or o["namn"][11:] in affischer.A):
            continue
        b = [-.297, -.421, 0, .297, .421, .001] if "_Affisch_" in o["namn"] else gor_e.G.bounds(gor_e.las(o["res"].split("}", 1)[1])["komp"]["MeshObject"]["Object"].partition("}")[2])
        hus = o["namn"] in D.HUS; nya += f'M|{o["res"]}|{"SCR_DestructibleBuildingEntity" if hus else "GenericEntity"}|{int(hus)}|' + " ".join(f"{v:.4f}" for v in b[:3]) + "|" + " ".join(f"{v:.4f}" for v in b[3:]) + "\n"
    if nya:
        f.write_text(t.rstrip("\n") + "\n" + nya, encoding="utf-8", newline="\n")
    print(nya.count("\n"), "nya måttrader;", len(lista), "i fliken;", saknas)


def gm(steg):
    os.environ["GM_SPEL"] = NYA
    r = run([PY, ROOT / "tools/gm/run_gm.py", "nu", steg])
    if r.returncode or "STEG FEL" in r.stdout:
        raise RuntimeError("run_gm " + steg)


STEG = {"gmrader": gmrader, "gmkopia": lambda: gm("kopia,gen"), "gmbilder": lambda: gm("bilder,import,gen"), "gmspel": lambda: gm("spel"), "gminstall": lambda: gm("installera"), "mat": lambda: must([PY, HERE / "gen.py", "--mat"]), "import": imp, "prefab": lambda: must([PY, HERE / "gen.py", "--prefab"]),
        "ljus": lambda: (must([PY, ROOT / "tools/ljus/dampa.py"]), must([PY, ROOT / "tools/ljus/dampa.py", "kontroll"])), "varld": varld, "bilder": bilder, "test": test}


def min_tur():
    q = [l for l in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
    if not any(l.split("|")[0].strip() == SESSION for l in q):
        raise SystemExit("köraden är borta, avbryter")
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION


if __name__ == "__main__":
    if sys.argv[1] == "torr":
        MOD = Path(os.environ["SEXHUS_MOD"]); varld(); raise SystemExit
    steg = sys.argv[1].split(","); assert all(s in STEG for s in steg)
    while not min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
            for s in steg:
                t0 = time.time()
                try:
                    STEG[s](); print(f"== {s}: OK, {time.time() - t0:.0f} s", flush=True)
                except Exception as ex:
                    print(f"== {s}: FEL {ex!r}, {time.time() - t0:.0f} s", flush=True)
                    if s != "bilder":
                        break
    finally:
        raw = (WBQ / "queue.txt").read_bytes().splitlines(keepends=True); (WBQ / "queue.txt").write_bytes(b"".join(r for r in raw if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
