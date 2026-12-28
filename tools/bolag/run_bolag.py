r"""Systembolagets nya hyllor och varor in i Workbench (könamn nordic-bolag), utan att röra huset, möbelfilen, dörrarna eller affischerna.

    python tools\bolag\run_bolag.py kontroll        visar vad som skulle göras, skriver inget
    python tools\bolag\run_bolag.py import,bilder

Väntar tills go.txt nämner mig och min rad är först, tar låset, kör stegen, släpper låset och tar bort raden. Mall: tools\butik\run_hyllor.py.
import: FBX:erna (bygg.py fbx) och texturerna (.tmp\bolag\stage) kopieras in och byggs. bilder: World Editor-bilder till .tmp\bolag\shots."""
import json, os, re, secrets, shutil, subprocess, sys, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent; HARNESS = ROOT.parent / "workbench-api-baseline" / "tools"
sys.path.insert(0, str(HARNESS))
import wb  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SESSION, WBQ, TMP = "nordic-bolag", Path(r"Q:\Claude\wb"), ROOT / ".tmp/bolag"
MOD = ROOT / "mod/SkandinaviskaObjekt"; AD = "Assets/Structures/Services/Nordic/Statligt"
STAGE = TMP / "stage"; PY = sys.executable
NAMN = sorted(f.stem for f in STAGE.glob("SO_Bolag_*.fbx"))
TEX = ["SO_Bolag_InredA_BCR", "SO_Bolag_InredA_NMO", "SO_Bolag_InredB_BCR", "SO_Bolag_InredB_NMO", "SO_Bolag_Varor_BCR"]
VARLD = "{5A07E57A11D1DA90}Worlds/SO_Test_Sexhus.ent"


def fbxmat(f):
    return sorted({m.decode() for m in re.findall(rb"([\x20-\x7e]{1,80})\x00\x01Material", f.read_bytes())})


def namn(p):
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', p.read_text(encoding="utf-8")).group(1)


def ematar():
    """Materialen: bakad färg utan Color (dampa.py rör dem inte), varubilderna med samma dämpning som andra grafikatlaser inomhus."""
    d = MOD / AD / "Data"; t = {n: namn(d / f"{n}.edds.meta") for n in TEX}
    T = {"InredA": f' BCRMap "{t["SO_Bolag_InredA_BCR"]}"\n NMOMap "{t["SO_Bolag_InredA_NMO"]}"\n', "InredB": f' BCRMap "{t["SO_Bolag_InredB_BCR"]}"\n NMOMap "{t["SO_Bolag_InredB_NMO"]}"\n',
         "Varor": f' MetalnessScale 0\n BCRMap "{t["SO_Bolag_Varor_BCR"]}"\n',
         "VarorLjus": f' Color 0.5 0.5 0.5 1\n MetalnessScale 0\n Emissive 1 1 1 1\n EmissiveLV 1\n EmissiveMap "{t["SO_Bolag_Varor_BCR"]}"\n BCRMap "{t["SO_Bolag_Varor_BCR"]}"\n'}
    mall = (d / "SO_Skylt_Bolag.emat.meta").read_text(encoding="utf-8")
    for n, s in T.items():
        p = d / f"SO_Bolag_{n}.emat"; p.write_text("MatPBRBasic {\n" + s + "}\n", encoding="utf-8", newline="\n"); q = Path(str(p) + ".meta")
        if not q.exists():
            q.write_text(re.sub(r'Name "[^"]+"', f'Name "{{{secrets.token_hex(8).upper()}}}{AD}/Data/{p.name}"', mall, count=1), encoding="utf-8", newline="\n")


def meta(n, skriv):
    """Alla material i FBX:en får sin rad i .xob.meta före importen. Rader för de gamla materialen tas bort."""
    p = MOD / AD / f"{n}.xob.meta"; ny = [m for m in fbxmat(STAGE / f"{n}.fbx") if m.startswith("SO_Bolag_")]; t = p.read_text(encoding="utf-8")
    har = re.findall(r'SourceMaterial "([^"]+)"', t); lagg, bort = [m for m in ny if m not in har], [m for m in har if m not in ny]
    print(f"  {n}: nya rader {[m[9:] for m in lagg]}, tas bort {bort}")
    if skriv:
        t = re.sub(r'    MaterialAssignClass "[^"]+" \{\n     SourceMaterial "([^"]+)"\n     AssignedMaterial "[^"]+"\n    \}\n', lambda m: "" if m[1] in bort else m[0], t)
        assert t.count("   MaterialAssigns {\n") == 1, n
        rader = "".join(f'    MaterialAssignClass "{{{secrets.token_hex(8).upper()}}}" {{\n     SourceMaterial "{m}"\n     AssignedMaterial "{namn(MOD / AD / f"Data/{m}.emat.meta")}"\n    }}\n' for m in lagg)
        p.write_text(t.replace("   MaterialAssigns {\n", "   MaterialAssigns {\n" + rader), encoding="utf-8", newline="\n")


