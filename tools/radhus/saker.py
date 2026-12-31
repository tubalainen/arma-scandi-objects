"""Vardagssaker i radhusen: ett grundlager i alla fyra och ett eget lager per hushåll.

Rader som i LAYOUT (gen_radhus.py). Höjden ("on", möbel[, maxhöjd]) = ytan på möbeln just där, uppmätt i Workbench
(surf.json) under maxhöjden (standard: möbelns överkant)."""
import plan as P

CI, DE, FU = "Prefabs/Props/Civilian/", "Prefabs/Props/Decorations/", "Prefabs/Props/Furniture/"
BE, FP = "Prefabs/Props/Recreation/Beach/", DE + "Flowerpots/FlowerpotFlowers_01/FlowerpotFlowers_01_"
ITEM = {n: FU + n + ".et" for n in "PlantRoom_01 PlantRoom_02 PlantRoom_03 PlantRoom_04 BasketLaundry_01 TowelRack_01 CoatRack_01 ClockTable_01".split()}
ITEM |= {n: CI + n + ".et" for n in ("PotOld_01 BreadSlicer_01_orange BreadSlicer_01_blue Globe_01 Suitcase_01 SodaBottle_01 Broom_01 Bucket_01 "
                                     "WateringCan_01 LawnMower_01 Wheelbarrow_01 SewingMachine_01 Notebook_01_Open Notebook_01_Double PaintCan_01 "
                                     "WoodKindling_Crate_01 LogChopping_01 SheetMusicBook_E_01_open_V1").split()}
