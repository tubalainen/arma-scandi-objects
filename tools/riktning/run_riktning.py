r"""Vridningen 2026-12-26: hela Workbench-turen under ETT lås (könamn nordic-riktning).

    python tools\riktning\run_riktning.py pilfore,sattin,import,pilefter,...      väntar på sin tur
    python tools\riktning\run_riktning.py nu tabell                                utan Workbench
pilfore/pilefter  Systembolaget, CIPCA, stationen och sjöboden med Game Masters egen riktningspil i samma läge som huset -> .tmp\riktning\fore|efter
sattin            EN gång: vrider moddens prefabs, modeller, världslager, speltestfiler och måttlistor. Originalen sparas i .tmp\riktning\fore\mod
import            bygger om de vridna modellerna
matning           mäter mått, golv och dörrar på nytt, skriver objektlistan
sedan gmkopia, gmbilder, gmspel, gminstall, test, sextest, cell, dorrar, provpack"""
import json, math, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; KIT = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(HERE), str(KIT), str(ROOT / "tools/objektlista"), str(ROOT / "tools/gm"), str(ROOT / "tools/sexhus"), str(ROOT / "tools/speltest")]
import wb, riktning as R, fbx  # noqa: E401,E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION = os.environ["SO_SLOT"] = "nordic-riktning"
WBQ, TMP, MOD, PY = Path("Q:/Claude/wb"), ROOT / ".tmp/riktning", ROOT / "mod/SkandinaviskaObjekt", sys.executable
FORE, KLAR = TMP / "fore/mod", TMP / "satt_in.klar"
PILGUID, PILVARLD = "5A07E57A11D1DAE0", "{5A07E57A11D1DAE1}Worlds/SO_Pil.ent"
FAB = [MOD / "Prefabs/Structures/Industrial/Nordic/Fabrik/SO_Fabrik.et", MOD / "PrefabsEditable/Auto/Structures/Industrial/Nordic/Fabrik/E_SO_Fabrik.et"]      # en annan tråds filer, får inte ändras härifrån
HUS = [*R.HUS, "SO_Vedbod_Falu"]


def run(args, vis=2500):
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:5])[:200], flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-vis:], r.stderr[-1500:], "exit", r.returncode, flush=True); return r


def must(args, vis=2500):
    r = run(args, vis)
    if r.returncode:
        raise RuntimeError("steget misslyckades")
    return r


def skriv(p, t):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8", newline="\n")


def ref(n):
    p = next((MOD / "Prefabs").rglob(n + ".et"))
    return re.search(r'Name "([^"]+)"', p.with_name(p.name + ".meta").read_text(encoding="utf-8"))[1]


PILHUS = (("SO_Systembolaget_01", 13.5), ("SO_Lanthandel_01", 16.0), ("SO_Station_01", 25.0), ("SO_Sjobod_01", 7.5))


