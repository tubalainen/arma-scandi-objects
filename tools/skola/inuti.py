r"""Går delarna in i varandra INUTI en möbelmodell? krock.py ser bara hela modeller mot varandra; sopkorgen satt ihop med katedern och gick in i bordsbenet (ägaren 2027-01-01).
    python tools\feedback\blend.py tools\skola\inuti.py [regex på möbelnamn]
Varje anrop av en sak (stol, korg, symaskin, böcker ...) är en del, resten är stommen. Saker får stå på varandra: delen lyfts 2 mm innan den jämförs."""
import functools, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
_A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; _T = Path(__file__).resolve().parents[2] / ".tmp/sk"; sys.argv = sys.argv[:1] + ["--", str(_T), str(_T / "mats.json"), str(_T / "x2.json")]   # byggsatsen vill ha sina sökvägar; inget skrivs här
import mobler as M, form  # noqa: E402,E401
from mathutils.bvhtree import BVHTree  # noqa: E402
SAKER = "stol korg ryggsack bocker papper pennfodral pennvaska larobok blyerts symaskin saxar brannare trefot kemflaska hammare klubba handsag kantinlock tallrik kanna saltkar skopar notstall plagg".split()
DEL, djup = [], [0]


def marka(namn, fn):
    @functools.wraps(fn)
    def g(*a, **k):
        if djup[0] or form.LOD: return fn(*a, **k)
        djup[0] = 1; i, j = len(form.MOD.fardiga), len(form.MOD.f)
        try: return fn(*a, **k)
        finally: djup[0] = 0; DEL.append((namn, i, len(form.MOD.fardiga), j, len(form.MOD.f)))
    return g


for n in SAKER:
    if hasattr(M, n): setattr(M, n, marka(n, getattr(M, n)))


def trad(F, dz=0.):
    V, T = [], []
    for f in F:
        n = len(V); V += [(p[0], p[1] + dz, p[2]) for p in f[0]]; T += [(n, n + i, n + i + 1) for i in range(1, len(f[0]) - 1)]
    return (BVHTree.FromPolygons(V, T, all_triangles=True), V, T) if T else None


fel = 0; urval = _A
for namn, (fn, *a) in M.MOBLER.items():
    if re.match("Slitage|Dorrslit|Skylt|Blad|Tavla", namn) or (urval and not re.search(urval[0], namn)): continue
    form.MOD = form.M("x_" + namn); form.MOD.slit = True; form.MOD.rnd = random.Random("Skola_" + namn); form.LOD = 0; form.MOD.nr = 0; random.seed("Skola_" + namn); form.MOD.rnd.seed("Skola_" + namn); DEL.clear()
    try: getattr(M, fn.__name__)(*a)
    except Exception as e: print("FEL vid bygget", namn, repr(e)); fel += 1; continue
    A, B = form.MOD.fardiga, form.MOD.f; tag = lambda f: not re.search("slit|smuts|lack", str(f[3]))     # påmålat slitage ligger på ytan och räknas inte
    iA, iB = set(), set(); D = []
    for nr, (n, i0, i1, j0, j1) in enumerate(DEL):
        iA |= set(range(i0, i1)); iB |= set(range(j0, j1)); D.append((f"{n} {nr}", [f for f in A[i0:i1] + B[j0:j1] if tag(f)]))
    D.append(("stommen", [f for i, f in enumerate(A) if i not in iA and tag(f)] + [f for i, f in enumerate(B) if i not in iB and tag(f)]))
    Q = [(n, trad(F), trad(F, .004)) for n, F in D]; Q = [q for q in Q if q[1]]; n0 = fel
    for i, p in enumerate(Q):
        for q in Q[i + 1:]:
            a1, b1 = (p[2], q[1]), (p[1], q[2]); o = min((x[0].overlap(y[0]) for x, y in (a1, b1, (p[1], q[1]))), key=len)
            if not o: continue
            if "plagg" in p[0] and q[0] == "stommen": continue                                                     # hänger på kroken
            P = [p[1][1][v] for t in {k[0] for k in o} for v in p[1][2][t]]; print(f"  INUTI {namn}: {p[0]} går in i {q[0]} ({len(o)} trianglar) kring " + " ".join(f"{(min(v[k] for v in P) + max(v[k] for v in P)) / 2:.2f}" for k in range(3)) + " | mot " + str([round(f([q[1][1][v][k] for t in {z[1] for z in o} for v in q[1][2][t]]), 3) for k in range(3) for f in (min, max)]) + f" | delens höjd {min(v[1] for v in p[1][1]):.4f}..{max(v[1] for v in p[1][1]):.4f}, antal {[len(x[0].overlap(y[0])) for x, y in (a1, b1, (p[1], q[1]))]}"); fel += 1
    print(namn, len(Q), "delar,", fel - n0, "fel", flush=True)
print("INUTI totalt", fel)
