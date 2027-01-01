"""Brandstationens möblering. Husets koordinater (Enfusion): namn, x, y, z, yaw; framsidan mot +z vid yaw 0."""
BORT = ("ShelfBarracks_01", "Chair_*", "PlantRoom_04", "CabinetMetal_01_*", "Workbench_Vice_01", "Workbench_01", "BoxWooden_01", "TVSet_01", "PhoneTable_01_*", "PaintCan_01", "Crate_01_*", "Cupboard_01_*", "Cardboard*", "BenchWooden_02_*", "NoticeBoardCork_01", "Dresser_01",
        "FireExtinguisher_01", "Rack_01_Long", "Bookshelf_01*", "Desk_01_*", "Wardrobe_01", "PaintingSmall_01_*", "ClockUniversal_01", "CoatRack_04", "BinInterior_01_red", "LampIndustrial_01", "FireStation_E_01_hose_hanger")
INNE = [("Trasmatta", 4.86, .064, -.80, 2.5),
    # omklädning
    ("Larmstall_1", -2.18, .055, -5.44, 90), ("Larmstall_2", -2.18, .055, 1.16, 90), ("Bank", -1.12, .055, -5.44, 90), ("Bank", -1.12, .055, 1.16, 90), ("Luftstall", 1.78, .055, -3.20, 270), ("Tvattho", 1.78, .055, -6.50, 270),
    ("Affisch_Varnare", 1.20, 1.72, -7.145, 0), ("Affisch_Oppet", -1.32, 1.72, 2.775, 180), ("Skylt_led", 1.785, 1.72, .45, 270), ("Skylt_dag", 1.785, 2.02, -1.50, 270), ("Skylt_wc", 1.785, 1.72, -6.04, 270), ("Skylt_torn", .78, 1.72, 2.775, 180), ("Skylt_hall", -2.185, 1.72, -.56, 90),
    # tornet
    ("Slangtork", -1.85, .05, 4.21, 90), ("Brandslackare", 1.78, .25, 6.6, 270),
    # vagnhallen
    ("Slangstall", -6.05, .055, -7.14, 0), ("Verktygstavla", -3.72, 1.10, -7.145, 0), ("Stege", -7.485, 1.55, -1.6, 90), ("Kon", -7.15, .055, 2.2, 10), ("Kon", -7.16, .10, 2.21, 40), ("Kon", -7.12, .055, 2.75, 0), ("Kon", -7.15, .055, 3.3, 25), ("Pumpvagn", -5.05, .065, -3.1, 0), ("Avgasslang", -5.05, 4.29, 1.0, 90),
    ("Klocka", 4.32, 2.12, .557, 0), ("Klocka", 1.22, 2.42, -7.145, 0), ("Klocka", 6.55, 2.12, .327, 180), ("Verktygstavla", -8.355, 1.10, -4.9, 270), ("Korktavla", -8.355, 1.62, -1.2, 270),
    ("Brandslackare", -2.615, .35, -.45, 270), ("Brandslackare", -2.615, .35, 3.9, 270), ("Korktavla", -2.615, 1.62, 1.7, 270),
    # dagrum
    ("Kylskap", 2.56, .055, -3.93, 0), ("Kok", 4.08, .055, -3.93, 0), ("Tvbank", 2.23, .055, -2.30, 90), ("Soffa", 4.90, .055, .33, 180), ("Soffbord", 4.90, .055, -1.06, 4), ("Matbord", 6.24, .055, -2.45, 0),
    ("Stol_Bla", 5.98, .055, -3.02, 5), ("Stol_Rod", 6.62, .055, -3.05, -8), ("Stol_Rod", 5.98, .055, -1.86, 176), ("Stol_Bla", 6.62, .055, -1.82, 192),
    # ledningsrum
    ("Radiobord", 5.35, .055, .56, 0), ("Karta", 5.35, 1.78, .555, 0), ("Kontorsstol", 5.0, .055, 1.72, 160), ("Laddhylla", 3.10, 1.38, .555, 0), ("Parmhylla", 7.07, .055, 1.14, 270), ("Whiteboard", 2.215, 1.72, 3.22, 90), ("Matbord", 4.95, .055, 3.05, 0), ("Stol_Bla", 4.6, .055, 3.68, 180), ("Stol_Bla", 5.3, .055, 3.70, 174), ("Stol_Rod", 5.25, .055, 2.45, 3),
    # tillbyggnaden
    ("Slangstall", -11.9, .055, -6.88, 0), ("Kon", -13.15, .055, -6.5, 0), ("Pall", -12.95, .055, -4.75, 91), ("Dunkar", -13.43, .055, 2.0, 90), ("Dackhog", -8.80, .055, .55, 0), ("Brandslackare", -8.35, .35, 3.3, 270), ("Stege", -13.43, 1.55, -1.6, 90),
]
F_ = ".tmp/forskola/fbx/SO_Fsk_"
ANDRA = [(F_ + "Pelargon_01.blend", 7.12, 1.262, -2.86, 0), (F_ + "Pelargon_02.blend", 7.125, 1.262, -.86, 0), (F_ + "Saintpaulia_01.blend", 7.145, 1.262, -1.28, 0), (F_ + "Saintpaulia_02.blend", 3.46, 1.262, 4.285, 0), (F_ + "Pelargon_01.blend", 5.92, 1.262, 4.27, 0), (F_ + "Ampellilja_02.blend", 7.11, 1.262, 2.62, 180), (F_ + "Ampellilja_02.blend", 2.50, 1.81, -3.70, 0)]
D_, S_ = "Prefabs/Props/Decorations/", "Prefabs/Props/Nordic/"
PYNT = [(D_ + "Tavlor/SO_Tavla_Big_AlgarVinter.et", 4.35, 1.85, .335, 180), (D_ + "Tavlor/SO_Tavla_Small_RottHus.et", 5.60, 1.82, .335, 180), (D_ + "Rekvisita/SO_Foto_Midsommar.et", 2.42, .58, -2.86, 80), (D_ + "Tavlor/SO_Tavla_Big_Molnet.et", 4.7, 1.9, 4.185, 180)]
PYNT += [("Prefabs/Props/Industrial/Workbench_01.et", -8.80, .055, -4.9, 270), ("Prefabs/Props/Industrial/Workbench_Vice_01.et", -8.80, 1.065, -5.4, 270), ("Prefabs/Props/Crates/Crate_01_white.et", -8.72, .055, -6.35, 270), ("Prefabs/Props/Furniture/CabinetMetal_01_grey_V1.et", -8.62, .055, -3.4, 270), ("Prefabs/Props/Furniture/CabinetMetal_01_grey_V1.et", -8.62, .055, -2.85, 270)]
UTE = [(S_ + "Utemiljo/SO_Flaggstang_Flagga.et", 6.6, 0, 9.2, 0)]
LJUS = ((-10.95, 4.2, -3.6, 40, .2, 1.5), (-10.95, 4.2, 1.8, 40, .2, 1.5), (-5.05, 4.2, -5.6, 60, 2.4, .4), (-5.05, 4.2, 1.8, 60, 2.4, .4), (-.31, 2.93, -3.62, 40, .3, 1.1), (-.31, 2.93, .32, 40, .3, 1.1), (4.57, 2.93, -1.83, 34, 1.1, .3), (4.44, 2.93, 2.21, 34, 1.1, .3), (-.2, 2.9, 5.2, 16, .4, .4))
SOL = (50, 0, 150)
KAM = {"i_n_list": ((4.9, 1.32, 1.35), (4.0, 1.2, .55), 24), "i_hall": ((-3.0, 1.65, 3.7), (-5.4, 1.1, -6.5), 17), "i_larm": ((1.25, 1.62, 2.2), (-1.35, 1.0, -3.6), 18), "i_larm2": ((.9, 1.55, -1.2), (-2.0, 1.0, -5.9), 20), "i_dag": ((2.55, 1.65, -.35), (5.6, .9, -2.6), 17), "i_dag2": ((3.2, 1.6, -3.1), (5.6, .85, .1), 18), "i_led": ((2.6, 1.65, 3.9), (5.6, 1.05, .8), 18), "i_torn": ((1.35, 1.6, 3.75), (-1.9, 1.95, 4.7), 18), "i_kok": ((5.7, 1.55, -1.5), (3.4, 1.0, -3.9), 22), "i_till": ((-13.0, 1.7, 2.6), (-9.9, 1.05, -6), 18), "i_stall": ((-.05, 1.72, -4.1), (-2.1, 1.12, -5.4), 22)}
KAM.update({"i_karm": ((1.35, 1.7, 3.6), (-.95, 1.6, 2.95), 40), "i_karm2": ((.4, 1.9, 5.6), (1.0, 2.3, 7.3), 40), "i_n_stall": ((-1.35, 1.35, -5.75), (-2.1, 1.05, -6.2), 24), "i_n_hjalm": ((-1.35, 1.95, -4.9), (-1.95, 1.72, -5.35), 26), "i_n_kok": ((4.6, 1.45, -2.75), (3.7, .98, -3.7), 24), "i_n_slang": ((-6.3, 1.35, -5.7), (-6.4, 1.0, -7.0), 24), "i_n_pump": ((-3.95, 1.45, -1.3), (-5.0, .85, -2.7), 24), "i_n_bord": ((5.4, 1.2, -1.6), (6.3, .8, -2.45), 26)})
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, 2.0 if k in ("i_larm", "i_torn") else 1.45) for k, (a, b, l) in KAM.items()}
