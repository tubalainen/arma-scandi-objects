r"""Granskningskartan: alla publika objekt i Swedish Objects uppställda på Arlands flygplats, i en EGEN modd (issue 47).

    python tools\granskning\granskning.py            räknar ut platserna, skriver modden granskning\SwedishObjectsGranskning,
                                                     granskning\karta.png, lista.md, lista.csv, checklista.md/.html och .tmp\granskning\platser.json

Facit är Game Master-fliken (SkandinaviskaObjekt.conf): varje post där ska stå på kartan, utom de två förskolorna för backe.
Rör ingenting i mod\SkandinaviskaObjekt. Harnessen letas i Q:\Claude\workbench-api-baseline även när skriptet körs ur en worktree.
"""
import csv, hashlib, html, json, math, re, sys
from collections import Counter
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HARNESS = next(p for p in (ROOT.parent / "workbench-api-baseline/tools", Path("Q:/Claude/workbench-api-baseline/tools")) if p.exists())
sys.path[:0] = [str(HERE), str(ROOT / "tools/utstallning"), str(ROOT / "tools/gm"), str(ROOT / "tools/objektlista"), str(HARNESS)]
import nat  # noqa: E402
import utstallning as U  # noqa: E402

MOD, UT = U.MOD, ROOT / "granskning"
ADDON = UT / "SwedishObjectsGranskning"
TMP = ROOT / ".tmp/granskning"
NAMN = "SO_Granskning"
AGUID, WGUID, MGUID = "7E51D0C49A3B6F28", "6C2F8E17B4D05A93", "5D83A6F01C9E472B"
TITEL = "Swedish Objects - Granskningskarta (TEST)"
CIV = "{F26BA0860D54B7DF}Prefabs/MP/Spawning/SpawnPoint_CIV.et"
US_PUNKT = "{5A2220DD0C16958B}Prefabs/MP/Spawning/SpawnPoint_US.et"            # ägaren 2026-12-30
UTELAMNAS = {"E_SO_Forskola_01_Backe": "gjord för sluttning, kartan är plan", "E_SO_Forskola_01_Gard_Backe": "gjord för sluttning, kartan är plan"}
VATTEN = re.compile(r"^SO_(Sjobod|Bathus|Eka)_")
START, SLUT = -235.0, 640.0

# (avdelning, vad som hör dit, radtyp). Första träffen gäller.
AVD = [
    ("Bostadshus", r"House_Wooden|FarmHouse|Villa60|Lamellhus|Radhus", "hus2"),
    ("Garage, bodar och dass", r"SO_Garage|Carport|Friggebod|SO_Forrad|Vedbod|Dass_", "hus3"),
    ("Lantbruk, industri och vattentorn", r"Ladugard|Maskinhall|SO_Fabrik|Vattentorn", "hus2"),
    ("Kyrka, skola, förskola och polis", r"Kyrka_|SO_Skola|SO_Forskol|Polishus", "hus2"),
    ("Butiker, bensinstation och kiosk", r"Lanthandel|Systembolaget|Bensin|Korvkiosk", "hus2"),
    ("Järnväg", r"Station_01|Perrong|SO_Spar_|Stoppbock", "hus3"),
    ("Utemiljö", r"Atervinning|Lek_|Lekplats|Anslagstavla_(01|Land|Tat)|Busskur|Hallplats|Flaggstang|Brevlada|Postlada|Mjolkpall|Telefonkiosk|Alg_Brons|"
                 r"Blomurna|SO_Dalahast$|Fontan|Gatlykta|Lommannen|SO_Midsommarstang|Runsten|Gardesgard|Parksoffa|Pollare|Rabatt", "mellan"),
    ("Redskap, inredning och tavlor", r"SO_Grep|Hotjuga|Skyffel|Spade|Moraklocka|Kakelugn|Matta_(Bla|Rod)|SO_Tavla|SO_Foto|SO_Affisch|Reklam|Kyrkkonst|SO_Skylt", "sma"),
    ("Lanthandelns och Systembolagets inredning", r"SO_Butik|SO_Bolag", "sma"),
    ("Polisens inredning", r"SO_Polis_", "sma"),
    ("Förskolans saker", r"SO_Fsk_", "sma"),
]
# rader tvärs över banan: (q-kant mot gatan, djup, riktning framsidan pekar mot: +1 = norr)
RADER = {"hus2": [(33.5, 34, 1), (46.5, 34, -1)], "hus3": [(20, 20, 1), (31, 20, -1), (60.5, 20, -1)],
         "mellan": [(9, 9, 1), (13.5, 9, -1), (36, 9, 1), (40.5, 9, -1), (63, 9, 1), (67.5, 9, -1)],
         "sma": [(q, 4.5, -1) for q in np.arange(8.8, 66, 7.8)]}
