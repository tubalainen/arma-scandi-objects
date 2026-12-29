r"""Brandstationens inredning. Väggsaker har ryggen i y = 0 och framsidan mot +y, golvsaker står på z = 0. Rummens ytor och fönster i husets koordinater (x, y = husets z, z = höjd)."""
from form import *  # noqa: F401,F403
import form
from ute import R_, S_, K_, platta_rund, omfattning  # noqa: F401
ST, RF, BJ, LJ = "stal", "rostfri", "bjork", "malat_ljus"
G = .05                                                                                 # golvets höjd
rnd = lambda: form.MOD.rnd.random()
import numpy as _np
JACKOR = _np.load(Path(__file__).resolve().parent / "jackor.npz")


def ringar(x, y, z, r, b, mat, axel="y", varv=6):
    """Rullad slang: skiva med varven synliga på sidorna och koppling ytterst."""
    p = [(.035, -b / 2)]
    for i in range(varv):
        a, c = .035 + (r - .035) * i / varv, .035 + (r - .035) * (i + 1) / varv; m = (a + c) / 2; p += [(a + .002, -b / 2 + .004), (m, -b / 2 - .001), (c - .002, -b / 2 + .004)] if form.LOD == 0 else []
    p += [(r, -b / 2 + .004), (r, b / 2 - .004)] + [(q, -h) for q, h in reversed(p)]
    with at(x, y, z, rx=90 if axel == "y" else 0, ry=90 if axel == "x" else 0): svarv(p, mat, 26, 35, tat=False)


def koppling(a, b, r=.036, mat=RF):
    a, b = Vector(a), Vector(b); m = a + (b - a) * .45; ror([a, m], r * .82, mat, 12), ror([m, b], r, mat, 12)


def hjalm(x, y, z, f, rz=0, visir=True, lampa=False):
    """Brandhjälm av heltäckande typ: skal ned över öronen, kam, fällt visir, pannplåt, nackskydd."""
    n, m = form.nn(24, 9), form.nn(9, 4)

    def skal_(t, v, d=0.):                                                                       # t = varvet (0 = fram), v = 0 topp .. 1 kant
        fr, sid = max(0, cos(t)), abs(sin(t)); w = v * (1.52 + .42 * sid ** 2 - .10 * fr + .22 * max(0, -cos(t))); kam = .010 * math.exp(-(sin(t) * sin(w) * .12 / .020) ** 2) * (1 if cos(t) * sin(w) < .8 else .5)
        rx, ry, rz_ = .122 + d, .150 + d, .150 + d; k = 1 + .05 * max(0, w - 1.57); return (rx * sin(w) * sin(t) * k, ry * sin(w) * cos(t), .02 + (rz_ + kam) * cos(w))
    with at(x, y, z + .045, rz=rz, rx=-5):
        bm = bmesh.new(); top = bm.verts.new(skal_(0, 0)); Q = [[bm.verts.new(skal_(2 * pi * i / n, j / m)) for i in range(n)] for j in range(1, m + 1)]; Q.append([bm.verts.new(skal_(2 * pi * i / n, 1, -.006)) for i in range(n)]); Q.append([bm.verts.new(Vector(skal_(2 * pi * i / n, .8, -.012))) for i in range(n)])
        for i in range(n): bm.faces.new((top, Q[0][(i + 1) % n], Q[0][i])); [bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])) for p, q in zip(Q, Q[1:])]
        bm.faces.new(Q[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj(bm, K_ + f, 60, uv=lambda p: (.5 + p[0] / .34, .5 + p[1] / .40))
        if form.LOD < 2: ror([skal_(2 * pi * i / 28, 1, .0005) for i in range(29)], .0045, K_ + "svart", 6)                                                            # kantlist
        duk(lambda u, v: (lambda p: (p[0] * (1 - .10 * v), p[1] * (1 - .08 * v) - .006, p[2] - .085 * v + .006 * sin(u * 31) * v))(skal_(pi + (u - .5) * 3.6, .97, -.012)), "larm", 18, 3, .004)       # nackskydd
        if visir: duk(lambda u, v: skal_((u - .5) * 2.7, .56 + .34 * v, .0075), K_ + "morkgra", 16, 5, .002); duk(lambda u, v: skal_((u - .5) * 2.7, .885 + .035 * v, .009), K_ + "svart", 16, 1, .003)
        for s in (-1, 1): p = skal_(s * 1.42, .80, .004); cyl_x(p[0], p[1], p[2], .017, .010 * s, K_ + "svart")
        if form.LOD < 2:
            p = skal_(0, .47, .012); q = skal_(0, .60, .012); duk(lambda u, v: skal_((u - .5) * .42 * (1 - .35 * v), .60 - .17 * v, .010), "stal", 4, 3, .003)                       # pannplåt
            for s in (-1, 1): a, b, c, d = form.R["reflex"]; remsa([[skal_(s * (1.75 + .5 * i / 4), .60 + .10 * j, .0025) for j in (0, 1)] for i in range(5)], "grafik", lambda u, v: (a + (c - a) * .4 * u, b + (d - b) * (.3 + .4 * v)), s < 0)
        if lampa: p = Vector(skal_(1.45, .66, .02)); ror([p + Vector((.0, -.04, .0)), p + Vector((.012, .06, .004))], .014, K_ + "svart", 12); ror([p + Vector((.012, .06, .004)), p + Vector((.014, .072, .005))], .016, K_ + "ljusgra", 12)


def cyl_x(x, y, z, r, L, mat):
    with at(x, y, z, ry=90): cyl(0, 0, min(0, L), max(0, L), r, mat, 14)


def reflex(F_, v0, h, n=16):
    """Reflexband runt en plaggdel: F_(u, v) som ytan, lite utanför."""
    a, b, c, d = form.R["reflex"]
    duk(lambda u, v: F_(u, v0 + (v - .5) * h), "grafik", n, 1, .002, uv=lambda p: ((a + c) / 2 + p[0] * .9 * (c - a), b + (d - b) * (.02 + .96 * max(0, min(1, (p[2] - form.MOD._z0) / form.MOD._zh)))))


def band(x, y, z, rx, ry, h=.05, n=18, bak=True):
    """Reflexband som en ring runt kroppen."""
    a, b, c, d = form.R["reflex"]; n = form.nn(n, 8)
    for i in range(n):
        t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; q = [(x + rx * cos(t), y + ry * sin(t)) for t in (t0, t1)]; u = [a + (c - a) * ((i + k) / n) for k in (0, 1)]; tm = (t0 + t1) / 2
        ruta([(*q[0], z), (*q[1], z), (*q[1], z + h), (*q[0], z + h)], [(u[0], b), (u[1], b), (u[1], d), (u[0], d)], "grafik", (cos(tm) / rx, sin(tm) / ry, 0))


def falla(bm, L):
    """Rock i stället för larmjacka: säckbotten skärs bort, nederdelen vidgas och plattas mot väggen, och fållen blir rak och öppen med invikt kant."""
    z1 = -L + .085; bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, z1), plane_no=(0, 0, 1), dist=1e-5, clear_inner=True); K = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - z1) < .002 for v in e.verts)]
    q = bmesh.ops.extrude_edge_only(bm, edges=K)["geom"]; ny = [v for v in q if isinstance(v, bmesh.types.BMVert)]
    for v in ny: v.co.z = -L + .004 * sin(v.co.x * 40)
    for v in bm.verts:                                                                                          # vidgas jämnt från bröstet och ner
        t = max(0, min(1, (-.30 - v.co.z) / max(.2, L - .30))); v.co.x *= 1 + .22 * t + .035 * t * sin(v.co.x * 55); v.co.y = -.045 + (v.co.y + .045) * (1 - .38 * t) + .010 * t * sin(v.co.x * 48 + 1)
    K = [e for e in bm.edges if e.is_boundary and all(v.co.z < -L + .02 for v in e.verts)]; q = bmesh.ops.extrude_edge_only(bm, edges=K)["geom"]
    for v in q:
        if isinstance(v, bmesh.types.BMVert): v.co.z += .10; v.co.x *= .95; v.co.y = -.045 + (v.co.y + .045) * .80
    K = [e for e in bm.edges if e.is_boundary and all(-L + .06 < v.co.z < -L + .14 for v in e.verts)]
    if K: bmesh.ops.holes_fill(bm, edges=K, sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()


def larmjacka(x, y, z, nr=0, rz=0, mat="larm", band=True, skala=(.80, .84, 1.)):
    """Jacka med uträknat tygfall (jacka.py), upphängd i hanken på kroken, ärmarna in mot kroppen. z = kroken. band = reflexer: samma yta som tyget, skuren ur kroppen och lagd strax utanför."""
    J = JACKOR; l = min(form.LOD, 2); a, b, c, d = form.R["reflex"]; S_k = _np.array(skala); s2 = lambda u, v, f="farg_svart": (form.R[f][0] + (.1 + .5 * u) * (form.R[f][2] - form.R[f][0]), form.R[f][1] + (.1 + .5 * v) * (form.R[f][3] - form.R[f][1])); lag = lambda A: _np.concatenate([A[..., :2], _np.where(A[..., 2:] > -.095, -.095 + (A[..., 2:] + .095) * .30, A[..., 2:]) + .045], -1); R_ = lambda n: (lag(J[n]) * S_k).tolist()   # kragen faller ihop när ingen har jackan på sig

    with at(x, y, z - .035, rz=rz):
        bm = bmesh.new(); V = [bm.verts.new(p) for p in R_(f"P{nr}_{l}")]
        for f in J[f"F{nr}_{l}"].tolist():
            try: bm.faces.new([V[i] for i in f])
            except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); L = -min(p[2] for p in R_(f"P{nr}_{l}")); bm.normal_update()
        if not band: falla(bm, L)
        for z0, z1 in ((-L + .055, -L + .110), (-L * .58, -L * .58 + .055)) if band else ():
            q = bm.copy()
            for h in (z0, z1): bmesh.ops.bisect_plane(q, geom=[*q.verts, *q.edges, *q.faces], plane_co=(0, 0, h), plane_no=(0, 0, 1), dist=1e-5)
            q.normal_update(); N = {v: v.normal.copy() for v in q.verts}; bmesh.ops.delete(q, geom=[f for f in q.faces if not z0 < f.calc_center_median().z < z1], context="FACES")
            for v in q.verts: v.co += N[v] * (.0035 if form.LOD == 0 else .006)
            obj(q, "grafik", 180, uv=lambda p, z0=z0, z1=z1: (a + (c - a) * max(.02, min(.98, .5 + p[0] / .75)), b + (d - b) * max(.02, min(.98, (p[2] - z0) / (z1 - z0)))))
        obj(bm, mat, 180, adr=2)
        if form.LOD < 2:
            remsa(R_(f"blixt_{nr}"), mat, lambda u, v: (u * 1.5, v * .1) if not mat.startswith("farg:") else s2(u, v, mat.replace(":", "_")), False)
            for s in (-1, 1):
                for n in ("ficka", "lock"): remsa(R_(f"{n}{s}_{nr}"), mat, lambda u, v: (u * .3, v * .35) if not mat.startswith("farg:") else s2(u, v, mat.replace(":", "_")), True)
            if band and nr % 2 == 0: remsa(R_(f"radio_{nr}"), "farg:svart", s2, True); q = Vector(R_(f"radio_{nr}")[2][3]); ror([q + Vector((-.012, .006, -.01)), q + Vector((-.012, .006, .085))], .004, K_ + "svart", 6)
        ror([(-.022, -.03, -.035), (-.012, -.012, .035), (.012, -.012, .035), (.022, -.03, -.035)], .0035, K_ + "svart", 6, .012)                                   # hank


def larmbyxor(x, y, z, nr=0, mat="larm"):
    """Byxor nedkrängda över stövlarna, klara att kliva i: tyget lägger sig i oregelbundna veck. z = golvet."""
    f = nr * 11.3

    def skrynk(S, n):
        bm = bmesh.new(); n = form.nn(n, 7); Q = []
        for i, (px, py, pz, a, b) in enumerate(S):
            Q.append([bm.verts.new((px + a * (1 + .085 * noise.noise(Vector((cos(t) * 1.6, sin(t) * 1.6, pz * 22 + f)))) * cos(t), py + b * (1 + .085 * noise.noise(Vector((cos(t) * 1.6, sin(t) * 1.6, pz * 22 + f)))) * sin(t), pz + .020 * noise.noise(Vector((cos(t) * 1.2 + f, sin(t) * 1.2, i * .35))))) for t in (2 * pi * k / n for k in range(n))])
        for a, b in zip(Q, Q[1:]): [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for k in range(n)]
        bm.faces.new(Q[0][::-1]), bm.faces.new(Q[-1]); obj(bm, mat, 180)
    k = lambda i: .012 * sin(i * 2.1 + f)
    for s in (-1, 1): skrynk([(x + s * .086 + k(i + s) * .4, y + k(i) * .5, z + .155 + .0205 * i, .083 + .013 * (i % 2) + .004 * (i % 3), .092 + .013 * (i % 2)) for i in range(6)], 20)
    skrynk([(x + k(i) * .5, y + k(i + 2) * .5, z + .250 + .012 * i, .168 + .013 * (i % 2) + .003 * i, .112 + .012 * (i % 2) + .002 * i) for i in range(7)] + [(x, y, z + .334, .178, .116), (x, y, z + .326, .162, .102), (x, y + .004, z + .30, .150, .092), (x, y, z + .285, .10, .06)], 26)
    band(x + .086, y + .002, z + .205, .1045, .1135, .034, 14), band(x - .086, y + .002, z + .205, .1045, .1135, .034, 14)
    for s in (-1, 1): e = .012 * sin(f + s); ror([(x + s * .10, y + .100, z + .335), (x + s * .135 + e, y + .142, z + .29), (x + s * .15 + e, y + .152, z + .24), (x + s * .10 + 2 * e, y + .150, z + .19 + e)], .013, K_ + "rod", 8, .04, 4, ovalt=.22)