ITEM |= {
    "Candle": CI + "CandleHolderDecorative_01/CandleHolderDecorative_01.et", "Carrier": CI + "CarrierFood_01/CarrierFood_01.et",
    "Beer": CI + "GlassBeer_01/GlassBeer_01.et", "BeerSet": CI + "GlassBeer_01/GlassBeer_02_set.et", "Bottles": CI + "BeerBottle_01_brown.et",
    "Guitar": CI + "Guitar_01/Guitar_01.et", "Dart": CI + "Dartboard_01/Dartboard_01.et", "Speaker": CI + "Loudspeaker_01/Loudspeaker.et",
    "Tape": CI + "TapeRecorder_01/TapeRecorder_01.et", "Typewriter": CI + "Typewriter_01/Typewriter_01_orange.et",
    "Lounger": BE + "Lounger_01/Lounger_01_stripes.et", "LoungerBlue": BE + "Lounger_01/Lounger_01_blue.et",
    "Shade": BE + "SunshadeClosed_01/SunshadeClosed_01_standing_redwhite.et", "Mattress": BE + "AirMattress_01/AirMattress_01_red.et",
    "BlanketG": BE + "BlanketFolded_01/BlanketFolded_01_green.et", "BlanketO": BE + "BlanketFolded_01/BlanketFolded_01_orange.et",
    "Pink": FP + "begonia_pink.et", "Red": FP + "begonia_red.et", "Tagetes": FP + "tagetes_orange.et", "TagetesY": FP + "tagetes_yellow.et",
    "PelRed": DE + "Flowerpots/FlowerpotPelargonia_01_red.et", "PelWhite": DE + "Flowerpots/FlowerpotPelargonia_01_white.et",
    "PelPink": DE + "Flowerpots/FlowerpotPelargonia_01_pink.et", "Hide": DE + "AnimalHide_01.et",
    "Shower": FU + "Shower_01_addon.et", "Rod": FU + "ShowerCurtains_01_straight.et", "CurtainBlue": FU + "ShowerCurtains_01_blue.et",
    "CurtainOrange": FU + "ShowerCurtains_01_orange.et", "Ceil": FU + "LightCeiling_01.et", "CeilOn": FU + "LightCeiling_01_on.et",
    "Swing": "Prefabs/Structures/Civilian/SportGrounds/PlaygroundSwing_01.et", "BenchRed": CI + "BenchStreet/StreetBench_01/BenchStreet_01_red.et",
}
N_, E_, S_, V_ = 0, 90, 180, 270
W, D, UT, ALT = P.W, P.D, -P.T_EXT, P.D + P.T_EXT
MID = P.A_U + P.P2                                      # rummens vägg mot hallen
ON = lambda m, *h: ("on", m, *h)
# i alla fyra husen
TAK = 2.86                                             # 20 cm upp i taket: lampan hänger annars i ansiktshöjd (1,87 m)
BAS = [
    ("PlantRoom_02", 0, 5.95, 6.17, N_, "free", 0),
    ("PotOld_01", 0, 5.68, 3.33, 200, "free", ON("Stove_01")),
    ("PlantRoom_03", 0, 5.90, 7.15, N_, "free", ON("Dresser_01")),
    ("Notebook_01_Double", 0, 0.20, 0.30, 70, "free", ON("ShoeCabinet_01")),
    ("TowelRack_01", 0, 3.90, 5.70, S_, "wall", ("mid", 1.25)),
    ("TowelRack_01", 1, 3.80, 4.22, N_, "wall", ("mid", 1.25)),
    # dusch över badkaret: väggfäste som i vanilla (origo i väggytan, 0.93 m över golvet), stång längs karet och draperi
    ("Shower", 1, 5.835, 4.22 + 0.30, N_, "free", 0.877), ("Rod", 1, 5.36, 5.25, E_, "free", 2.05),
    # taklampor
    ("CeilOn", 0, 5.10, 0.95, N_, "free", 2.66), ("Ceil", 0, 1.95, 8.15, N_, "free", TAK), ("Ceil", 1, 4.90, 8.20, N_, "free", TAK),
    ("Ceil", 1, 5.30, 1.80, N_, "free", TAK), ("Ceil", 1, 0.75, 1.20, N_, "free", TAK),
    ("PaintingSmall", 0, W, 0.95, V_, "wall", ("mid", 1.60)), ("PaintingSmall", 0, 3.35, 5.82, N_, "wall", ("mid", 1.60)),
    ("PaintingSmall", 0, 0.0, 4.60, E_, "wall", ("mid", 3.45)),
    ("BasketLaundry_01", 1, 2.95, 6.28, S_, "wall", 0),
    ("Suitcase_01", 1, 0.40, 8.20, E_, "free", ON("Wardrobe_01", 2.3)),
    ("Notebook_01_Double", 1, 6.10, 9.58, 250, "free", ON("Nightstand_02", 1.0)),
]
# ett lager per hushåll
HUS = [
    [   # 1: barnfamiljen
        ("Pink", 0, 0.24, UT - 0.45, N_, "free", -0.02), ("Pink", 0, 2.07, UT - 0.45, N_, "free", -0.02),
        ("PelRed", -1, 4.15, UT - 0.32, S_, "free", 0), ("Radio", 0, 4.42, 3.42, 170, "free", ON("Kitchen_02", 1.25)),
        ("BreadSlicer_01_orange", 0, 4.95, 3.35, S_, "free", ON("Kitchen_02", 1.25)), ("SodaBottle_01", 0, 5.32, 1.05, 40, "free", ON("TableKitchen_01")),
        ("Globe_01", 0, 4.50, 6.05, 30, "free", ON("Bookshelf_01")), ("Candle", 0, 1.95, 7.85, N_, "free", ON("TableCoffee_01")),
        ("BlanketG", 0, 0.45, 7.15, 80, "free", ON("Sofa_01", 0.75)), ("Notebook_01_Open", 1, 2.95, 0.75, 85, "free", ON("Desk_01_short")),
        ("Mattress", 1, 0.62, 1.95, 5, "free", 0.01), ("BlanketO", 1, 0.56, 1.80, N_, "free", ON("Bed_02", 0.75)),
        ("BlanketG", 1, 4.60, 8.20, E_, "free", ON("BedDouble_01", 0.8)), ("Shade", 2, 3.05, ALT + 0.30, N_, "free", 0),
        ("Tagetes", 2, 5.85, ALT + 0.35, N_, "free", 0), ("Swing", -1, 2.20, ALT + 5.8, N_, "free", 0),
    ],
    [   # 2: äldre paret
        ("Red", 0, 0.24, UT - 0.45, N_, "free", -0.02), ("Red", 0, 2.07, UT - 0.45, N_, "free", -0.02),
        ("PelWhite", -1, 4.15, UT - 0.32, S_, "free", 0), ("Radio", 0, 3.60, 3.42, 190, "free", ON("Kitchen_02", 1.25)),
        ("Carrier", 0, 4.22, 3.35, S_, "free", ON("Kitchen_02", 1.25)), ("Candle", 0, 5.40, 1.02, N_, "free", ON("TableKitchen_01")),
        ("ClockTable_01", 0, 4.90, 6.05, N_, "free", ON("Bookshelf_01")), ("PlantRoom_03", 0, 1.95, 7.85, N_, "free", ON("TableCoffee_01")),
        ("BlanketO", 0, 0.45, 9.10, 100, "free", ON("Sofa_01", 0.75)), ("Typewriter", 1, 2.95, 0.72, E_, "free", ON("Desk_01_short")),
        ("BlanketG", 1, 0.56, 1.80, N_, "free", ON("Bed_02", 0.75)), ("BlanketO", 1, 4.60, 8.20, E_, "free", ON("BedDouble_01", 0.8)),
        ("WateringCan_01", 2, 3.25, ALT + 0.40, 160, "free", 0), ("TagetesY", 2, 5.85, ALT + 0.35, N_, "free", 0),
        ("PelPink", 2, 1.60, ALT + 0.28, N_, "free", 0), ("LoungerBlue", -1, 1.70, ALT + 4.7, 15, "free", 0),
        ("BenchRed", -1, 4.20, UT - 1.20, S_, "free", 0),
    ],
    [   # 3: musikfamiljen
        ("Tagetes", 0, 0.24, UT - 0.45, N_, "free", -0.02), ("PelPink", -1, 4.15, UT - 0.32, S_, "free", 0),
        ("Bottles", 0, 4.36, 3.45, N_, "free", ON("Kitchen_02", 1.25)), ("Bottles", 0, 4.47, 3.40, 60, "free", ON("Kitchen_02", 1.25)),
        ("BreadSlicer_01_blue", 0, 4.95, 3.35, S_, "free", ON("Kitchen_02", 1.25)), ("BeerSet", 0, 5.10, 1.10, 10, "free", ON("TableKitchen_01")),
        ("Speaker", 0, 4.45, 6.05, N_, "free", ON("Bookshelf_01")), ("Speaker", 0, 5.35, 6.05, N_, "free", ON("Bookshelf_01")),
        ("Tape", 0, 4.90, 6.05, N_, "free", ON("Bookshelf_01")), ("SheetMusicBook_E_01_open_V1", 0, 1.95, 7.85, 80, "free", ON("TableCoffee_01")),
        ("Guitar", 0, 3.95, 5.915, N_, "free", 0.58), ("Hide", 1, 4.45, 2.60, E_, "free", 0.01),
        ("Notebook_01_Open", 1, 2.95, 0.75, 95, "free", ON("Desk_01_short")), ("Dart", 1, 3.40, 4.10, S_, "wall", ("mid", 1.60)),
        ("BlanketO", 1, 0.56, 1.80, N_, "free", ON("Bed_02", 0.75)), ("Shade", 2, 3.05, ALT + 0.30, N_, "free", 0),
        ("Lounger", -1, 1.70, ALT + 4.7, 170, "free", 0), ("WoodKindling_Crate_01", 2, 5.80, ALT + 0.35, N_, "free", 0),
    ],
    [   # 4: händiga hushållet
        ("TagetesY", 0, 0.24, UT - 0.45, N_, "free", -0.02), ("Broom_01", 0, 2.07, UT - 0.12, N_, "free", -0.02),
        ("PelRed", -1, 4.15, UT - 0.32, S_, "free", 0), ("Radio", 0, 3.60, 3.42, 170, "free", ON("Kitchen_02", 1.25)),
        ("Carrier", 0, 4.22, 3.35, S_, "free", ON("Kitchen_02", 1.25)), ("Beer", 0, 5.40, 1.02, 30, "free", ON("TableKitchen_01")),
        ("Globe_01", 0, 5.30, 6.05, 200, "free", ON("Bookshelf_01")), ("Candle", 0, 1.95, 7.85, N_, "free", ON("TableCoffee_01")),
        ("BlanketG", 0, 0.45, 9.10, 80, "free", ON("Sofa_01", 0.75)),
        ("BlanketG", 1, 0.56, 1.80, N_, "free", ON("Bed_02", 0.75)), ("Bucket_01", 0, 5.50, 5.45, 20, "free", 0),
        ("WateringCan_01", 2, 3.25, ALT + 0.40, 200, "free", 0), ("PaintCan_01", 2, 5.85, ALT + 0.35, 30, "free", 0),
        ("LawnMower_01", -1, 1.50, ALT + 4.6, 20, "free", 0), ("Wheelbarrow_01", -1, 4.90, ALT + 5.2, 200, "free", 0),
    ],
]
GOLV = {"PlantRoom_02", "BasketLaundry_01", "Shade"}   # står på golvet och räknas som hinder
for _i in range(4):                                      # draperiet ihopdraget vid duschänden
    HUS[_i] += [("CurtainBlue" if _i % 2 == 0 else "CurtainOrange", 1, 5.36, _v, E_, "free", 1.21) for _v in (4.36, 4.55, 4.74)]
    HUS[_i] += [("Blandare", 0, W - 0.01, 5.05, V_, "wall", 1.068), ("Blandare", 1, 3.92, 6.27, S_, "wall", 1.068)]
