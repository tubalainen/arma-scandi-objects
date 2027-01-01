r"""Stadskärnehusens inredning. Väggsaker har ryggen i y = 0 och framsidan mot +y, golvsaker står på z = 0. Muggar, gardiner och annat smått lånas ur brandstationens byggskript."""
import importlib.util, json, sys
from pathlib import Path
from form import *  # noqa: F401,F403
import form
H_ = Path(__file__).resolve().parent
_ut = sys.modules.pop("ute", None); sys.path.insert(0, str(H_.parent / "brand")); _s = importlib.util.spec_from_file_location("brandinne", H_.parent / "brand/inne.py"); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B); sys.path.pop(0); sys.modules.pop("ute", None)
if _ut: sys.modules["ute"] = _ut
sys.path.append(str(H_.parents[1] / "forskola/hembok")); import bocker as HB, radio as RADIO  # noqa: E402,E702
S_, K_, RF, BJ, G_ = "platsvart", "farg:", "rostfri", "bjork", "guld"
rnd = lambda: form.MOD.rnd.random()
HEM, STAD = (json.loads((H_ / f).read_text()) for f in ("rutor_hem.json", "rutor.json")); KM = lambda n: "hgraf" if n in HEM else "sgraf" if n in STAD else "tyg" if n.startswith("tyg_") else "grafik"                # vilket material en ruta ligger i


def kupad(r, b0, b1, z0, z1, ut, inn, mat, n=8):
    """Skiva svängd runt z-axeln, framsidan mot +y: b = mått längs bågen vid radien r, ut och inn = avstånd från r."""
    n = max(2, form.nn(n, 2)); bm = form.bmesh.new()
    V = [[bm.verts.new((R * sin(b / r), R * cos(b / r), z)) for R, z in ((r + inn, z0), (r + ut, z0), (r + ut, z1), (r + inn, z1))] for b in (b0 + (b1 - b0) * i / n for i in range(n + 1))]
    for p, q in zip(V, V[1:]): [bm.faces.new((p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k])) for k in range(4)]
    bm.faces.new(V[0][::-1]); bm.faces.new(V[-1]); form.bmesh.ops.recalc_face_normals(bm, faces=bm.faces); form.obj(bm, mat, 30, adr=2)


def kakelugn(band="bla"):
    """Rund kakelugn på sockel: glaserade kakelrader, mässingsluckor, krön. Ryggen i y = 0."""
    r, H = .36, 2.35
    with at(0, .40, 0):
        svarv([(.42, 0), (.42, .10), (.40, .12), (.385, .13)], K_ + "creme", 28, 40); n = 9; h = (H - .13 - .22) / n
        for i in range(n): z = .13 + i * h; svarv([(r - .008, z), (r, z + .006), (r, z + h - .006), (r - .008, z + h)], K_ + ("creme" if i != n - 3 or not band else band), 28, 30, tat=False)
        for i in range(n if form.LOD == 0 else 0):                                                     # stående fogar, förskjutna varannan rad
            for k in range(9):
                v = (k + .5 * (i % 2)) * 2 * pi / 9
                if -.62 < (v - pi / 2 + pi) % (2 * pi) - pi < .62 and i < 3: continue
                with at((r + .0004) * cos(v), (r + .0004) * sin(v), .13 + i * h, rz=v * 180 / pi - 90): lada(-.0022, .0022, -.004, .0006, .004, h - .004, K_ + "ljusgra", 0)
        svarv([(r - .01, H - .22), (r + .03, H - .20), (r + .055, H - .16), (r + .055, H - .13), (r + .02, H - .11), (r - .02, H - .05), (r - .10, H - .01), (0, H)], K_ + "creme", 28, 40, tat=False)
        kup = lambda b0, b1, z0, z1, ut, inn, mat, n: kupad(r, b0, b1, z0, z1, ut, inn, mat, n)         # luckor i svart järn, svängda efter ugnen, två centimeter ut från kaklet
        kup(-.185, .185, .315, .705, .010, -.012, S_, 12); kup(-.150, .150, .300, .312, .006, -.012, G_, 10)
        for s in (-1, 1):
            kup(*sorted((s * .002, s * .158)), .342, .678, .017, .008, S_, 6)
            if form.LOD < 2: kup(*sorted((s * .026, s * .134)), .366, .654, .021, .015, S_, 5)
            v = s * .016 / r; klump((r + .027) * sin(v), (r + .027) * cos(v), .51, .009, .010, .009, G_, 0, 1)
            if form.LOD == 0: [kup(*sorted((s * .158, s * .168)), z, z + .035, .019, .008, G_, 2) for z in (.375, .610)]                      # gångjärn
        ror([(0, r - .01, H - .42), (0, r + .02, H - .42)], .014, G_, 10); klump(0, r + .03, H - .42, .018, .010, .018, G_, 0, 1)
    kol(-.38, .38, .02, .78, 0, H, "concrete")


def gardin_par(b, h, tyg, langd):
    """Gardinpar till ett fönster b x h m: mitten i x = 0, fönstrets underkant i z = 0, väggen i y = 0."""
    B.gardin(-b / 2, b / 2, 0, h, tyg, langd, "sgraf" if tyg in ("t_ros", "t_rutig") else "grafik")


def tak_lampa(typ="skarm"):
    """Taklampa i sladd, taket i z = 0."""
    svarv([(.05, 0), (.05, -.02), (.02, -.05)], K_ + "creme", 14, tat=False); ror([(0, 0, -.02), (0, 0, -.62)], .003, K_ + "svart", 5)
    if typ == "skarm":
        svarv([(.05, -.60), (.10, -.62), (.21, -.74), (.225, -.80), (.22, -.80), (.205, -.742), (.095, -.63), (.045, -.61)], K_ + "senap" if "farg_senap" in form.R else K_ + "gul", 24, 60, tat=False); klump(0, 0, -.72, .045, .045, .06, "lyse")
    else: klump(0, 0, -.76, .15, .15, .14, "lyse", 0, 3); svarv([(.05, -.60), (.05, -.64)], K_ + "svart", 14)