def stovel(x, y, z, f="svart", rz=0, h=.33, oppen=False):
    with at(x, y, z, rz=rz):
        if oppen:                                                                      # tomt skaft: man ser ner i stöveln
            platta([(px, py + .05) for px, py in runda(.098, .285, .046, k=5)], 0, .022, K_ + "svart", .004); loft([(0, .05, .022, .046, .137), (0, .052, .05, .048, .134), (0, .038, .09, .045, .108), (0, .0, .13, .047, .062), (0, -.012, .19, .052, .062)], K_ + f, 18)
            svarv([(.050, .185), (.057, .19), (.062, .26), (.066, h - .02), (.069, h - .018), (.069, h), (.066, h + .002), (.062, h), (.058, .26), (.050, .192), (.0, .1915)], K_ + f, 18, 50, y=-.012, tat=False); cyl(0, -.012, .192, .194, .049, K_ + "svart", 14)
            return
        platta([(px, py + .05) for px, py in runda(.098, .285, .046, k=5)], 0, .022, K_ + "svart", .004); loft([(0, .05, .022, .046, .137), (0, .052, .05, .048, .134), (0, .038, .09, .045, .108), (0, .0, .13, .047, .062), (0, -.012, .19, .050, .062), (0, -.012, h, .062, .072)], K_ + f, 18)
        svarv([(.060, 0), (.067, .003), (.067, .016), (.060, .02)], K_ + "gul", 16, x=0, y=-.012, z=h - .02); loft([(0, .150, .024, .040, .034), (0, .150, .05, .036, .030), (0, .14, .07, .02, .02)], K_ + "gul" if f == "svart" else K_ + "svart", 12)


def larmstall(n0, tomma=()):
    """Fyra öppna platser: hjälm på hyllan, jacka i hanken på kroken, stövlar med byxorna på, namnskylt. Ingen plats är den andra lik."""
    n, b, D, H = 4, .76, .48, 2.05; W = n * b
    for i in range(n + 1):
        x = -W / 2 + i * b
        for y in (.02, D - .02): lada(x - .017, x + .017, y - .017, y + .017, 0, H, R_, .004, adr=2)
        for z in (.10, 1.62, H - .02): lada(x - .012, x + .012, .03, D - .03, z - .012, z + .012, R_, .002, adr=1)
        if form.LOD < 2:
            for k in range(7): ror([(x, .037 + k * .067, .11), (x, .037 + k * .067, 1.61)], .003, ST, 4)
            for k in range(9 if form.LOD == 0 else 0): ror([(x, .03, .2 + k * .165), (x, D - .03, .2 + k * .165)], .003, ST, 4)
    for z in (.10, 1.62): [lada(-W / 2, W / 2, y - .009, y + .009, z - .014, z + .014, R_, .002, adr=0) for y in (.02, D - .02)]
    lada(-W / 2, W / 2, .0165, .0235, .12, 1.58, "malat_gra", 0, adr=0)
    for k in range(6): ror([(-W / 2, .05 + k * .078, 1.645), (W / 2, .05 + k * .078, 1.645)], .007, ST, 6)
    for k in range(5): ror([(-W / 2, .06 + k * .09, .125), (W / 2, .06 + k * .09, .125)], .007, ST, 6)
    lada(-W / 2, W / 2, D - .047, D + .008, 1.572, 1.658, R_, .004, adr=0); lada(-W / 2, W / 2, .05, .075, 1.50, 1.54, BJ, .003, adr=0)
    if form.LOD == 0: [slitruta("flagor", [(-W / 2 + i * b + s * .0, D + .0092, 1.578), (-W / 2 + i * b + .11, D + .0092, 1.578), (-W / 2 + i * b + .11, D + .0092, 1.652), (-W / 2 + i * b, D + .0092, 1.652)], (0, 1, 0), .1 * i, .1 * i + .3, .2, .4) for i, s in ((3, 0),)]
    for i in range(n):
        k = n0 + i; dx, g, vr = ((-.015, 0, 5), (.025, 1, -9), (.0, 2, 3), (.03, 3, -4), (-.03, 2, 8), (.01, 1, -3), (0, 0, 0), (-.02, 3, 7))[k % 8]; x = -W / 2 + (i + .5) * b; bild(f"namn{k % 8 + 1}", x, D + .0105, 1.615, .30, .0706)
        for s in (-.2, 0, .2): ror([(x + s, .07, 1.525), (x + s, .13, 1.505), (x + s, .165, 1.508), (x + s, .172, 1.54)], .0065, ST, 6, .02, 3)
        if k in tomma: hjalm(x + .06, .24, 1.708, "gul", 12); stovel(x - .13, .14, .132, rz=5); stovel(x + .02, .17, .132, rz=-14); handduk(x + .2, .165, 1.53, .30, .52, "t_handduk"); continue
        larmjacka(x + dx - (.07, -.07, .08, -.06)[k % 4], .165, 1.525, g, vr); hjalm(x + (.03, -.09, .06, .0, .10, -.05, 0, .07)[k % 8], .24, 1.708, ("gul", "gul", "ljusgra", "gul", "rod", "gul", "gul", "ljusgra")[k % 8], (12, -28, 5, 34, -8, 20, 0, -17)[k % 8], True, k % 4 == 2)
        sx = (.13, -.12, .14, -.13)[k % 4]; stovel(x + sx - .085, .22, .132, rz=(3, 9, 0, 6)[k % 4]), stovel(x + sx + .085, .22 + (.0, .02, -.02, .01)[k % 4], .132, rz=(-3, -2, -11, -5)[k % 4]); larmbyxor(x + sx, .21, .132, k)
        if k % 8 in (1, 4): [handske(x + .24, .20 + .035 * j, 1.655 + .032 * j, 80 + 14 * j) for j in (0, 1)]
        if k % 8 in (3, 5): loft([(x - .25, .2, 1.655, .06, .08), (x - .25, .2, 1.70, .064, .083), (x - .25, .2, 1.745, .052, .07), (x - .25, .2, 1.765, .02, .03)], K_ + "svart", 14)
        if k % 8 == 0: handduk(x - .2, .165, 1.53, .24, .40, "t_filt")
        if k % 8 == 7: svarv([(.030, 0), (.034, .008), (.034, .13), (.022, .165), (.015, .175), (.015, .20)], K_ + "bla", 16, x=x - .26, y=.22, z=1.653)
    kol(-W / 2, W / 2, 0, D, 0, .55, "metal"), kol(-W / 2, W / 2, 0, D, 1.60, 1.90, "metal"), kol(-W / 2, W / 2, 0, .33, .55, 1.60, "metal")


def bank(L=1.5):
    for i in range(3): lada(-L / 2, L / 2, -.17 + i * .118, -.17 + i * .118 + .104, .425, .455, BJ, .006, adr=0)
    for x in (-L / 2 + .18, L / 2 - .18):
        ror([(x, -.15, .0), (x, -.15, .41), (x, .15, .41), (x, .15, .0)], .016, S_, 10, .04); [cyl(x, y, 0, .012, .022, "gummi", 10) for y in (-.15, .15)]
    ror([(-L / 2 + .18, 0, .41), (L / 2 - .18, 0, .41)], .012, S_, 8); kol(-L / 2, L / 2, -.17, .17, 0, .455)


def luftpaket(x, y, z, k=0):
    """Andningsapparat med ryggen mot väggen: gul flaska, bärplatta, remmar, manometer, mask."""
    svarv([(.03, 0), (.07, .012), (.084, .04), (.084, .44), (.072, .49), (.04, .52), (.024, .525)], K_ + "gul", 22, 50, x=x, y=y + .115, z=z + .10)
    band(x, y + .115, z + .30, .0850, .0850, .05, 16); svarv([(.024, 0), (.024, .03), (.034, .035), (.034, .06), (.024, .065)], RF, 14, x=x, y=y + .115, z=z + .045)
    platta([(px + x, py + z + .36) for px, py in runda(.25, .56, .07)], 0, .02, K_ + "svart", .004) if False else lada(x - .12, x + .12, y + .012, y + .032, z + .05, z + .66, K_ + "svart", .008)
    for zz in (.20, .50): lada(x - .095, x + .095, y + .03, y + .205, z + zz, z + zz + .035, K_ + "svart", .006)
    for s in (-1, 1): ror([(x + s * .09, y + .03, z + .64), (x + s * .15, y + .12, z + .58), (x + s * .165, y + .15, z + .38), (x + s * .13, y + .08, z + .12)], .024, "larm", 10, .07, 4, ovalt=.35)
    ror([(x - .02, y + .13, z + .07), (x - .16, y + .17, z + .10), (x - .20, y + .15, z + .40), (x - .17, y + .13, z + .60)], .008, K_ + "svart", 8, .06); klump(x - .17, y + .13, z + .60, .028, .028, .028, K_ + "svart")
    with at(x + .19, y + .10, z + .20 + .04 * (k % 2)): loft([(0, 0, -.09, .05, .04), (0, .012, -.05, .075, .055), (0, .012, .03, .08, .055), (0, 0, .075, .06, .04)], K_ + "svart", 16); klump(0, .055, .02, .058, .022, .048, K_ + "ljusgra"); cyl_y(0, .055, -.055, .026, .05, K_ + "svart")


def cyl_y(x, y, z, r, L, mat):
    with at(x, y, z, rx=-90): cyl(0, 0, 0, L, r, mat, 14)


def luftstall():
    """Väggställ med fyra andningsapparater och reservflaskor under."""
    W = 2.1
    for z in (.78, 1.42): lada(-W / 2, W / 2, 0, .035, z, z + .06, ST, .003, adr=0)
    for i in range(4): x = -W / 2 + .30 + i * .5; lada(x - .13, x + .13, .0, .26, .70, .715, ST, .003); luftpaket(x, .035, .70, i) if i != 2 else hjalm(x, .15, .755, "gul", 20)
    lada(-W / 2, W / 2, .0, .30, .10, .13, R_, .004), [lada(s * (W / 2 - .02) - .015, s * (W / 2 - .02) + .015, 0, .30, 0, .48, R_, .003, adr=2) for s in (-1, 1)]; lada(-W / 2, W / 2, .27, .306, .28, .34, R_, .003, adr=0)
    for i in range(9): svarv([(.03, 0), (.075, .012), (.084, .035), (.084, .40), (.07, .44), (.035, .465), (.022, .47), (.022, .50), (.03, .505), (.03, .53)], K_ + ("gul" if i not in (4, 5) else "ljusgra"), 18, 50, x=-W / 2 + .13 + i * .23, y=.15, z=.131)
    kol(-W / 2, W / 2, 0, .30, 0, .62, "metal"), kol(-W / 2, W / 2, 0, .25, .62, 1.5, "metal")


def slangstall():
    """Hyllställ med rullad slang på högkant, strålrör, grenrör och märkta fack."""
    W, D, H = 2.4, .50, 2.10
    for x in (-W / 2, 0, W / 2):
        for y in (.02, D - .02): lada(x - .02, x + .02, y - .02, y + .02, 0, H, S_, .003, adr=2)
    for j, z in enumerate((.16, .72, 1.28, 1.84)):
        for y in (.02, D - .02): lada(-W / 2, W / 2, y - .014, y + .014, z - .05, z, S_, .003, adr=0)
        for y in (.10, .19, .31, .40): ror([(-W / 2, y, z - .012), (W / 2, y, z - .012)], .011, ST, 8)
        if j == 3: break
        n, r, bb, m = ((8, .235, .11, "bst"), (10, .215, .085, "bst"), (12, .20, .07, "bst"))[j]
        for i in range(n):
            x = -W / 2 + .12 + (i + .5) * (W - .24) / n
            if (i * 7 + j * 3) % 11 == 5 or abs(x) < bb * .5: continue
            with at(x + .012 * (rnd() - .5), .25 + .05 * (rnd() - .5), z + r * (1 - .10 * (i * 7 % 10) / 10) * .985, ry=(rnd() - .5) * 9, rz=(rnd() - .5) * 9): slangrulle(r * (1 - .10 * (i * 7 % 10) / 10), bb, ("s_vit", "s_rod", "s_vit", "s_gul", "s_vit")[(i * 2 + j) % 5 if j else 0 if i < 5 else 1])
        for x, t_ in ((-W / 4, ("h76", "h63", "h42")[j]), (W / 4, ("h76", "h63", "h42")[j])): bild(t_, x, D - .003, z - .025, .15, .044)
    for i in range(5): x = -1.0 + i * .24; ror([(x, .09, 1.86), (x, .25, 1.865)], .032, RF, 12), ror([(x, .25, 1.865), (x, .40, 1.865)], .026, K_ + ("rod" if i % 2 else "svart"), 12, r1=.017), ror([(x, .22, 1.87), (x, .22, 1.98), (x, .28, 2.0)], .012, K_ + "svart", 8, .03)
    with at(.55, .25, 1.93): cyl_x(-.12, 0, 0, .05, .24, K_ + "rod"); [koppling((s * .06, .02, 0), (s * .10, .17, 0)) for s in (-1, 0, 1)]; koppling((0, 0, 0), (0, -.15, 0), .05)
    lada(.85, 1.12, .1, .4, 1.845, 2.02, K_ + "gul", .012); lada(.86, 1.11, .09, .41, 2.02, 2.045, K_ + "svart", .008)
    kol(-W / 2 - .02, W / 2 + .02, 0, D, 0, H, "metal")


