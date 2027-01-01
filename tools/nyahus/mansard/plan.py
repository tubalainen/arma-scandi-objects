"""Huset med brutet tak: alla mått. x längs huset, z djupet (framsidan mot +z), y höjden."""
BX, NZ, T = 5.4, 4.2, .25                                   # ytterväggens utsida, väggens tjocklek
IX, IZ, P2 = BX - T, NZ - T, .10                            # insida, innerväggens tjocklek
F0, T0, F1, T1, KZ = .45, 3.10, 3.35, 5.76, 3.05            # golv och tak, stödbenets läge uppe
TAK = ((0, 7.53), (3.25, 5.80), (4.13, 3.62), (4.66, 3.24))  # takets profil: nock, brott, svank, takfot
HX, SOFF, GAV = 1.25, 3.20, .34                             # hallens halva bredd, takfotens undersida, utsprång på gaveln
KUPA, KE, KP, KN = 1.5, .30, .78, 6.92                      # kupornas halva bredd, utsprång, frontespisens lutning och nock
BAK = (5.95, .14)                                           # bakre kupan: höjd vid väggen, lutning
TR = dict(x0=-1.25, x1=-.30, z0=2.25, z1=-1.35, n=16, hal=1.80)     # trappan: fot, slut, antal steg, hålets framkant
MUR = (1.35, 2.07, .10, .82)                                # murstocken i rummen
FB, FH, DB, DH, IB, IH, GB, GH = .90, 1.42, 1.40, 2.44, 1.02, 2.06, .70, .72


def tak(z):
    """Takets utsida på avståndet z från nocken."""
    z = abs(z)
    for (a, ya), (b, yb) in zip(TAK, TAK[1:]):
        if z <= b or b == TAK[-1][0]: return ya + (yb - ya) * (z - a) / (b - a)


# öppningar i ytterväggen: vägg, mitt längs väggen, underkant, sort
F_ = lambda r, c, y, s="f": (r, c, y, s)
UT = [F_("n", x, F0 + .85) for x in (-3.98, -2.52, 2.52, 3.98)] + [F_("n", 0, F0, "d")] + [F_("n", x, F1 + .85) for x in (-.55, .55)] + \
     [F_("s", 4.25, F0 + .85), F_("s", 2.36, F0, "b"), F_("s", -.55, F0 + 1.35, "g"), F_("s", -3.25, F0 + .85)] + [F_("s", x, F1 + .85) for x in (-.55, .55)] + \
     [F_("o", -2.1, F0 + .85), F_("o", 2.3, F0 + .85), F_("o", -1.55, F1 + .85), F_("o", 1.55, F1 + .85), F_("v", -2.0, F0 + .85), F_("v", 2.0, F0 + .85), F_("v", -1.55, F1 + .85), F_("v", 1.6, F1 + .85)]
MATT = {"f": (FB, FH), "d": (DB, DH), "b": (DB, DH), "g": (GB, GH)}


def hal(r, y0=-9, y1=99):
    """Hålen i en vägg: (a, b, underkant, överkant) med underkant mellan y0 och y1."""
    return [(c - MATT[s][0] / 2, c + MATT[s][0] / 2, y, y + MATT[s][1]) for q, c, y, s in UT if q == r and y0 <= y < y1]


# innerdörrar: väggens axel och läge, mitt, golv, rum på ömse sidor
IN = [("x", -1.30, 3.18, F0), ("x", 1.30, 2.05, F0), ("x", 1.30, -.68, F0), ("z", -1.40, .55, F0), ("x", -1.30, -2.15, F1), ("x", -1.30, 2.42, F1), ("x", 1.30, -1.55, F1)]
SLAG = [(1, 0), (0, 0), (0, 0), (1, 0), (1, 0), (1, 1), (0, 0)]                                       # per innerdörr: vänd 180 grader, gångjärn på andra sidan (radhusets _H)


def innerdorrar():
    """(x, y, z, yaw, _H) för varje innerdörr. Karmen ligger snett i sin modell (-.014 till .100), därför .043 åt sidan."""
    for (ax, c, m, y), (v, h) in zip(IN, SLAG): k = -.043 * (-1 if v else 1); yield (c + k, y, m, 90 + 180 * v, h) if ax == "x" else (m, y, c + k, 180 * v, h)


