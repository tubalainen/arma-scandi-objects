"""Smådetaljer som får stationen att kännas använd (läses av gen_station.py). Samma format som L i gen_station.py.

Avsiktligt utan sovjetiska tidningar och affischer med kyrillisk text: bara koppar, burkar, väskor, verktyg, växter och liknande.
"""
N_, E_, S_, V_ = 0, 90, 180, 270
CI, FU, DE, LI = "Prefabs/Props/Civilian/", "Prefabs/Props/Furniture/", "Prefabs/Props/Decorations/Flowerpots/", "Prefabs/Props/Garbage/Generic/LitterInterior_01/Single/"
LUTAD = 0.58                                  # gitarrens origo över golvet när den står på högkant
ITEM = {"Blandare": FU + "Faucet_01/Faucet_01.et", "AshtrayStreet": CI + "AshtrayStreet_01.et", "Ashtray": CI + "Ashtray_01_Full_clear.et", "Broom": CI + "Broom_01.et", "Bucket": CI + "Bucket_01.et",
        "FileStack": CI + "FileOffice_01_Stack.et", "FileOpen": CI + "FileOffice_01_Open.et", "FileOne": CI + "FileOffice_01_Single.et", "Globe": CI + "Globe_01.et",
        "Guitar": CI + "Guitar_01/Guitar_01.et", "Lantern": CI + "LampKerosene_01/LampKerosene_01_blue.et", "Loudspeaker": CI + "Loudspeaker_01/Loudspeaker.et",
        "NoteOpen": CI + "Notebook_01_Open.et", "NoteBlue": CI + "Notebook_01_Single_Blue.et", "PaintCan": CI + "PaintCan_01.et", "SackTruck": CI + "SackTruck_01.et",
        "Sack": CI + "SackUniversal_01.et", "Soda": CI + "SodaBottle_01.et", "Stepladder": CI + "StepladderWooden_01.et", "Fan": CI + "Fan_01.et",
        "AlarmClock": CI + "AlarmClock_01/AlarmClock_01_blue_V1.et", "Cashier": "Prefabs/Props/Commercial/CashierShop_01.et",
        "CoffeeGrinder": "Prefabs/Props/Commercial/CoffeeGrinderShop_01.et", "Laundry": FU + "BasketLaundry_01.et", "BenchWorn": FU + "BenchWooden_02_Worn.et",
        "Cabinet": FU + "CabinetMetal_01_grey_V1.et", "FirstAid": FU + "FirstAidBox_01.et", "PhoneTable": FU + "PhoneTable_01_grey.et", "Rack": FU + "Rack_01_Short.et",
        "TowelRack": FU + "TowelRack_01.et", "BinInterior": "Prefabs/Props/Garbage/Bins/BinInterior_01_green.et", "Litter": "Prefabs/Props/Garbage/Generic/Litter_01_small.et",
        "ToolBox": "Prefabs/Props/Industrial/ToolBox_01/ToolBox_01_grey.et", "Blanket": "Prefabs/Props/Recreation/Beach/BlanketFolded_01/BlanketFolded_01_green.et",
        "PlanterLong": DE + "FlowerpotStreet_01/FlowerpotStreet_01_rect_long_Tagetes_orange.et", "PlanterShort": DE + "FlowerpotStreet_01/FlowerpotStreet_01_rect_short_begonia_pink.et",
        "Cup": LI + "LitterInterior_USSR_01_cup.et", "Mug": LI + "LitterInterior_USSR_01_mug.et", "Bowl": LI + "LitterInterior_USSR_01_bowl.et"}
# tar ingen golvyta: står på bord, hänger på vägg eller är platt skräp
FREE = {"Blandare", "Ashtray", "Broom", "FileStack", "FileOpen", "FileOne", "Globe", "Guitar", "Lantern", "Loudspeaker", "NoteOpen", "NoteBlue", "Soda", "Fan", "AlarmClock", "Cashier",
        "CoffeeGrinder", "FirstAid", "PhoneTable", "TowelRack", "Litter", "Blanket", "Cup", "Mug", "Bowl", "Stepladder"}
