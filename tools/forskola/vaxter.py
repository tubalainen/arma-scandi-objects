"""Krukväxter till fönstren: pelargon, ampellilja, Saint Paulia, solros i mjölkkartong och krasse. Bladen är fotografier på böjda nät.

Lokalt som i form.py: z upp, +y mot rummet, -y mot rutan. Kartorna görs av tex_vaxt.py."""
import math
import random
from mathutils import Matrix, Vector
import form
from form import E, at, kol
pi, sin, cos = math.pi, math.sin, math.cos
UP = Vector((0, 0, 1))


def rikt(az, el):
    return Vector((cos(az) * cos(el), sin(az) * cos(el), sin(el)))


def lagom(p):
    """Bladen står inte in i rutan: djupet mot fönstret pressas ihop mjukt."""
    return p if p.y > -.06 else Vector((p.x, -.06 - .085 * math.tanh((-.06 - p.y) / .085), p.z))


def nat(F_, n, m, mat, ruta, sluten=False, mitt=None, mix=0., vand=False, glatt=False, langd=False):
    """Nät F_(u, v) med mjuka normaler. mitt = växtens mitt: normalerna dras utåt och uppåt så att blad inte blir svarta mot ljuset."""
    a, b, c, d = form.R[ruta]
    X = form.T[-1]
    P = [[Vector(F_(i / n, j / m)) for j in range(m + 1)] for i in range(n + 1)]
    if mitt is not None:
        P = [[lagom(p) for p in r] for r in P]

    us = [i / n for i in range(n + 1)]
    if langd:                                                                   # mönstret följer tygets verkliga längd runt vecken
        t = 240
        ln = [0.]
        for i in range(t):
            ln.append(ln[-1] + (Vector(langd((i + 1) / t)) - Vector(langd(i / t))).length)
        us = [ln[round(i / n * t)] / ln[-1] for i in range(n + 1)]

    def nrm(i, j):
        i0, i1 = ((i - 1) % n, (i + 1) % n) if sluten else (max(0, i - 1), min(n, i + 1))
        k = (P[i1][j] - P[i0][j]).cross(P[i][min(m, j + 1)] - P[i][max(0, j - 1)])
        if glatt:                                                               # samma normal på båda sidor om en skarv mellan två nät
            u, v, h = i / n, j / m, .004
            k = (Vector(F_(u + h, v)) - Vector(F_(u - h, v))).cross(Vector(F_(u, v + h)) - Vector(F_(u, v - h)))
        if k.length < 1e-10:
            k = (P[i1][max(0, j - 1)] - P[i0][max(0, j - 1)]).cross(P[i][min(m, j + 1)] - P[i][max(0, j - 1)]) if j else (P[i1][1] - P[i0][1]).cross(P[i][1] - P[i][0])
        return (k.normalized() if k.length > 1e-12 else UP.copy()) * (-1 if vand else 1)
    NN = [[nrm(i, j) for j in range(m + 1)] for i in range(n + 1)]
    R3 = X.to_3x3().normalized()
    for i in range(n):
        for j in range(m):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if vand:
                q = q[::-1]
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                p = [P[s][t] for s, t in tri]
                g = (p[1] - p[0]).cross(p[2] - p[0])
                if g.length < 1e-10:
                    continue
                g.normalize()
                L = []
                for (s, t), po in zip(tri, p):
                    k = NN[s][t]
                    if mitt is not None and mix:
                        ut = (po - mitt).normalized() + UP * .6
                        k = (k * (1 - mix) + ut.normalized() * mix * (1 if k.dot(ut) > -.2 else .3)).normalized()
                    if k.dot(g) < .25:
                        k = (k + g * (.36 - k.dot(g))).normalized()
                    L.append(E(R3 @ k))
                U = [(a + us[s] * (c - a), b + t / m * (d - b)) for s, t in tri]
                form.MOD.fardiga.append(([E(X @ o) for o in p], U, E(R3 @ g), mat, (form.LOD,), L))


