r"""Framsidan mot lokal +Z (pilen i Game Master och Workbench). Ägarens krav 2026-12-26.

Ritningarna (data.py, plan.py, lanthandel.py ...) behåller sina koordinater, där många hus har framsidan mot -Z. Vridningen görs
på vägen UT, på ett ställe, här:
  * Blender-skripten anropar  vrid_scen(filnamn)  precis före exporten: alla nät vrids kring husets origo.
  * Prefab-skripten anropar   prefab(rel, text)   i sin write(): husets direkta barn vrids, och barn som själva är vridna
    prefabs (kassa, ölflak, macken i macken) vrids tillbaka så att de står kvar rätt i sitt hus.
  * Speltestfilerna skrivs genom  speltest(text).
Allt utanför ritningarna (prefabs, objektlistan, speltestet, Game Master, utställningen) räknar i de VRIDNA koordinaterna.

GRAD = hur många grader innehållet vrids medurs sett uppifrån (som Enfusions yaw). En ny modell med framsidan mot -Z: lägg till
den här, eller hellre: rita den med framsidan mot +Z från början.
    python tools\riktning\riktning.py            skriver listan
"""
import math
import re

HUS = ("SO_Lamellhus_3van", "SO_Radhus_4", "SO_Carport_01", "SO_Sjobod_01", "SO_Bathus_01", "SO_Ladugard_01", "SO_Lanthandel_01",
       "SO_Systembolaget_01", "SO_Alko_01", "SO_Polishus_SE", "SO_Polishus_NO", "SO_Polishus_DK", "SO_Polishus_FI",
       "SO_Bensinstation_Butik", "SO_Bensinstation_Skarmtak", "SO_Bensinstation_Mackapar", "SO_Station_01",
       "SO_Vattentorn_Svamp", "SO_Vattentorn_Tegel", "SO_Korvkiosk_01", "SO_Telefonkiosk_01", "SO_Dass_01")
GRAD = {**{n: 180 for n in HUS}, "SO_Bolag_Flak": 180, "SO_Alko_Flak": 180, "SO_Stoppbock": 90,
        **{f"SO_{k}_Kassa_H": 270 for k in ("Butik", "Bolag", "Alko")}, **{f"SO_{k}_Kassa_V": 90 for k in ("Butik", "Bolag", "Alko")}}
# spelets eget hus med vår inredning: skjulet är öppet åt alla håll, bara inredningen vrids (modellen kan inte vridas)
BARA_BARN = {"SO_Vedbod_Falu": 180}
FARG = r"(?:_(?:Gul|Gra|Vit|Rod))?"                                        # färgvarianter och ruiner följer sitt hus
# modellfilens namn -> prefab, där de skiljer sig
MODELL = {"SO_Bensin_Butik": "SO_Bensinstation_Butik", "SO_Bensin_Skarmtak": "SO_Bensinstation_Skarmtak", "SO_Bensin_Plan": "SO_Bensinstation_Mackapar",
          "SO_Korvkiosk": "SO_Korvkiosk_01", "SO_Telefonkiosk": "SO_Telefonkiosk_01", "SO_Dass": "SO_Dass_01"}
UTAN_ROTBARN = {"SO_Station_01_Rod"}                                       # ärver SO_Station_01 och har inga egna barn med läge


def grad(stam):
    """Graderna för en prefab (filnamn utan .et). 0 = vrids inte. Dörrar och delar vrids aldrig själva.
    Möbelfilen vrids sak för sak som sitt hus, inte som grupp: i spelet står saker med egen Hierarchy kvar på gamla platsen
    om bara gruppen har en vinkel (sett 2026-12-27: hyllorna i butikerna, disken i polishusen)."""
    if m := re.fullmatch(r"(SO_\w+?)_furniture\w*", stam):
        return BARA_BARN.get(m[1], 0) or grad(m[1])
    m = re.fullmatch(r"(SO_\w+?)" + FARG + r"(?:_Ruin)?", stam)
    if stam in GRAD:
        return GRAD[stam]
    return GRAD.get(m[1], 0) if m and m[1] in HUS else 0


def grad_modell(stam):
    b = stam[:-5] if stam.endswith("_Ruin") else stam
    return grad(MODELL.get(b, b))


def punkt(x, z, g):
    """(x, z) vriden g grader medurs (Enfusion: +Z mot +X)."""
    g %= 360
    if g == 0:
        return x, z
    if g == 180:
        return -x, -z
    return (z, -x) if g == 90 else (-z, x) if g == 270 else _fri(x, z, g)


def _fri(x, z, g):
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return x * c + z * s, -x * s + z * c


