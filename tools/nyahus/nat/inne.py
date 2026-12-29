"""Transformatorstationernas inredning. x = bredd, y = djup (fram = +y), z = höjd."""
import json, sys
from pathlib import Path
from form import *  # noqa: F401,F403
import form, numpy as np, patina
from ute import skylt, triangel, matt, bst  # noqa: F401
import importlib.util
_s = importlib.util.spec_from_file_location("bst_inne", Path(__file__).resolve().parents[1] / "brand/inne.py"); _u = sys.modules["ute"]; sys.modules["ute"] = bst
bi = importlib.util.module_from_spec(_s); _s.loader.exec_module(bi); sys.modules["ute"] = _u
S_, K_, G_, BJ = "platsvart", "farg:", "ngraf", "bjork"
ROT = Path(__file__).resolve().parents[3]
HUS = {"T": ("TransformerSubstation_01", ("Interior",)), "S": ("TransformerStation_E_01", ("TransformerStation_01_INT_Walls",)), "N": ("TransformerStation_E_02", ("TransformerStation_E_02_INT_Walls",))}


def malning(k):
    """Målad bröstning på innerväggarna: spelets väggytor klippta till ett band över golvet, 4 mm utanpå, med svart list i överkanten."""

    n, slots = HUS[k]; o = json.loads((ROT / f".tmp/nyahus/s_{n}.json").read_text())[0]; d = np.load(o["npz"]); P, F, M = d["P"], d["F"], d["M"]; mm = json.loads(str(d["mats"])); idx = [i for i, (s, e) in enumerate(mm) if s in slots]; T_ = P[F[np.isin(M, idx)]]
    N = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); L = np.linalg.norm(N, axis=1); N = N / np.maximum(L, 1e-9)[:, None]
    def golv(x, z, y): return {"T": 0.01, "S": .84 if x > 4.5 and z > -.7 else .04, "N": 5.25 if y > 5.2 else 1.2 if x < 3 and z > .2 else .05}[k]
    for t, nn_, a in zip(T_, N, L / 2):
        if abs(nn_[1]) > .05 or a < .004 or np.ptp(t[:, 1]) < .25: continue
        c = t.mean(0); g = golv(c[0], c[2], c[1]); lo, hi = g + .002, g + 1.38
        for z0, z1, mat, e in ((lo, hi, "nbrost", .004), (hi, hi + .028, S_, .0045)):
            Q = [tuple(p) for p in t]
            for lim, s in ((z0, 1), (z1, -1)):
                U = []
                for p, q in zip(Q, Q[1:] + Q[:1]):
                    ip, iq = (p[1] - lim) * s >= 0, (q[1] - lim) * s >= 0
                    if ip: U.append(p)
                    if ip != iq: w = (lim - p[1]) / (q[1] - p[1]); U.append(tuple(p[i] + (q[i] - p[i]) * w for i in range(3)))
                Q = U
                if len(Q) < 3: break
            if len(Q) < 3: continue
            ax = 0 if abs(nn_[0]) < .7 else 2; B_ = [(p[0] + nn_[0] * e, p[2] + nn_[2] * e, p[1]) for p in Q]; ruta(B_, [(p[ax] / 2, p[1] / 2) for p in Q], mat, (nn_[0], nn_[2], nn_[1]))


def nat(k):
    """Helt trådnät i stället för spelets trasiga. Varje nätbit i spelets modell blir en hel ruta, synlig från båda håll."""
    n, _ = HUS[k]; o = json.loads((ROT / f".tmp/nyahus/s_{n}.json").read_text())[0]; d = np.load(o["npz"]); P, F, M = d["P"], d["F"], d["M"]; mm = json.loads(str(d["mats"])); i = next(i for i, (s, e) in enumerate(mm) if s.endswith(("wire_mesh", "_Mesh"))); F = F[M == i]
    _, w = np.unique(P.round(3), axis=0, return_inverse=True); w = w.ravel(); far = np.arange(w.max() + 1)
    def rot(a):
        while far[a] != a: far[a] = far[far[a]]; a = far[a]
        return a
    for a, b, c in w[F]: far[rot(b)] = rot(a); far[rot(c)] = rot(a)
    g = np.array([rot(a) for a in w[F[:, 0]]]); L = []
    for q in np.unique(g):
        v = P[F[g == q]].reshape(-1, 3); lo, hi = v.min(0), v.max(0)
        if abs(lo[2]) > 4.95: continue
        if k == "S" and hi[2] - lo[2] > 3: L += [((.745, .15, -.62), (.745, 3.14, 1.96)), ((.745, 2.22, 1.98), (.745, 3.14, 3.31))]
        else: L.append((lo, hi))
    for lo, hi in L:
        lo, hi = np.array(lo, float), np.array(hi, float); ax = 0 if hi[0] - lo[0] < hi[2] - lo[2] else 2; m = (lo[ax] + hi[ax]) / 2; b = 2 - ax
        for s in (1, -1):
            c = m + s * .001; Q = [(lo[b], lo[1]), (hi[b], lo[1]), (hi[b], hi[1]), (lo[b], hi[1])]; ruta([((c, u, v) if ax == 0 else (u, c, v)) for u, v in Q], [(u / .4, v / .4) for u, v in Q], "nnat", (s, 0, 0) if ax == 0 else (0, s, 0))


