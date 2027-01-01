"""De tre hushållens egna saker, så att inget hem är en kopia: a = pensionären, b = barnfamiljen, c = musikläraren. kafe = konditoriets kapphylla.
Papper och tyger i materialet hgraf (tex_hem.py)."""
from inne import *  # noqa: F401,F403
import inne
from inne import B, INNE, K_, S_, RF, BJ, G_, rnd, form
hb = lambda n, x, y, z, w, h: bild(n, x, y, z, w, h, "hgraf")
LJ = "malat_ljus"


def papper(n, x, y, z, w, h, rz=0):
    with at(x, y, z, rz=rz, rx=90): hb(n, 0, 0, 0, w, h)


# ---- lösa saker
def kastrull(x, y, z, r, h, f, lock=True, mat=None):
    m = mat or K_ + f; svarv([(r * .9, 0), (r * .96, .004), (r, h - .004), (r + .004, h), (r - .004, h), (r - .007, .008), (0, .008)], m, 24, 50, x=x, y=y, z=z, tat=False)
    [ror([(x + s * (r - .001), y - .03, z + h * .8), (x + s * (r + .035), y - .025, z + h * .82), (x + s * (r + .035), y + .025, z + h * .82), (x + s * (r - .001), y + .03, z + h * .8)], .005, K_ + "svart", 6, .012) for s in (-1, 1)]
    if lock: svarv([(r + .002, 0), (r * .92, .010), (r * .4, .020), (.010, .022), (.009, .034), (.016, .040), (.014, .046), (0, .047)], m, 24, 50, x=x, y=y, z=z + h, tat=False)


def stekpanna(x, y, z, r=.115, rz=25):
    with at(x, y, z, rz=rz): svarv([(r * .78, 0), (r, .034), (r + .003, .034), (r - .006, .030), (r * .74, .006), (0, .006)], K_ + "svart", 26, 50, tat=False); ror([(0, r - .01, .028), (0, r + .06, .040), (0, r + .17, .048)], .010, K_ + "svart", 8, .03, ovalt=.6)


def kaffepanna(x, y, z, f="bla", rz=0):
    """Emaljerad kaffepanna med pip, lock och bygel."""
    with at(x, y, z, rz=rz):
        svarv([(.072, 0), (.080, .006), (.078, .05), (.058, .115), (.050, .128), (.052, .131), (.046, .131), (0, .131)], K_ + f, 24, 50, tat=False); svarv([(.052, .131), (.044, .140), (.012, .150), (.008, .156), (.013, .164), (0, .168)], K_ + f, 20, 50, tat=False)
        ror([(0, .066, .045), (0, .098, .075), (0, .110, .118)], .016, K_ + f, 10, .03, r1=.009); ror([(0, -.054, .112), (0, -.098, .112), (0, -.106, .060), (0, -.076, .030)], .007, K_ + "svart", 8, .02)


def flaska(x, y, z, f="gron", h=.30, r=.037, etikett="creme"):
    svarv([(r * .9, 0), (r, .006), (r, h * .56), (r * .80, h * .66), (r * .38, h * .76), (r * .36, h * .95), (r * .42, h * .96), (r * .42, h), (0, h)], K_ + f, 20, 60, x=x, y=y, z=z); svarv([(r + .0006, h * .16), (r + .0006, h * .46)], K_ + etikett, 20, 60, x=x, y=y, z=z, tat=False)


def glas_(x, y, z, r=.032, h=.10, saft=None):
    svarv([(r * .8, 0), (r, h), (r - .002, h), (r * .8 - .002, .006), (0, .006)], "glas", 16, 60, x=x, y=y, z=z, tat=False)
    if saft: svarv([(0, .008), (r * .8 - .003, .008), (r * .92, h * .6), (0, h * .6)], K_ + saft, 14, 60, x=x, y=y, z=z)


def tekopp(x, y, z, f="bla"):
    svarv([(.03, 0), (.066, .009), (.068, .011), (.03, .004), (0, .004)], K_ + f, 20, 50, x=x, y=y, z=z, tat=False); svarv([(.018, 0), (.022, .004), (.038, .028), (.043, .050), (.041, .050), (.034, .026), (0, .010)], K_ + "creme", 20, 60, x=x, y=y, z=z + .005, tat=False); ror([(x + .040, y, z + .045), (x + .062, y, z + .044), (x + .058, y, z + .022), (x + .034, y, z + .020)], .0035, K_ + "creme", 6, .01)


def tallriksstall(x, y, z, farger):
    lada(x - .19, x + .19, y - .14, y + .14, z, z + .010, RF, .003); [ror([(x - .17 + i * .05, y - .13, z + .01), (x - .17 + i * .05, y - .13, z + .095), (x - .17 + i * .05, y + .13, z + .095), (x - .17 + i * .05, y + .13, z + .01)], .003, RF, 6, .01) for i in range(8)]
    for i, f in farger:
        with at(x - .16 + i * .05, y, z + .105, ry=82): svarv([(0, 0), (.06, .003), (.105, .014), (.103, .017), (0, .006)], K_ + f, 20, 50, tat=False)