def blad(fot, d, upp, L, ruta, f=(.5, .2), kupa=.2, vag=0., faser=0., n=4, m=4, mitt=None, hang=0., v_=0., mix=.35):
    """Ett blad. fot = där skaftet sitter, d = bladets riktning, upp = översidan. f = fästets läge i rutan. L = höjden på rutan i meter."""
    a, b, c, e = form.R[ruta]
    W = L * (c - a) / (e - b)
    d = d.normalized()
    s = d.cross(upp).normalized()
    upp = s.cross(d)
    if form.LOD:
        n, m = (2, 2) if form.LOD == 1 else (1, 1)

    def F_(u, v):
        x, y = (u - f[0]) * W, (v - f[1]) * L
        r2 = (x * x + y * y) / (L * L)
        r = math.sqrt(r2)
        h = L * (kupa * r2 * -1 + v_ * abs(x) / L + vag * r2 * 2.2 * sin(math.atan2(y, x) * 5 + faser)) - hang * max(0, y) ** 2 / L
        return fot + s * x + d * y * (1 - .3 * abs(kupa) * r) + upp * h
    nat(F_, n, m, "vaxt", ruta, mitt=mitt, mix=mix)


def stjalk(P, r0, r1, ruta="vaxt_stjalk", k=5, n=5, mitt=None):
    """Böjt skaft genom tre punkter (Bezier) eller en lista."""
    k, n = (k, n) if form.LOD == 0 else (2, 3)
    a, b, c = [Vector(p) for p in P]
    B = lambda t: a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t
    d0 = (c - a).normalized()
    s = d0.cross(Vector((0, 1, 0)) if abs(d0.y) < .8 else Vector((1, 0, 0))).normalized()
    q = d0.cross(s)
    nat(lambda u, v: lagom(B(v)) + (s * cos(2 * pi * u) + q * sin(2 * pi * u)) * (r0 + (r1 - r0) * v), n, k, "vaxt", ruta, True)
    return B


# ------------------------------------------------------------------------------------------------ krukor
def varv(prof, ruta, n=36, varv_=1., v01=(0, 1), start=0.):
    """prof = [(r, z)] nerifrån och upp på utsidan; kartans band löper runt. Skarven hamnar mot fönstret."""
    n = {0: n, 1: 18, 2: 10}[form.LOD]
    ln = [0.]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        ln.append(ln[-1] + math.hypot(r1 - r0, z1 - z0))
    m = len(prof) - 1
    a, b, c, d = form.R[ruta]
    for j in range(m):                                                          # varje band för sig så att kartan följer längden
        k0, k1 = (v01[0] + (v01[1] - v01[0]) * ln[i] / ln[-1] for i in (j, j + 1))
        form.R["_t"] = [a, b + k0 * (d - b), a + (c - a) * varv_, b + k1 * (d - b)]
        nor = []
        (r0, z0), (r1, z1) = prof[j], prof[j + 1]
        nat(lambda u, v: Vector(((r0 + (r1 - r0) * v) * cos(2 * pi * u - pi / 2 + start), (r0 + (r1 - r0) * v) * sin(2 * pi * u - pi / 2 + start), z0 + (z1 - z0) * v)), n, 1, "kruka", "_t", True)


