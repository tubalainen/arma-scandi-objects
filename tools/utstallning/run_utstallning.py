r"""Utställningen: hela Workbench-slotten under ETT lås (könamn nordic-utstallning).

    python tools\utstallning\run_utstallning.py [matt,varld,kolla,bilder,test,gmflik,spela]
Väntar tills raden är först i kön OCH go.txt nämner den. Steg:
  matt    murens yta och bordets höjd -> matt.json (hoppas över om filen finns)
  varld   räknar om allt med det som finns i modden nu och lägger världen i modden
  kolla   öppnar världen, jämför varje objekt med uträkningen (finns, rätt plats, rätt höjd) -> .tmp\utstallning\kolla.txt
  bilder  bilder längs gatan, på tavelväggen och vid stranden -> .tmp\utstallning\shots
  fastbilder  bara bilder av exempelfastigheterna -> .tmp\utstallning\shots_f
  test    samlat speltest av alla hus med testfil (tools\speltest) -> speltest\resultat.md; "testalla" tar även redan godkända
  gmflik  GM-flikens eget speltest (tools\gm\run_gm.py nu spel) på dess privata kopia, om den turen är klar
  installera  lägger GM-fliken i modden (run_gm.py nu installera), bara om gmflik blev godkänt i samma tur
  spela   startar Game Master från gatans västra ände och lämnar Workbench öppet med låset; bara fel i varld och kolla hindrar
--namn nordic-speltestprov: samma steg under en egen kort rad i kön (matt,varld,kolla,test), utan att röra den stora turen.
Stegen körs i ett svep. Ingen väntan efteråt: låset släpps direkt och allt granskas utanför slotten.
"""
import json, math, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HARNESS = ROOT.parent / "workbench-api-baseline/tools"
sys.path[:0] = [str(HERE), str(HARNESS)]
import wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION, WBQ, TMP, PY = "nordic-utstallning", Path(r"Q:\Claude\wb"), ROOT / ".tmp/utstallning", sys.executable
PROJECT = ROOT / "mod/SkandinaviskaObjekt"
VARLD, GMTEST = "{5A07E57A11D1DA7A}Worlds/SO_Test_Utstallning.ent", "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"
FEL = []                                          # steg som inte blev godkända i den här turen
GMFLIK = []                                       # godkänt resultat från flikens test i den här turen