def slangrulle(r, b, tyg, svans=None):
    """Dubbelrullad vävslang med axeln längs x. Varven ligger lite ojämnt, slutet hänger löst med kopplingen."""
    n = form.nn(40, 10); a0, b0, a1, b1 = form.R[tyg.replace("s_", "h_")]; w = 5 if form.LOD == 0 else 1; f = rnd() * 6; ov = lambda t, q: 1 + (.022 * sin(t * 2 + f) + .012 * sin(t * 3 + 2 * f)) * q / r
    dx = [(rnd() - .5) * .010 if form.LOD == 0 else 0 for _ in range(w + 1)]
    for i in range(n):
        t0, t1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; u = lambda k: a0 + (a1 - a0) * (((i % 10) + k) / 10 * .96 + .02); K0, K1 = ov(t0, r), ov(t1, r); xb = b / 2 + dx[-1]; xa = -b / 2 + dx[-1]
        P = [(xa, r * K0 * cos(t0), r * K0 * sin(t0)), (xb, r * K0 * cos(t0), r * K0 * sin(t0)), (xb, r * K1 * cos(t1), r * K1 * sin(t1)), (xa, r * K1 * cos(t1), r * K1 * sin(t1))]; ruta(P, [(u(0), b0), (u(0), b1), (u(1), b1), (u(1), b0)], "grafik", (0, cos((t0 + t1) / 2), sin((t0 + t1) / 2)))
        for s in (-1, 1):
            for k in range(w):
                ra, rb = .03 + (r - .03) * k / w, .03 + (r - .03) * (k + 1) / w; e = .007 if form.LOD == 0 else 0; X_ = s * b / 2 + dx[-1]; xa_, xb_ = X_ - s * e * (k % 2), X_ - s * e * ((k + 1) % 2) * (k + 1 < w)
                P = [(xa_, ra * ov(t0, ra) * cos(t0), ra * ov(t0, ra) * sin(t0)), (xb_, rb * ov(t0, rb) * cos(t0), rb * ov(t0, rb) * sin(t0)), (xb_, rb * ov(t1, rb) * cos(t1), rb * ov(t1, rb) * sin(t1)), (xa_, ra * ov(t1, ra) * cos(t1), ra * ov(t1, ra) * sin(t1))]; m = b0 + (b1 - b0) * .02; h = (b1 - b0) * .05
                ruta(P, [(u(0), m), (u(0), m + h), (u(1), m + h), (u(1), m)], "grafik", Vector((s, 0, 0)) + Vector((0, cos((t0 + t1) / 2), sin((t0 + t1) / 2))) * (s * (xa_ - xb_) / max(1e-4, rb - ra)))
    if form.LOD < 2:
        v = svans if svans is not None else .9 + rnd() * .5; t_ = [(dx[-1] * .5, (r + e) * ov(v + g, r) * cos(v + g), (r + e) * ov(v + g, r) * sin(v + g)) for g, e in ((-.45, .001), (-.25, .003), (-.08, .006), (.0, .012))]; ror(t_, min(.030, b * .40), "farg:" + ("creme" if tyg.endswith("vit") else tyg.split("_")[-1]), 10, .02, 3, ovalt=.30, r1=.026); p = Vector((dx[-1] * .5, r * 1.02 * cos(v), r * 1.02 * sin(v))); q = Vector((0, sin(v), -cos(v))); koppling(p, p + q * .085 + Vector((0, .012, 0)), .031), cyl_x(-b / 2 + .01, 0, 0, .030, b - .02, RF)


def slangtork(n=8):
    """Slangar på tork i tornet: hängda dubbla över en bom under tornets tak, vävmanteln platt, kopplingarna nere. Bomfäste i väggen och handvinsch. x längs bommen, väggen i y = -.30."""
    ze = 8.55
    for i in range(n):
        x = -.84 + i * .24 + .03 * sin(i * 2.7); z0 = .62 + (.0, .52, .18, .74, .30, .95, .10, .46)[i % 8]; tyg = ("h_vit", "h_vit", "h_rod", "h_vit", "h_gul", "h_vit", "h_rod", "h_vit")[i % 8]; a, b, c, d = form.R[tyg]; fi = i * 1.9
        for s in (-1, 1):
            zz = z0 + (.16 + .05 * (i % 3) if s > 0 else 0); L = ze - zz; w = (.033, .040, .033, .052)[i % 4]; m = 22 if form.LOD == 0 else 8 if form.LOD == 1 else 2

            def mitt(k): z = zz + L * k / m; t = 1 - k / m; vr = .55 * sin(z * .9 + fi) * t + (.25 if s > 0 else -.15) * t; return Vector((x + .022 * sin(z * .7 + fi) * t, s * (.045 + .02 * t) + .012 * sin(z * 1.1 + fi) * t, z)), Vector((cos(vr), sin(vr), 0))
            for sg in (1, -1):
                G_ = []
                for k in range(m + 1): p, u = mitt(k); q = Vector((-u.y, u.x, 0)) * .0035 * sg; G_.append([p - u * w, p + q * 1.6, p + u * w])
                for k in range(0, m, 1):
                    k0 = (k % 2) / 2 if form.LOD == 0 else 0; remsa(G_[k:k + 2], "grafik", lambda u, v, k0=k0: (a + (c - a) * (k0 + u * (.5 if form.LOD == 0 else 1)) * .98 + (c - a) * .01, b + (d - b) * v), sg < 0)
            p, _ = mitt(0); koppling(p + Vector((0, 0, .03)), p - Vector((0, 0, .085)), .036), ror([p + Vector((0, 0, .075)), p + Vector((0, 0, .03))], .034, K_ + "svart", 12)
        ror([(x, -.05, ze), (x, -.03, ze + .06), (x, .03, ze + .06), (x, .05, ze)], .02, K_ + "ljusgra", 8, .02)
    ror([(-1.0, 0, ze + .05), (1.0, 0, ze + .05)], .028, ST, 10); [ror([(q, 0, ze + .05), (q, 0, ze + .45)], .006, S_, 6) for q in (-.9, .9)]
    # vinsch och vajer på väggen, droppränna i golvet
    with at(-1.06, -.27, 1.15): lada(-.09, .09, 0, .02, -.14, .14, S_, .003); cyl_yv(0, .02, 0, .055, .11, ST); cyl_yv(0, .035, 0, .078, .012, S_), cyl_yv(0, .12, 0, .078, .012, S_); ror([(0, .13, 0), (0, .17, 0), (.14, .17, -.10), (.14, .25, -.10)], .009, ST, 8, .02); ror([(-.05, .08, 0), (-.05, .08, 7.6)], .003, ST, 5)
    lada(-1.0, 1.0, -.16, .16, .001, .010, ST, .002, adr=0); [lada(-.95 + k * .1, -.90 + k * .1, -.12, .12, .010, .0125, S_, 0) for k in range(20 if form.LOD == 0 else 0)]


def verktygstavla():
    """Perforerad tavla med yxor, bräckjärn, bultsax, spadar och lina."""
    W, H = 1.9, 1.15; lada(-W / 2, W / 2, 0, .022, 0, H, "malat_gra", .003); [lada(-W / 2, W / 2, .0, .034, z, z + .03, S_, .002, adr=0) for z in (-.01, H - .02)]
    for x in (-.78, -.58):                                                                   # yxor
        ror([(x, .05, .22), (x + .01, .05, .92)], .016, BJ, 10, ovalt=.7); platta([(-.05, -.02), (.02, -.035), (.02, .035), (-.05, .02)], 0, .0, BJ, 0) if False else None
        with at(x + .01, .05, .92, rx=90): platta([(.03, -.03), (.03, .03), (-.03, .034), (-.135, .085), (-.145, .0), (-.135, -.07), (-.03, -.034)], -.013, .013, K_ + "rod", .004)
        [ror([(x - .03, .02, z), (x - .03, .07, z), (x + .03, .07, z), (x + .03, .02, z)], .004, ST, 6, .01) for z in (.40, .80)]
    ror([(-.36, .05, .12), (-.36, .05, .98), (-.33, .05, 1.04), (-.29, .06, 1.02)], .013, K_ + "gul", 8, .03); ror([(-.24, .05, .20), (-.24, .05, .85), (-.21, .05, .91)], .013, K_ + "svart", 8, .03)
    for s in (-1, 1): ror([(.02 + s * .02, .05, .62), (.02 + s * .06, .05, .42), (.02 + s * .05, .05, .14)], .014, K_ + "rod", 8, .06)
    with at(.02, .05, .62, rx=90): platta([(-.05, 0), (.05, 0), (.045, .12), (.015, .20), (0, .13), (-.015, .20), (-.045, .12)], -.012, .012, S_, .003)
    for i in range(5): svarv([(.115 + i * .008, -.012), (.127 + i * .008, 0), (.115 + i * .008, .012), (.103 + i * .008, 0), (.115 + i * .008, -.012)], K_ + "orange", 20, 80, x=.36, y=0, tat=False) if False else None
    for i in range(6):
        with at(.36 + .006 * i, .035 + i * .009, .60 - .006 * i, rx=90, rz=i * 7): svarv([(.128, -.006), (.135, 0), (.128, .006), (.121, 0), (.128, -.006)], K_ + "orange", 22, 80, tat=False)
    for x, f in ((.58, "rod"), (.81, "gul")): ror([(x, .05, .30), (x, .05, 1.0)], .014, BJ, 8); platta_spade(x, .05, .06, f)
    kol(-W / 2, W / 2, 0, .10, 0, H, "metal")


def platta_spade(x, y, z, f):
    with at(x, y, z, rx=90): platta([(-.10, .27), (-.105, .06), (-.06, -.01), (0, -.035), (.06, -.01), (.105, .06), (.10, .27), (.02, .30), (-.02, .30)], -.004, .004, K_ + f, .001)


def stege(L=4.6):
    """Utskjutsstege på väggkonsoler, liggande."""
    for j, z in enumerate((0, .10)):
        y = .10 + j * .07; l = L / 2 - j * .25
        for zz in (z, z + .34): lada(-l, l, y - .015, y + .015, zz - .032, zz + .032, RF, .004, adr=0)
        n = int(2 * l / .28)
        for i in range(n): x = -l + .14 + i * .28; ror([(x, y, z), (x, y, z + .34)], .014, RF, 8)
    for x in (-L / 2 + .8, 0, L / 2 - .8): lada(x - .025, x + .025, 0, .02, -.12, .52, R_, .003, adr=2); ror([(x, .01, -.06), (x, .27, -.06), (x, .27, .03)], .014, R_, 8, .03)
    for x in (-L / 2 + .15, L / 2 - .15): lada(x - .10, x + .10, .078, .122, -.035, .035, K_ + "rod", .003)
    kol(-L / 2, L / 2, 0, .25, -.05, .50, "metal")


def tvattho():
    """Rostfri stövel- och slangtvätt med slangmunstycke och borstar."""
    W, D, H = 1.15, .56, .50
    for q in ((-W / 2, W / 2, 0, .03, .22, 1.15), (-W / 2, W / 2, D - .03, D, .22, H), (-W / 2, -W / 2 + .03, .03, D - .03, .22, H), (W / 2 - .03, W / 2, .03, D - .03, .22, H)): lada(*q, RF, .006)
    lada(-W / 2, W / 2, 0, D, .19, .225, RF, .004); lada(-W / 2 + .03, W / 2 - .03, .03, D - .03, .30, .31, ST, 0); [cyl(x, y, 0, .20, .02, RF, 10) for x in (-W / 2 + .05, W / 2 - .05) for y in (.05, D - .05)]
    ror([(-.2, .03, .95), (-.2, .13, .95), (-.2, .20, .90)], .013, RF, 10, .03); [cyl_y(x, .03, .95, .022, .04, K_ + c) for x, c in ((-.29, "rod"), (-.11, "bla"))]
    ror([(.12, .04, .95), (.12, .10, .70), (.18, .14, .42), (.30, .16, .55), (.33, .08, .90)], .011, K_ + "gron", 10, .12, 6); lada(.30, .36, .03, .11, .88, .98, K_ + "svart", .006)
    with at(.02, .30, .345, rz=25): lada(-.12, .12, -.03, .03, 0, .025, BJ, .006), [lada(-.115 + i * .024, -.100 + i * .024, -.026, .026, -.03, .0, K_ + "creme", 0) for i in range(10)]
    kol(-W / 2, W / 2, 0, D, 0, H, "metal")