# rum: x0, x1, z0, z1, golv, tak, vägg, golvmaterial, taklist
RUM = {
    "hall": (-HX, HX, TR["z1"], IZ, F0, T0, "tapet_b", "golv_furu"), "bad": (-HX, HX, -IZ, TR["z1"] - P2, F0, T0, "kakel", "golv_schack"),
    "vard": (-IX, -HX - P2, -IZ, IZ, F0, T0, "tapet_e", "golv_furu"), "kok": (HX + P2, IX, -IZ, .41, F0, T0, "mhgul", "golv_schack"), "fin": (HX + P2, IX, .51, IZ, F0, T0, "tapet_a", "golv_furu"),
    "uhall": (-HX, HX, -IZ, IZ, F1, T1, "tapet_b", "golv_furu"), "barn": (-IX, -HX - P2, -KZ, .11, F1, T1, "tapet_c", "golv_furu"), "sov": (-IX, -HX - P2, .21, KZ, F1, T1, "mhgron", "golv_furu"), "stor": (HX + P2, IX, -KZ, KZ, F1, T1, "tapet_d", "golv_furu"),
}

# ------------------------------------------------------------ möbleringen: namn, x, y, z, yaw i husets koordinater; framsidan mot +z vid yaw 0
_V = {"n": (IZ, 180), "s": (-IZ, 0), "o": (IX, 270), "v": (-IX, 90)}


def vid_fonster(r, c, y, dy=0., ut=0.):
    """Läget vid ett fönster i vägg r: (x, y, z, yaw), ut = meter in i rummet."""
    d, yaw = _V[r]; d -= ut * (1 if d > 0 else -1); return (c, y + dy, d, yaw) if r in "ns" else (d, y + dy, c, yaw)