def tal(v):
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _arvda(arv):
    """Vinklarna som en instans utan egen angles-rad ärver ur sin prefab (Pallet_01, LadderWooden_01 m.fl. har 0 68 0 i roten)."""
    if arv not in _VINKLAR:
        import sys
        from pathlib import Path
        for d in ("gm", "objektlista"):
            p = str(Path(__file__).resolve().parents[1] / d)
            if p not in sys.path:
                sys.path.append(p)
        import gor_e
        _VINKLAR[arv] = [float(q) for q in gor_e.las(arv)["prop"].get("angles", "0 0 0").split()]
    return _VINKLAR[arv]


_VINKLAR = {None: [0.0, 0.0, 0.0]}


def _vinkelrad(ind, arv, vrid, egen):
    a, b, c = _arvda(arv)
    if egen and (a or c):
        raise ValueError(f"{arv}: lutad instans av en vriden prefab")
    return f"{ind}angles {tal(a)} {tal((b + vrid) % 360)} {tal(c)}"


def _slut(rader, i):
    """index för raden som stänger blocket som öppnas på rad i"""
    d = 0
    for j in range(i, len(rader)):
        r = rader[j].strip()
        d += r.endswith("{") - (r == "}")
        if d == 0:
            return j
    raise ValueError("block utan slut: " + rader[i])


def _entitet(rader, i, j, arv, yttre, ut):
    """Entiteten på raderna i..j (huvud och slutklammer). yttre = grader som entitetens förälder vrids."""
    m = re.search(r': "\{[0-9A-F]{16}\}([^"]+)"', rader[i]) if rader[i].strip() != "{" else None
    arv = m[1] if m else arv
    egen = grad(arv.rsplit("/", 1)[-1][:-3]) if arv else 0
    ut.append(rader[i])
    coords = angles = False
    k, sist = i + 1, None
    vrid = (yttre - egen) % 360
    while k < j:
        r = rader[k]; s = r.strip()
        ind = r[:len(r) - len(r.lstrip())]
        if s == "{":
            e = _slut(rader, k)
            if vrid and not angles:
                ut.append(_vinkelrad(ind, arv, vrid, egen)); angles = True
            ut.append(r); _barn(rader, k + 1, e, 0, ut); ut.append(rader[e]); k = e + 1
            continue
        if s.endswith("{"):
            e = _slut(rader, k); ut += rader[k:e + 1]; k = e + 1
            continue
        if s.startswith("coords "):
            x, y, z = s.split()[1:]
            if yttre:
                nx, nz = punkt(float(x), float(z), yttre)
                r = f"{ind}coords {tal(nx)} {y} {tal(nz)}"
            coords = True
            ut.append(r)
            if vrid and not (k + 1 < j and rader[k + 1].strip().startswith("angles ")):
                ut.append(_vinkelrad(ind, arv, vrid, egen)); angles = True
            k += 1
            continue
        if s.startswith("angles "):
            a, b, c = s.split()[1:]
            if vrid:
                if egen and (float(a) or float(c)):
                    raise ValueError(f"{arv}: lutad instans av en vriden prefab")
                v = (float(b) + vrid) % 360
                r = f"{ind}angles {a} {tal(v)} {c}"
            angles = True
        ut.append(r); k += 1
    if vrid and not coords:
        raise ValueError(f"{arv}: saknar coords, kan inte vridas säkert")
    ut.append(rader[j])


def _barn(rader, i, j, yttre, ut):
    while i < j:
        s = rader[i].strip()
        if not s:
            ut.append(rader[i]); i += 1; continue
        if not s.endswith("{"):
            raise ValueError("okänd rad bland barnen: " + rader[i])
        e = _slut(rader, i)
        if s.startswith("$grp"):
            m = re.search(r': "\{[0-9A-F]{16}\}([^"]+)"', s)
            ut.append(rader[i]); k = i + 1
            while k < e:
                f = _slut(rader, k); _entitet(rader, k, f, m[1] if m else None, yttre, ut); k = f + 1
            ut.append(rader[e])
        else:
            _entitet(rader, i, e, None, yttre, ut)
        i = e + 1


def prefab(rel, text):
    """Prefabens text med ritningens koordinater -> texten som ska till modden. Ändrar inget i filer som inte berörs."""
    rel = str(rel).replace("\\", "/")
    if not rel.endswith(".et"):
        return text
    stam = rel.rsplit("/", 1)[-1][:-3]
    if stam in UTAN_ROTBARN and "coords" in text:
        raise ValueError(stam + ": har fått egna lägen, se riktning.py")
    g = grad(stam) or BARA_BARN.get(stam, 0)                            # BARA_BARN: möbelgruppen är barnet och vrids i sin egen fil
    nl = text.endswith("\n")
    rader = text.split("\n")
    if nl:
        rader.pop()
    ut, k = [rader[0]], 1
    slut = _slut(rader, 0)
    while k < slut:
        if rader[k].strip() == "{":
            e = _slut(rader, k)
            ut.append(rader[k]); _barn(rader, k + 1, e, g, ut); ut.append(rader[e]); k = e + 1
        elif rader[k].strip().endswith("{"):
            e = _slut(rader, k); ut += rader[k:e + 1]; k = e + 1
        else:
            ut.append(rader[k]); k += 1
    ut += rader[slut:]
    text = "\n".join(ut) + ("\n" if nl else "")
    import os as _o, sys as _s; _s.path.append(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "vaggsaker")); import ratta  # noqa: E401,E702
    return ratta.satt(rel, text)                             # rättade lägen för tavlor och klotter (färdiga koordinater)