def laddhylla():
    """Laddhylla för radio och lampor, med namnlappar."""
    W = 1.0
    for z in (0, .36): lada(-W / 2 + .004, W / 2 - .004, .0, .197, z, z + .022, "malat_gra", .003, adr=0), lada(-W / 2, W / 2, .194, .206, z - .012, z + .034, S_, .002, adr=0)
    for x in (-W / 2, W / 2): lada(x - .011, x + .011, 0, .20, -.05, .62, "malat_gra", .003, adr=2)
    lada(-W / 2 - .004, W / 2 + .004, .009, .017, -.045, .615, "malat_gra", 0, adr=0)
    for i in range(6):
        x = -.41 + i * .165; lada(x - .035, x + .035, .05, .14, .022, .075, K_ + "svart", .006); lada(x + .02, x + .026, .137, .1445, .04, .046, K_ + "gron", 0)
        if i != 3: lada(x - .028, x + .028, .07, .108, .06, .20, K_ + "svart", .008), ror([(x - .016, .088, .20), (x - .016, .088, .31)], .005, K_ + "svart", 8), cyl(x + .012, .088, .20, .222, .008, K_ + "ljusgra", 10), lada(x - .018, x + .018, .105, .1115, .145, .175, K_ + "gron", 0)
    for i in range(4):
        x = -.36 + i * .24; svarv([(.045, 0), (.045, .012), (.024, .02), (.024, .10), (.040, .125), (.045, .16), (.041, .163), (.0, .150)], K_ + ("gul" if i % 2 else "rod"), 16, x=x, y=.10, z=.382)
    kol(-W / 2, W / 2, 0, .2, -.05, .62, "wood")


# ---------------------------------------------------------------- dagrum och ledningsrum
def skapluckor(x0, x1, n, y, z0, z1, f="malat_ljus"):
    w = (x1 - x0) / n
    for i in range(n): a, b = x0 + i * w + .003, x0 + (i + 1) * w - .003; lada(a, b, y, y + .019, z0, z1, f, .003, adr=2); s = 1 if i % 2 == 0 else -1; xx = (b - .04) if s > 0 else (a + .04); ror([(xx, y + .018, (z0 + z1) / 2 - .06), (xx, y + .045, (z0 + z1) / 2 - .06), (xx, y + .045, (z0 + z1) / 2 + .06), (xx, y + .018, (z0 + z1) / 2 + .06)], .005, RF, 8, .012)


def kok(front=K_ + "creme", saker=None):
    """Pentry 2,4 m: underskåp, bänkskiva med ho, kakel, överskåp, kaffebryggare, koppar, vattenkokare, diskställ, handduk. front = luckornas material, saker = egen funktion för allt löst."""
    W, D = 2.4, .60
    lada(-W / 2, W / 2, 0, D - .05, 0, .10, K_ + "morkgra", 0); lada(-W / 2, W / 2, 0, D - .022, .10, .706, "malat_ljus", .002); lada(-W / 2 + .001, -.056, .001, D - .023, .706, .859, "malat_ljus", 0); lada(.556, W / 2 - .001, .001, D - .023, .706, .859, "malat_ljus", 0); skapluckor(-W / 2 + .6, W / 2, 3, D - .02, .11, .70, front); skapluckor(-W / 2, -W / 2 + .6, 1, D - .02, .11, .855, front)
    for i in range(3): a = -W / 2 + .6 + i * .6; lada(a + .003, a + .597, D - .02, D - .001, .708, .855, front, .003, adr=0); ror([(a + .24, D - .002, .78), (a + .24, D + .025, .78), (a + .36, D + .025, .78), (a + .36, D - .002, .78)], .005, RF, 8, .012)
    for q in ((-W / 2 - .005, -.05, .0, D + .015), (.55, W / 2 + .005, .0, D + .015), (-.05, .55, .0, .10), (-.05, .55, D - .08, D + .015)): lada(*q, .86, .895, BJ, .004, adr=0)
    for q in ((-.05, .55, .10, .115, .72, .897), (-.05, .55, D - .095, D - .08, .72, .897), (-.05, -.035, .115, D - .095, .72, .897), (.535, .55, .115, D - .095, .72, .897)): lada(*q, RF, .002)
    lada(-.045, .545, .105, D - .085, .713, .7265, RF, 0); ror([(.25, .06, .89), (.25, .06, 1.15), (.25, .22, 1.17), (.25, .24, 1.10)], .012, RF, 10, .05); lada(.225, .275, .035, .085, .895, .94, RF, .006)
    ruta([(-W / 2, .004, .895), (W / 2, .004, .895), (W / 2, .004, 1.42), (-W / 2, .004, 1.42)], [(x, z) for x, z in ((0, 0), (W, 0), (W, .525), (0, .525))], "kakel", (0, 1, 0))
    lada(-W / 2, W / 2 - .6, 0, .32, 1.42, 2.08, front, .002); skapluckor(-W / 2, W / 2 - .6, 4, .321, 1.425, 2.075, front); lada(W / 2 - .6, W / 2, 0, .24, 1.42, 1.442, BJ, .003, adr=0), lada(W / 2 - .6, W / 2, 0, .24, 1.75, 1.772, BJ, .003, adr=0)
    kol(-W / 2, W / 2, 0, D, 0, .895, "wood"), kol(-W / 2, W / 2, 0, .32, 1.42, 2.08, "wood")
    (saker or koksaker)()


def koksaker():
    W, D = 2.4, .60
    x = -.95                                                                                    # kaffebryggare
    lada(x - .10, x + .10, .12, .36, .895, .925, K_ + "svart", .008), lada(x - .10, x + .10, .12, .20, .92, 1.22, K_ + "svart", .010), lada(x - .10, x + .10, .12, .34, 1.13, 1.23, K_ + "svart", .012); svarv([(.05, 0), (.066, .02), (.068, .08), (.05, .13), (.052, .14)], "glas", 18, x=x, y=.27, z=.926); svarv([(.0, .004), (.062, .004), (.064, .06), (0, .061)], K_ + "brun", 16, x=x, y=.27, z=.926); ror([(x + .055, .30, .95), (x + .11, .33, .97), (x + .11, .33, 1.03), (x + .055, .30, 1.05)], .008, K_ + "svart", 8, .02)
    for i, (xx, yy, f) in enumerate(((-.62, .25, "rod"), (-.52, .32, "creme"), (-.44, .22, "bla"), (.72, .28, "creme"))): mugg(xx, yy, .895, f, i * 70)
    lada(.60, .98, .12, .40, .895, .905, RF, .003), [ror([(.62 + i * .05, .13, .905), (.62 + i * .05, .13, .99), (.62 + i * .05, .39, .99), (.62 + i * .05, .39, .905)], .003, RF, 6, .01) for i in range(8)]
    for i in range(4): 
        with at(.76 + i * .05, .26, 1.0, ry=82): svarv([(.0, 0), (.06, .003), (.105, .014), (.103, .017), (.0, .006)], K_ + "creme", 20, 50, tat=False)
    svarv([(.05, 0), (.075, .01), (.078, .10), (.05, .17), (.015, .185)], RF, 18, x=1.07, y=.25, z=.895); ror([(1.07, .18, .93), (1.07, .10, .97), (1.07, .10, 1.05), (1.07, .19, 1.06)], .010, K_ + "svart", 8, .03)
    for i in range(6): mugg(W / 2 - .52 + i * .09, .12 + .02 * (i % 2), 1.442, ("creme", "bla", "creme", "rod", "gul", "creme")[i], 60 * i)
    for i, (f, h) in enumerate((("rod", .16), ("creme", .13), ("gron", .15), ("gul", .12))): svarv([(.04, 0), (.045, .004), (.045, h), (.038, h + .012)], K_ + f, 16, x=W / 2 - .50 + i * .12, y=.12, z=1.772)
    ror([(-W / 2 + .30, D, .815), (-W / 2 + .30, D + .028, .81), (-W / 2 + .30, D + .032, .825)], .004, RF, 6, .006); handduk(-W / 2 + .30, D + .008, .822, .26, .40)


def mugg(x, y, z, f, rz=0, typ=None, kaffe=False):
    """Kaffemugg i tre former, ljus glasyr inuti, oglaserad fot."""
    typ = typ if typ is not None else int(rnd() * 3); r, h, p = ((.038, .092, [(.030, 0), (.036, .005), (.038, .020), (.038, .088)]), (.041, .080, [(.024, 0), (.030, .004), (.038, .024), (.041, .050), (.040, .076)]), (.036, .100, [(.033, 0), (.0345, .004), (.033, .05), (.036, .096)]))[typ]
    with at(x, y, z, rz=rz):
        svarv(p + [(r - .001, h)], K_ + f, 20, 60, tat=False); svarv([(r - .001, h), (r - .003, h + .0012), (r - .0055, h - .002), (r - .007, .02), (0, .012)], K_ + ("creme" if f != "creme" else "ljusgra"), 20, 60, tat=False); cyl(0, 0, .0005, .003, p[0][0] - .002, K_ + "ljusgra", 14)
        ror([(r - .003, 0, h * .24), (r + .020, 0, h * .27), (r + .026, 0, h * .52), (r + .018, 0, h * .80), (r - .003, 0, h * .84)], .0052, K_ + f, 8, .018, 4, ovalt=.75)
        if kaffe: svarv([(0, h * .62), (r - .0062, h * .62)], K_ + "brun", 18, tat=False)


def kylskap():
    lada(-.30, .30, .02, .58, .03, 1.75, K_ + "creme", .012, k="metal"); lada(-.297, .297, .582, .632, .06, 1.10, K_ + "creme", .014), lada(-.297, .297, .582, .632, 1.11, 1.745, K_ + "creme", .014)
    for z0, z1 in ((.75, 1.05), (1.16, 1.42)): ror([(-.25, .632, z0), (-.25, .668, z0), (-.25, .668, z1), (-.25, .632, z1)], .009, RF, 8, .02)
    tavla("kalender", .07, .6325, 1.42, .20, .28, .001); tavla("p_schema", .10, .6325, .86, .17, .24, .001); klump(.0, .64, 1.55, .013, .008, .013, K_ + "rod"), klump(.10, .64, .985, .013, .008, .013, K_ + "bla")


def soffa(W=1.95, tyg="t_soffa", mat="grafik"):
    """Tresitssoffa med lösa dynor, kuddar och en filt över armstödet."""
    a, b, c, d = form.R[tyg]; uv = lambda p: (a + ((p[0] * .9 + p[2] * .37 + 4) % 1) * (c - a), b + ((p[1] * .9 + p[2] * .8 + 4) % 1) * (d - b))
    uv.mat = mat

    def dyna(x0, x1, y0, y1, z0, z1, r=.05, bukt=.018, uv=uv):
        nx, ny = form.nn(8, 2), form.nn(6, 2); m = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); e = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=(5, 3, 1)[form.LOD], use_grid_fill=True)
        for v in bm.verts:
            p = [v.co[i] * e[i] for i in range(3)]; q = [max(-e[i] + r, min(e[i] - r, p[i])) for i in range(3)]; w = Vector([p[i] - q[i] for i in range(3)]); w = w.normalized() * r if w.length > 1e-6 else w; k = 1 - max(abs(v.co[0]), abs(v.co[1]), abs(v.co[2])) ** 2 * 0; s = (1 - v.co[0] ** 2) * (1 - v.co[1] ** 2); t_ = (1 - v.co[0] ** 2) * (1 - v.co[2] ** 2)
            v.co = Vector((m[0] + q[0] + w[0], m[1] + q[1] + w[1] + (bukt * t_ * (1 if v.co[1] > 0 else -1) if abs(v.co[1]) > .99 else 0), m[2] + q[2] + w[2] + (bukt * s * (1 if v.co[2] > 0 else -1) if abs(v.co[2]) > .99 else 0)))
        obj_uv(bm, uv)
    dyna(-W / 2, W / 2, .02, .80, .12, .30, .03, 0)
    for s in (-1, 1): dyna(*sorted((s * W / 2, s * (W / 2 - .19))), .02, .82, .13, .60, .06, .006)
    dyna(-W / 2 + .18, W / 2 - .18, .02, .20, .28, .82, .06, .0); w = (W - .38) / 3
    for i in range(3): x = -W / 2 + .19 + i * w; dyna(x + .003, x + w - .003, .20, .82, .30, .455, .05, .022); dyna(x + .006, x + w - .006, .185, .36, .45, .80, .06, .03)
    for x in (-W / 2 + .1, W / 2 - .1): [cyl(x, y, 0, .125, .022, BJ, 12) for y in (.10, .72)]
    for x, ty, rz in ((-W / 2 + .36, "t_rand", 24), (W / 2 - .44, "t_blad", -17)):
        e = form.R[ty]; u2 = lambda p, e=e: (e[0] + (.5 + p[0] * 1.9) * (e[2] - e[0]), e[1] + (.5 + p[2] * 1.9) * (e[3] - e[1]))
        with at(x, .43, .665, rz=rz, rx=-16): dyna(-.21, .21, -.055, .055, -.20, .20, .05, .035, u2)
    e = form.R["t_filt"]; x = W / 2 - .095; duk(lambda u, v: (x + (u - .5) * .27 * (1 if .15 < u < .85 else 1.0), .30 + .36 * v, .617 + (0 if .12 < u < .88 else -.24 * (abs(u - .5) - .38) / .12) + .004 * sin(v * 14 + u * 9)), "grafik", 12, 8, .010, uv=lambda p: (e[0] + ((p[1] * 1.6 + 4) % 1) * (e[2] - e[0]), e[1] + ((p[0] * 1.6 + p[2] * 1.6 + 4) % 1) * (e[3] - e[1])))
    kol(-W / 2, W / 2, .02, .82, 0, .46, "wood"), kol(-W / 2, W / 2, .02, .30, .46, .82, "wood"), [kol(*sorted((s * W / 2, s * (W / 2 - .19))), .02, .82, .46, .60, "wood") for s in (-1, 1)]


