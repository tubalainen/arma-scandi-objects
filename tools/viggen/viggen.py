r"""Två Viggen ur ägarens egna projekt in i modden (ärende 73): skenmålet i plywood och AJ 37.

    python tools\viggen\viggen.py hamta      kopierar modeller, texturer och prefabs hit under egna namn och GUID (källorna lämnas orörda)
    python tools\viggen\viggen.py prov       bygger provaddonet .tmp\viggen\mod (samma GUID som modden, bara de här två)
    python tools\viggen\viggen.py slot import,foto,gm    väntar på sin tur i Workbench-kön (könamn nordic-viggen)
    python tools\viggen\viggen.py hem        de byggda filerna och Game Master-filerna till arbetsträdets mod\

Namnen inuti .fbx är kvar från källan, så SourceMaterial, MeshParam och GeometryParam i .xob.meta ändras inte.
"""
import hashlib, math, os, re, shutil, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools/gm"), str(ROOT / "tools/mpprov")]
HARNESS = Path("Q:/Claude/workbench-api-baseline/tools")
sys.path.insert(0, str(HARNESS))
import run_gm as R  # noqa: E402
import bildmeta, gm_objekt, gor_e  # noqa: E401,E402
import fonster, wb  # noqa: E401,E402
R.KIT = HARNESS
R.SESSION = "nordic-viggen"
R.TMP = ROOT / ".tmp/viggen"
R.KOPIA = R.TMP / "mod/SkandinaviskaObjekt"
MOD = ROOT / "mod/SkandinaviskaObjekt"
BLENDER = Path("Q:/Claude/skandinaviska objekt/.tmp/blender/blender-4.5.18-windows-x64/blender.exe")
MAPP = "Props/Nordic/Military"
A = f"Assets/{MAPP}"
# källans rot, källans namn, vårt namn, mått (min, max) mätta på server i källprojektet
OBJ = {
    "SO_Viggen_Skenmal": (Path("Q:/Claude/Arma-Viggen-Prop/mod/ViggenDecoy"), "ViggenDecoy", (-5.53, 0, -8.20), (5.53, 7.30, 8.20)),
    "SO_Viggen_AJ37": (Path("Q:/Claude/Arma-Viggen-Real-Prop/mod/ViggenAJ37"), "ViggenAJ37", (-5.49, 0, -8.20), (5.49, 5.92, 8.20)),
}
X, Z = 1575.0, 2852.0                                       # betongen på Arlands flygfält


def gid(gammal):
    return hashlib.sha256(f"SO_VIGGEN|{gammal}".encode()).hexdigest()[:16].upper()


def vag(rel, kalla, namn):
    """Källans sökväg -> vår."""
    d, f = rel.rsplit("/", 1)
    f = f.replace(f"{kalla}_01", namn)
    if d.startswith("Assets/"):
        return f"{A}/Data/{f}" if d.endswith("/Data") else f"{A}/{f}"
    return f"Prefabs/{MAPP}/{f}"


def byt(t, kalla, namn):
    """Alla hänvisningar till källans egna filer får vår GUID och sökväg. Spelets egna lämnas."""
    return re.sub(r"\{([0-9A-F]{16})\}([^\"]*)", lambda m: f"{{{gid(m[1])}}}{vag(m[2], kalla, namn)}" if f"/{kalla}_01" in m[2] else m[0], t)


