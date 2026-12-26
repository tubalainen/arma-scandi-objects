r"""Bedömer dörrarna ur mätningen (dorrar.py), utan Workbench.

    python tools\dorrar\bedom.py [hus ...]     -> .tmp\dorrar\resultat.md, .tmp\dorrar\bild\<hus>_<golv>.png
För varje dörr som står helt öppen, var för sig och alla på en gång:
  DÖRR   bladet täcker vägen genom en annan dörröppning (rutan är öppningens bredd och 0,8 m djup på båda sidor)
  KROCK  två blad går in i varandra när de öppnas
  TRAPPA bladet står på eller sveper över trappsteg, eller täcker rutan 0,8 m framför dem
  VÄG    golv som en gubbe (0,6 m bred) når utan bladet men inte med det
  TRÅNGT samma sak för en 0,9 m bred väg"""
import math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent; TMP = HERE.parents[1] / ".tmp/dorrar"
R = .1


def las(f):
    D, P, L, i = [], [], f.read_text(encoding="utf-8").splitlines(), 0
    while i < len(L):
        v = L[i].split()
        if v and v[0] == "D":
            d = [s.split() for s in L[i].split("|")]; n = lambda s: [float(x) for x in s]
            st, op, b, lage = n(d[1]), n(d[2]), n(d[3]), float(d[4][0])
            D.append(dict(nr=int(d[0][1]), prefab=Path(d[0][2].split("}")[-1]).stem, sti=d[0][2], vinkel=float(d[0][3]), st=st, op=op, b=b, lage=lage))
        elif v and v[0] == "P":
            g, x0, z0, nx, nz = float(v[1]), float(v[2]), float(v[3]), int(v[4]), int(v[5])
            a = np.array([L[i + 1 + k].split() for k in range(nz)], dtype=np.int64); i += nz
            tom = a == 99999; kod = np.where(tom, 2, np.mod(a, 10)); h = np.where(tom, 9.0, np.maximum((a - np.mod(a, 10)) / 1000, -g if g > -.5 else -9))                      # marken ligger på husets nollnivå
            P.append(dict(g=g, x0=x0, z0=z0, h=h, kod=kod))
        i += 1
    return D, P


def ram(t, b):
    """Bladets fyra hörn i planet."""
    o, x, z = np.array(t[0:3]), np.array(t[3:6]), np.array(t[6:9])
    return np.array([(o + x * a + z * c)[[0, 2]] for a, c in ((b[0], b[2]), (b[3], b[2]), (b[3], b[5]), (b[0], b[5]))])


def vrid(p, o, v):
    c, s = math.cos(v), math.sin(v); q = p - o
    return o + np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1)


def inuti(p, X, Z, m=0.0):
    """Avstånd <= m till rektangeln p (fyra hörn). Räknar bara i fönstret runt rektangeln."""
    ut = np.zeros(X.shape, bool); x0, z0 = X[0, 0], Z[0, 0]
    i0, i1 = max(0, int((p[:, 0].min() - m - x0) / R)), int((p[:, 0].max() + m - x0) / R) + 2; k0, k1 = max(0, int((p[:, 1].min() - m - z0) / R)), int((p[:, 1].max() + m - z0) / R) + 2
    if i1 > 0 and k1 > 0:
        w = (slice(k0, k1), slice(i0, i1)); ut[w] = _inuti(p, X[w], Z[w], m)
    return ut


def _inuti(p, X, Z, m):
    c = p.mean(0); u, w = p[1] - p[0], p[3] - p[0]; lu, lw = np.linalg.norm(u), np.linalg.norm(w); u, w = u / lu, w / max(lw, 1e-6)
    a, b = abs((X - c[0]) * u[0] + (Z - c[1]) * u[1]) - lu / 2, abs((X - c[0]) * w[0] + (Z - c[1]) * w[1]) - lw / 2
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) <= m