LUCKA = {"hus2": 6.0, "hus3": 5.0, "mellan": 2.2, "sma": 1.2}


def poster():
    """Allt i GM-fliken: [{namn, titel, res, delar}]. delar bara för de sammansatta (förskola med gård)."""
    import gm_objekt
    conf = (MOD / "Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf").read_text(encoding="utf-8-sig")
    filer = re.findall(r'"\{[0-9A-F]{16}\}([^"]+\.et)"', conf)
    lista = {x["res"]: x for x in gm_objekt.lista()[0]}
    fram = {o["namn"]: o.get("framsida_grader") for o in json.loads((ROOT / "objektlista/objekt.json").read_text(encoding="utf-8"))["objekt"] if o.get("namn")}
    ut, bort = [], []
    basen = lambda f: re.match(r'[^\n]*?: "(\{[0-9A-F]{16}\}[^"]+)"', (MOD / f).read_text(encoding="utf-8-sig"))  # noqa: E731
    fil_av = {re.search(r'"(\{[0-9A-F]{16}\})', (MOD / (f + ".meta")).read_text(encoding="utf-8"))[1]: f for f in (p.relative_to(MOD).as_posix() for p in (MOD / "PrefabsEditable").rglob("E_*.et"))}
    for f in filer:
        n, m = Path(f).stem, basen(f)
        if n in UTELAMNAS:
            bort.append((n, UTELAMNAS[n]))
            continue
        if m:
            x = lista[m[1]]
            ut.append(dict(namn=x["namn"], titel=x["titel"], res=x["res"], fram=fram.get(x["namn"]), delar=None))
            continue
        t = (MOD / f).read_text(encoding="utf-8-sig")
        delar = []
        for r, *v in re.findall(r'm_Prefab "([^"]+)"\s*m_vPosition (\S+) (\S+) (\S+)\s*m_vAngles 0 (\S+) 0\s*m_fScale 1\s', t):
            ref = basen(fil_av[r[:18]])[1] if r[:18] in fil_av else re.match(r'[^\n]*?: "(\{[0-9A-F]{16}\}[^"]+)"', U.G.data(r[18:]).decode("utf-8-sig"))[1]      # vanilla
            delar.append((ref, *map(float, v)))
        assert len(delar) == t.count("SCR_EditorLinkEntry"), n
        ut.append(dict(namn=n[2:], titel=re.search(r'Name "([^"]+)"', t)[1], res=None, fram=180, delar=delar))
    assert len(filer) == len(set(filer)) == len(ut) + len(bort), "GM-fliken stämmer inte"
    return ut, bort