def stang(x, y, z0, L, f, krok=True):
    """Manöverstång: målat isolerrör med gummigrepp, stoppring och krok."""
    ror([(x, y, z0), (x, y, z0 + L)], .016, K_ + f, 12); svarv([(.0195, .0), (.022, .01), (.022, .34), (.0195, .35)], K_ + "svart", 12, 40, x=x, y=y, z=z0 - .01, tat=True); svarv([(.017, 0), (.034, .006), (.034, .014), (.017, .02)], K_ + "svart", 14, 40, x=x, y=y, z=z0 + .52)
    for h in (.9, 1.25): svarv([(.0168, 0), (.0175, .005), (.0175, .05), (.0168, .055)], K_ + "creme", 12, 40, x=x, y=y, z=z0 + h, tat=False)
    if krok: ror([(x, y, z0 + L - .01), (x, y, z0 + L + .08), (x + .045, y, z0 + L + .10), (x + .05, y, z0 + L + .06)], .007, "rostfri", 8, .02)
    else: lada(x - .024, x + .024, y - .02, y + .02, z0 + L, z0 + L + .13, K_ + "svart", .006); klump(x, y, z0 + L + .14, .012, .012, .012, K_ + "rod")


def manoverstanger():
    """Tavla med manöverstänger och spänningsprovare. z = 0 vid golvet."""
    for z in (.62, 1.78): lada(-.42, .42, 0, .022, z - .05, z + .05, BJ, .004, adr=0)
    lada(-.40, .40, .0, .11, .10, .16, BJ, .004, adr=0); lada(-.40, .40, .098, .112, .10, .215, BJ, .004, adr=0)
    for i, (x, f, L) in enumerate(((-.30, "gul", 1.92), (-.10, "rod", 1.80), (.10, "gul", 1.60), (.30, "orange", 1.42))):
        with at(0, 0, 0, ry=(-.5, .4, -.3, .6)[i]): stang(x, .058, .175, L, f, i != 3)
        for z in (.62, 1.78):
            if z < .17 + L: ror([(x - .028, .02, z), (x - .028, .062, z), (x - .012, .084, z), (x + .012, .084, z), (x + .028, .062, z), (x + .028, .056, z)], .005, "stal", 6)
    kol(-.42, .42, 0, .1, .1, 1.9, "wood")


def slinga(x, z, r, mat, varv=5, frö=0, h=1.5):
    """Upphängd kabelhärva: ojämna varv som hänger av sin egen tyngd."""
    rn = lambda i, k: sin(i * 2.399 + k * 1.7 + frö) * .5 + sin(i * 5.1 + k) * .5; n = form.nn(36, 9)
    for i in range(varv if form.LOD < 2 else 2):
        rr, dy = r * (1 + .05 * rn(i, 1)), .045 + .016 * (i % 3) + .004 * rn(i, 2); P = []
        for k in range(n + 1): v = 2 * pi * k / n; s = 1 - cos(v); P.append((x + rr * .72 * sin(v) * (1 + .18 * s / 2) + .012 * rn(i, 3) * s, dy + .006 * sin(3 * v + i), z - rr * h / 2 * s - .010 * i * s / 2))
        ror(P, .0075, mat, 6)


