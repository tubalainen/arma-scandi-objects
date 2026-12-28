r"""Utställningen: allt som ingår i Arma Scandinavian Objects uppställt i en egen värld, för provkörning i Game Master.

    python tools\utstallning\utstallning.py                räknar ut allt, skriver utstallning\karta.png + utstallning.md och
                                                           världen till .tmp\utstallning\varld (rör inte modden)
    python tools\utstallning\utstallning.py --installera   lägger också världen i modden (bara i en egen kö-slot)

Världen Worlds/SO_Test_Utstallning.ent är en SubScene av GM_Arland, som SO_Test_GM, så de andra trådarnas lager rörs inte.
Namnet börjar på SO_Test: undantag.json lämnar den då utanför den publika modden av sig själv.
Objekten kommer ur gen_objektlista.poster(): nya prefabs kommer med vid nästa körning, debug och undantagna sorteras bort.
Platsen är landningsbanan på Arlands flygfält (plan, 39 m). Sjöbodar och båthus läggs vid stranden.
"""
import hashlib, json, math, re, shutil, sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import arland, fastigheter as F  # noqa: E401,E402
G, ROOT, TMP = arland.G, arland.ROOT, arland.TMP
MOD, UT = G.MOD, ROOT / "utstallning"
VARLD, VGUID, GM = "SO_Test_Utstallning", "5A07E57A11D1DA7A", "{77C41EA429B6AC35}worlds/GameMaster/GM_Arland.ent"

# banans egna axlar: s längs huvudgatan (bäring 74.5), q tvärs (norrut)
BARING, HORN, SLUT, MITT, HALVGATA = 74.5, np.array([1169.4, 2665.5]), 655.0, 38.5, 8.0
_t = math.radians(BARING)
US, UQ = np.array([math.sin(_t), math.cos(_t)]), np.array([-math.cos(_t), math.sin(_t)])
# Systembolaget, Alko och polishusen får inte plats i gatans kvarter: de står för sig på banans västra del, se nyheter()
EGEN_VARLD = re.compile("/Services/Nordic/")
EGNA_AFF = {"SO_Affisch_" + n for n in re.findall(r'"(\w+)": \("(?:systembolaget|alko|polis_)', (ROOT / "tools/sexhus/affischer.py").read_text(encoding="utf-8"))}
LUCKA = 1.0
QMIN, QMAX, START = -1.0, 81.0, 4.0           # rörledningen vid s 66 ligger i kanterna och undviks av krocktestet
VAGG = "{6BD5C8E1D79AF064}Prefabs/Structures/Walls/Concrete/ConcreteWall_01/ConcreteWall_01_3m_white.et"
BORD = "{53506DCB398C7EBE}Prefabs/Props/Furniture/Table_01.et"
# mätt i Workbench av run_utstallning.py (matt.json); annars modellens ytterkant
MATT = {"vagg_yta": 0.125, "bord_hojd": 0.8, **(json.loads((HERE / "matt.json").read_text()) if (HERE / "matt.json").exists() else {})}

KVARTER = [("bostader", "Bostäder"), ("garage_bodar", "Garage och bodar"), ("lantbruk", "Lantbruk"), ("industri", "Industri och vattentorn"),
           ("samhalle", "Kyrka, skola och polishus"), ("handel", "Butiker, mack och kiosk"), ("jarnvag", "Järnväg"), ("smaobjekt", "Småobjekt"), ("utemiljo", "Utemiljö"),
           ("nytt", "Nytt och övrigt"), ("inredning", "Tavlor, affischer, foton och mattor"), ("vatten", "Vid vattnet"),
           ("sexhus", "Systembolaget, Alko och polishusen (västra delen)")]


def kvarter(p):
    n, k = p["namn"], p.get("kategori", "")
    if p.get("vatten") or p.get("hojd_origo") == "vattenytan":
        return "vatten"
    if "/Utemiljo/" in (p.get("prefab") or ""):
        return "utemiljo"
    for m, v in (("Polishus", "samhalle"), ("Bensin", "handel"), ("Vattentorn", "industri"), ("Perrong|Spar_|Stoppbock|Station_", "jarnvag"), ("Moraklocka", "smaobjekt")):
        if re.search(m, n):
            return v
    return {"Building_House": "bostader", "Building_Farmhouse": "bostader", "Building_Apartments": "bostader", "Building_Garage": "garage_bodar",
            "Building_Shed": "garage_bodar", "Building_Barn": "lantbruk", "Building_Industrial": "industri", "Building_Church": "samhalle",
            "Building_School": "samhalle", "Building_Commercial": "handel", "Building_Kiosk": "handel", "Building_Civic": "jarnvag",
            "objekt": "smaobjekt"}.get(k, "nytt")


# ---------- totalbox med alla barn (trappor, perronger, hela macken), ur prefabtexten ----------
def block(rader, i):
    """[(rubrik, underblock eller None)] fram till '}'."""
    ut = []
    while i < len(rader):
        r = rader[i].strip()
        i += 1
        if r == "}":
            break
        if r.endswith("{"):
            sub, i = block(rader, i)
            ut.append((r[:-1].strip(), sub))
        elif r:
            ut.append((r, None))
    return ut, i


def vrid(p, y, r):
    a, b, c = (math.radians(v) for v in (p, y, r))
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return ry @ rx @ rz


def barn(sub):
    """(prefab, coords, angles) för entiteterna i ett barnblock, även $grp."""
    for rub, s in sub:
        if s is None:
            continue
        ref = re.search(r': "\{[0-9A-F]{16}\}([^"]+)"$', rub)
        grupp = [x for _, x in s if x is not None and any(q.startswith("coords") for q, _ in x)] if rub.startswith("$grp") else [s]
        for e in grupp:
            pos, ang = np.zeros(3), [0.0, 0.0, 0.0]
            for r, u in e:
                d = r.split()
                if u is None and d[0] == "coords":
                    pos = np.array([float(v) for v in d[1:4]])
                elif u is None and d[0] == "angles":
                    ang = [float(v) for v in d[1:4]]
                elif u is None and d[0] in ("angleX", "angleY", "angleZ"):
                    ang["XYZ".index(d[0][-1])] = float(d[1])
            yield ref and ref[1], pos, ang, e


