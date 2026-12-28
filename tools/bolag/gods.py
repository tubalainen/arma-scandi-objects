r"""Varorna som nät: svarvade flaskor och burkar med fotot plant projicerat på framsidan, boxar och kartonger. Blender-koordinater, framsida -Y.
Varje form ger ytor per LOD: LOD0 full, LOD1 få segment, LOD2 platt silhuett."""
import json, math, random
from pathlib import Path
import numpy as np
V = json.loads((Path(__file__).parent / "varor.json").read_text(encoding="utf-8"))
MINNE = {}
pi, sin, cos = math.pi, math.sin, math.cos
# djup hos flaskor som inte är runda: (halvt djup i m, hur fyrkantig tvärsnittet är)
FLAT = {"p_vodka": (.019, 3.2), "p_whisky": (.019, 3.2), "s_gin": (.031, 4), "l_orange": (.036, 5), "s_marsac": (.034, 2.4), "l_cream": (.032, 2.4)}


def glesa(p, n):
    """Behåll n viktigaste profilpunkterna (störst avvikelse)."""
    p = [tuple(q) for q in p]
    while len(p) > n:
        fel = [abs(p[i - 1][1] + (p[i + 1][1] - p[i - 1][1]) * (p[i][0] - p[i - 1][0]) / max(p[i + 1][0] - p[i - 1][0], 1e-6) - p[i][1]) for i in range(1, len(p) - 1)]
        del p[1 + int(np.argmin(fel))]
    return p