def lada(res):
    """Mått ovan mark: det som ligger helt under jord (trappor för sluttning) tar ingen plats på plan mark."""
    rel = res.split("}")[1]
    if rel in _LADA:
        return _LADA[rel]
    L = []
    kedja = U.G.prefab(rel)
    if b := U.G.bounds(kedja[1]):
        L.append(np.array(b).reshape(2, 3))
    for f in kedja[3]:
        if t := U.G.data(f):
            for _, s in U.block(t.decode("utf-8", "replace").splitlines(), 0)[0][:1]:
                L += U._barnlador(s or [], 0)
    L = [x for x in L if x[1][1] > -.05] or L
    _LADA[rel] = tuple(float(v) for v in (*np.array(L)[:, 0].min(0), *np.array(L)[:, 1].max(0))) if L else None
    return _LADA[rel]


_LADA = {}


def kropp(p):
    """Klumpen som ska ställas: (låda, framsida i grader, delar [(prefab, x, y, z, yaw)])."""
    if p["delar"]:
        x0, z0, x1, z1 = 99, 99, -99, -99
        for r, x, y, z, a in p["delar"]:
            b = lada(r) or (-1.2, 0, -1.2, 1.2, .02, 1.2)
            for i in (0, 3):
                for k in (2, 5):
                    h = U.vrid(0, a, 0) @ np.array([b[i], 0, b[k]]) + (x, 0, z)
                    x0, z0, x1, z1 = min(x0, h[0]), min(z0, h[2]), max(x1, h[0]), max(z1, h[2])
        return (x0, 0, z0, x1, 3, z1), 180, p["delar"]
    b = lada(p["res"])
    if not b:                                             # markdekaler utan modell
        h = 2.2 if "Grasmatta" in p["namn"] else 1.2
        b = (-h, 0, -h, h, .02, h)
    f = p["fram"]
    if f is None:
        f = 0 if VAGGIG(b) or "Utemiljo" in p["res"] or "Moraklocka" in p["namn"] or "/Inredning/" in p["res"] or "Forskola" in p["res"] else 180
    return b, f, [(p["res"], 0.0, 0.0, 0.0, 0.0)]


VAGGIG = lambda b: b[2] > -.06 and b[5] > .02                                                     # ryggen i z = 0  # noqa: E731
# Det här, och bara det här, sätts mot en mur (ägaren 2026-12-30: inga staket på muren, inget på pelarna).
VAGGSAK = re.compile(r"^SO_(Tavla|Affisch|Reklam|Kyrkkonst|Skylt)_|^SO_(Grep|Hotjuga|Skyffel|Spade)_|^SO_Butik_Gavel|^SO_Polis_(Anslagstavla|Flaggskylt|Fotovagg|Vaggskylt|Whiteboard)"
                     r"|^SO_Fsk_(Affisch|Alfabet|Anslagstavla|Fodelsedagar|Handdukar|Hyllplan|Kapprad|Malningar|Matsedel|Siffror|Skylt|Teckningar|Tvattstall|Veckoschema|Whiteboard)")
PA_GOLV = re.compile(r"Grep|Hotjuga|Skyffel|Spade|Gavel|Fotovagg|Handdukar|Kapprad|Tvattstall")      # höjden är inbyggd, y = 0
STAKET = [("SO_Fsk_Staket_2m_B", 0.0), ("SO_Fsk_Staket_2m", 2.0), ("SO_Fsk_Grind", 3.655), ("SO_Fsk_Staket_1m", 4.81), ("SO_Fsk_Staket_Stolpe", 5.31)]   # måtten från förskolans gård
SLAT = "{%s}Prefabs/Structures/Walls/Concrete/SilageWall_01/SilageWall_01_5m_M1.et"                  # slät 5 m-mur utan pelare, för det som är bredare än ett fält
FALT, MURL = (.20, 3.00), 3.0                          # släta fältet på ConcreteWall_01_3m_white; pelaren står på 0-0,195 och sticker ut 0,07 m (nat.py)
MARG, MELLAN = .08, .15
LITEN = lambda b: max(b[3] - b[0], b[5] - b[2]) < .46 and b[4] - b[1] < .5                         # ställs på bord  # noqa: E731


