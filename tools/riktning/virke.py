"""UV för avlångt virke (räcken, reglar, läkt): spelets trätexturer har fibrerna längs U, så U följer kroppens längsta kant (ärende 53)."""
from mathutils import Vector


def uv(kropp, yta, n, skala, bredd=.5):
    """kropp = alla hörn i den konvexa delen, yta = ytans hörn, n = ytans normal, skala = meter per UV-enhet.
    None om delen inte är virke (bredare än bredd eller mindre än 2,5 gånger så lång som bred) eller om ytan är ändträ."""
    K, n = [Vector(p) for p in kropp], Vector(n).normalized()
    F = [Vector(p) for p in yta]
    L = max((q - p for i, p in enumerate(K) for q in K[i + 1:]), key=lambda d: d.length)          # rymddiagonalen: nära längdriktningen
    kant = [b - a for a, b in zip(F, F[1:] + F[:1]) if (b - a).length > 1e-6]
    a = max(kant, key=lambda d: abs(d.dot(L)))
    d = a.normalized()
    tvars = max((((p - K[0]) - d * (p - K[0]).dot(d)).length for p in K))
    if tvars > bredd or a.length < 2.5 * tvars:
        return None
    t = n.cross(d)
    return [(p.dot(d) / skala, p.dot(t) / skala) for p in F]