class Gods:
    def __init__(s, fro=1):
        s.R, s.ut, s.M, s.lods, s.antal = random.Random(fro), ([], [], []), np.eye(4), (0, 1, 2), {}

    def ge(s, lod, P, N, uv, mat="Varor"):
        """En yta: punkter, normaler (en eller per hörn), uv."""
        s.ut[lod].append((P, N, uv, mat))

    def lagg(s, lod, ytor, x, y, z, yaw=0, tilt=(0, 0)):
        a = math.radians(yaw)
        R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
        if tilt[0]:                                          # liggande: vrid kring X
            b = math.radians(tilt[0])
            R = R @ np.array([[1, 0, 0], [0, cos(b), -sin(b)], [0, sin(b), cos(b)]])
        if tilt[1]:                                          # rulla kring egen axel (Z i lokalt läge)
            b = math.radians(tilt[1])
            R = R @ np.array([[cos(b), -sin(b), 0], [sin(b), cos(b), 0], [0, 0, 1]])
        M = s.M @ np.block([[R, np.array([[x], [y], [z]])], [np.zeros((1, 3)), np.ones((1, 1))]])
        A, b = M[:3, :3], M[:3, 3]
        for P, N, uv in ytor:
            s.ge(lod, np.asarray(P) @ A.T + b, np.asarray(N) @ A.T, uv)

    def flaska(s, n, x, y, z, yaw=0, hel=True, tilt=(0, 0), bak=False, tak=True):
        i = V[n]
        W, H = i["m"]
        u0, v0, u1, v1 = i["uv"]
        D, ex = FLAT.get(n, (9, 2))
        s.antal[n] = s.antal.get(n, 0) + 1
        for lod in s.lods:
            if lod == 2 and bak:
                continue
            nyckel = (n, lod, bak, hel, tak)
            if nyckel in MINNE:
                s.lagg(lod, MINNE[nyckel], x, y, z, yaw, tilt)
                continue
            burk = n[:2] in ("c_", "k_")
            p = glesa(i["prof"], ({0: 5, 1: 4, 2: 2} if burk else {0: 12, 1: 6, 2: 4})[lod] if not bak else {0: 4 if burk else 7, 1: 3 if burk else 5}[lod])
            q = [(h * H, r * W) for h, r in p]
            if lod == 2:
                F = []
                for (h0, r0), (h1, r1) in zip(q, q[1:]):
                    F.append(([(-r0, -.01, h0), (r0, -.01, h0), (r1, -.01, h1), (-r1, -.01, h1)], [(0, -1, 0)] * 4, [(u0 + (u1 - u0) * (.5 + a / W), v0 + (v1 - v0) * b / H) for a, b in ((-r0, h0), (r0, h0), (r1, h1), (-r1, h1))]))
                s.lagg(2, MINNE.setdefault(nyckel, F), x, y, z, yaw, tilt)
                continue
            f, b = {0: (6, 4), 1: (3, 2)}[lod] if not bak else {0: (4, 2), 1: (2, 2)}[lod]
            seg = [(pi + pi * k / f, 1) for k in range(f + 1)], [(pi * k / b, -1) for k in range(b + 1)]

            def baku(q, hoger):
                """Baksidan: etikettens och glasets kantfärg fortsätter runt, utan spegelvänd eller dubbel text."""
                k = .035 + .07 * (1 - min(1, abs(q)))
                return 1 - k if hoger else k

            def pkt(r, h, t):
                e = 2 / ex
                c, si = cos(t), sin(t)
                return (r * math.copysign(abs(c) ** e, c), min(r, D) * math.copysign(abs(si) ** e, si), h)
            # lutning per profilbit -> mjuk normal per ring
            nz = []
            for (h0, r0), (h1, r1) in zip(q, q[1:]):
                L = math.hypot(h1 - h0, r1 - r0) or 1
                nz.append(((h1 - h0) / L, -(r1 - r0) / L, L))
            F = []
            for sida, S in enumerate(seg):
                if sida and not hel:
                    break
                tecken = 1 if sida == 0 else -1
                for k, ((h0, r0), (h1, r1)) in enumerate(zip(q, q[1:])):
                    def nn(ring, t):
                        A = [nz[j] for j in (ring - 1, ring) if 0 <= j < len(nz) and nz[j][0] * nz[k][0] + nz[j][1] * nz[k][1] > .55]
                        a, c = sum(g[0] for g in A), sum(g[1] for g in A)
                        l = math.hypot(a, c) or 1
                        fx, fy = cos(t), sin(t) * (1 if D > r0 else 1.6)
                        m = math.hypot(fx, fy)
                        return (fx / m * a / l, fy / m * a / l, c / l)
                    for (t0, _), (t1, _) in zip(S, S[1:]):
                        hoger = cos((t0 + t1) / 2) > 0
                        P = [pkt(r0, h0, t0), pkt(r0, h0, t1), pkt(r1, h1, t1), pkt(r1, h1, t0)]
                        F.append((P, [nn(k, t0), nn(k, t1), nn(k + 1, t1), nn(k + 1, t0)], [(u0 + (u1 - u0) * ((.5 + a[0] / W * .985) if tecken > 0 else baku(a[0] / max(r0, r1), hoger)), v0 + (v1 - v0) * min(max(a[2] / H, .004), .996)) for a in P]))
            h, r = q[-1]
            K = [pkt(r, h, t) for t in [t for t, _ in seg[0]][:-1] + ([t for t, _ in seg[1]][:-1] if hel else [2 * pi])]      # samma hörn som ringen, annars syns ett stjärnmönster
            if n[:2] in ("c_", "k_"):
                a0, b0, a1, b1 = V["lock"]["uv"]
                uv = [((a0 + a1) / 2 + (a1 - a0) * .49 * a / r, (b0 + b1) / 2 + (b1 - b0) * .49 * b_ / r) for a, b_, _ in K]
                K = [(a, b_, h - .002) for a, b_, _ in K]
            else:
                uv = [((u0 + u1) / 2 + (u1 - u0) * .3 * a / W, v1 - (v1 - v0) * .012) for a, _, _ in K]
            if tak and (not bak or n[:2] in ("c_", "k_")):
                F.append((K, [(0, 0, 1)] * len(K), uv))
            s.lagg(lod, MINNE.setdefault(nyckel, [(np.array(P), np.array(N), uv) for P, N, uv in F]), x, y, z, yaw, tilt)

    def ruta(s, lod, n, P, del_=(0, 1, 0, 1), dubbel=False):
        """Fyrhörning med ruta n (eller del av den). P medurs från nere till vänster sett framifrån: nv, nh, uh, uv."""
        u0, v0, u1, v1 = V[n]["uv"]
        a, b, c, d = u0 + (u1 - u0) * del_[0], v0 + (v1 - v0) * del_[2], u0 + (u1 - u0) * del_[1], v0 + (v1 - v0) * del_[3]
        P = [np.array(p, float) for p in P]
        N = np.cross(P[1] - P[0], P[3] - P[0])
        N /= np.linalg.norm(N)
        return (P, [tuple(N)] * 4, [(a, b), (c, b), (c, d), (a, d)])

    def lada(s, n, x, y, z, w, d, h, yaw=0, sida=None, topp=None, lods=None, fram=(0, 1, 0, 1), bakst=True):
        """Kartong: n på fram- och baksida, övriga ytor klippta i samma skala ur rutan sida."""
        a, b, r = w / 2, d / 2, None
        W, H = V[n]["m"]
        sida = sida or n
        sw, sh = V[sida]["m"]
        kl = lambda bw, bh, mx=0, my=0: (mx, min(1, mx + bw / sw), my, min(1, my + bh / sh))
        F = [s.ruta(0, n, [(-a, -b, 0), (a, -b, 0), (a, -b, h), (-a, -b, h)], fram)]
        if sida != n:
            F += [s.ruta(0, sida, [(a, -b, 0), (a, b, 0), (a, b, h), (a, -b, h)], kl(d, h, max(0, 1 - d / sw))), s.ruta(0, sida, [(-a, b, 0), (-a, -b, 0), (-a, -b, h), (-a, b, h)], kl(d, h, max(0, 1 - d / sw)))]
        else:                                                # bag-in-box: sidorna i kartongens kantfärg
            F += [s.ruta(0, n, [(a, -b, 0), (a, b, 0), (a, b, h), (a, -b, h)], (.955, .995, 0, 1)), s.ruta(0, n, [(-a, b, 0), (-a, -b, 0), (-a, -b, h), (-a, b, h)], (.005, .045, 0, 1))]
        if bakst:
            F.append(s.ruta(0, n, [(a, b, 0), (-a, b, 0), (-a, b, h), (a, b, h)], fram))
        if topp is not False:
            F.append(s.ruta(0, sida, [(-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)], kl(w, d) if sida != n else (.02, .98, .955, .99)))
        for l in lods or s.lods:
            s.lagg(l, F, x, y, z, yaw)

    def tray(s, n, x, y, z, w, d, h, yaw=0, lods=None):
        """Uppskuren kartong: låga väggar med tjocklek, öppen upptill."""
        s.lada(n, x, y, z, w, d, h, yaw, "w_tom", False, lods, (0, 1, 0, h / V[n]["m"][1]))
        a, b, t = w / 2, d / 2, .004
        i, j = a - t, b - t
        W, H = V["w_tom"]["m"]
        F = []
        for P, L in (([(-i, j, .003), (i, j, .003), (i, j, h), (-i, j, h)], 2 * i), ([(i, -j, .003), (-i, -j, .003), (-i, -j, h), (i, -j, h)], 2 * i),
                     ([(-i, -j, .003), (-i, j, .003), (-i, j, h), (-i, -j, h)], 2 * j), ([(i, j, .003), (i, -j, .003), (i, -j, h), (i, j, h)], 2 * j)):
            F.append(s.ruta(0, "w_tom", P, (.0, min(1, L / W), .3, .3 + h / H)))
        for P in ([(-a, -b, h), (a, -b, h), (i, -j, h), (-i, -j, h)], [(a, -b, h), (a, b, h), (i, j, h), (i, -j, h)], [(a, b, h), (-a, b, h), (-i, j, h), (i, j, h)], [(-a, b, h), (-a, -b, h), (-i, -j, h), (-i, j, h)]):
            F.append(s.ruta(0, "w_tom", P, (.1, .9, .5, .515)))
        F.append(s.ruta(0, "w_tom", [(-i, -j, .003), (i, -j, .003), (i, j, .003), (-i, j, .003)], (0, .95, .25, .95)))
        for l in lods or (0, 1):
            s.lagg(l, F, x, y, z, yaw)

    def etikett(s, n, x, dj, z):
        """Hylletikett i prislisten (samma läge och lutning som enheter.rail)."""
        from enheter import LUT
        a = math.radians(LUT)
        w, h = V[n]["m"]
        P = []
        for px, pz in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
            py = -.0055
            P.append((x + px, -dj + py * cos(a) - pz * sin(a), z - .012 + py * sin(a) + pz * cos(a)))
        F = [s.ruta(0, n, P)]
        for l in (0, 1, 2):
            s.lagg(l, F, 0, 0, 0)

    def rad(s, ids, z, dj, bak, x0=-.625, x1=.625, rader=2, hog=1, lucka=.05, inner=.022, hel=None):
        """Fyller ett hyllplan: lika många ansikten per sort, luckor där någon plockat, små vridningar, etikett under varje sort."""
        R = s.R
        W = [V[n]["m"][0] + (.007 if n[0] != "x" else .010) for n in ids]
        ant = [1] * len(ids)
        rest = x1 - x0 - sum(W)
        assert rest >= 0, (ids, rest)
        while True:
            k = [i for i in range(len(ids)) if W[i] <= rest]
            if not k:
                break
            j = min(k, key=lambda i: ant[i] * W[i])
            ant[j] += 1; rest -= W[j]
        g, x = rest / sum(ant), x0
        hel = z < 1.2 if hel is None else hel
        for i, n in enumerate(ids):
            w, h = V[n]["m"]
            b0 = x
            djup = .100 if n[0] == "x" else 2 * min(w / 2, FLAT.get(n, (9,))[0])
            max_r = max(1, min(rader, int((dj - inner - bak - .004) / (djup + .006))))
            for f in range(ant[i]):
                xm = x + (W[i] + g) / 2
                tom = R.random() < lucka
                for r in range(max_r):
                    if r == 0 and tom and max_r > 1 or r == max_r - 1 and r and R.random() < .18:
                        continue
                    y = -dj + inner + djup / 2 + r * (djup + .006) + (R.uniform(0, .010) if r == 0 else R.uniform(0, .003))
                    ho = hog - (R.random() < .30 and r == 0 and hog > 1)
                    for q in range(ho):
                        if n[0] == "x":
                            for l in s.lods:
                                if l < 2 or r == 0:
                                    s.lada(n, xm + R.uniform(-.002, .002), y, z + q * h, w, djup, h, R.uniform(-1.2, 1.2), lods=(l,), bakst=False)
                        else:
                            kant = xm < x0 + .10 or xm > x1 - .10
                            s.flaska(n, xm + R.uniform(-.0015, .0015), y, z + q * (h + .0003), R.uniform(-7, 7), hel or kant, bak=r > 0, tak=q == ho - 1)
                x += W[i] + g
            s.etikett("e_" + n, (b0 + x) / 2, dj, z)