@lru_cache(None)
def totalbox(rel, djup=0):
    kedja = G.prefab(rel)
    b = G.bounds(kedja[1])
    lada = [np.array(b).reshape(2, 3)] if b else []
    if djup < 6:
        for f in kedja[3]:
            t = G.data(f)
            if t:
                topp, _ = block(t.decode("utf-8", "replace").splitlines(), 0)
                for _, s in topp[:1]:
                    lada += _barnlador(s or [], djup)
    if not lada:
        return None
    a = np.array(lada)
    return (*a[:, 0].min(0), *a[:, 1].max(0))


def _barnlador(ent, djup):
    ut = []
    for rub, s in ent:
        if rub == "" and s is not None:
            for ref, pos, ang, e in barn(s):
                inre = [np.array(totalbox(ref, djup + 1)).reshape(2, 3)] if ref and totalbox(ref, djup + 1) else []
                for l in inre + _barnlador(e, djup + 1):
                    h = np.array([[l[i][0], l[j][1], l[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ vrid(*ang).T + pos
                    ut.append(np.array([h.min(0), h.max(0)]))
    return ut


# ---------- mark och hinder ----------
H, OBJ = arland.las()
_harda = [(x, z, arland.radie(p), p) for x, _, z, p in OBJ if not arland.MJUKA.search(p) and (880 < x < 1900 and 2580 < z < 3000)]
_ogras = [(x, z) for x, _, z, p in OBJ if "CurbsideWeeds" in p and 1100 < x < 1900 and 2580 < z < 3000]
till_sq = lambda P: np.stack([(np.asarray(P)[:, :2].astype(float) - HORN) @ US, (np.asarray(P)[:, :2].astype(float) - HORN) @ UQ], 1)  # noqa: E731
HARD, HR, HN = till_sq([h[:2] for h in _harda]), np.array([h[2] for h in _harda]), [h[3] for h in _harda]
OGRAS = till_sq(_ogras)


def varld(s, q):
    return HORN + US * s + UQ * q


def mark(x, z):
    i, k = int(z / 2), int(x / 2)
    a, b = z / 2 - i, x / 2 - k
    return float((H[i, k] * (1 - b) + H[i, k + 1] * b) * (1 - a) + (H[i + 1, k] * (1 - b) + H[i + 1, k + 1] * b) * a)


def markspann(r):
    h = [mark(*varld(s, q)) for s in np.linspace(r[0], r[2], 8) for q in np.linspace(r[1], r[3], 8)]
    return min(h), max(h)


def krock(r, tagna, marg):
    dx = np.maximum(np.maximum(r[0] - HARD[:, 0], HARD[:, 0] - r[2]), 0)
    dq = np.maximum(np.maximum(r[1] - HARD[:, 1], HARD[:, 1] - r[3]), 0)
    if (np.hypot(dx, dq) < HR + .3).any():
        return "vanilla"
    return "granne" if any(r[0] < t[2] + marg and t[0] < r[2] + marg and r[1] < t[3] + marg and t[1] < r[3] + marg for t in tagna) else None


def ogras(r):
    return int(((OGRAS[:, 0] > r[0] - 2) & (OGRAS[:, 0] < r[2] + 2) & (OGRAS[:, 1] > r[1] - 2) & (OGRAS[:, 1] < r[3] + 2)).sum())


class Plats:
    """En sak i världen: x, z, yaw, y över/absolut, och rutan i (s, q)."""
    def __init__(s, namn, resurs, kv, x, z, yaw, y, ruta, titel=None, status=None, visas=True):
        rel = resurs.split("}")[1]
        s.namn, s.resurs, s.kv, s.x, s.z, s.yaw, s.ruta, s.titel, s.status, s.visas = namn, resurs, kv, x, z, yaw % 360, ruta, titel or namn, status, visas
        s.klass, _, r, _ = G.prefab(rel)
        s.klass, s.rel, s.over = s.klass or "GenericEntity", bool(r), y
        s.y = y if s.rel else mark(x, z) + y


def ruta_for(box, front, sida, s0, bak=0.0):
    """Lägg boxen med framsidan mot gatan. sida +1 = norr om gatan, -1 = söder. -> (yaw, origo s, origo q, ruta)."""
    mot = 180 if sida > 0 else 0                        # riktning mot gatan i banans system (0 = +q)
    lokal = (mot - front) % 360                         # prefabens +Z i banans system, medurs från +q
    t = math.radians(lokal)
    hx = [(x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)) for x in (box[0], box[3]) for z in (box[2], box[5])]
    a0, a1, b0, b1 = min(h[0] for h in hx), max(h[0] for h in hx), min(h[1] for h in hx), max(h[1] for h in hx)
    os = s0 - a0
    oq = MITT + HALVGATA + 1.5 + bak - b0 if sida > 0 else MITT - HALVGATA - 1.5 - bak - b1
    return (BARING - 90 + lokal) % 360, os, oq, (os + a0, oq + b0, os + a1, oq + b1)


class Gata:
    def __init__(s):
        s.pek, s.rutor, s.platser, s.varning, s.skarvar = {1: START, -1: START}, [], [], [], []

    def stall_tatt(s, box, front, mellan=1.6):
        """Små saker i tre rader på var sida, 3,5 m mellan raderna: första lediga ruta räknat från kvarterets början."""
        for extra in np.arange(0, 120, .5):
            for bak in (0.0, 3.5, 7.0):
                for sida in (1, -1):
                    yaw, os, oq, r = ruta_for(box, front, sida, s.skarvar[-1][0] + s.lucka + extra, bak)
                    lo, hi = markspann(r)
                    if r[1] < QMIN or r[3] > QMAX or hi - lo > .3 or krock(r, s.rutor, mellan):
                        continue
                    s.rutor.append(r)
                    s.pek[sida] = max(s.pek[sida], r[2] + mellan)
                    x, z = varld(os, oq)
                    return float(x), float(z), yaw, r
        raise SystemExit(f"ingen plats för liten sak: box {box}, s {s.skarvar[-1][0]:.0f}")

    def nytt_kvarter(s, namn):
        m = max(s.pek.values())
        s.lucka = 6 if s.platser else 0
        s.pek = {1: m + s.lucka, -1: m + s.lucka}
        s.skarvar.append((m, namn))

    def stall(s, box, front, mellan, lagt_golv=False, sida=None):
        """Första lediga plats på den sida som är kortast. Lågt golv: helst utan ogräs i skarvarna under."""
        sida = sida or min(s.pek, key=lambda k: (s.pek[k], -k))
        bast = None
        for extra in np.arange(0, 60, 1.0):
            for bak in (0.0, 1.5, 3.0) if lagt_golv else (0.0,):
                yaw, os, oq, r = ruta_for(box, front, sida, s.pek[sida] + extra, bak)
                if r[1] < QMIN or r[3] > QMAX:
                    continue
                lo, hi = markspann(r)
                if hi - lo > .6 or krock(r, s.rutor, 1.5):
                    continue
                poang = extra + bak + (6 * ogras(r) if lagt_golv else 0)
                if bast is None or poang < bast[0]:
                    bast = (poang, yaw, os, oq, r)
            if bast and extra > 8:
                break
        if not bast:
            raise SystemExit(f"ingen plats: box {box}, sida {sida}, s {s.pek[sida]:.0f}")
        _, yaw, os, oq, r = bast
        s.rutor.append(r)
        s.pek[sida] = r[2] + mellan
        x, z = varld(os, oq)
        return float(x), float(z), yaw, r


def stall_allt():
    """Vanliga luckor mellan husen; får allt inte plats kryms de i tre steg innan den ger upp."""
    global LUCKA
    for LUCKA in (1.0, .7, .45, .3):
        try:
            ut = stall_en_gang()
            slut = max(p.ruta[2] for p in ut[0].platser if p.kv != "vatten")
            if slut <= SLUT:
                return ut
            sista = SystemExit(f"gatan blir {slut:.0f} m, banan räcker till {SLUT:.0f}")
        except SystemExit as ex:
            sista = ex
        print(f"luckor x {LUCKA}: {sista}")
    raise sista


def stall_en_gang():
    hus, delar, saknar = G.poster()
    hus, delar, saknar = ([p for p in v if not EGEN_VARLD.search(p["prefab"] or "") and p["namn"] not in EGNA_AFF] for v in (hus, delar, saknar))
    val = [p for p in hus + saknar if p["prefab"] and p["publik"]]
    planerade = [p["svenskt_namn"] for p in hus if not p["prefab"]]
    utan = [p["namn"] for p in hus + saknar + delar if p["prefab"] and not p["guid"]]
    bort = [p["namn"] for p in hus + saknar + delar if p["prefab"] and not p["publik"] and not re.search("[Dd]ebug|BuildingParts/Skola", p["prefab"])]
    inred, fast = [], []
    for d in delar:
        if not d["guid"] or not d["publik"]:
            continue
        if "Props/Decorations/" in d["prefab"] or "/Reklam/" in d["prefab"]:
            inred.append(d)
        elif re.search("/Inredning/|/Redskap/|Utemiljo/SO_(Atervinning|Lek)_", d["prefab"]) and "Dorr" not in d["namn"]:
            fast.append(d)                              # går att ställa ut för sig: hyllor, kassor, redskap, lekredskap
        elif d["typ"].startswith("byggdel eller fast inredning"):
            fast.append(d)
    val = [p for p in val if not re.search(r"^SO_Telefonkiosk_(Dorr|Glas)", p["namn"])]          # lösa delar av kiosken
    for p in [p for p in val if p["guid"] and kvarter(p) == "nytt"]:                             # platta skyltar hängs på muren
        bx = totalbox(p["prefab"])
        if bx and bx[5] - bx[2] < .12 and bx[3] - bx[0] < 1.3 and bx[4] - bx[1] < 1.6:
            val.remove(p)
            inred.append(p)
    g = Gata()
    per = {k: [p for p in val if p["guid"] and kvarter(p) == k] for k, _ in KVARTER}
    per["nytt"] += [d for d in fast if "/Utemiljo/" not in d["prefab"]]
    per["utemiljo"] += [d for d in fast if "/Utemiljo/" in d["prefab"]]
    for k, titel in KVARTER:
        if not per[k] or k in ("inredning", "vatten"):
            continue
        g.nytt_kvarter(titel)
        bred = lambda p: -max((lambda b: (b[3] - b[0], b[5] - b[2]))(totalbox(p["prefab"]) or (0,) * 6))  # noqa: E731
        for p in sorted(per[k], key=bred):                  # bredast först ger jämna sidor och kort gata
            box = totalbox(p["prefab"])
            if not box:
                g.varning.append(f"{p['namn']}: ingen modell att mäta, ställd som 4 x 4 m")
                box = (-2, 0, -2, 2, 3, 2)
            liten = max(box[3] - box[0], box[5] - box[2]) < 5
            front = p.get("framsida_grader")
            if front is None and (k == "utemiljo" or "Moraklocka" in p["namn"]):            # rekvisitan har framsidan mot +Z
                front = 0
            golv = p.get("golv_m")
            tatt = k in ("smaobjekt", "nytt", "utemiljo") and max(box[3] - box[0], box[5] - box[2]) < 3.2
            x, z, yaw, r = g.stall_tatt(box, 180 if front is None else front) if tatt else g.stall(box, 180 if front is None else front, (3.0 if liten else 7.0) * LUCKA, golv is None or golv < .25)
            lo, hi = markspann(r)
            lyft = round(min(max(0.0, hi - mark(x, z) - .02), max(0.0, -box[1])), 3)
            g.platser.append(Plats(p["namn"], p["resurs"], k, x, z, yaw, lyft, r, p.get("svenskt_namn"), p.get("status")))
    inredning(g, inred)
    vatten(g, per["vatten"])
    return g, planerade, utan, bort


# ---------- tavlor och affischer på en vit mur, foton på bord, mattor på marken ----------
def inredning(g, inred):
    if not inred:
        return
    titlar = motivnamn()
    g.nytt_kvarter("Tavlor, affischer, foton och mattor")
    vagg, bord, golv = [], [], []
    for d in sorted(inred, key=lambda d: (not d["namn"].startswith("SO_Tavla_Big"), not d["namn"].startswith("SO_Tavla"), d["namn"])):
        b = totalbox(d["prefab"])
        if not b:
            g.varning.append(f"{d['namn']}: ingen modell, inte uppställd")
            continue
        hogt, djupt = b[4] - b[1], b[5] - b[2]
        (golv if hogt < .1 and djupt > .4 else vagg if djupt < .12 and (b[1] < -.05 or b[3] - b[0] > .5) else bord).append((d, b))
    lagg = lambda d, x, z, yaw, y, r: g.platser.append(Plats(d["namn"], d["resurs"], "inredning", x, z, yaw, y, r, titlar(d["namn"])))  # noqa: E731
    vb = G.bounds(G.prefab(VAGG.split("}")[1])[1])
    for sida, del_ in ((1, vagg[::2]), (-1, vagg[1::2])):
        fack = [del_[i:i + 2] for i in range(0, len(del_), 2)]
        if not fack:
            continue
        n = len(fack)
        x, z, yaw, r = g.stall((0, 0, vb[2], 3.0 * n, 3, vb[5]), 0, 5.0, sida=sida)
        ax, az = math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))       # murens +X
        fx, fz = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))        # murens framsida, mot gatan
        for i, f in enumerate(fack):
            g.platser.append(Plats("vägg", VAGG, "inredning", x + ax * 3 * i, z + az * 3 * i, yaw, 0.0, r, visas=False))
            for j, (d, b) in enumerate(f):
                u = 3 * i + (.85, 2.15)[j]
                ut = MATT["vagg_yta"] + max(.006, -b[2] + .003)                  # baksidan mot muren
                px, pz = x + ax * u + fx * ut, z + az * u + fz * ut
                s, q = till_sq([(px, pz)])[0]
                lagg(d, px, pz, yaw, 1.6 - (b[1] + b[4]) / 2, (s - .3, q - .1, s + .3, q + .1))
    tb = G.bounds(G.prefab(BORD.split("}")[1])[1])
    for i in range(0, len(bord), 3):
        x, z, yaw, r = g.stall((*tb[:3], *tb[3:]), 0, 2.5)
        g.platser.append(Plats("bord", BORD, "inredning", x, z, yaw, 0.0, r, visas=False))
        for j, (d, b) in enumerate(bord[i:i + 3]):
            u = (-.45, 0, .45)[j]
            px, pz = x + math.cos(math.radians(yaw)) * u, z - math.sin(math.radians(yaw)) * u
            s, q = till_sq([(px, pz)])[0]
            lagg(d, px, pz, yaw, MATT["bord_hojd"] - b[1], (s - .1, q - .1, s + .1, q + .1))
    for d, b in golv:
        x, z, yaw, r = g.stall(b, 0, 2.0, True)
        lagg(d, x, z, yaw, .012 - min(0, b[1]), r)


