r"""Möbler och föremål i skolan mot allt annat i huset: husets väggar, pelare, rör och bänkar, elementen, fönstren, dörrarna (även när de slår) och varandra.

Räknar på de riktiga trianglarna och på delarnas riktiga lägen, även dem som spelet hänger på husmodellens fästpunkter (vaggsaker\ben.py).
Den gamla kontrollen i inredning.py jämför bara lådor ur möbelfilen; elementen i rummen ligger i husets grundfil och syntes aldrig där (ägaren 2027-01-01).
    python tools\skola\krock.py [SO_Skola_Tegel] [alla]      alla: även spelets egna saker mot varandra
Körs sist i gen_skola.py, som stannar om något skär in."""
import json, os, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "tools/vaggsaker"), str(ROOT / "tools/feedback"), str(HERE)]
import platt as P, spelfil as S, xobgeo as X  # noqa: E401,E402
STEG = (.004, .008, .015, .02, .03, .05, .08, .12, .18, .25, .35); DJUP, SAK, LUFT = .02, .008, .030                                                          # så mycket får en möbel gå in i huset (golvlisten) och två saker i varandra (4 mm går fritt, ett tunt bordsben gör det inte); så mycket luft ska det vara till ett element
PLATT = re.compile(r"^(SO_Skola_(Text|Slitage|Dorrslit|Anslag)|Glass_)")          # dekaler och glas ligger på ytan de sitter på
EGNA = json.loads((HERE / "mobler.json").read_text(encoding="utf-8")); _mesh = {}


def namn(x): return x["arv"].rsplit("/", 1)[-1][:-3]


def mesh(xob):
    if xob not in _mesh:
        ps, ts, n = [], [], 0
        try: g = X.geo(S.las(xob), 0)
        except Exception: g = []
        for _, p, t in g: ps.append(p); ts.append(t.astype(int) + n); n += len(p)
        _mesh[xob] = np.concatenate(ps).astype(float)[np.concatenate(ts)] if ts and sum(map(len, ts)) else None; m = EGNA.get(Path(xob).stem); f = (P.MOD / xob).with_suffix(".fbx"); t = _mesh[xob]
        if m and f.exists() and (t is None or np.abs(np.r_[t.min((0, 1)), t.max((0, 1))] - m).max() > .01):       # modellen är ombyggd men inte importerad än: mät .fbx-filen
            import fbx; u = ROOT / f".tmp/krock_{os.getpid()}.npz"; u.parent.mkdir(exist_ok=True); fbx.blender("plan", f, f"ut={u}"); _mesh[xob] = np.load(u)["T0"] * (-1, 1, -1); u.unlink(missing_ok=True); print("mäter .fbx i väntan på import:", f.name)
    return _mesh[xob]


def saker(hus):
    """[dict(namn, T: trianglar i husets koordinater, lo, hi, grupp, ny)] där en grupp är en möbel med allt som hör till den"""
    D = P.delar(P.rel(hus), True); F = {x["id"] for x in D if "_furniture" in x["arv"]}; ut = []
    for x in D:
        m = mesh(x["xob"]) if x["xob"] else None; n = namn(x) if x["arv"] else "huset"
        if m is None or PLATT.match(n) or "_furniture" in n: continue
        if x["saknas"]: print("KROCK fästpunkt saknas:", n, x["piv"]); continue
        T = (m.reshape(-1, 3) * x["s"] @ x["R"].T + x["t"]).reshape(-1, 3, 3)
        ut.append(dict(namn=n, T=T, lo=T.min((0, 1)), hi=T.max((0, 1)), vag=x["vag"], R=x["R"], t=x["t"], komp=x["komp"], furn=len(x["vag"]) > 2 and x["vag"][1] in F))
    ut[0]["namn"] = "huset"; return ut


def _kant(A, B):
    """Punkterna där A:s kanter går genom B:s trianglar"""
    o = A.reshape(-1, 3); r = np.roll(A, -1, 1).reshape(-1, 3) - o; ut = []
    e1, e2, v0 = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0], B[:, 0]; Blo, Bhi = B.min(1), B.max(1); a, b = np.minimum(o, o + r), np.maximum(o, o + r)
    for s in range(0, len(o), 400):
        I, J = np.nonzero(((a[s:s + 400, None] <= Bhi[None] + 1e-6) & (b[s:s + 400, None] >= Blo[None] - 1e-6)).all(2)); I = I + s
        if not len(I): continue
        p = np.cross(r[I], e2[J]); d = (e1[J] * p).sum(1)
        with np.errstate(all="ignore"):
            w = o[I] - v0[J]; u = (w * p).sum(1) / d; q = np.cross(w, e1[J]); v = (r[I] * q).sum(1) / d; t = (e2[J] * q).sum(1) / d
            k = (np.abs(d) > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)
        ut.append(o[I][k] + r[I][k] * t[k, None])
    return np.concatenate(ut) if ut else np.zeros((0, 3))


def _ta(T, lo, hi): return T[((T.min(1) <= hi) & (T.max(1) >= lo)).all(1)]


def djup(A, B, alo, ahi, blo, bhi):
    """Hur långt A måste flyttas (i sidled eller uppåt) för att gå fri från B: (djup, mitten av snittet), 0 om de bara nuddar. En golvlist bakom ett skåp ger så 1,5 cm, inte listens höjd."""
    lo, hi = np.maximum(alo, blo) - 1e-4, np.minimum(ahi, bhi) + 1e-4
    if (hi - lo).min() < .003: return 0., None
    def snitt(v, m):
        a, b = _ta(A + v, lo - m, hi + m), _ta(B, lo - m, hi + m); return np.concatenate([_kant(a, b), _kant(b, a)]) if len(a) and len(b) else np.zeros((0, 3))
    K = snitt(np.zeros(3), 0)
    if not len(K): return 0., None
    for d in STEG:
        for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
            if len(snitt(np.array(v) * d + (0, 0 if v[1] else .025, 0), d + .025)) < 1: return d, K.mean(0)      # 2,5 cm upp: golvet och den rundade golvlisten räknas inte i sidled
    return .5, K.mean(0)