def ask(x, y, z, w, d, h, f, f2=None, rz=0):
    """Paket eller burk i kartong med ett band i annan färg."""
    with at(x, y, z, rz=rz):
        lada(-w / 2, w / 2, -d / 2, d / 2, 0, h, K_ + f, .002, adr=2)
        if f2: lada(-w / 2 - .0034, w / 2 + .0034, -d / 2 - .0034, d / 2 + .0034, h * .52, h * .80, K_ + f2, 0, adr=0)


def platburk(x, y, z, r, h, f, f2="creme"): cyl(x, y, z, z + h, r, K_ + f, 20, .003), cyl(x, y, z + h, z + h + .014, r + .002, K_ + f2, 20, .003), svarv([(r + .0008, h * .35), (r + .0008, h * .62)], K_ + f2, 20, 60, x=x, y=y, z=z, tat=False)


# ---- köken: bänk x -1,2..1,2, z .895, hyllor till höger 1,442 och 1,772
def koks_a():
    Z = .895; lada(-1.10, -.72, .14, .40, Z, Z + .20, K_ + "creme", .035, adr=0); lada(-1.075, -.745, .399, .404, Z + .03, Z + .165, K_ + "gron", .003, adr=0); ror([(-.95, .404, Z + .12), (-.95, .422, Z + .12), (-.87, .422, Z + .12), (-.87, .404, Z + .12)], .004, RF, 6, .008)           # brödburk
    [platburk(-.60 + i * .115, .17, Z, .052 - i * .004, .15 - i * .022, "bla") for i in range(4)]
    tekopp(-.42, .40, Z), tallriksstall(.80, .27, Z, ((1, "creme"), (3, "creme"))); svarv([(.028, 0), (.030, .05), (.020, .060), (.018, .066), (0, .068)], K_ + "rod", 14, x=1.10, y=.42, z=Z)
    lada(1.03, 1.17, .10, .19, Z, Z + .13, K_ + "brun", .010); bild("radio", 1.10, .193, Z + .065, .125, .105)
    [tekopp(.68 + i * .15, .12, 1.442, "bla") for i in range(4)]; svarv([(.05, 0), (.085, .05), (.088, .09), (.05, .12), (.048, .124), (0, .126)], K_ + "creme", 20, 60, x=.70, y=.12, z=1.772); [svarv([(.07 + .006 * i, 0), (.095, .016), (.093, .018), (.05, .006), (0, .006)], K_ + "bla", 20, 50, x=.98, y=.12, z=1.772 + .012 * i, tat=False) for i in range(5)]
    ror([(-.90, .60, .815), (-.90, .628, .81), (-.90, .632, .825)], .004, RF, 6, .006); B.handduk(-.90, .608, .822, .26, .42, "t_handduk")


def koks_b():
    Z = .895; x = -.98; lada(x - .10, x + .10, .12, .36, Z, .925, K_ + "svart", .008), lada(x - .10, x + .10, .12, .20, .92, 1.22, K_ + "svart", .010), lada(x - .10, x + .10, .12, .34, 1.13, 1.23, K_ + "svart", .012); svarv([(.05, 0), (.066, .02), (.068, .08), (.05, .13), (.052, .14)], "glas", 18, x=x, y=.27, z=.926); svarv([(0, .004), (.062, .004), (.064, .045), (0, .046)], K_ + "brun", 16, x=x, y=.27, z=.926)
    ask(-.74, .20, Z, .19, .06, .29, "gul", "rod", 6), ask(-.55, .17, Z, .17, .055, .25, "orange", "creme", -8); cyl(-.36, .22, Z, Z + .24, .055, K_ + "creme", 20, .004); cyl(-.36, .22, Z, Z + .30, .008, BJ, 8); cyl(-.36, .22, Z, Z + .012, .070, BJ, 20)
    [svarv([(.028, 0), (.033, .07), (.031, .07), (.026, .006), (0, .006)], K_ + f, 16, 60, x=x_, y=y_, z=Z, tat=False) for x_, y_, f in ((-.22, .40, "gron"), (-.62, .43, "gul"), (-.52, .46, "turkos"))]
    tallriksstall(.80, .27, Z, ((0, "rod"), (1, "gron"), (3, "gul"), (5, "creme"), (6, "bla"))); [svarv([(.022, 0), (.026, .004), (.026, .10), (.020, .108), (.020, .125), (.010, .135), (.006, .15), (0, .152)], K_ + "creme", 14, 60, x=1.09 + i * .055, y=.17 + i * .10, z=Z) for i in range(2)]
    [B.mugg(.67 + i * .092, .12 + .02 * (i % 2), 1.442, ("gul", "rod", "turkos", "creme", "gron")[i], 50 * i, i % 3) for i in range(5)]; inne.bocker(.64, .86, .03, 1.772, .22, .15); ask(.98, .12, 1.772, .13, .08, .17, "rosa", "creme", 4), ask(1.12, .12, 1.772, .07, .07, .12, "bla", "gul")
    ror([(-.90, .60, .815), (-.90, .628, .81), (-.90, .632, .825)], .004, RF, 6, .006); B.handduk(-.90, .608, .822, .28, .38, "t_rand")


