r"""Exempelfastigheter: hur varje hus är tänkt i en karta, med tomt, växter, staket och uppfart.

Anropas av utstallning.py. Platsen är taxibanan (q 109-170) och gräsremsorna norr om utställningsgatan, i gatans axlar (s, q).
En tomt har sin egen v = avståndet från "bygatan" (taxibanan) in på tomten. vrid 0 = framsidan mot bygatan, medurs i grader.
Egna objekt plus spelets staket, växter, bilar och möbler. Vägarna är RoadEntity med färdiga punkter: ändrar inte marken.
"""
import math, random, re, zlib
import numpy as np

ALLA = []                                           # tomterna, i ordning längs bygatan


def bygg(U):
    G, ALLA[:] = U.G, []
    import rdb
    r = rdb.parse_rdb(G.DATA / "resourceDatabase.rdb")
    par = [(k, v) if "/" in str(k) else (v, k) for k, v in r.items()]
    spel = {}
    for p, g in par:
        if p.endswith(".et") and p.startswith("Prefabs/"):
            spel.setdefault(p.rsplit("/", 1)[1][:-3], "{" + str(g).strip("{}") + "}" + p)
    alla = G.poster()
    egna = {p["namn"]: p for p in (alla if isinstance(alla[0], dict) else alla[0])}
    slump = random.Random(7)
    saknas = set()

    class Tomt:
        def __init__(t, nyckel, titel, s0, s1, gata, djup, sida):
            """gata = q där tomten börjar, sida -1 = söder om bygatan (inåt = lägre q), +1 = norr."""
            t.nyckel, t.titel, t.s0, t.s1, t.gata, t.djup, t.sida = nyckel, titel, s0, s1, gata, djup, sida
            t.ting, t.vagar, t.hus_rutor, t.fel = [], [], [], []
            ALLA.append(t)

        def q(t, v):
            return t.gata + t.sida * v

        def _yaw(t, vrid, front):
            lokal = ((0 if t.sida < 0 else 180) + vrid - front) % 360
            return lokal, (U.BARING - 90 + lokal) % 360

        def _ruta(t, box, lokal, s, q):
            a = math.radians(lokal)
            h = [(x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)) for x in (box[0], box[3]) for z in (box[2], box[5])]
            return s + min(v[0] for v in h), q + min(v[1] for v in h), s + max(v[0] for v in h), q + max(v[1] for v in h)

        def _lagg(t, namn, res, s, q, yaw, y, ruta, hus=False):
            x, z = U.varld(s, q)
            p = U.Plats(namn, res, "fastighet", float(x), float(z), yaw, y, ruta, visas=False)
            p.hus, p.tomt = hus, t.nyckel
            t.ting.append(p)
            return p

        def hus(t, namn, s, v, vrid=0, fast=None):
            """Mitten vid s, närmaste kanten v meter från bygatan. Golvet läggs efter högsta marken under huset."""
            if namn not in egna:
                saknas.add(namn)
                return None
            p = egna[namn]
            box, f = U.totalbox(p["prefab"]), p.get("framsida_grader")
            lokal, yaw = t._yaw(vrid, 180 if f is None and "Bygg" in namn else (f or 0))
            r = t._ruta(box, lokal, 0, 0)
            os = s - (r[0] + r[2]) / 2
            oq = t.q(v) - (r[3] if t.sida < 0 else r[1])
            ruta = (os + r[0], oq + r[1], os + r[2], oq + r[3])
            lo, hi = U.markspann(ruta)
            grans = 1.0 if box[1] <= -1.8 else .55
            if hi - lo > grans:
                t.fel.append(f"{t.nyckel} {namn}: marken skiljer {hi - lo:.2f} m (får vara {grans})")
            niva = (hi - .12 if hi - lo > .15 else (hi + lo) / 2) if fast is None else fast
            y = niva - U.mark(*U.varld(os, oq))
            t.hus_rutor.append((namn, ruta))
            return t._lagg(namn, p["resurs"], os, oq, yaw, y, ruta, True)

        def sak(t, namn, s, v, vrid=0, dy=0.0):
            """Origo vid (s, v), +Z åt vrid (0 = mot bygatan)."""
            res = egna[namn]["resurs"] if namn in egna else spel.get(namn)
            if not res:
                saknas.add(namn)
                return None
            lokal, yaw = t._yaw(vrid, 0)
            box = U.totalbox(res.split("}")[1]) or (-.2, 0, -.2, .2, .5, .2)
            q = t.q(v)
            return t._lagg(namn, res, s, q, yaw, dy, t._ruta(box, lokal, s, q))

        def staket(t, namn, langd, punkter, hopp=()):
            """Längder längs en linje; hopp = (s0, s1) där det är öppet (grind, uppfart) på linjens första sträcka."""
            for nr, ((s0, v0), (s1, v1)) in enumerate(zip(punkter, punkter[1:])):
                q0, q1 = t.q(v0), t.q(v1)
                L = math.hypot(s1 - s0, q1 - q0)
                n = max(1, round(L / langd))
                rikt = math.degrees(math.atan2(-(q1 - q0), s1 - s0))
                yaw = (U.BARING - 90 + rikt) % 360
                for i in range(n):
                    a, b = i / n, (i + 1) / n
                    sa, qa, sb, qb = s0 + (s1 - s0) * a, q0 + (q1 - q0) * a, s0 + (s1 - s0) * b, q0 + (q1 - q0) * b
                    if nr == 0 and any(min(sa, sb) < h[1] - .3 and max(sa, sb) > h[0] + .3 for h in hopp):
                        continue
                    if namn not in spel:
                        saknas.add(namn)
                        return
                    t._lagg(namn, spel[namn], sa, qa, yaw, 0.0, (min(sa, sb), min(qa, qb), max(sa, sb), max(qa, qb)))

        def hack(t, namn, steg, punkter, hopp=()):
            for (s0, v0), (s1, v1) in zip(punkter, punkter[1:]):
                n = max(1, round(math.hypot(s1 - s0, v1 - v0) / steg))
                for i in range(n):
                    s, v = s0 + (s1 - s0) * (i + .5) / n, v0 + (v1 - v0) * (i + .5) / n
                    if not any(h[0] - .6 < s < h[1] + .6 for h in hopp if v0 == v1):
                        t.sak(namn, s, v, slump.randrange(360))

        def vag(t, material, bredd, punkter, typ="Not-a-road"):
            t.vagar.append((material, bredd, [(s, t.q(v)) for s, v in punkter], typ))

        def grus(t, s, v0, v1, bredd=3.2):
            t.vag(GRUS, bredd, [(s, v0), (s, v1)])

        def gang(t, *punkter, bredd=1.4):
            t.vag(STIG, bredd, list(punkter))

    GRUS = "{EB99D6F378E9EC5F}Assets/Structures/Infrastructure/Roads/Data/Road_Dirt_01.emat"
    STIG = "{B2B7352BF597B226}Assets/Structures/Infrastructure/Roads/Data/TrailGravel_01.emat"
    ASFALT = "{BF9CE9442382F2CF}Assets/Structures/Infrastructure/Roads/Data/Road_Asphalt_E_03.emat"
    LAND = "{6D9276D2FE1EFFF0}Assets/Decals/Soil/FlowerBed/Data/FlowerBed_01.emat"
    SPJALA, BRUN = "WoodenFence_01_4m", "WoodenFence_03_4m"
    BJORK, BJORK_L, RONN, APPLE, PLOMMON = "t_betula_pendula_3s", "t_betula_pendula_2s", "t_sorbus_aucuparia_2s", "t_malus_domestica_2s", "t_prunus_domestica_2s"
    ROS, EN, SYREN = "b_rosa_canina_1s", "b_juniperus_communis_1s", "b_sambucus_nigra_1"

    def uteplats(t, s, v, vrid=180, parasoll="Sunshade_01_blue"):
        t.sak("TableRecreation_01", s, v)
        for i in range(4):
            a = math.radians(45 + 90 * i)
            t.sak("ChairRecreation_01_white", s + 1.0 * math.sin(a), v + 1.0 * math.cos(a), (45 + 90 * i + 180) % 360 if t.sida > 0 else (180 - (45 + 90 * i) + 180) % 360)
        if parasoll:
            t.sak(parasoll, s + 2.0, v + 1.6)

    def odling(t, s, v, n=3, langd=6.0):
        t.vag(LAND, 1.2 * n + .6, [(s, v), (s + langd, v)])
        for i in range(n):
            for k in range(int(langd / .7)):
                t.sak(("CabbageCrop_01", "TomatoCrop_01", "PumpkinCrop_01")[i % 3], s + .4 + k * .7, v - (n - 1) * .6 + i * 1.2, slump.randrange(360))

    # ================= SÖDRA SIDAN (gräs), väster till öster =================
    # Kyrkan på kullen i väster
    t = Tomt("kyrka", "Kyrka med kyrkogård, stenmur och björkar", -163, -107, 131, 56, -1)
    t.hus("SO_Kyrka_Landsort", -135, 18)
    t.staket("StoneWall_01_8m", 8.0, [(-163, 3), (-107, 3), (-107, 53), (-163, 53), (-163, 3)], hopp=[(-139, -131)])
    t.vag(STIG, 2.6, [(-135, 0), (-135, 18)])
    for rad, v in enumerate((14, 22, 30, 38)):
        for k in range(4):
            for bas in (-160, -124):
                s = bas + 2 + k * 3.2
                t.sak(f"GraveStone_E_0{1 + (rad + k) % 2}_{'ABCD'[(rad * 3 + k) % 4]}", s, v, 0)
                if (rad + k) % 3 == 0:
                    t.sak("FlowerpotFlowers_01_begonia_red", s + .5, v - .45)
    for s, v in ((-158, 47), (-145, 49), (-125, 49), (-112, 47), (-159, 7), (-111, 7)):
        t.sak(BJORK, s, v, slump.randrange(360))
    for s in (-141, -129):
        t.sak("BenchStreet_01_green", s, 6.5, 0)
    t.sak("SO_Anslagstavla_01", -143, 1.2, 0)
    t.sak("LampStreet_E_01_4m", -139.5, 9)
    t.sak("S105_darkblue", -119, -4, 90)
    t.sak("S105_white", -112, -4, 90)

    # Två villor från 1960-talet
    for s0, prefab, nyckel, titel, bil, brev, flagg, blom in (
            (-46, "SO_Villa60_TegelRod", "villa_tegel", "Villa i rött tegel: garage, uppfart, flaggstång och trädgård", "S105_beige", "SO_Brevlada_01_Svart", "SO_Flaggstang_Flagga", "begonia_red"),
            (83, "SO_Villa60_PanelGul", "villa_gul", "Villa i gul panel: häck, gräsmatta och odling", "S105_lightblue", "SO_Brevlada_01_Gron", "SO_Flaggstang_Vimpel", "tagetes_yellow"),
            (283, "SO_Villa60_PanelBrun", "villa_brun", "Villa i brun panel: vedbod, friggebod och fruktträd", "S105_darkred", "SO_Brevlada_01_Rod", "SO_Flaggstang_Tom", "begonia_white")):
        t = Tomt(nyckel, titel, s0, s0 + 32, 131, 48, -1)
        t.hus(prefab, s0 + 17, 9.5 if nyckel == "villa_tegel" else 12)
        t.garage_s, t.dorr_s = GARAGE(prefab, t), DORR(prefab, t)
        t.grus(t.garage_s, -1, 9.3 if nyckel == "villa_tegel" else 11.8, 5.2)
        t.gang((t.dorr_s, -.5), (t.dorr_s, 9.3 if nyckel == "villa_tegel" else 11.8))
        t.sak(bil, t.garage_s, 6.5, 0)
        t.sak(brev, t.dorr_s - 1.6, .6, 0)
        oppet = [(t.garage_s - 2.8, t.garage_s + 2.8), (t.dorr_s - 1, t.dorr_s + 1)]
        if nyckel == "villa_gul":
            t.hack(ROS, 1.5, [(s0 + 1, 1.8), (s0 + 31, 1.8)], hopp=oppet)
        else:
            t.staket(SPJALA if nyckel == "villa_tegel" else BRUN, 4.0, [(s0 + .5, 1.6), (s0 + 31.5, 1.6)], hopp=oppet)
        t.staket(SPJALA if nyckel == "villa_tegel" else BRUN, 4.0, [(s0 + .5, 1.6), (s0 + .5, 46)])
        t.staket(SPJALA if nyckel == "villa_tegel" else BRUN, 4.0, [(s0 + .5, 46), (s0 + 31.5, 46)])
        t.sak(flagg, s0 + (4 if t.garage_s > s0 + 16 else 28), 6.5, 0)
        t.sak("FlowerpotFlowers_01_" + blom, t.dorr_s - 1.6, 8.8)
        t.sak("FlowerpotFlowers_01_" + blom, t.dorr_s + 1.6, 8.8)
        uteplats(t, s0 + 13, 30, parasoll={"villa_tegel": "Sunshade_01_blue", "villa_gul": "Sunshade_01_yellow"}.get(nyckel, "Sunshade_01_rainbow"))
        for i, (a, b) in enumerate(((5, 41), (12, 42), (28, 41))):
            t.sak((APPLE, PLOMMON, APPLE)[i], s0 + a, b, slump.randrange(360))
        t.hack(SYREN, 2.4, [(s0 + 30, 32), (s0 + 30, 38)])
        if nyckel == "villa_tegel":
            t.sak("LawnMower_01", s0 + 22, 33, 60)
            t.sak("DeckChair_01_greenstripe", s0 + 19, 29, 160)
            t.sak("DeckChair_01_ochre", s0 + 20.6, 29, 175)
            t.sak("Birdhouse_01_pole", s0 + 8, 36)
        elif nyckel == "villa_gul":
            odling(t, s0 + 19, 36)
            t.sak("Wheelbarrow_01", s0 + 17.5, 34, 40)
            t.sak("Beehive_01_yellow", s0 + 3, 34, 90)
        else:
            t.hus("SO_Friggebod_Falu", s0 + 21, 36, 0)
            t.hus("SO_Vedbod_Falu", s0 + 5.5, 26, 90)
            t.sak("SkewerGrill_01", s0 + 16.5, 32)

    # Radhuslängan
    t = Tomt("radhus", "Radhuslänga: förgårdar, brevlådor, carport och uteplatser", 160, 200.5, 131, 48, -1)
    t.hus("SO_Radhus_4", 176, 10)
    t.vag(STIG, 1.8, [(162, 7.6), (191, 7.6)])
    t.gang((165, 0), (165, 7.6))
    t.gang((187, 0), (187, 7.6))
    t.sak("SO_Brevlada_Rad6", 162.8, 1.2, 0)
    t.hack(ROS, 1.5, [(160.5, 4), (190, 4)], hopp=[(163.6, 166.4), (185.6, 188.4)])
    for i in range(4):
        c = 176 - 13.7 + 27.4 * (i + .5) / 4
        t.sak("FlowerpotFlowers_01_" + ("begonia_red", "tagetes_yellow", "begonia_pink", "tagetes_orange")[i], c + 1.2, 9.4)
        t.sak("TableRecreation_01", c, 34)
        t.sak("ChairRecreation_01_white", c + .9, 34, 270)
        t.sak("ChairRecreation_01_white", c - .9, 34, 90)
        if i % 2:
            t.sak(APPLE, c, 41, 70 * i)
    for i in range(5):
        c = 176 - 13.7 + 27.4 * i / 4
        t.staket("WoodenWall_01_4m", 4.0, [(c, 32), (c, 40)])
    t.vag(ASFALT, 7.0, [(195, -1), (195, 12.6)])
    t.hus("SO_Carport_01", 193, 13)
    t.hus("SO_Garage_Gul", 197.8, 13)
    t.sak("S105_green", 193, 6.5, 0)

    # Lamellhuset
    t = Tomt("lamellhus", "Lamellhus: parkering, återvinning, lekplats och björkar", 201, 248, 131, 48, -1)
    t.hus("SO_Lamellhus_3van", 218, 14)
    t.gang((218, 0), (218, 13.6), bredd=2.4)
    t.vag(STIG, 2.0, [(204, 11.5), (232, 11.5)])
    t.hus("SO_Atervinningsstation_01", 240, 3)
    t.vag(ASFALT, 11, [(240, -1), (240, 13)])
    t.hus("SO_Lekplats_01", 240, 22)
    t.sak("BenchStreet_01_red", 233, 27, 90)
    t.sak("BenchStreet_01_green", 211, 9.8, 0)
    t.sak("BenchStreet_01_green", 225, 9.8, 0)
    t.sak("BinStreet_01", 222.6, 10)
    t.sak("LampStreet_E_01_4m", 215.8, 5)
    t.sak("LampStreet_E_01_4m", 232, 16)
    t.hack(ROS, 1.4, [(204, 6), (231, 6)], hopp=[(215, 221)])
    for s, v in ((204, 34), (212, 38), (222, 36), (231, 39), (245, 38), (203, 9)):
        t.sak(BJORK if v > 20 else RONN, s, v, slump.randrange(360))
    t.sak("PicnicTable_01", 226, 32, 20)
    for i, b in enumerate(("S105_yellow", "S105_darkgreen", "S1203_transport_white", "S105_red")):
        if b in spel:
            t.sak(b, 206 + i * 3.2, -3.5, 180)

    # Torpet
    t = Tomt("torp", "Rött torp: vedbod, dass, friggebod, gärdsgård och potatisland", 251, 281, 131, 48, -1)
    t.hus("SO_House_Wooden_E_1I01_Falu", 266, 13)
    t.staket("PoleFence_01_6m_A", 6.0, [(251.5, 1.5), (280.5, 1.5)], hopp=[(264.5, 268), (271, 275)])
    t.staket("PoleFence_01_6m_A", 6.0, [(251.5, 1.5), (251.5, 46), (280.5, 46), (280.5, 1.5)])
    t.gang((266, 0), (266, 12.6))
    t.grus(273.5, -1, 24, 2.8)
    t.hus("SO_Vedbod_Falu", 275, 27)
    t.hus("SO_Dass_01", 278, 38)
    t.hus("SO_Forrad_Falu", 255, 28)
    t.sak("LogChopping_01", 270, 27.5)
    t.sak("WoodPile_01_A", 268, 31.5, 90)
    t.sak("SO_Mjolkpall_01_Kannor", 262, .4, 0)
    t.sak("SO_Brevlada_01_Rod", 268.6, .4, 0)
    t.sak("UAZ469_covered_CIV_forest", 273.5, 10, 0)
    odling(t, 256, 39, 3, 7)
    t.sak("Bucket_01", 264, 38)
    t.sak(BJORK, 255, 8, 20)
    t.sak(APPLE, 270, 40, 80)
    t.sak(SYREN, 259, 12)
    uteplats(t, 257, 20, parasoll=None)

    # Gården öster ut
    t = Tomt("gard", "Gård: mangårdsbyggnad, ladugård, maskinhall, vedbod och hagar", 393, 535, 107.5, 34, -1)
    t.hus("SO_FarmHouse_E_1L01_Falu", 409, 6)
    t.hus("SO_Vedbod_Falu", 426, 24)
    t.hus("SO_Ladugard_01", 518, 8)
    t.hus("SO_Maskinhall_Falu", 453, 9)
    t.vag(GRUS, 6.0, [(425, 4.2), (530, 4.2)])
    t.grus(424, -1, 22, 3.4)
    t.grus(486, -1, 5, 5)
    t.staket("WoodenFence_03_4m", 4.0, [(394, 2), (419, 2)], hopp=[(406, 410)])
    t.staket("WoodenFence_03_4m", 4.0, [(394, 2), (394, 30), (419, 30)])
    t.gang((408, -.5), (408, 6))
    for i in range(5):
        t.sak("HayBale_01", 479 + i * 2.3, 27, 0)
    t.sak("HaystackDryer_01", 480, 21, 90)
    t.staket("PoleFence_01_6m_A", 6.0, [(476, 13), (500, 13), (500, 31.5), (476, 31.5), (476, 13)])
    t.sak("Trough_01", 496, 20, 90)
    t.sak("SO_Mjolkpall_01_Rod_Kannor", 421, .2, 0)
    t.sak("SO_Brevlada_01_Vit", 411, .6, 0)
    t.sak("SO_Flaggstang_Vimpel", 398, 8, 0)
    t.sak("WoodPile_01_A", 430.6, 27, 0)
    t.sak("PlowWreck_01", 480, 1.5, 80)
    t.sak("CultivatorWreck_01", 492, 1.5, 80)
    t.sak("S1203_cargo_blue", 430, 4, 90)
    t.sak(APPLE, 397, 22, 10)
    t.sak(APPLE, 397, 28, 120)
    t.sak("t_betula_pendula_3s", 502.5, 27)

    # Svamptornet
    t = Tomt("vattentorn", "Vattentorn: stängsel, grusväg och tallar", 537, 569, 107.5, 34, -1)
    t.hus("SO_Vattentorn_Svamp", 553, 7)
    t.staket("NetFence_02_8m", 8.0, [(537, 2), (569, 2)], hopp=[(551, 555)])
    t.staket("NetFence_02_8m", 8.0, [(569, 2), (569, 32), (537, 32), (537, 2)])
    t.grus(553, -1, 7, 4)
    for s, v in ((540, 28), (566, 28), (540, 6)):
        t.sak("t_pinus_sylvestris_2s", s, v)

    # ================= NORRA SIDAN (taxibanans asfalt) =================
    t = Tomt("skola", "Skola: skolgård, flaggstång, bänkar och fotbollsmål", -122, -58, 141, 30, 1)
    t.hus("SO_Skola_Tegel", -90, 11.5)
    t.sak("SO_Flaggstang_Flagga", -108, 3, 0)
    for s in (-101, -96, -84, -79):
        t.sak("BenchStreet_01_red" if s % 2 else "BenchStreet_01_green", s, 9.5, 0)
    for s in (-104, -76):
        t.sak("FlowerpotStreet_01_rect_long_Tagetes_orange", s, 9.5, 0)
    t.sak("GoalPost_01", -121, 6, 270)
    t.sak("GoalPost_01", -110, 6, 90)
    t.staket("NetFence_01_4m_green", 5.0, [(-122, 0), (-58, 0)], hopp=[(-97, -83)])
    t.sak("SO_Busskur_Glas_01", -66, -2.2, 0)
    t.sak("SO_Hallplats_01", -69.5, -2.6, 0)
    t.sak("BinStreet_01", -93.5, 9.3)

    t = Tomt("station", "Järnvägsstation: perrong, spår, busskur och anslagstavla", -42, 42, 138, 33, 1)
    h = t.hus("SO_Station_01", 0, 1.5)
    kant = t.gata if h is None else h.ruta[3]
    niva = U.mark(*U.varld(0, kant + 3))
    for i in range(4):
        s = -30 + 20 * i
        t.hus("SO_Perrong_20m", s, kant - t.gata + .15, 180, fast=niva)
        t.hus("SO_Spar_20m", s, kant - t.gata + 4.45, 0, fast=niva)
    for i in range(3):
        t.sak("BenchStreet_01_green", -30 + 30 * i + 4, kant - t.gata + 1.0, 180, dy=.5)
    t.sak("SO_Anslagstavla_Tatort_01", -25, 2.5, 0)
    t.sak("SO_Telefonkiosk_01", 24, 2.5, 0)
    t.sak("SO_Postlada_Gul", 26.5, 2.5, 0)
    t.sak("SO_Busskur_Tra_01", 33, .5, 0)
    t.sak("SO_Hallplats_01", 36.5, -.2, 0)
    t.sak("S105_randomized", -33, 5, 0)
    t.sak("S105_darkbrown", -36.5, 5, 0)

    t = Tomt("butik", "Livsmedelsbutik CIPCA: kundparkering, återvinning och korvkiosk", 52, 98, 140, 27, 1)
    t.hus("SO_Lanthandel_01", 72, 6)
    for i, b in enumerate(("S105_lightgreen", "S105_white", "S1203_transport_red", "S105_beige")):
        t.sak(b, 60 + i * 3.1, 2.4, 180)
    t.sak("SignParking_01_pole", 57.6, 3)
    t.hus("SO_Korvkiosk_01", 91, 5)
    t.sak("PicnicTable_01", 87, 3.2, 90)
    t.hus("SO_Atervinningsstation_01", 91, 17)
    t.sak("SO_Anslagstavla_Landsbygd_01", 82.5, 4, 0)
    t.sak("SO_Postlada_Bla", 85, 5.6, 0)
    t.sak("BinStreet_01", 85, 7)

    t = Tomt("mack", "Bensinstation MACKAPÄR: pumpar, skärmtak, butik och prisskylt", 101, 133, 134, 33, 1)
    t.hus("SO_Bensinstation_Mackapar", 117, .3)
    t.sak("TirePile_01_small", 134, 28)

    t = Tomt("fabrik", "Fabrik: lastplats, containrar, lastpallar och tegelvattentorn", 140, 194, 137, 31, 1)
    t.hus("SO_Fabrik", 161, .8)
    t.hus("SO_Vattentorn_Tegel", 188.5, 14)
    t.sak("CargoContainer_01_20ft_blue", 184.5, 6, 0)
    t.sak("CargoContainer_01_20ft_green", 188, 6, 0)
    for i in range(3):
        t.sak("Pallet_01_Pile", 192, 3 + i * 2.2, 90)
    t.sak("S1203_cargo_white", 180, -3.5, 90)

    # Bygatan: lampor längs södra kanten
    t = Tomt("gatan", "Bygatan: gatlyktor", -200, 345, 131, 0, -1)
    upptagna = [(x.garage_s - 3.2, x.garage_s + 3.2) for x in ALLA if hasattr(x, "garage_s")] + [(265, 276), (234, 246), (191, 199)]
    for s in (-150, -115, -80, -4, 47, 81.5, 160, 202, 250, 282, 316):
        s += next((7 for a, b in upptagna if a < s < b), 0)
        t.sak("LampStreet_E_02_single", s, -.4, 0)
    return ALLA, sorted(saknas)


