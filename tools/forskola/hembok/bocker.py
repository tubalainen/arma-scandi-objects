"""Bokrader ur hembok-atlasen (atlas.py), för förskolan och hemmen i stadshusen. Byggsatsen är den form-modul som huset använder.

    with utan(): <den gamla raden>          håller modellens slumpföljd, så att allt annat i modellen blir exakt som förut
    rad(x0, x1, y, z, hojd, djup, sorter)   stående böcker med ryggarna mot +y; y = hyllans bakkant"""
import json, math, random, sys
from contextlib import contextmanager
from pathlib import Path
from mathutils import Vector
import form
BOK = json.loads(Path(__file__).with_name("hembok.json").read_text()); MATT, SORT, RUTA = BOK["matt"], BOK["sorter"], BOK["rutor"]
HEM = ("rom", "rom", "pock", "rom", "fakta", "pock", "kok")


@contextmanager
def utan():
    """Det som byggs inuti tas bort igen, men slumptalen och räknaren har gått vidare."""
    M = form.MOD; a, b, c = len(M.f), len(M.fardiga), len(M.col)
    yield
    del M.f[a:], M.fardiga[b:], M.col[c:]


def yta(P, namn, UV, ut):
    a, b, c, d = RUTA[namn]; P = [Vector(p) for p in P]; n = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); m = sum(P, Vector()) / len(P)
    form.ruta([tuple(p) for p in P], [(a + u * (c - a), b + v * (d - b)) for u, v in UV], "hembok", tuple(n if n.dot(m - Vector(ut)) > 0 else -n))


def bok(namn, x, y, z, b, lut=0., sidor=True, nr=0):
    """En stående bok: x = vänster nederkant, ryggen i y mot +y, b = djup bakåt. lut i radianer åt vänster. Ger bredden längs hyllan."""
    t, h, _ = MATT[namn]; ca, sa = math.cos(lut), math.sin(lut); x += h * sa; L = form.LOD; k = min(.0024, t * .16)
    q = lambda u, v, w: (x + u * ca - v * sa, y - w, z + u * sa + v * ca); m = q(t / 2, h / 2, b / 2); r = min(.0045, t * .2)                                   # noqa: E731
    delar = ((0, 1, 0, 0),) if L == 2 else ((0, .2, r, r * .2), (.2, .8, r * .2, r * .2), (.8, 1, r * .2, r)) if L else ((0, .10, r, r * .42), (.10, .30, r * .42, 0), (.30, .70, 0, 0), (.70, .90, 0, r * .42), (.90, 1, r * .42, r))
    for u0, u1, w0, w1 in delar: yta([q(u0 * t, 0, w0), q(u1 * t, 0, w1), q(u1 * t, h, w1), q(u0 * t, h, w0)], namn, ((1 - u0, 0), (1 - u1, 0), (1 - u1, 1), (1 - u0, 1)), m)
    f = r if L < 2 else 0
    if sidor or L < 2:
        for u, v in ((0, .12), (t, .88)): yta([q(u, 0, f), q(u, 0, b), q(u, h, b), q(u, h, f)], namn, ((v, .03), (v + .05, .03), (v + .05, .97), (v, .97)), m)
    sn = f"snitt{nr % 3}"
    if L: yta([q(0, h, f), q(t, h, f), q(t, h, b), q(0, h, b)], sn, ((0, 0), (1, 0), (1, 1), (0, 1)), m); return t * ca + h * sa
    n_ = .0030; yta([q(k, h - n_, .005), q(t - k, h - n_, .005), q(t - k, h - n_, b - .004), q(k, h - n_, b - .004)], sn, ((0, 0), (min(1, t / .03), 0), (min(1, t / .03), 1), (0, 1)), m)      # bladen 3 mm under pärmarna
    for u0, u1, w0, w1 in ((0, k, f, b), (t - k, t, f, b), (k, t - k, .0006, .006)): yta([q(u0, h, w0), q(u1, h, w0), q(u1, h, w1), q(u0, h, w1)], namn, ((.10, .955), (.16, .955), (.16, .97), (.10, .97)), m)
    for u, s in ((k, 1), (t - k, -1)): yta([q(u, h, .006), q(u, h, b), q(u, h - n_, b), q(u, h - n_, .006)], namn, ((.10, .95), (.14, .95), (.14, .96), (.10, .96)), q(u - s * .01, h, b / 2))             # pärmarnas insidor
    return t * ca + h * sa