def klumpar(ps, typ):
    """Småsaker samlas på vita murar och bord; resten står var för sig. -> [(låda, framsida, delar, poster)]"""
    if typ != "sma":
        return [(*kropp(p), [p] * len(kropp(p)[2])) for p in ps]
    vagg, bord, ut, st = [], [], [], {}
    for p in ps:
        b = lada(p["res"])
        if p["namn"] in dict(STAKET):
            st[p["namn"]] = p
        elif VAGGSAK.search(p["namn"]):
            vagg.append((p, b))
        elif b and LITEN(b):
            bord.append((p, b))
        else:
            ut.append((*kropp(p), [p]))
    if st:                                                # ett kort staket på marken med grinden i
        ut.append(((-1.05, 0, -.8, 5.4, 1.6, 1.4), 0, [(st[n]["res"], x, 0.0, 0.0, 0.0) for n, x in STAKET], [st[n] for n, _ in STAKET]))
    bred = lambda b: b[3] - b[0]  # noqa: E731
    rum = FALT[1] - FALT[0] - 2 * MARG
    falt = []                                             # ett fält = det som får plats mellan två pelare
    for p, b in vagg:
        if bred(b) > rum:
            ut.append(mur([[(p, b)]], slat=True))
        elif falt and sum(bred(x) + MELLAN for _, x in falt[-1]) + bred(b) <= rum:
            falt[-1].append((p, b))
        else:
            falt.append([(p, b)])
    ut += [mur(falt[i:i + 4]) for i in range(0, len(falt), 4)]
    tb = U.G.bounds(U.G.prefab(U.BORD.split("}")[1])[1])
    for i in range(0, len(bord), 3):
        grupp = bord[i:i + 3]
        ut.append((tb, 0, [(U.BORD, 0.0, 0.0, 0.0, 0.0)] + [(p["res"], (.5, 0, -.5)[j], U.MATT["bord_hojd"] - b[1], 0.0, 0.0) for j, (p, b) in enumerate(grupp)], [None] + [p for p, _ in grupp]))
    return ut


def muryta(res):
    """Synliga ytans djup (rutnät 2 cm) ur modellen; kollisionen är inte samma yta."""
    if res not in _YTA:
        P, T = nat.nat(U.G.data(U.G.prefab(res.split("}")[1])[1]))
        xs, ys = np.arange(0, 5.0, .02), np.arange(0, 2.7, .02)
        _YTA[res] = nat.djup(P, T, xs, ys)
    return _YTA[res]


_YTA = {}


def mur(falt, slat=False):
    """En mursträcka, ett 3 m-block per fält. +X ligger till vänster för den som tittar, så ordningen läggs från höger x."""
    n, res = len(falt), slatmur() if slat else U.VAGG
    delar, vem, dj, L = [(res, MURL * i, 0.0, 0.0, 0.0) for i in range(n)], [None] * n, .1, 4.9 if slat else MURL * n
    for i, saker in enumerate(falt):
        x0 = 0.0 if slat else MURL * (n - 1 - i)
        a, e = (0.0, 4.9) if slat else (x0 + FALT[0], x0 + FALT[1])
        luft = (e - a - sum(b[3] - b[0] for _, b in saker)) / (len(saker) + 1)
        u = e
        for p, b in saker:
            u -= luft + b[3] - b[0]                       # sakens vänstra x-kant
            y = 0.0 if PA_GOLV.search(p["namn"]) else (2.1 if "Flaggskylt" in p["namn"] else 1.55) - (b[1] + b[4]) / 2
            Z = muryta(res)[max(0, int((y + b[1]) / .02)):int((y + b[4]) / .02) + 2, int((u - x0) / .02):int((u - x0 + b[3] - b[0]) / .02) + 2]
            delar.append((p["res"], u - b[0], y, float(Z.max()) + .004 - b[2], 0.0))
            vem.append(p)
            dj = max(dj, .07 + b[5] - b[2])
    return (0, 0, -.13, L, 3, dj), 0, delar, vem


