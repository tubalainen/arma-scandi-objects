"""Stadskärnehusens möblering. Husets koordinater (Enfusion): namn, x, y, z, yaw; framsidan mot +z vid yaw 0. b = bostadshuset, k = konditorihuset."""
BORT = {
    "b": ("BeerBottle*", "BreadSlicer*", "BenchKitchen*", "Table_01", "Table_02*", "Chair_02*", "Kitchen_*", "Stove_*", "Faucet_01_kitchen", "Fridge*", "Curtain*", "BedDouble*", "Nightstand*", "LampInterior*", "Cupboard_*", "CupboardOld*", "Wardrobe_02*", "PlantRoom*", "PhoneTable*", "ShelfDecorative*", "ShoeCabinetOld*", "Shelf_*", "ShelfOld*",
          "CoatRack*", "PaintingBig*", "PaintingSmall*", "PaintingOval*", "Armchair*", "Sofa*", "TVSet*", "ClockFloor*", "Bookshelf*", "Piano*", "StoolPiano*", "Bed_*", "Desk_*", "PantryOld*", "AshtrayStreet*", "BinInterior*", "TableSmall*", "Heater*", "Tire_*", "LogChopping*", "SocketElectrical*", "FlowerpotPelargonia*", "Suitcase*", "VacuumCleaner*", "ClockWall*", "Broom*", "SackTruck*"),
    "k": ("ShelfShop*", "ShelfUniversal*", "Crate_*", "NewspaperStand*", "PosterSingle*", "CashierShop*", "CounterShop*", "CoolingBoxShop*", "ScaleShop*", "ShoppingBasket*", "MessageBoardSmall*", "Curtain*", "Table_01*", "Chair_02*", "Kitchen_*", "Stove_*", "Fridge*", "Cupboard_*", "PlantRoom*", "PhoneTable*", "Bed_*", "Bookshelf*", "Dresser*", "TVSet*",
          "LightTable*", "PaintingBig*", "Armchair_*", "CoatRack_02*", "FlowerpotPelargonia*", "Piano*", "ChairOffice*", "SocketElectrical*"),
}
F_ = ".tmp/forskola/fbx/SO_Fsk_"
fsk = lambda n, *p: (F_ + n + ".blend", *p)


def kok(y, h, x=.32): return [(f"Kok_{h}", x, y, 3.10, 0), (f"Spis_{h}", x + 1.52, y, 3.10, 0)]


def matplats(y, h, st=("Pinnstol", "Pinnstol", "Pinnstol")): return [(f"Koksbord_{h}", .27, y, 6.08, 3), (st[0], .24, y, 5.42, 4), (st[1], -.62, y, 6.10, 96), (st[2], 1.18, y, 6.02, 262), ("Lampa_Skarm", .27, y + 3.0 if y > 4 else 3.9, 6.08, 0)]


def tv_rum(y, s="Soffa_Rod", m="Trasmatta_Rod"): return [(m, 4.35, y + .005, -.45, 91), ("Bst_Tvbank", 2.78, y, -1.75, 90), (s, 5.73, y, -.45, 270), ("Soffbord_B", 4.36, y, -.45, 90)]