def kruka(r, h, ruta, kant=True, fat=True, jordruta="kruka_jord"):
    """Svarvad kruka med rundad kant, fat och kupig jord. r = radien upptill."""
    z = .011 if fat else 0
    rb = r * .70
    k = .0045
    if kant:                                                                    # terrakotta med bred krage
        zk = z + h * .76
        P = [(rb - .004, z), (rb, z + .004), (r * .905, zk - .002), (r * .985, zk + .001), (r * 1.0, zk + .005), (r * 1.02, z + h - .006), (r * 1.012, z + h - .0015), (r * .985, z + h), (r * .955, z + h - .002), (r * .94, z + h - .008), (r * .92, z + h - .024)]
    else:
        P = [(rb - .006, z), (rb, z + .005), (r * .86, z + h * .35), (r * .965, z + h * .7), (r, z + h - .008), (r * .995, z + h - .002), (r * .97, z + h), (r * .945, z + h - .003), (r * .93, z + h - .022)]
    if form.LOD == 2:
        P = [P[0], P[4] if not kant else P[5], P[-3]]
    ut = [i for i, p in enumerate(P) if p[1] == max(q[1] for q in P)][0]
    varv(P[:ut + 1], ruta), varv(P[ut:], ruta, v01=(.93, 1))
    if fat:
        q = rb * 1.32
        varv([(q - .012, 0), (q - .003, .001), (q + .003, .011), (q + .002, .0135), (q - .001, .013), (q - .008, .0045), (rb * .4, .004)] if form.LOD < 2 else [(q - .01, 0), (q + .003, .012), (q - .01, .004)], ruta, v01=(.02, .30))
    rj, zj = r * .93, z + h - .016
    q = form.MOD.rnd
    fa = q.random() * 6
    n, m = {0: (20, 3), 1: (10, 2), 2: (6, 1)}[form.LOD]
    a, b, c, d = form.R[jordruta]
    form.R["_j"] = [a, b, c, d]

    def J(u, v):
        t = 1 - v
        w = 2 * pi * u
        return Vector((rj * t * cos(w), rj * t * sin(w), zj + .007 * (1 - t * t) + .0022 * sin(w * 3 + fa) * t * (1 - t) * 4))
    platt(J, n, m, jordruta, rj)
    kol(-r, r, -r, r, 0, z + h, "tiles")
    return zj + .004


def platt(J, n, m, ruta, r):
    """Yta sedd uppifrån: kartan läggs plant i x och y i stället för runt."""
    a, b, c, d = form.R[ruta]
    q = form.MOD.rnd
    k = .13                                                                     # meter som bandets höjd motsvarar
    hv, wu = d - b, (c - a)
    u0 = a + q.random() * wu * .7
    L0 = len(form.MOD.fardiga)
    nat(J, n, m, "kruka", ruta, True)
    X = form.T[-1].inverted()
    for i in range(L0, len(form.MOD.fardiga)):
        P, U, N, mt, l, NL = form.MOD.fardiga[i]
        lp = [X @ Vector((p[0], p[2], p[1])) for p in P]
        form.MOD.fardiga[i] = (P, [(u0 + (o.x + r) / k * hv * .95, b + hv * (.5 + o.y / k * .95 * min(1, k * .5 / max(r, .001)))) for o in lp], N, mt, l, NL)


