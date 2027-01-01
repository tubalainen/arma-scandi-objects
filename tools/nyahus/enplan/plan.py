"""Enplansvillan: alla mått. x längs huset, z djupet (framsidan mot +z), y höjden."""
BX, NZ, T = 7.8, 4.7, .30                                    # ytterväggens utsida, väggens tjocklek
IX, IZ, P2 = BX - T, NZ - T, .10                             # insida, innerväggens tjocklek
F0, T0 = .30, 2.90                                           # golv och tak
NOCK, LUT, TF, GAV = 5.16, .40, 5.28, .42                    # taknock (pannornas översida), lutning, takfotens avstånd från nocken, utsprång på gaveln
SOFF = 2.93                                                  # takfotens undersida
RX, RZ = 1.15, 3.30                                          # indragen entré: halva bredden, dörrväggens utsida
SPIS = (-2.17, -1.45, -3.40, -1.80)                          # öppna spisens murverk i vardagsrummet: x0, x1, z0, z1
ALT = (-7.45, -1.90, -8.05)                                  # altanen på baksidan: x0, x1, yttre kant
DB, DH, IB, IH = 1.40, 2.44, 1.02, 2.06


def tak(z): return NOCK - LUT * abs(z)


# öppningar i ytterväggen: vägg, mitt längs väggen, underkant, sort
MATT = {"f": (.90, 1.42), "w": (1.95, 1.42), "v": (1.95, 1.82), "g": (.70, .72), "d": (DB, DH), "p": (DB, DH)}
_u = {"f": .95, "w": .95, "v": .55, "g": 1.65, "d": 0, "p": 0}
UT = [(r, c, F0 + _u[s], s) for r, c, s in (("n", -5.60, "w"), ("n", -3.00, "w"), ("n", 0, "d"), ("n", 2.50, "g"), ("n", 5.60, "w"),
      ("s", -5.60, "p"), ("s", -3.42, "v"), ("s", -.15, "g"), ("s", 2.80, "w"), ("s", 6.05, "w"), ("o", 2.55, "f"), ("o", 0, "g"), ("v", 2.85, "f"), ("v", -3.10, "f"))]
FALT = {"n": ((-6.75, -1.85), (4.45, 6.75)), "s": ((-6.48, -2.25), (1.65, 7.20))}      # partier med stående panel i fasaden


FONSTER = {"f": "Win_Office_E_A/Win_Office_E_90x142_1_B.et", "w": "Win_Office_E_A/Win_Office_E_195x142_2_B.et", "v": "Win_Office_E_A/Win_Office_E_195x182_2_B.et", "g": "Win_village_E_A/Win_village_e_a_70x72_1_B.et"}
ALTDORR = "Doors/DoorSet_Office_E_Balcony_R_SPE.et"


def hal(r, y0=-9, y1=99):
    return [(c - MATT[s][0] / 2, c + MATT[s][0] / 2, y, y + MATT[s][1]) for q, c, y, s in UT if q == r and y0 <= y < y1 and s != "d"]


# innerväggarnas öppningar: väggens axel och läge, mitt, bredd, höjd, sort (d = dörr, o = öppen passage)
IN = [("x", -1.40, 2.38, IB, IH, "d"), ("x", -1.40, .22, 1.10, 2.10, "o"), ("z", 1.20, -5.90, 1.40, 2.10, "o"), ("z", -.60, -.10, IB, IH, "d"), ("z", .60, 2.30, IB, IH, "d"), ("z", .60, 4.75, IB, IH, "d"), ("z", -.60, 2.05, IB, IH, "d"), ("z", -.60, 5.25, IB, IH, "d")]
SLAG = [(0, 0), None, None, (0, 0), (0, 0), (0, 0), (0, 1), (0, 0)]                     # per innerdörr: vänd 180 grader, gångjärn på andra sidan (radhusets _H)


def innerdorrar():
    """(x, y, z, yaw, _H) för varje innerdörr. Karmen ligger snett i sin modell (-.014 till .100), därför .043 åt sidan."""
    for (ax, c, m, w, h, s), q in zip(IN, SLAG):
        if s != "d": continue
        v, g = q; k = -.043 * (-1 if v else 1); yield (c + k, F0, m, 90 + 180 * v, g) if ax == "x" else (m, F0, c + k, 180 * v, g)


