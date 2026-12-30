r"""Formbygge i Blender för mackens modeller: rundade lådor, prismor, svarvade kroppar, rör, ribbor, bilder.

Delas av inredning.py (möbler och varor) och ..\\bensin.py (husets, skärmtakets, pumparnas och skyltens rundade delar).
x = höger för betraktaren, y = upp, z = mot betraktaren. Normalerna är färdiga; nollor = Blenders egna.
"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
V = json.loads((HERE / "varor.json").read_text(encoding="utf-8"))
GR = json.load(open(HERE.parent / "grafik.json"))
GM = {"metal": "metal_CE9253778DD8FBDE", "wood": "wood_EA270CE454C419FD"}
TILE = 2.0
RUNDA = {"Mork", "Hylla", "VitInne", "Bok", "Teal", "Metall", "Gul", "Alu", "Laminat", "Krom", "Gummi", "Rod", "Vit", "Tra", "Trim", "Betong", "PlatVit", "Tegel"}    # får rundade kanter på nära håll
S, C = math.sin, math.cos


class Former:
    def __init__(s):
        s.g = ({}, {}, {})                       # per LOD: material -> [punkter, ytor, uv, normaler]
        s.col, s.lods, s.t, s.lut = [], (0, 1, 2), (0, 0, 0), None

    def isar(s):
        """Ytor av olika material i samma plan dras isär 3 mm (tools/feedback/isar.py). Körs en gång, när allt är tillagt."""
        import sys; sys.path.append(str(HERE.parents[1] / "feedback")); import isar, numpy as np
        for l, g in enumerate(s.g):
            V_, F, M, start = [], [], [], {}
            for m in sorted(g):
                n = start[m] = len(V_); V_ += g[m][0]; F += [tuple(n + i for i in q) for q in g[m][1]]; M += [m] * len(g[m][1])
            if not F:
                continue
            V_ = np.array(V_, float); k, kvar = isar.isar(V_, F, M, ("Varor", "Grafik"))
            for m, n in start.items():
                g[m][0][:] = [tuple(map(float, p)) for p in V_[n:n + len(g[m][0])]]
            if k:
                print(f"  ISÄR LOD{l}: {k} ytor flyttade" + "".join(f", KVAR {y * 1e4:.0f} cm2 {f[1]}/{b[1]}" for y, _, f, b in kvar))

    # ---- grund
    def P(s, p, nor=False):
        """Sidans läge och vändning (för gondolens baksida och gavlar). lut = (x, y, z, pitch, yaw): en lutad grupp ovanpå. nor: bara riktning."""
        x, y, z = p
        if s.lut:
            lx, ly, lz, b, c = s.lut
            b, c = math.radians(b), math.radians(c)
            y, z = y * C(b) + z * S(b), z * C(b) - y * S(b)
            x, z = x * C(c) + z * S(c), z * C(c) - x * S(c)
            if not nor:
                x, y, z = x + lx, y + ly, z + lz
        ox, oz, a = s.t
        a = math.radians(a)
        if nor:
            ox = oz = 0
        return ox + x * C(a) + z * S(a), y, oz - x * S(a) + z * C(a)

    def add(s, mat, pts, fac, uv, lod=None, nor=None):
        """nor: färdiga normaler (rundade kanter); annars räknas de ur ytorna."""
        for l in s.lods if lod is None else (lod,):
            v, f, u, no = s.g[l].setdefault(mat, ([], [], [], []))
            n = len(v)
            v += [s.P(p) for p in pts]
            no += [s.P(q, True) for q in nor] if nor else [(0, 0, 0)] * len(pts)
            u += uv
            f += [tuple(n + i for i in q) for q in fac]

    def box(s, x0, x1, y0, y1, z0, z1, mat, lods=None, utan="", col=None, rund=None):
        """rund: kantradie på nära håll (själv: tunn för plåt, 1 cm för större). mat: namn eller {sida: namn, '*': namn}; sidor -x +x -y +y -z +z; utan = sidor som aldrig syns."""
        if min(x1 - x0, y1 - y0, z1 - z0) < 1e-4:
            return
        for sida, q in (("-x", ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))), ("+x", ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1))),
                        ("-y", ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))), ("+y", ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))),
                        ("-z", ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))), ("+z", ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))):
            if sida in utan.split():
                continue
            m = mat if isinstance(mat, str) else mat.get(sida, mat["*"])
            k = [i for i in range(3) if "xyz"[i] != sida[1]]
            uv = [(p[k[0]] / TILE, p[k[1]] / TILE) for p in q] if m not in ("Varor", "VarorKyl", "VarorLjus") else [((a := V["ljus"]["uv"])[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])]
            rad = 0 if m not in RUNDA else rund if rund is not None else min(.010, .3 * min(x1 - x0, y1 - y0, z1 - z0)) if min(x1 - x0, y1 - y0, z1 - z0) >= .011 else 0
            for l in lods or (0, 1, 2):
                if l == 0 and rad:
                    s.rund(m, ((x0, x1), (y0, y1), (z0, z1)), q, rad, utan.split())
                else:
                    s.add(m, q, [(0, 1, 2, 3)], uv, l)
        if col:
            s.kol(x0, x1, y0, y1, z0, z1, col)

    def rund(s, m, B, q, r, utan):
        """En sida av en låda med rundade kanter: 3 x 3 rutor, halva kantrundningen på var sida. Kanter mot dolda sidor är raka."""
        lo = [b[0] + (0 if "-" + "xyz"[k] in utan else r) for k, b in enumerate(B)]
        hi = [b[1] - (0 if "+" + "xyz"[k] in utan else r) for k, b in enumerate(B)]
        ua, va = (next(k for k in range(3) if abs(q[0][k] - q[e][k]) > 1e-9) for e in (1, 3))
        led = 3 - ua - va
        def snitt(k, fram):
            v = [B[k][0]] + ([lo[k]] if lo[k] > B[k][0] else []) + ([hi[k]] if hi[k] < B[k][1] else []) + [B[k][1]]
            return v if fram else v[::-1]
        A, D = snitt(ua, q[1][ua] > q[0][ua]), snitt(va, q[3][va] > q[0][va])
        pts, nor, uv = [], [], []
        k2 = (2, 1) if led == 0 else (0, 2) if led == 1 else (0, 1)          # höjden är alltid v
        for d in D:
            for a in A:
                p = [0, 0, 0]
                p[ua], p[va], p[led] = a, d, q[0][led]
                c = [min(max(p[k], lo[k]), hi[k]) for k in range(3)]
                n = [p[k] - c[k] for k in range(3)]
                L = math.sqrt(sum(e * e for e in n))
                n = [e / L for e in n] if L > 1e-9 else [(1 if q[0][led] > (lo[led] + hi[led]) / 2 else -1) if k == led else 0 for k in range(3)]
                pts.append(tuple(c[k] + n[k] * r if L > 1e-9 else p[k] for k in range(3)))
                nor.append(tuple(n))
                uv.append((p[k2[0]] / TILE, p[k2[1]] / TILE))
        w = len(A)
        s.add(m, pts, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(len(D) - 1) for j in range(w - 1)], uv, 0, nor)

    def prisma(s, form, y0, y1, mat, rt=0., rb=0., lock=True, botten=False, lods=None, uvlock=None):
        """Stående kropp med valfri kontur: form(lod) -> [(x, z, nx, nz)] medurs sett uppifrån med framsidan (+z) uppåt. rt/rb = rundning uppe/nere."""
        for l in lods or s.lods:
            O = form(l)
            n, k = len(O), (4, 1, 1)[l]
            prof = ([(rb * (1 - S(e)), y0 + rb * (1 - C(e)), S(e), -C(e)) for e in (math.pi / 2 * q / k for q in range(k + 1))] if rb else [(0, y0, 1, 0)])
            prof += [(rt * (1 - C(e)), y1 - rt * (1 - S(e)), C(e), S(e)) for e in (math.pi / 2 * q / k for q in range(k + 1))] if rt else [(0, y1, 1, 0)]
            if l == 2 and (rt or rb):
                prof = [(0, y0, 1, 0), (0, y1, 1, 0)]
            L = [0]
            for a, b in zip(O, O[1:] + O[:1]):
                L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
            Q = O + O[:1]
            M = inat(O); M += M[:1]                                          # skarpa hörn dras in till en punkt, annars korsar locket sig självt
            pts = [(x - mx * i, y, z - mz * i) for i, y, _, _ in prof for (x, z, _, _), (mx, mz) in zip(Q, M)]
            nor = [(nx * h, v, nz * h) for _, _, h, v in prof for x, z, nx, nz in Q]
            uv = [(L[q] / TILE, y / TILE) for _, y, _, _ in prof for q in range(n + 1)]
            w = n + 1
            F = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(len(prof) - 1) for j in range(n) if L[j + 1] - L[j] > 1e-6]
            s.add(mat, pts, F, uv, l, nor)
            for finns, i, y, ny in ((lock, prof[-1][0], prof[-1][1], 1), (botten, prof[0][0], prof[0][1], -1)):
                if finns:
                    c = [(x - mx * i, y, z - mz * i) for (x, z, _, _), (mx, mz) in zip(O, M)]
                    c = [p for e, p in enumerate(c) if math.dist(p, c[e - 1]) > 1e-6]
                    if korsar(c):
                        raise ValueError(f"locket korsar sig självt: {mat} y {y:.3f} rundning {i:.3f} hörn {[(round(p[0], 3), round(p[2], 3)) for p in c]}")
                    X, Z = [p[0] for p in c], [p[2] for p in c]
                    if uvlock:                                                # bild över hela locket, läses från framsidan
                        a = uvlock
                        t = [(a[0] + (a[2] - a[0]) * (p[0] - min(X)) / (max(X) - min(X)), a[3] - (a[3] - a[1]) * (p[2] - min(Z)) / (max(Z) - min(Z))) for p in c]
                    else:
                        t = [(p[0] / TILE, p[2] / TILE) for p in c]
                    e = tuple(range(len(c)))
                    s.add(mat, c, [e if ny > 0 else e[::-1]], t, l, [(0, ny, 0)] * len(c))

    def svarva(s, x, y, z, prof, mat, seg=20, lods=None, bild=None, varv=1):
        """Rotationskropp: prof = [(radie, höjd)] nerifrån och upp. bild = atlasnamn runt mantlen."""
        for l in lods or s.lods:
            n = max(6, seg // (1, 2, 3)[l])
            w = n + 1
            pts = [(x + r * S(2 * math.pi * q / n), y + h, z + r * C(2 * math.pi * q / n)) for r, h in prof for q in range(w)]
            i, h0, h1 = V[bild] if bild else None, prof[0][1], prof[-1][1]
            tri = lambda f: 1 - abs(2 * (f * varv % 1) - 1)                    # fram och tillbaka: ingen skarv
            uv = [U(i, .06 + .88 * tri(q / n), .06 + .88 * (h - h0) / (h1 - h0 or 1)) if i else (q / n * .5, h / TILE) for r, h in prof for q in range(w)]
            s.add(mat, pts, [(a * w + q, a * w + q + 1, (a + 1) * w + q + 1, (a + 1) * w + q) for a in range(len(prof) - 1) for q in range(n)], uv, l)

    def slang(s, P, r, mat, seg=8, lods=(0, 1)):
        """Rör genom punkterna P. Skarpa böjar rundas, och tvärsnittet följer med runt böjen utan att vridas (annars kläms röret ihop)."""
        P0 = [tuple(map(float, p)) for p in P]
        for l in lods:
            n = seg if l == 0 else 4
            P = bojar(P0, r, (5, 3, 2)[l])
            pts, uv, u = [], [], None
            for k, p in enumerate(P):
                a, b = P[max(0, k - 1)], P[min(len(P) - 1, k + 1)]
                t = [b[e] - a[e] for e in range(3)]
                L = math.sqrt(sum(e * e for e in t))
                t = [e / L for e in t]
                if u is None:
                    h = (0, 0, 1) if abs(t[1]) > .9 else (0, 1, 0)
                    u = [t[1] * h[2] - t[2] * h[1], t[2] * h[0] - t[0] * h[2], t[0] * h[1] - t[1] * h[0]]
                else:                                                         # förra ringens riktning, rätad mot den nya tangenten
                    d_ = sum(u[e] * t[e] for e in range(3)); u = [u[e] - d_ * t[e] for e in range(3)]
                L = math.sqrt(sum(e * e for e in u))
                u = [e / L for e in u]
                v = [t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]]
                for q in range(n + 1):
                    e = 2 * math.pi * q / n
                    pts.append(tuple(p[d] + r * (C(e) * u[d] + S(e) * v[d]) for d in range(3)))
                    uv.append((q / n * .1, k * .05))
            w = n + 1
            s.add(mat, pts, [(k * w + q, k * w + q + 1, (k + 1) * w + q + 1, (k + 1) * w + q) for k in range(len(P) - 1) for q in range(n)], uv, l)

    def skiva_bank(s, x0, x1, d, y1, r=.05):
        """Bänkskiva: laminat med rundad framkant på en list av bok."""
        s.prisma(rundrekt(x0, x1, 0, d, r, r), y1 - .062, y1 - .034, "Bok", lock=False, botten=True)
        s.prisma(rundrekt(x0, x1, 0, d, r, r), y1 - .034, y1, "Laminat", rt=.012)

    def rundskylt(s, x, y, z, r, namn, bada=True):
        """Rund skylt med bild på båda sidor, 12 mm tjock."""
        a = V[namn]["uv"]
        for l in s.lods:
            n = (28, 16, 10)[l]
            for sg in (1, -1) if bada else (1,):
                pts = [(x + sg * r * S(2 * math.pi * q / n), y + r * C(2 * math.pi * q / n), z + sg * .006) for q in range(n)][::-1]
                s.add("Varor", pts, [tuple(range(n))], [(a[0] + (a[2] - a[0]) * (.5 + .485 * sg * (p[0] - x) / r), a[1] + (a[3] - a[1]) * (.5 + .485 * (p[1] - y) / r)) for p in pts], l, [(0, 0, sg)] * n)
            if l < 2:
                w = n + 1
                pts = [(x + r * S(2 * math.pi * q / n), y + r * C(2 * math.pi * q / n), z + d) for d in (-.006, .006) for q in range(w)]
                s.add("VitInne", pts, [(q, q + 1, w + q + 1, w + q)[::-1] for q in range(n)], [(q / n, k) for k in (0, .01) for q in range(w)], l)

    def kol(s, x0, x1, y0, y1, z0, z1, col="metal"):
        a, b = s.P((x0, y0, z0)), s.P((x1, y1, z1))
        s.col.append((*(min(p, q) for p, q in zip(a, b)), *(max(p, q) for p, q in zip(a, b)), GM[col]))

    def bild(s, x, y, z, w, h, ruta, mat="Varor", pitch=0, yaw=0, lods=(0, 1, 2), uv=None):
        u0, v0, u1, v1 = uv or (GR[ruta] if mat.startswith("Grafik") else V[ruta]["uv"])
        q = w / h / ((u1 - u0) / (v1 - v0))
        if not uv and not .95 < q < 1.05:
            print("PROPORTION", ruta, "bredd x", round(q, 2))                  # ihoptryckt eller utdragen bild
        s.lagg((x, y, z), [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat, lods, pitch, yaw)

    def platta(s, o, w, h, y, dz, uv, mat, pitch, yaw=0):
        """Bild på en lutande låda (skarm): samma origo och lutning som lådan, dz framför dess baksida."""
        u0, v0, u1, v1 = uv
        s.lagg(o, [(-w / 2, y, dz), (w / 2, y, dz), (w / 2, y + h, dz), (-w / 2, y + h, dz)], [(0, 1, 2, 3)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat, (0, 1, 2), pitch, yaw)

    def lagg(s, o, pts, fac, uv, mat, lods, pitch=0, yaw=0, roll=0):
        cp, sp, cy, sy, cr, sr = C(math.radians(pitch)), S(math.radians(pitch)), C(math.radians(yaw)), S(math.radians(yaw)), C(math.radians(roll)), S(math.radians(roll))
        q = []
        for x, y, z in pts:
            x, y = x * cr - y * sr, x * sr + y * cr
            y, z = y * cp + z * sp, z * cp - y * sp
            q.append((o[0] + x * cy + z * sy, o[1] + y, o[2] - x * sy + z * cy))
        for l in lods:
            s.add(mat, q, fac, uv, l)


def U(i, x, y):
    u0, v0, u1, v1 = i["uv"]
    return u0 + (u1 - u0) * min(1, max(0, x)), v0 + (v1 - v0) * min(1, max(0, y))


def inat(O):
    """Riktningen inåt för varje punkt i en kontur: normalen, men två normaler i samma punkt (skarpt hörn) får hörnets gemensamma."""
    ut = [(q[2], q[3]) for q in O]
    for a in range(len(O)):
        b = (a + 1) % len(O); d = O[a][2] * O[b][2] + O[a][3] * O[b][3]
        if math.dist(O[a][:2], O[b][:2]) < 1e-6 and .999 > d > -.9:
            ut[a] = ut[b] = ((O[a][2] + O[b][2]) / (1 + d), (O[a][3] + O[b][3]) / (1 + d))
    return ut


def korsar(c):
    """Sant om konturen [(x, y, z)] korsar sig själv."""
    n, q = len(c), [(p[0], p[2]) for p in c]
    s = lambda a, b, p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    for i in range(n):
        for j in range(i + 2, n - (i == 0)):
            a, b, e, f = q[i], q[(i + 1) % n], q[j], q[(j + 1) % n]
            if s(a, b, e) * s(a, b, f) < -1e-14 and s(e, f, a) * s(e, f, b) < -1e-14:
                return True
    return False


def bojar(P, r, k):
    """Bruten linje -> samma linje med rundade böjar (radie högst 2,5 rör, minst halva biten kvar). Små vinklar lämnas."""
    ut = [P[0]]
    for a, p, b in zip(P, P[1:], P[2:]):
        la, lb = math.dist(a, p), math.dist(p, b)
        ta, tb = [(p[e] - a[e]) / la for e in range(3)], [(b[e] - p[e]) / lb for e in range(3)]
        v = math.acos(max(-1, min(1, sum(x * y for x, y in zip(ta, tb)))))
        if v < math.radians(20):
            ut.append(p); continue
        d = min(2.5 * r * math.tan(v / 2), .48 * la, .48 * lb)
        A, B_ = [p[e] - ta[e] * d for e in range(3)], [p[e] + tb[e] * d for e in range(3)]
        for q in range(k + 1):
            f = q / k; ut.append(tuple((1 - f) ** 2 * A[e] + 2 * f * (1 - f) * p[e] + f * f * B_[e] for e in range(3)))
    return ut + [P[-1]]


def rundrekt(x0, x1, z0, z1, rfl=0., rfr=0., rbr=0., rbl=0., seg=8):
    """Rektangel med rundade hörn (fram vänster, fram höger, bak höger, bak vänster), medurs uppifrån."""
    def f(l):
        n, ut = max(2, seg // (1, 2, 4)[l]), []
        for cx, cz, r, a0 in ((x0 + rfl, z1 - rfl, rfl, 180), (x1 - rfr, z1 - rfr, rfr, 90), (x1 - rbr, z0 + rbr, rbr, 0), (x0 + rbl, z0 + rbl, rbl, -90)):
            for q in range(n + 1) if r else (0, 1):
                a = math.radians(a0 - 90 * q / (n if r else 1))
                ut.append((cx + r * C(a), cz + r * S(a), C(a), S(a)))
        return ut
    return f


def rundel(x, z, r, seg=8):
    return rundrekt(x - r, x + r, z - r, z + r, r, r, r, r, seg)


def ribbor(m, form, y0, y1, hoppa=lambda x, z: False, delning=.052, br=.034, dj=.014, mat="Bok"):
    """Stående ribbor av bok längs en kontur, följer rundade hörn."""
    O = form(0)
    L = 0.
    nasta = delning / 2
    for a, b in zip(O, O[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        while d > 1e-6 and nasta <= L + d:
            f = (nasta - L) / d
            x, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            nx, nz = a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f
            k = math.hypot(nx, nz)
            nx, nz = nx / k, nz / k
            tx, tz = nz, -nx                                                  # medurs
            nasta += delning
            if hoppa(x, z):
                continue
            q = [(x - tx * br / 2, z - tz * br / 2), (x - tx * (br / 2 - .004) + nx * dj, z - tz * (br / 2 - .004) + nz * dj), (x + tx * (br / 2 - .004) + nx * dj, z + tz * (br / 2 - .004) + nz * dj), (x + tx * br / 2, z + tz * br / 2)]
            for l in (0, 1):
                for i in range(3) if l == 0 else (1,):
                    P, Q = q[i], q[i + 1]
                    n = ((-tx + nx * .3, 0, -tz + nz * .3), (nx, 0, nz), (tx + nx * .3, 0, tz + nz * .3))[i]
                    e = math.sqrt(sum(v * v for v in n))
                    u = nasta * 3.7 % 1
                    m.add(mat, [(P[0], y0, P[1]), (Q[0], y0, Q[1]), (Q[0], y1, Q[1]), (P[0], y1, P[1])], [(0, 1, 2, 3)], [(u, y0 / TILE), (u + br / TILE, y0 / TILE), (u + br / TILE, y1 / TILE), (u, y1 / TILE)], l, [tuple(v / e for v in n)] * 4)
        L += d