# ------------------------------------------------------------------------------------------------ växterna
def pelargon(farg="rod", kr="kruka_terra", r=.068, h=.112, nb=42, nk=3, s=1.):
    q = form.MOD.rnd
    with at(s=s):
        z = kruka(r, h, kr)
        mitt = Vector((0, 0, z + .05))
        grenar = []
        for i in range(4):                                                      # vedartade stammar
            a = i * 1.7 + q.random() * .5
            L = .060 + .045 * q.random()
            p0 = Vector((.018 * cos(a), .018 * sin(a), z - .004))
            p2 = p0 + Vector((.035 * cos(a), .035 * sin(a), L))
            stjalk((p0, p0 + Vector((.02 * cos(a), .02 * sin(a), L * .45)), p2), .0045, .0032, "vaxt_ved", 4, 6)
            grenar.append((p0, p2, a))
        nb = nb if form.LOD == 0 else int(nb * (.75 if form.LOD == 1 else .5))
        for i in range(nb):
            p0, p2, _ = grenar[i % 4]
            t = .25 + .75 * (i / nb) ** .8
            b = p0.lerp(p2, t)
            a = i * 2.39996 + q.random() * .5
            hojd = i / nb                                                       # gamla blad längst ned hänger, unga i toppen står upp
            el = .05 + 1.0 * hojd + .4 * (q.random() - .5)
            Ls = (.074 - .022 * hojd) * (.8 + .4 * q.random())
            e = b + rikt(a, el) * Ls
            gul = i in (1,) or (i == 3 and q.random() < .5)
            st = .066 * (1.05 - .45 * hojd ** 2) * (.80 + .38 * q.random())
            if form.LOD < 2:
                stjalk((b, b.lerp(e, .5) + UP * .012, e), .0014, .0011, "vaxt_stjalk", 3, 4)
            lut = -.80 + .70 * hojd + .7 * (q.random() - .5) - (.35 if gul else 0)
            d = rikt(a + .5 * (q.random() - .5), lut)
            u = (UP + rikt(a, 0) * (.9 - .5 * hojd) + Vector((.3 * (q.random() - .5), .25, 0))).normalized()       # översidan utåt, som när bladen söker ljus
            k = 3 if gul else i % 3
            blad(e, d, u, st, f"vaxt_pel{k}", ((.505, .20), (.50, .27), (.495, .185), (.47, .22))[k], .30 if not gul else .55, .055, q.random() * 6, 5, 5, mitt)
        for i in range(nk):                                                     # blomställningar
            p0, p2, a = grenar[i]
            a += .6 * (q.random() - .5)
            H = .085 + .040 * q.random()
            c = p2 + Vector((.030 * cos(a), .030 * sin(a), H))
            stjalk((p2 - UP * .01, p2 + UP * H * .6, c), .0017, .0014, "vaxt_stjalk", 5, 5)
            R_ = .026 + .004 * q.random()
            nf = {0: 19, 1: 12, 2: 6}[form.LOD]
            for j in range(nf):
                y = 1 - (j + .5) / nf * 1.45
                w = j * 2.39996
                n_ = Vector((math.sqrt(max(0, 1 - y * y)) * cos(w), math.sqrt(max(0, 1 - y * y)) * sin(w), y))
                e = c + UP * .006 + n_ * R_ * (.92 + .16 * q.random())
                if form.LOD == 0:
                    stjalk((c, c.lerp(e, .5), e - n_ * .001), .0007, .0007, "vaxt_stjalk", 1, 3)
                t_ = n_.cross(rikt(q.random() * 6, .3)).normalized()
                blad(e, t_, n_, .029 * (.88 + .25 * q.random()), f"vaxt_{farg}{j % 2}", (.5, .47), -.55, .05, q.random() * 6, 4, 4, c, mix=.25)
            for j in range(4 if form.LOD < 2 else 0):                           # knoppar som hänger under
                w = j * 1.9 + i
                e = c + rikt(w, -.5) * .017
                blad(c + rikt(w, -.2) * .004, rikt(w, -.75), rikt(w, .8), .024, f"vaxt_knopp{'1' if j % 2 else ''}", (.5, .02), 0, 0, 0, 2, 2, c)