def spisen():
    """Elspis 60 cm med fyra plattor, ugnslucka och köksfläkt ovanför."""
    lada(-.298, .298, .02, .585, .06, .885, K_ + "creme", .006); lada(-.30, .30, .02, .60, .885, .905, RF, .005); lada(-.29, .29, .03, .55, 0, .06, K_ + "morkgra", 0)
    lada(-.28, .28, .584, .612, .30, .74, K_ + "creme", .008), lada(-.19, .19, .6105, .616, .42, .64, "glas", 0) if False else lada(-.19, .19, .610, .6145, .42, .64, K_ + "svart", .002); ror([(-.22, .61, .70), (-.22, .645, .70), (.22, .645, .70), (.22, .61, .70)], .008, RF, 8, .015); lada(-.28, .28, .584, .604, .08, .28, K_ + "creme", .006)
    [cyl_f(x, .585, .82, .019, .026, K_ + "svart") for x in (-.23, -.14, -.05, .05, .14, .23)]
    for x, y, r in ((-.14, .17, .075), (.14, .17, .09), (-.14, .43, .09), (.14, .43, .075)): cyl(x, y, .904, .913, r, K_ + "svart", 22)
    lada(-.30, .30, 0, .48, 1.55, 1.63, K_ + "creme", .008); lada(-.24, .24, .06, .42, 1.545, 1.552, RF, .001); lada(-.30, .30, 0, .30, 1.63, 2.08, K_ + "creme", .004)
    kol(-.30, .30, 0, .61, 0, .905, "metal"), kol(-.30, .30, 0, .48, 1.55, 2.08, "metal")


def cyl_f(x, y, z, r, L, mat):
    with at(x, y, z, rx=-90): cyl(0, 0, 0, L, r, mat, 16)


def pinnstol(f="farg:creme"):
    """Pinnstol: urgröpt sits, svarvade ben, böjt ryggbräde med pinnar."""
    platta([(-.20, -.19), (.20, -.19), (.215, .02), (.205, .19), (.0, .215), (-.205, .19), (-.215, .02)], .425, .455, f, .010)
    for s in (-1, 1): ror([(s * .15, .14, .43), (s * .20, .195, 0)], .017, f, 10, r1=.012); ror([(s * .14, -.14, .43), (s * .19, -.22, 0)], .017, f, 10, r1=.012); ror([(s * .175, .165, .17), (s * .172, -.185, .17)], .009, f, 8)
    ror([(-.175, -.005, .17), (.175, -.005, .17)], .009, f, 8)
    for i in range(6): x = -.165 + i * .066; ror([(x, -.16, .45), (x * 1.14, -.235 - .02 * (1 - (x / .165) ** 2), .86)], .0075, f, 8)
    duk(lambda u, v: ((u - .5) * .44, -.262 + .035 * (2 * u - 1) ** 2 - .01 * v, .845 + .085 * v + .012 * (1 - (2 * u - 1) ** 2) * v), f, 10, 2, .018)
    kol(-.2, .2, -.22, .20, 0, .455), kol(-.22, .22, -.28, -.18, .455, .93)


def koksbordet(duk_="t_rutig"):
    """Klaffbord 1,2 x 0,75 med löpare, kaffekoppar, brödkorg och dagens tidning."""
    lada(-.60, .60, -.375, .375, .715, .742, K_ + "creme", .008, adr=0); lada(-.52, .52, -.30, .30, .63, .715, K_ + "creme", .003)
    for x in (-.53, .53):
        for y in (-.31, .31): ror([(x, y, .70), (x, y, 0)], .026, K_ + "creme", 10, r1=.018)
    if duk_: a, b, c, d = form.R[duk_]; duk_yta(lambda u, v: ((u - .5) * 1.34, (v - .5) * .36, .7445 - max(0, abs(u - .5) - .4475) * 1.34 * 1.4), lambda u, v: (a + (c - a) * u, b + (d - b) * v * .3), "sgraf", 18, 4)
    kol(-.60, .60, -.375, .375, .63, .742, "wood"), kol(-.56, .56, -.34, .34, 0, .63, "wood")