def koks_c():
    Z = .895
    with at(-.98, .24, Z, rz=20): svarv([(.045, 0), (.036, .075), (.038, .080), (.036, .085), (.046, .160), (0, .160)], RF, 8, 20); svarv([(.046, .160), (.02, .175), (.006, .178), (.010, .192), (0, .194)], RF, 8, 20, tat=False); ror([(0, -.040, .150), (0, -.085, .150), (0, -.075, .080)], .007, K_ + "svart", 6, .015)      # mokabryggare
    flaska(-.80, .16, Z, "gron", .31), flaska(-.70, .15, Z, "gron", .30, .037, "rod"), flaska(-.60, .20, Z, "gul", .25, .030, "gron")
    with at(-.36, .10, Z, rx=-9): lada(-.13, .13, 0, .018, 0, .36, BJ, .006, adr=2)
    with at(-.34, .39, Z, rz=8): lada(-.15, .15, -.10, .10, 0, .018, BJ, .006, adr=0); inne.limpa(-.02, 0, .018, .20, .048, 4, "brun"); ror([(.10, -.08, .024), (.115, .06, .024)], .007, K_ + "svart", 6, ovalt=.6)
    tallriksstall(.80, .27, Z, ((2, "creme"), (4, "ljusgra"))); svarv([(.040, 0), (.052, .004), (.058, .085), (.062, .088), (.054, .088), (.05, .075), (0, .075)], "kruka", 18, x=1.09, y=.22, z=Z, tat=False) if False else svarv([(.040, 0), (.052, .004), (.058, .085), (.062, .088), (.054, .088), (.05, .075), (0, .075)], K_ + "orange", 18, x=1.09, y=.22, z=Z, tat=False)
    [klump(1.09 + .045 * cos(k * 1.26) * (k % 3 + 1) / 2.4, .22 + .045 * sin(k * 1.26) * (k % 3 + 1) / 2.4, Z + .11 + .018 * (k % 4), .022, .018, .012, K_ + "gron", .003, 2) for k in range(14 if form.LOD == 0 else 5)]                       # basilika
    [glas_(.67 + i * .085, .12, 1.442, .030, .11) for i in range(3)]; [tekopp(.96 + i * .15, .12, 1.442, "gron") for i in range(2)]; [cyl(.65 + i * .058, .10, 1.772, 1.86, .021, "glas", 12) or cyl(.65 + i * .058, .10, 1.774, 1.83, .0195, K_ + f, 12) or cyl(.65 + i * .058, .10, 1.86, 1.876, .022, K_ + "svart", 12) for i, f in enumerate(("brun", "orange", "gron", "rod", "gul", "brun", "gron"))]; inne.bocker(1.06, 1.18, .03, 1.772, .22, .15)
    ror([(-.90, .60, .815), (-.90, .628, .81), (-.90, .632, .825)], .004, RF, 6, .006); B.handduk(-.90, .608, .822, .24, .44, "t_filt")


def spis(sort):
    inne.spisen(); Z = .914
    if sort == "a": kaffepanna(-.14, .17, Z, "bla", 40), kastrull(.14, .43, Z, .070, .075, "creme")
    if sort == "b": kastrull(.14, .17, Z, .105, .15, "ljusgra", True, RF), stekpanna(-.14, .42, Z, .120, -100)
    if sort == "c": kastrull(-.14, .17, Z, .098, .10, "orange"), kaffepanna(.14, .43, Z, "ljusgra", -60)


def kylskap(sort):
    f = {"a": "creme", "b": "ljusgra", "c": "creme"}[sort]
    lada(-.30, .30, .02, .58, .03, 1.75, K_ + f, .012, k="metal"); lada(-.297, .297, .582, .632, .06, 1.10, K_ + f, .014), lada(-.297, .297, .582, .632, 1.11, 1.745, K_ + f, .014)
    for z0, z1 in ((.75, 1.05), (1.16, 1.42)): ror([(-.25, .632, z0), (-.25, .668, z0), (-.25, .668, z1), (-.25, .632, z1)], .009, RF, 8, .02)
    for n, x, z, w, h, rz, m in {"a": (("p_inkop", .12, 1.42, .11, .161, -3, "rod"), ("p_vykort1", -.05, 1.60, .148, .104, 4, "bla")), "b": (("p_barn1", .06, 1.55, .26, .183, 3, "gul"), ("p_barn2", .13, 1.29, .15, .20, -5, "rod"), ("p_inkop", -.09, 1.32, .09, .132, 2, "gron"), ("p_almanacka", .10, .88, .15, .247, 0, "bla")), "c": (("p_konsert", .10, 1.44, .18, .252, 2, "svart"), ("p_vykort2", .12, .98, .148, .104, -4, "rod"), ("p_vykort1", -.04, .84, .148, .104, 5, "gul"))}[sort]:
        with at(x, .6335, z, ry=rz): hb(n, 0, 0, 0, w, h); klump(0, .006, h / 2 - .014, .012, .007, .012, K_ + m, 0, 1)
    if sort == "a": svarv([(.10, 0), (.135, .05), (.137, .05), (.10, .008), (0, .008)], "bjork", 20, 50, x=0, y=.30, z=1.75, tat=False)
    if sort == "b": ask(-.12, .28, 1.75, .30, .22, .14, "turkos", "creme", 5), ask(.14, .30, 1.75, .16, .20, .20, "gul", None, -6)
    if sort == "c": flaska(-.16, .30, 1.75, "gron", .30), flaska(-.07, .33, 1.75, "brun", .28), svarv([(.06, 0), (.09, .06), (.075, .16), (.05, .20), (.055, .21), (0, .20)], K_ + "bla", 20, 50, x=.14, y=.30, z=1.75)


