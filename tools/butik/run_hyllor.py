r"""CIPCA:s hyllor och varor in i Workbench (könamn nordic-butik), utan att röra huset, ruinen, dörrarna eller affischerna.

    python tools\butik\run_hyllor.py kontroll        visar vad som skulle göras, skriver inget
    python tools\butik\run_hyllor.py material,import,prefab,bilder

Väntar tills go.txt nämner mig och min rad är först, tar låset, kör stegen, släpper låset och tar bort raden.
import: FBX:erna från hyllor.py och varuatlasen från make_varor.py (.tmp\butik\stage) kopieras in och byggs. prefab: SO_Butik_Frysvaror och dess två
platser i möbelfilen. bilder: World Editor-bilder till .tmp\butik\shots_nya."""
import json, re, secrets, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION, WBQ, TMP = "nordic-butik", Path(r"Q:\Claude\wb"), ROOT / ".tmp/butik"
MOD = ROOT / "mod/SkandinaviskaObjekt"; AD = "Assets/Structures/Commercial/Nordic/Lanthandel"; PD = "Prefabs/Structures/Commercial/Nordic"
WORLD = "{0AF11AE3A461A949}Worlds/SO_Test_GM.ent"; PY = sys.executable
NAMN = list(json.loads((HERE / "hyllor.json").read_text()))
FRYS = "SO_Butik_Frysvaror"; MOBEL = MOD / PD / "Furniture/SO_Lanthandel_01_furniture_01.et"


def fbxmat(f):
    return sorted({m.decode() for m in re.findall(rb"([\x20-\x7e]{1,80})\x00\x01Material", f.read_bytes())})


def emat(n):
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / AD / f"Data/{n}.emat.meta").read_text(encoding="utf-8")).group(1)


def meta(n, skriv):
    """Alla material i FBX:en får sin rad i .xob.meta före importen, så att Workbench tar våra .emat och inte gör nya."""
    p = MOD / AD / f"{n}.xob.meta"; ny = [m for m in fbxmat(TMP / "stage" / f"{n}.fbx") if m.startswith("SO_Butik_")]
    if not p.exists():
        t = f'MetaFileClass {{\n Name "{{{secrets.token_hex(8).upper()}}}{AD}/{n}.xob"\n Configurations {{\n  FBXResourceClass PC {{\n   MaterialAssigns {{\n   }}\n  }}\n }}\n}}\n'
    else:
        t = p.read_text(encoding="utf-8")
    har = re.findall(r'SourceMaterial "([^"]+)"', t); lagg = [m for m in ny if m not in har]
    bort = [m for m in har if m not in ny]                                  # annars stannar Workbench på rutan "Deleted materials" (2026-12-28)
    for m in bort:
        t = re.sub(r'    MaterialAssignClass "\{\w+\}" \{\s*SourceMaterial "' + m + r'"[^}]*"\{\w+\}[^"]*"\s*\}\n', "", t)
    rader = "".join(f'    MaterialAssignClass "{{{secrets.token_hex(8).upper()}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{emat(m)}"\n    }}\n' for m in lagg)
    assert t.count("   MaterialAssigns {\n") == 1, n
    print(f"  {n}: material {len(ny)}, nya rader {[m[9:] for m in lagg]}, bort {bort}")
    if skriv and (lagg or bort or not p.exists()):
        p.write_text(t.replace("   MaterialAssigns {\n", "   MaterialAssigns {\n" + rader), encoding="utf-8", newline="\n")