def motivnamn():
    sys.path.insert(0, str(ROOT / "tools/gm"))
    try:
        import gm_objekt
        return lambda n: re.sub(r" \([^)]*\)$", "", gm_objekt.rekvisita_namn(n) or n)
    except ImportError:
        return lambda n: n


# ---------- Systembolaget, Alko, polishusen, deras inredning och affischer: banans västra del, s -190 till -5 ----------
def nyheter(g):
    hus, delar, _ = G.poster()
    egna = [p for p in hus if EGEN_VARLD.search(p["prefab"] or "") and p["publik"] and p["guid"]]
    lost = [d for d in delar if d["publik"] and d["guid"] and EGEN_VARLD.search(d["prefab"] or "") and "/Inredning/" in d["prefab"]]
    aff = [d for d in delar if d["publik"] and d["guid"] and d["namn"] in EGNA_AFF]
    titel = motivnamn()

    def satt(d, x, z, yaw, y, r, **kw):
        g.platser.append(Plats(d["namn"], d["resurs"], "sexhus", x, z, yaw, y, r, d.get("svenskt_namn") or titel(d["namn"]), **kw))
    for sida, namn in ((1, ("Polishus_SE",)), (-1, ("Systembolaget_01",))):
        s0 = -100.0
        for n in namn:
            p = next(p for p in egna if p["namn"] == "SO_" + n)
            yaw, os, oq, r = ruta_for(totalbox(p["prefab"]), 180 if p.get("framsida_grader") is None else p["framsida_grader"], sida, s0, 2.0 if sida > 0 else 0.0)
            x, z = varld(os, oq)
            satt(p, float(x), float(z), yaw, 0.0, r)
            s0 = r[2] + 7
    # platta saker hängs på två vita murar längst västerut, resten står i rader på marken
    platt = [d for d in lost if re.search("Whiteboard|Anslagstavla|Fotovagg", d["namn"])]
    fack = [aff[i:i + 2] for i in range(0, len(aff), 2)]
    foto = [d for d in platt if "Fotovagg" in d["namn"]]
    fack += [foto[i:i + 2] for i in range(0, len(foto), 2)] + [[d] for d in platt if d not in foto]
    vb = G.bounds(G.prefab(VAGG.split("}")[1])[1])
    for sida, del_ in ((1, fack[::2]), (-1, fack[1::2])):
        yaw, os, oq, r = ruta_for((0, 0, vb[2], 3.0 * len(del_), 3, vb[5]), 0, sida, -186.0, 1.0)
        x, z = varld(os, oq)
        ax, az = math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))
        fx, fz = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        for i, f in enumerate(del_):
            g.platser.append(Plats("vägg", VAGG, "sexhus", float(x + ax * 3 * i), float(z + az * 3 * i), yaw, 0.0, r, visas=False))
            for j, d in enumerate(f):
                bx = totalbox(d["prefab"])
                u, ut = 3 * i + ((.85, 2.15)[j] if len(f) > 1 else 1.5), MATT["vagg_yta"] + max(.006, -bx[2] + .003)
                px, pz = float(x + ax * u + fx * ut), float(z + az * u + fz * ut)
                s, q = till_sq([(px, pz)])[0]
                hojd = 0.02 if "Fotovagg" in d["namn"] else 1.6 - (bx[1] + bx[4]) / 2
                satt(d, px, pz, yaw, hojd, (s - .3, q - .1, s + .3, q + .1))
    pek = {}
    for d in [d for d in lost if d not in platt]:
        bx = totalbox(d["prefab"])
        sida = 1 if "_Polis_" in d["namn"] else -1
        rad = min((0, 1, 2), key=lambda k: pek.get((sida, k), -150.0))
        yaw, os, oq, r = ruta_for(bx, 0, sida, pek.get((sida, rad), -150.0), 4.0 * rad)
        x, z = varld(os, oq)
        satt(d, float(x), float(z), yaw, 0.0, r)
        pek[sida, rad] = r[2] + 1.6
    if max(pek.values()) > -102:
        g.varning.append(f"inredningsraderna når s {max(pek.values()):.0f}")
    g.skarvar.insert(0, (-188.0, "Systembolaget, Alko och polishusen"))