# rum: x0, x1, z0, z1, golv, tak, vägg, golvmaterial
RUM = {
    "hall": (-1.35, 1.35, -.55, RZ - T, F0, T0, "envit", "golv_schack"), "korr": (1.35, IX, -.55, .55, F0, T0, "envit", "golv_furu"),
    "kok": (-IX, -1.45, 1.25, IZ, F0, T0, "enkok", "golv_schack"), "vard": (-IX, -1.45, -IZ, 1.15, F0, T0, "tapet_e", "golv_furu"),
    "tvatt": (-1.35, 1.00, -IZ, -.65, F0, T0, "kakel", "golv_schack"), "sov": (1.10, 4.50, -IZ, -.65, F0, T0, "mhgron", "golv_furu"), "kontor": (4.60, IX, -IZ, -.65, F0, T0, "tapet_d", "golv_furu"),
    "bad": (1.45, 3.50, .65, IZ, F0, T0, "kakel", "golv_schack"), "barn": (3.60, IX, .65, IZ, F0, T0, "tapet_c", "golv_furu"),
}

# ------------------------------------------------------------ möbleringen: namn, x, y, z, yaw i husets koordinater; framsidan mot +z vid yaw 0
_V = {"n": (IZ, 180), "s": (-IZ, 0), "o": (IX, 270), "v": (-IX, 90)}


def vid_fonster(r, c, y, ut=0.):
    """Läget vid ett fönster i vägg r: (x, y, z, yaw), ut = meter in i rummet."""
    d, yaw = _V[r]; d -= ut * (1 if d > 0 else -1); return (c, y, d, yaw) if r in "ns" else (d, y, c, yaw)