def pil(ut, omg=(PILHUS,), bara_fram=False):
    """Husen med yaw 0 och spelets pil (DirIndicator.et) i samma läge och storlek som Game Master ger den. Kameran står på pilens sida (+Z).
    En värld per omgång (fyra platser), allt i en enda Workbench-start."""
    import run_gm
    _, g = run_gm.matt(); mark = lambda x: g[min(g, key=lambda k: abs(k - x))]; ta = TMP / "addons/SO_Pil"; shutil.rmtree(ta, ignore_errors=True); S = []  # noqa: E731
    skriv(ta / "addon.gproj", f'GameProject {{\n ID "SO_Pil"\n GUID "{PILGUID}"\n TITLE "Pil"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    kl = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    forsta = None
    for nr, hus in enumerate(omg):
        fil = f"SO_Pil{nr or ''}"; varld = f"{{{int(PILVARLD[1:17], 16) + nr:016X}}}Worlds/{fil}.ent"; forsta = forsta or varld; lager = ""
        for x, (n, s) in zip(run_gm.SPOTS, hus):
            z = run_gm.Z; kl_, rel = klass(n); lager += f'{kl_} {n}_PIL : "{ref(n)}" {{\n coords {x} {0 if rel else round(mark(x), 3)} {z}\n}}\nGenericEntity {n}_DIR : "{{D069012A8D323243}}Prefabs/Editor/Common/DirIndicator.et" {{\n coords {x} {mark(x) + .25:.3f} {z}\n scale {s}\n}}\n'
            for v, p in (("pilens_sida", (.75 * s, 1.0 * s, 2.3 * s)), ("uppifran", (.02, 3.3 * s, -.6 * s)), ("andra_sidan", (-.75 * s, 1.0 * s, -2.3 * s)), ("gavel", (2.4 * s, .45 * s, 0))):
                if (bara_fram and v != "pilens_sida" and "Vedbod" not in n) or (v == "gavel" and "Vedbod" not in n):
                    continue
                d = (-p[0], min(2, s / 2) - p[1], -p[2]); L = math.sqrt(sum(q * q for q in d))
                S.append(f"{n}__{v}|{x + p[0]:.2f} {mark(x) + p[1]:.2f} {z + p[2]:.2f}|" + " ".join(f"{q / L:.4f}" for q in d) + (f"|{varld}" if len(omg) > 1 else ""))
        skriv(ta / f"Worlds/{fil}.ent", 'SubScene {\n Parent "{C7DC72AF0AE17724}worlds/Arland/EmptyArland.ent"\n}\n'); skriv(ta / f"Worlds/{fil}.ent.meta", f'MetaFileClass {{\n Name "{varld}"\n Configurations {{\n{kl} }}\n}}\n')
        skriv(ta / f"Worlds/{fil}_Layers/default.layer", lager)
    skriv(TMP / "pil_shots.txt", "\n".join(S) + "\n")
    # pil-addonet är projektet: modden är dess beroende och läses som den ligger på disk
    must([PY, KIT / "capture.py", "--project", ta, "--addons-dir", MOD.parent, "--world", forsta, "--shots", TMP / "pil_shots.txt", "--out-dir", TMP / ut, "--work", TMP / "cap_pil", "--session", SESSION, "--timeout", "900", "--settle-next", "2"])


def klass(n):
    """Rotens klass och om y räknas från marken, ur Game Master-listan."""
    return next((d[2], d[3] == "1") for d in (r.split("|") for r in (ROOT / "tools/gm/matt.txt").read_text(encoding="utf-8").splitlines()) if d[0] == "M" and d[1].endswith(f"/{n}.et"))


def pilalla():
    """Alla vridna objekt med pilen, sedda från pilens sida, och vedboden från alla håll."""
    import json  # noqa: E401
    V = [(o["namn"], round(max(1.3, 1.15 * max(math.hypot(o[a][0], o[a][2]) for a in ("mins", "maxs"))), 2)) for o in json.loads((ROOT / "objektlista/riktning.json").read_text(encoding="utf-8"))["objekt"] if o["namn"] not in dict(PILHUS)]
    V += [("SO_Butik_Fruktdisk_B", 1.6), ("SO_Butik_Gavel_Falukorv", 1.4), ("SO_Butik_Gavel_Glass", 1.4)]          # osäkra i granskningen 2026-12-26
    pil("alla_bild", [V[i:i + 4] for i in range(0, len(V), 4)], True)


def _spara(p):
    b = FORE / p.relative_to(MOD) if MOD in p.parents else FORE.parent / "ovrigt" / p.relative_to(ROOT)
    if b.exists():
        raise RuntimeError(f"{b} finns redan: vridningen är redan gjord?")
    b.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, b)


