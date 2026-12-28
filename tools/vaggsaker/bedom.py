r"""Bedömer mätningen från vagg.py, utan Workbench.
    python tools\vaggsaker\bedom.py <omgång> [hus,...]     -> .tmp\vaggsaker\<omgång>\resultat.md, dom.json och ark_<hus>_<n>.jpg
Fel per sak: SKYMD (något närmare än 0,3 m framför), BAKOM (något 0,3 till 0,9 m framför; oftast bara en möbel man går runt), DÖRR (skyms bara med
öppna dörrar), UTANFÖR (ingen vägg bakom en del av saken), INNE (sitter i väggen), LUFT (glapp till väggen), KROCK (två väggsaker över varandra)."""
import json, re, sys
from collections import Counter
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; TMP = ROOT / ".tmp/vaggsaker"
BAK = re.compile(r"NoticeBoardCork")


def las(f):
    T, S, R, K, F = {}, {}, {}, {}, {}
    for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
        v = l.split()
        if not v:
            continue
        if v[0] == "T":
            T[int(v[1])] = " ".join(v[2:])
        elif v[0] == "S":
            d = [[float(x) for x in p.split()] for p in l.split("|")[1:]]
            S[int(v[1])] = dict(nr=int(v[1]), pre=int(v[2]), o=np.array(d[0]), R=np.array(d[1:4]).T, b=np.array(d[4]), sk=d[5][0])
        elif v[0] == "R":
            z = np.array([np.nan if x == "x" else float(x.split("*")[0]) for x in v[4:]]); n = [None if x == "x" else int(x.split("*")[1]) for x in v[4:]]
            R[int(v[1]), int(v[2]), round(float(v[3]), 2)] = (z.reshape(9, 9), np.array([-1 if q is None else q for q in n]).reshape(9, 9))
        elif v[0] == "K":
            K[int(v[1])] = float(v[2])
        elif v[0] == "F":
            F[int(v[1])] = (float(v[2]), [tuple(map(float, x.split(":"))) for x in v[3:]])
    for s in S.values():
        s["namn"] = T[s["pre"]]; s["kort"] = Path(s["namn"].split("}")[-1]).stem
        L = np.linalg.norm(s["R"], axis=0); s["sk"] = s["sk"] if abs(L[0] - s["sk"]) > .01 else float(L[0]); s["R"] = s["R"] / L
    return T, S, R, K, F


def dom(s, T, R, S):
    fel, nr = [], s["nr"]; tj = (s["b"][5] - s["b"][2]) * s["sk"]; kort = lambda i: Path(T.get(int(i), "?").split("}")[-1]).stem
    z, n = R[nr, 0, .03]; bak = z[np.isfinite(z) & (z < .02)]; v = float(np.median(bak)) if len(bak) else None; s["vagg"] = v
    if v is None:
        fel.append(("UTANFÖR", 1.0, "ingen vägg bakom")); return fel
    ute = np.isnan(z) | (z < v - .04)
    if ute.mean() > .015:
        fel.append(("UTANFÖR", float(ute.mean()), ""))
    glapp = -v - tj; s["glapp"] = glapp
    if glapp < -.008 or v > -.0005:
        fel.append(("INNE", 1.0, f"{glapp * 1000:.0f} mm"))
    if glapp > .02:
        fel.append(("LUFT", 1.0, f"{glapp * 1000:.0f} mm"))
    for lage, namn in ((0, "SKYMD"), (1, "DÖRR")):
        m = np.zeros((9, 9), bool); vad = Counter()
        for st in (.03, .3):
            zz, nn = R[nr, lage, st]; q = np.isfinite(zz) & (zz > .004); m |= q; vad.update(kort(i) for i in nn[q])
        if m.any() and not (lage == 1 and any(f[0] == "SKYMD" and f[1] >= m.mean() - .03 for f in fel)):
            fel.append((namn, float(m.mean()), ", ".join(k for k, _ in vad.most_common(3))))
    zz, nn = R[nr, 0, .9]; q = np.isfinite(zz) & (zz > .3)
    if q.mean() > .1:
        fel.append(("BAKOM", float(q.mean()), ", ".join(k for k, _ in Counter(kort(i) for i in nn[q]).most_common(3))))
    for t in S.values():                                                # andra väggsaker i samma plan
        if t is s or abs(t["o"] - s["o"]).max() > 4 or t["R"][:, 2] @ s["R"][:, 2] < .95 or ("Anslag" in t["kort"] + s["kort"] and "NoticeBoardCork" in t["kort"] + s["kort"]):
            continue
        b = t["b"].reshape(2, 3) * t["sk"]; h = np.array([[b[i & 1][0], b[i >> 1][1], b[1][2]] for i in range(4)]) @ t["R"].T + t["o"] - s["o"]; q = h @ s["R"]; A = s["b"] * s["sk"]
        if abs(q[:, 2].mean() - A[5]) < .15:
            ox, oy = min(q[:, 0].max(), A[3]) - max(q[:, 0].min(), A[0]), min(q[:, 1].max(), A[4]) - max(q[:, 1].min(), A[1])
            if ox > 0 and oy > 0:
                fel.append(("KROCK", ox * oy / ((A[3] - A[0]) * (A[4] - A[1])), t["kort"]))
    return fel