def ampel(kr="kruka_prick", r=.072, h=.105, nb=34, kant=True, langd=.27, s=1., ungar=2):
    q = form.MOD.rnd
    with at(s=s):
        z = kruka(r, h, kr, kant)
        mitt = Vector((0, 0, z + .02))
        nb = {0: nb, 1: int(nb * .7), 2: int(nb * .45)}[form.LOD]

        def rem(b, a, L, w, el, k, n_=2, m_=9):
            """Bladremsa: reser sig, böjer av och hänger; rännformad över mitten."""
            boj = 1.5 + 1.0 * q.random()
            sid = Vector((-sin(a), cos(a), 0))
            vr = .5 * (q.random() - .5)
            pts, p, M_ = [], b.copy(), 24
            for i in range(M_ + 1):
                t = i / M_
                pts.append(p.copy())
                e = el - boj * t ** 1.35
                p = p + rikt(a + vr * t, e) * (L / M_)

            def F_(u, v):
                x = v * M_
                i = min(M_ - 1, int(x))
                o = pts[i].lerp(pts[i + 1], x - i)
                o = Vector((o.x, o.y, max(o.z, -.012 if math.hypot(o.x, o.y) > .115 else o.z)))
                tg = (pts[i + 1] - pts[i]).normalized()
                nr = sid.cross(tg)
                nr = nr if nr.z > 0 else -nr
                return o + sid * ((u - .5) * w) + nr * (abs(u - .5) * w * .55 * (1 - .5 * v))
            if form.LOD:
                m_ = 5 if form.LOD == 1 else 3
            nat(F_, n_, m_, "vaxt", f"vaxt_amp{k}", mitt=mitt, mix=.4, vand=True)
        for i in range(nb):
            a = i * 2.39996 + q.random() * .4
            t = i / nb
            L = langd * (.62 + .5 * q.random()) * (1 - .25 * t)
            rem(Vector((.014 * cos(a), .014 * sin(a), z - .004)), a, L, .0205 * (.8 + .4 * q.random()), .75 + .65 * t + .15 * q.random(), 3 if i in (2, 9) else i % 3)
        for i in range(ungar if form.LOD < 2 else 0):                           # revor med småplantor över kanten
            a = (.35, 2.75, 1.5)[i] + .2 * q.random()
            e = Vector((.16 * cos(a), .09 * sin(a) + .02, z - .045 - .035 * i))
            stjalk((Vector((0, 0, z)), Vector((.09 * cos(a), .06 * sin(a), z + .14)), e), .0013, .001, "vaxt_ljusstjalk", 9, 4)
            for j in range(8 if form.LOD == 0 else 5):
                rem(e, j * 2.4, .05 + .025 * q.random(), .0075, .9 - .1 * j, j % 3, 2, 4)


def saintpaulia(kr="kruka_creme", r=.058, h=.078, nb=22, nf=11, s=1.):
    q = form.MOD.rnd
    with at(s=s):
        z = kruka(r, h, kr, False)
        mitt = Vector((0, 0, z - .01))
        nb = nb if form.LOD == 0 else int(nb * (.8 if form.LOD == 1 else .6))
        for i in range(nb):                                                     # rosett: yttre blad ligger ut över kanten
            t = i / nb
            a = i * 2.39996 + .3 * (q.random() - .5)
            el = .12 + 1.0 * t
            Ls = .060 * (1 - .72 * t) + .006
            b = Vector((0, 0, z + .004 + .010 * t))
            e = b + rikt(a, el) * Ls
            if form.LOD < 2:
                stjalk((b, b.lerp(e, .5) + UP * .004, e), .0019, .0016, "vaxt_lila", 3, 4)
            blad(e, rikt(a, el - .30), UP + rikt(a, 0) * .1, .058 * (1 - .52 * t) * (.88 + .24 * q.random()), f"vaxt_vio{i % 2}", (.5, .035), .34, .02, q.random() * 6, 4, 5, mitt, v_=.13)
        nf = nf if form.LOD == 0 else nf * 2 // 3
        for i in range(nf):
            a = i * 2.39996 + .5
            R_ = .010 + .030 * math.sqrt(i / nf)
            e = Vector((R_ * cos(a), R_ * sin(a), z + .068 - .35 * R_ + .008 * q.random()))
            stjalk((Vector((0, 0, z + .008)), Vector((R_ * .3 * cos(a), R_ * .3 * sin(a), z + .045)), e), .0009, .0008, "vaxt_lila", 3, 3)
            n_ = (UP * 1.0 + rikt(a, 0) * (.35 + 14 * R_)).normalized()
            blad(e, n_.cross(rikt(a + 1.2 + q.random(), 0)), n_, .029 * (.85 + .3 * q.random()), f"vaxt_viob{i % 2}", (.5, .46), -.35, .05, q.random() * 6, 4, 4, mitt, mix=.25)