def sattin():
    if KLAR.exists():
        raise RuntimeError("redan gjort, vrider inte två gånger")
    andra = {}                                                          # räkna fram allt först, skriv sedan
    for p in sorted((MOD / "Prefabs").rglob("*.et")):
        t = p.read_bytes().decode("utf-8"); crlf = "\r\n" in t; n = R.prefab(p.relative_to(MOD).as_posix(), t.replace("\r\n", "\n"))
        if n != t.replace("\r\n", "\n"):
            andra[p] = (n.replace("\n", "\r\n") if crlf else n).encode("utf-8")
    np_ = len(andra)
    for p in sorted((MOD / "Assets").rglob("*.fbx")):
        if g := R.grad_modell(p.stem):
            andra[p] = fbx.vrid(p.read_bytes(), g)
    nf = len(andra) - np_
    for rot, m, f in ((MOD / "Worlds", "*.layer", R.lager), (ROOT / "speltest", "*.txt", R.speltest)):
        for p in sorted(rot.rglob(m)):
            t = p.read_bytes().decode("utf-8"); crlf = "\r\n" in t; n = f(t.replace("\r\n", "\n"))
            if n != t.replace("\r\n", "\n"):
                andra[p] = (n.replace("\n", "\r\n") if crlf else n).encode("utf-8")
    p = ROOT / "speltest/sjobod.txt"; andra[p] = andra[p].replace("Lokal -z är vattensidan".encode(), "Lokal +z är vattensidan".encode())
    p = ROOT / "speltest/butik.txt"; andra[p] = andra[p].replace("x 5.5 z -6.85".encode(), "x -5.5 z 6.85".encode()).replace("x -3 z 6.85".encode(), "x 3 z -6.85".encode())
    p = ROOT / "speltest/proto.txt"; andra[p] = andra[p].replace("x -0.9, z -4.5".encode(), "x 0.9, z 4.5".encode())
    p = ROOT / "tools/gm/matt.txt"; ut = []
    for r in p.read_bytes().decode("utf-8", "surrogateescape").split("\n"):
        v = r.rstrip("\r").split("|"); g = R.grad(v[1].rsplit("/", 1)[-1][:-3]) if v[0] == "M" else 0
        if g:
            a, b = [float(q) for q in v[4].split()], [float(q) for q in v[5].split()]; h = [R.punkt(x, z, g) for x in (a[0], b[0]) for z in (a[2], b[2])]
            v[4], v[5] = (" ".join(f"{q:.4f}" for q in (f(c[0] for c in h), y, f(c[1] for c in h))) for f, y in ((min, a[1]), (max, b[1]))); r = "|".join(v)
        ut.append(r)
    andra[p] = "\n".join(ut).encode("utf-8", "surrogateescape"); andra[ROOT / "tools/gm/yaw.json"] = b"{}\n"
    p = ROOT / "tools/objektlista/katalog.py"; t = p.read_bytes().decode("utf-8")
    t, n = re.subn(r"front=180(?!, golv=None, lag_del)", "front=0", t); print("fronter", n)
    for a, b in (("vattensidan är -Z", "vattensidan är +Z"), ("Gatan ligger mot -Z och spåret mot +Z, så huset ska vridas efter spåret.", "Gatan ligger mot +Z och spåret mot -Z, så huset ska vridas efter spåret."),
                 ('front=270, anm="Framsidan är bomsidan: spåret kommer från -X."', 'front=0, anm="Framsidan är bomsidan: spåret kommer från +Z."')):
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    andra[p] = t.encode("utf-8")
    O = {q["namn"]: q for q in json.loads((ROOT / "objektlista/objekt.json").read_text(encoding="utf-8"))["objekt"]}; M = json.loads((ROOT / "tools/objektlista/matning.json").read_text(encoding="utf-8"))
    gm = {v[1].rsplit("/", 1)[-1][:-3]: v for v in (r.split("|") for r in (ROOT / "tools/gm/matt.txt").read_text(encoding="utf-8", errors="replace").splitlines()) if v[0] == "M"}
    if any(f in andra for f in FAB):
        raise RuntimeError("fabriken skulle ändras")
    for p in (ROOT / "tools/objektlista/matning.json", ROOT / "objektlista/objekt.json"):
        _spara(p)
    skriv(HERE / "fore.json", json.dumps({n: {"mins": (O.get(n) or {}).get("mins") or [float(q) for q in gm[n][4].split()], "maxs": (O.get(n) or {}).get("maxs") or [float(q) for q in gm[n][5].split()], "golv_m": (O.get(n) or {}).get("golv_m"), "dorrar": M.get(n, {}).get("dorrar", [])}
                                          for n in gm if R.grad(n) or n in R.BARA_BARN}, ensure_ascii=False, indent=1) + "\n")
    for p in andra:
        _spara(p)
    KLAR.write_text(time.strftime("%Y-%m-%d %H:%M:%S"), encoding="utf-8")
    for p, b in andra.items():
        p.write_bytes(b)
    for p in (MOD / "Assets").rglob("*.fbx"):                           # de gamla byggda modellerna sparas också
        if R.grad_modell(p.stem) and p.with_suffix(".xob").exists():
            shutil.copy2(p.with_suffix(".xob"), FORE / p.with_suffix(".xob").relative_to(MOD))
    print("prefabs", np_, "modeller", nf, "övriga filer", len(andra) - np_ - nf, flush=True)


