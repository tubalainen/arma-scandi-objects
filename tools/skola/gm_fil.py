r"""Skolans Game Master-filer (E_SO_Skola_*.et) räknade ur husen som de är nu.

Filen pekar ut husets barn med ID och ger dem Hierarchy. Ett barn som saknas där stannar kvar när huset flyttas i Game Master
och kan bli stående efter rivning (fem krokrader, Workbench 2026-12-31). Därför körs den sist i gen_skola.py, och proven vägrar starta med gamla filer.
    python tools\skola\gm_fil.py [kontroll]
"""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mod/SkandinaviskaObjekt"
sys.path[:0] = [str(ROOT / "tools/gm")]
import gor_e  # noqa: E402


def filer():
    """(fil, texten som den ska vara) för båda varianterna. Namn, bild och etiketter tas ur den fil som finns."""
    gor_e.kalla(MOD)
    for f in sorted((MOD / "PrefabsEditable").rglob("E_SO_Skola_*.et")):
        g = f.read_text(encoding="utf-8"); et, tema = re.search(r"m_aAuthoredLabels \{\s+(\d+) (\d+)", g).groups()
        yield f, g, gor_e.gor(re.match(r'\w+ : "([^"]+)"', g)[1], re.search(r'Name "([^"]+)"', g)[1], tema, re.search(r'm_Image "([^"]+)"', g)[1], (0, 0, 0), (54, 0, 0), et)


def gamla():
    return [f.name for f, g, ny in filer() if g.rstrip() != ny.rstrip()]


def skriv():
    for f, g, ny in filer():
        if g.rstrip() != ny.rstrip(): f.write_text(ny, encoding="utf-8", newline="\n"); print("skriven", f.name)


if __name__ == "__main__":
    if sys.argv[1:] != ["kontroll"]: skriv()
    x = gamla(); print("gamla:", x or "inga"); raise SystemExit(bool(x))
