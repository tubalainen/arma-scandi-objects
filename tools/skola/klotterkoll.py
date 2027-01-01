"""Klottret mot allt annat på väggen: inget klotter får ligga bakom eller korsas av en hylla, ett skåp, en skylt, en dörrkarm eller ett annat klotter.
    python tools/skola/klotterkoll.py [fritt]        fritt: letar en ledig plats på samma vägg och skriver den i vaggsaker/rattat.json; kör sedan gen_skola.py
Mäter den färdiga skolan med klotter. Varianten utan klotter har samma möbler och inget av texterna. Körs sist i gen_skola.py."""
import re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]
import krock as K  # noqa: E402
MARG, DJUP, SNETT = .03, .70, .40                        # luft runt texten, hur långt ut från väggen en sak räknas som framför, och hur långt åt sidan en djup sak skymmer
TEXT = "SO_Skola_Text_"; FURN = "Prefabs/Structures/Houses/Nordic/Furniture/SO_Skola_Tegel_furniture.et"
RUTA = {"Pamatujeme": (640, 575, 968, 692), "FIA": (780, 80, 992, 230), "Peace": (392, 690, 642, 920), "Everon": (70, 40, 440, 290), "Anarchy": (683, 710, 1002, 1020)}      # make_klotter.py
YTA = {"Pamatujeme": (621, 555, 986, 712), "FIA": (756, 52, 1012, 256), "Peace": (370, 639, 662, 968), "Everon": (-13, -16, 524, 346), "Anarchy": (683, 710, 1002, 1020)}      # modellens ruta i atlasen


def tusch(x):
    """Modellens ruta beskuren till själva texten: fyra hörn i husets koordinater"""
    from PIL import Image
    t = (K.P.MOD / x["arv"]).read_text(encoding="utf-8"); sort = re.search(r"Graffiti_(\w+?)_V1", t)[1]; atlas = re.search(r"SO_Skola_Text(\w)_", t)[1]
    bild = Image.open(K.P.MOD / f"Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_{'Text' if atlas == 'A' else 'Klotter' + atlas}_A.tif").convert("L"); R = RUTA[sort]; Y = YTA[sort]
    b = bild.crop(R).point(lambda v: 255 * (v > 90)).getbbox(); b = (b[0] + R[0], b[1] + R[1], b[2] + R[0], b[3] + R[1])
    m = K.mesh(x["xob"]).reshape(-1, 3); lo, hi = m.min(0), m.max(0); c = (lo + hi) / 2; s = (hi[0] - lo[0]) / (Y[2] - Y[0]); mx, my = (Y[0] + Y[2]) / 2, (Y[1] + Y[3]) / 2
    return np.array([[c[0] + sx * (u - mx) * s, c[1] - (v - my) * s, c[2]] for sx in (1,) for u in (b[0], b[2]) for v in (b[1], b[3])]) * x["s"] @ x["R"].T + x["t"]


def las(hus="SO_Skola_Tegel"):
    spar, K.PLATT = K.PLATT, re.compile(r"^(SO_Skola_(Slitage|Dorrslit)|Glass_)")
    try: S = K.saker(hus); D = {tuple(x["vag"]): x for x in K.P.delar(K.P.rel(hus), True)}
    finally: K.PLATT = spar
    L = [x for x in S if x["namn"].startswith(TEXT)]
    for x in L:
        n = x["R"] @ (0, 0, 1); x["a"] = a = int(np.abs(n).argmax()); x["b"] = 2 - a; x["ut"] = float(np.sign(n[a])); q = tusch(D[tuple(x["vag"])]); x["tlo"], x["thi"] = q.min(0), q.max(0)
    return S, L


def framfor(S, k, lo, hi):
    """Saker framför texten lo–hi, sedda rakt framifrån eller snett längs väggen. En hylla som sticker ut 30 cm skymmer text upp till 30 cm åt sidan."""
    a, b = k["a"], k["b"]; yta = (lo[a] + hi[a]) / 2; ut = {}
    for s in S:
        if s is k or s["namn"] in ("huset", "Barracks_E_03_INT_Details"): continue
        T = s["T"]; d = (T[:, :, a] - yta) * k["ut"]; platt = bool(re.search(r"Text_|Skylt|Anslag|Sign|Poster|Tavla|Affisch", s["namn"]))
        if s["namn"].startswith(TEXT): tl, th = s["tlo"], s["thi"]; traff = abs((tl[a] + th[a]) / 2 - yta) < .05 and all(tl[i] < hi[i] + MARG and th[i] > lo[i] - MARG for i in (1, b)); ut.update({s["namn"]: 0.} if traff else {}); continue
        m = (d.max(1) > (-.02 if platt else .012)) & (d.min(1) < DJUP)
        if not m.any(): continue
        T, d = T[m], d[m].max(1); sid = MARG + np.minimum(np.maximum(d, 0), SNETT) * (not s["namn"].startswith(("Toilet", "Door_Toilet")))      # i toalettbåset läser man texten rakt framifrån
        m = (T[:, :, 1].min(1) < hi[1] + MARG) & (T[:, :, 1].max(1) > lo[1] - MARG) & (T[:, :, b].min(1) < hi[b] + sid) & (T[:, :, b].max(1) > lo[b] - sid)
        if m.any(): ut[s["namn"]] = round(float(d[m].max()), 2)
    return ut