# ---------- sjöbodar, båthus och eka ----------
NARA_GATAN = True                                       # ägaren 2026-12-22: närmaste havsstrand till gatan, inte sjöbodstrådens testplats


def vatten(g, lista):
    kvar = {p["namn"]: p for p in lista}
    if not kvar:
        return
    lager, plats = MOD / "Worlds/SO_Test_GM_Layers/sjobod.layer", {}
    if not NARA_GATAN and lager.exists():               # annars platserna som sjöbodstråden själv har provat (x 3700, z 2560)
        for rub, s in block(lager.read_text(encoding="utf-8").splitlines(), 0)[0]:
            for ref, pos, ang, _ in barn([(rub, s)]):
                n = Path(ref).stem if ref else ""
                if n in kvar and n not in plats:
                    plats[n] = (pos[0], pos[2], ang[1], pos[1])
    if any(n not in plats for n in kvar if "Eka" not in n):
        for n, v in strand().items():
            if n in kvar:
                plats.setdefault(n, v)
    for n, p in kvar.items():
        if "Eka" in n or n not in plats:
            continue
        x, z, yaw, y = plats[n]
        b = totalbox(p["prefab"]) or (-3, 0, -6, 3, 5, 6)
        rad = math.hypot(max(-b[0], b[3]), max(-b[2], b[5]))
        s, q = till_sq([(x, z)])[0]
        g.platser.append(Plats(n, p["resurs"], "vatten", x, z, yaw, y, (s - rad, q - rad, s + rad, q + rad), p.get("svenskt_namn"), p.get("status")))
    fasta = [p for p in g.platser if p.kv == "vatten"]
    for n, p in kvar.items():
        if n in plats and "Eka" not in n:
            continue
        ledig = [(math.hypot(x - f.x, z - f.z), x, z) for f in fasta for x in np.arange(f.x - 40, f.x + 41, 2) for z in np.arange(f.z - 40, f.z + 41, 2)
                 if all(-2.5 < mark(x + a, z + c) < -.7 for a in (-3, 0, 3) for c in (-3, 0, 3)) and all(math.hypot(x - h.x, z - h.z) > 14 for h in fasta)] if "Eka" in n else []
        if not ledig:
            g.varning.append(f"{n}: ingen plats vid vattnet")
            continue
        _, x, z = min(ledig)
        s, q = till_sq([(x, z)])[0]
        e = Plats(n, p["resurs"], "vatten", float(x), float(z), 40, 0.0, (s - 2, q - 2, s + 2, q + 2), p.get("svenskt_namn"), p.get("status"))
        e.y = -mark(x, z) if e.rel else 0.0             # origo är vattenytan
        g.platser.append(e)
        fasta.append(e)


