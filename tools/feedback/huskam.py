"""Kameror för saker som rättats i husen (rattat.json jämfört med origin/main, plus EXTRA): en bild per grupp av saker som står nära varandra.

    python tools/feedback/huskam.py [hus ...]     -> huskam.json {hus: {bildnamn: ["x y z", "x y z", [saker]]}}
Kameran står på golvet i ögonhöjd där flest hörn av sakerna syns, minst 25 cm från allt. Används av prov.py (stegen husen1-3)."""
import json, re, subprocess, sys  # noqa: E401
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; UT = HERE / "huskam.json"
sys.path[:0] = [str(HERE), str(ROOT / "tools/skola"), str(ROOT / "tools/vaggsaker")]
import sitter as S  # noqa: E402
EXTRA = {"SO_Forskola_01": ["85EB89E6EFA090DB"], "SO_Brandstation_01": ["3EC69E951E99C348"], "SO_Ladugard_01": ["602F2FC23D208BB7", "B101F58463FDFA28"], "SO_Garage_Gul": ["DB32EC2A5CB7D7AB"], "SO_Stadshus_02": ["FC39DD5A024A4468", "C630EC55B66C0ABD"]}
VISA = {"SO_Villa60_PanelGul": "SO_Villa60_TegelRod"}


def andrade():
    gam = json.loads(subprocess.run(["git", "show", "origin/main:tools/vaggsaker/rattat.json"], cwd=ROOT, capture_output=True).stdout.decode("utf-8"))
    ny = json.loads((ROOT / "tools/vaggsaker/rattat.json").read_text(encoding="utf-8")); H = {k: set(v) for k, v in EXTRA.items()}
    for f, v in ny.items():
        for i, r in v.items():
            if gam.get(f, {}).get(i) != r and not r.get("bort"):
                H.setdefault(VISA.get(r["hus"], r["hus"]), set()).add(i)
    return H


def kameror(hus, ids):
    L = S.K.saker(hus); M = [x for x in L if x["vag"] and x["vag"][-1] in ids]; kvar = list(M); ut = {}; fel = ids - {x["vag"][-1] for x in M}
    if fel: print("  hittas inte:", fel)
    mitt = lambda x: (x["T"].reshape(-1, 3).min(0) + x["T"].reshape(-1, 3).max(0)) / 2
    while kvar:
        a = kvar[0]; g = [x for x in kvar if np.linalg.norm(mitt(x) - mitt(a)) < 1.3]; bast = None
        c = np.mean([mitt(x) for x in g], 0); T, I = S.kring(L, a, 3.2); q = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 4e-4; T, I = T[q], I[q]      # trianglar under 2 cm² skymmer inget
        for r in (1.3, 1.8, 2.5):
            for v in np.radians(range(0, 360, 30)):
                for h in (1.65, 1.2):
                    golv = a["T"].reshape(-1, 3)[:, 1].min() if c[1] < a["t"][1] + 9 else 0
                    k = np.array([c[0] + r * np.cos(v), 0, c[2] + r * np.sin(v)]); d, _ = S.stralar(np.array([[k[0], c[1] + .25, k[2]]]), np.array([[0., -1, 0]]), T, I, 3.2)
                    if not np.isfinite(d[0]): continue
                    k[1] = c[1] + .25 - d[0] + h
                    R = np.array([[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [.7, 0, .7], [-.7, 0, .7], [.7, 0, -.7], [-.7, 0, -.7]], float); d, _ = S.stralar(np.tile(k, (9, 1)), R, T, I, .25)
                    if np.isfinite(d).any(): continue
                    mal, ag = [], []
                    for x in g:
                        P = x["T"].reshape(-1, 3); lo, hi = P.min(0), P.max(0); m = (lo + hi) / 2
                        for s in [(0, 0, 0)] + [(i, j, l) for i in (-.7, .7) for j in (-.7, .7) for l in (-.7, .7)]: mal.append(m + (hi - lo) / 2 * np.array(s)); ag.append(x)
                    D = np.array(mal) - k; ln = np.linalg.norm(D, axis=1); d, nr = S.stralar(np.tile(k, (len(D), 1)), D / ln[:, None], T, I, 4.5)
                    syn = [not np.isfinite(e) or e > l - .03 or L[i] is x for e, l, i, x in zip(d, ln, nr, ag)]; p = np.mean(syn) - .06 * r - (.05 if h < 1.5 else 0)
                    if bast is None or p > bast[0]: bast = (p, k.copy(), np.mean(syn))
        namn = f"{hus[3:]}_{len(ut):02d}"
        if bast: ut[namn] = [" ".join(f"{q:.2f}" for q in bast[1]), " ".join(f"{q:.2f}" for q in c), [x["namn"] for x in g]]; print(f"  {namn} syns {bast[2] * 100:.0f} %", [x["namn"] for x in g], flush=True)
        else: print("  INGEN KAMERA", [x["namn"] for x in g], c.round(2).tolist())
        kvar = [x for x in kvar if not any(x is y for y in g)]
    return ut


if __name__ == "__main__":
    import os; from concurrent.futures import ProcessPoolExecutor  # noqa: E401,E702
    H = andrade(); val = sys.argv[1:] or sorted(H); J = json.loads(UT.read_text(encoding="utf-8")) if UT.exists() else {}
    with ProcessPoolExecutor(int(os.environ.get("N", 4))) as ex:
        for h, r in zip(val, ex.map(kameror, val, [H[h] for h in val])): J[h] = r; print(h, len(H[h]), "saker,", len(r), "bilder", flush=True)
    UT.write_text(json.dumps(J, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print(sum(len(v) for v in J.values()), "bilder,", len(J), "hus")