def vagg(H, k, p):
    """Väggens yta vid punkterna p: avståndet från k:s plan, räknat ut i rummet. None där väggen saknas."""
    a, b = k["a"], k["b"]; ut = []
    for q in p:
        A, B, C = (H[:, i][:, [b, 1]] - (q[b], q[1]) for i in range(3)); kors = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        w = np.stack([kors(B, C), kors(C, A), kors(A, B)], 1); s = w.sum(1); m = ((w >= 0).all(1) | (w <= 0).all(1)) & (abs(s) > 1e-9)
        d = ((H[m][:, :, a] * w[m][:, [0, 1, 2]] / s[m, None]).sum(1) - k["t"][a]) * k["ut"]; d = d[abs(d) < .25]; ut.append(float(d.max()) if len(d) else None)
    return ut


def fritt(S, k, langt=14.0):
    """Närmaste lediga plats på samma vägg och våning: inget framför, hel och plan vägg bakom, helst samma höjd"""
    a, b = k["a"], k["b"]; H = S[0]["T"]; H = H[(H[:, :, a].min(1) < k["t"][a] + .25) & (H[:, :, a].max(1) > k["t"][a] - .25)]; ute = abs(k["t"][a]) > 5 and not (a == 0 and abs(k["t"][0]) < 26); golv, lag, hog = (0, .8, 1.7) if ute else (max(g for g in (.90, 4.32, 7.75) if g < k["t"][1]), 1.0, 1.85); kand = []
    for dy in (0, -.1, -.2, -.3, -.45, -.6, .2):
        y = k["t"][1] + dy - golv
        if lag <= y <= hog: kand += [(abs(dx) + 1.5 * abs(dy), dx, dy) for dx in np.arange(-langt, langt + .01, .25)]
    for _, dx, dy in sorted(kand):
        D = np.zeros(3); D[b], D[1] = dx, dy; lo, hi = k["tlo"] + D, k["thi"] + D
        P = [[0, y, 0] for y in (lo[1], (lo[1] + hi[1]) / 2, hi[1]) for _ in range(5)]
        for i, q in enumerate(P): q[b] = lo[b] + (hi[b] - lo[b]) * (i % 5) / 4
        v = vagg(H, k, P)
        if None in v or max(v) - min(v) > .025 or abs(max(v)) > .06 or framfor(S, k, lo, hi): continue
        D[a] = (max(v) + .01) * k["ut"]; return D, max(v) - min(v)


if __name__ == "__main__":
    S, L = las(); fel = 0; flytt = {}
    for k in L:
        f = framfor(S, k, k["tlo"], k["thi"])
        if not f: continue
        fel += 1; print("KLOTTER SKYMT", k["namn"][len(TEXT):], k["t"].round(2).tolist(), "text", k["tlo"].round(2).tolist(), k["thi"].round(2).tolist(), "ut", "xyz"[k["a"]], int(k["ut"]), "<-", f, flush=True)
        if "fritt" in sys.argv:
            r = fritt(S, k)
            if r: k["tlo"], k["thi"] = k["tlo"] + r[0], k["thi"] + r[0]; flytt[k["vag"][-1]] = (k["namn"], k["t"], k["t"] + r[0]); print("   ledig plats:", (k["t"] + r[0]).round(3).tolist(), "flytt", r[0].round(3).tolist(), flush=True)
            else: print("   INGEN ledig plats")
    if flytt:
        import json, ratta; alla = json.loads(ratta.FIL.read_text(encoding="utf-8")); R = alla[FURN]; text = (K.P.MOD / FURN).read_text(encoding="utf-8")
        for g, (n, _, till) in flytt.items():
            nu = re.search(rf'ID "{g}"\n(?:   [^\n]*\n)*?   coords ([^\n]+)', text)[1]; R[g] = {**R.get(g, {"namn": n, "fran": nu}), "till": " ".join(f"{v:.3f}".rstrip("0").rstrip(".") for v in till), "varfor": "skymt av hylla, skåp eller fönster"}
        ratta.FIL.write_text(json.dumps(alla, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(f"KLOTTER: {len(L)} texter mätta, {fel} skymda", "FEL" if fel else "OK"); sys.exit(bool(fel))
