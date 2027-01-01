"""Fyrarnas inredning. y = 0 är väggen, framsidan mot +y, z = 0 golvet (väggsaker: mitten). Tärnholmen har vaktrum, Kråkskär är öppen för besökare, de två små är obemannade och har bara teknik."""
import importlib.util, sys
from pathlib import Path
from form import *  # noqa: F401,F403
import form, patina
_s = importlib.util.spec_from_file_location("nat_inne", Path(__file__).resolve().parents[1] / "nat/inne.py"); _u = sys.modules["ute"]
_n = importlib.util.spec_from_file_location("nat_ute", Path(__file__).resolve().parents[1] / "nat/ute.py"); sys.modules["ute"] = importlib.util.module_from_spec(_n); _n.loader.exec_module(sys.modules["ute"])
ni = importlib.util.module_from_spec(_s); _s.loader.exec_module(ni); sys.modules["ute"] = _u; bi = ni.bi
_p = importlib.util.spec_from_file_location("stad_inne", Path(__file__).resolve().parents[1] / "stad/inne.py"); si = importlib.util.module_from_spec(_p); _p.loader.exec_module(si); sys.modules["ute"] = _u
ATLAS = 1024 / 1024                                                                  # bildens höjd / bredd
S_, K_, BJ, G_ = "platsvart", "farg:", "bjork", "fgraf"
ni.G_ = G_                                                                          # journalerna ligger i fyrarnas egen bild


def ram(n, x, z, w, h, y=0., f="malat_falu", b=.028):
    """Tavla i trälist, bilden bakom listen."""
    lada(x - w / 2, x + w / 2, y, y + .010, z - h / 2, z + h / 2, K_ + "creme", 0); bild(n, x, y + .012, z, w, h, G_)
    for q in ((x - w / 2 - b, x + w / 2 + b, z + h / 2 - .004, z + h / 2 + b, 0), (x - w / 2 - b, x + w / 2 + b, z - h / 2 - b, z - h / 2 + .004, 0), (x - w / 2 - b, x - w / 2 + .004, z - h / 2, z + h / 2, 2), (x + w / 2 - .004, x + w / 2 + b, z - h / 2, z + h / 2, 2)): lada(q[0], q[1], y, y + .022, q[2], q[3], f, .004, adr=q[4])


def bordslampa(x, y, z, rz=0):
    with at(x, y, z, rz=rz):
        svarv([(0, 0), (.075, 0), (.078, .012), (.03, .022), (0, .024)], K_ + "gron", 24, 40); ror([(0, 0, .02), (0, -.02, .20), (0, .02, .34), (0, .10, .40)], .006, "stal", 8, .05)
        with at(0, .12, .385, rx=24): svarv([(.012, .045), (.03, .04), (.078, -.035), (.074, -.036), (.028, .032)], K_ + "gron", 24, 40, tat=False); svarv([(0, -.028), (.022, -.018), (.024, .0), (.014, .024)], "lyse", 14)


def kikare(x, y, z, rz=0):
    with at(x, y, z, rz=rz):
        for s in (-1, 1):
            with at(s * .034, 0, .030, rx=90): svarv([(0, -.085), (.026, -.085), (.029, -.08), (.029, -.02), (.021, .01), (.017, .05), (.021, .055), (.021, .072), (0, .072)], S_, 18, 40)
        lada(-.030, .030, -.03, .022, .020, .040, S_, .006); ror([(-.06, .0, .03), (-.12, .05, .006), (-.05, .14, .005), (.06, .13, .005), (.12, .03, .006), (.06, .0, .03)], .0035, K_ + "brun", 6, .04)