def strand():
    """Sjöbodstrådens egen tomtväljare, matad med höjder och hinder ur spelets filer. -> {prefab: (x, z, yaw, y)}"""
    kod = (ROOT / "tools/sjobod/tomt.py").read_text(encoding="utf-8")
    ut = TMP / "strand"
    ut.mkdir(parents=True, exist_ok=True)
    nytt = kod.replace('ROOT / ".tmp" / "sjobod"', f"Path(r'{ut}')")
    assert nytt != kod, "tools/sjobod/tomt.py har ändrats: mappen hittas inte"
    import subprocess
    hinder = [f"O {x} {z} 1" for x, _, z, p in OBJ if not arland.MJUKA.search(p)]
    fil = ut / "tomt.py"
    fil.write_text(nytt, encoding="utf-8")
    mx, mz = varld(330, MITT)
    ix = np.arange(0, 2049, 2)
    avst = np.hypot(ix[None, :] * 2 - mx, ix[:, None] * 2 - mz)
    for radie in (700, 1000, 1400, 1900, 9999):         # närmaste strand där alla får plats
        h = np.where(avst < radie, H[::2, ::2], 99)
        (ut / "strand_out.txt").write_text("\n".join([f"Y {x * 2} " + " ".join(f"{v:.2f}" for v in h[:, i]) for i, x in enumerate(ix)] + hinder) + "\n", encoding="utf-8")
        (ut / "site.json").unlink(missing_ok=True)
        r = subprocess.run([sys.executable, str(fil)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if (ut / "site.json").exists() and len(json.loads((ut / "site.json").read_text())) == 6:
            break
    else:
        raise SystemExit("strandsökningen: " + r.stdout[-800:] + r.stderr[-800:])
    print("strand inom", radie, "m:", r.stdout.strip().splitlines()[0])
    res = {}
    for t in json.loads((ut / "site.json").read_text()):
        typ, _, farg = t["kind"].partition("_")
        res[f"SO_{typ}_01" + (f"_{farg}" if farg else "")] = (t["x"], t["z"], t["yaw"], t["y"] - t["ground"])
    return res


# ---------- kontroll ----------
def kontroll(g):
    fel = []
    synliga = [p for p in g.platser if (p.kv not in ("inredning", "vatten") or not p.visas) and not (p.kv == "sexhus" and p.ruta[3] - p.ruta[1] < .21)]
    for i, p in enumerate(synliga):
        if p.kv == "vatten":
            continue
        lo, hi = markspann(p.ruta)
        if hi - lo > .6:
            fel.append(f"{p.namn}: marken skiljer {hi - lo:.2f} m")
        if p.ruta[1] < MITT + HALVGATA and p.ruta[3] > MITT - HALVGATA:
            fel.append(f"{p.namn}: står i gatan")
        if krock(p.ruta, [], 0):
            fel.append(f"{p.namn}: krockar med vanilla-objekt")
        for o in synliga[i + 1:]:
            if o.ruta != p.ruta and p.ruta[0] < o.ruta[2] and o.ruta[0] < p.ruta[2] and p.ruta[1] < o.ruta[3] and o.ruta[1] < p.ruta[3]:
                fel.append(f"{p.namn} krockar med {o.namn}")
    if (m := max(p.ruta[2] for p in g.platser if p.kv != "vatten")) > SLUT:
        fel.append(f"gatan är {m:.0f} m, banan räcker till {SLUT:.0f}")
    dubbla = [n for n, c in Counter(p.namn for p in g.platser if p.visas).items() if c > 1]
    return fel + [f"{n}: utställd flera gånger" for n in dubbla]


# ---------- utdata ----------
tal = lambda v: f"{v:.3f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .0005 else f"{v:.3f}".rstrip("0").rstrip(".")  # noqa: E731


def lagertext(platser):
    ut, n = [], Counter()
    for p in platser:
        n[p.namn] += 1
        namn = "SO_U_" + re.sub(r"\W", "_", p.namn.removeprefix("SO_")).replace("ä", "a") + (f"_{n[p.namn]}" if not p.visas else "")
        namn = namn.encode("ascii", "ignore").decode()
        ut.append(f'{p.klass} {namn} : "{p.resurs}" {{\n coords {tal(p.x)} {tal(p.y)} {tal(p.z)}\n' + (f" angles 0 {tal(p.yaw)} 0\n" if p.yaw else "") + "}\n")
    return "".join(ut)


def skriv(fil, text):
    """Bara när innehållet ändrats (NOTES: en omskriven .meta medan Workbench är öppet ger loggfel)."""
    if not fil.exists() or fil.read_text(encoding="utf-8") != text:
        fil.parent.mkdir(parents=True, exist_ok=True)
        fil.write_text(text, encoding="utf-8", newline="\n")
        return 1
    return 0


def skriv_varld(g, bas):
    klasser = "".join(f"  ENTResourceClass {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    n = skriv(bas / f"{VARLD}.ent", f'SubScene {{\n Parent "{GM}"\n}}\n')
    n += skriv(bas / f"{VARLD}.ent.meta", f'MetaFileClass {{\n Name "{{{VGUID}}}Worlds/{VARLD}.ent"\n Configurations {{\n{klasser} }}\n}}\n')
    lag = bas / f"{VARLD}_Layers"
    vill = {f"f_{t.nyckel}": F.lager(sys.modules[__name__], t) for t in g.tomter} | {"default": ""} | {f"u_{k}": lagertext([p for p in g.platser if p.kv == k]) for k, _ in KVARTER if any(p.kv == k for p in g.platser)}
    for f in [*lag.glob("u_*.layer"), *lag.glob("f_*.layer")]:
        if f.stem not in vill:
            f.unlink()
    return n + sum(skriv(lag / f"{k}.layer", t) for k, t in vill.items())


def kamera():
    """Startvy: från banans västra ände, 12 m upp, blicken österut förbi nyheterna och in på gatan."""
    x, z = varld(-196, MITT)
    return f"{x:.1f} {mark(x, z) + 12:.1f} {z:.1f}|{US[0]:.3f} -0.12 {US[1]:.3f}"


def skriv_lista(g, planerade, utan, bort):
    L = ["# Utställningen: vad som står var", "",
         "Genererad av `tools/utstallning/utstallning.py`, ändra inte här. Numren är samma som på `karta.png`. Gatan går från väster till öster på landningsbanan. "
         "x och z är spelets koordinater (x öster, z norr).", ""]
    for k, titel in KVARTER:
        ps = [p for p in g.platser if p.kv == k and p.visas]
        if ps:
            L += [f"## {titel}", "", "| Nr | Vad | Prefab | x | z | Sida |", "|---|---|---|---|---|---|"]
            for p in ps:
                sida = "vid stranden" if k == "vatten" else "norra" if (p.ruta[1] + p.ruta[3]) / 2 > MITT else "södra"
                L.append(f"| {p.nr} | {p.titel} | `{p.namn}` | {p.x:.0f} | {p.z:.0f} | {sida} |")
            L.append("")
    for rub, v in (("Byggs fortfarande, kommer med när de finns i modden", planerade), ("Saknar .meta och kan inte ställas ut än", utan),
                   ("Finns i modden men ingår inte i den publika versionen", bort), ("Att titta på", g.varning)):
        if v:
            L += [f"## {rub}", "", *[f"- {x}" for x in v], ""]
    L += ["## Exempelfastigheter: så är husen tänkta", "", "Ligger strax norr om gatan, längs taxibanan. Numren F1 och uppåt är samma som på `fastigheter.png`.", "", "| Nr | Fastighet | x | z |", "|---|---|---|---|"]
    for i, t in enumerate([t for t in g.tomter if t.djup], 1):
        x, z = varld((t.s0 + t.s1) / 2, t.gata + t.sida * 8)
        L.append(f"| F{i} | {t.titel} | {x:.0f} | {z:.0f} |")
    L.append("")
    skriv(UT / "utstallning.md", "\n".join(L))


FARG = {"bostader": "#d9705f", "garage_bodar": "#e0a458", "lantbruk": "#b98b5e", "industri": "#8d99ae", "samhalle": "#a58bc9", "handel": "#5fa8d3", "jarnvag": "#7a8f6a",
        "smaobjekt": "#f2c14e", "utemiljo": "#7fb8a4", "sexhus": "#6f8fd0", "nytt": "#cccccc", "inredning": "#e58fb1", "vatten": "#4b9fb5"}


def rita(g):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda n, fet=False: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if fet else "segoeui.ttf"), n)  # noqa: E731
    gata = [p for p in g.platser if p.kv != "vatten"]
    slut = max(p.ruta[2] for p in gata) + 6
    sk, brytning = 8, [g.skarvar[0][0] - 3]                        # nya rader börjar vid ett kvarter, högst cirka 230 m per rad
    for (s, _), (nasta, _) in zip(g.skarvar[1:], g.skarvar[2:] + [(slut, "")]):
        if nasta - brytning[-1] > 230:
            brytning.append(s)
    rader, langd = len(brytning), max(b - a for a, b in zip(brytning, brytning[1:] + [slut])) + 2
    B = int(langd * sk) + 80
    rh = int(84 * sk) + 80
    syn = [p for p in g.platser if p.visas]
    kol, rad = 4, 25
    lista_h = (math.ceil((len(syn) + 11) / kol) + 1) * rad + 60
    im = Image.new("RGB", (B, 110 + rader * rh + lista_h), "#f7f5ef")
    d = ImageDraw.Draw(im)
    d.text((40, 24), "Arma Scandinavian Objects: utställningen på Arlands flygfält", fill="#222", font=F(38, True))
    for i in range(rader):
        s0, y0 = brytning[i], 110 + i * rh
        s1 = (brytning + [slut + 9])[i + 1]
        X, Y = lambda s: 40 + (s - s0) * sk, lambda q: y0 + 50 + (81 - q) * sk                       # noqa: B023,E731
        d.rectangle([40, Y(81), B - 40, Y(-1)], fill="#e9e6dc")
        d.rectangle([40, Y(MITT + HALVGATA), B - 40, Y(MITT - HALVGATA)], fill="#c9c6bd")
        d.text((50, Y(MITT) - 14), "väster" if i == 0 else "fortsättning", fill="#77736a", font=F(20))
        for s, t in g.skarvar:
            if s0 <= s < s1:
                d.line([X(s), Y(81), X(s), Y(-1)], fill="#ffffff", width=3)
                d.text((X(s) + 6, y0 + 14), t, fill="#444", font=F(22, True))
        for p in gata:
            r = p.ruta
            if s0 - 1 <= (r[0] + r[2]) / 2 < s1:
                if not p.visas:
                    d.rectangle([X(r[0]), Y(r[3]), X(r[2]), Y(r[1])], fill="#8c887e")
                    continue
                d.rectangle([X(r[0]), Y(r[3]), X(r[2]), Y(r[1])], fill=FARG[p.kv], outline="#333")
                if p.kv != "inredning":
                    d.text((X((r[0] + r[2]) / 2), Y((r[1] + r[3]) / 2)), str(p.nr), fill="#111", font=F(22 if r[2] - r[0] > 4 else 16, True), anchor="mm")
        ink = sorted((p for p in gata if p.kv == "inredning" and p.visas and s0 - 1 <= (p.ruta[0] + p.ruta[2]) / 2 < s1), key=lambda p: p.ruta[0])
        for sida in (1, -1):
            for j, p in enumerate(q for q in ink if ((q.ruta[1] + q.ruta[3]) / 2 > MITT) == (sida > 0)):
                d.text((X((p.ruta[0] + p.ruta[2]) / 2), Y(p.ruta[3 if sida > 0 else 1]) - sida * (14 + 17 * (j % 2))), str(p.nr), fill="#111", font=F(14), anchor="mm")
    y = 110 + rader * rh + 20
    d.text((40, y), "Norr är uppåt till vänster: gatan går mot ostnordost. Sjöbodar, båthus och eka står vid stranden, se koordinaterna i listan.", fill="#444", font=F(20))
    y += 40
    celler = []
    for k, t in KVARTER:
        ps = [p for p in syn if p.kv == k]
        celler += ([(t, None)] if ps else []) + [(f"{p.nr}  {p.titel}" + (f"  ({p.x:.0f}, {p.z:.0f})" if k == "vatten" else ""), FARG[k]) for p in ps]
    per = math.ceil(len(celler) / kol)
    for i, (t, f) in enumerate(celler):
        x, yy = 40 + i // per * ((B - 80) // kol), y + i % per * rad
        if f:
            d.rectangle([x, yy + 6, x + 12, yy + 18], fill=f)
        d.text((x + (20 if f else 0), yy), t, fill="#222", font=F(17, not f))
    UT.mkdir(exist_ok=True)
    im.save(UT / "karta.png")


def rita_fast(g):
    """Karta över exempelfastigheterna i två rader: hus, vägar, staket och växter."""
    from PIL import Image, ImageDraw, ImageFont
    F_ = lambda n, fet=False: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if fet else "segoeui.ttf"), n)  # noqa: E731
    sk, rader = 7, [(-170, 135), (130, 345), (385, 575)]
    B, rh = int(305 * sk) + 80, 104 * sk + 60
    tomter = [t for t in g.tomter if t.djup]
    im = Image.new("RGB", (B, 110 + len(rader) * rh + 60 + 30 * math.ceil(len(tomter) / 2)), "#f7f5ef")
    d = ImageDraw.Draw(im)
    d.text((40, 24), "Exempelfastigheter: så är husen tänkta (strax norr om utställningsgatan)", fill="#222", font=F_(36, True))
    for i, (s0, s1) in enumerate(rader):
        y0 = 110 + i * rh
        X, Y = lambda s: 40 + (s - s0) * sk, lambda q: y0 + (174 - q) * sk                      # noqa: B023,E731
        d.rectangle([X(s0), Y(174), X(s1), Y(72)], fill="#cfdcb8")
        d.rectangle([X(s0), Y(170 if s0 < 380 else 131), X(min(s1, 565)), Y(131 if s0 < 380 else 108)], fill="#c9c6bd")
        for nr, t in enumerate(tomter, 1):
            if not (s0 <= t.s0 and t.s1 <= s1):
                continue
            for mat, bredd, pts, _ in t.vagar:
                d.line([(X(s), Y(q)) for s, q in pts], fill="#8a5a3c" if "Flower" in mat else "#777" if "Asphalt" in mat else "#d8c69a", width=int(bredd * sk))
            for p in sorted(t.ting, key=lambda p: not p.hus):
                r = p.ruta
                m, n = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
                if re.match("[tb]_", p.namn):
                    h = min(2.6 if p.namn[0] == "t" else .8, (r[2] - r[0]) / 2)
                    d.ellipse([X(m - h), Y(n + h), X(m + h), Y(n - h)], outline="#2f6b2a", fill="#6fa35a")
                elif p.hus:
                    d.rectangle([X(r[0]), Y(r[3]), X(r[2]), Y(r[1])], fill="#d9705f", outline="#333")
                    if r[2] - r[0] > 9:
                        d.text((X(m), Y(n)), p.namn[3:].split("_")[0], fill="#111", font=F_(16), anchor="mm")
                else:
                    d.rectangle([X(r[0]), Y(max(r[3], r[1] + .25)), X(max(r[2], r[0] + .25)), Y(r[1])], fill="#5b3a1e" if re.search("Fence|Wall", p.namn) else "#2d5f9a")
            d.text((X(t.s0) + 4, Y(172 if t.sida > 0 else 80)), f"F{nr}", fill="#111", font=F_(26, True))
    for i, t in enumerate(tomter):
        d.text((40 + i % 2 * (B // 2), 110 + len(rader) * rh + 10 + i // 2 * 30), f"F{i + 1}  {t.titel}", fill="#222", font=F_(19))
    im.save(UT / "fastigheter.png")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    g, planerade, utan, bort = stall_allt()
    nyheter(g)
    for i, p in enumerate([p for p in g.platser if p.visas], 1):
        p.nr = i
    g.tomter, saknas = F.bygg(sys.modules[__name__])
    fel = kontroll(g) + F.kontroll(sys.modules[__name__], g.tomter) + [f"finns inte: {n}" for n in saknas]
    shutil.rmtree(TMP / "varld", ignore_errors=True)
    skriv_varld(g, TMP / "varld")
    skriv_lista(g, planerade, utan, bort)
    rita(g)
    rita_fast(g)
    (TMP / "cam.txt").write_text(kamera() + "\n", encoding="utf-8")
    def vy(s, q, upp, s2, q2, upp2=1.5):
        (x, z), (a, c) = varld(s, q), varld(s2, q2)
        y = mark(x, z) + upp
        return f"{x:.1f} {y:.1f} {z:.1f}|{a - x:.3f} {mark(a, c) + upp2 - y:.3f} {c - z:.3f}"
    (TMP / "cam_gm.txt").write_text(vy(-197, 37, 13, -60, 38.5, 3.0) + "\n", encoding="utf-8")
    S = []
    for t in g.tomter:
        if t.djup:
            m, b = (t.s0 + t.s1) / 2, t.s1 - t.s0
            S += [f"{t.nyckel}_1|" + vy(m - b * .45, t.q(-14 - b * .12), 8 + b * .12, m + 2, t.q(12)), f"{t.nyckel}_2|" + vy(m + b * .3, t.q(-6), 1.8, m - b * .1, t.q(12), 2.5)]
            if t.sida < 0 or t.nyckel == "station":
                S.append(f"{t.nyckel}_3|" + vy(t.s1 - 3, t.q(t.djup + 2), 7, m - 2, t.q(t.djup * .5)))
    (TMP / "shots_f.txt").write_text("\n".join(S) + "\n", encoding="utf-8")
    (TMP / "platser.json").write_text(json.dumps([dict(nr=getattr(p, "nr", 0), namn=p.namn, kv=p.kv, x=p.x, z=p.z, y=p.y, rel=p.rel, yaw=p.yaw, ruta=[float(v) for v in p.ruta]) for p in [*g.platser, *(p for t in g.tomter for p in t.ting)]], indent=0), encoding="utf-8")
    print(f"{sum(p.visas for p in g.platser)} utställda, gatan slutar vid s {max(p.ruta[2] for p in g.platser if p.kv != 'vatten'):.0f} av {SLUT:.0f}")
    print("per kvarter", dict(Counter(p.kv for p in g.platser if p.visas)), "| planerade", len(planerade), "| utan .meta", utan, "| ej publika", len(bort))
    lagt = [(p.namn, ogras(p.ruta)) for p in g.platser if p.kv in ("garage_bodar", "handel", "lantbruk") and ogras(p.ruta)]
    print("ogräs under:", lagt, "| varningar:", g.varning)
    print("FEL:" if fel else "KONTROLL OK", *fel, sep="\n  ")
    if "--installera" in sys.argv:
        if fel:
            sys.exit("installeras inte förrän felen är borta")
        print("skrev", skriv_varld(g, MOD / "Worlds"), "filer i modden")
    return 1 if fel else 0


if __name__ == "__main__":
    sys.exit(main())