def kakfat(x, y, z, n=6):
    svarv([(.05, 0), (.105, .012), (.107, .015), (.05, .005), (0, .005)], K_ + "creme", 24, 50, x=x, y=y, z=z, tat=False); [svarv([(.024, 0), (.027, .004), (.022, .010), (0, .011)], K_ + ("brun" if i % 3 else "creme"), 12, 60, x=x + .055 * cos(i * 1.05), y=y + .055 * sin(i * 1.05), z=z + .008) for i in range(n)]


def glasogon(x, y, z, rz=0):
    with at(x, y, z, rz=rz):
        for s in (-1, 1): ror([(s * .032 + .022 * cos(v * pi / 5), 0, .020 + .017 * sin(v * pi / 5)) for v in range(11)], .0016, K_ + "brun", 5); ror([(s * .054, 0, .024), (s * .056, -.10, .012), (s * .050, -.135, .003)], .0016, K_ + "brun", 5)
        ror([(-.010, 0, .024), (.010, 0, .024)], .0016, K_ + "brun", 5)


def penna(x, y, z, rz, f="bla", L=.14): 
    with at(x, y, z + .004, rz=rz): ror([(-L / 2, 0, 0), (L / 2 - .018, 0, 0)], .0038, K_ + f, 6), ror([(L / 2 - .018, 0, 0), (L / 2, 0, 0)], .0036, "bjork", 6, r1=.0008)


def soffbord(sort):
    def a(): papper("p_korsord", .12, -.03, .4615, .21, .283, 12), penna(.24, .02, .462, 50), glasogon(-.03, .13, .461, 20), tekopp(-.30, .04, .46, "bla"), kakfat(-.26, -.16, .46, 5), papper("p_tidning", .02, .0, .190, .20, .27, -8)
    def b():
        papper("p_tidning", -.20, .02, .4615, .20, .27, -14); lada(.10, .145, -.12, .06, .46, .478, K_ + "svart", .005, adr=1); [klump(.1225, -.09 + i * .022, .479, .006, .005, .003, K_ + "ljusgra", 0, 1) for i in range(6)]; B.mugg(.34, .12, .46, "turkos", 200, 0, True)
        svarv([(.028, 0), (.033, .07), (.031, .07), (.026, .006), (0, .006)], K_ + "gul", 16, 60, x=.42, y=-.08, z=.46, tat=False); [lada(.24 + i * .045, .275 + i * .045, -.20 + .02 * (i % 2), -.165 + .02 * (i % 2), .46, .495, K_ + f, .003) for i, f in enumerate(("rod", "bla", "gron"))]
        for i in range(5):
            with at(-.10, 0, .1885 + i * .010, rz=i * 7 - 12): lada(-.12, .12, -.09, .09, 0, .009, K_ + ("turkos", "gul", "rod", "gron", "rosa")[i], .001)
    B.soffbord({"a": a, "b": b}[sort])


def koksbord(sort):
    """Klaffbordet med tre dukningar: kaffestund, barnens mellanmål och ritstund, noter och frukost."""
    inne.koksbordet({"a": "t_rutig", "b": None, "c": "t_ros"}[sort]); Z = .7445 if sort != "b" else .742
    if sort == "a": tekopp(-.36, -.20, Z), tekopp(.34, .20, Z), kakfat(-.06, .02, Z), B.termos(.14, -.04, Z + .001), papper("p_inkop", .42, -.20, .7435, .10, .147, 24), penna(.34, -.22, .742, 80)
    if sort == "b":
        papper("p_barn2", -.30, -.17, .7432, .21, .28, 8), papper("p_barn1", .26, .16, .7432, .29, .205, 186); [penna(x, y, .7425, r, f, .085) for x, y, r, f in ((-.14, -.22, 30, "rod"), (-.12, -.12, 100, "bla"), (.06, .22, 10, "gul"), (.04, .12, 70, "gron"), (.44, .02, 40, "orange"))]
        svarv([(.05, 0), (.062, .02), (.060, .12), (.048, .17), (.054, .19), (.050, .19), (.044, .17), (0, .01)], "glas", 20, 60, x=0, y=0, z=Z, tat=False); svarv([(0, .012), (.056, .02), (.055, .11), (0, .111)], K_ + "rod", 18, 60, x=0, y=0, z=Z); ror([(.046, 0, Z + .16), (.10, 0, Z + .15), (.09, 0, Z + .05), (.058, 0, Z + .04)], .006, "glas", 8, .02); glas_(-.46, -.06, Z, .032, .10, "rod"), glas_(.12, .30, Z, .032, .10, "rod"); B.fruktfat(.20, -.10, Z)
    if sort == "c": papper("p_noter", -.18, -.13, .7462, .42, .283, -6), tekopp(.30, .20, Z, "gron"), penna(-.02, -.30, .742, 20, "gul"); kaffepanna(.12, .02, Z, "gron", 130); inne.ljusstake(-.10, .12, Z), inne.ljusstake(-.02, .17, Z, .75); kakfat(.40, -.10, Z, 4)


# ---- hallen
def _yta(n): return form.R[n]