def vaktbord():
    """Fyrvaktarens skrivbord: journal, lampa, kikare, pennburk och en mugg."""
    lada(-.64, .64, .03, .66, .735, .765, "malat_falu", .006, adr=0); lada(-.574, .199, .052, .07, .30, .734, "malat_falu", .004, adr=0)
    for x in (-.60, .20): lada(x, x + .025, .05, .63, 0, .735, "malat_falu", .004, adr=2)
    lada(.575, .60, .05, .63, 0, .735, "malat_falu", .004, adr=2); lada(.2255, .5745, .072, .598, .052, .07, "malat_falu", .003)
    for i, (a, b) in enumerate(((.08, .30), (.31, .51), (.52, .725))): lada(.23, .57, .60, .622 + .004 * (i == 1), a, b, "malat_falu", .005, adr=0); ror([(.35, .622, (a + b) / 2), (.36, .648, (a + b) / 2), (.44, .648, (a + b) / 2), (.45, .622, (a + b) / 2)], .006, "stal", 8, .01); patina.marke(f"nott{i % 2}", .40, (a + b) / 2, .16, .12, y=.6275)
    ni.bok("journal", -.10, .36, .765, .44, 4); ni.penna(.18, .42, .766, 28, "svart"); bordslampa(-.50, .20, .765, 200); kikare(.44, .30, .765, 24); bi.mugg(.50, .52, .765, "bla", 40, kaffe=True)
    with at(.26, .16, .765):
        svarv([(.034, 0), (.036, .004), (.036, .095), (.032, .095), (.032, .01)], K_ + "rod", 18, tat=False)
        for i, f in enumerate(("gul", "bla", "svart")): ror([(-.012 + .012 * i, .006 * i, .01), (-.022 + .02 * i, .01 * i - .006, .165 + .008 * i)], .0036, K_ + f, 6)
    kol(-.64, .64, .03, .66, .72, .765, "wood"); kol(.20, .60, .05, .63, 0, .72, "wood"); kol(-.60, -.57, .05, .63, 0, .72, "wood")


def barometer():
    """Barometer i mässing på träplatta."""
    with at(0, 0, 0, rx=-90): svarv([(0, 0), (.115, 0), (.120, .006), (.112, .018), (0, .018)], "malat_falu", 32, 30); svarv([(.098, .018), (.098, .040), (.090, .046), (.084, .040), (.084, .030)], "guld", 32, 30, tat=False)
    a, b, c, d = form.R["barometer"]; n = 32                                          # rund tavla: en fyrkantig stack ut i hörnen utanför mässingsringen
    P = [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]; form.MOD.f.append(([form.E(form.T[-1] @ form.Vector((.087 * x, .031, .087 * z))) for x, z in P], [((a + c) / 2 - (c - a) / 2 * x, (b + d) / 2 + (d - b) / 2 * z) for x, z in P], form.E(form.T[-1].to_3x3().normalized() @ form.Vector((0, 1, 0))), G_, (form.LOD,), None))


def rockar():
    """Krokbräda med två oljerockar, sydväst och ett par stövlar under."""
    lada(-.42, .42, 0, .022, 1.72, 1.83, "malat_ljus", .005, adr=0)
    for x in (-.30, -.10, .10, .30): ror([(x, .02, 1.79), (x, .075, 1.785), (x, .092, 1.81)], .007, S_, 8, .02); klump(x, .093, 1.813, .010, .010, .010, S_)
    bi.larmjacka(-.27, .0, 1.80, 1, 0, "frock", False); bi.larmjacka(.12, .0, 1.80, 3, 0, "frock", False)
    for x, r in ((-.16, 8), (-.03, -5)): bi.stovel(x, .17, 0, "gron", r, .34, oppen=True)
    ni.slinga(.345, 1.79, .15, K_ + "creme", 6, 2.1, 1.5)


