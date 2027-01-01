"""Småsaker som står i varandra eller svävar: python tools/feedback/smasaker.py SO_Hus …   (bara saker under 75 cm; det som sitter på vägg räknas inte som svävande)"""
import sys; from pathlib import Path  # noqa: E401,E702
H = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(H / "skola"), str(H / "feedback"), str(H / "vaggsaker")]
import numpy as np, krock as K  # noqa: E401,E402


def kolla(hus):
    L = [x for x in K.saker(hus) if "Slit" not in x["namn"] and "Dekal" not in x["namn"]]; S = [x for x in L if max(x["hi"] - x["lo"]) < .75 and x["namn"] != "huset" and min(x["hi"] - x["lo"]) > .012]; ut = []
    for i, a in enumerate(S):
        for b in S[i + 1:]:
            if (np.minimum(a["hi"], b["hi"]) - np.maximum(a["lo"], b["lo"])).min() > .008 and a["vag"][:-1] == b["vag"][:-1]:
                d = K.djup(a["T"], b["T"], a["lo"], a["hi"], b["lo"], b["hi"])[0]
                if d >= .015: ut.append(("I VARANDRA", a["namn"], b["namn"], a["lo"].round(2).tolist(), a["hi"].round(2).tolist(), round(d * 100, 1)))
        lo, hi = a["lo"], a["hi"]; y0 = None; m = np.array([.03, 0, .03])
        for b in L:
            if b is a or (b["lo"] > hi + m).any() or (b["hi"] < lo - m).any(): continue
            if len(K._ta(b["T"], lo - .03, hi + .03)): y0 = 1; break                # rör vid något: hängd, lutad eller ställd
        if not y0: ut.append(("SVÄVAR", a["namn"], "", lo.round(2).tolist(), hi.round(2).tolist(), 0))
    return ut


if __name__ == "__main__":
    for h in sys.argv[1:]:
        for r in kolla(h): print(h, *r)
