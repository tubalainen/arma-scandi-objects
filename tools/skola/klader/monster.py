r"""Mönsterdelar till skolans ytterkläder: platta fram- och bakstycken med ärmar, trianglade, sömmarna delar punkter.
    python tools\skola\klader\monster.py <utmapp>      -> <plagg>.npz (läge, plana mönsterkoordinater, trianglar, grupper)
Koordinater som plagget ligger platt mot väggen: x åt sidan, z uppåt (0 = nackens hank), y ut från väggen. Mått i meter."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from matplotlib.path import Path as Stig

# bredd = halva bröstvidden, langd = nacke till fåll, arm = ärmens längd, avidd/mudd = halva ärmvidden upptill och nertill, hals = halva halsvidden, oppen = hur långt ned dragkedjan är öppen
PLAGG = {
    "Parkas":   dict(bredd=.245, langd=.66, arm=.47, avidd=.095, mudd=0.052, hals=.085, vinkel=62, oppen=.16, luva=.27, krage=0, tjock=.030, fall=.262, hang="luva"),
    "Tackjacka": dict(bredd=.240, langd=.55, arm=.46, avidd=.092, mudd=0.044, hals=.080, vinkel=60, oppen=.10, luva=0, krage=.065, tjock=.040, fall=.225, hang="hank"),
    "Skaljacka": dict(bredd=.235, langd=.60, arm=.47, avidd=.088, mudd=0.049, hals=.080, vinkel=63, oppen=.26, luva=0, krage=.075, tjock=.022, fall=.240, hang="hank"),
    "Huvtroja": dict(bredd=.225, langd=.56, arm=.46, avidd=.082, mudd=0.036, hals=.085, vinkel=64, oppen=.60, luva=.26, krage=0, tjock=.018, fall=.200, hang="luva"),
    "Ullrock":  dict(bredd=.235, langd=.74, arm=.48, avidd=.088, mudd=0.055, hals=.080, vinkel=65, oppen=.30, luva=0, krage=.075, tjock=.024, fall=.275, hang="hank"),
}
STEG = .0105


def bez(a, b, c, n):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(b) + t * t * np.array(c)


def tata(P, steg):
    ut = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, round(np.hypot(*(b - a)) / steg)); ut += [a + (b - a) * k / n for k in range(n)]
    return np.array(ut + [P[-1]])


def kontur(p):
    """Högra halvans kontur från halsens mitt till fållens mitt: axel, ärm, sida, fåll."""
    k = p.get("k", 1.); v = np.radians(p["vinkel"]); d = np.array([np.cos(v), -np.sin(v)]); nn = np.array([np.sin(v), np.cos(v)])
    hals, axel = np.array([p["hals"], -.004]), np.array([p["bredd"] * .86, -.055 * k]); mudd_o = axel + d * p["arm"]; mudd_i = mudd_o - nn * 2 * p["mudd"]
    arm = np.array([p["bredd"], -.055 * k - 2 * p["avidd"] - .035 * k]); fall = np.array([p["fall"], -p["langd"]])
    D = dict(axel=np.vstack([bez(hals, (hals + axel) / 2 + [0, .008], axel, 14), bez(axel, axel + d * .06 * k + nn * .012 * k, axel + d * .14 * k, 12)[1:], [mudd_o]]), mudd=np.array([mudd_o, mudd_i]), sida=np.vstack([bez(mudd_i, axel + d * (2 * p["avidd"] + .06 * k) - nn * (2 * p["avidd"] + .012), arm + [.002, -.006], 20), [fall]]), fall=np.array([fall, [0, -p["langd"] - .006]]))
    return {k: tata(np.asarray(q, float), STEG) for k, q in D.items()}


def gor(namn, p, rnd):
    K = kontur(p); kk = p.get("k", 1.); halsdjup = dict(fram=.075 * kk, bak=.018 * kk); V, UV, T, G, ID = [], [], [], {}, {}

    def punkt(x, z, sida, y, delad):
        k = (round(x, 5), round(z, 5), "" if delad else sida)
        if k not in ID: ID[k] = len(V); V.append((x, y, z))
        return ID[k]
    for sida in ("bak", "fram"):
        hal = tata(bez((p["hals"], -.004), (p["hals"] * .92, -halsdjup[sida]), (0, -halsdjup[sida]), 20), STEG); H = np.vstack([K["axel"][:-1], K["mudd"][:-1], K["sida"][:-1], K["fall"], hal[::-1][:-1]])
        for spegel in (1, -1):
            m = Stig(np.vstack([H, H[:1]])); lo, hi = H.min(0), H.max(0); g = [(x + (STEG / 2 if j % 2 else 0), z) for j, z in enumerate(np.arange(lo[1], hi[1], STEG * .866)) for x in np.arange(lo[0], hi[0], STEG)]
            g = np.array(g); g = g + rnd.uniform(-.0012, .0012, g.shape); inne = m.contains_points(g); dist = np.sqrt(((g[:, None] - H[None]) ** 2).sum(-1)).min(1); g = g[inne & (dist > STEG * .62) & (g[:, 0] > STEG * .62)]
            mitt = np.array([(0, z) for z in np.linspace(-halsdjup[sida], -p["langd"] - .006, int((p["langd"] - halsdjup[sida]) / STEG) + 1)][1:-1]); Q = np.vstack([H, mitt, g]); t = Delaunay(Q).simplices; c = Q[t].mean(1); t = t[m.contains_points(c)]
            A = Q[t]; e, g2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]; ar = np.abs(e[:, 0] * g2[:, 1] - e[:, 1] * g2[:, 0]); t = t[ar > 1e-7]; som = {tuple(np.round(q, 5)) for q in np.vstack([K["axel"], K["sida"]])}; djup = np.clip(np.sqrt(((Q[:, None] - np.vstack([K["axel"], K["sida"]])[None]) ** 2).sum(-1)).min(1), 0, .05) / .05
            y0 = .030 + (p["tjock"] * np.sqrt(djup) if sida == "fram" else -.6 * p["tjock"] * np.sqrt(djup)); nr = []
            for k, (x, z) in enumerate(Q):
                sm = (round(x, 5), round(z, 5)) in som; oppen = sida == "fram" and abs(x) < 1e-6 and z > -halsdjup["fram"] - p["oppen"]
                nr.append(punkt(x * spegel if abs(x) > 1e-9 else (1e-4 * spegel if oppen else 0.), z, sida, .030 if sm else y0[k], sm))
            nr = np.array(nr); f = nr[t]; P3 = np.array(V); n = np.cross(P3[f[:, 1]] - P3[f[:, 0]], P3[f[:, 2]] - P3[f[:, 0]])[:, 1]; f = np.where(((n > 0) != (sida == "fram"))[:, None], f[:, ::-1], f)
            for q in f: T.append(q); UV.append([(V[i][0], V[i][2], 0 if sida == "fram" else 1) for i in q])
            ring = [nr[k] for k in range(len(H)) if any(np.hypot(*(H[k] - h)) < 1e-6 for h in hal)]; G.setdefault(f"hals_{sida}", []).extend(int(i) for i in ring)
    V3 = np.array(V); hb = max(G["hals_bak"], key=lambda i: -abs(V3[i][0]) * 1.0)          # hanken: nackens mitt
    G["hank"] = [int(i) for i in np.where((np.abs(V3[:, 0]) < .017) & (V3[:, 2] > V3[hb][2] - .012) & (V3[:, 1] < .031))[0]]
    # halsringen i ordning: från framkantens öppning på ena sidan, runt nacken, till andra
    ring = sorted({*G["hals_fram"], *G["hals_bak"]}, key=lambda i: np.arctan2(V3[i][0], (V3[i][2] + .030) * (1 if i in G["hals_bak"] or V3[i][2] > -.006 else 1)))
    ring = sorted({*G["hals_fram"], *G["hals_bak"]}, key=lambda i: (np.arctan2(V3[i][0], (V3[i][2] + .045 if i in set(G["hals_bak"]) else V3[i][2] + .001))))
    hojd = p["luva"] or p["krage"]; rader = max(3, round(hojd / STEG)); n = len(ring); R = V3[ring]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; s = s / s[-1]; forra = list(ring); L = s * (.34 if p["luva"] else .30) * kk
    for r in range(1, rader + 1):
        v = r / rader; nya = []
        for k in range(n):
            a = (s[k] - .5) * 2; bas = R[k]; q = abs(a); sg = np.sign(a)
            if p["luva"]:                                                                      # två sidstycken hopsydda längs hjässan: rundad bak, rak framkant
                x = sg * .082 * kk * np.sin(np.pi / 2 * min(1, q / .42)); y = .020 + .175 * kk * max(0, q - .10) / .90; z = v * hojd - .055 * (1 - v) * max(0, q - .5) * 2; topp = max(0, (v - .62) / .38); x *= np.sqrt(max(0, 1 - topp ** 2)); z -= .045 * topp * max(0, .35 - q) / .35; w = min(1, v * 3) ** .8; P = bas * (1 - w) + np.array([x, y, z]) * w
            else: P = bas + np.array([bas[0] * .10 * v, .006 * v, hojd * v * (1 - .25 * q ** 3)])
            if p["luva"] and r == rader and k > n // 2: nya.append(nya[n - 1 - k]); continue      # hjässans söm
            nya.append(len(V)); V.append(tuple(P))
        for k in range(n - 1):
            for f, uv in (((forra[k], forra[k + 1], nya[k + 1]), ((k, r - 1), (k + 1, r - 1), (k + 1, r))), ((forra[k], nya[k + 1], nya[k]), ((k, r - 1), (k + 1, r), (k, r)))):
                if len(set(f)) == 3: T.append(np.array(f)); UV.append([(L[i], j / rader * hojd, 2) for i, j in uv])
        forra = nya
    if p["luva"] and p["hang"] == "luva": G["hank"] = [int(forra[k]) for k in range(n // 2 - 5, n // 2 + 1)]
    V = [tuple(q) for q in np.array(V) - [0, 0, np.array(V)[G["hank"]][:, 2].max()]]
    G["overkant"] = [int(i) for i in forra]
    return np.array(V), np.array(T), np.array(UV), G


if __name__ == "__main__":
    ut = Path(sys.argv[1]); ut.mkdir(parents=True, exist_ok=True)
    for i, (n, p) in enumerate(PLAGG.items()):
        V, T, UV, G = gor(n, p, np.random.default_rng(40 + i)); np.savez(ut / f"{n}.npz", V=V, T=T, UV=UV, G=json.dumps(G), p=json.dumps(p)); print(n, len(V), "punkter", len(T), "trianglar, hank", len(G["hank"]), "överkant", len(G["overkant"]))