def speltest(text):
    """speltest\\*.txt: raderna W, X och C under ett vridet hus."""
    ut, g = [], 0
    for r in text.split("\n"):
        f = r.split()
        if f and f[0] == "H" and len(f) > 1:
            s = f[1][:-3] if f[1].endswith(".et") else f[1]
            g = grad(s) or BARA_BARN.get(s, 0)
        elif f and f[0] in ("W", "X", "C") and g and len(f) >= 8:
            v = f[2:]
            for i in (0, 3):
                x, z = punkt(float(v[i]), float(v[i + 2]), g)
                v[i], v[i + 2] = tal(x), tal(z)
            r = " ".join(f[:2] + v)
        ut.append(r)
    return "\n".join(ut)


def lager(text):
    """Världslager (*.layer) räknade med ritningens riktning: vridna prefabs får motsvarande mindre yaw, så att allt står som förut."""
    rader = text.split("\n")
    ut, k = [], 0
    while k < len(rader):
        if not rader[k].strip().endswith("{"):
            ut.append(rader[k]); k += 1; continue
        e = _slut(rader, k)
        m = re.search(r': "\{[0-9A-F]{16}\}([^"]+)"', rader[k])
        if rader[k].startswith("$grp"):
            ut.append(rader[k]); i = k + 1
            while i < e:
                f = _slut(rader, i); ut += _lagerent(rader[i:f + 1], m and m[1]); i = f + 1
            ut.append(rader[e])
        else:
            ut += _lagerent(rader[k:e + 1], m and m[1])
        k = e + 1
    return "\n".join(ut)


def _lagerent(b, arv):
    g = grad(re.sub(r"^E_", "", arv.rsplit("/", 1)[-1][:-3])) if arv else 0
    if not g:
        return b
    ut, d, klar = [], 0, False
    for r in b:
        s = r.strip()
        if d == 1 and s.startswith("angles "):
            a, y, c = s.split()[1:]; r = f"{r[:len(r) - len(r.lstrip())]}angles {a} {tal((float(y) - g) % 360)} {c}"; klar = True
        elif d == 1 and s.startswith("angleY "):
            r = f"{r[:len(r) - len(r.lstrip())]}angleY {tal((float(s.split()[1]) - g) % 360)}"; klar = True
        d += s.endswith("{") - (s == "}")
        ut.append(r)
    if not klar:
        i = next((i for i, r in enumerate(ut) if r.strip().startswith("coords ")), None)
        if i is None:
            raise ValueError(arv + ": lager utan coords")
        ind = ut[i][:len(ut[i]) - len(ut[i].lstrip())]
        ut.insert(i + 1, f"{ind}angles 0 {tal(-g % 360)} 0")
    return ut


def vrid_scen(filnamn):
    """I Blender, precis före exporten: vrid alla valda nät kring origo. Blenders (x, y) är Enfusions (x, z)."""
    import os
    import bpy
    from mathutils import Matrix
    g = grad_modell(os.path.splitext(os.path.basename(str(filnamn)))[0])
    if not g:
        return 0
    c, s = {90: (0, 1), 180: (-1, 0), 270: (0, -1)}[g]
    m = Matrix(((c, s, 0, 0), (-s, c, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    klara = set()
    for ob in bpy.context.selected_objects:
        if ob.matrix_world != Matrix.Identity(4):
            raise RuntimeError(f"{ob.name}: står inte i origo, riktning.py kan inte vrida den")
        if ob.type == "MESH" and ob.data.name not in klara:
            klara.add(ob.data.name)
            nor = [m.to_3x3() @ n.vector for n in ob.data.corner_normals] if ob.data.has_custom_normals else None
            ob.data.transform(m)
            if nor:
                ob.data.normals_split_custom_set(nor)
            ob.data.update()
    print(f"RIKTNING {filnamn}: {g} grader, {len(klara)} nät")
    return g


if __name__ == "__main__":
    for n, g in {**GRAD, **BARA_BARN}.items():
        print(f"{n:32} {g}")