def tross():
    """Grov tross i rulle på golvet."""
    n = 9 if form.LOD == 0 else 4 if form.LOD == 1 else 2
    for i in range(n):
        r = .24 - .012 * (i % 3) + .006 * (i % 2); z = .022 + .036 * (i * (9 / n) // 1) * .62; m = form.nn(40, 10); ror([((r + .008 * sin(3 * a + i)) * cos(a), (r + .008 * cos(2 * a + i)) * sin(a), z + .006 * sin(2 * a + i)) for a in (2 * pi * k / m for k in range(m + 1))], .021, K_ + "creme", 8)
    ror([(.20, .10, .20), (.30, .16, .10), (.42, .12, .02), (.55, .20, .02)], .020, K_ + "creme", 8, .06); kol(-.27, .27, -.27, .27, 0, .24, "wood")


def elskap():
    """Fyrens automatik: grått plåtskåp med lampor, vred och kabelrör upp längs väggen."""
    lada(-.25, .25, .012, .20, -.36, .36, "fgram", .008); lada(-.225, .225, .196, .212, -.335, .335, "fgram", .005)
    for z in (-.24, .24): cyl(-.232, .208, z - .04, z + .04, .008, "stal", 12)
    with at(.185, .212, -.02, rx=-90): svarv([(.022, 0), (.022, .006), (.015, .010), (0, .010)], "stal", 18, 40)
    lada(.180, .190, .220, .231, -.038, -.002, K_ + "svart", .003)
    for i in range(6 if form.LOD < 2 else 0): lada(-.13, .13, .211, .2145, -.29 + .022 * i, -.282 + .022 * i, K_ + "svart", 0)
    for i, f in enumerate(("gron", "rod")):
        with at(-.10 + .09 * i, .212, .20, rx=-90): svarv([(.017, 0), (.017, .005), (.011, .013), (0, .016)], K_ + f, 16, 60)
    patina.marke("nott0", .17, -.03, .16, .18, y=.2125)
    for x in (-.12, .10): ror([(x, .05, .355), (x, .05, .80), (x, .035, 1.55)], .014, "stal", 10, .05); [lada(x - .028, x + .028, .012, .07, z - .009, z + .009, "stal", .002) for z in (.62, 1.2) if form.LOD < 2]
    kol(-.25, .25, 0, .21, -.36, .36, "metal")


def batterier():
    """Reservbatterier på en låg träbänk, med kablar."""
    lada(-.42, .42, .03, .33, .13, .155, BJ, .004, adr=0); [lada(x - .03, x + .03, .04, .32, 0, .13, BJ, .004, adr=1) for x in (-.34, .34)]
    for i in range(3):
        x = -.27 + i * .27; lada(x - .105, x + .105, .08, .27, .155, .34, K_ + ("svart" if i != 1 else "morkgra"), .008); lada(x - .108, x + .108, .076, .274, .3265, .352, K_ + "morkgra", .006)
        for s, f in ((-1, "rod"), (1, "bla")): cyl(x + s * .065, .13, .35, .378, .011, "stal", 12); cyl(x + s * .065, .13, .352, .362, .018, K_ + f, 12)
        if i < 2: ror([(x + .065, .13, .374), (x + .10, .15, .41), (x + .17, .15, .41), (x + .205, .13, .374)], .008, K_ + "svart", 8, .03)
    # kablarna går i klammer längs väggen upp i elskåpets botten (skåpet hänger 0,92 m över golvet)
    ror([(-.335, .13, .374), (-.36, .09, .44), (-.30, .05, .54), (-.06, .06, .70), (-.045, .09, .94)], .009, K_ + "rod", 8, .06); ror([(.335, .13, .374), (.36, .09, .44), (.30, .05, .54), (.06, .06, .70), (.045, .09, .94)], .009, K_ + "svart", 8, .06); lada(-.10, .10, .015, .075, .690, .712, "stal", .003); kol(-.42, .42, .03, .33, 0, .37, "metal")


def gastbord():
    """Besöksbordet: gästbok, penna i snöre, bössa för fyrens vänner och en hög broschyrer."""
    lada(-.50, .50, .02, .46, .72, .748, BJ, .006, adr=0); lada(-.45, .45, .05, .075, .62, .72, BJ, .004, adr=0); lada(-.45, .45, .41, .432, .62, .72, BJ, .004, adr=0)
    for x in (-.45, .45):
        for y in (.05, .43): lada(x - .024, x + .024, y - .024, y + .024, 0, .72, BJ, .004, adr=2)
        lada(x - .011, x + .011, .07, .41, .62, .72, BJ, .003, adr=1)
    ni.bok("gastbok", .10, .235, .748, .42, -5); ror([(-.17, .09, .752), (-.15, .22, .752), (-.18, .34, .752)], .0014, K_ + "creme", 4, .03); ni.penna(-.17, .37, .749, -14, "bla")
    with at(-.36, .19, .748, rz=6): lada(-.065, .065, -.05, .05, 0, .15, K_ + "rod", .008); lada(-.022, .022, -.003, .003, .146, .1515, K_ + "svart", 0); lada(-.042, .042, .049, .0515, .055, .105, K_ + "creme", 0)
    a, b, c, d = form.R["broschyr"]
    for i in range(4 if form.LOD == 0 else 1):                                      # broschyrer
        with at(.40 - .004 * i, .18 + .006 * (i % 2), .748 + .004 * i, rz=-8 + 5 * i): lada(-.05, .05, -.074, .074, 0, .0035, K_ + "creme", 0); ruta([(.05, .074, .0052), (-.05, .074, .0052), (-.05, -.074, .0052), (.05, -.074, .0052)], [(a, b), (c, b), (c, d), (a, d)], G_, (0, 0, 1)) if i == 3 or form.LOD else None
    kol(-.50, .50, .02, .46, .70, .75, "wood"); [kol(s * .45 - .03, s * .45 + .03, .03, .45, 0, .70, "wood") for s in (-1, 1)]


def livvastar():
    """Bräda med livboj, båtshake och en räddningslina."""
    lada(-.50, .50, 0, .020, 1.62, 1.72, "malat_ljus", .005, adr=0); ute = sys.modules["ute"]
    with at(0, .015, 1.28): ute.livboj(.12, 0, 0)
    ni.slinga(-.36, 1.68, .19, K_ + "gul", 6, .7, 1.6); ror([(-.36, .02, 1.67), (-.36, .085, 1.665), (-.36, .10, 1.69)], .007, "stal", 8, .02)


def matt(n, w): a, b, c, d = form.R[n]; return w * (d - b) * ATLAS / (c - a)


def tavlor(L):
    for n, x, z, w, f in L: ram(n, x, z, w, matt(n, w), f=f)


INNE = {"Vaktbord": (vaktbord,), "Barometer": (barometer,), "Rockar": (rockar,), "Tross": (tross,), "Elskap": (elskap,), "Batterier": (batterier,), "Gastbord": (gastbord,), "Livrakning": (livvastar,),
        "Sjokort": (tavlor, (("sjokort", 0, 0, .92, "malat_falu"),)), "Historia": (tavlor, (("p_historia", 0, 0, .52, "malat_ljus"),)), "Karaktar": (tavlor, (("p_karaktar", 0, 0, .34, "malat_falu"),)),
        "Foto_1": (tavlor, (("foto1", 0, 0, .44, "malat_falu"),)), "Foto_2": (tavlor, (("foto2", 0, 0, .32, "malat_falu"),)), "Foto_3": (tavlor, (("foto3", 0, 0, .40, "malat_falu"),))}


def _anv(fn, sort, niva):
    def g(*a, **k):
        with form.slitet(sort, niva, kant=0, bar=True): fn(*a, **k)
    return g


INNE.update({"Historia_T": (tavlor, (("p_historia_t", 0, 0, .52, "malat_falu"),)), **{"Karaktar_" + k: (tavlor, (("p_karaktar_" + k.lower(), 0, 0, .34, "malat_falu"),)) for k in "SOB"}, "Dunkar": (bi.dunkar,), "Brandslackare": (bi.brandslackare,), "Pinnstol": (si.pinnstol,)})
NOTT = ("Tross", "Batterier", "Dunkar", "Brandslackare", "Pinnstol", "Livrakning", "Rockar", "Gastbord")
INNE = {n: (_anv(v[0], {"Pinnstol": "tra", "Brandslackare": "plat"}.get(n, "plast"), 1 if n in NOTT else 0), *v[1:]) for n, v in INNE.items()}