def jordlinor():
    """Jordningsdon på krokbräda: gröna kablar, klämmor och skylt."""
    lada(-.46, .46, 0, .022, 1.60, 1.70, BJ, .004, adr=0)
    for i, (x, m) in enumerate(((-.30, K_ + "gron"), (.0, K_ + "gron"), (.30, K_ + "svart"))):
        ror([(x, .02, 1.66), (x, .10, 1.655), (x, .115, 1.69)], .007, "stal", 8, .02); slinga(x, 1.665, .21, m, 5, i * 1.3, 1.55 + .1 * i)
        for s in (-1, 1): 
            with at(x + s * .04, .11, 1.22 - .03 * i - .03 * s, ry=s * 12): ror([(0, 0, .30), (0, 0, .06)], .0075, m, 6); lada(-.022, .022, -.014, .014, -.03, .06, "rostfri", .004); lada(-.008, .008, -.016, .016, -.075, -.03, S_, .003); ror([(-.028, 0, -.05), (.028, 0, -.05)], .005, "rostfri", 6)


def gummimatta(L=3.4, W=.95):
    """Räfflad isolermatta med lätt vågig kant."""
    lada(-L / 2, L / 2, -W / 2, W / 2, 0, .006, K_ + "svart", .002)
    if form.LOD < 2:
        n = int(W / .05)
        for k in range(n): y = -W / 2 + .025 + k * W / n; lada(-L / 2 + .02, L / 2 - .02, y - .010, y + .010, .004, .0095, K_ + "morkgra", .002, adr=0)


def penna(x, y, z, rz, f="gul"):
    with at(x, y, z, rz=rz): ror([(-.075, 0, .004), (.068, 0, .004)], .0036, K_ + f, 6); ror([(.068, 0, .004), (.082, 0, .004)], .0034, K_ + "creme", 6, r1=.0008)


def bok(rutan, x, y, z, w, rz=0):
    """Uppslagen journal: buktande sidor och mörka pärmar."""
    h = matt(rutan, w); a, b, c, d = form.R[rutan]; n = form.nn(12, 4)
    with at(x, y, z, rz=rz):
        lada(-w / 2 - .008, w / 2 + .008, -h / 2 - .006, h / 2 + .006, 0, .004, K_ + "morkgra", .001); f = lambda u: .006 + .013 * abs(sin(pi * u * 2)) ** .7 * (1 - .35 * abs(2 * u - 1))
        for i in range(n):
            u, v = i / n, (i + 1) / n; X = lambda t: w / 2 - w * t                                                              # sett uppifrån med ryggen från läsaren: +x till vänster
            ruta([(X(u), h / 2, f(u)), (X(v), h / 2, f(v)), (X(v), -h / 2, f(v)), (X(u), -h / 2, f(u))], [(a + (c - a) * u, b), (a + (c - a) * v, b), (a + (c - a) * v, d), (a + (c - a) * u, d)], G_, (0, 0, 1))
            for y_, s in ((h / 2, 1), (-h / 2, -1)): ruta([(X(u), y_, .003), (X(v), y_, .003), (X(v), y_, f(v)), (X(u), y_, f(u))], [(a + .01, b + .01)] * 4, G_, (0, s, 0))


def pulpet():
    """Väggfast skrivpulpet med driftjournal, penna i snöre och kopplingssedlar. z = 0 vid golvet."""
    for x in (-.36, .36): lada(x - .012, x + .012, 0, .40, .86, .98, BJ, .004, adr=1)
    lada(-.40, .40, 0, .02, .84, 1.14, BJ, .004, adr=0); lada(-.374, .374, .018, .40, .862, .88, BJ, .003, adr=0)
    with at(0, .02, 1.085, rx=-14): lada(-.42, .42, 0, .45, 0, .020, BJ, .005, adr=0); lada(-.42, .42, .438, .456, .012, .038, BJ, .004, adr=0); bok("journal", -.06, .235, .0205, .42, 3); ror([(.24, .10, .024), (.26, .20, .024), (.23, .30, .025), (.245, .36, .026)], .0014, K_ + "creme", 4, .03); penna(.25, .39, .021, 12)
    with at(0, .0, 0): lada(-.40, .40, 0, .14, 1.36, 1.378, BJ, .004, adr=0)
    for i, (x, w, h, f) in enumerate(((.33, .05, .28, "gron"), (.275, .045, .27, "svart"), (.215, .06, .285, "bla"), (.155, .045, .265, "rod"))):
        with at(x, .01, 1.379, ry=(0, 0, 1.2, 4)[i]): lada(-w / 2, w / 2, 0, .115 + .004 * (i % 2), 0, h, K_ + f, .004); lada(-w / 2 + .010, w / 2 - .010, .117 + .004 * (i % 2), .1195 + .004 * (i % 2), h * .55, h * .82, K_ + "creme", 0)
    bi.mugg(-.27, .07, 1.379, "bla", 40); klump(-.10, .07, 1.40, .034, .022, .020, K_ + "morkgra")
    kol(-.42, .42, 0, .45, .84, 1.12, "wood")