def kor(args, max_s):
    r = subprocess.run([str(a) for a in args], cwd=ROOT, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=max_s)
    print(r.stdout[-6000:], r.stderr[-1500:], "exit", r.returncode, flush=True)
    return r.returncode


def importera():
    d = MOD / AD / "Data"; args = [PY, HARNESS / "import_asset.py", "--project", MOD]
    for n in TEX:
        shutil.copyfile(STAGE / f"{n}.tif", d / f"{n}.tif"); args += ["--texture", d / f"{n}.tif"]
    if kor(args + ["--work", TMP / "imp_tex", "--session", SESSION, "--timeout", "600"], 1500):
        sys.exit("texturimporten misslyckades")
    ematar(); emats = {f: f.read_bytes() for f in d.glob("*.emat")}
    args = [PY, HARNESS / "import_asset.py", "--project", MOD]
    for n in NAMN:
        meta(n, True); f = MOD / AD / f"{n}.fbx"; shutil.copyfile(STAGE / f"{n}.fbx", f); shutil.copyfile(STAGE / f"{n}.fbx", ROOT / ".tmp/sexhus/in" / f"{n}.fbx"); args += ["--model", f]
    xob = [MOD / AD / f"{n}.xob" for n in NAMN]; t0, slut = time.time(), threading.Event()

    def vakt():                                                             # .xob ärver FBX:ens tid: rör dem när loggen säger klart
        while not slut.wait(3):
            logs = [f for f in (TMP / "imp").rglob("console.log") if f.stat().st_ctime > t0]
            txt = max(logs, key=lambda f: f.stat().st_mtime).read_text(encoding="utf-8", errors="replace") if logs else ""
            if "[WBB] jobs done" in txt and all(x.exists() and "Build successful" in txt.rpartition(f'Nordic/Statligt/{x.stem}.fbx"')[2] for x in xob):
                time.sleep(4); [x.touch() for x in xob]; print("bygget klart i loggen", flush=True); return
    threading.Thread(target=vakt, daemon=True).start()
    try:
        kod = kor(args + ["--work", TMP / "imp", "--session", SESSION, "--timeout", "600"], 1500)
    finally:
        slut.set()
    for f, b in emats.items():
        if f.read_bytes() != b:
            print("Workbench ändrade", f.name, "-> återställd"); f.write_bytes(b)
    kor([PY, ROOT / "tools/ljus/dampa.py"], 300)                             # sätter Color 0.500 på SO_Bolag_Varor
    print("nya emat:", [f.name for f in d.glob("*.emat") if f not in emats] or "inga")
    if kod:
        sys.exit("importen misslyckades")


def bilder():
    if kor([PY, HARNESS / "capture.py", "--project", MOD, "--world", VARLD, "--shots", TMP / "shots.txt", "--out-dir", TMP / "shots", "--work", TMP / "cap", "--session", SESSION, "--timeout", "600"], 1500):
        print("BILDERNA MISSLYCKADES")


def min_tur():
    q = [ln for ln in (WBQ / "queue.txt").read_text(encoding="utf-8-sig", errors="replace").splitlines() if ln.strip() and not ln.startswith("#")]
    go = (WBQ / "go.txt").read_text(encoding="utf-8-sig", errors="replace") if (WBQ / "go.txt").exists() else ""
    return bool(q) and q[0].split("|")[0].strip() == SESSION == go.split("|")[0].strip() and not (WBQ / "wb.lock").exists()


if __name__ == "__main__":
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
                {"import": importera, "bilder": bilder}[s]()
    finally:
        raw = (WBQ / "queue.txt").read_bytes().decode("utf-8", errors="surrogateescape")
        (WBQ / "queue.txt").write_bytes("".join(ln for ln in raw.splitlines(keepends=True) if ln.split("|")[0].strip() != SESSION).encode("utf-8", errors="surrogateescape"))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)
