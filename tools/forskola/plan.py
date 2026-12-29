r"""Förskolans planritning: vad som står var. Husets koordinater (x, y, z), golv 0,119. yaw 0 = framsidan mot +z, 90 = +x, 180 = -z, 270 = -x."""
G = .121
tak = lambda x: 3.598 - .1067 * max(0, abs(x) - 1.5)
PF = "Prefabs/Props/Furniture/"
V = {"kok": PF + "Kitchen_02.et", "kyl": PF + "Fridge_01.et", "koksbord": PF + "TableKitchen_01.et", "stol": PF + "Chair_01/Chair_01_blue.et", "soffa": PF + "Sofa_01.et", "litetbord": PF + "TableSmall_01/TableSmall_01_LightWood.et",
     "skrivbord": PF + "Desk_01_short.et", "kontorsstol": PF + "ChairOffice_01.et", "dator": "Prefabs/Props/Civilian/Computer_E_01/Computer_E_01_on.et", "rock": PF + "CoatRack_04.et", "vaxt1": PF + "PlantRoom_01.et", "vaxt2": PF + "PlantRoom_02.et",
     "vaxt3": PF + "PlantRoom_03.et", "klocka": PF + "ClockWall_01.et", "forband": PF + "FirstAidBox_01.et", "slackare": "Prefabs/Props/Civilian/FireExtinguisher_01.et", "papperskorg": "Prefabs/Props/Garbage/Bins/BinInterior_01_white.et",
     "lampa": PF + "LampFluorescent/LampFluorescent_01.et", "element": "Prefabs/Structures/BuildingParts/Heating/RadiatorCastIron_01/RadiatorCastIron_01_130_v2.et", "bokhylla": PF + "Bookshelf_01/Bookshelf_01.et"}
INNE = []                                                                          # (namn, x, y, z, yaw)


def s(n, x, z, yaw=0, y=0.):
    INNE.append((n, round(x, 3), round(G + y, 3), round(z, 3), yaw % 360))


def lampor(x, *zz):
    for z in zz:
        INNE.append(("lampa", x, round(tak(abs(x) + .105) + .001, 3), z, 90))


def itak(n, x, z, yaw=0):
    """Hänger i det lutande taket."""
    INNE.append((n, x, round(tak(x) + .002, 3), z, yaw))


class Rum:
    """u = från ytterväggen inåt (0-5,2), w = från rummets södra vägg (0-7)."""
    def __init__(r, sida, z0, syd, norr):                                     # mätta väggar (vagg.py)
        r.s, r.z0, r.zs, r.zn = sida, z0, syd, norr

    def __call__(r, n, u, w, yaw=0, y=0.):
        s(n, r.s * (7.1 - u), r.z0 + w, yaw, y)

    def ytter(r, n, w, y=0., d=0.):
        r(n, d, w, 270 if r.s > 0 else 90, y)

    def inner(r, n, w, y=0., d=0.):
        r(n, 5.2 - d, w, 90 if r.s > 0 else 270, y)

    def syd(r, n, u, y=0., d=0.):
        s(n, r.s * (7.1 - u), r.zs + d, 0, y)

    def norr(r, n, u, y=0., d=0.):
        s(n, r.s * (7.1 - u), r.zn - d, 180, y)

    def grupp(r, bord, u, w, stolar, dx=.42, dz=.62, yaw=0):
        """Bord med stolar på långsidorna; stolarna vända mot bordet, någon lite snett."""
        r(bord, u, w, yaw)
        i = 0
        for sz in (-1, 1):
            for sx in (-1, 1) if len(stolar) <= 4 else (-1, 0, 1):
                if i < len(stolar) and stolar[i]:
                    r("Barnstol_" + stolar[i], u + sx * dx, w + sz * dz, (0 if sz < 0 else 180) + (7, -9, 4, -5, 12, -3)[i])
                i += 1

    def element(r, w):
        r("element", .02, w, 270 if r.s > 0 else 90, .50)


F4 = ("Rod", "Gul", "Bla", "Gron")
# ---- kapprum
for i, n in enumerate(("Kapprad_01", "Kapprad_02", "Kapprad_03")):
    s(n, 5.95 - i * 1.56, 13.385, 180)