def imp():
    M = [p for p in sorted((MOD / "Assets").rglob("*.fbx")) if R.grad_modell(p.stem)]; kvar = [p for p in M if (FORE / p.with_suffix(".xob").relative_to(MOD)).read_bytes() == p.with_suffix(".xob").read_bytes()]
    print(len(M), "modeller,", len(kvar), "att bygga", flush=True); stopp, t0 = threading.Event(), time.time()
    for p in kvar:
        os.utime(p)                                                    # nyare än .xob, annars byggs den inte

    def stampla():
        while not stopp.wait(2):
            for log in (TMP / "imp").rglob("console.log"):
                m = log.stat().st_mtime
                if m < t0 or time.time() - m < 6 or log.read_text(encoding="utf-8", errors="replace").count("Build successful") < len(kvar):
                    continue
                for x in (f.with_suffix(".xob") for f in kvar):
                    if x.exists() and x.stat().st_mtime < m:
                        os.utime(x)
    threading.Thread(target=stampla, daemon=True).start()
    try:
        if kvar:
            must([PY, KIT / "import_asset.py", "--project", MOD, *[a for m in kvar for a in ("--model", m)], "--work", TMP / "imp", "--session", SESSION, "--timeout", "1500"])
    finally:
        stopp.set()
    kolla()


def kolla():
    """De byggda modellernas mått mot originalens, vridna."""
    import gor_e
    G, fel = gor_e.G, []; F = {}
    gor_e.kalla(MOD); L = [p.with_suffix(".xob").relative_to(MOD).as_posix() for p in sorted((MOD / "Assets").rglob("*.fbx")) if R.grad_modell(p.stem)]; ny = {r: G.bounds(r) for r in L}
    gor_e.kalla(FORE); F = {r: G.bounds(r) for r in L}; gor_e.kalla(MOD)
    for r in L:
        a, g = F[r], R.grad_modell(Path(r).stem); h = [R.punkt(x, z, g) for x in (a[0], a[3]) for z in (a[2], a[5])]
        v = [min(q[0] for q in h), a[1], min(q[1] for q in h), max(q[0] for q in h), a[4], max(q[1] for q in h)]
        if max(abs(p - q) for p, q in zip(v, ny[r])) > .01:
            fel.append((Path(r).stem, [round(q, 2) for q in v], [round(q, 2) for q in ny[r]]))
    print("modellmått", len(L), "fel", len(fel), fel[:5], flush=True)
    if fel:
        raise RuntimeError("modellerna är inte rätt vridna")