def liggande(namn, x, y, z, b, rz=0, nr=0):
    """Bok som ligger ned med ryggen mot +y. x = mitt. Ger tjockleken."""
    t, h, _ = MATT[namn]
    with form.at(x, y, z, rz=rz), form.at(h / 2, 0, 0, ry=-90): bok(namn, 0, 0, 0, b, nr=nr)
    return t


def ny(r, sorter, hojd):
    """En bok som inte redan står i modellen, helst av sorten, annars av någon annan som får plats."""
    M = form.MOD; k = (M.name, form.LOD); anv = M.__dict__.setdefault("bokanv", {}).setdefault(k, set())
    for S in (sorter, ("pock", "rom", "fakta", "kok"), ("barn",)):
        v = [n for s in S for n in SORT[s] if n not in anv and MATT[n][1] <= hojd]
        if v: n = r.choice(v); anv.add(n); return n
    v = [n for s in sorter for n in SORT[s] if MATT[n][1] <= hojd] or SORT["pock"]; return r.choice(v)


def rad(x0, x1, y, z, hojd=.27, djup=.19, sorter=HEM, svit=False, stapel=None, luckor=True):
    """Rad med böcker mellan x0 och x1: ryggarna ungefär i linje, någon indragen, grupper av samma sort, sista boken lutar mot raden, ibland en liggande hög."""
    M = form.MOD; M.bokrad = getattr(M, "bokrad", {}); M.bokrad[form.LOD] = nr = M.bokrad.get(form.LOD, 0) + 1; r = random.Random(f"{M.name}|bok|{nr}"); x, i, bred = x0, 0, x1 - x0; fram = y + djup
    hog = (bred > .42 and r.random() < .55) if stapel is None else stapel; slut = x1 - (.235 if hog else 0); S_ = []
    if svit and hojd >= .247: S_ = [(n, 0) for n in SORT["lex"][::-1]]                                     # uppslagsverket står samlat i ordning
    sort = r.choice(sorter); kvar = r.randint(3, 7); luta = None
    while True:
        if S_: n, _ = S_.pop(0)
        else:
            if kvar == 0: sort, kvar = r.choice(sorter), r.randint(2, 7)
            n = ny(r, (sort,), hojd); kvar -= 1
        t, h, d = MATT[n]; b = min(d, djup)
        a = r.uniform(.10, .20)
        if x + t > slut: break
        if luckor and not S_ and i > 3 and x + t * math.cos(a) + h * math.sin(a) + .02 > slut - .035 and x + t * math.cos(a) + h * math.sin(a) <= slut: bok(n, x, fram - .004, z, b, a, True, i); x = slut; break
        x += bok(n, x, fram - r.choice((0, .002, .004, .006, .014)), z, b, 0., i == 0, i) + r.uniform(.0004, .0016); i += 1
        if luckor and i > 5 and bred > .45 and r.random() < .05 and x + .16 < slut:                         # en utlånad bok: grannen lutar in i luckan
            n = ny(r, (sort,), hojd); h = MATT[n][1]; x += .004; x += bok(n, x, fram - .003, z, min(MATT[n][2], djup), .09, True, i) + .002; i += 1
    if hog:
        zz = z
        for k in range(r.randint(2, 4)): n = ny(r, ("fakta", "kok", "rom"), .228); zz += liggande(n, x1 - .117 + r.uniform(-.004, .004), fram - .012 * r.random(), zz, min(MATT[n][2], djup - .012), r.uniform(-4, 4), k) + .0004


def skivor(x0, x1, y, z, djup=.30):
    """LP-skivor på högkant, fyra ryggar per bit."""
    M = form.MOD; r = random.Random(f"{M.name}|lp|{x0}"); x, i = x0, 0
    while x + .0165 < x1: n = SORT["lp"][(i * 3 + r.randrange(2)) % 8]; x += bok(n, x, y + djup - r.choice((0, .003, .006)), z, min(djup, MATT[n][2]), 0., i == 0, i) + .0006; i += 1
    if form.LOD < 2: bok(SORT["lp"][(i * 3) % 8], x, y + djup - .002, z, min(djup, .31), .07, True, i)