_G = {("n", -1, 0): "Blad", ("n", 1, 0): "Ros", ("s", 1, 0): "Rutig", ("s", -1, 0): "Blad", ("o", -1, 0): "Rutig", ("o", 1, 0): "Ros", ("v", -1, 0): "Blad", ("v", 1, 0): "Blad", ("o", -1, 1): "Rand", ("o", 1, 1): "Rand", ("v", -1, 1): "Rand", ("v", 1, 1): "Ros"}
GARD = [("Gardin_" + _G[r, 1 if c > 0 else -1, int(y > 3)], *vid_fonster(r, c, y)) for r, c, y, s in UT if s == "f" and (r in "ov" or y < 3)]
PF, PC, PD, PN = "Prefabs/Props/Furniture/", "Prefabs/Props/Civilian/", "Prefabs/Props/Decorations/", "Prefabs/Props/Nordic/"
RAD = "Prefabs/Structures/BuildingParts/Heating/RadiatorCastIron_01/RadiatorCastIron_01_95_v2.et"
VAXT = ("Pelargon_01", "Saintpaulia_01", "Pelargon_02", "Ampellilja_01", "Saintpaulia_02")
SILL = (.010, .010)                                          # krukornas höjd över öppningens underkant och läge in från väggen
BLOM = [(r, c + d, y) for r, c, y, d in (("n", -3.98, F0, -.2), ("n", -3.98, F0, .18), ("n", -2.52, F0, .0), ("n", 2.52, F0, .1), ("n", 3.98, F0, -.15), ("s", 4.25, F0, -.2), ("s", 4.25, F0, .2), ("o", -2.1, F0, .15), ("v", -2.0, F0, .02), ("s", -3.25, F0, -.12), ("n", -.55, F1, .12), ("n", .55, F1, -.1), ("s", .55, F1, 0), ("v", 1.6, F1, .1))]
INNE = [
    # hallen
    ("Sta_Hatthylla_A", HX, F0, 3.27, 270), ("Sta_Byra_B", HX, F0, .62, 270), ("Sta_Trasmatta_Bla", .40, F0 + .004, 2.25, 90), ("Plafond", .35, T0, 2.3, 0), ("Plafond", .55, T0, -.2, 0), ("Plafond", .1, T0, -2.7, 0),
    # vardagsrummet
    ("Bst_Tvbank", -IX, F0, .35, 90), ("Sta_Soffa_Gron", -1.35, F0, .60, 270), ("Sta_Soffbord_B", -3.05, F0 + .03, .55, 90), ("Sta_Golvlampa", -1.66, F0, 1.98, 0), ("Sta_Byra_C", -IX, F0, -.87, 90), ("Sta_Bokhylla_A", -1.35, F0, -2.2, 270),
    ("Sta_Koksbord_A", -3.25, F0, -2.30, 2), ("Sta_Pinnstol", -3.58, F0, -1.66, 184), ("Sta_Pinnstol", -2.90, F0, -1.60, 176), ("Sta_Pinnstol", -3.56, F0, -2.96, 3), ("Sta_Pinnstol", -2.88, F0, -3.02, -5), ("Sta_Lampa_Skarm", -3.25, T0, -2.30, 0),
    # köket
    ("Sta_Kok_B", 3.93, F0, .41, 180), ("Sta_Spis_B", 2.415, F0, .41, 180), ("Sta_Kylskap_B", 1.35, F0, -1.62, 90), ("Sta_Koksbord_B", 4.30, F0, -2.30, 90), ("Sta_Pinnstol_Rod", 3.66, F0, -2.00, 92), ("Sta_Pinnstol", 3.62, F0, -2.62, 86), ("Sta_Pinnstol", 4.32, F0, -1.40, 183), ("Sta_Lampa_Skarm", 4.30, T0, -2.30, 0),
    ("Bst_Klocka", 1.35, 2.82, -.68, 90), ("Verk_Kalender", 1.35, 1.85, -2.24, 90), ("Plafond", 2.9, T0, -1.3, 0),
    # finrummet: kakelugn, skrivbord, soffa
    ("Sta_Kakelugn_A", 2.56, F0, .51, 0), ("Sta_Bokhylla_B", 4.16, F0 + .55, .51, 0), ("Sta_Soffa_Rod", IX, F0, 2.55, 270), ("Sta_Soffbord_A", 3.78, F0 + .02, 2.62, 90), ("Sta_Trasmatta_Rod", 3.75, F0 + .004, 2.62, 91), ("Sta_Golvlampa", 4.90, F0, 3.745, 0), ("Plafond", 3.2, T0, 2.2, 0),
    # badrummet
    ("Fsk_Handdukar", -HX, F0 + .78, -2.35, 90),
    # övre hallen
    ("Fsk_Matta_Trasa", .45, F1 + .004, .9, 90), ("Sta_Byra_A", HX, F1, .25, 270), ("Sta_Bokhylla_C", HX - .045, F1, 2.55, 270), ("Bst_Bank", .22, F1, -3.72, 0), ("Plafond", .45, T1, 1.2, 0), ("Plafond", .2, T1, -2.5, 0),
    # barnrummet
    ("Sta_Sang_B", -IX, F1, -.43, 90), ("Sta_Pinnstol_Rod", -4.15, F1, -2.05, 188), ("Fsk_Hylla_Leksaker_03", -1.35, F1, -.75, 270), ("Fsk_Matta_Bilar", -3.0, F1 + .002, -1.28, 2), ("Fsk_Golvlek_01", -2.65, F1 + .014, -1.35, 25), ("Fsk_Nalle", -4.72, F1 + .50, -.40, 70), ("Fsk_Teckningar_01", -3.85, F1 + 1.62, -KZ, 0), ("Fsk_Vimplar", -3.26, T1 - .05, .095, 180), ("Plafond", -3.2, T1, -1.5, 0),
    # sovrummet
    ("Sta_Sang_A", -4.42, F1, KZ, 180), ("Sta_Sang_A", -3.38, F1, KZ, 180), ("Plafond", -2.6, T1, 1.5, 0),
    # ungdomsrummet
    ("Sta_Sang_C", 4.60, F1, KZ, 180), ("Sta_Bokhylla_B", 3.95, F1, -KZ, 0), ("Fsk_Matta_Rund", 3.0, F1 + .002, .65, 0), ("Sta_Golvlampa", 1.68, F1, 2.72, 0), ("Plafond", 3.3, T1, 0, 0),
    ("Sta_Skrivbordssaker", -4.20, F1 + .91, -2.72, 4),
    *GARD,
    *[("Fsk_" + VAXT[i % 5], *vid_fonster(r, c, y + .85, SILL[0], SILL[1])[:3], i * 37 % 360) for i, (r, c, y) in enumerate(BLOM)],
]
PYNT = [
    (PN + "Moraklocka/SO_Moraklocka_Gra.et", -4.56, F0, -IZ, 0), (PD + "Rekvisita/SO_Matta_RodGra.et", -3.05, F0 + .002, .55, 90), (PF + "Armchair_01.et", -3.25, F0 + .0, 2.55, 188), (PF + "Armchair_01.et", 2.42, F0, 3.05, 118),
    (PF + "Toilet_01.et", 0, F0, -3.91, 0), (PF + "Sink_01.et", HX, F0, -2.55, 270), (PF + "MirrorBathroom_01.et", HX, F0 + 1.28, -2.55, 270), (PF + "Bathtub_02.et", -.80, F0, -2.95, 0), (PF + "Faucet_01/Faucet_01.et", -.80, F0 + .95, -IZ, 0), (PF + "Faucet_01/Faucet_01.et", HX, F0 + 1.10, -2.55, 270), (PF + "WashingMachine_01.et", HX, F0, -3.87, 0),
    (PF + "Desk_01_short.et", 5.02, F0, .53, 0), (PF + "ChairOffice_01.et", 3.92, F0, 1.56, 172), (PC + "Computer_E_01/Computer_E_01_on.et", 4.45, F0 + .91, .965, 0),
    (PF + "Armchair_01.et", .15, F1, 3.28, 176), (PF + "Nightstand_02.et", -.78, F1, 3.70, 180), (PC + "BasketWicker_01.et", -.90, F1, -3.56, 15),
    (PF + "Desk_01_short.et", -3.38, F1, -KZ + .01, 0), (PF + "Nightstand_02.et", -2.52, F1, 2.82, 180), (PC + "AlarmClock_01/AlarmClock_01_blue_V1.et", -2.64, F1 + .75, 2.80, 200), (PF + "Wardrobe_01.et", -1.40, F1, .22, 0),
    (PF + "Wardrobe_02.et", 2.96, F1, -KZ + .01, 0), (PF + "Desk_01_short.et", IX - .01, F1, -.70, 270), (PF + "ChairOffice_01.et", 4.05, F1, -1.52, 82), (PC + "Computer_E_01/Computer_E_01_on.et", 4.72, F1 + .91, -1.0, 270), (PF + "Armchair_01.et", 2.55, F1, 2.35, 205),
    *[(RAD, *vid_fonster(r, c, F0 if y < 3 else F1, .45)) for r, c, y, s in UT if s == "f" and (r, c) in (("n", -3.98), ("n", -2.52), ("n", 2.52), ("n", 3.98), ("s", 4.25), ("s", -3.25), ("o", -2.1), ("v", -2.0), ("v", 2.0), ("v", -1.55))],
    (PD + "Tavlor/SO_Tavla_Big_Stadshuset.et", 1.35, 2.0, 3.25, 90), (PD + "Tavlor/SO_Tavla_Big_Tuvstarr.et", -1.398, 2.05, .60, 270), (PD + "Tavlor/SO_Tavla_Small_RottHus.et", -IX, 2.35, .35, 90), (PD + "Tavlor/SO_Tavla_Small_BonadEgenHard.et", 1.35, 1.95, -3.02, 90), (PD + "Tavlor/SO_Tavla_Small_Midsommardans.et", -IX, 2.05, 3.25, 90),
    (PD + "Tavlor/SO_Tavla_Big_AlgarVinter.et", -3.86, F1 + 1.62, KZ, 180), (PD + "Tavlor/SO_Tavla_Small_Dalahast.et", -HX, F1 + 1.55, 3.45, 90), (PD + "Tavlor/SO_Tavla_Big_Molnet.et", 2.62, F1 + 1.60, KZ - .048, 180), (PD + "Rekvisita/SO_Foto_Sommarstugan.et", -2.38, F1 + .75, 2.84, 160),
]
LJUS = [(-3.25, 2.1, -2.3, 30, .4, .4), (-3.0, 2.9, .8, 34, .5, .5), (4.3, 2.1, -2.3, 26, .4, .4), (2.9, 2.9, -1.3, 26, .4, .4), (3.2, 2.9, 2.2, 32, .4, .4), (.35, 2.9, 2.3, 22, .3, .3), (.55, 2.9, -.2, 14, .3, .3), (.1, 2.9, -2.7, 24, .3, .3),
        (.45, 5.55, 1.2, 24, .3, .3), (.2, 5.55, -2.5, 20, .3, .3), (-3.2, 5.55, -1.5, 26, .4, .4), (-2.6, 5.55, 1.5, 24, .4, .4), (3.3, 5.55, 0, 34, .4, .4)]