def skiva(P, ruta, mat="kruka", uv=(0, 0, 1, 1), dela=1):
    """Plan fyrkant: nere vänster, nere höger, uppe höger, uppe vänster sett framifrån."""
    a, b, c, d = form.R[ruta]
    form.R["_s"] = [a + uv[0] * (c - a), b + uv[1] * (d - b), a + uv[2] * (c - a), b + uv[3] * (d - b)]
    P = [Vector(p) for p in P]
    nat(lambda u, v: P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v), dela, 1, mat, "_s")


def kartong(q, lapp, hojd=.098):
    """Avklippt mjölkkartong 7 x 7 cm med ojämn klippkant, jord och namnlapp på träpinne."""
    b, i_, t = .0355, .0335, .010
    H = [hojd + .006 * (q.random() - .5) for _ in range(4)]
    K_ = [(b, b), (-b, b), (-b, -b), (b, -b)]
    I_ = [(i_, i_), (-i_, i_), (-i_, -i_), (i_, -i_)]
    v0 = hojd / .195
    # rundade hörn: 4 sidor med 4 mm radie
    r = .004
    for s in range(4):
        (x0, y0), (x1, y1) = K_[s], K_[(s + 1) % 4]
        dx, dy = (x1 - x0) / (2 * b), (y1 - y0) / (2 * b)
        h0, h1 = H[s], H[(s + 1) % 4]
        p0, p1 = (x0 + dx * r, y0 + dy * r), (x1 - dx * r, y1 - dy * r)
        skiva([(p0[0], p0[1], 0), (p1[0], p1[1], 0), (p1[0], p1[1], h1), (p0[0], p0[1], h0)], "kruka_kartong", uv=(s / 4 + .01, .0, (s + 1) / 4 - .01, v0))
        (x2, y2) = K_[(s + 2) % 4]
        ex, ey = (x2 - x1) / (2 * b), (y2 - y1) / (2 * b)
        a_, c_ = Vector((x1 - dx * r, y1 - dy * r)), Vector((x1 + ex * r, y1 + ey * r))
        m_ = Vector((x1, y1)) * .5 + (a_ + c_) * .25
        A3 = [a_, m_, c_]
        for u, w in zip(A3, A3[1:]):
            skiva([(u.x, u.y, 0), (w.x, w.y, 0), (w.x, w.y, h1), (u.x, u.y, h1)], "kruka_kartong", uv=((s + 1) / 4 - .01, 0, (s + 1) / 4 - .004, v0))
        (a0, b0), (a1, b1) = I_[s], I_[(s + 1) % 4]
        skiva([(a0, b0, hojd - .03), (a1, b1, hojd - .03), (a1, b1, h1), (a0, b0, h0)], "kruka_bomull", uv=(0, 0, .3, .3))
        skiva([(a0, b0, h0), (a1, b1, h1), (x1 - dx * r * .3, y1, h1), (x0, y0, h0)], "kruka_bomull", uv=(0, 0, .3, .05))
    zj = hojd - t
    platt(lambda u, v: Vector((max(-i_, min(i_, i_ * 1.42 * (1 - v) * cos(2 * pi * u))), max(-i_, min(i_, i_ * 1.42 * (1 - v) * sin(2 * pi * u))), zj + .005 * v)), 16 if form.LOD == 0 else 8, 2, "kruka_jord", i_)
    kol(-b, b, -b, b, 0, hojd, "wood")
    pinne(q, zj, lapp, -.018, .020)
    return zj + .003