def stick(A, tyg, flip=False, rep=(1, 1)):
    a, b, c, d = _yta(tyg); B.remsa(A, "hgraf", lambda u, v: (a + (c - a) * ((u * rep[0]) % 1.00001), b + (d - b) * ((v * rep[1]) % 1.00001)), flip)


def mossa(x, y, z, tyg="t_stickr", rz=0, s=1., tofs=True):
    """Stickad mössa som ligger hopsjunken på hyllan: uppvikt mudd, ribbor, mjuk kulle."""
    n = form.nn(30, 10)
    with at(x, y, z, rz=rz, s=s):
        P = [(.098, .0), (.106, .012), (.107, .042), (.101, .052), (.099, .050), (.104, .066), (.098, .088), (.078, .106), (.046, .116), (.012, .117)]; m = len(P) - 1
        F_ = lambda u, k: (lambda r, h, v: (r * (1 + (.018 * cos(v * 20) if k < 5 else .030 * sin(v * 3 + .8) * (k - 4) / 4)) * cos(v) * 1.08, r * (1 + (.018 * cos(v * 20) if k < 5 else .030 * sin(v * 3 + .8) * (k - 4) / 4)) * sin(v) * .92 + .10 * max(0, h - .06), h - (.020 * max(0, sin(v + .6)) if k > 5 else 0)))(*P[k], 2 * pi * u)
        stick([[F_(i / n, k) for k in range(m + 1)] for i in range(n + 1)], tyg, False, (4, 1))
        if tofs: klump(0, .010, .122, .026, .026, .022, K_ + "creme", .006, 3)


def keps(x, y, z, f="morkgra", rz=0):
    """Sixpence: låg kulle som drar framåt över en kort skärm."""
    n, a = form.nn(28, 10), _yta("farg_" + f); uv = lambda u, v: (a[0] + (.3 + .4 * u) * (a[2] - a[0]), a[1] + (.3 + .4 * v) * (a[3] - a[1])); P = [(1., 0), (1.05, .022), (1.04, .046), (.86, .066), (.5, .076), (.02, .080)]
    with at(x, y, z, rz=rz):
        B.remsa([[(r * .092 * cos(2 * pi * i / n), r * .118 * sin(2 * pi * i / n) + .012 * (h / .08), h * (1 - .30 * max(0, sin(2 * pi * i / n)) * (r > .3))) for r, h in P] for i in range(n + 1)], K_ + f, uv)
        K = [[((.030 + .062) * cos(pi * (.12 + .76 * i / 10)) * 1.0, .085 + (.055 * j / 3) * sin(pi * i / 10) + .030 * sin(pi * i / 10), .012 - .006 * j / 3) for j in range(4)] for i in range(11)]; B.remsa(K, K_ + f, uv), B.remsa([[(p[0], p[1], p[2] - .004) for p in r] for r in K], K_ + f, uv, True)
        klump(0, .012, .081, .008, .008, .004, K_ + f, 0, 1)


def hatt(x, y, z, f="brun", rz=0):
    """Filthatt: svagt vågigt brätte, band, inbucklad kulle."""
    n, a = form.nn(36, 12), _yta("farg_" + f); uv = lambda u, v: (a[0] + (.3 + .4 * u) * (a[2] - a[0]), a[1] + (.3 + .4 * v) * (a[3] - a[1])); P = [(.150, .008), (.152, .011), (.120, .006), (.092, .008), (.088, .030), (.086, .085), (.074, .108), (.050, .112), (.004, .098)]

    def p(i, r, h): v = 2 * pi * i / n; w = .010 * cos(2 * v) if r > .11 else 0; b = -.018 * cos(v) ** 8 if h > .1 else 0; return (r * .92 * cos(v), r * 1.10 * sin(v), h + w + b)
    with at(x, y, z, rz=rz): B.remsa([[p(i, r, h) for r, h in P] for i in range(n + 1)], K_ + f, uv); B.remsa([[p(i, r, h) for r, h in ((.0905, .009), (.0895, .034))] for i in range(n + 1)], K_ + "svart", uv); B.remsa([[p(i, r, h - .003) for r, h in P[:4]] for i in range(n + 1)], K_ + f, uv, True)