def ark(hus, saker, mapp, per=20):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("arial.ttf", 17); W, H = 480, 330; bort = 0
    for i in range(0, len(saker), per):
        del_ = saker[i:i + per]; bild = Image.new("RGB", (4 * W, (len(del_) + 3) // 4 * (H + 44)), "white"); d = ImageDraw.Draw(bild)
        for k, (nr, rad1, rad2) in enumerate(del_):
            f = next((p for p in mapp.glob(f"vagg_{hus}_{nr}.*") if p.suffix != ".txt"), None); x, y = k % 4 * W, k // 4 * (H + 44)
            if f:
                im = Image.open(f).convert("RGB"); b, h = im.size; kv = W / H; bb = min(b, int(h * kv)); im = im.crop(((b - bb) // 2, 0, (b + bb) // 2, h)).resize((W - 4, H)); bild.paste(im, (x, y))
            else:
                bort += 1
            d.text((x + 3, y + H + 2), rad1[:56], "black", font); d.text((x + 3, y + H + 22), rad2[:60], "red", font)
        bild.save(mapp / f"ark_{hus}_{i // per}.jpg", quality=86)
    return bort


def allt(omg, hus=None, rita=True):
    mapp, ut, md = TMP / omg, {}, []
    for f in sorted(mapp.glob("vagg_*.txt")):
        h = f.stem[5:]
        if hus and h not in hus:
            continue
        T, S, R, K, F = las(f); ut[h] = []; blad = []
        for s in S.values():
            fel = dom(s, T, R, S); fri = F.get(s["nr"], (0, []))[1]
            ut[h].append(dict(nr=s["nr"], namn=s["kort"], prefab=s["namn"], o=s["o"].round(4).tolist(), fram=s["R"][:, 2].round(3).tolist(), hoger=s["R"][:, 0].round(3).tolist(), sk=s["sk"], b=s["b"].tolist(), vagg=s.get("vagg"), glapp=s.get("glapp"), k=K.get(s["nr"]), fel=fel, fria=fri))
            blad.append((s["nr"], f"{s['nr']} {s['kort'].removeprefix('SO_')} ({K.get(s['nr'], 0):.1f} m)", "; ".join(f"{a} {b:.0%} {c}" if b < 1 else f"{a} {c}" for a, b, c in fel)))
        md += [f"## {h}: {len(S)} saker, {sum(bool(x['fel']) for x in ut[h])} anmärkta"] + [f"- {x['nr']} {x['namn']} {np.round(x['o'], 2)}: " + "; ".join(f"{a} {b:.0%} {c}" for a, b, c in x["fel"]) for x in ut[h] if x["fel"]] + [""]
        if rita:
            ark(h, blad, mapp)
    (mapp / "dom.json").write_text(json.dumps(ut, ensure_ascii=False), encoding="utf-8"); (mapp / "resultat.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md)); print(Counter(a for h in ut.values() for x in h for a, *_ in x["fel"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); allt(sys.argv[1], set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