def hamta():
    nya, gamla = [], set()
    for namn, (src, kalla, *_) in OBJ.items():
        filer = [f for f in sorted((src / "Assets").rglob("*")) + sorted((src / "Prefabs").rglob("*")) if f.is_file() and f.suffix != ".txo"]
        for f in filer:
            ut = MOD / vag(f.relative_to(src).as_posix(), kalla, namn)
            ut.parent.mkdir(parents=True, exist_ok=True)
            if f.suffix in (".meta", ".et", ".emat"):
                t = f.read_text(encoding="utf-8-sig")
                if f.suffix == ".meta":
                    gamla.add(re.search(r'Name "\{(\w{16})\}', t)[1])
                t = byt(t, kalla, namn)
                if f.suffix == ".et":                       # båda källorna har samma ID på roten
                    t = t.replace('ID "F0DBA538AC2A0552"', f'ID "{gid(namn)}"')
                ut.write_text(t, encoding="utf-8", newline="\n")
            else:
                shutil.copyfile(f, ut)
            nya.append(ut)
    for f in nya:
        if f.suffix in (".meta", ".et", ".emat"):
            t = f.read_text(encoding="utf-8")
            assert not [g for g in gamla if g in t], f
    guid = [re.search(r'Name "\{(\w{16})\}([^"]+)"', f.read_text(encoding="utf-8")) for f in nya if f.suffix == ".meta"]
    assert len({m[1] for m in guid}) == len(guid) and all((MOD / m[2]).exists() for m in guid)
    allt = {m[1]: m[2] for m in guid}
    for f in nya:                                           # varje egen hänvisning leder till en fil som finns
        if f.suffix in (".meta", ".et", ".emat"):
            for g, r in re.findall(r"\{(\w{16})\}([^\"]*SO_Viggen[^\"]*)", f.read_text(encoding="utf-8")):
                assert allt.get(g) == r, (f.name, g, r)
    for k in ([R.PY], [BLENDER, "-b", "--factory-startup", "--python"]):                            # dämpad färg och rätta nummer på AJ 37
        subprocess.run([*map(str, k), str(HERE / "aj37.py")], check=True)
    print(len(nya), "filer,", len(guid), "egna resurser")


def objekt(mod=None):
    ut = []
    for namn in OBJ:
        res = re.search(r'Name "([^"]+)"', (MOD / f"Prefabs/{MAPP}/{namn}.et.meta").read_text(encoding="utf-8"))[1]
        tema, typ, titlar = gm_objekt.DELAR[MAPP]
        ut.append({"namn": namn, "res": res, "titel": titlar[namn], "tema": tema, "yaw": 0, "typ": typ})
    return ut


def e_filer():
    """Game Master-filerna i provaddonet, med modulerna som alla andra objekt använder."""
    gor_e.kalla(R.KOPIA)
    rader = []
    for o in objekt():
        _, _, lo, hi = OBJ[o["namn"]]
        bm = (R.KOPIA / R.BILD / f"{o['namn']}.edds.meta").read_text(encoding="utf-8")
        t = gor_e.gor(o["res"], o["titel"], o["tema"], re.search(r'Name "([^"]+)"', bm)[1], lo, hi, gm_objekt.LABEL)
        p = R.e_fil(o["res"])
        R.write(p, t)
        g, rel = gid("E" + o["namn"]), p.relative_to(R.KOPIA).as_posix()
        R.write(p.with_name(p.name + ".meta"), R.meta(g, rel, "EntityTemplateResourceClass"))
        rader.append(f"{{{g}}}{rel}")
    R.conf(rader)
    R.write(R.TMP / "gm_test.txt", "\n".join(rader) + "\n")