def nabart(ok, h, mini=100):
    """Sammanhängande golv: grannrutor får skilja högst 0,3 m i höjd."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = ok.size; idx = np.arange(n).reshape(ok.shape); A, B = [], []
    for s1, s2 in (((slice(None), slice(None, -1)), (slice(None), slice(1, None))), ((slice(None, -1), slice(None)), (slice(1, None), slice(None)))):
        m = ok[s1] & ok[s2] & (abs(h[s1] - h[s2]) < .3); A.append(idx[s1][m]); B.append(idx[s2][m])
    a, b = np.concatenate(A), np.concatenate(B)
    _, lab = connected_components(coo_matrix((np.ones(len(a), bool), (a, b)), (n, n)), directed=False); lab = lab.reshape(ok.shape)
    lab[~ok] = -1; v, c = np.unique(lab[ok], return_counts=True)
    for k in v[c < mini]:                                                  # ytor under 1 m2: hyllplan, bordsskivor
        lab[lab == k] = -1
    return lab


def bortfall(ok, h, lab0):
    """Golv som hängde ihop före (lab0) men som bladet skär av från resten av samma yta."""
    lab = nabart(ok, h, mini=1); ut = np.zeros_like(ok)
    for k in np.unique(lab0[ok & (lab0 >= 0)]):
        m = ok & (lab0 == k); v, c = np.unique(lab[m], return_counts=True)
        if len(v) > 1:
            ut |= m & (lab != v[c.argmax()])
    return ut


def dorrar(D):
    ut = []
    for d in D:
        if "/Windows/" in d["sti"]:
            continue
        st, op = np.array(d["st"]), np.array(d["op"]); r0, r1 = ram(st, d["b"]), ram(op, d["b"]); o = st[[0, 2]]
        v0, v1 = math.atan2(st[5], st[3]), math.atan2(op[5], op[3]); dv = (v1 - v0 + math.pi) % (2 * math.pi) - math.pi
        lod = abs(op[4]) + abs(op[7]) > .1                                 # portar som fälls upp
        ut.append(d | dict(r0=r0, r1=r1, o=o, dv=dv, lod=lod, y=st[1] + d["b"][1], svep=[vrid(r0, o, dv * k / 12) for k in range(13)], par=None))
    for a in ut:                                                          # parblad: stängda ligger de kant i kant
        for b in ut:
            if a is not b and abs(a["y"] - b["y"]) < .3:
                ca, cb = a["r0"].mean(0), b["r0"].mean(0); u = a["st"][3], a["st"][5]; q = cb - ca
                if abs(q[0] * -u[1] + q[1] * u[0]) < .25 and np.linalg.norm(q) < 1.2 * max(a["b"][3] - a["b"][0], b["b"][3] - b["b"][0]) + .15 and abs(np.dot(u, (b["st"][3], b["st"][5]))) > .95:
                    a["par"] = b["nr"]
    return ut


def variant(d, v):
    """Samma dörr hängd annorlunda: B andra hållet, C andra karmsidan, D halvt varv (båda)."""
    r0, o, dv = d["r0"], d["o"], d["dv"]
    if v[0] in "CD":
        u = np.array([d["st"][3], d["st"][5]]); u /= np.linalg.norm(u); w = np.dot(r0 - o, u); o = o + u * (w.max() + w.min())      # gångjärnet speglat i öppningens mitt
        dv = -dv
    if v[0] in "BD":
        dv = -dv
    if v[1:]:                                                             # C150 = annan karmsida, öppnas 150 grader
        dv = math.copysign(math.radians(float(v[1:])), dv)
    r1 = vrid(r0, o, dv)
    return d | dict(o=o, dv=dv, r1=r1, svep=[vrid(r0, o, dv * k / 12) for k in range(13)])


def ruta(e, djup=.8):
    """Vägen genom öppningen: bladets bredd, djup åt båda håll."""
    r = e["r0"]; c = r.mean(0); u = np.array([e["st"][3], e["st"][5]]); u /= np.linalg.norm(u); w = np.array([-u[1], u[0]]); b = (e["b"][3] - e["b"][0]) / 2 - .05
    return np.array([c - u * b - w * djup, c + u * b - w * djup, c + u * b + w * djup, c - u * b + w * djup]), u, c


def hus(arg, rita=True):
    f, nr, *byt = arg; D, P = las(f); L, namn = dorrar(D), f.stem[5:]; fynd = []; P = P[nr:nr + 1]; L = [variant(d, dict(byt).get(d["nr"], "A")) for d in L]; rita = rita and not byt
    for d in D:
        if abs(d["lage"]) < .98 and "/Windows/" not in d["sti"]:
            fynd.append((d["nr"], "STOPP", f"går bara upp till {d['lage']:.0%}"))
    for p in P:
        nz, nx = p["h"].shape; X, Z = np.meshgrid(p["x0"] + (np.arange(nx) + .5) * R, p["z0"] + (np.arange(nz) + .5) * R); h, plan = p["h"], [d for d in L if abs(d["y"] - p["g"]) < .35 and not d["lod"]]
        lab0 = {k: nabart((p["kod"] <= g) & (h < 5), h) for k, g in (("VÄG", 1), ("TRÅNGT", 0))}; bas = {k: v >= 0 for k, v in lab0.items()}
        gar = nd.binary_dilation(bas["VÄG"], iterations=4)                 # golv som hör till gångbara ytor
        hh = np.where(gar & (h < 5), h, np.nan); lo, hi = nd.minimum_filter(np.where(np.isnan(hh), 99, hh), 7), nd.maximum_filter(np.where(np.isnan(hh), -99, hh), 7)
        niv = np.where(np.isnan(hh), -99, hh)
        # antal olika höjder (6 cm-steg) i 0,7 m-rutan, bara där det finns en höjdskillnad
        antal = np.zeros_like(h); kand = np.argwhere((hi - lo > .24) & (hi - lo < .75))
        for z, x in kand:
            v = niv[max(0, z - 3):z + 4, max(0, x - 3):x + 4]; antal[z, x] = len(np.unique(np.round(v[v > -90] / .06)))
        steg = bas["VÄG"] & (hi - lo > .24) & (hi - lo < .75) & (antal >= 3); lab, n = nd.label(steg, np.ones((3, 3)))
        for k in range(1, n + 1):
            if (lab == k).sum() < 25:
                steg[lab == k] = False
        framfor = nd.binary_dilation(steg, iterations=6) & bas["VÄG"] & ~steg
        p["steg"] = steg; GRAD = np.gradient(np.where(gar & (h < 5), nd.uniform_filter(np.minimum(h, 5), 5), np.nan))
        for d in plan:
            d["sv"] = np.any([inuti(a, X, Z) for a in d["svep"]], 0)
        for d in plan:
            for e in plan:
                if e is d or e["nr"] == d["par"]:
                    continue
                if np.linalg.norm(d["o"] - e["o"]) > 5:
                    continue
                q, u, c = ruta(e); m = inuti(q, X, Z) & inuti(d["r1"], X, Z, .05)
                if m.any():
                    s = (X[m] - c[0]) * u[0] + (Z[m] - c[1]) * u[1]; b = (e["b"][3] - e["b"][0]) / 2; fri = max(s.min() + b, b - s.max())
                    if fri < 2 * b - .25:
                        fynd.append((d["nr"], "DÖRR", f"täcker öppningen till dörr {e['nr']}: {max(0, fri):.2f} av {2 * b:.2f} m kvar"))
                if e["nr"] > d["nr"]:
                    t, s2 = d["sv"], e["sv"]
                    if (t & s2).sum() > 3:
                        oo = (inuti(d["r1"], X, Z, .02) & inuti(e["r1"], X, Z, .02)).any()
                        fynd.append((d["nr"], "KROCK", f"svepet möter dörr {e['nr']}s svep, {(t & s2).sum() / 100:.2f} m2{', och bladen står i varandra öppna' if oo else ''}"))
            sv = d["sv"]
            tr = inuti(d["r1"], X, Z, .05)
            c, u = d["r0"].mean(0), np.array([d["st"][3], d["st"][5]]); fri = abs((X - c[0]) * -u[1] + (Z - c[1]) * u[0]) > .3          # utanför väggen
            mot = sv & fri & (h > p["g"] + .12) & ~(steg | framfor); k = mot.sum()
            if k > 3: fynd.append((d["nr"], "slår i", f"{k / 100:.2f} m2 av svepet är upptaget (högst {np.nanmax(h[mot]) - p['g']:.1f} m)"))
            for yta, text in ((steg, "står på trappsteg"), (framfor, "står framför trappsteg")):
                if (tr & yta).sum() > 2:                                  # bara det som bladet täcker tvärs gångriktningen räknas
                    nara = steg & inuti(d["r1"], X, Z, .6); gz, gx = GRAD; v = np.array([np.nansum(gx[nara]), np.nansum(gz[nara])]); n = np.linalg.norm(v)
                    if n == 0: continue
                    t = v / n; q = np.argwhere(tr & (steg | framfor)) * R; tv = q[:, 1] * -t[1] + q[:, 0] * t[0]; bredd = tv.max() - tv.min()
                    fynd.append((d["nr"], "TRAPPA" if bredd > .3 else "trappa bredvid", f"öppet blad {text}, täcker {bredd:.2f} m av bredden")); break
            for k, g, rad in (("VÄG", 1, .3), ("TRÅNGT", 0, .45)):
                ok = bas[k] & ~inuti(d["r1"], X, Z, rad); bort = bortfall(ok, h, lab0[k])
                if bort.sum() > 50:
                    z, x = np.argwhere(bort).mean(0); fynd.append((d["nr"], k, f"{bort.sum() / 100:.1f} m2 nås inte, kring {p['x0'] + x * R:.1f} {p['z0'] + z * R:.1f}")); break
        for k, rad in (("VÄG", .3), ("TRÅNGT", .45)):
            ok = bas[k].copy()
            for d in plan: ok &= ~inuti(d["r1"], X, Z, rad)
            bort = bortfall(ok, h, lab0[k])
            if bort.any() and np.bincount(nd.label(bort)[0].ravel())[1:].max() > 50:       # flisor bakom öppna blad räknas inte
                ll, n = nd.label(bort); st = [(int((ll == i).sum()), nd.center_of_mass(ll == i)) for i in range(1, n + 1)]
                fynd.append((-1, k, f"alla öppna, golv {p['g']:.2f}: " + "; ".join(f"{a / 100:.1f} m2 kring {p['x0'] + c[1] * R:.1f} {p['z0'] + c[0] * R:.1f}" for a, c in sorted(st, reverse=True)[:8] if a > 50)))
        if rita and plan:
            bild(namn, p, plan, bas, fynd)
    return namn, L, fynd


def bild(namn, p, plan, bas, fynd):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    nz, nx = p["h"].shape; ext = [p["x0"], p["x0"] + nx * R, p["z0"], p["z0"] + nz * R]
    im = np.ones((nz, nx, 3)); im[p["kod"] == 2] = .55; im[p["kod"] == 1] = (.95, .92, .8); im[(p["kod"] < 2) & ~bas["VÄG"]] = (.85, .85, 1); im[p["steg"]] = (.6, .8, 1)
    fig, ax = plt.subplots(figsize=(min(22, nx / 22), min(16, nz / 22) + .5)); ax.imshow(im, origin="lower", extent=ext, interpolation="nearest")
    dal = {n for n, t, _ in fynd if t in ("DÖRR", "KROCK", "TRAPPA", "VÄG")}
    for d in plan:
        for a in d["svep"]: ax.fill(*a.T, color="orange", alpha=.06, lw=0)
        ax.fill(*d["r0"].T, color="k"); ax.fill(*d["r1"].T, color="red" if d["nr"] in dal else "green"); ax.text(*d["r1"].mean(0), str(d["nr"]), color="blue", fontsize=10, weight="bold")
    ax.set_title(f"{namn} golv {p['g']:.2f}"); ax.set_aspect("equal"); (TMP / "bild").mkdir(exist_ok=True); fig.savefig(TMP / "bild" / f"{namn}_{p['g']:.1f}.png", dpi=80, bbox_inches="tight"); plt.close(fig)


def forslag(namn, nummer):
    """Alla fyra sätt att hänga dörrarna i nummer, var för sig."""
    f = TMP / "matt" / f"dorr_{namn}.txt"; D, P = las(f); L = {d["nr"]: d for d in dorrar(D)}; J = []
    for n in nummer:
        i = min(range(len(P)), key=lambda i: abs(P[i]["g"] - L[n]["y"])); J += [(f, i, (n, v)) for v in (sys.argv[4].split(",") if len(sys.argv) > 4 else "ABCD")]
    with ProcessPoolExecutor(8) as ex:
        for (_, _, (n, v)), (_, _, fy) in zip(J, ex.map(hus, J)):
            print(f"{namn} dörr {n} {v}:", "; ".join(f"{t}: {x}" for m, t, x in fy if m == n or f"dörr {n}" in x) or "fri")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "forslag" in sys.argv:
        forslag(sys.argv[2], [int(x) for x in sys.argv[3].split(",")]); raise SystemExit
    F = [f for f in sorted((TMP / "matt").glob("dorr_*.txt")) if len(sys.argv) < 2 or f.stem[5:] in sys.argv[1:]]; T = ["# Dörrar som står i vägen", ""]
    J = [(f, i) for f in F for i in range(max(1, f.read_text(encoding="utf-8").count("\nP ")))]; H = {}
    with ProcessPoolExecutor(8) as ex:
        for namn, L, fynd in ex.map(hus, J):
            H.setdefault(namn, [L, []])[1].extend(fynd)
        for namn, (L, fynd) in H.items():
            T += [f"## {namn}: {len(L)} dörrblad"] + [f"- {'dörr ' + str(n) if n >= 0 else 'huset'} {t}: {x}" for n, t, x in sorted(set(fynd))] + [""]
            T += [f"    {d['nr']:3d} {d['prefab'][:44]:44s} gångjärn {d['o'][0]:7.2f} {d['y']:6.2f} {d['o'][1]:7.2f}  öppen mitt {d['r1'].mean(0)[0]:7.2f} {d['r1'].mean(0)[1]:7.2f}  vinkel {math.degrees(d['dv']):5.0f} par {d['par']}" for d in L] + [""]
    (TMP / "resultat.md").write_text("\n".join(T), encoding="utf-8"); print("\n".join(x for x in T if x[:4] != "    "))
