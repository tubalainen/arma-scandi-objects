"""Logens egna saker. y = 0 är väggen, framsidan mot +y, z = 0 golvet."""
import importlib.util, sys
from pathlib import Path
from form import *  # noqa: F401,F403
import form
import ute as lu
_n = importlib.util.spec_from_file_location("verk_inne", Path(__file__).resolve().parents[1] / "verkstad/inne.py"); _u = importlib.util.spec_from_file_location("ute", Path(__file__).resolve().parents[1] / "verkstad/ute.py")
sys.modules["ute"] = importlib.util.module_from_spec(_u); _u.loader.exec_module(sys.modules["ute"]); vi = importlib.util.module_from_spec(_n); _n.loader.exec_module(vi); sys.modules["ute"] = lu
S_, K_, TR = "platsvart", "farg:", "lbrada"


def krok(x, z, y=.022):
    ror([(x, y - .004, z + .035), (x, y + .055, z + .028), (x, y + .070, z + .052)], .0065, S_, 8, .02)


def redskapsbrada():
    """Två bräder på väggen: redskapen hänger med skaften mellan träpinnar (egna prefabs ställs framför)."""
    for z, h in ((1.16, .11), (.30, .09)): lada(-1.45, 1.45, .0, .022, z, z + h, TR, .004, adr=0, k="wood")
    for x in (-1.15, -.70, -.25, .20, .65, 1.10):
        for s in (-.040, .040): ror([(x + s, .016, 1.215), (x + s, .115, 1.235)], .010, "bjork", 8)
        if form.LOD < 2: [klump(x + .17, .022, z, .006, .003, .006, S_) for z in (1.19, 1.24)]


def repkrokar():
    """Krokbräda med ihoprullat rep, grimma och stallykta."""
    lada(-.62, .62, .0, .022, -.055, .055, TR, .004, adr=0); [krok(x, -.02) for x in (-.45, -.05, .38)]
    for i in range(5):                                                                 # repet hänger i slingor över kroken
        a, h, y = .085 + .008 * i, .25 + .018 * ((i * 3) % 5), .046 + .010 * i; n = nn(26, 10); ror([(-.45 + a * sin(t) * (1 - .25 * cos(t)) + .004 * sin(3 * t + i), y + .004 * cos(2 * t + i), .018 - h + h * cos(t)) for t in (2 * pi * k / n for k in range(n + 1))], .0075, K_ + "creme", 7)
    ror([(-.53, .070, -.17), (-.45, .100, -.185), (-.37, .070, -.17), (-.45, .038, -.160), (-.53, .070, -.17)], .008, K_ + "creme", 7, .03)
    for d, r in ((0, 0), (.010, .025)):                                                  # grimman: nosrem, kindremmar och nackrem i brunt läder
        ror([(-.05, .060 + d, .012), (-.13 - r, .056 + d, -.16), (-.115 - r, .060 + d, -.33), (.015 + r, .060 + d, -.33), (.03 + r, .056 + d, -.16), (-.05, .060 + d, .012)], .0095, K_ + "brun", 8, .05, ovalt=.5)
    ror([(-.135, .064, -.20), (-.05, .085, -.215), (.035, .064, -.20)], .0095, K_ + "brun", 8, .05, ovalt=.5)
    for x in (-.135, .035): svarv_ring(x, .068, -.20)
    with at(.38, .078, -.36):                                                          # stallyktan
        svarv([(.0, 0), (.070, .0), (.074, .012), (.066, .045), (.030, .060)], K_ + "rod", 20, 40); svarv([(.030, .058), (.050, .075), (.056, .115), (.046, .155), (.032, .170)], "glas", 18, 60, tat=False); svarv([(.034, .168), (.058, .178), (.040, .205), (.020, .215), (.022, .235), (.0, .240)], K_ + "rod", 20, 40)
        cyl(0, 0, .055, .085, .008, "stal", 10)
        for s in (-1, 1): ror([(s * .068, 0, .04), (s * .074, 0, .12), (s * .050, 0, .205)], .005, K_ + "rod", 7, .04)
        ror([(-.060, 0, .19), (-.055, 0, .30), (0, -.005, .368), (.055, 0, .30), (.060, 0, .19)], .0028, "stal", 6, .08)


def svarv_ring(x, y, z, r=.017): n = nn(14, 8); ror([(x + r * cos(t), y, z + r * sin(t)) for t in (2 * pi * k / n for k in range(n + 1))], .0032, "stal", 6)


def brador():
    """Virkesrester staplade på två strön längs väggen."""
    for x in (-.70, .66): lada(x - .04, x + .04, .05, .52, 0, .06, TR, .004, adr=1)
    for i, (x0, x1, y, w, z, t) in enumerate(((-1.7, 1.6, .06, .14, .06, .03), (-1.5, 1.75, .215, .14, .06, .03), (-1.65, 1.4, .37, .15, .06, .03), (-1.6, 1.3, .07, .15, .0905, .025), (-1.3, 1.65, .24, .14, .0905, .028), (-1.55, .7, .12, .14, .1195, .025), (-1.05, 1.5, .30, .12, .1195, .025))):
        with at(0, 0, 0, rz=(.5, -.4, .3, 1.1, -.8, 1.6, -1.2)[i]): lada(x0 * .60, x1 * .60, y, y + w, z, z + t, TR, .003, adr=0)
    kol(-1.05, 1.05, .05, .52, 0, .145, "wood")


INNE = {"Redskapsbrada": (redskapsbrada,), "Repkrokar": (repkrokar,), "Brador": (brador,)}