s("Kapprad_02", 4.55, 9.62, 0), s("Kapprad_03", 4.55, 9.60, 180)
s("Torkskap", 2.05, 5.91), s("Torkskap", 2.68, 5.91), s("Stovelhylla", 5.45, 5.91), s("vaxt1", 6.55, 6.42)
s("Anslagstavla", 7.09, 9.73, 270, 1.45), s("element", 7.08, 11.48, 270, .50)
s("Fodelsedagar", -1.49, 10.05, 90, 1.45), s("Affisch_Skor", -1.49, 9.22, 90, 1.40), s("Skylt_Valkommen", 0, 5.91, 0, 2.72), s("klocka", 3.45, 5.91, 0, 2.1)
s("Skylt_Skotrum", -1.49, 12.66, 90, 1.50), s("Skylt_Personal", -1.49, 7.02, 90, 1.50), s("slackare", -1.25, 6.35, 90), s("Matta_Trasa", 2.6, 11.4, 90)
lampor(4.6, 7.6, 11.6), lampor(1.2, 7.6, 11.6)
# ---- skötrum (nordväst)
s("Tvattstall", -7.09, 11.35, 90), s("Toalett", -6.45, 9.43), s("Skarmvagg", -5.80, 9.43), s("Toalett", -5.15, 9.43), s("Skarmvagg", -4.50, 9.43)
s("Skotbord", -5.75, 13.385, 180), s("Handdukar", -4.05, 13.385, 180), s("papperskorg", -3.95, 9.75), s("Affisch_Hander", -2.95, 9.43, 0, 1.35)
lampor(-3.7, 11.6), lampor(-5.80, 10.3)                                             # den andra lyser in i båda toalettbåsen
# ---- personal
s("soffa", -4.25, 6.46), s("litetbord", -4.05, 7.45)
s("skrivbord", -5.35, 9.19, 180), s("dator", -6.1, 8.86, 180, .905), s("kontorsstol", -6.2, 8.15, 15), s("rock", -6.65, 6.35), s("vaxt1", -2.33, 6.30), s("forband", -3.4, 9.12, 180, 1.35)
lampor(-4.5, 7.6)
# ---- Blåbäret: lek (öster, närmast kapprummet)
r = Rum(1, -1.4, -1.364, 5.518)
r.syd("Hylla_Leksaker", 1.35), r.syd("Bokhylla", 2.75), r.syd("Alfabet", 2.45, 1.62)
r.norr("Lekspis", 1.15), r.norr("Docksang", 2.10), r.norr("Malningar_01", 2.6, 1.55), r.inner("Lashorna", 5.75), r.inner("Veckoschema", 1.28, 1.40)
r("Hylla_Leksaker_02", 1.0, 3.62, 180), r("Pusselmatta", 3.45, 4.55, 90, .002), r("Dockvagn", 3.05, 6.35, 215), itak("Vimplar", 3.3, 2.2, 90), r.norr("klocka", 3.75, 2.05), r.inner("Hyllplan", 5.75, 1.55), r("Koja", 4.40, .82, 20), r("Tagbana", 3.55, 2.75, 40, .004), r.element(5.32), r("Matta_Bilar", 2.0, 2.0, 90), r("Klossar", 1.75, 2.2, 60, .008), r("Nalle", 2.6, 1.35, 200, .008)
r.grupp("Bord_Runt", 1.55, 4.75, F4, .30, .62), r.element(1.83), lampor(4.5, .6, 3.8)
# ---- ateljé
r = Rum(1, -8.7, -8.682, -1.568)
r.grupp("Bord_Rit", 1.75, 3.5, (*F4, "Rod", "Bla"), .40, .60), r("Staffli", 1.1, 5.9, 100), r("Staffli_02", 2.5, 6.0, 80), r.syd("Hylla_Leksaker_04", 1.35), r.syd("Teckningar_05", 2.5, 1.49), itak("Mobil", 3.2, -3.4), itak("Mobil", 3.0, -6.6, 50)
r.norr("Malningar_03", 2.6, 1.55), r.inner("Whiteboard", 1.45, 1.35), r.norr("klocka", 4.55, 2.05), r("Golvlek_02", 3.3, 1.75, 15, .004), r.element(1.83), r.inner("Affisch_Hander", 5.2, 1.3)
r.syd("Bokhylla", 2.75), r.norr("Hylla_Leksaker_03", 3.95), r.element(5.32), lampor(4.5, -6.7, -3.5)
# ---- Lingonet: lek och samling
r = Rum(1, -15.8, -15.798, -8.884)
r("Matta_Rund", 2.0, 2.2), r("Sittkuddar", 2.0, 2.2, 0, .017), r.syd("Bokhylla", 1.3), r.syd("Hylla_Leksaker_05", 2.75), r("Hylla_Leksaker_06", 1.0, 3.92, 180), r("Kalas", 3.45, 4.75, 20, .003), r("Gunghast", 3.5, 6.25, 8), itak("Vimplar", 3.3, -12.0, 90), r.norr("klocka", 4.0, 2.05), r.syd("Siffror", 2.0, 1.55), r.norr("Lekspis", 1.15), r.norr("Docksang", 2.10), r.norr("Malningar_04", 2.7, 1.55)
r.grupp("Bord", 1.6, 5.0, F4, .30, .60), r.inner("Lashorna", 5.75), r.inner("Fodelsedagar", 1.35, 1.40), r.element(1.63), r.element(5.12), r.syd("Utkladning", 4.45, 0, .24), r("Nalle", 2.05, 2.3, 30, .017), lampor(4.5, -13.8, -10.6)
# ---- köket (väster)
r = Rum(-1, -1.4, -1.364, 5.718)

