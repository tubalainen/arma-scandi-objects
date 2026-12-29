r"""Lägger den provade förskolan i mod\ och i Game Master-fliken (könamn nordic-forskola).

    python tools\forskola\in_i_mod.py bilder          beskär menybilderna ur spel3 till provaddonet
    python tools\forskola\in_i_mod.py slot,bara,nat    bara server och två klienter, ur mod\
    python tools\forskola\in_i_mod.py slot,racke     importerar det som ändrats, bilder på trappräckena, lägger in i mod\
    python tools\forskola\in_i_mod.py slot,meny[,nat]  bara småsakernas menybilder tas om
    python tools\forskola\in_i_mod.py slot[,nat]      väntar på turen: bygger menybilderna, lägger in allt, provar ur mod\ (och server med två klienter)
Bara förskolans filer rörs; raderna läggs till sist i registret."""
import re, shutil, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_forskola as F  # noqa: E402
import gm_objekt  # noqa: E402
from namn import NAMN  # noqa: E402
from PIL import Image  # noqa: E402
K, gen, MOD, SRC, TMP, skriv = F.K, F.gen, F.MOD, F.SRC, F.TMP, F.skriv
BILD = "UI/Textures/EditorPreviews/SkandinaviskaObjekt"
CONF = MOD / "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf"
SKOTT = {**{n: "gm_" + F.kort(n) for n in F.SAKER}, "SO_Forskola_01_Gard": "gm_gard", "SO_Forskolegard_01": "gm_yta", "SO_Forskola_01_Backe": "gm_backe", "SO_Forskola_01_Gard_Backe": "gm_gardbacke"}
bref = lambda n: f'{{{K.gid("BILD" + n)}}}{BILD}/{n}.edds'
NY = re.compile(r"/Nordic/Forskola/|SkandinaviskaObjekt/(E_SO_Forskol|SO_Forskol|SO_Fsk_)")


