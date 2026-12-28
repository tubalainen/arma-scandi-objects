r"""Nya bilder av lekplatsen till Game Master-listan. Lånar stegen ur tools\gm\run_gm.py men kör på en egen kopia av modden.

    python tools\utemiljo\lek_gmbild.py forbered    kopia, bildvärldar och kameralägen (utan Workbench)
    python tools\utemiljo\lek_gmbild.py slot        väntar på sin tur (nordic-lekplats): tar bilderna, importerar, lägger dem i mod\
Bildernas GUID är kvar, så E_-filerna behöver inte skrivas om.
"""
import os, re, shutil, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gm"))
import run_gm as R  # noqa: E402
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NAMN = ["SO_Lekplats_01", *(f"SO_Lek_{n}" for n in ("Gungor", "Torn", "Sandlada", "Alg", "Skylt"))]
R.TMP = R.ROOT / ".tmp/lekplats/gm"
R.KOPIA = R.TMP / "mod/SkandinaviskaObjekt"
R.SESSION = "nordic-lekplats"
os.environ["GM_BARA"] = ",".join(NAMN)
varldar_gm = R.varldar


def varldar():
    """Föremålen står annars i högt gräs (sandlådan syns inte): flytta raden till betongen runt x 1705."""
    varldar_gm()
    _, g = R.matt()
    mark = lambda x: g[min(g, key=lambda k: abs(k - x))]
    lf, sf = R.KOPIA / "Worlds/SO_Bild_S_Layers/default.layer", R.TMP / "shots.txt"
    lager, rader = lf.read_text(encoding="utf-8"), []
    for r in sf.read_text(encoding="utf-8").splitlines():
        n, pos, d, v = r.split("|")
        if "SO_Bild_S" in v:
            m = re.search(rf" {n}_BILD : [^\n]+\n coords (\S+) (\S+)", lager)
            x = float(m[1])
            ny = 1687 + (x - 1450)
            dy = mark(ny) - mark(x)
            lager = lager[:m.start(1)] + f"{ny} {float(m[2]) + dy:.3f}" + lager[m.end(2):]
            q = [float(k) for k in pos.split()]
            pos = f"{q[0] + ny - x:.3f} {q[1] + dy:.3f} {q[2]:.3f}"
        rader.append("|".join((n, pos, d, v)))
    lf.write_text(lager, encoding="utf-8", newline="\n")
    sf.write_text("\n".join(rader) + "\n", encoding="utf-8", newline="\n")


R.varldar = varldar


def forbered():
    shutil.rmtree(R.TMP, ignore_errors=True)
    shutil.copytree(R.MOD, R.KOPIA, ignore=shutil.ignore_patterns("Worlds"))
    for f in (R.KOPIA / R.BILD).glob("*.edds"):            # annars importeras alla: kopian har samma tid på .tif och .edds
        f.touch()
    R.varldar()


def bilder():
    for f in (R.TMP / "ra").glob("*.png"):
        f.unlink()
    R.bilder()
    R.imp()
    for n in NAMN:
        for s in (".tif", ".edds"):
            a, b = (m / R.BILD / (n + s) for m in (R.KOPIA, R.MOD))
            assert a.stat().st_size == b.stat().st_size, a.name
    for n in NAMN:
        for s in (".tif", ".edds"):                        # .edds sist: ska vara nyare än bilden
            shutil.copyfile(R.KOPIA / R.BILD / (n + s), R.MOD / R.BILD / (n + s))
    print(len(NAMN), "bilder lagda i mod")


if sys.argv[1] == "forbered":
    forbered()
else:
    R.STEG["lek"] = bilder
    sys.argv[1:] = ["slot", "lek"]
    R.main()