s("kok", -4.2, -1.36), s("kyl", -4.12, -1.35), r("koksbord", 1.9, 4.6, 0), r("stol", 1.6, 3.9, 0), r("stol", 2.2, 3.9, 4), r("stol", 1.6, 5.3, 180), r("stol", 2.2, 5.3, 176)
r("Serveringsvagn", 3.6, 5.9, 0), r.norr("Matsedel", 2.4, 1.40), r.norr("klocka", 3.2, 2.0), r.inner("slackare", 1.15, 0, .13), r.element(1.85), r("papperskorg", 4.32, .45), r.inner("forband", 5.2, 1.3, .076), lampor(-4.5, .6, 3.8)
# ---- Lingonets matrum
r = Rum(-1, -8.7, -8.682, -1.568)
r.grupp("Bord_Mellanmal", 1.6, 1.95, (*F4, "Bla", "Rod"), .40, .60), r.grupp("Bord_Mellanmal", 1.6, 5.05, ("Gul", "Bla", "Rod", "Gron", "Gul", "Rod"), .40, .60)
r.syd("Teckningar_04", 2.5, 1.49), r.norr("Hyllplan", 2.0, 1.45), r.norr("klocka", 3.2, 2.05), r.inner("Matsedel", 1.4, 1.40), r.inner("Veckoschema", 5.65, 1.40), r.norr("vaxt1", 4.35, 0, .45), r.syd("Hylla_Leksaker_04", 1.2), itak("Vimplar", -3.2, -5.2, 90), r.element(1.85), r.element(5.35), lampor(-4.5, -6.7, -3.5)
# ---- vilrum
r = Rum(-1, -15.8, -15.798, -8.884)
for i, (n, u, w, y) in enumerate((("Madrass_01", 1.3, 1.25, 0), ("Madrass_02", 2.2, 1.2, 0), ("Madrass_03", 3.1, 1.25, 0), ("Madrass_02", 1.3, 5.6, 180), ("Madrass_03", 2.2, 5.55, 180), ("Madrass_01", 3.1, 5.6, 180))):
    r(n, u, w, y + (2, -3, 1, -2, 3, 0)[i])
r("Matta_Trasa", 1.7, 3.45, 0), r.inner("Madrasstapel", 5.75), r.inner("Bokhylla", 1.35), r.norr("Malningar_01", 2.6, 1.55), r.syd("Teckningar_06", 2.6, 1.49), itak("Mobil", -3.3, -13.6), itak("Mobil", -3.1, -10.9, 70), r("Nalle_02", 1.42, 1.0, 25, .13), r("Nalle_03", 2.95, 5.85, 170, .13), r.element(1.83), r.element(5.35), lampor(-4.5, -12.2)
# ---- korridoren
K = 1.485
for n, sida, z in (("Blabaret", 1, .95), ("Atelje", 1, -6.35), ("Lingonet", 1, -13.45), ("Kok", -1, .95), ("Lingonet", -1, -6.35), ("Vilrum", -1, -13.45)):
    s("Skylt_" + n, sida * K, z, 270 if sida > 0 else 90, 1.50)
s("Teckningar_06", K, -2.0, 270, 1.54), s("Malningar_01", K, -9.6, 270, 1.50), s("Teckningar_05", -K, -2.4, 90, 1.54), s("Malningar_02", -K, -9.4, 90, 1.50), s("Handdukar", K, 4.0, 270), s("slackare", 1.25, -15.4, 270)
s("Siffror", -K, 3.85, 90, 1.50)
lampor(0., 3.6, -1.6, -6.8, -12.0)
# ---- krukväxter i fönstren (vaxter.py): aldrig samma uppställning i två fönster. (fönstrets mitt, sida): [(växt, från mitten mot norr)]
PE1, PE2, AM1, AM2, SA1, SA2, SO1, SO2, KR = "Pelargon_01 Pelargon_02 Ampellilja_01 Ampellilja_02 Saintpaulia_01 Saintpaulia_02 Solros_01 Solros_02 Krasse_01".split()
for (z, sida), L in {(-14.175, 1): ((PE1, -.33), (SA1, .06), (AM2, .36)), (-10.675, 1): ((AM1, -.28), (SO2, .27)), (-6.875, 1): ((SO1, -.22), (KR, .28)), (-3.375, 1): ((SA2, -.36), (PE2, .20)),
                     (.425, 1): ((AM2, -.34), (PE1, .05), (SA2, .37)), (3.925, 1): ((KR, -.27), (SO1, .22)), (7.99, 1): ((PE2, -.30), (AM1, .24)), (11.485, 1): ((SA1, -.35), (PE1, .28)),
                     (-14.16, -1): ((AM1, .02),), (-10.66, -1): ((SA2, -.30), (AM2, .26)), (-6.86, -1): ((PE1, -.31), (PE2, .27)), (-3.36, -1): ((KR, -.05), (SA1, .36)),
                     (.44, -1): ((PE2, -.05), (SA2, .34)), (3.94, -1): ((SO2, -.28), (AM1, .24))}.items():
    for i, (n, d) in enumerate(L):
        s(n, sida * 7.11, z + d, (270 if sida > 0 else 90) + (9, -14, 6, -5)[(i * 2 + round(abs(z))) % 4], 1.0655)