def pinne(q, z, lapp, x, y, h=.045):
    with at(x, y, z, rz=180 + 8 * (q.random() - .5), rx=-9, ry=6 * (q.random() - .5)):
        w = .0045
        for s in (1, -1):
            skiva([(-w * s, -.0011 * s, -.004), (w * s, -.0011 * s, -.004), (w * s, -.0011 * s, h + .012), (-w * s, -.0011 * s, h + .012)], "kruka_pinne", uv=(0, .1, .1, .9))
        skiva([(-w, .0011, -.004), (-w, -.0011, -.004), (-w, -.0011, h + .012), (-w, .0011, h + .012)], "kruka_pinne", uv=(0, .1, .02, .9))
        skiva([(w, -.0011, -.004), (w, .0011, -.004), (w, .0011, h + .012), (w, -.0011, h + .012)], "kruka_pinne", uv=(0, .1, .02, .9))
        B, H_ = .023, .0086
        skiva([(-B, -.0022, h - H_), (B, -.0022, h - H_), (B, -.0022, h + H_), (-B, -.0022, h + H_)], f"kruka_lapp{lapp}")
        skiva([(B, -.0016, h - H_), (-B, -.0016, h - H_), (-B, -.0016, h + H_), (B, -.0016, h + H_)], "kruka_bomull", uv=(0, 0, .2, .2))


def groda(q, z, x, y, H, par, sta=0.):
    """Solrosplanta: ljus stjälk, två hjärtblad och par av riktiga blad. sta > 0: slokar."""
    a0 = q.random() * 6
    l = Vector((.35 * (q.random() - .5) * H, -.22 * H, 0))                      # sträcker sig mot rutan
    p0, p2 = Vector((x, y, z - .004)), Vector((x, y, z + H)) + l
    p2.y = max(p2.y, -.09)
    B = stjalk((p0, Vector((x, y, z + H * .6)), p2), .0021, .0016, "vaxt_ljusstjalk", 7, 6)
    mitt = Vector((x, y, z + H * .4))
    for i in range(2):                                                          # hjärtblad
        a = a0 + pi * i
        b = B(.55)
        blad(b, rikt(a, .25 - sta), UP, .034 * (.9 + .2 * q.random()), "vaxt_hjart", (.5, .03), .2, 0, 0, 3, 4, mitt, hang=.3)
    for k in range(par):
        t = .80 + .20 * k / max(1, par - 1) if par > 1 else 1.
        for i in range(2):
            a = a0 + pi / 2 * (k + 1) + pi * i + .2 * (q.random() - .5)
            b = B(t)
            e = b + rikt(a, .45 - sta) * (.016 - .006 * k)
            if form.LOD < 2:
                stjalk((b, b.lerp(e, .5) + UP * .002, e), .001, .0009, "vaxt_ljusstjalk", 2, 3)
            blad(e, rikt(a, .30 + .25 * k - sta * 1.6), UP + rikt(a, 0) * .15, (.060 - .017 * k) * (.88 + .22 * q.random()), "vaxt_sol", (.47, .06), .42, .02, q.random() * 6, 4, 5, mitt, hang=.35 + sta, v_=.12)


def solros(lappar=(0,), hojder=((.13, 2),), sta=()):
    q = form.MOD.rnd
    n = len(lappar)
    for i, (lp, (H, par)) in enumerate(zip(lappar, hojder)):
        with at((i - (n - 1) / 2) * .084, .004 * (i % 2), 0, rz=(4, -7, 9)[i % 3]):
            z = kartong(q, lp)
            groda(q, z, .006, -.004, H, par, .55 if i in sta else 0.)
            if i % 2 == 0:
                groda(q, z, -.012, -.014, H * .55, 1)


