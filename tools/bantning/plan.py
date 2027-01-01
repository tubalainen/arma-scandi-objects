r"""Vilka texturbilder görs mindre, och varför? Bygger på mätningarna i matt.json.

    python tools\bantning\plan.py            -> tools\bantning\plan.json   {bild: [största sida, skäl, pixlar per meter före, fyll]}

Regler: en bild halveras om den ändå har minst 860 pixlar per meter kvar, eller om den knappt innehåller något som försvinner.
Text och varor har alltid stor skillnad och hamnar därför utanför av sig själva. HEL = undantag efter granskning för hand.

matt.json, mätt på 1.0.13: bredd, höjd, MB, medelskillnad, skillnad i procentilerna, två reserverade mått (forlust.py), pixlar per meter (viktat över ytan på alla
modeller som använder bilden, 0 = ingen egen modell) och andel av bilden som ingen modell använder (underlag.py).
"""
import json, re
from pathlib import Path
UT = Path(__file__).with_name("plan.json")
HEL = {"korn i stenen försvinner": r"SO_Miljo_(Grund|Svard|SvardH|Nack|Alg|Lom|Tant)Berg_BCR|SO_Fsk_Golv_BCR",
       "små öar tätt ihop, färgen skulle blöda mellan stenar": r"SO_Miljo_(Byn|KyrkSten|KyrkMur|Vatten|Residens|Park|Gard|Torg2|Pav)_MCR",
       "fina linjer i håret": r"SO_Miljo_SgSjojungfru_\w+"}

ORORD = r"SO_Miljo_(SgVardkas|SgSjosten|Runsten|ResBage|ResMork|ResRod)_(BCR|NMO)|SO_Miljo_(ResTorg|Torg3)_MCR"      # blev synligt suddigare på nära håll i Workbench: helt orörda sedan 1.0.13


def main():
    M = json.loads(Path(__file__).with_name("matt.json").read_text(encoding="utf-8")); f = {b: v[:-2] for b, v in M.items()}; T = {b: v[-2] for b, v in M.items()}; tom = {b: v[-1] for b, v in M.items()}; P = {}
    for b, (w, h, mb, a, p, q, x, y) in f.items():
        n = Path(b).stem; s = max(w, h); nm = n.endswith("_NMO")
        d = T.get(b) or (2400 if "SO_Affisch_" in n else 2000 if re.search("Tavla_(Big|Small)|Kyrkkonst_Bonad", n) else 0) * s / 2048      # bilderna i spelets ramar: A1-affisch, ram cirka 1 m
        k, v = 0, ""
        if re.fullmatch(ORORD, n): continue
        if re.search("_MASK|_VFX", n) or any(re.fullmatch(r, n) for r in HEL.values()): pass
        elif "MLOD" in n and "Tavla" in n: k, v = 2, "visas bara på långt håll"
        elif d / 4 >= 1000: k, v = 2, "tätare än skärmen kan visa"
        elif d / 2 >= 860: k, v = 1, "tätare än skärmen kan visa"
        elif s > 1024 and (p <= 17 and q <= 23 if nm else q <= 9.7) or q <= 3: k, v = 1, "liten skillnad"
        fy = tom.get(b, 0) >= .08
        if k or fy: P[b] = [s >> k, v, round(d), fy]
    UT.write_text("{\n" + ",\n".join(f' "{b}": {json.dumps(v, ensure_ascii=False)}' for b, v in sorted(P.items())) + "\n}\n", encoding="utf-8", newline="\n")
    m = sum(f[b][2] * (1 - (v[0] / max(f[b][:2])) ** 2) for b, v in P.items()); t = sum(f[b][2] * (v[0] / max(f[b][:2])) ** 2 * tom[b] for b, v in P.items() if v[3])
    print(sum(bool(v[1]) for v in P.values()), "bilder mindre, cirka", round(m), "MB;", sum(v[3] for v in P.values()), "får tomma delar utfyllda, cirka", round(t), "MB")


if __name__ == "__main__": main()