def sko(x, y, rz=0, f="brun", sort="lag", s=1., sula="svart"):
    """Sko med rundad tå, sula, öppning med mörkt innerfoder och snörning. sort: lag, kanga, stovel."""
    n = form.nn(26, 10); hh, oy, ox, ry = {"lag": (.078, -.070, .031, .050), "kanga": (.150, -.078, .036, .050), "stovel": (.265, -.074, .048, .058)}[sort]; m = form.nn(9, 4)

    def fot(v, k=1.): c, e = cos(v), sin(v); y_ = .140 * (abs(e) ** .92) * (1 if e > 0 else -1); w = .036 + .010 * max(0, 1 - ((y_ - .055) / .11) ** 2); return (w * k * (abs(c) ** .80) * (1 if c > 0 else -1) + .004 * (y_ > .03) * y_ / .14, y_ * (1 - (1 - k) * .3))
    a = _yta("farg_" + f); uv = lambda u, v: (a[0] + (.25 + .5 * u) * (a[2] - a[0]), a[1] + (.25 + .5 * v) * (a[3] - a[1]))
    with at(x, y, 0, rz=rz, s=s):
        platta([fot(2 * pi * i / n, 1.06) for i in range(n)], 0, .020, K_ + sula, .003)

        def F_(u, t):
            v = 2 * pi * u; sx, sy = fot(v, 1.0); op = (ox * cos(v), oy + ry * sin(v)); fram = max(0, sin(v)); H_o = hh + (.012 * max(0, -sin(v)) if sort == "lag" else 0) - (.010 * fram if sort == "lag" else 0)
            if sort == "lag" or fram <= 0: k = t ** 1.05; zz = .018 + (H_o - .018) * (t ** (.75 if fram < .2 else .75 + .1 * fram)); return (sx + (op[0] - sx) * k * (.55 + .45 * t), sy + (op[1] - sy) * k, zz)
            # skaft: vristen först in till skaftets rot, sedan upp
            if t < .55: k = t / .55; zz = .018 + .075 * k ** .7; return (sx + (op[0] * 1.02 - sx) * k ** 1.3, sy + (op[1] + .012 - sy) * k, zz)
            k = (t - .55) / .45; return (op[0] * (1.02 - .02 * k), op[1] + .012 * (1 - k), .093 + (H_o - .093) * k)
        B.remsa([[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)], K_ + f, uv)
        ring = [F_(i / n, 1.) for i in range(n + 1)]; B.remsa([[p, ((p[0]) * .86, oy + (p[1] - oy) * .88, p[2] - .002), (p[0] * .80, oy + (p[1] - oy) * .84, max(.030, p[2] - .11)), (0, oy, max(.028, p[2] - .115))] for p in ring], K_ + ("svart" if f != "svart" else "morkgra"), uv, True)
        if sort != "stovel" and form.LOD == 0:
            for i in range(3 if sort == "lag" else 5): t = .52 + i * .12 if sort == "lag" else .30 + i * .13; p, q = F_(.25 - .075, min(1, t)), F_(.25 + .075, min(1, t)); ror([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + .003, max(p[2], q[2]) + .005), q], .0021, K_ + ("creme" if f in ("bla", "rod") else "svart"), 5)


def par(x, y, f, sort="lag", s=1., rz=0, isar=.052, **k):
    with at(x, y, 0, rz=rz): sko(-isar * s, 0, 4, f, sort, s, **k), sko(isar * s, .012, -7, f, sort, s, **k)


def paraply(x, y, z, f="svart", L=.86):
    with at(x, y, z, rx=-3): ror([(0, 0, 0), (0, 0, -.05)], .006, K_ + "brun", 8); ror([(0, 0, -.04), (0, 0, -L)], .021, K_ + f, 8, r1=.006); ror([(0, 0, -L), (0, 0, -L - .05)], .003, RF, 6); ror([(0, 0, 0), (0, 0, .03), (0, .03, .05), (0, .055, .03), (0, .055, .0)], .008, K_ + "brun", 8, .02)


def hatthylla(sort):
    """Hatthylla 1 m. Varje hall har egna rockar, huvudbonader och skor; konditoriet har gästernas ytterkläder och inga skor."""
    for y in (.06, .14, .22): ror([(-.5, y, 1.80), (.5, y, 1.80)], .008, RF, 8)
    for x in (-.46, .46): lada(x - .012, x + .012, .031, .25, 1.76, 1.79, BJ, .004); lada(x - .014, x + .014, .004, .030, 1.55, 1.795, BJ, .004)
    X = (-.40, -.24, -.08, .08, .24, .40); lada(-.5, .5, .011, .026, 1.58, 1.66, BJ, .004, adr=0); [ror([(x, .02, 1.63), (x, .07, 1.61), (x, .075, 1.655)], .006, RF, 6, .02) for x in X]
    J_ = lambda i, f, nr, rz, s: B.larmjacka(X[i], .15, 1.64, nr, rz, "j" + f, False, s); Z = 1.81
    if sort == "a": J_(1, "gra", 1, 6, (.62, .80, 1.20)), J_(3, "gron", 3, -7, (.58, .78, 1.02)); B.handduk(X[5], .05, 1.61, .16, .80, "t_filt"), paraply(X[4] + .02, .10, 1.61, "svart"), keps(-.18, .14, Z, "morkgra", 160), par(-.24, .16, "brun", rz=175), par(.08, .16, "svart", "stovel", .96, 184); lada(.22, .42, .10, .24, 0, .02, K_ + "brun", .004)
    if sort == "b":
        J_(0, "bla", 2, 5, (.60, .80, 1.0)), J_(2, "rod", 1, -6, (.44, .62, .60)), J_(3, "gul", 3, 8, (.42, .60, .56)), J_(5, "svart", 1, -5, (.60, .80, 1.06)); mossa(-.32, .14, Z, "t_stickb", 20, .92), mossa(-.10, .15, Z, "t_stickr", 200, .84), mossa(.12, .13, Z, "t_stickg", 90, 1., False); ask(.35, .14, Z, .22, .16, .12, "turkos", None, 4)
        par(-.36, .17, "svart", "lag", 1., 178), par(-.13, .15, "gul", "stovel", .66, 186), par(.05, .14, "rod", "stovel", .60, 172), par(.24, .16, "bla", "lag", .72, 190, sula="creme"), par(.42, .17, "brun", "kanga", .92, 176)
    if sort == "c": J_(2, "svart", 3, 4, (.60, .78, 1.22)); B.handduk(X[4], .05, 1.61, .17, .95, "t_rand"), hatt(-.14, .14, Z, "brun", 80), par(-.18, .16, "svart", rz=182), par(.10, .16, "brun", "kanga", 1., 174); ask(.33, .15, Z, .26, .19, .05, "brun", None, -4)
    if sort == "kafe": J_(0, "brun", 1, 6, (.58, .78, 1.10)), J_(1, "rosa", 2, -4, (.46, .64, .66)), J_(3, "bla", 3, -7, (.60, .80, 1.0)); paraply(X[5], .10, 1.61, "gron", .80), hatt(.10, .14, Z, "morkgra", 95), mossa(-.26, .14, Z, "t_stickg", 40, .94, False)
    kol(-.5, .5, 0, .25, 1.5, 1.86, "wood")