def run(args):
    print(">>", time.strftime("%H:%M:%S"), " ".join(str(a) for a in args[1:4]), flush=True)
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True)
    print(r.stdout[-3500:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r


def plugin(namn, kalla, varld, work, *extra):
    return run([PY, HARNESS / "wb.py", "run", "--plugin", namn, "--source", kalla, "--project", PROJECT, "--world", varld, "--work", TMP / work,
                "--tag", "[SO]", "--tag", "[WBB]", "--session", SESSION, "--timeout", "600", *extra])


def matt():
    if (HERE / "matt.json").exists():
        return True
    import arland  # noqa: F401  (lägger sökvägarna)
    from utstallning import BORD, VAGG
    L = ["P " + VAGG] + [f"R v{i} {x} {y} 1 {x} {y} 0" for i, (x, y) in enumerate((x, y) for x in (.6, .85, 1.5, 2.15, 2.4) for y in (1.2, 1.6, 2.0))]
    L += ["P " + BORD] + [f"M b{i} {x} 0 2 0.1" for i, x in enumerate((-.45, 0, .45))]
    (TMP / "objekt_probe.txt").write_text("\n".join(L) + "\n", encoding="ascii", newline="\n")
    plugin("SO_ObjektProbePlugin", ROOT / "tools/objektlista/SO_ObjektProbePlugin.c", GMTEST, "probe", "--input", TMP / "objekt_probe.txt")
    ut = TMP / "probe/profile/profile/objekt_probe_out.txt"
    t = ut.read_text(encoding="utf-8", errors="replace") if ut.exists() else ""
    print(t, flush=True)
    yta = [1 - float(f) for f in re.findall(r"^R v\d+ (\S+)$", t, re.M) if float(f) > 0]
    bord = [float(h) for h in re.findall(r"^M b\d+ (\S+)", t, re.M)]
    if len(yta) < 10 or not bord or max(yta) > .2 or not .4 < max(bord) < 1.1:
        print("MÄTNINGEN är inte rimlig, matt.json skrivs inte", flush=True)
        return False
    (HERE / "matt.json").write_text(json.dumps({"vagg_yta": round(max(yta), 4), "bord_hojd": round(max(bord), 4)}))
    print("matt.json", (HERE / "matt.json").read_text(), flush=True)
    return True


def varld():
    if run([PY, HERE / "utstallning.py", "--installera"]).returncode:
        return False
    from utstallning import kamera  # noqa: F401
    P = json.loads((TMP / "platser.json").read_text())
    from utstallning import HALVGATA, MITT, US, UQ, mark, varld as xz
    S = []

    def bild(namn, x, z, upp, mot):
        y = mark(x, z)
        d = [mot[0] - x, mot[1] + (y - y) - upp, mot[2] - z]
        n = math.hypot(*d)
        S.append(f"{namn}|{x:.2f} {max(y, 0) + upp:.2f} {z:.2f}|" + " ".join(f"{v / n:.3f}" for v in d))
    gata = [p for p in P if p["kv"] not in ("vatten", "fastighet")]
    slut = max(p["ruta"][2] for p in gata)
    for i in range(int(slut // 50) + 1):
        for sida, n in ((1, "N"), (-1, "S")):
            x, z = xz(i * 50 + 2, MITT - sida * (HALVGATA - 2))
            a, b = xz(i * 50 + 30, MITT + sida * 22)
            bild(f"gata{i:02d}{n}", x, z, 3.0, (a, 3.0, b))
    vag = [p for p in P if p["namn"] == "vägg"]
    for sida in (1, -1):
        v = [p for p in vag if (p["ruta"][1] > MITT) == (sida > 0)]
        if v:
            r = v[0]["ruta"]
            for k, s in enumerate((r[0] + 4, (r[0] + r[2]) / 2, r[2] - 4)):
                x, z = xz(s, (r[1] if sida > 0 else r[3]) - sida * 5)
                a, b = xz(s, r[1] if sida > 0 else r[3])
                bild(f"tavlor{'N' if sida > 0 else 'S'}{k}", x, z, 1.7, (a, 1.6, b))
    for p in P:
        if p["namn"] == "bord":
            q = p["ruta"][1] if p["ruta"][1] > MITT else p["ruta"][3]
            x, z = xz((p["ruta"][0] + p["ruta"][2]) / 2, q + (-1.8 if q > MITT else 1.8))
            bild("bord", x, z, 1.7, (p["x"], .9, p["z"]))
    for p in P:
        if p["kv"] == "vatten":
            t = math.radians(p["yaw"] + 180 + 35)           # snett från vattensidan (-Z)
            x, z = p["x"] + 17 * math.sin(t), p["z"] + 17 * math.cos(t)
            bild(p["namn"], x, z, 4.5, (p["x"], 2, p["z"]))
    (TMP / "shots.txt").write_text("\n".join(S) + "\n", encoding="utf-8")
    print(len(S), "bilder planerade", flush=True)
    return True


def kolla():
    plugin("WBB_InspectWorldPlugin", HARNESS.parent / "templates/plugins/WBB_InspectWorldPlugin.c", VARLD, "inspect", "--", "-wbbTopOnly", "1")
    f = TMP / "inspect/profile/profile/inspect.txt"
    if not f.exists():
        print("KOLLA: ingen utfil", flush=True)
        return False
    E = {}
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        v = ln.split("|")
        if v[0] == "e" and v[3].startswith("SO_U_"):
            E.setdefault((v[4].split("}")[-1], round(float(v[6]), 1), round(float(v[8]), 1)), (float(v[7]), float(v[9]), v[10], int(v[11])))
    P, fel = json.loads((TMP / "platser.json").read_text()), []
    sedda = 0
    for p in P:
        tr = [e for (pf, x, z), e in E.items() if abs(x - p["x"]) < .11 and abs(z - p["z"]) < .11 and (p["namn"] in pf or p["namn"] in ("vägg", "bord"))]
        if not tr:
            fel.append(f"SAKNAS {p['namn']} {p['x']:.1f} {p['z']:.1f}")
            continue
        sedda += 1
        y, mk, _, _ = tr[0]
        vill = mk + p["y"] if p["rel"] else p["y"]
        if min(abs(y - vill), abs(y - p["y"])) > .05:        # y kan rapporteras över marken eller absolut
            fel.append(f"HÖJD {p['namn']} y {y:.2f}, väntat {vill:.2f} (mark {mk:.2f})")
    logg = "".join(l.read_text(encoding="utf-8", errors="replace") for l in (TMP / "inspect/profile/logs").rglob("console.log"))
    nordic = sorted({l.split("(E)")[-1].strip()[:220] for l in logg.splitlines() if "(E)" in l and re.search(r"SO_|Nordic|Utstallning", l)})
    text = f"{sedda} av {len(P)} på plats i Workbench\n" + "\n".join(fel) + "\nLOGGFEL om våra filer: " + str(len(nordic)) + "\n" + "\n".join(nordic[:60])
    (TMP / "kolla.txt").write_text(text, encoding="utf-8")
    print(text, flush=True)
    return not fel


def fastbilder():
    """Bara exempelfastigheterna: snett uppifrån, från gatan och från trädgården."""
    return bilder("shots_f.txt", "shots_f")


def granska():
    """Några få bilder av det som ändrats sedan sist (listan skrivs för hand)."""
    return bilder("shots_g.txt", "shots_g")


def bilder(lista="shots.txt", ut="shots"):
    shutil.rmtree(TMP / ut, ignore_errors=True)
    return not run([PY, HARNESS / "capture.py", "--project", PROJECT, "--world", VARLD, "--shots", TMP / lista, "--out-dir", TMP / ut, "--work", TMP / "cap",
         "--session", SESSION, "--timeout", "900"]).returncode


def test(alla=False):
    sys.path.insert(0, str(ROOT / "tools/speltest"))
    import speltest

    def starta(namn, kalla, indata, work, *extra):
        return run([PY, HARNESS / "wb.py", "run", "--plugin", namn, "--source", kalla, "--project", PROJECT, "--world", VARLD, "--input", indata,
                    "--work", work, "--tag", "[SO]", "--session", SESSION, "--timeout", "600", "--stay-open", *extra])
    return speltest.kor(starta, None, alla)


def genvilla():
    """Villatrådens rättning av möbleringen, och GM-flikens E_-filer efteråt (de pekar ut husets barn med ID)."""
    a = run([PY, ROOT / "tools/gen_villa.py"])
    e = run([PY, ROOT / "tools/gm/run_gm.py", "nu", "uppdatera"])
    return not a.returncode and not e.returncode and "STEG FEL" not in e.stdout


def gmflik():
    ko = (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace")
    if not (ROOT / ".tmp/gmmeny/gm_test.txt").exists() or re.search(r"^nordic-gmmeny\b", ko, re.M):
        print("GMFLIK: turen nordic-gmmeny är inte klar, hoppas över", flush=True)
        return True
    eget, lista = ROOT / ".tmp/gmmeny/spel_console.log", ROOT / ".tmp/gmmeny/gm_test.txt"    # flikens egen tur: godkänd efter senaste genereringen
    s = eget.read_text(encoding="utf-8", errors="replace") if eget.exists() else ""
    m = re.findall(r"GMT resultat (\d+) av (\d+)", s)
    if m and m[-1][0] == m[-1][1] and "GMT tab count OK" in s and eget.stat().st_mtime > lista.stat().st_mtime:
        print("GMFLIK: godkänd i sin egen tur,", *m[-1], flush=True)
        GMFLIK.append(m[-1])
        return True
    r = run([PY, ROOT / "tools/gm/run_gm.py", "nu", "spel"])
    m = re.search(r"GMT resultat (\d+) av (\d+)", r.stdout)
    ok = bool(not r.returncode and m and m[1] == m[2] and "GMT tab count OK" in r.stdout)
    if ok:
        GMFLIK.append(m[0])
    return ok


def installera():
    """Lägger GM-fliken i mod\\ när dess speltest nyss gick igenom (tools\\gm kontrollerar själv loggen en gång till)."""
    if "gmflik" in FEL or not GMFLIK:
        print("INSTALLERA hoppas över: flikens test är inte godkänt i den här turen", flush=True)
        return False
    r = run([PY, ROOT / "tools/gm/run_gm.py", "nu", "installera"])
    return not r.returncode and "STEG FEL" not in r.stdout


def spela():
    hinder = [f for f in FEL if f in ("matt", "varld", "kolla")]    # testanmärkningar eller en flik som inte blev klar hindrar inte provkörningen
    if hinder:
        print("SPELA hoppas över, fel i", hinder, flush=True)
        return False
    pos, rikt = (TMP / "cam_gm.txt").read_text().strip().split("|")
    ta = TMP / "addons/SO_Startkamera"                      # eget litet tillägg, bara för provkörningen: Game Master börjar vid utställningen
    (ta / "Scripts/Game").mkdir(parents=True, exist_ok=True)
    (ta / "addon.gproj").write_text('GameProject {\n ID "SO_Startkamera"\n GUID "5A07E57A11D1DA7C"\n TITLE "Startkamera"\n Dependencies {\n  "58D0FB3206B6F859"\n }\n}\n', encoding="utf-8", newline="\n")
    (ta / "Scripts/Game/SO_Startkamera.c").write_text(f"""modded class SCR_EditorCameraDefaultsComponent
{{
	override bool GetRandomPosition(out vector transform[4])
	{{
		vector dir = "{rikt}";
		Math3D.DirectionAndUpMatrix(dir.Normalized(), "0 1 0", transform);
		transform[3] = "{pos}";
		Print("[SO] startkamera " + transform[3].ToString());
		return true;
	}}
}}
""", encoding="utf-8", newline="\n")
    r = plugin("SO_PlayGMPlugin", ROOT / "tools/plugins/SO_PlayGMPlugin.c", VARLD, "play", "--input", TMP / "cam.txt", "--dep", "5A07E57A11D1DA7C", "--addons-dir", ta.parent, "--stay-open")
    m = re.search(r"^pid (\d+)", r.stdout, re.M)
    if r.returncode or not m or not wb.pid_alive(int(m[1])):
        print("SPELA startade inte", flush=True)
        return False
    LAS.hand_over(int(m[1]))
    print("SPELLÄGE IGÅNG, låset följer Workbench pid", m[1], flush=True)
    return True


STEG = {"genvilla": genvilla, "granska": granska, "matt": matt, "varld": varld, "kolla": kolla, "bilder": bilder, "fastbilder": fastbilder, "test": test, "testalla": lambda: test(True), "gmflik": gmflik, "installera": installera, "spela": spela}


def min_tur():
    q = [l for l in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip() and not l.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION and go.split("|")[0].strip() == SESSION


def lamna_kon():
    raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
    (WBQ / "queue.txt").write_bytes("".join(l for l in raw.splitlines(keepends=True) if l.split("|")[0].strip() != SESSION).encode("utf-8", errors="surrogateescape"))


if __name__ == "__main__":
    if "--namn" in sys.argv:                               # kort förprovning under eget könamn
        i = sys.argv.index("--namn")
        SESSION = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    steg = (sys.argv[1] if len(sys.argv) > 1 else "matt,varld,kolla,bilder,test,gmflik,spela").split(",")
    assert all(s in STEG for s in steg), steg
    while not min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    LAS = wb.WorkbenchLock(WBQ / "wb.lock", SESSION)
    try:
        with LAS:
            for s in steg:
                t0 = time.time()
                try:
                    ok = STEG[s]()
                except Exception as ex:                    # ett fel i ett steg får inte hålla låset
                    print("STEG FEL", s, repr(ex), flush=True)
                    ok = False
                print(f"== {s}: {'OK' if ok else 'INTE GODKÄNT'}, {time.time() - t0:.0f} s", flush=True)
                if not ok:
                    FEL.append(s)
                if not ok and s in ("matt", "varld"):      # utan värld finns inget att köra vidare på
                    break
    finally:
        lamna_kon()
        print("WB KLAR", time.strftime("%H:%M:%S"), "fel i:", FEL or "inget", flush=True)