INNE = {
    "b": [("Rummen_B", 0, 0, 0, 0), ("Trasmatta_Bla", 4.3, .205, 5.5, 90), ("Trasmatta_Rod", .25, .205, 1.3, 2), ("Trasmatta_Bla", -1.0, 4.305, 1.4, 3),
        # bottenvåningen: pensionären
        *kok(.2, "A"), *matplats(.2, "A"), ("Kylskap_A", -1.52, .2, 5.0, 90), ("Soffa_Gron", 5.73, .2, 5.55, 270), ("Soffbord_A", 4.36, .2, 5.55, 90), ("Kakelugn_A", 5.74, .2, 2.55, 270), ("Byra_A", 5.74, .2, 1.15, 270), ("Sang_A", 5.72, .2, -.55, 270), ("Golvlampa", 5.45, .2, -1.45, 0), ("Bokhylla_A", 2.32, .2, -1.45, 90),
        ("Hatthylla_A", .55, .2, -.17, 0), ("Lampa_Klot", .25, 3.9, 1.3, 0), ("Lampa_Skarm", 4.3, 3.9, 4.6, 0), ("Gardin_170_Ros", .27, 1.23, 7.235, 180), ("Gardin_170_Ros", 3.89, 1.23, 7.235, 180),
        # övervåningen: barnfamiljen
        *kok(4.3, "B"), *matplats(4.3, "B", ("Pinnstol_Rod", "Pinnstol", "Pinnstol_Rod")), ("Kylskap_B", -1.68, 4.3, 6.72, 90), *tv_rum(4.3), ("Bokhylla_B", 5.74, 4.3, 2.35, 270), ("Kakelugn_B", 5.74, 4.3, 4.35, 270), ("Golvlampa", 5.42, 4.3, .92, 0), ("Hatthylla_B", -1.6, 4.3, -.17, 0), ("Byra_B", .9, 4.3, 2.90, 180), ("Sang_B", -5.18, 4.3, 7.19, 180),
        ("Lampa_Klot", -1.2, 7.3, 1.4, 0), ("Lampa_Skarm", 4.36, 7.3, -.45, 0), ("Gardin_170_Rutig", .27, 5.33, 7.235, 180), ("Gardin_170_Rutig", 3.89, 5.33, 7.235, 180), ("Gardin_170_Rand", -3.92, 5.33, 7.235, 180),
    ],
    "k": [("Rummen_K", 0, 0, 0, 0), ("Trasmatta_Rod", -1.2, 4.305, 1.4, 2), ("Hatthylla_Kafe", -.42, .2, -.24, 0), ("Kakelugn_C", 5.72, .2, .95, 270),
        # konditoriet
        ("Disk", 2.10, .2, -.85, 0), ("Brodhylla", 1.78, .2, -2.99, 0), ("Meny", 1.78, 2.86, -3.012, 0), ("Bst_Kok", 5.74, .2, -1.55, 270), ("Pratare", -.9, 0.02, 8.75, 14),
        *[(f"Kafebord_0{1 + i % 2}", x, .2, z, v) for i, (x, z, v) in enumerate(((-.62, 6.35, 20), (1.55, 6.30, 75), (3.55, 6.32, 10), (5.05, 4.75, 100), (4.95, 2.85, 40), (-.72, 4.05, 60), (2.35, 3.95, 130)))],
        *[("Kafestol", x + .55 * sx, .2, z + .55 * sz, yaw) for x, z, sx, sz, yaw in ((-.62, 6.35, 1, -.15, 278), (-.62, 6.35, -.1, -1, 6), (1.55, 6.30, -1, .1, 95), (1.55, 6.30, 1, .05, 267), (3.55, 6.32, -1, -.1, 84), (3.55, 6.32, 1, .1, 264), (5.05, 4.75, -.1, 1, 184), (5.05, 4.75, .05, -1, -3), (4.95, 2.85, .1, 1, 186), (4.95, 2.85, -.95, -.2, 80), (-.72, 4.05, .1, 1, 186), (-.72, 4.05, .95, -.25, 285), (2.35, 3.95, -.9, .4, 114), (2.35, 3.95, .9, -.4, 294))],
        *[("Lampa_Klot", x, 3.9, z, 0) for x in (.1, 2.35, 4.6) for z in (2.4, 5.4)], ("Lampa_Klot", 2.1, 3.9, -1.7, 0), ("Bst_Klocka", -.42, 2.75, -.275, 0),
        # lägenheten: musikläraren
        *kok(4.3, "C"), ("Kylskap_C", 2.45, 4.3, 3.10, 0), *matplats(4.3, "C", ("Kafestol", "Kafestol", "Pinnstol")), ("Trasmatta_Bla", 4.24, 4.305, -.62, 91), ("Bst_Soffa", 2.78, 4.3, -.66, 90), ("spel:Piano_01_Base", 5.74, 4.3, .45, 270), ("Kafestol", 4.80, 4.3, .45, 90), ("Bokhylla_C", 5.74, 4.3, 2.35, 270), ("Kakelugn_C", 5.74, 4.3, 4.35, 270), ("Golvlampa", 5.44, 4.3, -.95, 0), ("Hatthylla_C", -1.6, 4.3, -.17, 0), ("Byra_C", -5.68, 4.3, 4.30, 90), ("Skrivbordssaker", -3.04, 5.207, 6.65, 180), ("Sang_C", -5.18, 4.3, 7.19, 180), ("Lampa_Klot", 4.36, 7.3, -.45, 0), ("Lampa_Klot", -1.2, 7.3, 1.4, 0),
        ("Gardin_195_Blad", .27, 5.33, 7.235, 180), ("Gardin_195_Blad", 3.89, 5.33, 7.235, 180), ("Gardin_195_Ros", -3.92, 5.33, 7.235, 180),
    ],
}
# förskolans växter och leksaker: läggs i spelfilerna när förskolan är inne i modden
BARN = [fsk("Hylla_Leksaker", -5.68, 4.3, 4.15, 90), fsk("Matta_Bilar", -3.55, 4.31, 5.45, 88), fsk("Golvlek_01", -3.4, 4.325, 5.5, 20), fsk("Nalle", -5.2, 4.98, 6.35, 170), fsk("Gunghast", -2.75, 4.3, 6.65, 215), fsk("Teckningar_01", -5.68, 6.0, 5.2, 90), fsk("Vimplar", -3.92, 6.98, 3.23, 0)]
VAXT = {
    "b": [fsk("Pelargon_01", -.15, 1.235, 7.21, 0), fsk("Pelargon_02", .62, 1.235, 7.21, 0), fsk("Saintpaulia_01", 3.5, 1.235, 7.21, 0), fsk("Pelargon_01", 4.3, 1.235, 7.21, 40), fsk("Pelargon_02", -.1, 5.335, 7.21, 0), fsk("Saintpaulia_02", .7, 5.335, 7.21, 0), fsk("Pelargon_01", 3.6, 5.335, 7.21, 70), fsk("Ampellilja_02", 4.35, 5.335, 7.21, 180), fsk("Barnvagn_Bla", -5.05, .2, .6, 4), fsk("Barncykel_Rod", -5.12, .2, 2.9, 90), fsk("Teckningar_02", 2.77, 6.05, -.55, 90), *BARN],
    "k": [fsk("Pelargon_02", -.1, 5.335, 7.19, 0), fsk("Pelargon_01", .7, 5.335, 7.19, 0), fsk("Ampellilja_02", 3.6, 5.335, 7.19, 180), fsk("Saintpaulia_01", 4.35, 5.335, 7.19, 0), fsk("Pelargon_01", -4.3, 5.335, 7.19, 0), fsk("Barncykel_Turkos", -5.12, .2, 2.6, 90)],
}
D_, S_ = "Prefabs/Props/Decorations/", "Prefabs/Props/Nordic/"
PYNT = {
    "b": [(S_ + "Moraklocka/SO_Moraklocka_Bla.et", 5.50, .2, 3.62, 270), (D_ + "Tavlor/SO_Tavla_Big_Tuvstarr.et", 5.695, 1.95, 5.55, 270), (D_ + "Tavlor/SO_Tavla_Small_BonadEgenHard.et", -1.52, 1.95, 6.35, 90), (D_ + "Tavlor/SO_Tavla_Small_Dalahast.et", 5.74, 1.75, -.55, 270), (D_ + "Tavlor/SO_Tavla_Big_BonadBortaBra.et", .3, 1.95, 2.78, 180),
          (D_ + "Tavlor/SO_Tavla_Big_AlgarVinter.et", 5.74, 6.05, -.45, 270), (D_ + "Rekvisita/SO_Foto_Sommarstugan.et", 2.81, 4.83, -2.18, 80), (D_ + "Tavlor/SO_Tavla_Small_Midsommardans.et", -1.6, 6.0, 2.90, 180), (D_ + "Rekvisita/SO_Affisch_Loppis.et", -5.68, 1.7, 5.2, 90),
          (D_ + "Tavlor/SO_Tavla_Small_BonadMorgonstund.et", 5.74, 1.95, 4.30, 270), (D_ + "Tavlor/SO_Tavla_Small_AlgSkogsbryn.et", 5.74, 1.72, 6.72, 270), (D_ + "Tavlor/SO_Tavla_Small_RottHus.et", 5.74, 1.98, -1.60, 270), (D_ + "Tavlor/SO_Tavla_Big_BonadHallTruten.et", 2.33, 2.05, .55, 90) if False else (D_ + "Rekvisita/SO_Foto_Fyren.et", 5.55, 1.03, 1.42, 265), (D_ + "Rekvisita/SO_Foto_Skargarden.et", 5.57, 1.03, 1.05, 280),
          (D_ + "Tavlor/SO_Tavla_Big_BonadHjarterum.et", 5.74, 6.02, 6.10, 270), (D_ + "Tavlor/SO_Tavla_Small_Dalahast.et", 5.74, 6.22, .62, 270), (D_ + "Rekvisita/SO_Affisch_Midsommar.et", 5.735, 6.02, -2.05, 270)],
    "k": [(D_ + "Rekvisita/SO_Affisch_Fika.et", -1.525, 1.85, 4.9, 90), (D_ + "Rekvisita/SO_Affisch_Midsommar.et", -1.525, 1.85, 3.1, 90), (D_ + "Tavlor/SO_Tavla_Big_Stadshuset.et", 5.74, 1.95, 3.7, 270), (D_ + "Tavlor/SO_Tavla_Small_RottHus.et", 5.74, 1.9, 5.7, 270), (D_ + "Tavlor/SO_Tavla_Small_Midsommardans.et", 5.74, 1.9, 2.3, 270),
          (D_ + "Tavlor/SO_Tavla_Big_Molnet.et", 5.695, 6.32, .45, 270), (D_ + "Rekvisita/SO_Affisch_Dansband.et", -2.037, 5.95, 3.72, 270), (S_ + "Moraklocka/SO_Moraklocka_Gra.et", 5.50, 4.3, 3.55, 270), (D_ + "Tavlor/SO_Tavla_Small_AlgSkogsbryn.et", 2.79, 6.05, -1.20, 90), (D_ + "Tavlor/SO_Tavla_Small_BonadSvenskTiger.et", 5.74, 6.0, 5.9, 270) if False else (D_ + "Rekvisita/SO_Affisch_Fika.et", 5.735, 6.0, 5.9, 270)],
}
for k in INNE: INNE[k] += VAXT[k]
LJUS = {"b": ((-3.8, 3.3, 3.5, 20, .5, .5), (-3.8, 3.3, -2, 16, .5, .5), (.27, 3.0, 6.1, 26, .3, .3), (4.3, 3.0, 4.6, 34, .4, .4), (4.3, 3.6, .2, 26, .5, .5), (.25, 3.1, 1.3, 70, .3, .3), (.27, 7.1, 6.1, 26, .3, .3), (4.36, 6.5, -.45, 34, .4, .4), (4.3, 7.1, 4.2, 26, .5, .5), (-3.9, 7.1, 5.3, 30, .4, .4), (-1.2, 6.5, 1.4, 42, .3, .3)),
        "k": (*[(x, 3.05, z, 26, .3, .3) for x in (.1, 2.35, 4.6) for z in (2.4, 5.4)], (2.1, 3.05, -1.7, 26, .3, .3), (.27, 7.1, 6.1, 26, .3, .3), (4.36, 6.5, -.45, 34, .4, .4), (4.3, 7.1, 4.2, 26, .5, .5), (-3.9, 7.1, 5.3, 30, .4, .4), (-1.2, 6.5, 1.4, 42, .3, .3))}