def visare(x, z, w=.15, n="instr"):
    """Instrument i svart sarg, glas framför."""
    svarv([(w * .50, 0), (w * .56, .004), (w * .56, .026), (w * .51, .030), (w * .50, .022)], S_, 28, 40, tat=False) if False else None
    lada(x - w * .58, x + w * .58, .03, .052, z - w * .58, z + w * .58, S_, .006); bild(n, x, .0535, z, w, w, G_)
    for s in ((-1, -1), (1, -1), (-1, 1), (1, 1)): klump(x + s[0] * w * .53, .053, z + s[1] * w * .53, .004, .002, .004, "stal")


def vred(x, z, v):
    with at(x, .03, z, ry=v): 
        with at(0, 0, 0, rx=-90): svarv([(.038, 0), (.040, .004), (.036, .012), (.020, .016)], S_, 18, 40)
        lada(-.011, .011, .012, .045, -.045, .045, S_, .005); lada(-.003, .003, .0445, .0465, .015, .042, K_ + "creme", 0)


def lyse_(x, z, f):
    with at(x, .03, z, rx=-90): svarv([(.018, 0), (.020, .003), (.019, .010), (.015, .012)], "stal", 16, 40); svarv([(.0145, .010), (.0140, .018), (.008, .024), (0, .025)], K_ + f, 14, 60)


def instrumenttavla():
    """Kontrolltavla i lackad plåt: sex fack med instrument, vred, lampor och skyltar. z = 0 vid golvet."""
    W_ = 2.40
    lada(-W_ / 2, W_ / 2, 0, .34, 0, .10, S_, .004); lada(-W_ / 2, W_ / 2, 0, .36, 2.06, 2.10, "nskap", .006)
    with at(0, .33, 0):
        for i in range(6):
            x = W_ / 2 - .2 - i * .4; lada(x - .198, x + .198, -.33, .03, .10, 2.06, "nskap", .005, adr=2); visare(x, 1.80, .17, ("instr", "instr_b", "instr", "instr_c", "instr_b", "instr")[i])
            if i % 3 != 2: visare(x, 1.56, .14, ("instr_b", "instr_b", "", "instr_c", "instr")[i])
            else: [lada(x - .05 + .035 * k, x - .032 + .035 * k, .03, .045, 1.52, 1.60, K_ + "creme", .003) for k in range(4)]
            bild(f"f{i + 1}", x, .0325, 1.41, .13, .13 * matt("f1", 1), G_); lyse_(x + .06, 1.30, "rod"), lyse_(x - .06, 1.30, "gron"); vred(x, 1.14, (0, 90, 0, 0, 90, 0)[i])
            lada(x - .15, x + .15, .028, .036, .34, .92, "nskap", .004); ror([(x - .12, .035, .60), (x - .12, .062, .61), (x - .12, .062, .69), (x - .12, .035, .70)], .006, "rostfri", 8, .012)
            patina.marke(f"nott{i % 2}", x + .01, 1.13, .19 + .03 * (i % 3), .22, y=.0322); patina.marke(f"nott{(i + 1) % 2}", x - .12, .65, .12, .20, y=.0372); patina.marke(f"kant{i % 2}", x - .186, 1.08, .024, 1.9, y=.0324, vand=i % 2); patina.marke(f"skav{i % 2}", x, .145, .36, .08, y=.0322)
            [lada(x - .11, x + .11, .029, .031, .17 + .022 * k, .177 + .022 * k, S_, 0) for k in range(5)] if form.LOD < 2 else None
    kol(-W_ / 2, W_ / 2, 0, .37, 0, 2.1, "metal")