def slatmur():
    import gen_objektlista, rdb
    rel = SLAT[4:]
    return SLAT % rdb.parse_rdb(gen_objektlista.DATA / "resourceDatabase.rdb")[rel]


def kontroll_murar(ting):
    """Räknar om från världens koordinater: inget som står eller hänger inom en halvmeter framför en mur får nå in över en pelare, och allt på muren ska vara en väggsak."""
    fel, antal, minst = [], 0, 9.0
    murar = [t for t in ting if t["res"] == U.VAGG]
    for t in ting:
        if t["res"] == U.VAGG or "SilageWall" in t["res"] or not (b := lada(t["res"])):
            continue
        mot, i_falt = False, False
        for m in murar:
            if math.hypot(t["x"] - m["x"], t["z"] - m["z"]) > 9:
                continue
            w, v = math.radians(m["yaw"]), math.radians(t["yaw"])
            H = []
            for bx in (b[0], b[3]):
                for bz in (b[2], b[5]):
                    dx, dz = t["x"] + bx * math.cos(v) + bz * math.sin(v) - m["x"], t["z"] - bx * math.sin(v) + bz * math.cos(v) - m["z"]
                    H.append((dx * math.cos(w) - dz * math.sin(w), dx * math.sin(w) + dz * math.cos(w)))
            x0, x1, z0, z1 = min(h[0] for h in H), max(h[0] for h in H), min(h[1] for h in H), max(h[1] for h in H)
            if z1 < -.13 or z0 > .5 or x1 < 0 or x0 > MURL + .2:
                continue
            mot = True
            for a, e in ((0.0, FALT[0]), (MURL, MURL + FALT[0])):
                if x0 < e and x1 > a:
                    fel.append(f"PELARE {t['namn']} {x0:.2f}..{x1:.2f}")
            if x0 >= FALT[0] and x1 <= FALT[1]:
                i_falt, minst = True, min(minst, x0 - FALT[0], FALT[1] - x1)
        if mot:
            antal += 1
            if not i_falt or not VAGGSAK.search(t["namn"]):
                fel.append(f"MUR {t['namn']}: {'inte i ett fält' if not i_falt else 'ingen väggsak'}")
    print(f"murkontroll: {len(murar)} murblock, {antal} saker mot dem, minsta avstånd till pelare {minst * 100:.0f} cm, fel {len(fel)}")
    return fel


def lagg(kl, rad, s0):
    """Klumpens läge med vänsterkanten vid s0 -> (yaw, origo s, origo q, ruta). Framsidan på radens kant mot gatan."""
    b, fram, _, _ = kl
    kant, djup, rikt = rad
    for extra in (0, 90):                                 # för djupa saker vänds med gaveln mot gatan
        t = math.radians(((0 if rikt > 0 else 180) - fram + extra) % 360)
        h = [(x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)) for x in (b[0], b[3]) for z in (b[2], b[5])]
        a0, a1, q0, q1 = min(v[0] for v in h), max(v[0] for v in h), min(v[1] for v in h), max(v[1] for v in h)
        if q1 - q0 <= djup:
            os, oq = s0 - a0, kant - q1 if rikt > 0 else kant - q0
            return (U.BARING - 90 + math.degrees(t)) % 360, os, oq, (os + a0, oq + q0, os + a1, oq + q1)
    raise SystemExit(f"för djup: {kl[3]}")


def fyll(kl, typ, s0, s1):
    """Fyller raderna i ordning. None om det inte får plats före s1."""
    ut, r, s, L = [], 0, s0, LUCKA[typ]
    for k in kl:
        while True:
            if r >= len(RADER[typ]):
                return None
            yaw, os, oq, ruta = lagg(k, RADER[typ][r], s)
            if ruta[2] > s1:
                r, s = r + 1, s0
                continue
            lo, hi = U.markspann(ruta)
            if hi - lo > .25 or U.krock(ruta, [], 0):
                s += .5
                continue
            ut.append((k, yaw, os, oq, ruta))
            s = ruta[2] + L
            break
    return ut