# ---- sovrum och hyllor
def byra(sort):
    inne.byran(duk_=sort == "a"); Z = .829
    if sort == "a": inne.ljusstake(-.33, .20, Z), inne.ljusstake(-.24, .27, Z, .75); svarv([(.04, 0), (.08, .03), (.095, .055), (.090, .055), (.036, .008), (0, .008)], K_ + "bla", 22, 50, x=.18, y=.22, z=.832, tat=False)
    if sort == "b": [svarv([(.022, 0), (.026, .01), (.024, h - .02), (.012, h - .012), (.012, h), (0, h)], K_ + f, 14, 50, x=x, y=y, z=Z) for x, y, h, f in ((-.34, .16, .15, "rosa"), (-.27, .22, .11, "creme"), (-.36, .27, .08, "turkos"))]; ask(.28, .20, Z, .20, .15, .11, "lila", "creme", 8); ror([(0, .28, Z + .012), (.11, .30, Z + .012)], .010, K_ + "brun", 8), lada(-.09, 0, .262, .292, Z, Z + .030, K_ + "brun", .008)
    if sort == "c":
        with at(-.24, .22, Z, rz=12):                                                                    # metronom
            loft([(0, 0, 0, .058, .058), (0, 0, .02, .056, .056), (0, 0, .21, .022, .022)], K_ + "brun", 4) if False else platta([(-.055, -.055), (.055, -.055), (.055, .055), (-.055, .055)], 0, .018, K_ + "brun", .003); [ruta([(sx * .050, .050, .018), (-sx * .050, .050, .018), (-sx * .020, .020, .21), (sx * .020, .020, .21)], [(0, 0), (1, 0), (1, 1), (0, 1)], "port_brun", (0, 1, .2)) for sx in (1,)]; [ruta([tuple(M_(p)) for p in ((.050, .050, .018), (-.050, .050, .018), (-.020, .020, .21), (.020, .020, .21))], [(0, 0), (1, 0), (1, 1), (0, 1)], "port_brun", n_) for M_, n_ in ((lambda p: (p[1], -p[0], p[2]), (1, 0, .2)), (lambda p: (-p[0], -p[1], p[2]), (0, -1, .2)), (lambda p: (-p[1], p[0], p[2]), (-1, 0, .2)))]; ror([(0, .052, .03), (.018, .036, .20)], .0022, RF, 5); lada(.004, .020, .040, .050, .11, .13, RF, .002)
        inne.bocker(.05, .34, .06, Z, .24, .17); papper("p_noter", -.02, .33, Z + .006, .36, .243, 6)


def gamla_skivor(x0, x1):
    """Den första versionen: byggs och kastas, för slumpföljdens skull."""
    x = x0
    while x < x1 and form.LOD == 0: lada(x, x + .0045, .02, .215, .738, .738 + .312 - .006 * rnd(), K_ + ("creme", "svart", "bla", "brun", "rod", "ljusgra", "morkgra", "orange")[int(rnd() * 8)], 0); x += .0055 + .001 * rnd()
    if form.LOD: lada(x0, x1, .02, .2, .738, 1.03, K_ + "morkgra", 0)