def matning():
    import run_objektlista as O
    O.jobb()
    r = must([PY, KIT / "wb.py", "run", "--plugin", "SO_ObjektProbePlugin", "--source", ROOT / "tools/objektlista/SO_ObjektProbePlugin.c", "--project", MOD, "--world", O.WORLD, "--input", O.TMP / "objekt_probe.txt", "--work", O.TMP / "probe", "--tag", "[SO]", "--session", SESSION, "--timeout", "900"])
    O.OUT.write_bytes((O.TMP / "probe/profile/profile/objekt_probe_out.txt").read_bytes()); must([PY, ROOT / "tools/objektlista/run_objektlista.py", "tolka"]); tabell()


def tabell():
    must([PY, ROOT / "tools/objektlista/gen_objektlista.py"]); must([PY, HERE / "tabell.py"])


def gm(steg):
    fab = [p.read_bytes() for p in FAB]
    if "bilder" in steg:
        import tabell as T
        n = [r[0] for r in T.rader() if r[4] == "vriden"] + ["SO_Butik_Fruktdisk_B", "SO_Butik_Gavel_Falukorv", "SO_Butik_Gavel_Glass", "SO_House_Wooden_E_1I01_Falu", "SO_Forrad_Falu"]; os.environ["GM_BARA"] = ",".join(n)
    r = run([PY, ROOT / "tools/gm/run_gm.py", "nu", steg], 6000)
    for p, b in zip(FAB, fab):
        if p.read_bytes() != b:
            p.write_bytes(b); print("ÅTERSTÄLLD, rörs inte härifrån:", p.name, flush=True)
    if r.returncode or "STEG FEL" in r.stdout:
        raise RuntimeError("run_gm " + steg)


