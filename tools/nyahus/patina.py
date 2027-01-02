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


STOD = [None]                                                                                     # väggarna som märkena ska ligga på


def stod(namn, *tri):
    """Väggarna under märkena: spelets hus (namn, eller None) och våra egna delar (från egen). Därefter klipps marke, rinn, flack och sockel där väggen tar slut."""
    from mathutils.bvhtree import BVHTree
    T = np.concatenate([*([las(namn)[0]] if namn else []), *[t[0] for t in tri]]); STOD[0] = BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist())


def _djup(x, y, z, n, ut=.03, langd=.075):
    """Hur långt innanför punkten ytan ligger längs n (lokal ram); None där det inte finns någon yta."""
    X = form.T[-1]; q = X @ form.Vector((x, y, z)); m = (X.to_3x3().normalized() @ form.Vector(n)); h = STOD[0].ray_cast((q.x + m.x * ut, q.z + m.z * ut, q.y + m.y * ut), (-m.x, -m.z, -m.y), langd); return None if h[0] is None else h[3] - ut


def _rutor(x0, x1, y0, y1, prov, steg=.05):
    """Den del av rektangeln som har yta under sig, som så få rektanglar som möjligt."""
    nx, ny = max(1, math.ceil((x1 - x0) / steg)), max(1, math.ceil((y1 - y0) / steg)); X, Y = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); i_ = lambda v, a, b: min(max(v, a + .002), b - .002)
    H_ = np.array([[prov(i_(x, x0, x1), i_(y, y0, y1)) is not None for x in X] for y in Y]); C = H_[:-1, :-1] & H_[1:, :-1] & H_[:-1, 1:] & H_[1:, 1:]; ut = []
    while C.any():
        j, i = np.argwhere(C)[0]; b = i
        while b < nx and C[j, b]: b += 1
        k = j
        while k < ny and C[k, i:b].all(): k += 1
        C[j:k, i:b] = False; ut.append((X[i], X[b], Y[j], Y[k]))
    return ut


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
    def rikt(n): v = round(math.atan2(n[0], n[2]) / math.radians(15)) % 24 * math.radians(15); return np.array((round(math.sin(v), 3) + 0., 0., round(math.cos(v), 3) + 0.))             # små ojämnheter i väggen får inte ge en egen bit av bilden
    for i in np.flatnonzero(q): n = rikt(N[i]); G.setdefault((n[0], n[2], round(float(n @ T[i].mean(0)) * 5)), []).append(i)
    for k in sorted(G):                                                                           # ojämna väggar: delar av samma vägg hålls ihop
        for g in [g for g in G if g[:2] == k[:2] and 0 < g[2] - k[2] < 2 and k in G]: G[k] += G.pop(g)
    band = lambda b: J[f"P{sort[:5] if sort[0] == 't' else sort[:4]}_{b}"]; m = "p" + sort; vf = lambda b, t: band(b)[0] + (band(b)[1] - band(b)[0]) * t
    for k, I in sorted(G.items()):
        n = rikt(N[I[0]]); h = np.array((n[2], 0, -n[0])); U = (T[I] @ h); Y = T[I][:, :, 1]
        if np.ptp(U) < .10: continue
        du = fas + math.degrees(math.atan2(n[0], n[2])) / 15 * 1.37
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
    T, N, A, S, _ = tri or las(namn); e += (0, .030, .060, .060)[form.LOD]          # spelets torn byter nivå på andra avstånd än vår modell: annars buktar dess yta ut genom färgen
    for t, n, s in zip(T, N, S):
        if s not in slots or n[0] * (t[:, 0].mean() - MITT[0]) + n[2] * (t[:, 2].mean() - MITT[1]) <= max(.3, .35 * math.hypot(t[:, 0].mean() - MITT[0], t[:, 2].mean() - MITT[1])) or t[:, 1].max() < z0 or t[:, 1].min() > z1 or bara and not bara(t.mean(0), n): continue
        Q = _band(t, z0, z1)
        if len(Q) < 3: continue
        c = math.atan2(*(t.mean(0)[[0, 2]] - MITT)); R = math.hypot(*(t.mean(0)[[0, 2]] - MITT)); k = max(1, round(2 * math.pi * R / skala)); i = len(form.MOD.fardiga)
        def uv(p): d = math.atan2(p[0] - MITT[0], p[2] - MITT[1]) - c; d = (d + math.pi) % (2 * math.pi) - math.pi; return ((c + d) / (2 * math.pi) * k, p[1] / skala)
        def ut(p): a = np.array((p[0] - MITT[0], p[2] - MITT[1])); a *= e * 1.08 / max(np.linalg.norm(a), 1e-6); return (p[0] + a[0], p[1], p[2] + a[1])                  # hörnen flyttas rakt ut från mittaxeln, lika för båda ytorna: annars blir det springor mellan fälten
        lagg([ut(p) for p in Q], uv, mat, n, 0); V = form.MOD.fardiga[i:]; del form.MOD.fardiga[i:]
        for f in V: form.MOD.fardiga.append(f); _rund(n)


