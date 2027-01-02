r"""Skyltseriens modeller: märke av plåt, skenor och klammer bak, förzinkad stolpe med lock i betongfundament.

    blender.exe -b --factory-startup --python tools\skyltar\modell.py -- <fbx-mapp> <mats.json> <ut.json> [namn...]
Origo i marknivå vid stolpen, framsidan mot +Z, +X åt vänster framifrån: samma läge som skyltarna de ersätter."""
import importlib.util, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "smaobjekt")]
import serie as D  # noqa: E402
SP = importlib.util.spec_from_file_location("bygg", HERE.parent / "smaobjekt" / "modell.py")        # byggsatsen heter också modell.py
mo = importlib.util.module_from_spec(SP)
SP.loader.exec_module(mo)
M, ALL, L0, L01, GM, sin, cos, pi, mid = mo.M, mo.ALL, mo.L0, mo.L01, mo.GM, mo.sin, mo.cos, mo.pi, mo.mid
MAT = "Vagskylt"
R = .030                                                                    # stolpens radie
FRAM, BAK = .0560, .0535                                                    # plåtens fram- och baksida i z
UNDER = 1.60                                                                # märkets underkant över marken (föreskriften: 1,0 till 2,0 m)
SEG = {"rund": (72, 40, 20), "horn": (7, 4, 2)}


def px(r, x, y):
    """Pixel i texturen -> UV."""
    return ((r[0] + x) / D.W, 1 - (r[1] + y) / D.H)


def st(u, v, r=D.STAL):
    """Ruta för stål, betong eller svart: meter -> UV inom rutan. 1 m = hela bredden av stålet."""
    k = D.STAL[2] / 1.45
    return px(r, 6 + (u * k) % max(1, r[2] - 12), 6 + (v * k) % max(1, r[3] - 12))


def kontur(form, m, l):
    """Märkets kontur moturs sett framifrån, (höger, upp) från märkets mitt, i enheten 500 = bredden. m = (bredd, höjd)."""
    n = SEG["horn"][l]
    if form == "rund":
        k = SEG["rund"][l]
        return [(250 * cos(2 * pi * i / k), 250 * sin(2 * pi * i / k)) for i in range(k)]
    if form == "atta":
        return [(250 / cos(pi / 8) * cos(pi / 8 + i * pi / 4), 250 / cos(pi / 8) * sin(pi / 8 + i * pi / 4)) for i in range(8)]
    if form in ("skylt", "romb"):                                            # romben är en kvadrat som vrids 45 grader i plat()
        r = D.HORN * (.6 if m[0] > 1 else 1) if form == "skylt" else 14
        b, h = 250 - r, 250 * m[1] / m[0] - r
        H, v0 = [(b, h), (-b, h), (-b, -h), (b, -h)], 0
    elif form == "fyrkant":
        H, r, v0 = [(228, 228), (-228, 228), (-228, -228), (228, -228)], 22, 0
    else:
        H, r, v0 = [(0, 153), (-209, -210), (209, -210)], 40, 30
        if form == "triangel_ner":
            H, v0 = [(0, -210), (209, 153), (-209, 153)], 210
    sp = 360 / len(H)
    a0 = 0 if len(H) == 4 else 30 if form == "triangel" else 210
    return [(x + r * cos(math.radians(a0 + sp * (i + j / n))), y + r * sin(math.radians(a0 + sp * (i + j / n)))) for i, (x, y) in enumerate(H) for j in range(n + 1)]


def om_namn(namn):
    """form, (bredd, höjd), material för framsidan, UV-funktion för (höger, upp) i enheten 500 = bredden."""
    if namn in D.SERIE:
        form, b, rx, ry, s = D.SERIE[namn]
        mat, h, w = MAT, b, s
    else:
        form, b, h, T, (rx, ry, w, _) = D.FLER[namn]
        mat = f"{MAT}_{T}"
    k = (w - 2 * D.MARG) / 500
    return form, (b, h), mat, lambda x, y: px((rx, ry), (250 + x) * k + D.MARG, (250 * h / b - y) * k + D.MARG)


def vrid(form, K):
    """Romben står på hörn: kvadraten vriden 45 grader moturs framifrån, så att strecket går snett uppåt höger."""
    q = math.sqrt(.5)
    return [((x - y) * q, (x + y) * q) for x, y in K] if form == "romb" else K