SOL = (50, 0, 150)
KAM = {"i_hall": ((.55, 2.0, 3.6), (.2, 1.5, -1.3), 17), "i_hall2": ((.95, 2.05, -1.15), (-.1, 1.5, 3.9), 17), "i_vard": ((-1.65, 2.1, 3.6), (-4.2, 1.1, -1.2), 17), "i_vard2": ((-4.85, 2.1, -3.6), (-2.2, 1.1, 1.6), 17), "i_kok": ((1.65, 2.1, -3.6), (4.2, 1.2, .2), 17), "i_kok2": ((2.2, 2.1, -.4), (4.3, 1.1, -3.6), 17),
       "i_fin": ((1.65, 2.1, 3.7), (4.2, 1.1, .8), 17), "i_fin2": ((4.9, 2.1, .9), (2.2, 1.2, 3.5), 17), "i_bad": ((.95, 2.1, -1.65), (-.1, .9, -3.7), 16),
       "i_uhall": ((.6, 5.0, 3.75), (.3, 4.1, -3.2), 17), "i_uhall2": ((.7, 5.0, -3.6), (.1, 4.1, 3.2), 17), "i_barn": ((-1.6, 5.0, -2.8), (-4.4, 3.9, -.5), 16), "i_barn2": ((-4.9, 5.0, -.2), (-2.4, 3.9, -2.6), 16), "i_sov": ((-1.6, 5.0, 2.8), (-4.2, 3.9, 1.0), 16), "i_stor": ((1.65, 5.0, -2.1), (4.3, 4.0, 1.9), 16), "i_stor2": ((4.9, 5.0, 2.8), (2.6, 4.0, -2.4), 16)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, 1.45) for k, (a, b, l) in KAM.items()}