def rund(namn, slots, sort, z0, zt, e=.0025, bara=None, fas=0., topp=(), tri=None, mork=(), lut=.3):
    """Väderslitage runt ett torn från z0 till zt. topp = höjder där sot och rinnspår börjar, till exempel under balkongen. mork = målade mörka band (från, till) utan blekta partier och lagningar."""
    if form.LOD > 2: return
    T, N, A, S, _ = tri or las(namn); m = "p" + sort; b_ = lambda b: J[f"P{sort[:5] if sort[0] == 't' else sort[:4]}_{b}"]; vf = lambda b, t: b_(b)[0] + (b_(b)[1] - b_(b)[0]) * max(.01, min(.99, t)); L = [(z0 + i * 4, z0 + i * 4 + 4, "mitt", i % 2, 0) for i in range(int((zt - z0) // 4) + 1)] + [(z0, z0 + 1.6, "fot", 0, .002)] + [(z - 1.5, z, "topp", 0, .002) for z in topp]
    for t, n, s in zip(T, N, S):
        if s not in slots or abs(n[1]) > lut or n[0] * (t[:, 0].mean() - MITT[0]) + n[2] * (t[:, 2].mean() - MITT[1]) <= .3 or bara and not bara(t.mean(0), n): continue
        c = math.atan2(*(t.mean(0)[[0, 2]] - MITT)); k = max(1, round(2 * math.pi * math.hypot(*(t.mean(0)[[0, 2]] - MITT)) / 10))
        for a, b, x, sp, de in L:
            if t[:, 1].max() < a or t[:, 1].min() > min(b, zt): continue
            D = [(a, min(b, zt))]
            for m0, m1 in mork if x == "mitt" else (): D = [(q0, q1) for u0, u1 in D for q0, q1 in ((u0, min(u1, m0)), (max(u0, m1), u1)) if q1 - q0 > .01]
            Q_ = [Q for Q in (_band(t, u0, u1) for u0, u1 in D) if len(Q) > 2]
            if not Q_: continue
            def uv(p): d = math.atan2(p[0] - MITT[0], p[2] - MITT[1]) - c; d = (d + math.pi) % (2 * math.pi) - math.pi; h = (p[1] - a) / (b - a); return ((c + d) / (2 * math.pi) * k + fas + len(x) * .17, vf(x, 1 - h if sp else h))
            i = len(form.MOD.fardiga); [lagg(Q, uv, m, n, e + de) for Q in Q_]; V = form.MOD.fardiga[i:]; del form.MOD.fardiga[i:]
            for f in V: form.MOD.fardiga.append(f); _rund(n)


def plan(namn, slots, mat, bara, skala=4., ref=None, e=.003, fas=(0, 0), tri=None, lut=.5):
    """Smuts på golv, bjälklag och tak: ytor som vetter uppåt, texturen från ovan."""
    T, N, A, S, _ = tri or las(namn, ref)
    for t, n, a, s in zip(T, N, A, S):
        if (slots is None or s in slots) and n[1] > lut and a > .002 and bara(t.mean(0), n): lagg([tuple(p) for p in t], lambda p: (p[0] / skala + fas[0], p[2] / skala + fas[1]), mat, n, e)


def runt(namn, ref=None, skala=2.6, minst=.010, e=.0025, slots=None, bara=None, tri=None, mat="pgolv"):
    """Damm och smuts runt om på ett föremål, till exempel en transformator. Blir barn till föremålets prefab."""
    T, N, A, S, _ = tri or las(namn, ref)
    for t, n, a, s in zip(T, N, A, S):
        if a < minst * (1 if form.LOD == 0 else 3) or n[1] < -.5 and not bara or slots and s not in slots or bara and not bara(t.mean(0), n): continue
        i, j = ((2, 1), (0, 2), (0, 1))[int(np.abs(n).argmax())]; lagg([tuple(p) for p in t], lambda p: (p[i] / skala, p[j] / skala), mat, n, e)


def sockel(B, z0=-.4, sort="puts"):
    """Fukt och mossa på sockeln: (p, q, överkant, N) med ytan i p-q. Med stod går den ut till hörnet, runt lister och fram till öppningarna, varje del på ytans eget djup."""
    if form.LOD > 1: return
    b0, b1 = J[f"P{sort}_fot"]; v = lambda z: b0 + (b1 - b0) * max(.02, min(.98, (z + .10) / 1.6)); e = .003
    def bitar(p, q, L, D, N, z):
        if not STOD[0]: return ((0., L, 0.),)
        S_ = np.arange(-.30, L + .301, .01); V = []
        for s in S_: d = _djup(p[0] + D[0] * s, p[1] + D[1] * s, z, (*N, 0), .10, .20); V.append(None if d is None or abs(d) > .09 else d)
        mitt = [k for k, s in enumerate(S_) if .1 * L < s < .9 * L]; k0, k1 = mitt[0], mitt[-1]
        while k0 > 0 and V[k0 - 1] is not None: k0 -= 1
        while k1 < len(V) - 1 and V[k1 + 1] is not None: k1 += 1
        G = []
        for k in range(k0, k1 + 1):
            if V[k] is None: continue
            if G and k == G[-1][1] + 1 and abs(V[k] - G[-1][2]) < .004: G[-1][1] = k
            else: G.append([k, k, V[k]])
        return tuple((round(float(S_[a]) - .003, 3), round(float(S_[b]) + .003, 3), round(d, 3)) for a, b, d in G if b > a)
    for i, (p, q, z1, N) in enumerate(B):
        L = math.dist(p, q); D = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); u = i * .31; n = max(1, round(z1 / .09)); Z = [z0] + [(z1 - .022) * k / n for k in range(n + 1)] + [z1]; R = []
        for a, b in zip(Z, Z[1:]):
            g = bitar(p, q, L, D, N, max(.03, (a + b) / 2))
            if R and R[-1][2] == g and a > 0 and b < z1: R[-1][1] = b
            else: R.append([a, b, g])
        for a, b, g in R:
            for s0, s1, d in g:
                m = (s0 + s1) / 2; k = [_djup(p[0] + D[0] * m, p[1] + D[1] * m, h, (*N, 0), .10, .20) if STOD[0] and b == z1 else d for h in (a, b - .004)]; k = [d if x is None or abs(x - d) > .07 else x for x in k]      # avfasad överkant
                f = lambda s, d: (p[0] + D[0] * s + N[0] * (e - d), p[1] + D[1] * s + N[1] * (e - d)); ruta([(*f(s0, k[0]), a), (*f(s1, k[0]), a), (*f(s1, k[1]), b), (*f(s0, k[1]), b)], [(u + s0 / 10, v(a)), (u + s1 / 10, v(a)), (u + s1 / 10, v(b)), (u + s0 / 10, v(b))], "p" + sort, (*N, 0))


def _grepp(T, N, val, gx0, gx1, gy0, gy1, i):
    """Nötning runt och bakom ett handtag: dörrens egna ytor inom handtagets låda plus en handsbredd."""
    r = form.R[f"nott{i % 2}"]
    if form.LOD > 1: return
    x0, x1, y0, y1 = gx0 - .055, gx1 + .055, gy0 - .10, gy1 + .075; x0, x1 = (x0, x1) if x1 - x0 < .34 else ((x0 + x1) / 2 - .17, (x0 + x1) / 2 + .17)
    for t, n in zip(T[val], N[val]):
        if abs(n[2]) < .55 or t[:, 0].max() < x0 or t[:, 0].min() > x1 or t[:, 1].max() < y0 or t[:, 1].min() > y1: continue
        Q = [tuple(p) for p in t]
        for f in (lambda p: p[0] - x0, lambda p: x1 - p[0], lambda p: p[1] - y0, lambda p: y1 - p[1]): Q = klipp(Q, f) if len(Q) > 2 else Q
        if len(Q) > 2: lagg(Q, lambda p: (r[0] + (r[2] - r[0]) * (p[0] - x0) / (x1 - x0), r[1] + (r[3] - r[1]) * (p[1] - y0) / (y1 - y0)), "pdekal", n, .0042)


def dorr(namn, ref, i=0, b=1.3, h=2.4, vag=1, ute=0):
    """Dörrblad: solblekt, smutsigt nertill och nött vid handtaget, på båda sidor. Blir barn till dörrbladets prefab och följer med när den öppnas. vag = -1: gångjärnen i x = b. ute = 1 eller -1: utsidan vetter mot +z eller -z och har väderslitage; 0: båda sidor är inne, nött lack och sparkmärken."""
    T, N, A, S, d = las(namn, ref); _, w = np.unique(d["P"].round(3), axis=0, return_inverse=True); w = w.ravel()[d["F"]]; far = list(range(w.max() + 1))
    def rot(a):
        while far[a] != a: far[a] = far[far[a]]; a = far[a]
        return a
    for x, y, z in w: far[rot(y)] = rot(x); far[rot(z)] = rot(x)
    g = np.array([rot(x) for x in w[:, 0]]); stor = {k for k in np.unique(g) if np.ptp(T[g == k].reshape(-1, 3), axis=0).max() > .34}; B = T[np.isin(g, list(stor))].reshape(-1, 3) if stor else T.reshape(-1, 3); x0, x1, y0, y1 = B[:, 0].min(), B[:, 0].max(), B[:, 1].min(), B[:, 1].max()
    for t, n, a, k in zip(T, N, A, g):
        if k in stor and abs(n[2]) > .55 and a > .0004: r = form.R[f"dorr{i % 3}" if n[2] * ute > 0 else f"idorr{(i + (n[2] < 0)) % 2}"]; lagg([tuple(p) for p in t], lambda p: (r[0] + (r[2] - r[0]) * (max(0, min(1, (x1 - p[0]) / (x1 - x0))) if vag > 0 else max(0, min(1, (p[0] - x0) / (x1 - x0)))), r[1] + (r[3] - r[1]) * max(0, min(1, (p[1] - y0) / (y1 - y0)))), "pdekal", n, .003)
    if form.LOD > 1: return
    sma = [k for k in np.unique(g) if k not in stor and .75 < T[g == k][:, :, 1].mean() < 1.4 and np.ptp(T[g == k].reshape(-1, 3), axis=0).max() > .05]
    if sma: Q = T[np.isin(g, sma)].reshape(-1, 3); Q = Q[(Q[:, 0] > (x0 + x1) / 2) == (vag > 0)]
    if sma and len(Q): _grepp(T, N, np.isin(g, list(stor)) & (A > .0004), Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max(), i)
    else: print("INGET HANDTAG", namn, ref)


def portblad(tri, slots, i, b, h, grepp=1.16):
    """Stort portblad av egna ytor: samma blekning och smuts som dorr, med nötningen i grepphöjd. Gångjärnen i x = 0."""
    T, N, A, S, _ = tri
    for t, n, a, s in zip(T, N, A, S):
        if s not in slots or abs(n[2]) < .55 or a < .004: continue
        r = form.R[f"dorr{(i + (n[2] < 0)) % 3}"]; k = lambda y: .54 * y / grepp if y < grepp else .54 + .46 * (y - grepp) / (h - grepp)
        lagg([tuple(p) for p in t], lambda p: (r[0] + (r[2] - r[0]) * max(0, min(1, 1 - p[0] / b)), r[1] + (r[3] - r[1]) * max(0, min(1, k(p[1])))), "pdekal", n, .003)
    q = np.isin(S, [form.MN(m) for m in ("stal", "rostfri", "guld")]) & (T[:, :, 1].mean(1) > .8) & (T[:, :, 1].mean(1) < 1.7)
    if q.any() and form.LOD < 2: Q = T[q].reshape(-1, 3); _grepp(T, N, np.isin(S, list(slots)) & (A > .004), Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max(), i)


def stig(P, y, w=.9, sort="gang", fas=0., andar=True):
    """Stråk på golvet längs punkterna (x, z), mjukt böjt, w brett: skor, hjul eller nött hemgolv. Runda, utfasade ändar."""
    if form.LOD > 1: return
    Q = [np.array(p, float) for p in P]; Q = [2 * Q[0] - Q[1], *Q, 2 * Q[-1] - Q[-2]]; K = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        n = max(1, round(np.linalg.norm(c - b) / (.35 if form.LOD == 0 else .8)))
        for i in range(n): t = i / n; K.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    K.append(Q[-2]); v0, v1 = J["stig_" + sort]
    D = [K[min(i + 1, len(K) - 1)] - K[max(i - 1, 0)] for i in range(len(K))]; R_ = [np.array((d[1], -d[0])) / max(np.linalg.norm(d), 1e-6) for d in D]; s = fas * 6; hw = w / 2
    if sort == "dack": s = 6 - sum(float(np.linalg.norm(b - a)) for a, b in zip(K, K[1:])); andar = False          # spåret tonar ut i slutpunkten: texturen är tom vid 0 och 6 m
    pt = lambda q: (q[0], q[1], y)
    for i in range(len(K) - 1):
        L = float(np.linalg.norm(K[i + 1] - K[i])); a, b = K[i], K[i + 1]; ruta([pt(a - R_[i] * hw), pt(b - R_[i + 1] * hw), pt(b + R_[i + 1] * hw), pt(a + R_[i] * hw)], [(s / 6, v0), ((s + L) / 6, v0), ((s + L) / 6, v1), (s / 6, v1)], "pstig", (0, 0, 1)); s += L
    if andar:
        for c, r, u, tk in ((K[0], R_[0], fas, -1), (K[-1], R_[-1], s / 6, 1)):
            f = np.array((-r[1], r[0])) * tk; n = 8; vm = (v0 + v1) / 2; pk = [c + r * hw * math.cos(math.pi * k / n) + f * hw * math.sin(math.pi * k / n) for k in range(n + 1)]; uu = [u + tk * hw * math.sin(math.pi * k / n) / 6 for k in range(n + 1)]
            for k in range(n): ruta([pt(c), pt(pk[k]), pt(pk[k + 1])], [(u, vm), (uu[k], v1), (uu[k + 1], v1)], "pstig", (0, 0, 1))


def marke(n, x, z, w, h, y=.0065, vand=False):
    """Ett märke på en vägg i den lokala ramen (framsidan mot +y); z = mitten."""
    if form.LOD > 1: return
    a, b, c, d = form.R[n]; U = [(a, b), (c, b), (c, d), (a, d)]; U = [U[1], U[0], U[3], U[2]] if vand else U; R_ = _rutor(x - w / 2, x + w / 2, z - h / 2, z + h / 2, lambda a, b: _djup(a, y, b, (0, 1, 0))) if STOD[0] and (y < .06 or y > .5) else [(x - w / 2, x + w / 2, z - h / 2, z + h / 2)]
    def uv(s, t): return tuple((1 - s) * (1 - t) * U[0][i] + s * (1 - t) * U[1][i] + s * t * U[2][i] + (1 - s) * t * U[3][i] for i in (0, 1))
    if STOD[0] and (y < .06 or y > .5):                                                                       # indragen eller rund yta: märket följer den
        nx, ny = max(1, round(w / .10)), max(1, round(h / .30)); XX, ZZ = np.linspace(x - w / 2, x + w / 2, nx + 1), np.linspace(z - h / 2, z + h / 2, ny + 1); D = np.array([[_djup(a_, y, b_, (0, 1, 0), .06, .20) for a_ in XX] for b_ in ZZ], float)
        if np.isfinite(D).all() and D.max() - .0065 > .012 and np.ptp(D) < .16:
            Y_ = y - D + .0065
            for j in range(ny):
                for i in range(nx): k = ((i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1)); [ruta([(XX[k[m][0]], Y_[k[m][1], k[m][0]], ZZ[k[m][1]]) for m in t], [uv((x + w / 2 - XX[k[m][0]]) / w, (ZZ[k[m][1]] - z + h / 2) / h) for m in t], "pdekal", (0, 1, 0)) for t in ((0, 1, 2), (0, 2, 3))]
            return
    for x0, x1, z0, z1 in R_: ruta([(a, y, b_) for a, b_ in ((x1, z0), (x0, z0), (x0, z1), (x1, z1))], [uv((x + w / 2 - a) / w, (b_ - z + h / 2) / h) for a, b_ in ((x1, z0), (x0, z0), (x0, z1), (x1, z1))], "pdekal", (0, 1, 0))


def rinn(i, x, z, h=.7, w=.24, y=.0065, sort="regn"):
    """Rinnmärke med överkanten i z."""
    marke(f"{sort}{i % (4 if sort == 'regn' else 2)}", x, z - h / 2, w, h, y, i % 3 == 0)


def flack(n, x, y, z, w, h, rz=0):
    """Ett märke på golvet."""
    if form.LOD > 1: return
    a, b, c, d = form.R[n]
    with at(x, y, z, rz=rz): 
        for x0, x1, y0, y1 in _rutor(-w / 2, w / 2, -h / 2, h / 2, lambda p, q: _djup(p, q, 0, (0, 0, 1), .02, .032), .08) if STOD[0] else [(-w / 2, w / 2, -h / 2, h / 2)]: ruta([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(a + (c - a) * (p / w + .5), b + (d - b) * (q / h + .5)) for p, q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], "pdekal", (0, 0, 1))
