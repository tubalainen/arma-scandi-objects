"""Gemensamt slitage: tunna genomskinliga skikt ovanpå husens och dörrarnas ytor. Texturerna görs i tex_patina.py. Lokala koordinater: x, y = spelets z, z = höjd."""
import json, math, random
from pathlib import Path
import numpy as np
import form
from form import ruta, at
H = Path(__file__).resolve().parent; ROT = H.parents[1]; J = json.loads((H / "patina.json").read_text()); form.R.update({k: v for k, v in J.items() if len(v) == 4})


def las(namn, ref=None):
    """Spelets nät för en byggnad (eller ett av dess barn): trianglar i egna koordinater, normaler, ytans namn."""
    L = json.loads((ROT / f".tmp/nyahus/s_{namn}.json").read_text()); o = next(o for o in L if o.get("npz") and (o.get("ref") or "").split("/")[-1] == (ref or namn) + ".et"); d = np.load(o["npz"]); T = d["P"][d["F"]].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L_ = np.linalg.norm(n, axis=1)
    return T, n / np.maximum(L_, 1e-9)[:, None], L_ / 2, np.array([m[0] for m in json.loads(str(d["mats"]))])[d["M"]], d


def egen(fn, *x):
    """Ytorna i en av våra egna modeller, i samma form som las: funktionen körs mot ett tomt underlag och räknas inte in i huset."""
    M_ = form.MOD; form.MOD = type(M_)("prov"); form.MOD.slit = False; form.MOD.rnd = random.Random("egen"); form.MOD.nr = 0
    try: fn(*x); f_ = form.MOD.f + form.MOD.fardiga
    finally: form.MOD = M_
    T, N, S = [], [], []
    for f in f_:
        P = np.array(f[0], float)[:, :3]
        for i in range(1, len(P) - 1):
            t = P[[0, i, i + 1]]; n = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(n)
            if L < 1e-6: continue
            n = n / L; u = np.array(tuple(f[2])[:3], float); g = n if n @ u >= 0 else -n; T.append(t); N.append(g); S.append(f[3])
    T, N = np.array(T), np.array(N); return T, N, np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2, np.array(S), None


def klipp(Q, f):
    """Den del av månghörningen där f(p) >= 0 (f linjär)."""
    U = []
    for p, q in zip(Q, Q[1:] + Q[:1]):
        a, b = f(p), f(q)
        if a >= 0: U.append(p)
        if (a >= 0) != (b >= 0): t = a / (a - b); U.append(tuple(p[i] + (q[i] - p[i]) * t for i in range(3)))
    return U


def lagg(Q, uv, mat, n, e):
    """Månghörning i spelets koordinater, e meter utanför ytan."""
    P = [Q[0]]
    for p in Q[1:]:
        if math.dist(p, P[-1]) > .002: P.append(p)
    if len(P) > 2 and math.dist(P[0], P[-1]) <= .002: P.pop()
    for i in range(1, len(P) - 1):
        t = (P[0], P[i], P[i + 1]); a = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
        if np.linalg.norm(a) < 2e-4: continue
        ruta([(p[0] + n[0] * e, p[2] + n[2] * e, p[1] + n[1] * e) for p in t], [uv(p) for p in t], mat, (n[0], n[2], n[1]))