SOL = (50, 0, 150)
KAM = {"b_i_kok": ((3.6, 1.8, 6.7), (.1, 1.15, 4.0), 18), "b_i_vard": ((2.55, 1.8, 6.6), (5.2, 1.1, 1.0), 18), "b_i_sang": ((2.65, 1.75, 3.0), (5.3, .95, -1.0), 18), "b_i_hall": ((1.75, 1.8, 2.5), (-.2, 1.15, -.2), 18), "b_i_barn": ((-2.2, 6.0, 3.6), (-4.6, 4.95, 6.6), 17), "b_i_tv": ((3.0, 5.9, 1.9), (5.0, 5.0, -1.2), 17), "b_i_kok2": ((3.4, 5.9, 6.8), (.1, 5.2, 4.2), 18), "b_i_n_dorr": ((.2, 5.6, 4.4), (-.0, 5.45, 3.1), 26), "b_i_n_dorr2": ((-1.0, 5.7, 5.2), (-1.68, 5.5, 4.2), 24), "b_i_n_hall": ((-1.0, 5.5, 1.35), (-1.6, 5.35, -.1), 18), "b_i_n_kyl": ((.2, 5.75, 6.3), (-1.6, 5.55, 6.72), 24), "b_i_n_sb": ((4.55, 1.35, 6.5), (4.36, .62, 5.5), 24), "b_i_dorr": ((-3.0, 1.5, -5.3), (-3.8, 1.15, -6.25), 26), "b_i_portik": ((-2.3, 1.75, 6.6), (-4.7, 1.0, .5), 19),
       "k_i_disk": ((3.1, 1.75, 3.0), (1.9, 1.35, -1.8), 20), "k_i_kafe": ((.9, 1.75, .5), (3.2, 1.1, 6.6), 18), "k_i_kafe2": ((4.9, 1.75, 1.2), (-.4, 1.1, 5.6), 18), "k_i_rum": ((3.0, 5.9, 6.8), (4.8, 5.0, .2), 18), "k_i_sov": ((-2.3, 5.9, 3.6), (-4.6, 5.0, 6.8), 17),
       "k_i_n_skriv": ((-2.75, 5.95, 5.55), (-3.05, 5.27, 6.75), 24), "b_i_n_lampa": ((4.0, 1.75, -.35), (5.45, 1.35, -1.45), 26), "k_i_n_bak": ((-1.0, 5.5, 1.35), (-1.6, 5.35, -.1), 18), "k_i_n_fralla": ((2.55, 1.36, .12), (2.2, 1.10, -.45), 34), "k_i_n_hall": ((.3, 1.75, 1.75), (-.42, 1.2, -.2), 18), "k_i_kok": ((3.4, 5.9, 6.8), (.1, 5.2, 4.2), 18), "k_i_n_kaka": ((2.45, 1.52, .30), (2.35, 1.10, -.50), 40), "k_i_n_kaka2": ((2.9, 1.42, .25), (2.95, 1.05, -.45), 34), "k_i_uhall": ((-.4, 5.9, 2.5), (-1.7, 5.2, -.2), 18), "k_i_n_disk": ((2.55, 1.62, .55), (2.2, 1.12, -.35), 26), "k_i_n_bord": ((1.6, 1.25, 5.55), (1.55, .93, 6.3), 26), "k_i_n_brod": ((1.5, 1.7, -1.75), (1.4, 1.45, -2.9), 24), "b_i_n_byra": ((4.55, 1.55, 1.25), (5.6, 1.05, 1.15), 26), "b_i_n_ugn": ((4.3, 1.4, 2.6), (5.4, .95, 2.55), 26), "b_i_n_bord": ((.75, 1.4, 5.15), (.27, .95, 6.05), 26), "b_i_n_spis": ((1.7, 1.75, 4.6), (1.75, 1.05, 3.3), 24)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, 1.2 if k == "k_i_n_bord" else 1.85 if k.startswith(("k_i_kafe", "k_i_disk", "k_i_n")) else 1.45) for k, (a, b, l) in KAM.items()}