def plat(m, namn, cy, ruin=False):
    """Plåten: framsidan med sitt märke, baksidan i aluminium, tunn kant."""
    form, matt, mat, uv = om_namn(namn)
    k = matt[0] / 500
    for l in ALL:
        K0 = kontur(form, matt, l)
        K = vrid(form, K0)
        P = lambda z: [(-x * k, cy + y * k, z) for x, y in K]                 # höger framifrån är -X
        m.face(P(FRAM), [uv(x, y) for x, y in K0], (0, 0, 1), mat, (l,))
        m.face(P(BAK), [stb(x * k, y * k) for x, y in K], (0, 0, -1), MAT, (l,))
        if l < 2:
            for (a, b), (c, d) in zip(K, K[1:] + K[:1]):
                nx, ny = d - b, a - c
                L = math.hypot(nx, ny)
                if L < 1e-6:
                    continue
                m.face([(-a * k, cy + b * k, BAK), (-c * k, cy + d * k, BAK), (-c * k, cy + d * k, FRAM), (-a * k, cy + b * k, FRAM)], [st(0, 0), st(.02, 0), st(.02, .003), st(0, .003)], (-nx / L, ny / L, 0), MAT, (l,))
    K = vrid(form, kontur(form, matt, 2))
    A, C = [[(-x * k, cy + y * k, z) for x, y in K] for z in (BAK - .008, FRAM)]
    m.col.append(([A, C] + [[A[i], A[(i + 1) % len(A)], C[(i + 1) % len(A)], C[i]] for i in range(len(A))], mid(A + C), GM["metal"]))


def stb(u, v):
    """Baksidan: mitt i plåtens ruta, samma skala åt båda håll."""
    return px(D.BAKSIDA, D.BAKSIDA[2] / 2 + u * 530, D.BAKSIDA[3] / 2 - v * 530)             # räcker till 1,9 x 0,95 m


def lada(m, x0, x1, y0, y1, z0, z1, lods, ruta=D.STAL):
    n0 = len(m.f)
    m.box(x0, x1, y0, y1, z0, z1, MAT, lods, None)
    om(m, n0, ruta)


def om(m, n0, ruta):
    """Lägger om UV på nya ytor till en bit av rutan (hela ytan i ett stycke, aldrig över kanten)."""
    for i in range(n0, len(m.f)):
        P, U, n, mt, l, sm = m.f[i]
        ax = max(range(3), key=lambda j: abs(n[j]))
        a, b = ((2, 1), (0, 2), (0, 1))[ax]
        u0, v0 = min(p[a] for p in P), min(p[b] for p in P)
        k = D.STAL[2] / 1.45
        du, dv = (max(p[q] for p in P) - o for q, o in ((a, u0), (b, v0)))
        sk = min(k, (ruta[2] - 12) / max(du, 1e-6), (ruta[3] - 12) / max(dv, 1e-6))
        ox = (abs(u0 * 977 + v0 * 311 + n[0] * 53) % 1) * (ruta[2] - 12 - du * sk)
        m.f[i] = (P, [px(ruta, 6 + ox + (p[a] - u0) * sk, 6 + (p[b] - v0) * sk) for p in P], n, mt, l, sm)


def svarv(m, prof, ruta, seg, lods=ALL, x=0., z=0., caps=True, axel="y", at=None):
    """Svarvad kropp. Varje varv får en hel bredd av rutan, höjden läggs längs rutan."""
    n0 = len(m.f)
    m.lathe(prof, MAT, seg, axel, at or (x, 0, z), lods, None, None, caps)
    H = max(1e-3, prof[-1][1] - prof[0][1])
    for i in range(n0, len(m.f)):
        P, U, n, mt, l, sm = m.f[i]
        if sm is None:
            m.f[i] = (P, [px(ruta, ruta[2] / 2 + (p[0] - (at or (x, 0, z))[0]) * 500, ruta[3] / 2 + (p[2 if axel == "y" else 1] - (at or (x, 0, z))[2 if axel == "y" else 1]) * 500) for p in P], n, mt, l, sm)
            continue
        ut = []
        v = [q[0] for q in U]
        for (u, _), p in zip(U, P):
            h = (p["xyz".index(axel)] - (at or (x, 0, z))["xyz".index(axel)] - prof[0][1]) / H
            rm = max(q[0] for q in prof)
            f = u * mo.TILE / rm / (2 * pi)                                   # 0..1 runt om
            ut.append(px(ruta, 6 + h * (ruta[2] - 12), 6 + abs(2 * f - 1) * (ruta[3] - 12)))        # speglat: ingen skarv
        m.f[i] = (P, ut, n, mt, l, sm)


def fundament(m):
    """Betongrör i marken: 1,5 cm syns. Skiljer stolpen från gräset."""
    svarv(m, [(.105, -.62), (.105, .008), (.098, .015), (.0305, .020)], D.BETONG, (24, 14, 8), caps=False)