def kor(args, max_s):
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=max_s)
    print(r.stdout[-6000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r.returncode


def lika(a, b):
    if not b.exists() or a.read_bytes() != b.read_bytes():
        shutil.copyfile(a, b)


def importera():
    emats = {f: f.read_bytes() for f in (MOD / AD / "Data").glob("*.emat")}
    tif = MOD / AD / "Data/SO_Butik_Varor_BCR.tif"
    lika(TMP / "stage/SO_Butik_Varor_BCR.tif", tif)
    args = [PY, HARNESS / "import_asset.py", "--project", MOD, "--texture", tif]
    for n in NAMN:
        meta(n, True); d = MOD / AD / f"{n}.fbx"; lika(TMP / "stage" / f"{n}.fbx", d); args += ["--model", d]
    xob = [x for x in (MOD / AD / f"{n}.xob" for n in NAMN) if not x.exists() or x.with_suffix(".fbx").stat().st_mtime > x.stat().st_mtime]; print("byggs:", [x.stem for x in xob]); t0, slut = time.time(), threading.Event()

    def vakt():                                                             # .xob ärver FBX:ens tid: rör dem när loggen säger klart
        while not slut.wait(3):
            logs = [f for f in (TMP / "imp").rglob("console.log") if f.stat().st_ctime > t0]
            txt = max(logs, key=lambda f: f.stat().st_mtime).read_text(encoding="utf-8", errors="replace") if logs else ""
            if "[WBB] jobs done" in txt and all(x.exists() and "Build successful" in txt.rpartition(f'Nordic/Lanthandel/{x.stem}.fbx"')[2] for x in xob):
                time.sleep(4); [x.touch() for x in xob]; print("bygget klart i loggen", flush=True); return
    threading.Thread(target=vakt, daemon=True).start()
    try:
        kod = kor(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"], 1500)
    finally:
        slut.set()
    for f, b in emats.items():
        if f.read_bytes() != b:
            print("Workbench ändrade", f.name, "-> återställd"); f.write_bytes(b)
    nya = [f.name for f in (MOD / AD / "Data").glob("*.emat") if f not in emats]
    print("nya emat:", nya or "inga")
    if kod:
        sys.exit("importen misslyckades")


def prefab():
    G = json.loads((HERE / "guids.json").read_text()); g = lambda k: G.setdefault(k, secrets.token_hex(8).upper())
    xob = re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / AD / f"{FRYS}.xob.meta").read_text(encoding="utf-8")).group(1)
    rel = f"{PD}/Inredning/{FRYS}.et"; mall = MOD / PD / "Inredning/SO_Butik_Mejerikyl.et"
    t = mall.read_text(encoding="utf-8")
    t = re.sub(r'^( ID ")[0-9A-F]{16}', lambda m: m[1] + g("root:" + FRYS), t, count=1, flags=re.M); t = re.sub(r'^(\s+)Object "[^"]+"', lambda m: f'{m[1]}Object "{xob}"', t, flags=re.M)
    (MOD / rel).write_text(t, encoding="utf-8", newline="\n")
    m = Path(str(mall) + ".meta").read_text(encoding="utf-8")
    ref = f"{{{g('res:' + rel)}}}{rel}"
    Path(str(MOD / rel) + ".meta").write_text(re.sub(r'Name "[^"]+"', f'Name "{ref}"', m, count=1), encoding="utf-8", newline="\n")
    f = MOBEL.read_text(encoding="utf-8")
    if FRYS not in f:
        platser = re.findall(r'CoolingBoxShop_01\.et" \{\n   ID "[^"]+"\n   coords ([^\n]+)\n   angles ([^\n]+)\n', f); assert len(platser) == 2, platser
        n0 = len(json.loads((HERE / "layout.json").read_text(encoding="utf-8"))); n0 -= FRYS in (HERE / "layout.json").read_text(encoding="utf-8") and 2
        barn = "".join(f'  GenericEntity : "{ref}" {{\n   ID "{g(f"ent:furn:{n0 + i}")}"\n   components {{\n    Hierarchy "{{{g(f"hier:furn:{n0 + i}")}}}" {{\n    }}\n   }}\n   coords {c}\n   angles {a}\n  }}\n'
                       for i, (c, a) in enumerate(platser))
        assert f.endswith(" }\n}\n"); MOBEL.write_text(f[:-len(" }\n}\n")] + barn + " }\n}\n", encoding="utf-8", newline="\n")
    (HERE / "guids.json").write_text(json.dumps(G, indent=1, sort_keys=True), encoding="utf-8"); print("prefab", ref)


def material():
    """Ägaren 2026-12-28: inget helvitt, "fräscht men inte nymålat". Hyllplåt och innerväggar varmare och mörkare, målade ytor får den slitna texturen."""
    for n, c in (("Hylla", "0.74 0.7 0.61 1"), ("Innervagg", "0.8 0.77 0.68 1")):      # samma färger som MATS i gen_butik.py
        p = MOD / AD / f"Data/SO_Butik_{n}.emat"; rel = p.relative_to(MOD).as_posix()
        u = json.loads((ROOT / "tools/ljus/dampning.json").read_text(encoding="utf-8"))[rel]["ursprung"]
        p.write_bytes(re.sub(r"^ Color_1 [^\r\n]*", " Color_1 " + c, u, flags=re.M).encode("utf-8"))
    d = ROOT / "tools/ljus/dampa.py"; s = d.read_bytes().decode("utf-8")
    if '"SO_Butik_" + k' not in s:
        a = "SLITAGE = {"; assert s.count("\n" + a) == 1
        s = s.replace("\n" + a, "\n" + a + '**{"SO_Butik_" + k: ALLMAN for k in ("Hylla", "Vit", "Rod", "Gron")},\n           ', 1); compile(s, "dampa", "exec"); d.write_bytes(s.encode("utf-8"))
    kor([PY, d], 300)
    for n in ("Hylla", "Innervagg", "Vit", "Rod", "Gron"):
        print(n, re.search(r"Color_1 .*", (MOD / AD / f"Data/SO_Butik_{n}.emat").read_text(encoding="utf-8"))[0])


def bilder():
    hx, hz, hy = json.loads((TMP / "site.json").read_text())["hus"]; SH = {}
    s = (HERE / "hyllor_bild.py").read_text(encoding="utf-8"); exec(s[s.index("SH = {"):s.index("\n\n\ndef run")], SH)
    gamla = [ln for ln in (TMP / "shots.txt").read_text(encoding="utf-8").splitlines() if ln.split("|")[0] in ("in_entre", "in_gang", "in_mejeri", "in_frukt", "in_brod", "in_oversikt", "in_kassa")]
    nya = [f"n_{k}|{a[0] + hx:.3f} {a[1] + hy:.3f} {a[2] + hz:.3f}|{b[0] - a[0]:.3f} {b[1] - a[1]:.3f} {b[2] - a[2]:.3f}" for k, (a, b) in SH["SH"].items()]
    if len(sys.argv) > 2:                                                   # bara utvalda bilder
        gamla, nya = [], [r for r in gamla + nya if r.split("|")[0] in sys.argv[2].split(",")]
    (TMP / "shots_nya.txt").write_text("\n".join(gamla + nya) + "\n", encoding="utf-8")
    if kor([PY, HARNESS / "capture.py", "--project", MOD, "--world", WORLD, "--shots", TMP / "shots_nya.txt", "--out-dir", TMP / "shots_nya", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"], 1500):
        print("BILDERNA MISSLYCKADES")


def min_tur():
    q = [ln for ln in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if ln.strip() and not ln.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION == go.split("|")[0].strip() and not (WBQ / "wb.lock").exists()


if sys.argv[1] == "kontroll":
    for n in NAMN:
        meta(n, False)
    sys.exit()
while not min_tur():
    time.sleep(10)
print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
try:
    with wb.WorkbenchLock(WBQ / "wb.lock", SESSION):
        for s in sys.argv[1].split(","):
            {"material": material, "import": importera, "prefab": prefab, "bilder": bilder}[s]()
finally:
    raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
    (WBQ / "queue.txt").write_bytes("".join(ln for ln in raw.splitlines(keepends=True) if ln.split("|")[0].strip() != SESSION).encode("utf-8", errors="surrogateescape"))
    print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