_G = {("n", -5.60): "Sta_Gardin_195_Rutig", ("n", -3.00): "Sta_Gardin_195_Rutig", ("v", 2.85): "Man_Gardin_Rutig", ("v", -3.10): "Man_Gardin_Blad", ("s", -3.42): "Sta_Gardin_195_Blad", ("s", 2.80): "Sta_Gardin_195_Ros", ("s", 6.05): "Sta_Gardin_195_Blad", ("n", 5.60): "Sta_Gardin_195_Ros", ("o", 2.55): "Man_Gardin_Ros"}
GARD = [(_G[r, c], *vid_fonster(r, c, y + (.40 if s == "v" else 0))) for r, c, y, s in UT if (r, c) in _G]
PF, PC, PD, PN = "Prefabs/Props/Furniture/", "Prefabs/Props/Civilian/", "Prefabs/Props/Decorations/", "Prefabs/Props/Nordic/"
RAD = "Prefabs/Structures/BuildingParts/Heating/RadiatorCastIron_01/RadiatorCastIron_01_95_v2.et"
VAXT = ("Pelargon_01", "Saintpaulia_01", "Pelargon_02", "Ampellilja_01", "Saintpaulia_02")
SILL = (.010, .012)                                          # krukornas höjd över öppningens underkant och läge in från väggen
BLOM = [("n", -6.05), ("n", -5.20), ("n", -3.35), ("n", -2.60), ("v", 2.95), ("v", -3.0), ("s", -3.95), ("s", -3.10), ("s", 2.35), ("s", 3.15), ("s", 6.60), ("n", 5.10), ("o", 2.35)]
_Y = lambda r, x: next(y for q, c, y, s in UT if q == r and abs(c - x) < 1 and s in "fwv")
GA = F0 - .035                                               # altanens golv
INNE = [
    # hallen och korridoren
    ("Sta_Hatthylla_A", 1.35, F0, 2.25, 270), ("Sta_Byra_B", 1.35, F0, 1.16, 270), ("Sta_Trasmatta_Bla", -.15, F0 + .004, 1.45, 90), ("Man_Plafond", 0, T0, 1.25, 0), ("Man_Plafond", 3.4, T0, 0, 0), ("Man_Plafond", 6.2, T0, 0, 0),
    # köket
    ("Sta_Kok_C", -3.74, F0, 1.25, 0), ("Sta_Spis_C", -2.225, F0, 1.25, 0), ("Sta_Kylskap_C", -1.80, F0, IZ, 180), ("Sta_Koksbord_C", -5.75, F0, 3.12, 2), ("Sta_Pinnstol", -6.08, F0, 3.72, 184), ("Sta_Pinnstol_Rod", -5.42, F0, 3.78, 172), ("Sta_Pinnstol", -6.06, F0, 2.50, 4), ("Sta_Pinnstol", -5.40, F0, 2.44, -6),
    ("Sta_Lampa_Skarm", -5.75, T0, 3.12, 0), ("Bst_Klocka", -1.45, 2.58, 3.30, 270), ("Verk_Kalender", -1.45, 1.80, 3.34, 270), ("Man_Plafond", -3.3, T0, 2.75, 0),
    # vardagsrummet
    ("Bst_Tvbank", -IX, F0, -.72, 90), ("Sta_Soffa_Gron", -3.55, F0, -.72, 270), ("Sta_Soffbord_B", -5.20, F0 + .03, -.74, 90), ("Sta_Golvlampa", -3.90, F0, .52, 0), ("Sta_Bokhylla_A", -4.00, F0, 1.15, 180), ("Sta_Bokhylla_B", -2.32, F0, 1.15, 180), ("Sta_Byra_C", -7.06, F0, 1.15, 180),
    ("Sta_Koksbord_A", -3.72, F0, -3.02, 0), ("Sta_Pinnstol", -4.05, F0, -2.42, 184), ("Sta_Pinnstol", -3.40, F0, -2.36, 175), ("Sta_Pinnstol", -4.06, F0, -3.66, 3), ("Sta_Pinnstol", -3.38, F0, -3.70, -5), ("Sta_Lampa_Skarm", -3.72, T0, -3.02, 0), ("Man_Plafond", -5.3, T0, -.9, 0),
    # tvättstugan
    ("Man_Handdukar", -1.35, F0 + 1.50, -1.75, 90), ("Man_Plafond", -.15, T0, -2.5, 0),
    # sovrummet
    ("Sta_Sang_A", 4.50, F0, -1.98, 270), ("Sta_Sang_A", 4.50, F0, -3.02, 270), ("Man_Plafond", 2.6, T0, -2.5, 0), ("Fsk_Matta_Trasa", 1.98, F0 + .004, -2.5, 90),
    # arbetsrummet
    ("Sta_Soffa_Rod", 4.60, F0, -2.45, 90), ("Sta_Bokhylla_B", IX, F0, -2.25, 270), ("Man_Plafond", 6.0, T0, -2.4, 0), ("Sta_Golvlampa", 4.86, F0, -3.80, 0),
    # badrummet
    ("Man_Plafond", 2.5, T0, 2.4, 0), ("Man_Handdukar", 1.45, F0 + 1.50, 1.45, 90),
    # barnrummet
    ("Sta_Sang_B", 4.13, F0, IZ, 180), ("Sta_Pinnstol_Rod", 6.52, F0, 2.45, 92), ("Fsk_Hylla_Leksaker_03", 6.55, F0, .65, 0), ("Fsk_Matta_Bilar", 5.55, F0 + .002, 2.35, 2), ("Fsk_Golvlek_01", 5.35, F0 + .014, 2.10, 25), ("Fsk_Nalle", 4.05, F0 + .50, 3.80, 200), ("Fsk_Teckningar_01", 3.60, F0 + 1.55, 2.55, 90), ("Man_Plafond", 5.5, T0, 2.5, 0), ("Sta_Skrivbordssaker", 7.17, F0 + .91, 2.55, 270),
    # altanen
    ("Tradbord", -5.90, GA, -6.95, 0), ("Tradstol", -6.35, GA, -6.14, 183), ("Tradstol", -5.52, GA, -6.10, 172), ("Tradstol", -6.32, GA, -7.64, 4), ("Tradstol", -5.45, GA, -7.66, -7), ("Klotgrill", -2.55, GA, -7.35, 200), ("Fsk_Pelargon_01", -5.72, GA + .735, -6.90, 40), ("Fsk_Pelargon_02", -7.14, GA, -5.20, 0), ("Fsk_Ampellilja_01", -2.24, GA, -5.10, 90),
    *GARD,
    *[("Fsk_" + VAXT[i % 5], *vid_fonster(r, c, _Y(r, c) + SILL[0], SILL[1])[:3], i * 37 % 360) for i, (r, c) in enumerate(BLOM)],
]
PYNT = [
    (PD + "Rekvisita/SO_Matta_RodGra.et", -5.30, F0 + .002, -.72, 90), (PF + "Armchair_01.et", -5.25, F0, -2.15, 6), (PF + "Armchair_01.et", -6.55, F0, -2.35, 40),
    (PF + "WashingMachine_01.et", .945, F0, -3.64, 270), (PC + "Freezer_01.et", -.98, F0, -3.00, 90), (PF + "Sink_01.et", 1.00, F0, -2.35, 270), (PF + "Faucet_01/Faucet_01.et", 1.00, F0 + 1.10, -2.35, 270), (PC + "BasketWicker_01.et", .60, F0, -3.19, 15), (PC + "Bucket_01.et", -1.05, F0, -4.10, 0),
    (PF + "Nightstand_02.et", 4.22, F0, -1.12, 270), (PF + "Nightstand_02.et", 4.22, F0, -3.90, 270), (PC + "AlarmClock_01/AlarmClock_01_blue_V1.et", 4.22, F0 + .75, -1.05, 290), (PF + "Wardrobe_01.et", 1.12, F0, -3.00, 90),
    (PF + "Desk_01_short.et", 7.00, F0, -IZ + .01, 0), (PF + "ChairOffice_01.et", 6.10, F0, -3.28, 176), (PC + "Computer_E_01/Computer_E_01_on.et", 6.50, F0 + .91, -4.00, 0),
    (PF + "Toilet_01.et", 1.49, F0, 2.35, 90), (PF + "Sink_01.et", 3.50, F0, 1.75, 270), (PF + "Faucet_01/Faucet_01.et", 3.50, F0 + 1.10, 1.75, 270), (PF + "MirrorBathroom_01.et", 3.50, F0 + 1.28, 1.75, 270), (PF + "Bathtub_02.et", 2.475, F0, 3.94, 90), (PF + "Faucet_01/Faucet_01.et", 3.50, F0 + .95, 3.94, 270),
    (PF + "Desk_01_short.et", IX - .01, F0, 3.40, 270), (PC + "WateringCan_01.et", -2.90, GA, -5.02, 160),
    *[(RAD, *vid_fonster(r, c, F0 + .45)) for r, c in (("n", -5.60), ("n", -3.00), ("n", 5.60), ("s", 2.80), ("v", -3.10))],
    (PD + "Tavlor/SO_Tavla_Big_Tuvstarr.et", -1.498, 1.95, -1.08, 270), (PD + "Tavlor/SO_Tavla_Small_AffischLoppis.et", -1.35, 1.95, 1.345, 90), (PD + "Tavlor/SO_Tavla_Small_RottHus.et", 3.40, 1.95, -.55, 0), (PD + "Tavlor/SO_Tavla_Small_Dalahast.et", 6.15, 1.95, .55, 180), (PD + "Tavlor/SO_Tavla_Small_Midsommardans.et", 3.55, 1.95, .55, 180),
    (PD + "Tavlor/SO_Tavla_Big_AlgarVinter.et", 4.50, 2.05, -2.50, 270), (PD + "Tavlor/SO_Tavla_Big_Molnet.et", 4.648, 2.00, -2.45, 90),
]
LJUS = [(0, 2.5, 1.25, 26, .4, .4), (3.4, 2.5, 0, 16, .3, .3), (6.2, 2.5, 0, 14, .3, .3), (-5.75, 1.95, 3.12, 28, .4, .4), (-3.3, 2.5, 2.75, 26, .4, .4), (-3.72, 1.95, -3.02, 26, .4, .4), (-5.3, 2.5, -.9, 36, .5, .5), (-.15, 2.5, -2.5, 22, .3, .3), (2.6, 2.5, -2.5, 26, .4, .4), (6.0, 2.5, -2.4, 26, .4, .4), (2.5, 2.5, 2.4, 24, .3, .3), (5.5, 2.5, 2.5, 28, .4, .4)]
SOL = (50, 0, 150)
KAM = {"i_hall": ((-1.05, 2.0, 2.75), (.5, 1.35, -.3), 17), "i_korr": ((-1.0, 2.0, -.35), (5.5, 1.3, .15), 20), "i_kok": ((-7.1, 2.1, 4.1), (-3.0, 1.1, 1.7), 17), "i_kok2": ((-1.75, 2.1, 1.95), (-6.0, 1.1, 3.6), 17), "i_vard": ((-7.1, 2.1, .7), (-2.8, 1.1, -2.9), 17), "i_vard2": ((-1.8, 2.1, .8), (-6.2, 1.1, -2.2), 17), "i_vard3": ((-5.0, 2.0, -4.0), (-3.0, 1.1, .5), 17),
       "i_tvatt": ((.55, 2.1, -.95), (-.3, 1.0, -4.0), 16), "i_sov": ((1.4, 2.1, -4.1), (4.0, 1.0, -1.7), 16), "i_sov2": ((4.0, 2.1, -.95), (1.9, 1.1, -3.9), 16), "i_kontor": ((7.2, 2.1, -.95), (5.3, 1.0, -3.9), 16), "i_bad": ((1.75, 2.1, .95), (2.8, .9, 4.0), 16), "i_barn": ((7.2, 2.1, .95), (4.3, 1.0, 3.6), 16), "i_barn2": ((3.9, 2.1, 4.1), (6.9, 1.0, 1.3), 16)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, 1.45) for k, (a, b, l) in KAM.items()}