def stolpe(m, topp, fot=-.55):
    svarv(m, [(R, fot), (R, topp)], D.STAL, (20, 12, 6), caps=False)
    svarv(m, [(R + .002, topp - .022), (R + .002, topp + .002), (R - .004, topp + .007), (0, topp + .008)], D.SVART, (20, 12, 6), L01, caps=False)
    svarv(m, [(R, topp), (0, topp + .004)], D.SVART, (20, 12, 6), (2,), caps=False)
    P = [[(.031 * cos(2 * pi * i / 8), y, .031 * sin(2 * pi * i / 8)) for i in range(8)] for y in (-.45, topp)]
    m.col.append((P + [[P[0][i], P[0][(i + 1) % 8], P[1][(i + 1) % 8], P[1][i]] for i in range(8)], mid(P[0] + P[1]), GM["metal"]))


def faste(m, y, b):
    """Skena på plåtens baksida och en klammer runt stolpen med två skruvar."""
    lada(m, -b / 2, b / 2, y - .018, y + .018, BAK - .0045, BAK, L01)            # skenans fläns mot plåten
    lada(m, -b / 2, b / 2, y - .018, y - .0145, .0345, BAK - .0045, L01)
    lada(m, -b / 2, b / 2, y + .0145, y + .018, .0345, BAK - .0045, L01)
    svarv(m, [(R, y - .0125), (R + .0035, y - .0125), (R + .0035, y + .0125), (R, y + .0125)], D.STAL, (20, 12, 6), L01, caps=False)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (R + .001), sx * (R + .024)))
        lada(m, x0, x1, y - .0125, y + .0125, -.004, .0, L01)                  # klammerns öra
        lada(m, x0, x1, y - .0125, y + .0125, .004, .008, L01)
        c = sx * (R + .0145)
        svarv(m, [(.0042, -.016), (.0042, BAK - .006)], D.STAL, (8, 6, 4), L0, axel="z", at=(c, y, 0), caps=True)
        svarv(m, [(.0075, -.0095), (.0075, -.004)], D.STAL, (6, 6, 6), L0, axel="z", at=(c, y, 0), caps=True)


def skylt(namn):
    form, matt, *_ = om_namn(namn)
    k = matt[0] / 500
    K = vrid(form, kontur(form, matt, 0))
    lag, hog = min(y for _, y in K) * k, max(y for _, y in K) * k
    cy = UNDER - lag
    lagt = form == "skylt" and matt[1] < .35                                # låg skylt: stolpen når nästan upp till kanten, så att klammern får plats
    topp = cy + hog - (.018 if lagt else .05)
    m = M("Vagskylt_" + namn)
    plat(m, namn, cy)
    y = min(.19, matt[1] / 2 - (.055 if lagt else .1)) if form == "skylt" else .13 if form == "romb" else 0
    lagen = (-y, y) if y else {"rund": (-.17, .17), "fyrkant": (-.19, .19), "atta": (-.25, .25), "triangel": (-.28, .06), "triangel_ner": (-.10, .22)}[form]
    for x in ((-.38, .38) if matt[0] > 1 else (0,)):                          # tätortsskylten är bred och står på två stolpar
        f0, c0 = len(m.f), len(m.col)
        fundament(m)
        stolpe(m, topp)
        for y in lagen:
            bredd = bredd_vid(K, y / k) * k                                  # skenan slutar innanför plåtens kant
            faste(m, cy + y, .36 if x else min(.56, bredd - .08))
        if x:
            m.f[f0:] = [([(p[0] + x, *p[1:]) for p in P], U, n, *rest) for P, U, n, *rest in m.f[f0:]]
            m.col[c0:] = [([[(p[0] + x, *p[1:]) for p in Y] for Y in Ys], (c[0] + x, *c[1:]), g) for Ys, c, g in m.col[c0:]]
    m.build()


def bredd_vid(K, y):
    """Plåtens smalaste bredd vid skenans över- och underkant."""
    ut = 1e9
    for h in (y - 18, y + 18):
        X = [a + (c - a) * (h - b) / (d - b) for (a, b), (c, d) in zip(K, K[1:] + K[:1]) if (b - h) * (d - h) < 0]
        ut = min(ut, max(X) - min(X)) if len(X) > 1 else ut
    return ut