def obj_uv(bm, uv):
    """Kropp i atlasens tyg: uv per yta (hela rutan runt), så att inget hamnar utanför rutan."""
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); X = T[-1]; N3 = X.to_3x3().normalized()
    for f in bm.faces:
        P = [l.vert.co.copy() for l in f.loops]; m = sum(P, Vector()) / len(P); u0, v0 = uv(m); U = []
        for p in P: u, v = uv(p); U.append((u, v))
        for j, (lo, hi) in enumerate(((min(u[0] for u in U), max(u[0] for u in U)), (min(u[1] for u in U), max(u[1] for u in U)))):
            if hi - lo > .05: U = [tuple((u0, v0)[i] if i == j else u[i] for i in (0, 1)) for u in U]                         # varvet slog över kanten
        N = []
        for l in f.loops: s = sum((h.normal * h.calc_area() for h in l.vert.link_faces if h.normal.dot(f.normal) > .3), Vector()); N.append(E(N3 @ (s.normalized() if s.length > 1e-9 else f.normal)))
        form.MOD.fardiga.append(([E(X @ p) for p in P], U, E(N3 @ f.normal), getattr(uv, "mat", "grafik"), (form.LOD,), N))
    bm.free()


def soffbord(saker=None):
    lada(-.55, .55, -.29, .29, .43, .46, BJ, .008, adr=0), lada(-.48, .48, -.22, .22, .17, .188, BJ, .004, adr=0)
    for x in (-.49, .49):
        for y in (-.23, .23): lada(x - .022, x + .022, y - .022, y + .022, 0, .43, BJ, .005, adr=2)
    kol(-.55, .55, -.29, .29, 0, .46, "wood")
    if saker: return saker()
    mugg(-.25, .08, .46, "bla", 30, 1, True), mugg(.33, -.12, .46, "creme", 200)
    for i, (n, rz) in enumerate((("p_oppet", 8), ("p_varnare", -6))):
        with at(.05 + i * .04, -.04, .4615 + i * .003, rz=rz, rx=90): bild(n, 0, 0, 0, .19, .27)
    for i in range(4):
        with at(-.12, .0, .1885 + i * .012, rz=i * 5 - 6): lada(-.13, .13, -.10, .10, 0, .011, K_ + ("rod", "bla", "creme", "gron")[i], .001)
    fruktfat(.02, .15, .46)


def matbord():
    lada(-.65, .65, -.40, .40, .715, .745, BJ, .010, adr=0)
    for x in (-.58, .58):
        for y in (-.33, .33): ror([(x, y, .712), (x * 1.03, y * 1.03, .0)], .021, S_, 12)
    lada(-.55, .55, -.32, .32, .68, .712, S_, .003)
    mugg(-.40, -.15, .745, "gul", 10, 1, True), mugg(.35, .2, .745, "creme", 130, 0), mugg(.44, .12, .745, "bla", 220, 2, True); termos(.02, .05, .745)
    with at(-.12, -.2, .7465, rz=12, rx=90): bild("p_larm", 0, 0, 0, .21, .297)
    with at(.30, -.14, .7455, rz=-20): lada(-.15, .15, -.21, .21, 0, .004, K_ + "ljusgra", 0), lada(-.13, .13, -.19, -.06, .002, .0085, K_ + "bla", 0)
    kol(-.65, .65, -.40, .40, .68, .745, "wood"), kol(-.60, .60, -.35, .35, 0, .68, "wood")


def stol(f="bla"):
    for s in (-1, 1): ror([(s * .19, .20, 0), (s * .185, .185, .44), (s * .185, -.17, .43), (s * .20, -.22, 0)], .011, RF, 10, .05); ror([(s * .185, -.16, .43), (s * .18, -.215, .82)], .011, RF, 10)
    duk(lambda u, v: ((u - .5) * .42, .215 - v * .41, .447 + .010 * (2 * u - 1) ** 2 - .008 * sin(v * 3.1) - (.012 * max(0, .15 - v) / .15)), K_ + f, 8, 8, .014); duk(lambda u, v: ((u - .5) * .40, -.200 + .035 * (2 * u - 1) ** 2 - .035 * v, .56 + .27 * v), K_ + f, 8, 5, .012)
    kol(-.2, .2, -.22, .21, 0, .46), kol(-.2, .2, -.25, -.18, .46, .84)


def tvbank():
    lada(-.65, .65, 0, .42, .12, .52, BJ, .005, adr=0); [lada(x - .02, x + .02, y - .02, y + .02, 0, .12, S_, .002) for x in (-.58, .58) for y in (.05, .37)]
    lada(-.63, -.02, .421, .438, .135, .505, "malat_ljus", .003), lada(.02, .63, .421, .438, .135, .505, "malat_ljus", .003); [klump(x, .445, .34, .012, .012, .012, RF) for x in (-.06, .06)]
    lada(-.41, .41, .06, .40, .54, 1.10, K_ + "svart", .022), lada(-.36, .36, .10, .404, .60, 1.05, K_ + "morkgra", .015); lada(-.33, .33, .402, .409, .63, 1.02, "glas", 0) if False else None
    duk(lambda u, v: (-.33 + .66 * u, .405 + .012 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), .635 + .385 * v), K_ + "svart", 10, 8, .0)
    lada(.36, .40, .398, .403, .62, .90, K_ + "morkgra", .002); lada(-.38, -.02, .10, .36, 1.10, 1.16, K_ + "svart", .005)
    for i in range(7): lada(-.60 + i * .024, -.580 + i * .024, .15, .29, .52, .71, K_ + FYRA[i % 6], .001) if i < 6 else None
    kol(-.65, .65, 0, .44, 0, .52, "wood"), kol(-.41, .41, .06, .41, .52, 1.10, "wood")


FYRA = ("rod", "gul", "bla", "gron", "orange", "turkos")