HANG = ("FirstAid", "TowelRack", "Rek_")
REKLAM = ("Algkaffe", "Bavertand", "Bergvall", "Krasch", "Lingona", "Myggfritt", "Plaskens", "Polarglass", "Skogsnet", "Tallfon", "TimmerTage", "Tuffsing")
ITEM |= {"Rek_" + n: "Prefabs/Props/Commercial/Posters/PosterSingle_A1.et" for n in REKLAM}
FREE |= {"Rek_" + n for n in REKLAM}
ON = lambda n: ("on", n)  # noqa: E731
DISK, BOX = 1.006, 1.883                      # kioskdiskens och förvaringsboxarnas ovansida över golvet
L = [
    # väntsal: kvarglömd väska, affischer
    ("Suitcase_01", 0, -2.20, 2.78, 12, "free", 0), ("PosterA1", 0, 2.27, 4.20, S_, "wall", ("mid", 1.65)), ("PosterA3", 0, 2.27, -4.20, N_, "wall", ("mid", 1.65)),
    # reklamaffischer
    ("Rek_Polarglass", 0, -4.84, -0.35, E_, "wall", ("mid", 1.90)), ("Rek_Tuffsing", 0, -4.84, 0.31, E_, "wall", ("mid", 1.90)),
    ("Rek_Algkaffe", 0, -2.62, 4.20, S_, "wall", ("mid", 1.60)), ("Rek_Tallfon", 0, -1.97, 4.20, S_, "wall", ("mid", 1.60)),
    ("Rek_Lingona", 0, 2.88, -0.55, V_, "wall", ("mid", 1.55)), ("Rek_Skogsnet", 0, 4.52, 0.72, E_, "wall", ("mid", 1.75)),
    ("Rek_Bergvall", 0, 4.52, 1.38, E_, "wall", ("mid", 1.75)), ("Rek_Bavertand", 0, 8.70, -2.70, V_, "wall", ("mid", 1.65)),
    ("Rek_TimmerTage", 0, 9.00, 1.20, E_, "wall", ("mid", 1.80)),
    *[("Rek_" + n, 2, x, 4.581, N_, "wall", ("mid", 1.55)) for n, x in (("Bergvall", -8.15), ("Tuffsing", -2.25), ("Myggfritt", 2.25), ("Krasch", 8.15))],
    *[("Rek_" + n, 3, x, -4.581, S_, "wall", ("mid", 1.55)) for n, x in (("Plaskens", -5.35), ("Algkaffe", -2.25), ("Lingona", 2.25), ("Skogsnet", 5.35))],
    # kioskdisken
    ("Cashier", 0, -5.02, -1.80, V_, "free", DISK), ("CoffeeGrinder", 0, -5.05, -3.35, E_, "free", DISK), ("Soda", 0, -4.86, -2.35, 40, "free", DISK),
    ("Cup", 0, -5.12, -3.05, 0, "free", DISK), ("Cup", 0, -5.00, -2.98, 0, "free", DISK), ("NoteBlue", 0, -5.12, -2.40, 100, "free", DISK),
    ("Mug", 0, -6.98, -3.90, 30, "free", ON("Desk_01_short")), ("Fan", 0, -6.30, -3.85, 20, "free", ON("Desk_01_short")),
    ("Kartong", 0, -8.33, -2.55, 92, "free", 0), ("BinInterior", 0, -5.72, -3.92, 0, "free", 0), ("FirstAid", 0, -6.52, -0.61, S_, "wall", ("mid", 1.60)),
    # kontor
    ("PhoneTable", 0, -8.38, 1.52, 80, "free", ON("Desk_01_short")), ("FileOpen", 0, -8.22, 2.62, 95, "free", ON("Desk_01_short")), ("Mug", 0, -8.12, 1.78, 200, "free", ON("Desk_01_short")),
    ("FileStack", 0, -8.35, -0.15, 10, "free", ON("Safe_01")), ("FileOne", 0, -7.90, -0.15, 0, "free", ON("Safe_01")), ("Globe", 0, -5.20, 2.20, V_, "free", ON("Bookshelf_01")),
    ("FileStack", 0, -5.20, 1.40, V_, "free", ON("Bookshelf_01")), ("Cabinet", 0, -8.30, 4.20, S_, "wall", 0), ("BinInterior", 0, -8.45, 0.92, 0, "free", 0),
    # wc
    ("Blandare", 0, 6.45, -1.235, S_, "wall", 1.068), ("Blandare", 1, 6.75, -0.915, S_, "wall", 1.068),
    ("TowelRack", 0, 5.76, -1.235, S_, "wall", ("mid", 1.25)), ("Bucket", 0, 8.35, -3.88, 0, "free", 0), ("Broom", 0, 8.02, -4.19, N_, "wall", 0),
    # förvaring: postsäck, väskor, kvarglömd gitarr ovanpå boxarna
    ("Sack", 0, 8.22, 0.42, 250, "free", 0), ("Suitcase_01", 0, 5.00, -0.24, 5, "free", 0), ("Guitar", 0, 7.05, -0.82, 86, "free", BOX), ("Kartong", 0, 5.35, -0.82, 88, "free", BOX),
    # godsmagasin
    ("Rack", 0, 9.00, -2.00, E_, "wall", 0), ("SackTruck", 0, 9.40, -0.55, E_, "free", 0), ("Broom", 0, 9.00, 0.05, E_, "wall", 0), ("Stepladder", 0, 15.75, 1.10, V_, "wall", 0),
    ("ToolBox", 0, 15.45, 0.35, 95, "free", 0), ("PaintCan", 0, 15.50, -0.10, 0, "free", 0), ("PaintCan", 0, 15.48, -0.45, 40, "free", 0),
    ("Sack", 0, 9.45, 1.00, 80, "free", 0), ("Lantern", 0, 14.55, -2.80, 0, "free", ON("BoxWooden")), ("Blanket", 0, 15.25, -2.80, 6, "free", ON("Lada")),
    # bordstavlor (motiven i tur och ordning: MOTIV i gen_station.py)
    ("Photo", 0, -6.79, -3.98, N_, "free", ON("Desk_01_short")), ("Photo", 1, -2.57, -0.58, E_, "free", ON("Dresser_01")),
    ("Photo", 1, 4.68, 4.05, S_, "free", ON("ShoeCabinet_01")), ("Photo", 1, 5.20, 4.05, 170, "free", ON("ShoeCabinet_01")),
    # lägenheten
    ("Ashtray", 1, 0.98, -0.62, 0, "free", ON("TableCoffee_01")), ("Cup", 1, 0.88, 0.18, 0, "free", ON("TableCoffee_01")), ("PaintingSmall", 1, -2.22, -4.20, N_, "wall", ("mid", 1.60)),
    ("Bowl", 1, -6.25, -3.10, 0, "free", ON("TableKitchen_01")), ("Mug", 1, -5.50, -2.90, 60, "free", ON("TableKitchen_01")), ("Cup", 1, -5.50, -3.25, 0, "free", ON("TableKitchen_01")),
    ("ClockWall_01", 1, -5.35, -4.20, N_, "wall", ("mid", 1.95)), ("BinInterior", 1, -8.40, -3.90, 0, "free", 0), ("PosterA3", 1, -8.70, -1.00, E_, "wall", ("mid", 1.55)),
    ("Globe", 1, -4.45, 3.90, 200, "free", ON("Desk_01_short")), ("NoteOpen", 1, -3.35, 3.72, 175, "free", ON("Desk_01_short")), ("Soda", 1, -4.20, 3.65, 0, "free", ON("Desk_01_short")),
    ("Guitar", 1, -8.605, 2.95, E_, "free", LUTAD), ("Suitcase_01", 1, -4.95, 0.20, 0, "free", ON("Wardrobe_02")), ("Kartong", 1, -6.55, 0.08, 90, "free", ON("Bookshelf_01")),
    ("AlarmClock", 1, 5.96, 4.05, S_, "free", ON("Nightstand_02")), ("Laundry", 1, 8.38, 0.45, E_, "free", 0), ("TowelRack", 1, 5.735, -3.60, E_, "wall", ("mid", 1.25)),
    ("CoatHook_01", 1, 4.95, 4.20, S_, "wall", ("mid", 1.70)), ("Suitcase_01", 1, 4.78, -4.02, 4, "free", 0), ("Broom", 1, 3.06, -3.30, E_, "wall", 0),
    # perrong och entré: blomlådor, askkoppar, högtalare, lite skräp vid den slitna bänken
    ("PlanterLong", 2, -7.20, 4.56, N_, "wall", 0), ("PlanterLong", 2, 7.20, 4.56, N_, "wall", 0), ("AshtrayStreet", 2, -1.78, 4.56, N_, "wall", 0),
    ("Loudspeaker", 2, -5.35, 4.55, N_, "wall", ("mid", 2.60)), ("Loudspeaker", 2, 5.35, 4.55, N_, "wall", ("mid", 2.60)), ("Litter", 2, -13.9, 5.15, 30, "free", 0.004),
    ("Soda", 2, -13.75, 4.80, 0, "free", 0), ("PlanterShort", 3, 2.95, -5.10, N_, "free", -0.53),
]