def bilder():
    mall = (MOD / BILD / "SO_Lek_Alg.edds.meta").read_text(encoding="utf-8")
    ark = Image.new("RGB", (2000, 188 * -(-len(SKOTT) // 8)))
    for i, (n, s) in enumerate(SKOTT.items()):
        im = Image.open(TMP / f"shots/{s}.png").convert("RGB")
        x0, y0, x1, y1 = K.VY                                              # 3D-vyn i fönstret, mätt i en bild
        assert im.size == K.FONSTER, im.size
        b, m = (y1 - y0) * 4 // 3, (x0 + x1) // 2
        im = im.crop((m - b // 2, y0, m + b // 2, y1)).resize((400, 300), Image.LANCZOS)
        p = SRC / BILD / f"{n}.tif"
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p)
        p.with_name(f"{n}.edds.meta").write_text(re.sub(r'Name "[^"]+"', lambda _: f'Name "{bref(n)}"', mall, count=1), encoding="utf-8", newline="\n")
        ark.paste(im.resize((250, 188)), (i % 8 * 250, i // 8 * 188))
    ark.save(TMP / "menybilder.jpg", quality=88)


def importera_bilder():
    bilder()
    shutil.rmtree(SRC / "Scripts", ignore_errors=True)                              # importen ska inte falla på provskriptet
    F.lampskript()
    return K.imp((), [SRC / BILD / f"{n}.tif" for n in SKOTT])


def installera():
    n = 0
    for d in ("Assets", "Prefabs", "UI"):
        for f in sorted((SRC / d).rglob("*")):
            if f.is_file():
                rel = f.relative_to(SRC).as_posix()
                assert NY.search(rel), rel
                m = MOD / rel
                if not m.exists() or m.read_bytes() != f.read_bytes():
                    m.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, m)
                    n += 1
    for r in F.SKRIPT:
        skriv(MOD / r, (HERE / Path(r).name).read_text(encoding="utf-8"))
    print("filer lagda i mod", n)
    mf = K.ROOT / "tools/gm/matt.txt"                                       # delas med andra: läs om strax före
    t = mf.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    t = "".join(r for r in t.splitlines(True) if not (r.startswith("M|") and "/Nordic/Forskola/" in r))
    mf.write_bytes((t + ("" if t.endswith("\n") else nl) + "".join("|".join(F.TIT[x]) + nl for x in F.SAKER)).encode("utf-8"))
    K.gor_e.kalla(MOD)
    titel = lambda x: NAMN.get(x) or gm_objekt.NAMN[x]
    res = F.e_filer(MOD, titel, lambda x: bref(x.removeprefix("E_")), lambda x: "103")
    c = CONF.read_text(encoding="utf-8")
    nya = "".join(f'  "{r}"\n' for r in res if r not in c)
    i = c.rindex(" }\n}")
    CONF.write_text(c[:i] + nya + c[i:], encoding="utf-8", newline="\n")
    print("rader i registret", c.count("PrefabsEditable"), "+", nya.count("\n"))
    return True


def ur_mod(steg="spel1"):
    """Provaddonet utan egna tillgångar: allt läses ur mod\\ med Game Master-listans egna filer."""
    F.bygg(steg)
    ny = TMP / "addons2/SO_MiljoProv"
    shutil.rmtree(ny, ignore_errors=True)
    for d in ("Scripts", "Worlds"):
        shutil.copytree(SRC / d, ny / d)
    for r in F.SKRIPT:
        (ny / r).unlink(missing_ok=True)                                           # finns i mod\ nu
    shutil.copyfile(SRC / "addon.gproj", ny / "addon.gproj")
    K.SRC = ny


def bilder_ur_mod(steg="racke"):
    ur_mod(steg)
    ok = K.spel(rensa=False)
    t = (TMP / "wb_park.log").read_text(encoding="utf-8", errors="replace")
    fel = re.findall(r"\[SO\] MI (FEL .*)", t) + re.findall(r"cannot be combined.*", t)
    print(steg, len(fel), "fel", fel[:5], flush=True)
    return ok and not fel


def menyimport():
    K.SRC = SRC                                                                     # ur_mod bytte till det tomma provaddonet
    return importera_bilder()


def slot(nat, meny="gm", imp=False):
    while not K.M.min_tur():
        time.sleep(3)
    print("MIN TUR", time.strftime("%H:%M:%S"), flush=True)
    try:
        with K.wb.WorkbenchLock(K.WBQ / "wb.lock", K.SESSION):
            def prov():
                ur_mod()
                return K.spel(rensa=False)
            if meny in ("slit2", "slit3", "slit4"):
                steg = (("import", F.importera), ("installera", installera), ("menybilder", lambda: bilder_ur_mod(meny)), ("menyimport", menyimport), ("lagg in", installera))
            elif meny == "racke":
                steg = (("import", F.importera), ("installera", installera), ("menybilder", lambda: bilder_ur_mod("meny")), ("menybilder 2", lambda: bilder_ur_mod("meny2")), ("menyimport", menyimport), ("lagg in", installera), ("bilder", bilder_ur_mod))         # aldrig samma filer i mod\\ och provaddonet: spelet slår ihop dem och får dubbla komponenter
            else:
                steg = None
            for s, f in steg or (*((("import", F.importera),) if imp else ()), *((("menybilder", lambda: F.spel(meny)), ("bilder", importera_bilder), ("installera", installera)) if meny != "bara" else ()), *((("prov", prov),) if meny == "gm" else (("addon", lambda: ur_mod() or True),)), *((("nat", lambda: F.nat(False)),) if nat else ())):
                ok = f()
                print("STEG", s, "OK" if ok else "FEL", time.strftime("%H:%M:%S"), flush=True)
                if not ok:
                    return 1
        return 0
    finally:
        q = K.WBQ / "queue.txt"
        q.write_bytes(b"".join(r for r in q.read_bytes().splitlines(keepends=True) if r.split(b"|")[0].strip() != K.SESSION.encode()))
        print("WB KLAR", time.strftime("%H:%M:%S"), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(slot("nat" in sys.argv[1], "slit2" if "slit2" in sys.argv[1] else "slit3" if "slit3" in sys.argv[1] else "slit4" if "slit4" in sys.argv[1] else "racke" if "racke" in sys.argv[1] else "bara" if "bara" in sys.argv[1] else "meny" if "meny" in sys.argv[1] else "gm", "import" in sys.argv[1]) if sys.argv[1].startswith("slot") else bilder())
