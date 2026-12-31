"""Verkstädernas möblering i husets koordinater (Enfusion): namn, x, y, z, yaw; framsidan mot +z vid yaw 0. M = Lillberga Bil & Däck, G = däckhotellet, W = Storängens Mekaniska."""
F, W = .19, .50
BORT = {
    "m": ("ConcreteMixer", "BarrelFuel", "Cardboard", "Crate_01", "Jerrycan", "BoxWooden", "Cart_01", "TirePile", "WallMap", "PaintCan", "ChairOffice", "Workbench_02@-2.89"),
    "g": ("Rack_03", "BoxWooden", "PaintCan", "Crate_01", "Cardboard", "RadioSmall", "Notebook", "BeerBottle", "BenchWooden", "Jerrycan", "Bucket", "LadderWooden"),
    "w": ("BoxElectrical", "AmmoBox", "Wheelbarrow", "Rack_01_Short", "Rack_01_Long@-1.12", "PlantRoom", "Crate_01_base", "Chair_01", "TableSmall", "CoatRack"),
}
INNE = {
    "m": [("Rum_M", 0, 0, 0, 0), ("Dackstall", 5.40, F, .22, 270), ("Dacklappar_A", 5.40, F, .22, 270), ("Pelarborr", 5.17, F, 1.78, 270), ("Oljefat", 5.03, F, 2.74, 200), ("Verktygstavla", 4.28, 1.29, 3.195, 180), ("Bst_Dackhog", 3.82, F, 2.70, 0), ("Oljehylla", -.02, F, 3.18, 180), ("Motorbock", 1.02, F, 2.52, 200), ("Domkraft", 4.35, F, 1.35, 35),
          ("Affisch_Pris", .98, 1.98, 3.195, 180), ("Kalender", -.625, 1.72, -.72, 90), ("Platar", -.625, 2.25, 2.35, 90), ("Skylt_Glasogon", 5.525, 2.12, 1.78, 270), ("Bst_Brandslackare", 1.50, .49, 3.19, 180), ("Bst_Klocka", 5.525, 2.62, -.55, 270),
          ("Kassadisk", -3.10, F, .72, 180), ("Skrivbord", -2.88, F, 3.18, 180), ("Bst_Kontorsstol", -2.75, F, 1.95, 10), ("Parmhylla", -5.48, F, 2.35, 90), ("Bst_Klocka", -3.0, 2.72, -3.235, 0), ("Affisch_Pris", -5.495, 2.10, 1.45, 90), ("Korktavla", -1.06, 1.62, 2.55, 270), ("Skylt_Rokning", -5.495, 1.95, -.55, 90)],
    "g": [("Rum_G", 0, 0, 0, 0), ("Dackstall", -.62, F, 2.10, 180), ("Dacklappar_A", -.62, F, 2.10, 180), ("Dackstall_2", 1.42, F, 2.10, 180), ("Dacklappar_B", 1.42, F, 2.10, 180), ("Dackstall_2", 1.55, F, -2.10, 0), ("Dacklappar_C", 1.55, F, -2.10, 0), ("Dackstall", -3.40, F, -.55, 90), ("Dacklappar_D", -3.40, F, -.55, 90), ("Domkraft", -.55, F, -1.75, 80), ("Affisch_Vinter", -2.35, 1.80, -2.215, 0), ("Skylt_Rokning", -1.90, 2.05, 2.215, 180), ("Bst_Brandslackare", -1.62, .49, -2.21, 0)],
    "w": [("Rum_W", 0, 0, 0, 0), ("Svetsbord", -1.55, W, -2.75, 90), ("Pelarborr", .05, W, 1.05, 270), ("Gasvagn", -1.25, W, 2.10, 172), ("Stangstall", .625, W, -3.40, 90), ("Oljehylla", 3.62, W, -4.45, 270), ("Oljefat", 3.12, W, -1.15, 250), ("Motorbock", 2.55, W, 1.55, 100), ("Bst_Dackhog", 1.15, W, 1.52, 30),
          ("Nat_Bord", 2.15, W, 4.35, 90), ("Bst_Stol_Bla", 1.45, W, 4.05, 82), ("Bst_Stol_Rod", 1.42, W, 4.75, 95), ("Bst_Stol_Bla", 2.86, W, 4.30, 265), ("Verktygstavla", .405, 1.65, -1.95, 270), ("Skylt_Glasogon", .405, 2.35, 1.05, 270), ("Kalender", 3.612, 2.10, -1.24, 270), ("Ritning", .625, 2.20, 1.35, 90), ("Affisch_Oga", -3.598, 2.30, -1.45, 90),
          ("Bst_Klocka", 1.95, 3.05, 5.63, 180), ("Bst_Brandslackare", -1.05, .80, 5.63, 180), ("Korktavla", -2.35, 2.15, 5.592, 180), ("Bst_Dackhog", -1.35, W, -8.20, 15), ("Lagersaker", 1.55, .497, -8.55, 0)],
}
UTE = {"m": [], "g": [], "w": []}
PYNT = {"m": [], "g": [], "w": []}
LJUS = {"m": ((2.5, 2.9, .9, 60, .5, .5), (-3.2, 2.9, -1.2, 32, .4, .4), (-3.2, 2.9, 1.8, 28, .4, .4)), "g": ((-1.2, 2.95, 0, 40, .4, .4), (1.7, 2.95, 0, 34, .4, .4)), "w": ((-1.54, 3.6, -2.1, 60, .5, .3), (-1.6, 3.6, 1.2, 30, .4, .3), (2.1, 3.6, -.7, 55, .5, .3), (2.1, 3.6, -4.2, 26, .4, .3), (.2, 3.6, 4.2, 55, .5, .3), (0, 2.75, -7.3, 40, .4, .4))}
SOL = (50, 0, 150)
KAM = {"m_i_verk": ((-.25, 1.95, -.2), (5.2, 1.05, 1.8), 17), "m_i_verk2": ((4.6, 1.95, -.95), (-.2, 1.1, 2.7), 17), "m_i_kontor": ((-1.35, 1.85, -2.9), (-4.0, 1.15, 1.6), 17), "m_i_kontor2": ((-4.55, 1.9, 2.75), (-2.2, 1.0, -2.2), 17), "m_i_n_motor": ((1.75, 1.75, 1.55), (.95, 1.0, 2.55), 26), "m_i_n_olja": ((.35, 1.75, 1.85), (-.05, 1.35, 3.0), 26), "m_i_n_disk": ((-3.7, 1.75, -.35), (-3.1, 1.25, .75), 26), "m_i_n_tavla": ((3.6, 1.8, 1.7), (4.3, 1.75, 3.1), 26),
       "g_i_rum": ((3.1, 1.95, -.2), (-2.6, 1.0, .25), 17), "g_i_n_dack": ((.6, 1.6, .6), (1.3, 1.2, 2.0), 26), "w_i_smide": ((-.75, 2.2, -5.3), (-1.9, 1.2, 1.0), 17), "w_i_smide2": ((-3.3, 2.2, -5.0), (-.6, 1.4, -.6), 17), "w_i_lager": ((1.0, 2.2, 2.2), (2.6, 1.1, -4.6), 17), "w_i_lager2": ((3.3, 2.25, -5.2), (1.3, 1.2, 1.2), 17), "w_i_fika": ((-3.2, 2.2, 5.2), (2.4, 1.2, 3.9), 17), "w_i_n_bord": ((-.55, 2.05, -2.3), (-1.6, 1.4, -2.8), 24), "w_i_forrad": ((2.7, 2.2, -6.3), (-1.4, 1.1, -8.3), 17)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, .9) for k, (a, b, l) in KAM.items()}