INNE = [i for i in INNE if i]
# ------------------------------------------------------------------ gården: egna objekt i förskolans koordinater, y = mark
Z0, XH, XV, ZB = -15.5, 11.345, -13.655, -35.5
GARD = [("Staket_2m" if i % 2 else "Staket_2m_B", XV + 1 + 2 * i, Z0, 0) for i in range(2)] + [("Grind", -9.0, Z0, 0), ("Staket_1m", -7.845, Z0, 0)]
GARD += [("Staket_2m" if i % 2 else "Staket_2m_B", 7.345 + 1 + 2 * i, Z0, 0) for i in range(2)]
GARD += [("Staket_2m" if i % 2 else "Staket_2m_B", XH, Z0 - 1 - 2 * i, 90) for i in range(10)]
GARD += [("Staket_2m" if i % 2 else "Staket_2m_B", XH - 1 - 2 * i, ZB, 180) for i in range(12)] + [("Staket_1m", XV + .5, ZB, 180)]
GARD += [("Staket_2m" if i % 2 else "Staket_2m_B", XV, ZB + 1 + 2 * i, 270) for i in range(10)]
GARD += [("Barmark", 3.2 - 3.6 + d, -29.8, 40 * i) for i, d in enumerate((-.75, .75))] + [("Barmark", 2.7, -31.4, 90), ("Barmark", 0, -19.7, 200), ("Barmark", -9.0, -16.4, 10), ("Barmark", -9.0, -14.5, 130), ("Barmark", 6.1, -23.6, 60)]
TACKT = ((-1.8, 1.8, 13.8, 18.1), (3.8, 6.9, 13.8, 16.4), (-2.3, 2.3, -19.5, -16.2), (4.8, 7.4, -26.7, -24.1), (-13.4, -10.4, -35.4, -32.4))            # ramp, vagntak, altan, sandlåda, förråd: x0, x1, z0, z1
gras = lambda n, x, z: "Grasmatta_03" if any(x + 2.1 > a and x - 2.1 < b and z + 2.1 > c and z - 2.1 < d for a, b, c, d in TACKT) else n
# klippt gräsmatta i rutor som var för sig följer marken; sliten och gles under lekplatsen
GARD += [(gras("Grasmatta_02" if abs(x - 3.2) < 5 and abs(z + 28.6) < 5 else "Grasmatta_01", x, z), round(x, 2), round(z, 2), 90 * ((i * 3 + j) % 4)) for i in range(6) for j in range(5) for x, z in ((XV + 2.05 + 4.18 * i, Z0 - 2.05 - 3.98 * j),)]
GARD += [(gras("Grasmatta_01", -9.2 + 4.1 * i, 16.3), -9.2 + 4.1 * i, 16.3, 90 * (i % 4)) for i in range(6)]
GARD += [("LEKPLATS", 3.2, -28.6, 0), ("Forrad", -11.9, -33.9, 25), ("Picknickbord", -6.6, -22.2, 8), ("Picknickbord", -9.6, -25.0, 80), ("Sandleksaker", 7.9, -23.4, 30), ("Trehjuling_Rod", -4.2, -20.6, 40), ("Trehjuling_Gul", -5.6, -27.4, 200),
         ("Barncykel_Rod", 4.6, -18.6, 70), ("Picknickbord", -3.0, -33.6, 0),
         ("Vagntak", 5.35, 15.0, 0), ("Barnvagn_Bla", 4.75, 14.95, 4), ("Barnvagn_Gron", 5.75, 14.9, -5), ("Cykelstall", -5.2, 14.75, 0), ("Barncykel_Turkos", -4.86, 14.95, 180), ("BREVLADA", -3.3, 17.6, 0), ("VIMPEL", 9.4, 17.2, 0)]
