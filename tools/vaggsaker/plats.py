r"""Väljer nya platser åt väggsaker ur mätningens fria platser (F-raderna) och skriver rattat.json. Utan Workbench.
    python tools\vaggsaker\plats.py lista <omgång> <hus> [nr,nr]   fria platser per vägg, ritat som text (+X åt vänster för den som tittar)
    python tools\vaggsaker\plats.py gor                            flytt.py (HUS -> flyttar) blir rattat.json
Flyttar i flytt.py, per hus och nummer: dict(dx=, dy=, dz=) i sakens egna axlar, eller vid=<nr> (samma vägg och plan som en annan sak, med dx, dy),
eller bort=True. ut= avstånd i m från kollisionsväggen till sakens baksida."""
import json, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import platt as P  # noqa: E402
TMP = P.ROOT / ".tmp/vaggsaker"


def las(omg):
    return json.loads((TMP / omg / "dom.json").read_text(encoding="utf-8"))


def ram(x, mitt=(0, 0)):
    b = np.array(x["b"]) * x["sk"]; return b[0] + mitt[0], b[1] + mitt[1], b[3] + mitt[0], b[4] + mitt[1]


def grannar(x, alla):
    """Andra väggsakers rektanglar i x:s plan."""
    ut = []; f, h, o = np.array(x["fram"]), np.array(x["hoger"]), np.array(x["o"])
    for y in alla:
        if y is x or np.dot(y["fram"], f) < .95 or abs(np.dot(np.array(y["o"]) - o, f)) > .15:
            continue
        d = np.array(y["o"]) - o; ut.append((y["nr"], ram(y, (float(d @ h), float(d[1])))))
    return ut


def fria(x, alla, marg=.08):
    g = grannar(x, alla); ut = []
    for dx, dy, z in x["fria"]:
        r = ram(x, (dx, dy))
        if all(r[2] + marg < q[0] or r[0] - marg > q[2] or r[3] + marg < q[1] or r[1] - marg > q[3] for _, q in g):
            ut.append((dx, dy, z))
    return ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "lista":
        alla = las(sys.argv[2])[sys.argv[3]]; vill = set(map(int, sys.argv[4].split(","))) if len(sys.argv) > 4 else None
        for x in alla:
            if vill and x["nr"] not in vill or not vill and not x["fria"]:
                continue
            f = {(round(a / .15), round(b / .15)): z for a, b, z in fria(x, alla)}; r = {(round(a / .15), round(b / .15)) for a, b, _ in x["fria"]}
            print(f"{x['nr']} {x['namn']} {np.round(x['o'], 2)} fram {np.round(x['fram'], 1)} vägg {x['vagg']} grannar {[(n, round((q[0] + q[2]) / 2, 2)) for n, q in grannar(x, alla)]}")
            for iy in (2, 1, 0, -1, -2):
                print(f"   {iy * .15:+.2f} " + "".join("O" if (ix, iy) == (0, 0) and (ix, iy) in f else "X" if (ix, iy) == (0, 0) else "o" if (ix, iy) in f else "-" if (ix, iy) in r else "." for ix in range(30, -31, -1)))
        raise SystemExit
    sys.path.insert(0, str(HERE)); import flytt  # noqa: E402
    from collections import defaultdict
    ut = defaultdict(dict); text = {}
    for (omg, hus), lista in flytt.FLYTT.items():
        alla = {x["nr"]: x for x in las(omg)[hus]}; d = P.delar(P.rel(hus))
        for nr, m in lista.items():
            x = alla[nr]; o = np.array(x["o"]); tr = [q for q in d if abs(q["t"] - o).max() < .004 and x["namn"] in q["arv"]]
            if len(tr) != 1:
                print("HITTAR INTE", hus, nr, x["namn"], len(tr)); continue
            q = tr[0]; far = next((p for p in d if p["vag"] == q["vag"][:-1]), None)
            R0, t0, s0 = (far["R"], far["t"], far["s"]) if far else (np.eye(3), np.zeros(3), 1.0)
            fil = [f for f in P.MOD.joinpath("Prefabs").rglob("*.et") if q["id"] in text.setdefault(f, f.read_text(encoding="utf-8", errors="replace"))]
            gamla = R0.T @ (q["t"] - t0) / s0
            traff = []
            for f in fil:
                for mm in re.finditer(r'ID "%s"\n(?:[^\n]*\n){0,4}?\s*coords ([-\d. e]+)\n' % q["id"], text[f].replace("\r\n", "\n")):
                    if np.abs(np.array([float(v) for v in mm[1].split()]) - gamla).max() < .004:
                        traff.append((f, mm[1].strip()))
            arvt = not traff and len(fil) == 1
            if arvt:
                traff = [(fil[0], " ".join(f"{v:.4f}" for v in gamla))]
            if not traff:
                print("INGEN FIL", hus, nr, x["namn"], q["id"], np.round(gamla, 3), [f.name for f in fil]); continue
            rad = dict(namn=x["namn"], hus=hus, varfor=m.get("varfor", ""), **({"arvt": True} if arvt else {}))
            if m.get("bort"):
                rad["bort"] = True
            else:
                v = alla[m["vid"]] if "vid" in m else x; vo, f_, h_ = np.array(v["o"]), np.array(v["fram"]), np.array(v["hoger"]); ny = vo + h_ * m.get("dx", 0) + np.array([0, m.get("dy", 0), 0]) + f_ * m.get("dz", 0)
                if "ut" in m:                                        # baksidan ut m framför kollisionsväggen
                    fb = np.array(v["b"]) * v["sk"]; plan = float((vo @ f_) + fb[5] + (m["z"] if "z" in m else v["vagg"])); bak = float(np.array(x["b"])[2] * x["sk"])
                    ny = ny + f_ * (plan + m["ut"] - bak - float(ny @ f_))
                lok = R0.T @ (ny - t0) / s0; rad["till"] = " ".join(f"{a:.4f}".rstrip("0").rstrip(".") for a in lok)
                if "vid" in m:
                    yaw = lambda f: np.degrees(np.arctan2(f[0], f[2]))    # noqa: E731
                    rad["angles"] = f"0 {(yaw(R0.T @ f_)) % 360:.3f} 0"
                if "skala" in m:
                    rad["scale"] = m["skala"]
            for f, c in traff:
                ut[f.relative_to(P.MOD).as_posix()][q["id"]] = dict(rad, fran=c)
            print(f"{hus} {nr} {x['namn']}: {traff[0][1]} -> {rad.get('till', 'bort')}  {[f.name for f, _ in traff]}")
    for f, m in flytt.OVRIGT.items():
        ut[f].update(m)
    (HERE / "rattat.json").write_text(json.dumps(ut, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