def krasse(s=1.):
    """Krasse på bomull i en plåtform med namnlapp."""
    q = form.MOD.rnd
    w, d, h = .105, .062, .030
    n = 32 if form.LOD == 0 else 16
    ov = lambda k, z: lambda t: Vector((math.copysign(abs(cos(t)) ** .35, cos(t)) * w * k, math.copysign(abs(sin(t)) ** .35, sin(t)) * d * k, z))
    L = [ov(.88, 0), ov(.90, .002), ov(1, h - .001), ov(1.03, h), ov(1.03, h + .002), ov(.985, h + .001), ov(.96, h - .012)]
    for i, (a, b) in enumerate(zip(L, L[1:])):
        k0, k1 = ((0, .06), (.06, .75), (.75, .80), (.80, .86), (.86, .92), (.92, 1))[i]
        a_, b_, c_, d_ = form.R["kruka_bla"]
        form.R["_t"] = [a_, b_ + k0 * (d_ - b_), c_, b_ + k1 * (d_ - b_)]
        nat(lambda u, v: a(2 * pi * u).lerp(b(2 * pi * u), v), n, 1, "kruka", "_t", True)
    f = q.random() * 6
    form.R["_t"] = form.R["kruka_bomull"]
    nat(lambda u, v: ov((1 - v) * .97, h - .011 + .006 * v + (.0016 * sin(u * 2 * pi * 5 + f) * sin(v * pi)))(2 * pi * u), n, 3, "kruka", "_t", True)
    kol(-w, w, -d, d, 0, h, "wood")
    mitt = Vector((0, 0, h - .02))
    N_ = {0: 46, 1: 26, 2: 12}[form.LOD]
    for i in range(N_):
        r, a = math.sqrt((i + .5) / N_), i * 2.39996
        x, y = r * cos(a) * w * .84, r * sin(a) * d * .80
        if y > d * .35 and abs(x) < .034:                                       # plats för lappen
            continue
        a2 = q.random() * 6.3
        L_ = .040 * (.85 + .35 * q.random()) * (1.1 - .25 * r)
        lu = Vector((x * 2.2, y * 2.2 - .10, 1)).normalized()
        blad(Vector((x, y, h - .010)), lu, rikt(a2, .15), L_, "vaxt_krasse", (.5, .03), .10, .02, a2, 2, 2, mitt, mix=.6)
    pinne(q, h - .008, 6, 0, d * .55, .036)


VAXT = {"Pelargon_01": (pelargon,), "Pelargon_02": (pelargon, "rosa", "kruka_sol", .072, .105, 38, 2, .94), "Ampellilja_01": (ampel,), "Ampellilja_02": (ampel, "kruka_bla", .062, .088, 26, False, .21, 1., 0),
        "Saintpaulia_01": (saintpaulia,), "Saintpaulia_02": (saintpaulia, "kruka_prick", .060, .080, 19, 6), "Solros_01": (solros, (3, 0, 4), ((.125, 2), (.085, 1), (.15, 3))), "Solros_02": (solros, (1, 5), ((.10, 1), (.14, 2)), (0,)),
        "Krasse_01": (krasse,)}


def grasmatta(tat=62, hog=.050):
    """Låga strån på en ruta, 4,2 x 4,2 m. Klumpvis tätt, aldrig i rader. Rötterna 1,5 cm under marken."""
    q = random.Random(int(tat))
    N_ = int(17.6 * tat * {0: 1, 1: .45, 2: .16}[form.LOD])
    br = {0: 1, 1: 1.45, 2: 2.3}[form.LOD]
    fas = [(q.uniform(.8, 2.6), q.uniform(.8, 2.6), q.random() * 6.3) for _ in range(5)]
    i = 0
    while i < N_:
        x, y = q.uniform(-2.08, 2.08), q.uniform(-2.08, 2.08)
        t = sum(sin(a * x + b * y + c) for a, b, c in fas) / 5
        if q.random() > .62 + t * (.5 if tat > 40 else .95):
            continue
        i += 1
        v, h, w = q.random() * 6.3, hog * q.uniform(.7, 1.25), .085 * br * q.uniform(.8, 1.2)
        d, f = Vector((cos(v), sin(v), 0)), Vector((-sin(v), cos(v), 0)) * q.uniform(-.018, .018)
        nat(lambda s, u: Vector((x, y, -.015)) + d * (s - .5) * w + (Vector((0, 0, h + .015)) + f) * u, 1, 1, "gras", f"gras_{q.randrange(8)}", mitt=Vector((x, y, -1)), mix=1.)


VAXT["Grasmatta_01"], VAXT["Grasmatta_02"] = (grasmatta,), (grasmatta, 20, .040)