def vaggar(namn, slots, sort, mark, fas=0., bara=None, topp=True, fot=True, mitt=True, tri=None):
    """Väderslitage på fasaden: mitt = blekta och sotiga partier, fot = fukt och mossa, topp = sot och rinnspår under takfoten. mark(x, z) = markens eller sockelns överkant; bara(mitt, normal) väljer ytor."""
    if form.LOD > 2: return
    T, N, A, S, _ = tri or las(namn); q = np.isin(S, slots) & (np.abs(N[:, 1]) < .12) & (A > .0015); q &= np.array([bara is None or bara(t.mean(0), n) for t, n in zip(T, N)]) if bara else True; G = {}
    for i in np.flatnonzero(q): n = N[i]; G.setdefault((round(n[0], 1) + 0., round(n[2], 1) + 0., round(float(n @ T[i][0]) * 5)), []).append(i)
    for k in sorted(G):                                                                           # ojämna väggar: delar av samma vägg hålls ihop
        for g in [g for g in G if g[:2] == k[:2] and 0 < g[2] - k[2] < 2 and k in G]: G[k] += G.pop(g)
    band = lambda b: J[f"P{sort[:5] if sort[0] == 't' else sort[:4]}_{b}"]; m = "p" + sort; vf = lambda b, t: band(b)[0] + (band(b)[1] - band(b)[0]) * t
    for k, I in sorted(G.items()):
        n = N[I[0]]; h = np.array((n[2], 0, -n[0])); h /= np.linalg.norm(h); U = (T[I] @ h); Y = T[I][:, :, 1]
        if np.ptp(U) < .10: continue
        rnd = random.Random(str(k) + namn); du = fas + rnd.random() * 10
        def tak(u):
            """Väggens överkant vid u."""
            b = -99.
            for a, y in zip(U, Y):
                for i, j in ((0, 1), (1, 2), (2, 0)):
                    lo, hi = (i, j) if a[i] <= a[j] else (j, i)
                    if a[lo] - 1e-4 <= u <= a[hi] + 1e-4: b = max(b, y[lo] + (y[hi] - y[lo]) * (u - a[lo]) / (a[hi] - a[lo]) if a[hi] - a[lo] > 1e-5 else max(y[i], y[j]))
            return b
        n_ = max(1, round(np.ptp(U) / .5)); X = np.linspace(U.min(), U.max(), n_ + 1); K = [(tak(a + .004), tak(b - .004)) for a, b in zip(X, X[1:])] if topp else []; jamn = topp and max(max(v) for v in K) - min(min(v) for v in K) < .03
        for i in I:
            t = [tuple(p) for p in T[i]]; g = mark(*T[i].mean(0)[[0, 2]]); lo, hi = T[i][:, 1].min(), T[i][:, 1].max(); uu = lambda p: (p[0] * h[0] + p[2] * h[2] + du) / 10
            if mitt:
                for b in range(int((max(lo, g) - g) // 4), int((hi - g) // 4) + 1):
                    Q = klipp(t, lambda p: p[1] - g - b * 4); Q = klipp(Q, lambda p: g + b * 4 + 4 - p[1]) if len(Q) > 2 else Q
                    if len(Q) > 2: lagg(Q, lambda p: (uu(p), vf("mitt", (lambda t: 1 - t if b % 2 else t)((p[1] - g - b * 4) / 4)))      , m, n, .0025)                    # varannan ruta speglad: ingen skarv
            if fot and lo < g + 1.6 and hi > g:
                Q = klipp(t, lambda p: p[1] - g); Q = klipp(Q, lambda p: g + 1.6 - p[1]) if len(Q) > 2 else Q
                if len(Q) > 2: lagg(Q, lambda p: (uu(p) + .21, vf("fot", (p[1] - g) / 1.6)), m, n, .0045)
            if topp:
                a, b = (T[i] @ h).min(), (T[i] @ h).max()
                for x0, x1, (y0, y1) in [(X[0] - 1, X[-1] + 1, K[0])] if jamn else [(x0, x1, y) for x0, x1, y in zip(X, X[1:], K) if x1 > a and x0 < b]:
                    f = lambda p: y0 + (y1 - y0) * ((p[0] * h[0] + p[2] * h[2]) - x0) / (x1 - x0)
                    if hi < min(y0, y1) - 1.5: continue
                    Q = klipp(t, lambda p: p[0] * h[0] + p[2] * h[2] - x0); Q = klipp(Q, lambda p: x1 - p[0] * h[0] - p[2] * h[2]) if len(Q) > 2 else Q; Q = klipp(Q, lambda p: p[1] - f(p) + 1.5) if len(Q) > 2 else Q
                    if len(Q) > 2: lagg(Q, lambda p: (uu(p) + .63, vf("topp", min(1, max(0, 1 - (f(p) - p[1]) / 1.5)))), m, n, .0045)


MITT = [0., 0.]                                                                                   # det runda tornets mittaxel (x, z)


def _rund(n0):
    """Senaste ytans normaler läggs runt husets mittaxel, så att ett runt torn inte blir kantigt."""
    P, U, N, *r = form.MOD.fardiga.pop(); V = []
    for q in P: a = np.array((q[0] - MITT[0], 0., q[2] - MITT[1])); a /= max(np.linalg.norm(a), 1e-6); a = a * math.sqrt(max(0, 1 - n0[1] ** 2)) + np.array((0, n0[1], 0)); V.append(type(N)(a))
    form.MOD.fardiga.append((P, U, N, r[0], r[1], V))


def _band(t, z0, z1):
    Q = klipp([tuple(p) for p in t], lambda p: p[1] - z0); return klipp(Q, lambda p: z1 - p[1]) if len(Q) > 2 else Q


def malat(namn, slots, mat, z0, z1, e=.012, bara=None, skala=2., tri=None):
    """Målat fält på ett runt torn: spelets egna ytor mellan z0 och z1, e meter utanför, med fönsterhålen kvar."""
    T, N, A, S, _ = tri or las(namn)
    for t, n, s in zip(T, N, S):
        if s not in slots or n[0] * (t[:, 0].mean() - MITT[0]) + n[2] * (t[:, 2].mean() - MITT[1]) <= .3 or t[:, 1].max() < z0 or t[:, 1].min() > z1 or bara and not bara(t.mean(0), n): continue
        Q = _band(t, z0, z1)
        if len(Q) < 3: continue
        c = math.atan2(*(t.mean(0)[[0, 2]] - MITT)); R = math.hypot(*(t.mean(0)[[0, 2]] - MITT)); k = max(1, round(2 * math.pi * R / skala)); i = len(form.MOD.fardiga)
        def uv(p): d = math.atan2(p[0] - MITT[0], p[2] - MITT[1]) - c; d = (d + math.pi) % (2 * math.pi) - math.pi; return ((c + d) / (2 * math.pi) * k, p[1] / skala)
        lagg(Q, uv, mat, n, e); V = form.MOD.fardiga[i:]; del form.MOD.fardiga[i:]
        for f in V: form.MOD.fardiga.append(f); _rund(n)


def rund(namn, slots, sort, z0, zt, e=.0025, bara=None, fas=0., topp=(), tri=None):
    """Väderslitage runt ett torn från z0 till zt. topp = höjder där sot och rinnspår börjar, till exempel under balkongen."""
    if form.LOD > 2: return
    T, N, A, S, _ = tri or las(namn); m = "p" + sort; b_ = lambda b: J[f"P{sort[:5] if sort[0] == 't' else sort[:4]}_{b}"]; vf = lambda b, t: b_(b)[0] + (b_(b)[1] - b_(b)[0]) * max(.01, min(.99, t)); L = [(z0 + i * 4, z0 + i * 4 + 4, "mitt", i % 2, 0) for i in range(int((zt - z0) // 4) + 1)] + [(z0, z0 + 1.6, "fot", 0, .002)] + [(z - 1.5, z, "topp", 0, .002) for z in topp]
    for t, n, s in zip(T, N, S):
        if s not in slots or abs(n[1]) > .3 or n[0] * (t[:, 0].mean() - MITT[0]) + n[2] * (t[:, 2].mean() - MITT[1]) <= .3 or bara and not bara(t.mean(0), n): continue
        c = math.atan2(*(t.mean(0)[[0, 2]] - MITT)); k = max(1, round(2 * math.pi * math.hypot(*(t.mean(0)[[0, 2]] - MITT)) / 10))
        for a, b, x, sp, de in L:
            if t[:, 1].max() < a or t[:, 1].min() > min(b, zt): continue
            Q = _band(t, a, min(b, zt))
            if len(Q) < 3: continue
            def uv(p): d = math.atan2(p[0] - MITT[0], p[2] - MITT[1]) - c; d = (d + math.pi) % (2 * math.pi) - math.pi; h = (p[1] - a) / (b - a); return ((c + d) / (2 * math.pi) * k + fas + len(x) * .17, vf(x, 1 - h if sp else h))
            i = len(form.MOD.fardiga); lagg(Q, uv, m, n, e + de); V = form.MOD.fardiga[i:]; del form.MOD.fardiga[i:]
            for f in V: form.MOD.fardiga.append(f); _rund(n)


def plan(namn, slots, mat, bara, skala=4., ref=None, e=.003, fas=(0, 0), tri=None):
    """Smuts på golv, bjälklag och tak: ytor som vetter uppåt, texturen från ovan."""
    T, N, A, S, _ = tri or las(namn, ref)
    for t, n, a, s in zip(T, N, A, S):
        if (slots is None or s in slots) and n[1] > .5 and a > .002 and bara(t.mean(0), n): lagg([tuple(p) for p in t], lambda p: (p[0] / skala + fas[0], p[2] / skala + fas[1]), mat, n, e)


def runt(namn, ref=None, skala=2.6, minst=.010, e=.0025, slots=None, bara=None, tri=None):
    """Damm och smuts runt om på ett föremål, till exempel en transformator. Blir barn till föremålets prefab."""
    T, N, A, S, _ = tri or las(namn, ref)
    for t, n, a, s in zip(T, N, A, S):
        if a < minst * (1 if form.LOD == 0 else 3) or n[1] < -.5 and not bara or slots and s not in slots or bara and not bara(t.mean(0), n): continue
        i, j = ((2, 1), (0, 2), (0, 1))[int(np.abs(n).argmax())]; lagg([tuple(p) for p in t], lambda p: (p[i] / skala, p[j] / skala), "pgolv", n, e)


def sockel(B, z0=-.4, sort="puts"):
    """Fukt och mossa på sockeln: (p, q, överkant, N) med ytan i p-q."""
    if form.LOD > 1: return
    b0, b1 = J[f"P{sort}_fot"]
    for i, (p, q, z1, N) in enumerate(B):
        L = math.dist(p, q); u = i * .31; v = lambda z: b0 + (b1 - b0) * max(.02, min(.98, (z + .10) / 1.6)); e = .003
        for a, b in ((z0, .0), (.0, z1)): ruta([(p[0] + N[0] * e, p[1] + N[1] * e, a), (q[0] + N[0] * e, q[1] + N[1] * e, a), (q[0] + N[0] * e, q[1] + N[1] * e, b), (p[0] + N[0] * e, p[1] + N[1] * e, b)], [(u, v(a)), (u + L / 10, v(a)), (u + L / 10, v(b)), (u, v(b))], "p" + sort, (*N, 0))


def dorr(namn, ref, i=0, b=1.3, h=2.4, vag=1):
    """Dörrblad: solblekt, smutsigt nertill och nött vid handtaget, på båda sidor. Blir barn till dörrbladets prefab och följer med när den öppnas. vag = -1: gångjärnen i x = b."""
    T, N, A, S, d = las(namn, ref); _, w = np.unique(d["P"].round(3), axis=0, return_inverse=True); w = w.ravel()[d["F"]]; far = list(range(w.max() + 1))
    def rot(a):
        while far[a] != a: far[a] = far[far[a]]; a = far[a]
        return a
    for x, y, z in w: far[rot(y)] = rot(x); far[rot(z)] = rot(x)
    g = np.array([rot(x) for x in w[:, 0]]); stor = {k for k in np.unique(g) if np.ptp(T[g == k].reshape(-1, 3), axis=0).max() > .34}; B = T[np.isin(g, list(stor))].reshape(-1, 3) if stor else T.reshape(-1, 3); x0, x1, y0, y1 = B[:, 0].min(), B[:, 0].max(), B[:, 1].min(), B[:, 1].max()
    for t, n, a, k in zip(T, N, A, g):
        if k in stor and abs(n[2]) > .55 and a > .0004: r = form.R[f"dorr{(i + (n[2] < 0)) % 3}"]; lagg([tuple(p) for p in t], lambda p: (r[0] + (r[2] - r[0]) * (max(0, min(1, (x1 - p[0]) / (x1 - x0))) if vag > 0 else max(0, min(1, (p[0] - x0) / (x1 - x0)))), r[1] + (r[3] - r[1]) * max(0, min(1, (p[1] - y0) / (y1 - y0)))), "pdekal", n, .003)


def portblad(tri, slots, i, b, h, grepp=1.16):
    """Stort portblad av egna ytor: samma blekning och smuts som dorr, med nötningen i grepphöjd. Gångjärnen i x = 0."""
    T, N, A, S, _ = tri
    for t, n, a, s in zip(T, N, A, S):
        if s not in slots or abs(n[2]) < .55 or a < .004: continue
        r = form.R[f"dorr{(i + (n[2] < 0)) % 3}"]; k = lambda y: .54 * y / grepp if y < grepp else .54 + .46 * (y - grepp) / (h - grepp)
        lagg([tuple(p) for p in t], lambda p: (r[0] + (r[2] - r[0]) * max(0, min(1, 1 - p[0] / b)), r[1] + (r[3] - r[1]) * max(0, min(1, k(p[1])))), "pdekal", n, .003)


def marke(n, x, z, w, h, y=.0065, vand=False):
    """Ett märke på en vägg i den lokala ramen (framsidan mot +y); z = mitten."""
    if form.LOD > 1: return
    a, b, c, d = form.R[n]; U = [(a, b), (c, b), (c, d), (a, d)]; U = [U[1], U[0], U[3], U[2]] if vand else U; ruta([(x + w / 2, y, z - h / 2), (x - w / 2, y, z - h / 2), (x - w / 2, y, z + h / 2), (x + w / 2, y, z + h / 2)], U, "pdekal", (0, 1, 0))


def rinn(i, x, z, h=.7, w=.24, y=.0065, sort="regn"):
    """Rinnmärke med överkanten i z."""
    marke(f"{sort}{i % (4 if sort == 'regn' else 2)}", x, z - h / 2, w, h, y, i % 3 == 0)


def flack(n, x, y, z, w, h, rz=0):
    """Ett märke på golvet."""
    if form.LOD > 1: return
    a, b, c, d = form.R[n]
    with at(x, y, z, rz=rz): ruta([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(a, b), (c, b), (c, d), (a, d)], "pdekal", (0, 0, 1))
