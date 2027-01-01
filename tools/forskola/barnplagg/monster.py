r"""Barnplaggens mönster, storlek 98-104, ritade i verkliga mått (inte nedskalade vuxenjackor): kortare bål, vida korta ärmar, stor luva i förhållande till axlarna.
    python tools\forskola\barnplagg\monster.py <mapp>      -> <plagg>.npz. Räknar med skolans mönsterkod (tools\skola\klader\monster.py)."""
import json, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skola/klader")); import monster as MO  # noqa: E402
# tyg = (vikt per punkt, böjstyvhet, dragstyvhet, dämpning, tjocklek mot sig själv); fack = halva kroken-till-krok-bredden i kappraden
B = dict(k=.76, hang="hank", fack=.140)
PLAGG = {
    "Galonjacka": dict(B, bredd=.192, langd=.415, arm=.315, avidd=.078, mudd=.058, hals=.064, vinkel=58, oppen=.10, luva=.205, krage=0, tjock=.024, fall=.212, luvlut=0.6, tyg=(.28, 20, 70, 10, .0034, 26)),          # styv, rak, vida ärmar
    "Vinterjacka": dict(B, bredd=.190, langd=.405, arm=.305, avidd=.080, mudd=.044, hals=.064, vinkel=55, oppen=.12, luva=.205, krage=0, tjock=.036, fall=.182, luvlut=-0.8, tyg=(.28, 24, 65, 10, .0042, 24)),       # bullig med resår i midjan
    "Skaljacka_barn": dict(B, bredd=.186, langd=.422, arm=.315, avidd=.074, mudd=.046, hals=.062, vinkel=60, oppen=.16, luva=.200, krage=0, tjock=.020, fall=.196, luvlut=0.5, tyg=(.21, 6, 55, 8, .0030, 22)),
    "Fleecetroja": dict(B, bredd=.176, langd=.385, arm=.300, avidd=.068, mudd=.038, hals=.062, vinkel=61, oppen=.14, luva=0, krage=.052, tjock=.020, fall=.170, tyg=(.25, 24, 45, 12, .0046)),
    # utklädningshörnan: hänger på galge (galge = halva galgens bredd) i stället för mot väggen
    "Brandrock": dict(k=.76, hang="hank", galge=.128, bredd=.188, langd=.440, arm=.300, avidd=.074, mudd=.052, hals=.060, vinkel=55, oppen=.02, luva=0, krage=.046, tjock=.060, fall=.204, tyg=(.28, 22, 70, 10, .0036, 28)),
    "Riddarrock": dict(k=.76, hang="hank", galge=.128, bredd=.182, langd=.452, arm=.285, avidd=.064, mudd=.047, hals=.060, vinkel=55, oppen=.02, luva=0, krage=.024, tjock=.046, fall=.214, luft=2.5, tyg=(.30, 45, 75, 10, .0034, 40)),
}
MO.STEG = .0088; MO.PLAGG.update(PLAGG)


if __name__ == "__main__":
    ut = Path(sys.argv[1]); ut.mkdir(parents=True, exist_ok=True)
    for i, (n, p) in enumerate(PLAGG.items()):
        V, T, UV, G = MO.gor(n, p, np.random.default_rng(140 + i)); np.savez(ut / f"{n}.npz", V=V, T=T, UV=UV, G=json.dumps(G), p=json.dumps(p)); print(n, len(V), "punkter", len(T), "trianglar, hank", len(G["hank"]), V.min(0).round(3), V.max(0).round(3))