def prov():
    from PIL import Image
    shutil.rmtree(R.TMP / "mod", ignore_errors=True)
    for d in (A, f"Prefabs/{MAPP}"):
        shutil.copytree(MOD / d, R.KOPIA / d)
    for f in ("addon.gproj", R.SKRIPT):
        (R.KOPIA / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(MOD / f, R.KOPIA / f)
    for f in R.KOPIA.rglob("*.xob"):                        # byggs om ur .fbx, annars pekar de på källans material
        f.unlink()
    for n in OBJ:                                           # Game Master-bilden: källans tills den nya är tagen
        p = R.KOPIA / R.BILD / f"{n}.tif"
        p.parent.mkdir(parents=True, exist_ok=True)
        if (MOD / R.BILD / p.name).exists():
            shutil.copyfile(MOD / R.BILD / p.name, p)
        else:
            Image.new("RGB", (400, 300), (90, 100, 90)).save(p)
        bildmeta.meta(p, R.BILD, gid("BILD" + n))
    e_filer()
    R.varld("SO_GMT", R.VARLD["SO_GMT"], GM, "")
    (R.TMP / "plan.txt").write_text(plan(), encoding="utf-8", newline="\n")
    print("provaddon klart:", sum(1 for f in R.KOPIA.rglob("*") if f.is_file()), "filer")


GM = "{77C41EA429B6AC35}worlds/GameMaster/GM_Arland.ent"


AMMO = ("{AC26AB660097633D}Prefabs/Weapons/Ammo/Ammo_556x45_Ball_M855.et", "{A4E070505C87AD42}Prefabs/Weapons/Ammo/Ammo_127x99_Ball_M33.et")


def plan():
    """Kameralägen: läge och mål relativt objektet, x höger, y upp, z framåt. Rad: vänta ms|order|värden"""
    ut, e = ["12000|tid|14.5"], {o["namn"]: o["res"] for o in objekt()}
    vyer = {"snett": "11 5.5 15 0 2.6 0", "fram": "0.5 2.2 20 0 2.8 0", "sida": "19 3.2 0 0 3 0", "bak": "-10 4.5 -16 0 2.6 0", "ovan": "9 15 9 0 1 0", "under": "6 1.3 5.5 0 1.2 -1",
            "vanster": "-19 3.2 0 0 3 0", "lucka_h": "6.5 1.2 -2.2 2.6 1 -2.6", "lucka_v": "-6.5 1.2 -2.2 -2.6 1 -2.6"}
    for n in OBJ:
        ut.append(f"1500|stall|{e[n]}")
        ut.append("300|matt|" + n)
        ut += [f"{3500 if i == 0 else 2000}|bild|{n}_{v}|{k}" for i, (v, k) in enumerate(vyer.items())]
        ut.append(f"2500|bild|{n}_lista|13.5 6.2 15.5 0 2.5 0")
        ut += [f"700|skott|{a}" for a in AMMO]                # ett riktigt skott med bild på: kraschen som rapporterades för källprojektet
        ut.append(f"1500|bild|{n}_skjuten|4.5 3.2 9 0.4 2.8 3")
        ut += ["300|halsa|" + n]
    ut += [f"1500|stall|{e['SO_Viggen_Skenmal']}", "500|kam|11 5.5 15 0 1.6 0", "3000|riv|", "400|bildnu|riv_fall", "1500|bildnu|riv_fall2", "20000|bildnu|riv_hog", "300|matt|rivet", "500|klar|"]
    return "\n".join(ut) + "\n"


def imp(bilder=False):
    """.fbx (eller de nya Game Master-bilderna) byggs. Modellerna har .xob.meta, så ingen fråga om modell eller animation."""
    jobb = [(f, f.with_suffix(".edds")) for f in sorted((R.KOPIA / R.BILD).glob("*.tif"))] if bilder else [(f, f.with_suffix(".xob")) for f in sorted((R.KOPIA / A).glob("*.fbx"))] + [
        (R.KOPIA / A / "Data/SO_Viggen_AJ37_BCR.tif", R.KOPIA / A / "Data/SO_Viggen_AJ37_BCR.edds")]
    for a, b in jobb:
        b.unlink(missing_ok=True)
        os.utime(a, (time.time() + 30,) * 2)                # .xob får .fbx-filens tid, wb.py vill ha den nyare än starten
    R.write(R.TMP / "import.txt", "".join(f"rebuild|{a}\n" for a, _ in jobb))
    R.run([R.PY, HARNESS / "wb.py", "run", "--plugin", "WBB_ImportPlugin", "--module", "ResourceManager", "--project", R.KOPIA, "--input", R.TMP / "import.txt",
           "--work", R.TMP / "imp", "--session", R.SESSION, "--timeout", "420", "--close-when-built", *[x for _, b in jobb for x in ("--expect-file", b)], "--", "-wbbStay", "1"])
    if bilder:
        R.kolla(set(OBJ))


def foto():
    import ctypes.wintypes as wt
    import capture as cap
    s = R.KOPIA / "Scripts/Game/SkandinaviskaObjekt/SO_ViggenProv.c"
    shutil.copyfile(HERE / "SO_ViggenProv.c", s)
    (R.TMP / "plan.txt").write_text(plan(), encoding="utf-8", newline="\n")
    work = R.TMP / "foto"
    try:
        r = R.run([R.PY, HARNESS / "wb.py", "run", "--plugin", "SO_FotoPlugin", "--source", ROOT / "tools/publicering/foto/SO_FotoPlugin.c", "--project", R.KOPIA,
                   "--world", "{%s}Worlds/SO_GMT.ent" % R.VARLD["SO_GMT"], "--input", R.TMP / "plan.txt", "--work", work, "--tag", "[SO]", "--session", R.SESSION, "--timeout", "300", "--stay-open"])
        pid, sett, t0, klar = int(re.search(r"^pid (\d+)", r.stdout, re.M)[1]), 0, time.time(), False
        log = sorted((work / "profile/logs").glob("logs_*"))[-1] / "console.log"
        try:
            for h, t in wb.windows(pid):
                if t.startswith("World Editor"):
                    cap.user32.MoveWindow(wt.HWND(h), 0, 0, 2200, 1300, True)
            while not klar and time.time() - t0 < 300 and wb.pid_alive(pid):
                alla = log.read_text(encoding="utf-8", errors="replace").splitlines()
                for ln in alla[sett:]:
                    if "[SO] VIGGEN" in ln or "SCRIPT    (E)" in ln:
                        print(ln[-240:], flush=True)
                    klar = klar or "[SO] VIGGEN klar" in ln
                sett = len(alla)
                time.sleep(0.3)
            print("FOTO", "KLART" if klar else "AVBRUTET", "Workbench lever:", wb.pid_alive(pid), flush=True)
            shutil.copyfile(log, R.TMP / "foto_console.log")
        finally:
            if wb.pid_alive(pid):                           # bara den Workbench som startades här
                subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
                while wb.pid_alive(pid):
                    time.sleep(1)
    finally:
        s.unlink()
    (R.TMP / "shots").mkdir(exist_ok=True)
    for f in work.rglob("viggen_*.png"):
        shutil.copyfile(f, R.TMP / "shots" / f.name)
    if not klar:
        raise RuntimeError("fotot blev inte klart")


def beskar():
    """Game Master-bilden ur vyn 'lista', 4:3."""
    from PIL import Image
    for n in OBJ:
        im = Image.open(R.TMP / f"shots/viggen_{n}_lista.png").convert("RGB")
        w, h = im.size
        b = min(w, h * 4 // 3)
        for d in (R.KOPIA, MOD):
            p = d / R.BILD / f"{n}.tif"
            p.parent.mkdir(parents=True, exist_ok=True)
            im.crop(((w - b) // 2, 0, (w + b) // 2, h)).resize((400, 300), Image.LANCZOS).save(p)
            bildmeta.meta(p, R.BILD, gid("BILD" + n))


def bildimport():
    beskar()
    imp(True)


def gm():
    R.spel()


def hem():
    """Byggda filer till mod\\, raderna sist i registret."""
    n = 0
    for rot in (A, f"Prefabs/{MAPP}", f"PrefabsEditable/Auto/{MAPP}", R.BILD):
        for f in (R.KOPIA / rot).rglob("*"):
            if f.is_file() and f.suffix != ".txo":
                ut = MOD / f.relative_to(R.KOPIA)
                ut.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, ut)
                n += 1
    c = MOD / R.CONF
    t = c.read_text(encoding="utf-8")
    for r in re.findall(r'^(  "\{\w{16}\}[^"]+")$', (R.KOPIA / R.CONF).read_text(encoding="utf-8"), re.M):
        if r not in t:
            i = t.rindex("\n }")
            t = t[:i] + "\n" + r + t[i:]
    c.write_text(t, encoding="utf-8", newline="\n")
    print(n, "filer,", t.count("PrefabsEditable/"), "rader i registret")


STEG = {"import": imp, "foto": foto, "bildimport": bildimport, "gm": gm}


def slot(steg):
    while not R.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with wb.WorkbenchLock(R.WBQ / "wb.lock", R.SESSION):
            for s in steg:
                print("==", s, time.strftime("%H:%M:%S"), flush=True)
                with fonster.ensam():                       # ett spelfönster åt gången (ägarens regel)
                    STEG[s]()
            print("STEGEN KLARA", flush=True)
    finally:
        q = R.WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != R.SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "slot":
        slot(sys.argv[2].split(","))
    else:
        {"hamta": hamta, "prov": prov, "hem": hem, "beskar": beskar}[sys.argv[1]]()
