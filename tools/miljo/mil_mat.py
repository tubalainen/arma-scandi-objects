"""Fontänens material, delas av gen_miljo.py och preview.py. Egna namn: inget annat objekt använder dem."""
SD = "Assets/_SharedData/"
# namn: (texturens stam, linjär färg, upprepning per UV-enhet (2 m), strävhet x, metall x)
MAT = {
    "FontJarn": (SD + "Metal/ST_Metal_Hammer_01", (.080, .122, .096), 3, 1.85, .03),        # gjutjärn, målat i parkgrönt
    "FontJarnKant": (SD + "Metal/ST_Metal_Hammer_01", (.112, .150, .120), 3, 1.65, .06),     # kanter där färgen är nött
    "FontSten": (SD + "Stone/Granite_01", (.62, .60, .57), 2, 1.1, 0),
    "FontStenVat": (SD + "Stone/Granite_01", (.13, .155, .125), 2, 1.25, 0),                   # insidan: mörkare, lite alger
    "FontLovGul": (SD + "Stone/Granite_01", (.62, .36, .05), 6, 1, 0),
    "FontLovRod": (SD + "Stone/Granite_01", (.46, .13, .035), 6, 1, 0),
    "FontLovBrun": (SD + "Stone/Granite_01", (.22, .115, .05), 6, 1.1, 0),
}
VATTEN = ("FontVatten", "FontStrale", "FontFilm")                                       # genomskinliga, egna mallar i gen_miljo.py
MAT.update({                                                                 # torget (torget.py)
    "TorgJarn": (SD + "Metal/ST_Metal_Hammer_01", (.050, .055, .050), 9, 1.8, .03),         # svartgrönt gjutjärn: lykta, pollare, soffgavlar
    "TorgJarnKant": (SD + "Metal/ST_Metal_Hammer_01", (.082, .082, .073), 9, 1.6, .08),
    "TorgKedja": (SD + "Metal/ST_Metal_Hammer_01", (.13, .13, .125), 4, .9, .7),
    "TorgStenSlat": (SD + "Stone/Granite_01", (.27, .272, .265), 2, .85, 0),                # polerad granit
    "TorgStenVat": (SD + "Stone/Granite_01", (.125, .130, .126), 2, .55, 0),
    "TorgJord": (SD + "Soil/ST_Soil_01_1m", (.16, .125, .10), 2, 1.1, 0),
    "SoffaTra": (SD + "Wood/ST_WoodPlain_Clean_01", (.108, .182, .118), 1, 1.35, 0),        # parkgrön ribba
    "SoffaTraSliten": (SD + "Wood/ST_WoodPlain_Rough_01", (.20, .285, .195), 1, 1.15, 0),
})
LYKTGLAS = "TorgGlas"                                                       # opalglas, tänds av spelets StreetLampComponent
MAT.update({                                                                 # park, by och skog (park.py)
    "StangTra": (SD + "Wood/ST_WoodPlain_Clean_01", (.40, .325, .235), 1, 1.15, 0),            # barkad gran
    "GardTra": (SD + "Wood/ST_WoodPlain_Rough_01", (.255, .245, .225), 1, 1.1, 0),         # grånat virke
    "GardTraMork": (SD + "Wood/ST_WoodPlain_Rough_01", (.165, .155, .140), 1, 1.2, 0),
    "GardTraLjus": (SD + "Wood/ST_WoodPlain_Rough_01", (.33, .315, .285), 1, 1.1, 0),
    "GardVidja": (SD + "Wood/ST_WoodPlain_Rough_01", (.20, .145, .095), 2, 1.1, 0),
})
MAT.update({                                                                 # vaxter.py
    "RabattJord": (SD + "Soil/ST_Soil_01_1m", (.34, .255, .175), 2, 1.2, 0),               # brun mull: .16 blev en svart remsa på håll
    "RabattSten": (SD + "Stone/Granite_01", (.47, .425, .37), 2, 1.1, 0),
    "StangStenMork": (SD + "Stone/Granite_01", (.40, .355, .305), 2, 1.15, 0),
    "StangSkugga": (SD + "Wood/ST_WoodPlain_Rough_01", (.120, .118, .058), 1, 1.3, 0),       # virket innanför lövet: brungrönt, varken ljust eller svart mellan bladen
})
# Växtmaterialen ärver av spelets egna lövmaterial (genomsläppt ljus, vind). Se NOTES.md, Vind i växter.
# namn: (spelets .emat eller None, egna rader). Grundformen står stilla vid roten oavsett höjd och fladdrar efter vertexfärgens röda kanal.
_K = "Assets/Clutter/Vegetation/Plant/"
VAXT = {
    "VxBjork": (None, """ Color 0.92 1.0 0.62 1
 SpecularIBL 0.25 0.27 0.18 1
 SpecularMul 0.4
 RoughnessScale 1.15
 BCRMap "@Assets/Vegetation/_Polyplanes/polyplane_betula_pendula_03_BCR.edds"
 OpacityMap "@Assets/Vegetation/_Polyplanes/polyplane_betula_pendula_03_A.edds"
 NTCMap "@Assets/Vegetation/_Polyplanes/polyplane_betula_pendula_03_NTC.edds"
 ThicknessScale 0.7
 SSSIndirectionIntensity 0.8
 SSSColor 0.471 0.471 0.471 1
 SSSColorMultiply 1
"""),
    "VxBegonia": ("Assets/Props/Decorations/FlowerpotFlowers/Data/FlowerpotFlowers_01_begonia.emat", " RoughnessScale 0.95\n"),
    "VxTagetes": ("Assets/Props/Decorations/FlowerpotFlowers/Data/FlowerpotFlowers_01_Tagetes.emat", ""),
    "VxPelargon": ("Assets/Props/Decorations/FlowerpotPelargonia_01/Data/Pelargonia_01.emat", ""),
    "VxKlover": (_K + "Trifolium_pratense/Data/c_Trifolium_pratense_polyplane.emat", ""),
    "VxEchium": (_K + "Echium_vulgare/Data/c_Echium_vulgare_polyplane.emat", ""),
    "VxLjung": (_K + "Calluna_vulgaris/Data/c_calluna_vulgaris_02_polyplane.emat", ""),
    "VxRollika": (_K + "Trifolium_pratense/Data/c_Trifolium_pratense_polyplane.emat", """ BCRMap "@ROLL_BCR.edds"
 OpacityMap "@ROLL_A.edds"
 NTCMap "@ROLL_NTC.edds"
"""),
    "VxSedum": (_K + "Trifolium_pratense/Data/c_Trifolium_pratense_polyplane.emat", """ Color 0.62 0.23 0.27 1
 BCRMap "@ROLL_BCR.edds"
 OpacityMap "@ROLL_A.edds"
 NTCMap "@ROLL_NTC.edds"
"""),
    **{b: (None, f""" Color 0.75 0.75 0.75 1
 SpecularMul 0.4
 RoughnessScale 1
 BCRMap "#{b}_BCR"
 OpacityMap "#{b}_A"
 ThicknessScale 0.4
 SSSIndirectionIntensity 0.6
 SSSColor 0.35 0.35 0.35 1
 SSSColorMultiply 1
""") for b in ("Blom", "Blom3")},
}
# (WindStiffness, WindLocalBranchLength). WindStiffness 0 stänger av all rörelse. Upphöjda växter: nästan ingen böjning, bara fladder. Växter i marken ("Mark"): böjer sig från roten som gräset.
STYV = {"": (.005, .12), "Mark": (.12, .02)}
BAKAT = ("AlgBrons", "AlgBerg", "Dala", "Runsten", "GardSnitt")                          # egna texturer BCR + NMO