def radiobord():
    """Ledningsplats: skrivbord med larmradio, telefon, bordsmikrofon, pärmar, lampa, papper."""
    W, D = 2.0, .75; lada(-W / 2, W / 2, 0, D, .70, .73, BJ, .006, adr=0)
    for x in (-W / 2 + .03, W / 2 - .03): lada(x - .015, x + .015, .06, D - .05, 0, .70, "malat_gra", .004)
    lada(W / 2 - .48, W / 2 - .05, .10, D - .04, .10, .69, "malat_gra", .003), [lada(W / 2 - .475, W / 2 - .055, D - .04, D - .022, .11 + i * .195, .295 + i * .195, "malat_gra", .003) for i in range(3)], [ror([(W / 2 - .32, D - .022, .22 + i * .195), (W / 2 - .32, D + .004, .22 + i * .195), (W / 2 - .21, D + .004, .22 + i * .195), (W / 2 - .21, D - .022, .22 + i * .195)], .005, RF, 6, .01) for i in range(3)]
    lada(-W / 2, W / 2, .0, .02, .30, .69, "malat_gra", .002)
    with at(-.45, .05, .73): lada(-.36, .36, 0, .32, 0, .30, K_ + "morkgra", .010); [bild("radio", x, .3225, .15, .32, .224) for x in (-.175, .175)]; [cyl_y(-.30 + i * .12, .32, .04 - .012, .010, .012, K_ + "ljusgra") for i in range(0)]
    ror([(.02, .50, .745), (.02, .48, .86), (.02, .52, 1.0)], .007, K_ + "svart", 8, .05); klump(.02, .525, 1.02, .02, .02, .032, K_ + "svart"); lada(-.05, .09, .42, .56, .73, .752, K_ + "svart", .008)
    lada(.18, .36, .28, .50, .73, .775, K_ + "rod", .012); ror([(.20, .33, .80), (.20, .45, .80)], .020, K_ + "rod", 10); [klump(.20, y, .795, .024, .024, .026, K_ + "rod") for y in (.31, .47)]; [lada(.25 + i % 3 * .03, .272 + i % 3 * .03, .34 + i // 3 * .032, .362 + i // 3 * .032, .775, .782, K_ + "creme", .001) for i in range(12)]
    with at(.70, .02, .73): lada(-.24, .24, 0, .25, 0, .004, K_ + "svart", 0); bild("parmar", 0, .2515, .165, .48, .32); lada(-.24, .24, .0, .25, .005, .325, K_ + "morkgra", 0)
    ror([(.98, .12, .73), (.98, .12, 1.10), (.80, .34, 1.22)], .008, S_, 8, .04); svarv([(.02, .06), (.04, .05), (.075, -.03), (.072, -.032), (.03, .03)], K_ + "gron", 18, 60, x=.79, y=.36, z=1.19, tat=False)
    for i, (n, rz, x, y) in enumerate((("p_schema", 6, -.22, .56), ("p_luft", -9, .50, .60))):
        with at(x, y, .7312 + i * .001, rz=rz, rx=90): bild(n, 0, 0, 0, .18, .254)
    mugg(-.80, .55, .73, "rod", 50); kol(-W / 2, W / 2, 0, D, .69, .73, "wood"), kol(-W / 2, W / 2, 0, .30, 0, .69, "wood"), kol(W / 2 - .48, W / 2, .1, D - .02, 0, .69, "wood"), kol(-.82, -.08, .05, .37, .73, 1.03, "metal")


def kontorsstol():
    for i in range(5):
        with at(0, 0, 0, rz=72 * i): ror([(0, 0, .11), (.27, 0, .07)], .017, S_, 8, r1=.012); hjul(.27, 0, .028, .028, .03, K_ + "svart", K_ + "svart", "y")
    cyl(0, 0, .09, .42, .025, RF, 14); klump(0, .0, .47, .235, .23, .055, "larm", 0, 3), klump(0, -.215, .80, .20, .045, .22, "larm", 0, 3); ror([(0, -.02, .42), (0, -.25, .45), (0, -.265, .72)], .017, S_, 8, .06); kol(-.22, .22, -.24, .22, .0, .50, "wood"), kol(-.2, .2, -.26, -.18, .5, 1.0, "wood")


def parmhylla():
    W, D, H = .98, .32, 1.95
    for x in (-W / 2 + .01, W / 2 - .01): lada(x - .01, x + .01, 0, D, 0, H, BJ, .002, adr=2)
    lada(-W / 2 + .02, W / 2 - .02, 0, .008, .05, H, BJ, 0, adr=2)
    for j, z in enumerate((.07, .45, .83, 1.21, 1.59, H - .02)):
        lada(-W / 2 + .02, W / 2 - .02, .008, D - .003, z, z + .02, BJ, .002, adr=0)
        if j in (0, 1, 2): lada(-W / 2 + .025, W / 2 - .475 + (.45 if j == 1 else .0), .03, .28, z + .02, z + .335, K_ + "morkgra", 0); bild("parmar", -.225, .2815, z + .1775, .48, .31); (bild("parmar", .235, .2815, z + .1775, .44, .31) if j == 1 else [lada(.06 + i * .05, .10 + i * .05, .06, .25, z + .02, z + .22 + .03 * (i % 3), K_ + FYRA[(i * 5 + j) % 6], .002) for i in range(7)])
    lada(-.42, -.02, .04, .28, 1.23, 1.40, K_ + "brun", .004), lada(.06, .40, .05, .27, 1.23, 1.33, K_ + "bla", .004); hjalm(-.22, .16, 1.665, "ljusgra", 25); svarv([(.05, 0), (.06, .01), (.012, .05), (.012, .10), (.055, .15), (.06, .20), (.055, .20)], K_ + "gul", 18, 50, x=.15, y=.16, z=1.61, tat=False), svarv([(.04, 0), (.045, .01), (.01, .04), (.01, .08), (.04, .12), (.045, .15), (.04, .15)], K_ + "ljusgra", 18, 50, x=.33, y=.17, z=1.61, tat=False)
    kol(-W / 2, W / 2, 0, D, 0, H, "wood")


def whiteboard():
    lada(-.82, .82, 0, .016, -.52, .52, RF, .003); bild("whiteboard", 0, .0185, 0, 1.58, .983); lada(-.5, .5, .016, .075, -.545, -.53, RF, .002); [ror([(-.3 + i * .13, .045, -.52), (-.2 + i * .13, .045, -.52)], .008, K_ + f, 8) for i, f in enumerate(("bla", "rod", "gron", "svart"))]; lada(.22, .34, .03, .065, -.53, -.50, K_ + "svart", .004)


def karta(): lada(-.68, .68, 0, .018, -.485, .485, BJ, .004); bild("karta", 0, .0205, 0, 1.30, .9244)


def trasmatta(tyg, W=2.0, D=1.32, mat="grafik"):
    """Trasmatta som ligger platt: en svag bula här och där, kanterna mot golvet, korta fransar."""
    a, b, c, d = form.R[tyg]; f = rnd() * 6; n, m = form.nn(20, 6), form.nn(12, 4)
    F_ = lambda u, v: ((u - .5) * W, (v - .5) * D + .012 * sin(u * 5 + f), 0. if u in (0, 1) or v in (0, 1) else .010 + .004 * (sin(u * 11 + f) * sin(v * 6 + f) + 1)); X = [0, .008, *[i / n for i in range(1, n)], .992, 1]; Y = [0, .012, *[j / m for j in range(1, m)], .988, 1]
    remsa([[F_(u, v) for v in Y] for u in X], mat, lambda u, v: (a + (c - a) * X[round(u * (len(X) - 1))], b + (d - b) * Y[round(v * (len(Y) - 1))]))
    if form.LOD == 0: [ror([(s * (W / 2 - .002), y, .006), (s * (W / 2 + .045 + .014 * rnd()), y + (rnd() - .5) * .03, .003)], .0028, K_ + "creme", 4) for s in (-1, 1) for y in (-.5 * D + .02 + i * (D - .04) / 25 + .012 * sin(f + (0 if s < 0 else 5)) for i in range(26))]


def korktavla(blad=("p_schema", "p_larm", "p_luft", "p_slang", "p_oppet", "p_varnare")):
    lada(-.72, .72, 0, .018, -.45, .45, BJ, .004), lada(-.685, .685, .018, .0195, -.415, .415, K_ + "brun", 0)
    for i, n in enumerate(blad):
        x, z, k = -.46 + (i % 3) * .45 + .06 * (rnd() - .5), .20 - (i // 3) * .42 + .03 * (rnd() - .5), (1, .92, 1, .86, 1.03, .95)[i % 6]
        with at(x, .0205, z, ry=(rnd() - .5) * 7):
            bild(n, 0, .001 + i * .0002, 0, .26 * k, .367 * k)
            for s in ((-1, 1) if i % 3 else (-1,)): cyl_y(s * .120 * k, .001, .172 * k, .0045, .007, K_ + FYRA[(i + s) % 6])
            if i % 3 == 0: cyl_y(.121 * k, .001, .173 * k, .0045, .007, K_ + "rod")
    with at(.235, .0236, -.02, ry=-4): lada(-.055, .055, 0, .0006, -.04, .04, K_ + "gul", 0); [lada(-.042, .030 - .012 * j, .0006, .001, .014 - j * .018, .016 - j * .018, K_ + "morkgra", 0) for j in range(3)]


def dorrskylt(n): lada(-.17, .17, 0, .006, -.042, .042, ST, .001); bild(n, 0, .0085, 0, .33, .0762)
def affisch(n): lada(-.215, .215, 0, .012, -.30, .30, S_, .003); bild(n, 0, .0145, 0, .40, .565)


def klocka():
    svarv([(.0, .03), (.148, .03), (.15, .042), (.16, .04), (.165, .02), (.16, 0)], K_ + "svart", 32, 40, tat=False) if False else None
    with at(0, 0, 0, rx=-90): svarv([(.158, 0), (.165, .006), (.165, .034), (.152, .040), (.150, .026), (0, .026)], S_, 32, 30, tat=False); cyl(0, 0, .024, .029, .149, K_ + "creme", 32)
    for i in range(12):
        with at(0, .029, 0, ry=30 * i): lada(-.004 if i % 3 else -.007, .004 if i % 3 else .007, 0, .0025, .112, .138, K_ + "svart", 0)
    for g, r, w, y in ((308, .085, .006, .033), (102, .120, .0045, .036)):
        with at(0, y, 0, ry=g): lada(-w, w, 0, .002, -.02, r, K_ + "svart", 0)
    cyl_y(0, .029, 0, .010, .012, K_ + "svart")


def avgasslang():
    """Avgasutsug: skena i taket med vagn, hängande veckad slang och gummitratt på krok. Origo i taket."""
    lada(-1.6, 1.6, -.06, .06, -.12, -.0, RF, .004, adr=0); lada(.3, .55, -.09, .09, -.24, -.12, S_, .008); slangror([(.42, 0, -.24), (.42, 0, -1.0), (.40, .0, -1.75), (.28, .015, -2.34), (.02, .03, -2.44), (-.14, .03, -2.10)], .066, K_ + "gul", K_ + "svart", .05)
    with at(-.14, .03, -2.10, ry=-24): svarv([(.070, -.03), (.076, .0), (.080, .06), (.112, .17), (.118, .20), (.112, .20), (.074, .06), (.066, .0)], K_ + "svart", 20, tat=False)
    ror([(.42, .0, -.2), (.12, 0, -1.1), (-.05, .02, -2.24)], .003, K_ + "svart", 5); ror([(-.02, .02, -2.27), (-.08, .02, -2.27)], .012, S_, 8)


def pumpvagn():
    """Släpvagn med motorspruta: rundad kåpa med galler och snäpplås, hjul med skärmar, dragstång, sugslangar, strålkastare, slanghållare baktill."""
    W, L = 1.35, 2.05
    for s in (-1, 1):
        lada(s * .46 - .03, s * .46 + .03, -L / 2, L / 2, .40, .48, S_, .006, adr=1); hjul(s * (W / 2 + .02), -.08, .31, .31, .17, "gummi", K_ + "ljusgra", "x"); [cyl_x(s * (W / 2 + .02) + s * .05, -.08 + .07 * cos(k * 2 * pi / 5), .31 + .07 * sin(k * 2 * pi / 5), .010, s * .018, RF) for k in range(5)]
        duk(lambda u, v, s=s: (s * (W / 2 - .09 + .22 * v), -.08 + (.40 - .02 * (2 * v - 1) ** 4) * cos(pi * (1 - u)), .33 + (.38 - .02 * (2 * v - 1) ** 4) * sin(pi * u)), R_, 18, 6, .006); lada(*sorted((s * (W / 2 - .06), s * (W / 2 + .10))), -.485, -.475, .16, .36, "gummi", .002)
    for y in (-L / 2 + .04, 0, L / 2 - .04): lada(-.46, .46, y - .03, y + .03, .405, .475, S_, .004, adr=0)
    for s in (-1, 1): ror([(s * .46, L / 2, .44), (0, L / 2 + .85, .44)], .032, S_, 10)
    ror([(0, L / 2 + .78, .44), (0, L / 2 + 1.12, .45)], .034, S_, 10); klump(0, L / 2 + 1.15, .46, .055, .07, .05, RF); ror([(0, L / 2 + 1.02, .48), (0, L / 2 + .98, .56), (0, L / 2 + .86, .57)], .011, RF, 8, .03); ror([(.12, L / 2 + .62, .72), (.12, L / 2 + .62, .12)], .024, RF, 10); hjul(.12, L / 2 + .62, .09, .09, .05, "gummi", K_ + "ljusgra", "x"); ror([(.12, L / 2 + .62, .72), (.12, L / 2 + .74, .74)], .010, RF, 8)
    lada(-.56, .56, -L / 2 + .02, L / 2 - .02, .48, .52, ST, .004)

    def huv(y0, y1, w, z0, z1, r, mat, f=.012):                                                # kåpdel med rundad rygg, utdragen längs y
        k = form.nn(6, 2); P = [(-w, z0), (w, z0), (w, z1 - r)] + [(w - r + r * cos(pi / 2 * i / k), z1 - r + r * sin(pi / 2 * i / k)) for i in range(1, k + 1)] + [(-w + r - r * sin(pi / 2 * i / k), z1 - r + r * cos(pi / 2 * i / k)) for i in range(0, k)] + [(-w, z1 - r)]
        T.append(T[-1] @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); platta(P, -y1, -y0, mat, f, adr=2); T.pop()
    huv(-.33, .25, .42, .54, 1.10, .13, R_); huv(.256, .80, .42, .54, 1.10, .13, R_); huv(-.32, .79, .405, .525, 1.085, .12, S_, .0); huv(.80, .835, .33, .60, .98, .08, S_, .010)
    for s in (-1, 1):
        for i in range(8): lada(*sorted((s * .419, s * .427)), -.20, .12, .64 + i * .034, .656 + i * .034, S_, .002, adr=1)                                          # galler
        lada(*sorted((s * .419, s * .434)), .34, .72, .62, .90, R_, .008); [lada(*sorted((s * .433, s * .446)), y - .012, y + .012, .80, .87, RF, .003) for y in (.42, .64)]; [lada(*sorted((s * .418, s * .436)), y - .014, y + .014, .545, .625, RF, .003) for y in (-.24, .16, .70)]; ror([(s * .30, -.18, 1.098), (s * .30, -.18, 1.135), (s * .30, .06, 1.135), (s * .30, .06, 1.098)], .009, S_, 8, .02)
        with at(s * .436, .53, .70, rz=-90 * s): bild("reflex", 0, .0015, 0, .34, .05)
    lada(-.38, .38, -.62, -.345, .52, .98, K_ + "ljusgra", .025)
    for s in (-1, 1): koppling((s * .22, -.60, .70), (s * .22, -.78, .70), .05); ror([(s * .22, -.70, .70), (s * .22, -.70, .80)], .010, S_, 8); klump(s * .22, -.70, .81, .020, .020, .012, K_ + "rod")
    koppling((0, -.60, .62), (0, -.80, .62), .075); [cyl_yb(x, -.625, .90, .038, K_ + "creme") for x in (-.12, .0, .12)]
    for i, z in enumerate((.60, .74)):
        for s in (-1, 1): slangror([(s * .515, -L / 2 + .06, z), (s * .515, 0, z), (s * .515, L / 2 - .06, z)], .050, K_ + "svart", K_ + "morkgra", .10, 10); [ror([(s * .515, y, z), (s * .515, y + .05, z)], .064, RF, 14) for y in (-L / 2 + .03, L / 2 - .10)]
    for y in (-.75, .92): [lada(*sorted((s * .43, s * .59)), y - .015, y + .015, .515, .535, S_, .002) or ror([(s * .585, y, .53), (s * .585, y, .82), (s * .45, y, .82)], .010, S_, 8, .02) for s in (-1, 1)]
    ror([(-.3, .88, .50), (-.3, .88, 1.48), (-.12, .88, 1.55)], .016, S_, 8, .05)
    with at(-.02, .88, 1.60, rx=-12): svarv([(.03, -.09), (.075, -.05), (.092, .0), (.092, .012)], S_, 20, 40) if False else None; lada(-.11, .11, -.05, .05, -.075, .075, K_ + "svart", .02); lada(-.095, .095, .050, .054, -.06, .06, K_ + "ljusgra", .003); ror([(-.115, 0, 0), (-.13, 0, 0), (-.13, 0, -.10), (.13, 0, -.10), (.13, 0, 0), (.115, 0, 0)], .006, S_, 6, .015)
    for i in range(3):
        with at(-.24 + i * .24, -.86, .52 + .20): slangrulle(.20 - .012 * (i == 1), .075, ("h_vit", "h_rod", "h_vit")[i])
    for s in (-1, 1): lada(s * .50 - .05, s * .50 + .05, -L / 2 - .03, -L / 2, .42, .50, K_ + "rod", .010), lada(s * .37 - .02, s * .37 + .02, -L / 2 - .022, -L / 2, .43, .49, K_ + "orange", .006)
    lada(-.26, .26, -L / 2 - .025, -L / 2 - .012, .40, .51, K_ + "creme", .002)
    kol(-.55, .55, -L / 2, L / 2, .40, 1.12, "metal"), [kol(*sorted((s * .58, s * .80)), -.40, .24, 0, .70, "metal") for s in (-1, 1)], kol(-.06, .06, L / 2, L / 2 + 1.2, .38, .50, "metal")


def cyl_yb(x, y, z, r, mat):
    with at(x, y, z, rx=90): cyl(0, 0, 0, .02, r, S_, 16); cyl(0, 0, .02, .022, r * .85, mat, 16)


def platta_rund_bak(*a): pass


def kon():
    lada(-.18, .18, -.18, .18, 0, .03, K_ + "svart", .006); svarv([(.13, .03), (.032, .68), (.028, .70)], K_ + "orange", 20, 60)
    band(0, 0, .36, .083, .083, .10, 16)


def brandslackare():
    svarv([(.05, 0), (.075, .02), (.078, .05), (.078, .44), (.06, .50), (.025, .52), (.02, .55)], K_ + "rod", 20, 50, y=.10); lada(-.02, .02, .07, .15, .55, .60, S_, .004); ror([(0, .06, .60), (0, .17, .63)], .010, S_, 8), ror([(0, .08, .57), (.06, .08, .60), (.11, .10, .50), (.10, .11, .18)], .010, K_ + "svart", 8, .05); lada(-.05, .05, .1785, .180, .20, .36, K_ + "creme", 0); lada(-.03, .03, 0, .03, .10, .50, ST, .002); kol(-.08, .08, 0, .18, 0, .6, "metal")


# ---------------------------------------------------------------- rummens ytor
RUM = {"led": ("golv_bla", "brost_gron", (2.2, 7.1, .54, 4.24), [(0, 2.2, 1, .54, .67), (0, 2.2, 1, 2.25, 4.24), (1, .54, 1, 2.2, 7.1), (0, 7.1, -1, .54, 4.24), (1, 4.24, -1, 2.2, 7.1)]),
       "dag": ("golv_gul", "brost_gron", (2.2, 7.1, -3.96, .34), [(0, 2.2, 1, -3.96, -1.35), (0, 2.2, 1, .23, .34), (1, -3.96, 1, 2.2, 7.1), (0, 7.1, -1, -3.96, .34), (1, .34, -1, 2.2, 7.1)]),
       "larm": ("golv_gra", "brost_bla", (-2.2, 1.8, -7.16, 2.79), [(0, -2.2, 1, -7.16, -3.72), (0, -2.2, 1, -.64, 2.79), (0, 1.8, -1, -7.16, -5.85), (0, 1.8, -1, -4.27, -1.35), (0, 1.8, -1, .23, .67), (0, 1.8, -1, 2.25, 2.79), (1, -7.16, 1, -2.2, -.99), (1, -7.16, 1, .59, 1.8), (1, 2.79, -1, -2.2, -.99), (1, 2.79, -1, .59, 1.8)])}
TROSKLAR = [("golv_gra", 1.8, 2.2, .75, 2.17), ("golv_gra", 1.8, 2.2, -1.27, .15), ("golv_gra", 1.8, 2.2, -5.77, -4.35), ("golv_gra", -.91, .51, 2.79, 3.19)]


def vagg_at(ax, c, s, a, b):
    rz = (-90 if s > 0 else 90) if ax == 0 else (0 if s > 0 else 180); o = (c, b if s > 0 else a) if ax == 0 else (a if s > 0 else b, c); return at(o[0], o[1], 0, rz=rz)


def rum():
    q = form.MOD.rnd
    for k, (n, (golv, br, (x0, x1, z0, z1), V_)) in enumerate(RUM.items()):
        o = q.random(); ruta([(x0, z0, G + .005), (x1, z0, G + .005), (x1, z1, G + .005), (x0, z1, G + .005)], [(a / 2 + o, b / 2 + o) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], golv, (0, 0, 1))
        for w in V_:
            L, dz, y, hh = w[4] - w[3], .0032 * w[0], .017, 1.10
            with vagg_at(*w):
                u = q.random(); ruta([(0, y, G), (L, y, G), (L, y, G + hh), (0, y, G + hh)], [(u, 0), (u + L / 4, 0), (u + L / 4, 1), (u, 1)], br, (0, 1, 0))
                for xe, nx in ((0, -1), (L, 1)): ruta([(xe, 0, G), (xe, y, G), (xe, y, G + hh), (xe, 0, G + hh)], [(0, 0), (.02, 0), (.02, .5), (0, .5)], "malat_gra", (nx, 0, 0))
                e0, e1 = (0, L) if w[0] == 0 else (.032 if min(abs(w[3] - x0), abs(w[4] - x1)) < .01 and abs((w[3] if w[2] > 0 else w[4]) - (x0 if w[2] > 0 else x1)) < .01 else 0, L - (.032 if abs((w[4] if w[2] > 0 else w[3]) - (x1 if w[2] > 0 else x0)) < .01 else 0))
                if n != "larm" and form.LOD < 2 and w[:2] == (0, 2.2):                                # dörrsidorna: list över spelets kakelkant
                    for d0, d1 in ((.75, 2.17), (-1.27, .15)):
                        if abs(w[4] - d0 + .08) < .01: lada(-.088, 0, 0, .0275, G + .004, 1.2585 + dz, "malat_ljus", .004, adr=0)
                        if abs(w[3] - d1 - .08) < .01: lada(L, L + .088, 0, .0275, G + .004, 1.2585 + dz, "malat_ljus", .004, adr=0)
                if form.LOD < 2: lada(e0, e1, 0, .026, G + hh - .002 + dz, 1.2555 + dz, "malat_ljus", .004, adr=0), lada(e0, e1, 0, .030, G + .004 + dz, G + .09 + dz, "malat_gra", .005, adr=0)
    for m, x0, x1, z0, z1 in TROSKLAR: ruta([(x0, z0, G + .005), (x1, z0, G + .005), (x1, z1, G + .005), (x0, z1, G + .005)], [(a / 2, b / 2) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], m, (0, 0, 1))
    if form.LOD == 0:
        # vagnhallen: gula körfältslinjer, durkplåt över smörjgropen
        for x in (-6.95, -3.15): ruta([(x - .05, -5.2, G + .004), (x + .05, -5.2, G + .004), (x + .05, 4.2, G + .004), (x - .05, 4.2, G + .004)], [(form.R["farg_gul"][i], form.R["farg_gul"][j]) for i, j in ((0, 1), (2, 1), (2, 3), (0, 3))], "farg", (0, 0, 1))
        for i in range(5): y = -3.41 + i * 1.0; lada(-5.52, -4.49, y + .006, y + .994, G + .002, G + .012, ST, .002, adr=0); [lada(-5.42 + j * .102, -5.40 + j * .102, y + .05, y + .95, G + .012, G + .015, ST, 0, adr=1) for j in range(10)]
    if form.LOD: lada(-5.52, -4.49, -3.40, 1.58, G + .002, G + .012, ST, 0)


def gardin(a, b, z0, z1, tyg, langd=.10, mat="grafik"):
    """Två längder på stång, fria från fönsterbrädan, och en kappa."""
    zt, f, Y = z1 + .11, rnd() * 6, .125; r = form.R[tyg]; ror([(a - .24, Y, zt), (b + .24, Y, zt)], .010, S_, 10); [klump(x, Y, zt, .017, .017, .017, S_, 0, 1) for x in (a - .24, b + .24)]; [ror([(x, 0, zt), (x, Y, zt)], .006, S_, 8) for x in (a - .20, b + .20)]

    def duk_(F_, n, m, um, vm, u0=0.):
        n, m = form.nn(n, 3), form.nn(m, 1); X = T[-1]
        for i in range(n):
            for j in range(m):
                g = lambda u, v: Vector(F_(u, v)); h = .004; P, U, N = [], [], []
                for u, v in ((i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)):
                    P.append(g(u, v)); U.append((r[0] + (u0 + um * u) * (r[2] - r[0]), r[3] - (vm * v) * (r[3] - r[1]))); k = (g(u + h, v) - g(u - h, v)).cross(g(u, v + h) - g(u, v - h)).normalized(); N.append(k if k.y > 0 else -k)
                Nm = sum(N, Vector()).normalized()
                for t in (1, -1): Q = P if ((P[1] - P[0]).cross(P[2] - P[0]).dot(Nm) > 0) == (t > 0) else P[::-1]; W_ = N if Q is P else N[::-1]; V_ = U if Q is P else U[::-1]; form.MOD.fardiga.append(([E(X @ p) for p in Q], V_, E(X.to_3x3() @ (Nm * t)), form.MN(mat) if mat != "grafik" else mat, (form.LOD,), [E(X.to_3x3() @ (w * t)) for w in W_]))
    for s in (-1, 1):
        w = .30; xm = a - .06 if s < 0 else b + .06
        duk_(lambda u, v: (xm + (u - .5) * w * (1 - .14 * sin(pi * min(1, v * 1.1))) + .006 * sin(v * 5 + f), Y + (.010 + .010 * v) * sin(u * 2 * pi * 2.5 + f + s), zt + .012 - (zt - z0 + langd) * v), 26, 5, .8, .98, .1 if s > 0 else 0)
    duk_(lambda u, v: (a - .23 + (b - a + .46) * u, Y + .034 + (.010 + .010 * v) * sin(u * 2 * pi * 7 + f), zt + .016 - .24 * v), 44, 2, .98, .30)


def fonster():
    """Fönsterbrädor och gardiner i dagrum och ledningsrum."""
    for (ax, c, s, a, b), tyg in (((0, 7.1, -1, -3.02, -2.10), "t_rand"), ((0, 7.1, -1, -1.54, -.60), "t_rand"), ((0, 7.1, -1, 2.38, 3.30), "t_blad"), ((1, 4.24, -1, 3.24, 4.18), "t_blad"), ((1, 4.24, -1, 5.22, 6.16), "t_blad")):
        with vagg_at(ax, c, s, a, b):
            w = b - a; platta([(-.05, .003), (.004, .003), (.004, -.16), (w - .004, -.16), (w - .004, .003), (w + .05, .003), (w + .05, .085), (-.05, .085)], 1.232, 1.262, "malat_ljus", .005, adr=0)
            if form.LOD < 2: gardin(0, w, 1.26, 2.68, tyg)


def remsa(A, mat, uv, flip=False):
    """Rutnät av färdiga punkter A[i][j] som följer tyget. uv(i / n, j / m)."""
    n, m = len(A) - 1, len(A[0]) - 1; X = T[-1]; P3 = [[Vector(p) for p in r] for r in A]

    def N(i, j): u = P3[min(i + 1, n)][j] - P3[max(i - 1, 0)][j]; v = P3[i][min(j + 1, m)] - P3[i][max(j - 1, 0)]; k = u.cross(v); return (k if k.length > 1e-12 else Vector((0, 1, 0))).normalized() * (-1 if flip else 1)
    for i in range(n):
        for j in range(m):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); P = [P3[a][b] for a, b in q]; U = [uv(a / n, b / m) for a, b in q]; NN = [N(a, b) for a, b in q]; M_ = sum(NN, Vector()).normalized()
            if (P[1] - P[0]).cross(P[2] - P[0]).dot(M_) < 0: P, U, NN = P[::-1], U[::-1], NN[::-1]
            R3 = X.to_3x3().normalized(); form.MOD.fardiga.append(([E(X @ p) for p in P], U, E(R3 @ M_), form.MN(mat), (form.LOD,), [E(R3 @ k) for k in NN]))


def handske(x, y, z, rz=0):
    """Läderhandske som ligger platt: hand, fyra fingrar, tumme, mudd."""
    with at(x, y, z, rz=rz): mjuk([(0, 0, .013, .044, .052, .009), *[(-.036 + i * .024, .080 - .008 * abs(i - 1.4), .011, .0095, .036, .0075) for i in range(4)], (.052, .012, .015, .013, .034, .012), (0, -.066, .014, .044, .034, .011)], "larm", .008) if form.LOD == 0 else lada(-.045, .045, -.09, .11, .002, .022, "larm", .008)


def handduk(x, y, z, w=.30, h=.45, tyg="t_handduk"):
    """Handduk i en hängare på krok: samlad upptill, faller ut i djupa veck och hänger längre på ena sidan."""
    a, b, c, d = form.R[tyg]; f = rnd() * 6

    def F_(u, v): s = (u - .5); br = w * (.10 + .62 * min(1, v * 2.2) ** .7 + .10 * v); return (x + s * br + .012 * sin(v * 4 + f) * v, y + .020 + (.026 * (1 - .4 * v)) * sin(u * 2 * pi * 2.4 + f + v * .8) * min(1, v * 5), z - h * v * (1 + .12 * sin(u * 5 + f) * v) - .05 * s * v)
    n, m = (22, 9) if form.LOD == 0 else (10, 4) if form.LOD == 1 else (4, 2); A = [[F_(i / n, j / m) for j in range(m + 1)] for i in range(n + 1)]; uv = lambda u, v: (a + (c - a) * (.04 + .9 * v), b + (d - b) * (.04 + .9 * u))
    remsa(A, "grafik", uv); remsa([[(p[0], p[1] - .003, p[2]) for p in r] for r in A], "grafik", uv, True)


def cyl_yv(x, y, z, r, L, mat):
    with at(x, y, z, rx=-90): cyl(0, 0, 0, L, r, mat, 18)


def termos(x, y, z):
    """Pumptermos i borstad plåt med svart topp, handtag och pip."""
    with at(x, y, z, rz=20):
        svarv([(.062, 0), (.066, .004), (.066, .022), (.063, .026)], K_ + "svart", 24, 40); svarv([(.063, .024), (.063, .215), (.060, .226), (.050, .238)], RF, 24, 40, tat=False); svarv([(.051, .236), (.055, .24), (.055, .268), (.048, .285), (.030, .292), (0, .293)], K_ + "svart", 24, 40, tat=False)
        ror([(0, .05, .265), (0, .088, .262), (0, .094, .245)], .009, K_ + "svart", 10, .02); ror([(-.052, 0, .262), (-.092, 0, .235), (-.092, 0, .10), (-.062, 0, .07)], .008, K_ + "svart", 10, .03, ovalt=1.4)


def fruktfat(x, y, z):
    with at(x, y, z):
        svarv([(.045, 0), (.050, .004), (.085, .022), (.118, .058), (.120, .062), (.116, .061), (.082, .028), (.045, .011), (0, .010)], K_ + "creme", 26, 60, tat=False)
        for i, (f, r) in enumerate((("rod", .037), ("gron", .036), ("rod", .034))):
            v = i * 2.1 + .3
            with at(.047 * cos(v), .047 * sin(v), .020 + .004 * i, rz=70 * i, rx=14 - 9 * i): svarv([(0, .004), (r * .45, 0), (r * .85, r * .35), (r, r * .95), (r * .88, r * 1.45), (r * .5, r * 1.72), (r * .2, r * 1.66), (0, r * 1.5)], K_ + f, 18, 80, tat=False); ror([(0, 0, r * 1.5), (.004, .002, r * 2.0)], .0016, K_ + "brun", 5)
        for k in range(2):
            with at(-.01, -.01 + k * .03, .078 + k * .006, rz=25 + 16 * k): ror([(-.085, .0, .004), (-.055, .0, .018), (0, .012, .026), (.055, .004, .018), (.086, -.006, .0)], .0165, K_ + "gul", 7, .05, 4, r1=.013); ror([(.086, -.006, .0), (.100, -.008, -.006)], .006, K_ + "brun", 6)


def slangror(P, r, mat, mat2, ring=.045, n=14, boj=.25):
    """Veckad slang längs en mjuk kurva: smala vulster i mat2 följer böjen."""
    P = [Vector(p) for p in P]; Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b; d = min(boj, u.length * .49, v.length * .49); p, q = b + u.normalized() * d, b + v.normalized() * d; Q += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in (i / 8 for i in range(9))]
    Q.append(P[-1]); L = [0.]; [L.append(L[-1] + (b - a).length) for a, b in zip(Q, Q[1:])]

    def pa(s):
        i = next((k for k in range(len(L) - 1) if L[k + 1] >= s), len(L) - 2); t = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return Q[i].lerp(Q[i + 1], t), (Q[i + 1] - Q[i]).normalized()
    ror(Q, r, mat, n)
    if form.LOD < 2:
        N = int(L[-1] / (ring * (1 if form.LOD == 0 else 2.5)))
        for k in range(1, N):
            p, t = pa(L[-1] * k / N); M_ = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(t).to_matrix().to_4x4(); form.T.append(form.T[-1] @ M_); svarv([(r * .985, -.010), (r * 1.09, -.003), (r * 1.09, .003), (r * .985, .010)], mat2, 10, 70, tat=False); form.T.pop()


def smygar():
    """Dörrarnas smygar och foder: täcker spelets ojämna karmkanter. Husets koordinater; c = karmens mitt, w0..w1 väggens sidor."""
    for ax, c, a, b, w0, w1, f, topp in ((0, 2.0, -1.26, .14, 1.8, 2.2, "malat_gra", 2.56), (0, 2.0, .76, 2.16, 1.8, 2.2, "malat_gra", 2.56), (0, 2.0, -5.76, -4.36, 1.8, 2.2, "malat_gra", 2.56), (0, -2.4, -3.59, -.79, -2.6, -2.2, "malat_gra", 2.56), (1, 2.99, -.90, .50, 2.79, 3.19, "malat_gra", 2.56), (1, 7.36, -1.60, 1.20, 7.18, None, "malat_gra", 2.56), (1, -7.36, -.91, .50, None, -7.16, "malat_gra", 2.56)):
        def L_(p0, p1, q0, q1, z0, z1, ad): lada(*((p0, p1, q0, q1) if ax == 0 else (q0, q1, p0, p1)), z0, z1, f, .003, adr=2 if ad else 1 if ax == 0 else 0)
        for w, s in ((w0, -1), (w1, 1)):
            if w is None: continue
            p = sorted((c + s * .080, w + s * .010)); L_(*p, a - .01, a + .022, .052, topp, 1), L_(*p, b - .022, b + .01, .052, topp, 1), L_(p[0] + .0005, p[1] - .0005, a - .01, b + .01, topp - .022, topp + .012, 0)
            if form.LOD < 2: p = sorted((w + s * .001, w + s * .016)); L_(*p, a - .062, a + .008, .052, topp + .061, 1), L_(*p, b - .008, b + .062, .052, topp + .061, 1), L_(p[0] + .0004, p[1] - .0006, a + .008, b - .008, topp - .009, topp + .0605, 0)


def hallsaker():
    """Tillbyggnadens fasta utrustning. Husets koordinater: luftvärmare, elcentral, golvränna, lysrör, golvlinjer, svaga däckspår."""
    g = G + .003
    for x in (-13.05, -8.86): ruta([(x - .05, -4.9, g), (x + .05, -4.9, g), (x + .05, 4.0, g), (x - .05, 4.0, g)], [(form.R["farg_gul"][i], form.R["farg_gul"][j]) for i, j in ((0, 1), (2, 1), (2, 3), (0, 3))], "farg", (0, 0, 1))
    lada(-11.05, -10.85, -4.6, 3.6, G - .002, G + .008, ST, .002, adr=1); [lada(-11.03, -10.87, -4.55 + k * .10, -4.51 + k * .10, G + .008, G + .0105, S_, 0) for k in range(81 if form.LOD == 0 else 0)]
    if form.LOD == 0:
        for xm, n0 in ((-10.95, 0), (-5.05, 3)):
            for j, dx in enumerate((-.86, .86)):
                for k in range(4 if n0 == 0 else 3): y0 = -3.9 + 2.0 * k + (1.0 if n0 else 0); x = xm + dx; z = g + .0012 + .0003 * ((k + j) % 2); ruta([(x - .115, y0, z), (x + .115, y0, z), (x + .115, y0 + 2.05, z), (x - .115, y0 + 2.05, z)], [(form.R["slit_strak"][0] + (form.R["slit_strak"][2] - form.R["slit_strak"][0]) * u, form.R["slit_strak"][1] + (form.R["slit_strak"][3] - form.R["slit_strak"][1]) * (.35 + .25 * v)) for v, u in ((0, 0), (1, 0), (1, 1), (0, 1))], "slit", (0, 0, 1))
    for y in (-3.6, 1.8):                                                                      # lysrörsarmaturer i längdled
        lada(-11.02, -10.88, y - .80, y + .80, 4.27, 4.355, K_ + "ljusgra", .010, adr=1); lada(-11.005, -10.895, y - .78, y + .78, 4.245, 4.275, "lyse", .010, adr=1)
    with at(-13.438, 1.55, 0, rz=-90):                                                         # aerotemper
        lada(-.36, .36, .16, .56, 3.05, 3.68, K_ + "ljusgra", .02); [lada(-.31, .31, .555, .580, 3.10 + k * .062, 3.112 + k * .062, S_, .002, adr=0) for k in range(9)]; [lada(s * .30 - .02, s * .30 + .02, 0, .17, 3.62, 3.66, S_, .003) for s in (-1, 1)]; [ror([(s * .12, .03, 4.36), (s * .12, .03, 3.9), (s * .12, .30, 3.85), (s * .12, .30, 3.66)], .013, RF, 10, .04) for s in (-1, 1)]
    with at(-8.342, 2.45, 0, rz=90):                                                           # elcentral och motorvärmaruttag
        lada(-.25, .25, 0, .13, 1.35, 2.05, K_ + "ljusgra", .010); lada(-.235, .235, .128, .140, 1.365, 2.035, K_ + "ljusgra", .004); lada(.19, .205, .14, .155, 1.66, 1.74, S_, .003); [ror([(q, .03, 2.05), (q, .03, 4.36)], .011, K_ + "ljusgra", 8) for q in (-.12, -.06, .10)]; lada(-.62, -.46, 0, .09, 1.20, 1.44, K_ + "rod", .012), [cyl_yv(-.54, .09, z, .032, .02, K_ + "bla") for z in (1.27, 1.37)]


def pall():
    """Lastpall med absorbent i säckar, en säck öppnad."""
    for x in (-.55, 0, .55): lada(x - .05, x + .05, -.40, .40, 0, .022, BJ, .003, adr=1), [lada(x - .05, x + .05, y - .05, y + .05, .022, .10, BJ, .004) for y in (-.35, 0, .35)]
    for y in (-.35, 0, .35): lada(-.60, .60, y - .05, y + .05, .10, .122, BJ, .003, adr=0)
    for i in range(5): x = -.54 + i * .27; lada(x - .05, x + .05, -.40, .40, .122, .144, BJ, .003, adr=1)

    def sack(x, y, z, rz, n):
        with at(x, y, z, rz=rz):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=(6, 3, 1)[form.LOD], use_grid_fill=True)
            for v in bm.verts: a, b, c = v.co; k = 1 - .10 * (b * b) * abs(a) - .06 * a * a * abs(b); t = max(0, 1 - abs(a) ** 6) * max(0, 1 - abs(b) ** 6); q = noise.noise(Vector((a * 2 + n * 5, b * 2, c))) ; v.co = Vector((a * .27 * k, b * .37 * k, .055 + c * (.012 + .050 * t ** .55) + .010 * q * t))
            obj(bm, K_ + "creme", 180); bild_plan("absol", 0, .02, .1185, .30, .30) if n == 9 else None
    for i, (x, y, z, rz) in enumerate(((-.29, 0, .146, 2), (.29, .01, .146, -3), (-.28, .02, .252, 183), (.30, -.01, .252, 5), (-.26, .0, .355, -6))): sack(x, y, z, rz, i)
    kol(-.6, .6, -.4, .4, 0, .25, "wood"), kol(-.57, .57, -.38, .38, .25, .46, "wood")