def kryss():
    """Kryssmärke vid järnväg: två armar 1,35 x 0,20 i 60 grader, gult utåt och rött inåt, mot ett nav av plåt."""
    _, langd, bredd, ruta = D.KRYSS
    m = M("Vagskylt_Kryssmarke")
    fundament(m)
    cy = 2.15
    topp = cy + .30
    stolpe(m, topp)
    r0, r1 = .1745, langd / 2
    for v, gul in ((30, 1), (150, -1), (210, -1), (330, 1)):                 # grader moturs sett framifrån
        a = math.radians(v)
        d, t = (cos(a), sin(a)), (-sin(a), cos(a))                          # utåt och tvärs (höger, upp)
        upp = 1 if t[1] > 0 else -1                                         # tvärs räknat uppåt
        gult = 1 if sin(a) > 0 else -1                                      # gult uppåt i de övre armarna, nedåt i de nedre
        H = [(r0, -bredd / 2), (r1, -bredd / 2), (r1, bredd / 2), (r0, bredd / 2)]
        Q = [(d[0] * p + t[0] * upp * q, d[1] * p + t[1] * upp * q) for p, q in H]
        w, h = ruta[2], ruta[3]
        U = [px(ruta, (4 + (p - r0) / (r1 - r0) * (w / 2 - 8)) + (w / 2 if v in (150, 330) else 0), h / 2 - q * gult / (bredd / 2) * (h / 2 - 3)) for p, q in H]
        m.face([(-x, cy + y, FRAM) for x, y in Q], U, (0, 0, 1), MAT)
        m.face([(-x, cy + y, BAK) for x, y in Q], [stb(x, y) for x, y in Q], (0, 0, -1), MAT)
        for i in range(4):
            (x, y), (x2, y2) = Q[i], Q[(i + 1) % 4]
            nx, ny = y2 - y, x - x2
            c = [(sum(q[j] for q in Q) / 4) for j in (0, 1)]
            if nx * ((x + x2) / 2 - c[0]) + ny * ((y + y2) / 2 - c[1]) < 0:
                nx, ny = -nx, -ny
            L = math.hypot(nx, ny)
            m.face([(-x, cy + y, BAK), (-x2, cy + y2, BAK), (-x2, cy + y2, FRAM), (-x, cy + y, FRAM)], [st(0, 0), st(.1, 0), st(.1, .003), st(0, .003)], (-nx / L, ny / L, 0), MAT, L01)
        A, C = [[(-x, cy + y, z) for x, y in Q] for z in (BAK - .01, FRAM)]
        m.col.append(([A, C] + [[A[i], A[(i + 1) % 4], C[(i + 1) % 4], C[i]] for i in range(4)], mid(A + C), GM["metal"]))
    z0, z1 = BAK - .006, BAK - .0005                                          # navet bakom armarna
    N = [(-.20, -.05), (-.14, -.185), (.14, -.185), (.20, -.05), (.20, .05), (.14, .185), (-.14, .185), (-.20, .05)]
    for z, sg in ((z1, 1), (z0, -1)):
        m.face([(-x, cy + y, z) for x, y in N], [stb(x, y) for x, y in N], (0, 0, sg), MAT)
    for (x, y), (x2, y2) in zip(N, N[1:] + N[:1]):
        nx, ny = y2 - y, x - x2
        L = math.hypot(nx, ny)
        m.face([(-x, cy + y, z0), (-x2, cy + y2, z0), (-x2, cy + y2, z1), (-x, cy + y, z1)], [st(0, 0), st(.1, 0), st(.1, .003), st(0, .003)], (-nx / L, ny / L, 0), MAT, L01)
    for v in (30, 150, 210, 330):                                             # två skruvar per arm genom navet
        a = math.radians(v)
        for q in (-.055, .055):
            x, y = .198 * cos(a) - q * sin(a), .198 * sin(a) + q * cos(a)
            svarv(m, [(.0085, FRAM - .0005), (.0085, FRAM + .004), (.006, FRAM + .0055)], D.STAL, (8, 6, 4), L0, axel="z", at=(-x, cy + y, 0), caps=True)
    for y in (-.10, .10):
        faste_nav(m, cy + y, z0)
    m.build()


def faste_nav(m, y, z):
    svarv(m, [(R, y - .015), (R + .0035, y - .015), (R + .0035, y + .015), (R, y + .015)], D.STAL, (20, 12, 6), L01, caps=False)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (R + .001), sx * (R + .026)))
        lada(m, x0, x1, y - .015, y + .015, -.004, .001, L01)
        svarv(m, [(.0045, -.016), (.0045, z)], D.STAL, (8, 6, 4), L0, axel="z", at=(sx * (R + .0155), y, 0), caps=True)
        svarv(m, [(.008, -.010), (.008, -.004)], D.STAL, (6, 6, 6), L0, axel="z", at=(sx * (R + .0155), y, 0), caps=True)


if __name__ == "__main__":
    vill = sys.argv[sys.argv.index("--") + 4:]
    for n in [*D.SERIE, *D.FLER]:
        if not vill or n in vill:
            skylt(n)
    if not vill or "Kryssmarke" in vill:
        kryss()
    mo.spara()