def GARAGE(prefab, t):
    """s för garageportens mitt. Husens framsida är -Z; garaget ligger på +x-sidan (mätt i speltest\\villa.txt: x 6.45)."""
    h = next(p for p in t.ting if p.namn == prefab)
    return _punkt(h, 6.45, t)


def DORR(prefab, t):
    h = next(p for p in t.ting if p.namn == prefab)
    return _punkt(h, -3.33, t)


def _punkt(h, x, t):
    import utstallning as U
    a = math.radians(h.yaw)
    wx, wz = h.x + x * math.cos(a), h.z - x * math.sin(a)
    return float((np.array([wx, wz]) - U.HORN) @ U.US)


# ---------- kontroll och utdata ----------
def kontroll(U, tomter):
    fel = [f for t in tomter for f in t.fel]
    hus = [(t, p) for t in tomter for p in t.ting if p.hus]
    par = lambda a, b: a in ("SO_Perrong_20m", "SO_Spar_20m", "SO_Station_01") and b in ("SO_Perrong_20m", "SO_Spar_20m", "SO_Station_01")  # noqa: E731
    lapp = lambda a, b, m=0.0: a[0] < b[2] - m and b[0] < a[2] - m and a[1] < b[3] - m and b[1] < a[3] - m  # noqa: E731
    for i, (t, p) in enumerate(hus):
        if U.krock(p.ruta, [], 0):
            fel.append(f"{t.nyckel} {p.namn}: krockar med vanilla-objekt")
        for u, o in hus[i + 1:]:
            if not par(p.namn, o.namn) and lapp(p.ruta, o.ruta):
                fel.append(f"{t.nyckel} {p.namn} krockar med {u.nyckel} {o.namn}")
        for u in tomter:
            for o in u.ting:
                if not o.hus and not re.match(r"[tb]_|Flowerpot|Lamp|SO_Brev", o.namn) and lapp(p.ruta, o.ruta, .15) and not (p.namn == "SO_Perrong_20m" and "Bench" in o.namn):
                    fel.append(f"{t.nyckel}: {o.namn} vid s {(o.ruta[0] + o.ruta[2]) / 2:.0f} q {(o.ruta[1] + o.ruta[3]) / 2:.0f} står i {p.namn}")
    for t in tomter:
        for p in t.ting:
            if not p.hus and not re.match(r"[tb]_", p.namn) and U.krock(p.ruta, [], -.3):
                fel.append(f"{t.nyckel} {p.namn} vid s {p.ruta[0]:.0f} q {p.ruta[1]:.0f}: krockar med vanilla-objekt")
            if p.hus and t.nyckel != "gatan" and not (t.s0 - .5 <= p.ruta[0] and p.ruta[2] <= t.s1 + .5):
                fel.append(f"{t.nyckel} {p.namn}: utanför tomten i s ({p.ruta[0]:.1f} till {p.ruta[2]:.1f})")
    return fel