def sakringstavla():
    """Marmorerad tavla med porslinssäkringar, huvudbrytare och reservproppar i hylla."""
    lada(-.46, .46, 0, .03, 1.05, 1.95, BJ, .004); lada(-.43, .43, .028, .045, 1.08, 1.92, K_ + "ljusgra", .003)
    for r in range(3):
        for k in range(6):
            with at(-.34 + k * .115, .044, 1.30 + r * .165, rx=-90): svarv([(.036, 0), (.036, .016), (.030, .020)], K_ + "creme", 18, 40); svarv([(.027, .018), (.026, .040), (.021, .046), (.017, .046), (.015, .042), (0, .042)], K_ + "porslin", 18, 40)
            if form.LOD == 0: lada(-.355 + k * .115, -.325 + k * .115, .045, .0465, 1.352 + r * .165, 1.364 + r * .165, K_ + "creme", 0)
    lada(-.10, .10, .044, .10, 1.76, 1.89, S_, .008); ror([(-.0, .10, 1.80), (-.0, .15, 1.835)], .010, K_ + "rod", 10)
    for x in (-.30, .30): ror([(x, .02, 1.94), (x, .02, 2.75)], .012, "stal", 8); lada(x - .025, x + .025, 0, .012, 2.3, 2.32, "stal", .002)
    lada(-.44, .44, 0, .16, 1.0, 1.018, BJ, .004, adr=0)
    for i, (x, f) in enumerate(((-.34, "rod"), (-.24, "rod"), (-.13, "gul"), (.02, "bla"), (.12, "bla"))): lada(x - .044, x + .044, .03, .12, 1.019, 1.075 + .012 * (i % 2), K_ + f, .002); lada(x - .03, x + .03, .1205, .1215, 1.03, 1.06, K_ + "creme", 0)
    for i in range(4): 
        with at(.24 + .05 * i, .07 + .02 * (i % 2), 1.019): svarv([(.012, 0), (.013, .004), (.013, .040), (.010, .048), (0, .049)], K_ + "porslin", 12, 40)