def dorrblad(L):
    """(blad, [vinklar]) för varje dörrblad som spelaren öppnar"""
    for x in L:
        k = x["komp"].get("DoorComponent") or {}; v = k.get("AngleRange")
        if v: yield x, float(str(v).split()[0])


def vrid(T, x, grader):
    a = np.radians(grader); Q = x["R"] @ np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]) @ x["R"].T; return ((T.reshape(-1, 3) - x["t"]) @ Q.T + x["t"]).reshape(-1, 3, 3)


def nyckel():
    """ID -> "våning:rum:möbel:nr" för det vi själva ställt ut"""
    return {v: k.removeprefix("id:klass:").removeprefix("inne:") for k, v in json.loads((HERE / "guids_skola.json").read_text(encoding="utf-8")).items() if k.startswith("id:klass:")}


def tillats(a, b):
    """delar som hör ihop: kranen i handfatet, mössan på hatthyllan"""
    s = {re.sub(r"_[AB]$", "", a), re.sub(r"_[AB]$", "", b)}; return s in ({"Sink_01", "Faucet_01"}, {"SO_Skola_Mossa", "SO_Skola_Krokrad"})


def kontroll(hus="SO_Skola_Tegel", alla=False):
    """[(vad, sak, annan sak, cm, läge)], där sak är en möbel och annan sak vad som helst i huset"""
    L = saker(hus); N = nyckel(); fel = []
    for x in L:
        x["grupp"] = x["vag"][2] if x["furn"] and len(x["vag"]) > 2 else x["vag"][1] if len(x["vag"]) > 1 else ""; x["ny"] = N.get(x["grupp"])
    M = [x for x in L if x["ny"] or alla and x["furn"]]; lo, hi = np.array([x["lo"] for x in L]), np.array([x["hi"] for x in L]); sedda = set()
    for x in M:
        marg = np.array([LUFT, .0, LUFT]); k = np.flatnonzero(((lo < x["hi"] + marg) & (hi > x["lo"] - marg)).all(1))
        for j in k:
            y = L[j]
            if y is x or y["grupp"] == x["grupp"] or tillats(x["namn"], y["namn"]) or (id(y), id(x)) in sedda: continue
            sedda.add((id(x), id(y))); d, c = djup(x["T"], y["T"], x["lo"], x["hi"], y["lo"], y["hi"])
            if d >= (.008 if "Radiator" in y["namn"] else DJUP if y["namn"] in ("huset",) or "INT_Details" in y["namn"] else SAK): fel.append(("skär", x["ny"] or x["namn"], y["ny"] or y["namn"], round(d * 100, 1), c.round(2).tolist()))
            elif "Radiator" in y["namn"] and min(x["hi"] - y["lo"] + marg) > 0 and x["lo"][1] < y["hi"][1]:
                a = _ta(x["T"], y["lo"] - LUFT, y["hi"] + LUFT)
                if len(a): fel.append(("för nära", x["ny"] or x["namn"], y["namn"], 0, ((x["lo"] + x["hi"]) / 2).round(2).tolist()))
    for b, v in dorrblad(L):                                                     # dörrbladen, 10 grader i taget
        r = np.linalg.norm((b["T"].reshape(-1, 3) - b["t"])[:, [0, 2]], axis=1).max(); nara = [x for x in M if (x["lo"][[0, 2]] < b["t"][[0, 2]] + r).all() and (x["hi"][[0, 2]] > b["t"][[0, 2]] - r).all() and x["lo"][1] < b["hi"][1] and x["hi"][1] > b["lo"][1]]
        for x in nara:
            for g in range(10, 91, 10):
                T = vrid(b["T"], b, g * v / 90); d, c = djup(x["T"], T, x["lo"], x["hi"], T.min((0, 1)), T.max((0, 1)))
                if d >= DJUP: fel.append(("dörr", x["ny"] or x["namn"], f"{b['namn']} {g} grader", round(d * 100, 1), c.round(2).tolist())); break
    bord = [x for x in L if re.match(r"Desk|Table|SO_Skola_(Kateder|Grupprumsbord|Matbord|Sybord|Bank_)", x["namn"])]                # stolens framsida är +z i modellen: den ska peka mot det bord den står vid
    for x in L:
        if not x["namn"].startswith("Chair"): continue
        nara = [(np.linalg.norm(v), v, y) for y in bord if abs(y["lo"][1] - x["lo"][1]) < .6 for v in [(np.clip(x["t"], y["lo"], y["hi"]) - x["t"])[[0, 2]]]]; d, v, y = min(nara, key=lambda n: n[0], default=(9, None, None))
        if .05 < d < .6 and v @ x["R"][[0, 2], 2] / d < -.5: fel.append(("bortvänd", x["ny"] or x["namn"], y["ny"] or y["namn"], 0, x["t"].round(2).tolist()))
    return fel


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = [x for x in sys.argv[1:] if x != "alla"] or ["SO_Skola_Tegel", "SO_Skola_Tegel_UtanKlotter"]; n = 0
    for h in a:
        f = kontroll(h, "alla" in sys.argv); n += len(f); print(h, len(f), "fel")
        for x in sorted(f, key=lambda x: (x[0], x[1])): print("  ", *x)
    raise SystemExit(bool(n))