LYFT = 0.08


def lager(U, t):
    """Lagertext för en tomt: sakerna plus vägarna som RoadEntity (följer marken, ändrar den inte)."""
    for p in t.ting:
        p.visas = False
    text = U.lagertext(t.ting).replace(" SO_U_", f" SO_U_F_{t.nyckel}_")
    for i, (mat, bredd, pts, typ) in enumerate(t.vagar):
        fin = []
        for (s0, q0), (s1, q1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(s1 - s0, q1 - q0)))
            fin += [(s0 + (s1 - s0) * k / n, q0 + (q1 - q0) * k / n) for k in range(n)]
        fin.append(pts[-1])
        x0, z0 = U.varld(*fin[0])
        y0 = U.mark(x0, z0) + LYFT                        # utan lyft ligger vägen i samma höjd som marken och syns bara fläckvis
        L = [f"RoadEntity SO_V_{t.nyckel}_{i} {{\n coords {U.tal(x0)} {U.tal(y0)} {U.tal(z0)}\n SplinePoints {{\n"]
        for k, (s, q) in enumerate(fin):
            x, z = U.varld(s, q)
            L.append(f'  ShapePoint "{{5F{zlib.crc32(f'{t.nyckel}{i}'.encode()) & 0xFFFFFF:06X}{k:08X}}}" {{\n   Position {U.tal(x - x0)} {U.tal(U.mark(x, z) + LYFT - y0)} {U.tal(z - z0)}\n  }}\n')
        L.append(f' }}\n IsClosedSpline 0\n Type "{typ}"\n Width {bredd}\n Material "{mat}"\n RandomSeed {100 + i}\n}}\n')
        text += "".join(L)
    return text
