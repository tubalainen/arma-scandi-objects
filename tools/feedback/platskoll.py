r"""Materialplatser: varje SourceMaterial i våra prefabs ska finnas som plats i modellen den gäller, annars händer ingenting och spelets material syns.

    python tools\feedback\platskoll.py [del av sökväg]      avslutar med 1 om något namn är fel

Platsens namn är texten direkt före .emat-sökvägen i modellens HEAD. Modellen söks i samma MeshObject, sedan i arvet, och för
ett överskrivet barn (samma ID, ingen egen förälder) i förälderns barn med det ID:t."""
import functools, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import spelfil as S, xobgeo as X  # noqa: E401,E402
RES = re.compile(r'\{([0-9A-F]{16})\}([^"]*)')
TOK = re.compile(r'"((?:[^"\\]|\\.)*)"|([{}])|([^\s"{}]+)|(\n)')


@functools.lru_cache(None)
def trad(rel):
    """.et som träd: [huvudets ord, barn eller None]"""
    rot = []; stack = [rot]; rad = []
    for m in TOK.finditer(S.text(rel)):
        if m[2] == "{":
            n = [rad, []]; stack[-1].append(n); stack.append(n[1]); rad = []
        elif m[2] == "}" or m[4]:
            if rad: stack[-1].append([rad, None]); rad = []
            if m[2]: stack.pop()
        else:
            rad.append(m[1] if m[1] is not None else m[3])
    return utan_grupp(rot)


def utan_grupp(nn):
    """$grp Typ : "{..}fil.et" { { .. } Namn { .. } }: varje del får gruppens typ och förälder"""
    ut = []
    for h, b in nn:
        if h and h[0] == "$grp": ut += [[h[1:], utan_grupp(c)] for _, c in b if c is not None]
        else: ut.append([h, None if b is None else utan_grupp(b)])
    return ut


def falt(barn, namn):
    return next((n for n in barn or () if n[0] and n[0][0] == namn), None)


def foralder(n):
    return n[0][n[0].index(":") + 1].split("}", 1)[1] if ":" in n[0] and "}" in n[0][n[0].index(":") + 1] else None


def enheter(nod, over=()):
    """alla entiteter i trädet med entiteterna de ligger i, ytterst först"""
    if nod[1] is None: return
    ar = nod[0] and nod[0][0] != "components" and (falt(nod[1], "components") or falt(nod[1], "ID"))
    if ar: yield nod, over
    for b in nod[1]: yield from enheter(b, (*over, nod) if ar else over)


def mesh(nod):
    k = falt(nod[1], "components"); return [b for b in (k and k[1]) or () if b[0] and "MeshObject" in b[0][0]]


def id_(n):
    i = falt(n[1], "ID"); return i and i[0][1]


@functools.lru_cache(None)
def barn(rel):
    return [(n, o) for t in trad(rel) for n, o in enheter(t) if o]


def ursprung(nod, over, rel):
    """samma barn i prefaberna som filen bygger på: [(nod, över, fil)]"""
    if not over: return [(t, (), r) for r in S.kedja(rel)[1:] for t in trad(r)[:1]]
    f = foralder(over[-1]); K = list(S.kedja(f)) if f else []
    for n, o, r in ursprung(over[-1], over[:-1], rel):
        K += [r] + [k for g in [foralder(n)] if g and o for k in S.kedja(g)]
    return [(n, o, r) for r in dict.fromkeys(K) for n, o in barn(r) if id_(n) == id_(nod)]


def modell_i(nod, over, rel):
    """modellen som gäller för en entitet i filen rel"""
    for m in mesh(nod):
        o = falt(m[1], "Object")
        if o: return RES.match(o[0][1])[2] if RES.match(o[0][1]) else None
    f = foralder(nod)
    if f: return av_prefab(f)
    if over and id_(nod):
        for n, o, r in ursprung(nod, over, rel):                                # ärvt barn med samma ID
            x = modell_i(n, o, r)
            if x: return x


@functools.lru_cache(None)
def av_prefab(rel):
    for t in trad(rel)[:1]: return modell_i(t, (), rel)


@functools.lru_cache(None)
def platser(xob):
    b = S.las(xob)
    return b and [m[1].decode("latin1") for m in re.finditer(rb"([^\0]*)\0\{[0-9A-F]{16}\}[^\0]+?\.emat", X.block(b, b"HEAD"))]


def kolla(rel):
    """[(ID, modell, platsnamn, tilldelat, finns)]; finns är None när modellen inte gick att läsa"""
    for t in trad(rel):
        for n, d in enheter(t):
            for m in mesh(n):
                l = falt(m[1], "Materials")
                if not l: continue
                x = modell_i(n, d, rel); p = platser(x) if x else None; i = id_(n)
                for a in l[1]:
                    s = falt(a[1], "SourceMaterial"); e = falt(a[1], "AssignedMaterial")
                    if s: yield i, x, s[0][1], e and e[0][1], None if p is None else s[0][1] in p


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sok = sys.argv[1] if len(sys.argv) > 1 else ""; n = fel = okand = filer = 0
    for f in sorted((S.MOD / "Prefabs").rglob("*.et")):
        r = f.relative_to(S.MOD).as_posix(); filer += 1
        if sok not in r: continue
        for i, x, s, e, ok in kolla(r):
            n += 1; mat = RES.match(e or ""); saknas = mat and not S.las(mat[2])
            if ok and not saknas: continue
            fel += ok is False or bool(saknas); okand += ok is None
            print("FEL PLATS" if ok is False else "OKÄND MODELL" if ok is None else "MATERIALET SAKNAS", r, i, s, "->", mat and mat[2], "\n    ", x, platser(x) if x else "")
    print(f"{filer} prefabs, {n} byten, {fel} fel, {okand} utan läsbar modell"); sys.exit(bool(fel))