def montorshjalm(x, y, z, f, rz=0):
    """Skyddshjälm: kupa med tre åsar, kort skärm och kantlist."""
    n, m = form.nn(28, 10), form.nn(8, 3)
    def p(t, v): a = v * pi / 2; k = 1 + .035 * max(0, 1 - abs(sin(t)) * 6) * sin(a) + .02 * max(0, 1 - abs(abs(sin(t)) - .35) * 9) * sin(a); fr = max(0, cos(t)) ** 1.3 * max(0, v - .84) * .24; return (.108 * sin(a) * sin(t) * k, (.135 * k * sin(a) + fr) * cos(t), .135 * cos(a) * k)
    with at(x, y, z, rz=rz):
        bm = bmesh.new(); topp = bm.verts.new(p(0, 0)); Q = [[bm.verts.new(p(2 * pi * i / n, j / m)) for i in range(n)] for j in range(1, m + 1)]; Q.append([bm.verts.new(Vector(p(2 * pi * i / n, 1)) * .955 + Vector((0, 0, .002))) for i in range(n)]); Q.append([bm.verts.new(Vector(p(2 * pi * i / n, .7)) * .955) for i in range(n)])
        for i in range(n): bm.faces.new((topp, Q[0][(i + 1) % n], Q[0][i])); [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(Q, Q[1:])]
        bm.faces.new(Q[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj(bm, K_ + f, 60); ror([p(2 * pi * i / 24, 1) for i in range(25)], .003, K_ + f, 6)


def bricka(x, z, w, ry=0, y=.0):
    """Hängande varningsbricka i plast, tryck på båda sidor."""
    h = w * matt("s_bricka", 1)
    with at(x, y, z, ry=ry):
        lada(-w / 2, w / 2, -.0012, .0012, -h / 2, h / 2, K_ + "rod", 0); bild("s_bricka", 0, .0030, 0, w, h, G_)
        with at(0, 0, 0, rz=180): bild("s_bricka", 0, .0030, 0, w, h, G_)


def hjalmkrok():
    """Krokbräda med två skyddshjälmar, kabelhärva och varningsbricka."""
    lada(-.50, .50, 0, .022, 1.62, 1.72, BJ, .004, adr=0)
    for x in (-.36, -.12, .12, .36): ror([(x, .02, 1.68), (x, .09, 1.665), (x, .105, 1.70)], .006, "stal", 8, .02)
    lada(-.50, .50, 0, .30, 1.76, 1.78, BJ, .004, adr=0)
    for x in (-.42, .42): profil([(.0, 1.64), (.022, 1.64), (.24, 1.755), (.24, 1.762), (.0, 1.762)], x - .010, x + .010, BJ, .002)
    montorshjalm(-.30, .155, 1.782, "gul", 24); montorshjalm(.02, .150, 1.782, "creme", -16); montorshjalm(.33, .16, 1.782, "gul", 8)
    slinga(-.12, 1.672, .17, K_ + "orange", 6, 2.1, 1.5); slinga(.12, 1.672, .13, K_ + "svart", 4, 4.4, 1.6); ror([(.36, .10, 1.69), (.362, .10, 1.60)], .0016, K_ + "creme", 4); bricka(.36, 1.535, .10, -4, .10)


def kabeltrumma(R_=.55, B_=.62, kabel=.8):
    """Kabeltrumma i trä på högkant, svart kabel, två bommar mot rullning."""
    n = form.nn(36, 14)
    with at(0, 0, R_, ry=90):
        for s in (-1, 1):
            z = s * B_ / 2; P = rund(R_, n=36); lo, hi = sorted((z, z - s * .045)); k = 9; b_ = 2 * R_ / k
            for i in range(k):                                                                     # gaveln av brädor, sågade i cirkel
                u, v = -R_ + i * b_ + .002, -R_ + (i + 1) * b_ - .002; w = lambda t: (max(0, R_ * R_ - t * t)) ** .5; q = [u + (v - u) * j / 4 for j in range(5)]; C = [(t, w(t)) for t in q] + [(t, -w(t)) for t in reversed(q)]; C = [c for j, c in enumerate(C) if j == 0 or (Vector(c) - Vector(C[j - 1])).length > .004]
                if len(C) > 2: platta(C, lo + .001 * (i % 3), hi - .001 * (i % 2), "bjork", .002)
            for t in (-.30, .30): a, c = sorted((z, z + s * .022)); lada(t * R_ * 2 - .055, t * R_ * 2 + .055, -R_ * .78, R_ * .78, a, c, "bjork", .003, adr=1)
            a, c = sorted((z + s * .020, z + s * .032)); svarv([(.045, a), (.075, a), (.075, c), (.045, c), (.045, a)], "stal", 20, 40, tat=False)
            for j in range(6): v = j * pi / 3; klump(R_ * .55 * cos(v), R_ * .55 * sin(v), z + s * .024, .014, .014, .008, "stal")
        r0, v = R_ * kabel, 13 if form.LOD == 0 else 7; b_ = (B_ - .10) / v; svarv([(r0 - .03, -B_ / 2 + .046)] + [(r0 + (b_ * .5) * abs(sin(pi * t / 6)) - .02, -B_ / 2 + .05 + b_ * (t / 6)) for t in range(6 * v + 1)] + [(r0 - .03, B_ / 2 - .046)], K_ + "svart", 32, 70, tat=False)
    ror([(B_ * .28, r_ := R_ * kabel * .80, R_ * 1.55), (B_ * .26, r_ + .10, R_ * 1.2), (B_ * .24, r_ + .06, R_ * .75), (B_ * .22, r_ - .02, R_ * .55)], .019, K_ + "svart", 10, .12)
    for s in (-1, 1): lada(-B_ / 2 - .02, B_ / 2 + .02, *sorted((s * .17, s * .27)), 0, .055, "bjork", .006, adr=0)
    kol(-B_ / 2, B_ / 2, -R_ * .8, R_ * .8, 0, R_ * 2, "wood")


def tidning(x, y, z, rz):
    """Hopvikt tidning med korsordet uppåt."""
    with at(x, y, z, rz=rz): lada(-.112, .112, -.152, .152, 0, .0055, K_ + "ljusgra", .002); lada(-.108, .110, -.150, .149, .0056, .0095, K_ + "creme", .001)
    with at(x, y, z + .0102, rz=rz, rx=90): bild("p_korsord", 0, 0, 0, .212, .286, "hgraf")


def vaggskap():
    """Elskåp i grålackad plåt: lucka med gångjärn, vridlås och varningstriangel."""
    lada(-.37, .37, 0, .095, -.48, .48, "ngra", .008); lada(-.345, .345, .090, .108, -.455, .455, "ngra", .005)
    for z in (-.33, .33): cyl(-.352, .106, z - .045, z + .045, .009, "stal", 12)
    with at(.29, .108, 0, rx=-90): svarv([(.026, 0), (.026, .006), (.018, .010), (0, .010)], "stal", 20, 40)
    lada(.284, .296, .116, .128, -.020, .020, K_ + "svart", .003); triangel(-.02, .17, .20, y=.108); kol(-.37, .37, 0, .108, -.48, .48, "metal")


def fikagrejer(sort="s"):
    """Montörernas rast: termos, muggar, matlåda, tändstickor och en tidning."""
    bi.termos(-.36, -.10, 0); bi.mugg(-.18, .06, 0, "bla", 30, kaffe=True); bi.mugg(-.30, .15, 0, "gron", 200)
    if sort == "s": tidning(.22, -.03, 0, 188); penna(.42, .16, .0, 62, "rod")
    with at(-.02, -.16, 0, rz=-7): lada(-.10, .10, -.07, .07, 0, .055, K_ + "ljusgra", .016); lada(-.104, .104, -.074, .074, .055, .070, K_ + "bla", .008); lada(-.03, .03, .072, .080, .040, .066, K_ + "bla", .004)
    with at(.05, .22, 0, rz=25): lada(-.026, .026, -.018, .018, 0, .014, K_ + "gul", .001)


def bord():
    """Rastbord: furuskiva på svart stålstativ, med montörernas fika."""
    lada(-.60, .60, -.35, .35, .705, .735, BJ, .006, adr=0)
    for sx in (-1, 1):
        ror([(sx * .52, -.29, .012), (sx * .52, -.29, .690), (sx * .52, .29, .690), (sx * .52, .29, .012)], .014, S_, 10, .05)
        for sy in (-1, 1): cyl(sx * .52, sy * .29, 0, .02, .018, K_ + "svart", 12)
    ror([(-.52, 0, .690), (.52, 0, .690)], .012, S_, 8)
    with at(0, 0, .735): fikagrejer()
    kol(-.60, .60, -.35, .35, .70, .735, "wood"); [kol(s * .52 - .02, s * .52 + .02, -.31, .31, 0, .70, "metal") for s in (-1, 1)]


def verktygslada():
    """Montörens öppna trälåda med handtag och några verktyg."""
    for y in (-.13, .13): lada(-.26, .26, y - .008, y + .008, 0, .15, BJ, .003, adr=0)
    for x in (-.252, .252): platta_x = [(-.122, 0), (.122, 0), (.122, .15), (.035, .27), (-.035, .27), (-.122, .15)]; profil(platta_x, x - .009, x + .009, BJ, .002)
    lada(-.25, .25, -.125, .125, .004, .016, BJ, .002, adr=0); ror([(-.25, 0, .235), (.25, 0, .235)], .014, BJ, 12)
    for i, (y, f, L) in enumerate(((-.08, "rod", .20), (-.045, "gul", .17), (-.01, "rod", .22))):                     # skruvmejslar
        with at(-.10 + .02 * i, y, .055 + .012 * i, rz=4 * i - 3, ry=-6): ror([(-.12, 0, 0), (-.02, 0, 0)], .013, K_ + f, 10); ror([(-.02, 0, 0), (L - .02, 0, 0)], .0035, "rostfri", 6)
    with at(.02, .065, .075, rz=6, ry=-9): ror([(-.17, -.012, 0), (-.05, -.016, 0), (.02, .0, 0)], .008, K_ + "bla", 8, .04); ror([(-.17, .020, 0), (-.05, .016, 0), (.02, .0, 0)], .008, K_ + "bla", 8, .04); lada(.01, .075, -.012, .012, -.007, .007, "stal", .004)
    with at(.15, -.03, .03): svarv([(.028, 0), (.048, 0), (.048, .02), (.028, .02), (.028, 0)], K_ + "svart", 20, 40, tat=False)
    kol(-.26, .26, -.13, .13, 0, .26, "wood")


def skyltar(k):
    """Skyltar och anslag inomhus, i husets koordinater."""
    v = lambda x, z, yaw: at(x, z, 0, rz=-yaw)                                                                        # yaw som i spelet
    blad = lambda n, x, z, w: (lada(x - w / 2, x + w / 2, 0, .0012, z - w * matt(n, 1) / 2, z + w * matt(n, 1) / 2, K_ + "creme", 0), bild(n, x, .003, z, w - .002, w * matt(n, 1) - .002, G_), [klump(x + s * (w / 2 - .012), .004, z + w * matt(n, 1) / 2 - .012, .005, .003, .005, K_ + "rod") for s in (-1, 1)] if form.LOD == 0 else None)
    ram = lambda n, x, z, w: ([lada(x + s * w / 2 - .011, x + s * w / 2 + .011, 0, .016, z - w * matt(n, 1) / 2 - .011, z + w * matt(n, 1) / 2 + .011, BJ, .003, adr=2) for s in (-1, 1)], [lada(x - w / 2 + .011, x + w / 2 - .011, 0, .0155, z + s * w * matt(n, 1) / 2 - .011, z + s * w * matt(n, 1) / 2 + .011, BJ, .003, adr=0) for s in (-1, 1)], bild(n, x, .006, z, w, w * matt(n, 1), G_))
    if k in "TR":
        with v(-1.485, .0, 90): ram("p_elolycka", .55, 1.72, .30); blad("p_koppling_" + k.lower(), .15, 1.70, .20)
        with v(0, -1.485, 0): skylt("s_fara", .85, 1.95, .40)
    if k == "S":
        for i, x in enumerate((-5.75, -4.05, -2.27)):
            with v(x, -1.69, 0): skylt(f"f{i + 1}", 0, 2.46, .24, y=.035); 
        with v(.485, -1.12, 270): pass
        with v(-6.735, -.0, 90): ram("p_elolycka", .28, 1.75, .34)
        with v(2.6, -.87, 180): ram("schema", 0, 2.52, .62)
        with v(5.2, -.87, 180): blad("p_jour", -.62, 1.62, .22); blad("p_koppling", -.90, 1.58, .20)
        with v(4.335, .7, 270): skylt("s_fara", .0, 2.35, .45)
        with v(4.565, .95, 90): ram("p_elolycka", -.1, 2.55, .34)
        with v(6.12, -.635, 0): skylt("t2", 0, 3.50, .26)
        with v(9.22, -.635, 0): skylt("t1", 0, 3.50, .26)
        with v(-7.165, -1.6, 270): skylt("s_obehorig", 0, 1.8, .42)
    if k == "N":
        for y in (0, 5.2):
            for i, x in enumerate((-5.11, -2.90, -.68, 1.52) if not y else (-2.90, -.68)):
                with v(x, -1.955, 0): skylt(f"f{(i + 1) if not y else i + 5}", 0, y + 2.27, .22, y=.03)
        with v(3.215, 2.45, 90): ram("schema", 0, 2.52, .62)
        with v(3.215, .35, 90): blad("p_jour", .62, 1.60, .22)
        with v(2.785, -4.05, 270): ram("p_elolycka", 0, 1.75, .34)
        with v(-6.185, -3.95, 90): skylt("s_fara", 0, 2.0, .42)
        with v(6.585, -1.05, 270): ram("p_elolycka", 0, 1.75, .34)


INNE = {"Nat_S": (nat, "S"), "Nat_N": (nat, "N"), "Malning_T": (malning, "T"), "Malning_S": (malning, "S"), "Malning_N": (malning, "N"), "Skyltar_T": (skyltar, "T"), "Skyltar_R": (skyltar, "R"), "Vaggskap": (vaggskap,), "Fikagrejer_N": (fikagrejer, "n"), "Skyltar_S": (skyltar, "S"), "Skyltar_N": (skyltar, "N"), "Manoverstanger": (manoverstanger,), "Jordlinor": (jordlinor,), "Gummimatta": (gummimatta,), "Gummimatta_Kort": (gummimatta, 1.5, .8), "Pulpet": (pulpet,), "Instrumenttavla": (instrumenttavla,), "Sakringstavla": (sakringstavla,), "Hjalmkrok": (hjalmkrok,), "Kabeltrumma": (kabeltrumma,), "Kabeltrumma_Liten": (kabeltrumma, .40, .46, .55), "Fikagrejer": (fikagrejer,), "Bord": (bord,), "Verktygslada": (verktygslada,)}


def _anv(fn, sort, bar):
    def g(*a, **k):
        with form.slitet(sort, 1 if fn.__name__ in ("stol", "hjalmkrok") else 0, kant=0, bar=bar): fn(*a, **k)
    return g


SLITNA = {"Manoverstanger": ("plast", True), "Jordlinor": ("plast", True), "Pulpet": (None, True), "Bord": (None, True), "Vaggskap": ("plat", False), "Sakringstavla": (None, True), "Hjalmkrok": ("plast", True), "Kabeltrumma": (None, True), "Kabeltrumma_Liten": (None, True), "Verktygslada": ("plast", True)}
INNE = {n: ((_anv(v[0], *SLITNA[n]), *v[1:]) if n in SLITNA else v) for n, v in INNE.items()}
