"""Transformatorstationernas möblering. Husets koordinater (Enfusion): namn, x, y, z, yaw; framsidan mot +z vid yaw 0. t, r = tornen, s = stort ställverk (E_01), n = ställverk med torn (E_02)."""
BORT = {"t": (), "r": (), "s": (), "n": ("BeerBottle", "UtilityBoxExt_01_L")}
FLYTT = {"Workbench_Vice_01": (4.05, 1.05, -.97), "Heater_01_green": (3.4, .05, -2.62)}                        # skruvstycket ut till bordshörnet
S_, D_ = "Prefabs/Props/Nordic/", "Prefabs/Props/Decorations/"
TORN = [("Malning_T", 0, 0, 0, 0)]
INNE = {
    "t": TORN + [("Skyltar_T", 0, 0, 0, 0), ("Manoverstanger", -.62, .01, -1.487, 0), ("Gummimatta_Kort", .42, .012, -.15, 90), ("Bst_Brandslackare", -1.30, .01, 1.12, 90)],
    "r": TORN + [("Skyltar_R", 0, 0, 0, 0), ("Jordlinor", -.62, .01, -1.487, 0), ("Gummimatta_Kort", .42, .012, -.15, 90), ("Kabeltrumma_Liten", -1.02, .01, .35, 84), ("Verktygslada", -.35, .01, -1.22, 8)],
    "s": [("Malning_S", 0, 0, 0, 0), ("Nat_S", 0, 0, 0, 0), ("Skyltar_S", 0, 0, 0, 0),
          ("Gummimatta", -4.95, .045, -1.12, 0), ("Gummimatta_Kort", -2.30, .045, -1.14, 1), ("Manoverstanger", -6.735, .04, -.72, 90), ("Bst_Brandslackare", -6.58, .04, 3.05, 90), ("Jordlinor", .485, .04, -1.10, 270), ("Verktygslada", -1.15, .04, -2.9, 74), ("Bst_Bank", -3.6, .04, 3.02, 180),
          ("Kabeltrumma", -10.05, .04, -2.45, 8), ("Kabeltrumma_Liten", -10.25, .04, -1.15, 100), ("Bst_Stege", -10.72, 1.75, .9, 90),
          ("Instrumenttavla", 2.6, .04, -.87, 180), ("Gummimatta_Kort", 2.6, .045, -1.72, 0), ("Pulpet", 5.2, .04, -.87, 180), ("Sakringstavla", 6.7, .04, -.87, 180), ("Bst_Klocka", 4.32, 2.75, -.87, 180), ("Hjalmkrok", 8.6, .04, -.87, 180), ("Bst_Kontorsstol", 5.75, .04, -1.75, 200), ("Bord", 8.05, .04, -2.93, 180), ("Bst_Stol_Bla", 7.62, .04, -2.27, 175), ("Bst_Stol_Bla", 8.55, .04, -2.22, 190), ("Bst_Brandslackare", 10.70, .04, -1.15, 270)],
    "n": [("Malning_N", 0, 0, 0, 0), ("Nat_N", 0, 0, 0, 0), ("Skyltar_N", 0, 0, 0, 0),
          ("Gummimatta", -4.35, .055, -2.55, 0), ("Gummimatta", -.6, .055, -2.57, 0), ("Manoverstanger", 1.45, .05, -4.585, 0), ("Jordlinor", 2.785, .05, -3.05, 270), ("Bst_Brandslackare", 2.62, .05, -4.42, 270), ("Verktygslada", -5.6, .05, -4.3, 95), ("Gummimatta", -1.7, 5.255, -2.57, 0),
          ("Instrumenttavla", 3.215, .05, 2.45, 90), ("Gummimatta_Kort", 4.15, .055, 2.45, 90), ("Pulpet", 3.215, .05, .35, 90), ("Sakringstavla", 6.585, .05, 3.35, 270), ("Bst_Klocka", 3.215, 2.75, -.55, 90), ("Hjalmkrok", 6.585, .05, -2.05, 270), ("Fikagrejer_N", 3.62, 1.05, -1.72, 90), ("Vaggskap", 3.215, 1.66, -3.11, 90)],
}
PYNT = {"t": [], "r": [], "s": [(D_ + "Rekvisita/SO_Affisch_Loppis.et", 10.84, 1.75, -1.45, 270)], "n": []}
LJUS = {"t": ((0, 3.2, 0, 34, .4, .4),), "r": ((0, 3.2, 0, 34, .4, .4),), "s": (*[(x, 3.7, z, 70, .3, 1.2) for x in (-5.6, -3.4, -1) for z in (0, 2)], (-9, 3.7, 0, 90, .3, 1.2), (2.5, 3.7, 1.5, 70, .3, 1.2), *[(x, 3.7, -2.2, 60, 1.2, .3) for x in (2, 5, 8, 10)], (6.1, 3.8, 2.2, 80, 1.2, .3), (9.2, 3.8, 2.2, 80, 1.2, .3)),
        "n": (*[(x, 3.9, -3.3, 60, 1.2, .3) for x in (-4.5, -1.5, 1.5)], *[(5.0, 3.9, z, 70, .3, 1.2) for z in (-3, 0, 3)], (-3.9, 4.7, 2.8, 90, 1.2, .3), (.6, 4.7, 2.8, 90, 1.2, .3), (-.3, 9.1, -3.2, 60, 1.2, .3), (-2.9, 9.1, -3.2, 60, 1.2, .3))}
SOL = (50, 0, 150)
KAM = {"t_i_rum": ((.55, 1.7, 1.35), (-.75, 1.15, -1.4), 17), "r_i_rum": ((.55, 1.7, 1.35), (-.8, .95, -1.4), 17), "s_i_hall": ((-.3, 1.75, 2.9), (-4.9, 1.2, -1.5), 18), "s_i_hall2": ((-6.2, 1.75, 2.6), (.2, 1.3, -1.6), 18), "s_i_forrad": ((-7.6, 1.7, 2.9), (-10.0, .9, -1.8), 18), "s_i_kontroll": ((10.3, 1.75, -3.0), (4.5, 1.25, -1.2), 18), "s_i_tavla": ((4.6, 1.65, -3.05), (2.7, 1.35, -.9), 20), "s_i_trafo": ((10.3, 2.6, 3.1), (5.6, 1.9, .2), 18),
       "s_i_n_pulpet": ((5.6, 1.72, -1.9), (5.15, 1.15, -.95), 26), "s_i_n_fika": ((8.12, 1.52, -2.12), (8.05, .80, -2.98), 26), "s_i_n_tavla": ((3.0, 1.6, -1.75), (2.7, 1.5, -.9), 24), "n_i_kontroll": ((5.2, 1.75, 4.2), (3.9, 1.1, -.4), 18), "n_i_gang": ((2.4, 1.75, -3.9), (-3.5, 1.25, -2.4), 18), "n_i_uppe": ((.7, 6.95, -4.2), (-2.6, 6.4, -2.2), 18), "n_i_bord": ((5.4, 1.75, -.3), (3.5, 1.1, -1.7), 20), "s_i_n_krok": ((8.7, 1.65, -2.1), (8.6, 1.45, -.9), 28), "s_i_n_sak": ((6.4, 1.6, -1.95), (6.7, 1.5, -.9), 26)}
KAM = {k: ((a[0], a[2], a[1]), (b[0], b[2], b[1]), l, SOL, .75 if k[0] in "tr" else .55 if k.startswith("s_i_hall") else .8) for k, (a, b, l) in KAM.items()}