def bild_plan(*a): pass


def dunkar():
    """Hylla på golvet med reservdunkar, oljekanna, tratt, borste och skyffel mot väggen."""
    lada(-.60, .60, .02, .42, .10, .125, "malat_gra", .004); [lada(x - .02, x + .02, .04, .40, 0, .10, S_, .003) for x in (-.5, .5)]
    for i, (x, f) in enumerate(((-.42, "rod"), (-.20, "rod"), (.03, "gron"))):
        with at(x, .22 + .02 * (i % 2), .126, rz=(4, -6, 2)[i]):
            lada(-.085, .085, -.165, .165, 0, .40, K_ + f, .028); [ror([(-.085 * s, -.12, .06), (.0855 * -s, .12, .34)], .007, K_ + f, 6) for s in (-1, 1)] if form.LOD == 0 else None; [ror([(q, -.10, .39), (q, -.09, .435), (q, .05, .435), (q, .06, .39)], .009, K_ + f, 8, .015) for q in (-.045, 0, .045)]; ror([(0, .115, .385), (0, .14, .44)], .026, K_ + "svart", 12)
    svarv([(.075, 0), (.08, .008), (.08, .15), (.05, .19), (.02, .20), (.018, .215)], RF, 20, x=.28, y=.18, z=.126); ror([(.28, .18, .33), (.29, .22, .40), (.31, .34, .47)], .007, RF, 8, .04, r1=.004)
    svarv([(.012, 0), (.014, .09), (.075, .17), (.077, .18), (.073, .18), (.011, .09)], K_ + "orange", 18, 60, x=.47, y=.22, z=.13, tat=False)
    with at(.86, .16, 0, rx=8): ror([(0, 0, .10), (0, 0, 1.50)], .013, BJ, 8); lada(-.20, .20, -.03, .03, .06, .105, BJ, .008, adr=0); [lada(-.19 + i * .042, -.155 + i * .042, -.028, .028, .0, .06, K_ + "morkgra", .003) for i in range(9)]
    with at(1.12, .17, 0, rx=8, ry=3): ror([(0, 0, .30), (0, 0, 1.36)], .015, BJ, 8); duk(lambda u, v: ((u - .5) * .30 * (1 - .12 * v), .035 * (2 * u - 1) ** 2 - .01, .02 + .34 * v), "stal", 8, 4, .003)
    kol(-.6, .6, .02, .42, 0, .55, "metal")