def _test(namn, varld, platser):
    import speltest
    speltest.PLATSER = platser; res = ROOT / "speltest/resultat.md"; gammal = res.read_bytes()

    def starta(plugin, kalla, indata, work, *extra):
        return run([PY, KIT / "wb.py", "run", "--plugin", plugin, "--source", kalla, "--project", MOD, "--world", varld, "--input", indata, "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "600", "--stay-open", *extra])
    ok = speltest.kor(starta, None); shutil.copyfile(res, TMP / f"resultat_{namn}.md"); shutil.copytree(speltest.TMP / "shots", TMP / f"speltest_{namn}", dirs_exist_ok=True)
    if namn != "alla":
        res.write_bytes(gammal)
    print((TMP / f"resultat_{namn}.md").read_text(encoding="utf-8")[:9000], flush=True)
    if not ok:
        raise RuntimeError("speltestet har anmärkningar")


def test():
    _test("alla", "{%s}Worlds/SO_Test_Utstallning.ent" % re.search(r'Name "\{(\w+)\}', (MOD / "Worlds/SO_Test_Utstallning.ent.meta").read_text(encoding="utf-8"))[1], ROOT / ".tmp/utstallning/platser.json")


def sextest():
    import run_sexhus as B
    _test("sexhus", B.VARLD, ROOT / ".tmp/sexhus/platser.json")


def cell():
    import run_celler as C
    C.SESSION = C.R.SESSION = SESSION; C.celltest()


def dorrar():
    import dorrar as D
    D.SESSION = D.R.SESSION = SESSION; D.mat(os.environ.get("DORR_HUS", "").split(",") if os.environ.get("DORR_HUS") else [h for h in HUS if "Skarmtak" not in h and "Carport" not in h and "Vedbod" not in h]); run([PY, ROOT / "tools/dorrar/bedom.py"], 6000)


sys.path[:0] = [str(ROOT / "tools/celler"), str(ROOT / "tools/dorrar")]
def publikpack():
    must([PY, ROOT / "tools/publicering/bygg_publik.py"])
    ut = ROOT / ".tmp/publik/SkandinaviskaObjekt"; must([PY, KIT / "wb.py", "pack", ut, ROOT / ".tmp/publik_packad/SkandinaviskaObjekt", "--session", SESSION])


def snabb(steg):
    import snabbslapp as F
    F.pack(must, SESSION) if steg == "pack" else getattr(F, steg)()


STEG = {"fabrikpack": lambda: snabb("pack"), "fabrikmp": lambda: snabb("mp"), "fabrikut": lambda: snabb("ut"), "vandamp": lambda: snabb("vandamp"), "vandaut": lambda: snabb("vandaut"), "publikpack": publikpack, "pilfore": lambda: pil("fore_bild"), "pilefter": lambda: pil("efter_bild"), "pilalla": pilalla, "sattin": sattin, "import": imp, "kolla": kolla, "matning": matning, "tabell": tabell, "gmkopia": lambda: gm("kopia,gen"), "gmbilder": lambda: gm("bilder,import,gen"),
        "gmspel": lambda: gm("spel"), "gminstall": lambda: gm("installera"), "test": test, "sextest": sextest, "cell": cell, "dorrar": dorrar,
        "check": lambda: must([PY, KIT / "wb.py", "check", "--project", MOD, "--session", SESSION]),
        "ljus": lambda: must([PY, ROOT / "tools/ljus/dampa.py", "kontroll"])}


def spelar():
    """Sant när användaren själv har spelet igång (testerna använder ArmaReforgerSteamDiag.exe)."""
    ut = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="replace").stdout.lower()
    return any(f'"{n}"' in ut for n in ("armareforgersteam.exe", "armareforger_be.exe", "armareforgerworkbenchsteam.exe"))


def min_tur():
    q = [l for l in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
    if not any(l.split("|")[0].strip() == SESSION for l in q):
        raise SystemExit("köraden är borta, avbryter")
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION


def kor(steg):
    for s in steg:
        t0 = time.time(); print(f"== {s} {time.strftime('%H:%M:%S')}", flush=True)
        try:
            STEG[s](); print(f"== {s}: OK, {time.time() - t0:.0f} s", flush=True)
        except Exception as ex:
            print(f"== {s}: FEL {ex!r}, {time.time() - t0:.0f} s", flush=True)
            if s in ("publikpack", "fabrikpack", "fabrikmp", "sattin", "import", "gmkopia", "gmspel"):
                return False
    return True


if __name__ == "__main__":
    if sys.argv[1] == "nu":
        raise SystemExit(0 if kor(sys.argv[2].split(",")) else 1)
    # "slot": håller låset och tar steg ur .tmp\riktning\steg.txt tills där står "slut", så att resultaten kan granskas mellan stegen i samma tur.
    # Pekar go.txt på någon annan, eller startar användaren spelet, släpps låset mellan två steg. Raden i kön står kvar och resten körs nästa tur.
    sf = TMP / "steg.txt"; gjort = 0; klar = False
    if len(sys.argv) > 1 and sys.argv[1] != "fortsatt":
        sf.write_text("\n".join(sys.argv[1:]) + "\n", encoding="utf-8")
    try:
        while not klar:
            while not min_tur() or spelar():
                time.sleep(5)
            print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
            with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
                tyst = time.time()
                while True:
                    L = sf.read_text(encoding="utf-8").split()
                    if time.time() - tyst > 900 or (len(L) > gjort and L[gjort] == "slut"):       # ingen ny rad på en kvart: klart
                        klar = True; break
                    if not min_tur() or spelar():
                        print("SPELET ELLER KÖN: släpper turen, nästa steg är", L[gjort:gjort + 1], flush=True); break
                    if len(L) > gjort:
                        # varje rad körs i en egen process, så att ändrade skript läses om
                        subprocess.run([PY, "-u", __file__, "nu", L[gjort]], cwd=ROOT); gjort += 1; tyst = time.time(); print("RADEN KLAR", gjort, flush=True)
                    time.sleep(1)
    finally:
        raw = (WBQ / "queue.txt").read_bytes().splitlines(keepends=True); (WBQ / "queue.txt").write_bytes(b"".join(r for r in raw if r.split(b"|")[0].strip() != SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