def bokhylla(sort):
    """Samma hylla i två hem, olika innehåll: b = barnfamiljens, c = musiklärarens skivor och noter."""
    inne.hyllstomme(); Bo, L_ = inne.bocker, inne.ljusstake
    if sort == "a": inne.hyllsaker()
    if sort == "b":
        Bo(-.79, -.30, .02, .738, .22), Bo(-.79, -.50, .02, 1.078, .26), Bo(.03, .40, .02, .738, .30), Bo(.40, .78, .02, 1.158, .24), Bo(-.79, -.45, .02, 1.438, .20); ask(-.24, .12, 1.078, .30, .18, .13, "gron", "creme", 2), ask(-.24, .12, 1.208, .26, .17, .07, "rod", "gul", -5), ask(.60, .12, .738, .28, .18, .16, "orange", None, 3), ask(-.18, .12, .738, .22, .17, .20, "bla", "creme"), ask(.20, .11, 1.158, .24, .17, .09, "turkos", "gul", 4)
        [lada(.10 + i * .055, .145 + i * .055, .08, .125, 1.538 + (i == 1) * .046, 1.583 + (i == 1) * .046, K_ + f, .003) for i, f in enumerate(("rod", "gul", "gron", "bla"))]
        for x, z, f in ((.45, 1.538, "brun"), (.63, 1.538, "svart"), (-.25, 1.438, "bjork")):
            with at(x, .10, z, rx=8): m = f if f == "bjork" else K_ + f; lada(-.075, .075, 0, .012, 0, .20, m, .002); hb("p_vykort1" if x > .5 else "p_vykort2" if x > 0 else "p_barn1", 0, .0135, .10, .125, .165)
        svarv([(.04, 0), (.06, .03), (.058, .10), (.045, .12), (0, .11)], K_ + "gul", 18, x=.30, y=.12, z=1.878), Bo(.42, .75, .02, 1.878, .15)
    if sort == "c":
        for x0, x1 in ((-.79, -.25), (.04, .52)):
            with inne.HB.utan(): gamla_skivor(x0, x1)
            inne.HB.skivor(x0, x1, .02, .738, .2)
        Bo(-.79, -.10, .02, 1.078, .30), Bo(-.60, -.12, .02, 1.438, .28), Bo(.03, .33, .02, 1.158, .30), Bo(.30, .78, .02, 1.538, .26), Bo(-.50, -.05, .02, 1.818, .20)
        [papper("p_noter", .60, .12, 1.158 + .0035 + i * .004, .30, .20, 80 + i * 6) for i in range(3)]; svarv([(.03, 0), (.045, .03), (.042, .08), (.018, .13), (.016, .17), (.022, .185), (0, .17)], K_ + "gron", 18, x=.14, y=.12, z=1.538); L_(.18, .12, 1.878), svarv([(.05, 0), (.052, .008), (.012, .02), (.012, .05), (.045, .08), (.05, .14), (.03, .18), (0, .185)], K_ + "creme", 18, x=.45, y=.12, z=1.878)
        with at(-.70, .10, 1.438, rx=8): lada(-.075, .075, 0, .012, 0, .20, K_ + "brun", .002); hb("p_vykort2", 0, .0135, .10, .125, .165)              # inramat foto: metallskylten på pinne gick inte att förstå


def skrivbordssaker():
    """Musiklärarens skrivbord: läslampa, nothäften, pennor i burk, rättade notblad och glasögon. Skivan i z 0."""
    svarv([(.075, 0), (.078, .012), (.05, .022), (.012, .026)], K_ + "gron", 22, x=-.62, y=.06); ror([(-.62, .06, .02), (-.62, .04, .30), (-.52, .10, .40)], .007, G_, 8, .04)
    with at(-.50, .115, .40, rx=18, ry=-22): svarv([(.030, .02), (.045, 0), (.085, -.075), (.082, -.075), (.040, -.004)], K_ + "gron", 24, 50, tat=False); klump(0, 0, -.045, .022, .022, .028, "lyse")
    papper("p_noter", -.05, .10, .002, .42, .283, -5); papper("p_noter", .33, .06, .002, .30, .20, 14); papper("p_noter", .35, .08, .0045, .30, .20, 3); penna(.10, .20, .006, 32, "rod")
    svarv([(.036, 0), (.038, .004), (.038, .095), (.034, .095), (.034, .006), (0, .006)], K_ + "bla", 18, 50, x=.62, y=-.08, tat=False); [ror([(.62 + dx * .3, -.08 + dy * .3, .012), (.62 + dx, -.08 + dy, .165)], .0036, K_ + f, 6) for dx, dy, f in ((.022, .01, "gul"), (-.018, .02, "rod"), (.004, -.024, "svart"))]
    inne.bocker(-.36, -.14, -.16, 0, .27, .19); tekopp(.52, .20, 0, "gron")


INNE["Skrivbordssaker"] = (skrivbordssaker,)
INNE.update({"Bst_X": None}); INNE.pop("Bst_X")
for k_ in "abc":
    INNE.update({f"Kok_{k_.upper()}": (B.kok, {"a": K_ + "creme", "b": "bjork", "c": "port_gron"}[k_], {"a": koks_a, "b": koks_b, "c": koks_c}[k_]), f"Spis_{k_.upper()}": (spis, k_), f"Kylskap_{k_.upper()}": (kylskap, k_), f"Koksbord_{k_.upper()}": (koksbord, k_), f"Hatthylla_{k_.upper()}": (hatthylla, k_), f"Byra_{k_.upper()}": (byra, k_), f"Bokhylla_{k_.upper()}": (bokhylla, k_)})
INNE.update({"Hatthylla_Kafe": (hatthylla, "kafe"), "Soffbord_A": (soffbord, "a"), "Soffbord_B": (soffbord, "b"), "Kakelugn_A": (inne.kakelugn, "bla"), "Kakelugn_B": (inne.kakelugn, None), "Kakelugn_C": (inne.kakelugn, "gron"), "Sang_A": (inne.sang, "t_overkast", ("t_ros", "t_spets")), "Sang_B": (inne.sang, "t_lapp", ("tyg_stjarnor", "t_lapp")), "Sang_C": (inne.sang, "t_rutfilt", ("t_blad", "t_rutfilt"))})
for n in ("Spis", "Koksbord", "Hatthylla", "Byra", "Bokhylla", "Kakelugn", "Sang"): INNE.pop(n, None)