def duk_yta(F_, U_, mat, n, m):
    """Tunt tyg med egen uv, båda sidor synliga."""
    n, m = form.nn(n, 4), form.nn(m, 1); A = [[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]; B.remsa(A, mat, U_); B.remsa([[(p[0], p[1], p[2] - .002) for p in r] for r in A], mat, U_, True) if form.LOD == 0 else None


def bocker(x0, x1, y0, z, hmax=.27, djup=.19, **k):
    """Rad böcker med titlar på ryggarna (tools\\forskola\\hembok)."""
    with HB.utan(): gamla_bocker(x0, x1, y0, z, hmax, djup)
    HB.rad(x0, x1, y0, z, hmax + .004, djup, **k)


def gamla_bocker(x0, x1, y0, z, hmax, djup):
    """Den första versionen. Byggs och kastas: drar samma slumptal som förut, så att resten av modellen inte ändras."""
    x = x0; F = ("rod", "bla", "gron", "brun", "creme", "morkgra", "senap", "gul", "ljusgra")
    if form.LOD > 0: lada(x0, x1, y0, y0 + djup * .9, z, z + hmax * .85, K_ + "brun", 0); return
    while x < x1 - .02:
        t = .016 + .026 * rnd(); h = hmax * (.68 + .32 * rnd()); f = F[int(rnd() * 9)]; f = f if f"farg_{f}" in form.R else "brun"
        if rnd() < .06: x += .05; continue
        d = djup * (.75 + .25 * rnd()); lada(x, min(x + t, x1), y0, y0 + d, z, z + h, K_ + f, .0015, adr=2); x += t + .0012


def hyllstomme():
    """Hylla på väggen med gavlar i svart tråd och björkplan: böcker, krukor, radio, foto."""
    W = 1.62
    for x in (-W / 2, 0, W / 2):
        for y in (.012, .218): ror([(x, y, .55), (x, y, 2.05)], .004, S_, 6)
        for k in range(14 if form.LOD == 0 else 5): z = .56 + k * (1.48 / (13 if form.LOD == 0 else 4)); ror([(x, .012, z), (x, .218, z)], .0028, S_, 4)
    Z = ((.72, 1.06, 1.42, 1.80), (.72, 1.14, 1.52, 1.86))
    for s, zz in zip((-1, 0), Z):
        for z in zz: lada(s * W / 2 + .006, (s + 1) * W / 2 - .006, .008, .222, z, z + .018, BJ, .003, adr=0)
    kol(-W / 2, W / 2, 0, .23, .55, 2.05, "wood")


def hyllsaker():
    bocker(-.79, -.10, .02, .738, .29, svit=True), bocker(-.79, -.36, .02, 1.078), bocker(-.55, -.05, .02, 1.438), bocker(.03, .60, .02, .738), bocker(.25, .77, .02, 1.158, .30), bocker(-.79, -.40, .02, 1.818, .20)
    with HB.utan():                                                                # den gamla radion: bara för slumpföljden
        with at(-.20, .12, 1.078): lada(-.13, .13, -.05, .05, 0, .155, K_ + "rod", .012); lada(-.12, -.02, .049, .054, .02, .135, K_ + "ljusgra", .002); cyl_f(.055, .05, .095, .022, .012, K_ + "creme"), cyl_f(.055, .05, .040, .012, .010, K_ + "creme"); ror([(.10, -.03, .15), (.17, -.03, .40)], .002, RF, 5)
    with at(-.20, .12, 1.078, rz=-4): RADIO.radio()
    ror([(-.31, .084, 1.2375), (-.10, .070, 1.2375)], .0022, RF, 6); ror([(-.10, .070, 1.2375), (-.094, .0696, 1.2375)], .0034, RF, 8)          # antennen nedfälld på taket
    svarv([(.035, 0), (.05, .02), (.055, .07), (.03, .12), (.022, .15), (.028, .165)], K_ + "bla", 18, x=.13, y=.12, z=1.158); svarv([(.06, 0), (.075, .05), (.072, .055), (.055, .01), (0, .01)], K_ + "gron", 18, x=.40, y=.12, z=1.538, tat=False)
    with at(.62, .10, 1.538, rx=8): lada(-.075, .075, 0, .012, 0, .20, BJ, .002); lada(-.06, .06, .0115, .0135, .015, .185, K_ + "creme", 0); klump(0, .013, .10, .03, .002, .045, K_ + "brun", 0, 1)
    ljusstake(.22, .12, 1.878), ljusstake(.36, .12, 1.878, .8)


def ljusstake(x, y, z, s=1.):
    svarv([(.036, 0), (.036, .006), (.010, .014), (.007, .05), (.014, .07 * s), (.013, .085 * s)], G_, 16, 50, x=x, y=y, z=z); cyl(x, y, z + .085 * s, z + .085 * s + .11 * s, .0095, K_ + "creme", 12)


def byran(duk_=True):
    """Lackad byrå med tre lådor, spetsduk, spegel, ljusstakar och en skål."""
    W, D = .92, .44; lada(-W / 2, W / 2, 0, D - .02, .08, .80, K_ + "creme", .004); lada(-W / 2 - .02, W / 2 + .02, 0, D + .015, .80, .828, BJ, .008, adr=0)
    [ror([(x, y, .09), (x * 1.02, y, 0)], .022, K_ + "creme", 10, r1=.015) for x in (-W / 2 + .05, W / 2 - .05) for y in (.05, D - .06)]
    for i in range(3): z = .11 + i * .23; lada(-W / 2 + .03, W / 2 - .03, D - .021, D - .002, z, z + .215, K_ + "creme", .005, adr=0); [klump(x, D + .010, z + .108, .014, .013, .014, G_, 0, 1) for x in (-.24, .24)]
    if duk_: a, b, c, d = form.R["t_spets"]; duk_yta(lambda u, v: ((u - .5) * .62, D / 2 + (v - .5) * .30 + .006 * sin(u * 30), .8305), lambda u, v: (a + (c - a) * u, b + (d - b) * v), "sgraf", 12, 3)
    lada(-.30, .30, .001, .022, 1.02, 1.72, BJ, .006); form.R["spegelbild"] = [0, 0, 1, 1]; bild("spegelbild", 0, .0245, 1.37, .524, .624, "spegel")          # suddad bild av rummet: motorn speglar inte rum
    kol(-W / 2, W / 2, 0, D, 0, .828, "wood")


def sang(tyg="t_overkast", kuddar=("t_rutig", "t_ros"), W=.92):
    """Säng med gavlar, bäddad med virkat överkast som hänger ojämnt, kuddar. Huvudändan mot y = 0."""
    L = 2.02
    for y0, h in ((.0, .95), (L, .62)):
        lada(-W / 2, W / 2, y0, y0 + .035, .22, h, K_ + "creme", .012); [ror([(x, y0 + .017, h + .02), (x, y0 + .017, 0)], .026, K_ + "creme", 12) for x in (-W / 2, W / 2)]; [klump(x, y0 + .017, h + .035, .03, .03, .03, K_ + "creme", 0, 2) for x in (-W / 2, W / 2)]
    for x in (-W / 2 + .01, W / 2 - .04): lada(x, x + .03, .03, L, .24, .36, K_ + "creme", .004, adr=1)
    a, b, c, d = form.R[tyg]; f = rnd() * 6; hw = W / 2 + .035

    def F_(u, v):
        s = (u - .5) * 2; q = abs(s); y = .10 + (L - .14) * v; topp = .56 + .10 * max(0, 1 - ((v - .10) / .13) ** 2) * (1 - .25 * q) + .010 * sin(v * 9 + f) * (1 - q)
        if q < .72: return (s / .72 * (hw - .03), y, topp - .02 * (q / .72) ** 4)
        k = (q - .72) / .28; return ((1 if s > 0 else -1) * (hw - .03 + .03 * min(1, k * 3) + .012 * k * sin(v * 24 + f)), y, topp - .02 - (.27 + .03 * sin(v * 5 + f)) * k)
    n, m = form.nn(20, 8), form.nn(22, 5); A = [[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]; B.remsa(A, KM(tyg), lambda u, v: (a + (c - a) * u, b + (d - b) * v)); lada(-W / 2 + .02, W / 2 - .02, .04, L - .01, .36, .53, K_ + "creme", .03)
    mj_kudde(-.02, .20, .665, .30, .19, .07, kuddar[0], 12), mj_kudde(.10, .33, .69, .19, .17, .06, kuddar[1], 40, -9)
    kol(-W / 2, W / 2, 0, L, 0, .56, "wood"), kol(-W / 2, W / 2, 0, .04, .56, .95, "wood")


def mj_kudde(x, y, z, a, b, h, e, lut=0, rz=0):
    """Stoppad kudde med spetsiga hörn."""
    n, k_, e = form.nn(12, 4), KM(e), form.R[e]; U_ = lambda u, v: (e[0] + (e[2] - e[0]) * u, e[1] + (e[3] - e[1]) * v)
    with at(x, y, z, rx=lut, rz=rz):
        for s in (1, -1):
            g = lambda u, v: ((2 * u - 1) * a * (1 - .07 * (1 - (2 * v - 1) ** 2)), (2 * v - 1) * b * (1 - .07 * (1 - (2 * u - 1) ** 2)), s * h * (max(0, (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4))) ** .6); B.remsa([[g(i / n, j / n) for j in range(n + 1)] for i in range(n + 1)], k_, U_, s < 0)


def golvlampa():
    svarv([(.13, 0), (.135, .008), (.12, .02), (.02, .03)], G_, 24); ror([(0, 0, .02), (0, 0, 1.475)], .010, G_, 10); [ror([(0, 0, 1.47), (.135 * cos(v), .135 * sin(v), 1.47)], .003, G_, 6) for v in (.3, 2.394, 4.489)]; a, b, c, d = form.R["t_ros"]; n = form.nn(24, 8)
    for h in (0, 1): B.remsa([[((.20 - .09 * v) * cos(pi * (u + h)), (.20 - .09 * v) * sin(pi * (u + h)), 1.28 + .26 * v) for v in (0, .5, 1)] for u in (i / (n // 2) for i in range(n // 2 + 1))], "sgraf", lambda u, v: (a + (c - a) * (.02 + .96 * u), b + (d - b) * (.3 + .4 * v)))
    klump(0, 0, 1.40, .04, .04, .055, "lyse"); kol(-.06, .06, -.06, .06, 0, 1.5, "metal")


RUMDATA = json.loads((H_ / "rum.json").read_text())
STIL = {"b_stor": "tapet_a", "b_hall": "tapet_b", "b_u_stor": "tapet_e", "b_u_sov": "tapet_c", "b_u_hall": "tapet_b", "k_kafe": "ptapet", "k_u_stor": "tapet_d", "k_u_sov": "tapet_b", "k_u_hall": "ptapet"}
GOLV = {"b_stor": (("golv_gul", -1.55, 2.32, 3.08, 7.24), ("golv_furu", 2.32, 5.76, -3.02, 7.24)), "b_hall": (("golv_gra", -1.55, 2.02, -.19, 2.79),), "k_kafe": (("golv_schack", -1.55, 5.76, -.29, 7.24), ("golv_schack", .79, 5.76, -3.02, -.29))}
for _k in "bk": GOLV.update({_k + "_u_stor": (("golv_gul", -1.69, 2.76, 3.08, 7.24), ("golv_furu", 2.76, 5.76, -3.02, 7.24)), _k + "_u_sov": (("golv_furu", -5.70, -1.99, 3.21, 7.24),), _k + "_u_hall": (("golv_gra", -5.70, 2.46, -.19, 2.91),)})
SKALA = {"golv_furu": .55, "golv_schack": .60, "golv_gul": 2., "golv_gra": 2.}


def falt(a, b, y0, y1, H_l):
    """Väggytan utan öppningar: lista av (u0, u1, v0, v1)."""
    X = sorted({a, b, *[min(b, max(a, h[i])) for h in H_l for i in (0, 1)]}); U = []
    for p, q in zip(X, X[1:]):
        if q - p < .004: continue
        v = y0
        for h in sorted((h for h in H_l if h[0] < (p + q) / 2 < h[1]), key=lambda h: h[2]):
            if h[2] - v > .004: U.append((p, q, v, h[2]))
            v = max(v, h[3])
        if y1 - v > .004: U.append((p, q, v, y1))
    return U


def rum(hus):
    """Golv och tapeter i husets rum, tunna ytor strax utanför spelets väggar."""
    for n, (y0, y1, V_) in RUMDATA.items():
        if n[0] != hus: continue
        for m, x0, x1, z0, z1 in GOLV[n]: s = SKALA[m]; P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; ruta([(x, z, y0 + .004) for x, z in P], [(x / s, z / s) for x, z in P], m, (0, 0, 1))
        for ax, c, s, a, b, H_l in V_:
            c += .004 * s; mat = STIL[n]; pt = (lambda u, v, d=0.: (c + s * d, u, v)) if ax == 0 else (lambda u, v, d=0.: (u, c + s * d, v)); nn_ = (s, 0, 0) if ax == 0 else (0, s, 0); t = .60 if mat != "ptapet" else 2.
            for p, q, v0, v1 in ((p - .005 * (p == a), q + .005 * (q == b), v0, v1) for p, q, v0, v1 in falt(a, b, y0, y1 + .01, H_l)): ruta([pt(p, v0), pt(q, v0), pt(q, v1), pt(p, v1)], [(p * s * (1 if ax else -1) / t, v0 / t), (q * s * (1 if ax else -1) / t, v0 / t), (q * s * (1 if ax else -1) / t, v1 / t), (p * s * (1 if ax else -1) / t, v1 / t)], mat, nn_)
            if n == "k_kafe":                                                                      # bröstpanel med speglar, sockel och list
                for p, q, v0, v1 in falt(a, b, y0, y0 + 1.05, H_l):
                    ruta([pt(p, v0, .026), pt(q, v0, .026), pt(q, v1, .026), pt(p, v1, .026)], [(p, v0), (q, v0), (q, v1), (p, v1)], "port_gron", nn_)
                    for e, k_ in ((p, -1), (q, 1)): ruta([pt(e, v0, 0), pt(e, v0, .026), pt(e, v1, .026), pt(e, v1, 0)], [(0, v0), (.03, v0), (.03, v1), (0, v1)], "port_gron", (0, k_, 0) if ax == 0 else (k_, 0, 0))
                    if form.LOD > 1: continue
                    lad = lambda u0, u1, d0, d1, z0, z1, f=.004: lada(*sorted((c + s * d0, c + s * d1)), u0, u1, z0, z1, "port_gron", f, adr=1) if ax == 0 else lada(u0, u1, *sorted((c + s * d0, c + s * d1)), z0, z1, "port_gron", f, adr=0)
                    lad(p, q, 0, .040, v1 - .012, v1 + .022, .006); lad(p, q, .020, .036, v0 + .002, v0 + .13)
                    N = max(1, round((q - p) / .62)); w = (q - p) / N
                    if v1 - v0 > .5 and form.LOD == 0: [lad(p + i * w + .07, p + (i + 1) * w - .07, .020, .033, v0 + .20, v1 - .09) for i in range(N) if w > .3]


def kupol(x, y, z, P, tyg, rz=0, n=18, sx=1., sy=1.):
    """Rund bakverkskropp, P = [(r, z)...] nerifrån till mitten, med bilden rakt uppifrån."""
    a, b, c, d = form.R[tyg]; n = form.nn(n, 8); R1 = max(p[0] for p in P) * 1.02; m = len(P) - 1; L = [0]; V = [2 * pi * i / n for i in range(n + 1)]
    with at(x, y, z, rz=rz): B.remsa([[(r * sx * cos(v), r * sy * sin(v), h) for r, h in (P if P[-1][0] else [*P[:-1], (2e-4, P[-1][1])])] for v in V], "sgraf", lambda u, w: (lambda r, v: ((a + c) / 2 + .48 * (c - a) * r / R1 * cos(v), (b + d) / 2 + .48 * (d - b) * r / R1 * sin(v)))(P[round(w * m)][0], 2 * pi * u))


# konditoriet
def bulle(x, y, z, r=.045):
    """Kanelbulle: snurra med pärlsocker."""
    with at(x, y, z, rz=rnd() * 360): kupol(0, 0, 0, [(r * .84, 0), (r * .98, r * .22), (r, r * .42), (r * .88, r * .66), (r * .60, r * .80), (r * .55, r * .76), (r * .28, r * .90), (0, r * .93)], "t_bulle", 0, 16, 1 + .05 * rnd(), 1 - .05 * rnd())


def tarta(x, y, z, r=.105, bit=True):
    """Prinsesstårta: grön marsipankupol, rosa ros, florsocker, en bit uttagen."""
    with at(x, y, z):
        svarv([(r + .03, 0), (r + .035, .004), (.0, .005)], K_ + "creme", 26, 50, tat=False); kupol(0, 0, 0, [(r, .005), (r * 1.01, .035), (r * .97, .056), (r * .86, .074), (r * .66, .087), (r * .38, .094), (0, .097)], "t_marsipan", 40, 30)
        for k in range(5): v = k * 1.256; klump(.014 * cos(v), .014 * sin(v), .102, .012, .012, .009, K_ + "rosa", 0, 1)
        klump(0, 0, .106, .010, .010, .010, K_ + "rosa", 0, 1); [klump(r * .985 * cos(v), r * .985 * sin(v), .010, .012, .012, .008, K_ + "creme", 0, 1) for v in (i * 2 * pi / 16 for i in range(16 if form.LOD == 0 else 0))]


def dammsugare(x, y, z, rz=0):
    with at(x, y, z, rz=rz): ror([(-.032, 0, .012), (.032, 0, .012)], .012, K_ + "gron", 10); [ror([(s * .030, 0, .012), (s * .040, 0, .012)], .0125, K_ + "brun", 10) for s in (-1, 1)]


def fat(x, y, z, w=.30, d=.22): lada(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + .008, RF, .003)


def disk():
    """Konditoridisk 2,4 m: panelad front, glasmonter med bakverk på två plan, kassa, kaka på fot, prislappar. Kunderna står på +y-sidan."""
    W, D = 2.4, .72
    lada(-W / 2, W / 2, 0, D - .03, .08, .88, "port_gron", .004); lada(-W / 2 + .02, W / 2 - .02, .03, D - .07, 0, .08, K_ + "svart", 0)
    for i in range(6): a = -W / 2 + .03 + i * .391; lada(a, a + .385, D - .031, D - .012, .12, .84, "port_gron", .004), lada(a + .05, a + .335, D - .013, D - .004, .18, .78, "port_gron", .006)
    lada(-W / 2 - .01, W / 2 + .01, -.02, D + .02, .88, .915, BJ, .008, adr=0)
    x0, x1 = -.55, 1.15                                                                              # montern
    for x in (x0, x1): lada(x - .012, x + .012, .06, .60, .915, .94, RF, .002); ror([(x, .07, .93), (x, .07, 1.35), (x, .42, 1.35), (x, .59, 1.12), (x, .59, .93)], .008, RF, 8, .04); P = [(x, .07, .93), (x, .59, .93), (x, .59, 1.12), (x, .42, 1.35), (x, .07, 1.35)]; [ruta(P if s > 0 else P[::-1], [(p[1], p[2]) for p in (P if s > 0 else P[::-1])], "glas", (s, 0, 0)) for s in ((1,) if x > 0 else (-1,))]
    for q in (((x0, .59, .93), (x1, .59, .93), (x1, .59, 1.12), (x0, .59, 1.12)), ((x0, .59, 1.12), (x1, .59, 1.12), (x1, .42, 1.35), (x0, .42, 1.35)), ((x0, .42, 1.35), (x1, .42, 1.35), (x1, .07, 1.35), (x0, .07, 1.35))):
        N = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[0])).normalized(); N = N if N.y + N.z > 0 else -N
        ruta(list(q), [(0, 0), (1, 0), (1, 1), (0, 1)], "glas", tuple(N))
    [ror([(x0, y, z), (x1, y, z)], .007, RF, 8) for y, z in ((.59, .93), (.59, 1.12), (.42, 1.35), (.07, 1.35))]; lada(x0 + .01, x1 - .01, .10, .40, 1.135, 1.143, "glas", 0), lada(x0 + .01, x1 - .01, .08, .575, .915, .925, RF, .001)
    fat(-.36, .34, .926), fat(.0, .34, .926), fat(.36, .34, .926)
    [bulle(-.36 + (i % 3 - 1) * .092, .34 + (i // 3 - .5) * .095, .935) for i in range(6)]; [dammsugare(.0 + (i % 3 - 1) * .09, .28 + (i // 3) * .036, .935, (rnd() - .5) * 14) for i in range(12)]; [ostfralla(.36 + (i % 2 - .5) * .125, .33 + (i // 2 - .5) * .10, .935, 80 + i * 13) for i in range(4)]
    tarta(.72, .35, .926), tarta(.98, .33, .926, .10)
    [klump(-.42 + i % 4 * .062, .20 + i // 4 * .062, 1.166, .024, .024, .023, K_ + "brun", .002, 2) for i in range(11)]
    for i in range(7): x = -.10 + i % 4 * .085; y = .20 + i // 4 * .09; svarv([(.026, 0), (.036, .022), (.033, .026), (0, .025)], K_ + "orange", 14, 40, x=x, y=y, z=1.144); svarv([(.030, 0), (0, .002)], K_ + "creme", 12, x=x, y=y, z=1.170, tat=False)
    [budapest(.43 + i * .125, .23, 1.144, 90 + (i % 2) * 5 - 2) for i in range(6)]
    for i, (n, x, z) in enumerate(((1, -.36, .926), (3, .0, .926), (6, .36, .926), (2, .85, .926), (7, -.33, 1.144), (4, .03, 1.144), (5, .70, 1.144))):
        with at(x, .545 if z < 1 else .385, z, rx=14): lada(-.042, .042, 0, .0015, 0, .050, K_ + "creme", 0); bild(f"pris{n}", 0, .0042, .026, .080, .045, "sgraf")
    with at(-.90, .30, .915):                                                                         # kassa, vänd mot personalen
        lada(-.20, .20, -.20, .20, 0, .09, K_ + "ljusgra", .008); lada(-.18, .18, -.12, .18, .09, .16, K_ + "morkgra", .012)
        with at(0, .04, .16, rx=28): lada(-.15, .15, -.015, .015, .0, .19, K_ + "morkgra", .008)
        with at(0, .17, .16): lada(-.07, .07, -.01, .01, 0, .16, K_ + "morkgra", .005)
    with at(-.90, .60, .915): svarv([(.055, 0), (.060, .03), (.052, .03), (.045, .008), (0, .008)], K_ + "bla", 16, tat=False)
    svarv([(.030, 0), (.042, .012), (.046, .05), (.034, .10), (.026, .125), (.030, .135), (.027, .135), (.022, .12), (0, .11)], K_ + "creme", 20, 60, x=-1.10, y=.62, z=.915, tat=False); [blomma(-1.10, .62, 1.045, f, h_, lu, 1.5) for f, h_, lu in (("rod", .13, (.03, .01)), ("gul", .16, (-.02, .02)), ("rosa", .11, (-.045, -.01)), ("rod", .15, (.01, -.035)), ("rosa", .10, (.055, .03)), ("gul", .10, (-.02, .045)))]
    kol(-W / 2, W / 2, 0, D, 0, .915, "wood"), kol(x0, x1, .06, .60, .915, 1.35, "glass" if "glass" in form.GM else "metal")


def limpa(x, y, z, L=.27, r=.055, rz=0, f="brun"):
    """Limpa: rundade ändar, plan undersida, ojämn skorpa. Undersidan i z."""
    n, m = form.nn(28, 8), form.nn(26, 7); a, b, c, d = form.R[{"brun": "t_rag"}.get(f, "t_brod")]; fas = rnd() * 9; X = [sin(pi / 2 * sin(pi / 2 * (2 * i / m - 1))) for i in range(m + 1)]

    def P_(u, v):
        k = max(0, 1 - abs(u) ** 2.3) ** .5; w = 2 * pi * v - pi / 2; j = 1 + .022 * sin(u * 3.4 + fas + sin(w)) + .012 * sin(w * 2 + u * 3 + fas); return (L / 2 * u, r * 1.10 * k * j * cos(w), max(0, r * .55 + r * .95 * k * j * sin(w) + .0035 * k * max(0, sin(w)) * cos(u * 15 + fas) ** 4))
    with at(x, y, z, rz=rz): B.remsa([[P_(u, i / n) for u in X] for i in range(n + 1)], "sgraf", lambda u, v: (a + (c - a) * (.5 + .49 * X[round(v * m)]), b + (d - b) * u))


def fralla(x, y, z, rz=0, s=1., tyg="t_brod"): kupol(x, y, z, [(r * s, h * s) for r, h in ((.028, 0), (.043, .010), (.045, .024), (.036, .040), (.018, .048), (0, .050))], tyg, rz, 14, 1.18, .90)


def ostfralla(x, y, z, rz=0):
    """Delad fralla med salladsblad, två ostskivor och gurka."""
    with at(x, y, z, rz=rz):
        kupol(0, 0, 0, [(.034, 0), (.045, .005), (.047, .011), (0, .0115)], "t_fralla", 20, 16, 1.18, .92); a = form.R["farg_gron"]; n = form.nn(26, 9); e = form.R["t_ost"]
        F_ = lambda u, v: (lambda w, r: (r * 1.18 * cos(w), r * .95 * sin(w), .0125 + v * (.0025 * sin(w * 7) - .002)))(2 * pi * u, .02 + v * (.026 + .020 * max(0, sin(2 * pi * u * 2 + .6)) ** 3 + .002 * sin(2 * pi * u * 9)))
        for q in (0, 1): B.remsa([[(p[0], p[1], p[2] - .0006 * q) for p in (F_(i / n, j / 2) for j in range(3))] for i in range(n + 1)], K_ + "gron", lambda u, v: (a[0] + (.3 + .4 * u) * (a[2] - a[0]), a[1] + (.3 + .4 * v) * (a[3] - a[1])), bool(q))
        for k, (dx, r) in enumerate(((-.012, 12), (.014, -16))):
            with at(dx, .002, .0165 + k * .0024, rz=r): [B.remsa([[(sx * .042, sy * .036, -.004 * (abs(sx) == 1 and abs(sy) == 1) - q * .0022) for sy in (-1, 0, 1)] for sx in (-1, 0, 1)], "hgraf", lambda u, v: (e[0] + (e[2] - e[0]) * u, e[1] + (e[3] - e[1]) * v), bool(q)) for q in (0, 1)]
        [cyl(px, py, .0195, .0215, .012, K_ + "gron", 12) for px, py in ((-.024, .030), (.020, .032))]
        with at(.002, -.003, .0215, rx=4): kupol(0, 0, 0, [(.040, 0), (.047, .003), (.045, .009), (.036, .0155), (.018, .0195), (0, .020)], "t_fralla", 60, 16, 1.18, .92)


def budapest(x, y, z, rz=0):
    """Budapestbakelse: skiva av en rulle hasselnötsmaräng, grädde och mandarin, med florsocker, gräddrosett och chokladstrimmor."""
    n = form.nn(20, 8); a, b, c, d = form.R["t_nots"]; g = form.R["t_budapest"]; r, L = .028, .072
    with at(x, y, z + r * .92, rz=rz):
        R_ = lambda v: r * (1 + .03 * sin(3 * v + 1)); B.remsa([[(s * L / 2, R_(2 * pi * i / n) * cos(2 * pi * i / n), max(-r * .92, R_(2 * pi * i / n) * sin(2 * pi * i / n))) for s in (-1, 1)] for i in range(n + 1)], "hgraf", lambda u, v: (a + (c - a) * v, b + (d - b) * u))
        for s in (-1, 1): P = [(s * L / 2, R_(2 * pi * i / n) * cos(2 * pi * i / n), max(-r * .92, R_(2 * pi * i / n) * sin(2 * pi * i / n))) for i in range(n)]; ruta(P, [((g[0] + g[2]) / 2 + .48 * (g[2] - g[0]) * p[1] / r, (g[1] + g[3]) / 2 + .48 * (g[3] - g[1]) * p[2] / r) for p in P], "hgraf", (s, 0, 0))
        [klump(.012 * cos(k * 1.257), .012 * sin(k * 1.257), r + .003, .010, .010, .008, K_ + "creme", 0, 1) for k in range(5)]; klump(0, 0, r + .010, .010, .010, .010, K_ + "creme", 0, 1)
        with at(.004, 0, r + .014, rz=30, rx=20): klump(0, 0, .004, .017, .007, .008, K_ + "orange", 0, 2)
        [ror([(-.028 + i * .014, -.014, r * .86 + .002), (-.022 + i * .014, .0, r + .0015), (-.026 + i * .014, .014, r * .86 + .002)], .0011, K_ + "brun", 4) for i in range(5 if form.LOD == 0 else 0)]


def tartbit(x, y, z, rz=30):
    """Bit av prinsesstårta: synliga lager i snittet, marsipan över rundningen, florsocker."""
    n = form.nn(6, 2); a, b, c, d = form.R["t_snitt"]; g = form.R["t_marsipan"]; w, r = .36, .098; h = lambda t: .062 - .020 * max(0, (t - .62) / .38) ** 2.2; T_ = [0, .35, .62, .78, .90, 1.]
    with at(x, y, z, rz=rz):
        for s in (-1, 1):
            q = [[(r * t * cos(s * w), r * t * sin(s * w), e * h(t)) for e in (0, 1)] for t in T_]; B.remsa(q, "hgraf", lambda u, v: (a + (c - a) * T_[round(u * 5)], b + (d - b) * v), s > 0)
        B.remsa([[(r * t * cos(v), r * t * sin(v), h(t) + .0008) for t in T_] for v in (-w + 2 * w * i / n for i in range(n + 1))], "sgraf", lambda u, v: (g[0] + (g[2] - g[0]) * (.3 + .4 * u), g[1] + (g[3] - g[1]) * (.95 - .5 * T_[round(v * 5)])), True)
        B.remsa([[(r * cos(v), r * sin(v), k * h(1)) for k in (0, 1)] for v in (-w + 2 * w * i / n for i in range(n + 1))], "sgraf", lambda u, v: (g[0] + (g[2] - g[0]) * (.2 + .4 * u), g[1] + (g[3] - g[1]) * (.03 + .1 * v)))


def blomma(x, y, z, f, h=.10, lut=(0, 0), s=1., gron=1):
    """Snittblomma: böjd stjälk, ett par blad, kronblad i två varv runt en gul mitt. z = vasens kant."""
    X = (x + lut[0], y + lut[1], z + h); ror([(x, y, z - .05), (x + lut[0] * .3, y + lut[1] * .3, z + h * .5), X], .0016, K_ + "gron", 5, .02)
    if gron:
        for k in range(2):
            with at(x + lut[0] * .35, y + lut[1] * .35, z + h * (.25 + .22 * k), rz=k * 170 + 40 + h * 900, rx=35): klump(0, .018, 0, .006, .019, .0015, K_ + "gron", 0, 1)
    with at(*X, rz=h * 2000, rx=-lut[1] * 700, ry=lut[0] * 700, s=s):
        for v, N_, l, u in ((0, 7, .013, 12), (25, 6, .009, 42)):
            for k in range(N_ if form.LOD == 0 else 3):
                with at(0, 0, 0, rz=v + k * 360 / N_):
                    with at(0, 0, 0, rx=u): klump(0, l * .95, 0, l * .42, l, .0016, K_ + f, 0, 1)
        klump(0, 0, .002, .0042, .0042, .0032, K_ + "gul", 0, 1)


def brodhylla():
    """Brödhylla bakom disken: lutande hyllplan med limpor, frallor i korgar, kakburkar överst."""
    W = 1.9; [lada(x - .015, x + .015, 0, .38, 0, 2.0, BJ, .004, adr=2) for x in (-W / 2, 0, W / 2)]; [lada(a, b, .006, .0092, .845, 1.978, BJ, 0, adr=0) for a, b in ((-W / 2 + .004, -.004), (.004, W / 2 - .004))]; lada(-W / 2 + .003, W / 2 - .003, .006, .37, .08, .82, "port_gron", .004); B.skapluckor(-W / 2, W / 2, 4, .371, .10, .81, "port_gron"); lada(-W / 2 - .01, W / 2 + .01, 0, .42, .82, .85, BJ, .006, adr=0)
    for z in (1.12, 1.44, 1.76):
        with at(0, 0, z, rx=0): lada(-W / 2 + .012, -.012, .01, .36, 0, .018, BJ, .003, adr=0), lada(.012, W / 2 - .012, .01, .36, 0, .018, BJ, .003, adr=0), ror([(-W / 2, .355, .055), (W / 2, .355, .055)], .006, G_, 8)
    for i in range(6): limpa(-.80 + i * .145, .19, 1.138, .27, .052, 90 + (rnd() - .5) * 8, ("brun", "orange")[i % 2] if i % 3 else "brun")
    for i in range(5): limpa(.13 + i * .165, .19, 1.138, .24, .060, 90 + (rnd() - .5) * 10, "brun")
    for kx in (-.72, -.27):
        svarv([(.146, 0), (.190, .10), (.185, .10), (.14, .006), (0, .006)], "bjork", 18, 50, x=kx, y=.19, z=1.458, tat=False); [fralla(kx + R_k * cos(k * 1.05 + o), .19 + R_k * sin(k * 1.05 + o), zz, k * 50) for R_k, zz, o, N_ in ((.112, 1.520, 0, 6), (.045, 1.548, .5, 4)) for k in range(N_)]
    for i in range(4): limpa(.20 + i * .19, .19, 1.458, .30, .050, 90 + (rnd() - .5) * 8, "orange" if i % 2 else "brun")
    # nedersta planet: bakplåt med kanelbullar, brödpåsar och skärbräda med uppskuren limpa
    with at(-.70, .19, .852): lada(-.19, .19, -.15, .15, 0, .010, RF, .003); [bulle(-.125 + (i % 4) * .083, -.085 + i // 4 * .085, .011, .040) for i in range(11)]
    with at(-.24, .19, .851, rz=4): lada(-.17, .17, -.11, .11, 0, .020, BJ, .006, adr=0); limpa(-.03, 0, .021, .22, .055, 3, "brun"); [(cyl(.105 + i * .022, -.045 + i * .05, .021 + i * .004, .030 + i * .004, .042, K_ + "brun", 20, .002), cyl(.105 + i * .022, -.045 + i * .05, .0302 + i * .004, .0306 + i * .004, .038, K_ + "creme", 20)) for i in range(2)]
    for i in range(4): x = .16 + i * .20; platta([(x - .065, .12), (x + .065, .12), (x + .065, .24), (x - .065, .24)], .851, 1.02 + .012 * (i % 2), K_ + ("creme", "brun")[i % 2], .010); lada(x - .067, x + .067, .150, .243, 1.018 + .012 * (i % 2), 1.034 + .012 * (i % 2), K_ + ("brun", "creme")[i % 2], .003)
    for i in range(6): x = -.82 + i * .30; f = ("rod", "creme", "bla", "gron", "creme", "gul")[i]; cyl(x, .18, 1.778, 1.93, .075, K_ + f, 20, .004), cyl(x, .18, 1.93, 1.945, .078, RF, 20)
    [(tavla_s(f"pris{n}", x, .362, z, .085, .048)) for n, x, z in ((8, -.45, 1.128), (8, .48, 1.128), (9, -.50, 1.448), (8, .50, 1.448))]
    kol(-W / 2, W / 2, 0, .38, 0, 2.0, "wood")


def tavla_s(n, x, y, z, w, h): lada(x - w / 2, x + w / 2, y, y + .002, z - h / 2, z + h / 2, K_ + "creme", 0); bild(n, x, y + .0035, z, w, h, "sgraf")


def meny(): lada(-.80, .80, 0, .022, -.50, .50, BJ, .005); bild("meny", 0, .0245, 0, 1.52, .9456, "sgraf")


def kafebord(n=0):
    """Runt cafébord med marmorerad skiva på gjutjärnsfot: kaffe, bulle på assiett, blomma."""
    cyl(0, 0, .705, .73, .34, K_ + "creme", 44, .006); svarv([(.338, .7035), (.347, .705), (.348, .712), (.348, .726), (.345, .7315), (.338, .732)], RF, 44, 50, tat=False); ror([(0, 0, .05), (0, 0, .71)], .028, S_, 12); [ror([(0, 0, .16), (.12 * cos(v), .12 * sin(v), .07), (.27 * cos(v), .27 * sin(v), .012)], .016, S_, 8, .08) for v in (.4, .4 + 2.094, .4 + 4.189)]
    for i in range(2 if n % 2 == 0 else 1): s = 1 - 2 * i; B.mugg(.16 * s, .10 * s, .7315, "creme", 40 + 180 * i, 1, True); svarv([(.05, 0), (.085, .010), (.087, .013), (.05, .004), (0, .004)], K_ + "creme", 22, 50, x=.03 * s, y=.20 * s, z=.731, tat=False); bulle(.03 * s, .20 * s, .736) if (n + i) % 2 == 0 else tartbit(.03 * s, .20 * s, .736)
    svarv([(.020, 0), (.028, .012), (.031, .032), (.029, .055), (.020, .076), (.0165, .086), (.019, .093), (.016, .090)], K_ + ("bla", "creme")[n % 2], 20, 60, x=-.05, y=-.02, z=.731); [blomma(-.05, -.02, .820, f, h_, lu) for f, h_, lu in (((("rod", .075, (.022, 0)), ("creme", .095, (-.015, .012)), ("rod", .060, (-.012, -.022))) if n % 2 == 0 else (("gul", .085, (.012, .014)), ("rosa", .070, (-.022, -.006)))))]
    kol(-.30, .30, -.30, .30, .70, .733, "wood"), kol(-.08, .08, -.08, .08, 0, .70, "metal")


def kafestol():
    """Böjträstol: rund sits, böjd rygg."""
    f = "port_brun"; svarv([(.19, .435), (.205, .445), (.205, .462), (.17, .468), (0, .460)], f, 28, 50); [ror([(.15 * cos(v), .15 * sin(v), .44), (.185 * cos(v), .185 * sin(v), 0)], .015, f, 10, r1=.012) for v in (.7, 2.44)]
    ror([(-.155, -.215, 0), (-.135, -.165, .44), (-.165, -.225, .80), (-.09, -.265, .90), (.09, -.265, .90), (.165, -.225, .80), (.135, -.165, .44), (.155, -.215, 0)], .0145, f, 12, .10); ror([(-.085, -.185, .46), (-.10, -.225, .70), (0, -.245, .80), (.10, -.225, .70), (.085, -.185, .46)], .011, f, 10, .09)
    n = 20; ror([(.155 * cos(2 * pi * i / n), .155 * sin(2 * pi * i / n), .24) for i in range(n + 1)], .009, f, 8); kol(-.2, .2, -.2, .2, 0, .465), kol(-.18, .18, -.28, -.19, .465, .91)


INNE = {"Rummen_B": (rum, "b"), "Rummen_K": (rum, "k"), "Trasmatta_Bla": (B.trasmatta, "t_trasa_bla", 2.0, 1.32, "sgraf"), "Trasmatta_Rod": (B.trasmatta, "t_trasa_rod", 2.0, 1.32, "sgraf"), "Soffa_Rod": (B.soffa, 1.95, "t_soffrod", "sgraf"), "Soffa_Gron": (B.soffa, 1.95, "t_soffgron", "sgraf"), "Kakelugn": (kakelugn,), "Lampa_Skarm": (tak_lampa, "skarm"), "Lampa_Klot": (tak_lampa, "klot"), "Pinnstol": (pinnstol,), "Pinnstol_Rod": (pinnstol, "farg:rod"), "Golvlampa": (golvlampa,), 
        "Gardin_170_Ros": (gardin_par, 1.70, 1.42, "t_ros", .10), "Gardin_170_Rutig": (gardin_par, 1.70, 1.42, "t_rutig", .10), "Gardin_170_Blad": (gardin_par, 1.70, 1.42, "t_blad", .10), "Gardin_170_Rand": (gardin_par, 1.70, 1.42, "t_rand", .10), "Gardin_195_Rutig": (gardin_par, 1.95, 1.42, "t_rutig", .10), "Gardin_195_Blad": (gardin_par, 1.95, 1.42, "t_blad", .10), "Gardin_195_Ros": (gardin_par, 1.95, 1.42, "t_ros", .10),
        "Disk": (disk,), "Brodhylla": (brodhylla,), "Meny": (meny,), "Kafebord_01": (kafebord, 0), "Kafebord_02": (kafebord, 1), "Kafestol": (kafestol,)}