def bygg():
    ps, bort = poster()
    vatten = [p for p in ps if VATTEN.search(p["namn"])]
    kvar = [p for p in ps if p not in vatten]
    avd = {a: [] for a, _, _ in AVD}
    for p in kvar:
        a = next((a for a, m, _ in AVD if re.search(m, p["namn"])), None)
        assert a, f"{p['namn']}: ingen avdelning"
        avd[a].append(p)
    s, ting, spawn, nr, avdel = START, [], [], 0, []
    for a, _, typ in AVD:
        kl = klumpar(avd[a], typ)
        s0 = s + 7
        for bredd in np.arange(8, 400, 1.0):
            f = fyll(kl, typ, s0, s0 + bredd)
            if f:
                break
        slut = max(x[4][2] for x in f)
        gata = {"hus2": 40.0, "hus3": 25.5, "mellan": 38.2, "sma": 41.0}[typ]
        spawn.append((a, s + 3.0, gata))
        avdel.append((a, s, slut, [x[4] for x in f]))
        for k, yaw, os, oq, ruta in f:
            t, sedda = math.radians(yaw), {}
            ox, oz = U.varld(os, oq)
            for (res, lx, ly, lz, la), p in zip(k[2], k[3]):
                x, z = ox + lx * math.cos(t) + lz * math.sin(t), oz - lx * math.sin(t) + lz * math.cos(t)
                if p and id(p) not in sedda:
                    nr += 1
                    sedda[id(p)] = nr
                ting.append(dict(nr=sedda.get(id(p), 0) if p else 0, namn=p["namn"] if p else "", titel=p["titel"] if p else "", avd=a, res=res, x=float(x), z=float(z), y=ly,
                                 yaw=(yaw + la) % 360, ruta=[float(v) for v in ruta], hus=typ.startswith("hus")))
        s = slut
    assert s < SLUT, f"slutar vid {s:.0f}, banan räcker till {SLUT}"
    # stranden: samma platser som utställningen räknar ut. Platsväljaren (tomt.py) utgår från -Z mot vattnet, men modellerna har +Z som vattensida sedan 2026-12-27.
    g = type("G", (), dict(platser=[], varning=[]))()
    U.vatten(g, [dict(namn=p["namn"], prefab=p["res"].split("}")[1], resurs=p["res"], svenskt_namn=p["titel"]) for p in vatten])
    assert len(g.platser) == len(vatten), g.varning
    for q in sorted(g.platser, key=lambda q: q.namn):
        nr += 1
        ting.append(dict(nr=nr, namn=q.namn, titel=q.titel, avd="Sjöbodar och båthus vid stranden", res=q.resurs, x=q.x, z=q.z, y=q.y, yaw=q.yaw if "Eka" in q.namn else (q.yaw + 180) % 360, ruta=[float(v) for v in q.ruta], hus="Eka" not in q.namn))
    return ting, spawn, avdel, bort, len(ps)


def klass(res):
    k, _, r, _ = U.G.prefab(res.split("}")[1])
    return k or "GenericEntity", bool(r)


def strandplats(ting):
    """Fri, torr och ganska plan mark nära sjöbodarna."""
    v = [t for t in ting if t["avd"].startswith("Sjöbodar")]
    mx, mz = np.mean([t["x"] for t in v]), np.mean([t["z"] for t in v])
    bast = []
    for x in np.arange(mx - 90, mx + 91, 3):
        for z in np.arange(mz - 90, mz + 91, 3):
            h = [U.mark(x + a, z + b) for a in (-2, 0, 2) for b in (-2, 0, 2)]
            if min(h) > 1.0 and max(h) - min(h) < .9 and all(math.hypot(x - t["x"], z - t["z"]) > 12 for t in v) and not any(abs(o[0] - x) < 3 and abs(o[2] - z) < 3 and not U.arland.MJUKA.search(o[3]) for o in U.OBJ):
                bast.append((math.hypot(x - mx, z - mz), float(x), float(z)))
    return min(bast)[1:]