def dackhog():
    """Tre fordonsdäck på hög och en domkraft."""
    for i, (x, y) in enumerate(((0, 0), (.012, .015), (-.02, .0))): hjul(x, y, .125 + i * .245, .40, .24, "gummi", "gummi", "z") if False else svarv([(.215, -.095), (.30, -.120), (.375, -.112), (.405, -.07), (.41, 0), (.405, .07), (.375, .112), (.30, .120), (.215, .095), (.225, .0), (.215, -.095)], "gummi", 30, 40, x=x, y=y, z=.121 + i * .243, tat=False)
    if form.LOD == 0: [lada(.402, .413, -.012, .012, z - .075, z + .075, "gummi", .002) or None for z in ()]
    kol(-.40, .40, -.40, .40, 0, .73, "wood")


INNE = {"Rum": (rum,), "Trasmatta": (trasmatta, "t_rand"), "Fonster": (fonster,), "Larmstall_1": (larmstall, 0, ()), "Larmstall_2": (larmstall, 4, (6,)), "Bank": (bank,), "Luftstall": (luftstall,), "Slangstall": (slangstall,), "Slangtork": (slangtork,), "Verktygstavla": (verktygstavla,), "Stege": (stege,), "Tvattho": (tvattho,), "Laddhylla": (laddhylla,),
        "Kok": (kok,), "Kylskap": (kylskap,), "Soffa": (soffa,), "Soffbord": (soffbord,), "Matbord": (matbord,), "Stol_Bla": (stol, "bla"), "Stol_Rod": (stol, "rod"), "Tvbank": (tvbank,), "Radiobord": (radiobord,), "Kontorsstol": (kontorsstol,), "Parmhylla": (parmhylla,), "Whiteboard": (whiteboard,), "Karta": (karta,), "Korktavla": (korktavla,),
        **{"Skylt_" + n: (dorrskylt, "d_" + n) for n in ("larm", "dag", "led", "wc", "torn", "hall")}, "Affisch_Varnare": (affisch, "p_varnare"), "Affisch_Oppet": (affisch, "p_oppet"), "Klocka": (klocka,), "Avgasslang": (avgasslang,), "Pumpvagn": (pumpvagn,), "Smygar": (smygar,), "Hallsaker": (hallsaker,), "Pall": (pall,), "Dunkar": (dunkar,), "Dackhog": (dackhog,), "Kon": (kon,), "Brandslackare": (brandslackare,)}


def _anv(fn, sort, bar):
    def g(*a, **k):
        with form.slitet(sort, 1 if fn.__name__ in ("stol", "hjalmkrok") else 0, kant=0, bar=bar): fn(*a, **k)
    return g


# lätt använt: förskolans slitageytor i lägsta nivån. Plåt där det är lackat stål, annars plast. Bord och bänkar får fingrat trä.
SLITNA = {n: (None if n in ("Kok", "Kylskap", "Tvbank", "Matbord", "Soffbord", "Soffa", "Klocka", "Whiteboard", "Larmstall_1", "Larmstall_2") else "plat" if n in ("Pumpvagn", "Verktygstavla", "Brandslackare", "Dunkar", "Stege", "Luftstall") else "plast", False) for n in INNE if n not in ("Trasmatta", "Rum", "Fonster", "Smygar", "Hallsaker")}
INNE = {n: ((_anv(v[0], *SLITNA[n]), *v[1:]) if n in SLITNA else v) for n, v in INNE.items()}