def skriv(fil, text):
    return U.skriv(fil, text)


def skriv_modd(ting, spawn, us):
    n = 0
    klasser = "".join(f"  %s {k}{'' if k == 'PC' else ' : PC'} {{\n  }}\n" for k in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    meta = lambda guid, rel, kl: f'MetaFileClass {{\n Name "{{{guid}}}{rel}"\n Configurations {{\n{klasser % ((kl,) * 6)} }}\n}}\n'  # noqa: E731
    n += skriv(ADDON / "addon.gproj", f'GameProject {{\n ID "SwedishObjectsGranskning"\n GUID "{AGUID}"\n TITLE "{TITEL}"\n Dependencies {{\n  "58D0FB3206B6F859"\n  "4011137F1A614505"\n }}\n}}\n')
    n += skriv(ADDON / f"Worlds/{NAMN}.ent", f'SubScene {{\n Parent "{U.GM}"\n}}\n')
    n += skriv(ADDON / f"Worlds/{NAMN}.ent.meta", meta(WGUID, f"Worlds/{NAMN}.ent", "ENTResourceClass"))
    lag, vill, sedda = ADDON / f"Worlds/{NAMN}_Layers", {"default": ""}, Counter()
    for t in ting:
        k, rel = klass(t["res"])
        t["rel"] = rel
        t["wy"] = t["y"] if rel else round(U.mark(t["x"], t["z"]) + t["y"], 3)
        if t["avd"].startswith("Sjöbodar"):
            t["wy"] = t["y"]
        nyckel = f"a{[a for a, *_ in AVD].index(t['avd']) + 1:02d}" if not t["avd"].startswith("Sjöbodar") else "a12"
        bas = f"SOG_{t['nr']:03d}" if t["nr"] else f"SOG_X_{nyckel}"
        sedda[bas] += 1
        t["ent"] = bas if t["nr"] and sedda[bas] == 1 else f"{bas}_{sedda[bas]}"
        vill[nyckel] = vill.get(nyckel, "") + f'{k} {t["ent"]} : "{t["res"]}" {{\n coords {U.tal(t["x"])} {U.tal(t["wy"])} {U.tal(t["z"])}\n' + (f' angles 0 {U.tal(t["yaw"])} 0\n' if t["yaw"] else "") + "}\n"
    sp = ""
    for i, (a, x, z, yaw) in enumerate(spawn, 1):
        sp += (f'SCR_SpawnPoint SOG_Spawn_{i:02d} : "{CIV}" {{\n coords {U.tal(x)} {U.tal(U.mark(x, z) + .05)} {U.tal(z)}\n angles 0 {U.tal(yaw)} 0\n'
               f' m_Info SCR_UIInfo "{{56B4CC4ECACA2C37}}" {{\n  Name "{i:02d} {a}"\n }}\n}}\n')
    x, z, yaw = us
    sp += (f'SCR_SpawnPoint SOG_Spawn_US : "{US_PUNKT}" {{\n coords {U.tal(x)} {U.tal(U.mark(x, z) + .05)} {U.tal(z)}\n angles 0 {U.tal(yaw)} 0\n'
           ' m_Info SCR_UIInfo "{56B4CC4ECACA2C37}" {\n  Name "US - Utställningens början"\n }\n}\n')
    vill["spawn"] = sp
    for f in lag.glob("*.layer"):
        if f.stem not in vill:
            f.unlink()
    n += sum(skriv(lag / f"{k}.layer", v) for k, v in vill.items())
    n += skriv(ADDON / f"Missions/{NAMN}.conf", f'''SCR_MissionHeader {{
 World "{{{WGUID}}}Worlds/{NAMN}.ent"
 SystemsConfig "{{8DDC2A311929D52F}}Configs/Systems/GameMasterSystems.conf"
 m_sName "{TITEL}"
 m_sAuthor "Swedish Objects"
 m_sDescription "ENDAST TEST: alla hus och objekt i Swedish Objects uppställda för granskning. Inte för vanligt spel. / TEST ONLY: every building and object in Swedish Objects on display for review. Not for normal play."
 m_sIcon "{{94BD54887EAB8288}}UI/Textures/MissionLoadingScreens/GM_Arland.edds"
 m_sLoadingScreen "{{94BD54887EAB8288}}UI/Textures/MissionLoadingScreens/GM_Arland.edds"
 m_sPreviewImage "{{E44059AE761C1A7D}}UI/Textures/MissionThumbnails/GM_Arland.edds"
 m_sGameMode "TEST"
 m_iPlayerCount 16
}}
''')
    n += skriv(ADDON / f"Missions/{NAMN}.conf.meta", meta(MGUID, f"Missions/{NAMN}.conf", "CONFResourceClass"))
    n += skriv(ADDON / "Scripts/Game/SO_GranskningUS.c", (HERE / "SO_GranskningUS.c").read_text(encoding="utf-8"))
    return n


def unika(ting):
    s = {}
    for t in ting:
        if t["nr"]:
            s.setdefault(t["nr"], t)
    return [s[k] for k in sorted(s)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ting, gator, avdel, bort, antal = bygg()
    u = unika(ting)
    assert len(u) == antal and len({t["namn"] for t in u}) == antal, (len(u), antal)
    spawn = []
    for a, s, q in gator:
        x, z = U.varld(s, q)
        spawn.append((a, float(x), float(z), U.BARING))
    sx, sz = strandplats(ting)
    v = [t for t in ting if t["avd"].startswith("Sjöbodar")]
    spawn.append(("Sjöbodar och båthus", sx, sz, math.degrees(math.atan2(np.mean([t["x"] for t in v]) - sx, np.mean([t["z"] for t in v]) - sz)) % 360))
    ux, uz = U.varld(START - 6, 40.0)                       # fri plan bana väster om första huset
    us = (float(ux), float(uz), U.BARING)
    # inget får stå i vägen: ingen ruta överlappar en annan, och spawnplatserna är fria
    fel = []
    rutor = [(a[0], r) for a in avdel for r in a[3]]
    for i, (_, r) in enumerate(rutor):
        fel += [f"krock {r} {o}" for _, o in rutor[i + 1:] if r[0] < o[2] and o[0] < r[2] and r[1] < o[3] and o[1] < r[3]]
        fel += [f"spawn {a} i ruta" for a, s, q in gator if r[0] - 1.5 < s < r[2] + 1.5 and r[1] - 1.5 < q < r[3] + 1.5]
    fel += kontroll_murar(ting)
    if "torr" in sys.argv:
        print(len(u), "objekt", *fel[:20], sep="\n  ")
        return bool(fel)
    print("ändrade filer i modden:", skriv_modd(ting, spawn, us))
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / "platser.json").write_text(json.dumps(dict(ting=ting, spawn=spawn, us=us), ensure_ascii=False, indent=0), encoding="utf-8")
    sys.modules["granskning"] = sys.modules["__main__"]
    import blad
    blad.skriv_allt(ting, u, spawn, avdel, bort, us)
    print(f"{len(u)} numrerade objekt, {len(ting)} entiteter, banan s {START:.0f}..{avdel[-1][2]:.0f}")
    for a, s, e, r in avdel:
        print(f"  {a}: s {s:.0f}..{e:.0f}")
    print("strandspawn", spawn[-1], "| utelämnade", bort)
    print("FEL" if fel else "KONTROLL OK", *fel[:20], sep="\n  ")
    return bool(fel)


if __name__ == "__main__":
    sys.exit(main())
