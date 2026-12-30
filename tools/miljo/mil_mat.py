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
MAT.update({                                                                 # stadspark.py (etapp 2)
    "PavVit": (SD + "Wood/ST_WoodPlain_Clean_01", (.86, .81, .73), 1, 1.25, 0),            # bruten vit linoljefärg
    "PavGron": (SD + "Wood/ST_WoodPlain_Clean_01", (.13, .22, .15), 1, 1.2, 0),
    "PavTak": (SD + "Metal/ST_Metal_Hammer_01", (.115, .165, .135), 2, 1.7, .05),            # målad plåt
    "PavSten": (SD + "Stone/Granite_01", (.50, .48, .45), 2, 1.1, 0),
    "PavGolv": (SD + "Wood/ST_WoodPlain_Rough_01", (.42, .36, .29), 1, 1.1, 0),
    "DammSten": (SD + "Stone/Granite_01", (.50, .47, .42), 2, 1.1, 0),
    "DammStenMork": (SD + "Stone/Granite_01", (.35, .335, .31), 2, 1.1, 0),
    "DammStenVat": (SD + "Stone/Granite_01", (.15, .16, .13), 2, .7, 0),
    "DammBotten": (SD + "Soil/ST_Soil_01_1m", (.10, .10, .065), 2, .8, 0),
    "BroTra": (SD + "Wood/ST_WoodPlain_Rough_01", (.36, .30, .235), 1, 1.1, 0),
    "BroRacke": (SD + "Wood/ST_WoodPlain_Clean_01", (.36, .085, .055), 1, 1.25, 0),          # falurött räcke
    "HackKarna": (SD + "Soil/ST_Soil_01_1m", (.13, .42, .06), 2, 1.4, 0),
})
MAT.update({                                                                 # kyrkogard.py (etapp 2)
    "GravSockel": (SD + "Stone/Granite_01", (.46, .445, .42), 2, 1.05, 0),
    "MurRod": (SD + "Stone/Granite_01", (.47, .375, .32), 2, 1.15, 0),                        # rödgrå och ljusare gråsten i muren
    "MurLjus": (SD + "Stone/Granite_01", (.60, .56, .49), 2, 1.15, 0),
    "GravGrus": (SD + "Stone/Granite_01", (.44, .41, .36), 5, 1.4, 0),
    "KannGron": (SD + "Metal/ST_Metal_Hammer_01", (.022, .090, .036), 9, 1.5, 0),
    "KannGronJarn": (SD + "Metal/ST_Metal_Hammer_01", (.030, .075, .045), 4, 1.5, .03),
    "KannVit": (SD + "Metal/ST_Metal_Hammer_01", (.36, .35, .30), 9, 1.5, 0),
})
MAT.update({                                                                 # torg2.py (etapp 2)
    "TorgTra": (SD + "Wood/ST_WoodPlain_Rough_01", (.47, .385, .29), 1, 1.1, 0),               # grånad gran: bord och bockar
    "LadTra": (SD + "Wood/ST_WoodPlain_Clean_01", (.47, .375, .255), 1, 1.1, 0),                # ljusa spjällådor
    "TorgZink": (SD + "Metal/ST_Metal_Hammer_01", (.27, .28, .28), 4, 1.25, .45),             # varmförzinkat rör
    "DukGron": (SD + "Wood/ST_WoodPlain_Clean_01", (.085, .205, .115), 2, 1.5, 0),            # solblekt väv
    "DukVit": (SD + "Wood/ST_WoodPlain_Clean_01", (.70, .665, .575), 2, 1.5, 0),
    "KlockVit": (SD + "Metal/ST_Metal_Hammer_01", (.40, .39, .34), 9, 1.1, 0),                # emaljerad tavla
    "KlockVisare": (SD + "Metal/ST_Metal_Hammer_01", (.030, .030, .029), 9, 1.4, 0),           # svartmålad plåt, lite blekt
    "CykelGron": (SD + "Metal/ST_Metal_Hammer_01", (.030, .085, .050), 9, 1.5, .02),
    "CykelBla": (SD + "Metal/ST_Metal_Hammer_01", (.030, .060, .125), 9, 1.5, .02),
    "CykelRod": (SD + "Metal/ST_Metal_Hammer_01", (.165, .026, .022), 9, 1.5, .02),
    "CykelKrom": (SD + "Metal/ST_Metal_Hammer_01", (.30, .30, .29), 9, .75, .75),
    "CykelGummi": (SD + "Metal/ST_Metal_Hammer_01", (.050, .048, .044), 9, 1.9, 0),
    "SadelBrun": (SD + "Metal/ST_Metal_Hammer_01", (.090, .048, .026), 9, 1.3, 0),
    "ApplRod": (SD + "Metal/ST_Metal_Hammer_01", (.27, .030, .022), 9, .9, 0),
    "ApplGul": (SD + "Metal/ST_Metal_Hammer_01", (.34, .30, .055), 9, 1.25, 0),
    "Tomat": (SD + "Metal/ST_Metal_Hammer_01", (.36, .042, .018), 9, .65, 0),
    "Potatis": (SD + "Stone/Granite_01", (.44, .33, .18), 5, 1.2, 0),
    "PotatisMork": (SD + "Stone/Granite_01", (.29, .205, .115), 5, 1.2, 0),
    "Lok": (SD + "Metal/ST_Metal_Hammer_01", (.31, .155, .045), 9, 1.4, 0),
    "LokMork": (SD + "Metal/ST_Metal_Hammer_01", (.20, .090, .030), 9, 1.4, 0),
    "Morot": (SD + "Metal/ST_Metal_Hammer_01", (.42, .135, .020), 9, 1.2, 0),
    "MorotLjus": (SD + "Metal/ST_Metal_Hammer_01", (.42, .175, .040), 9, 1.2, 0),
    "KalLjus": (SD + "Metal/ST_Metal_Hammer_01", (.23, .32, .115), 9, 1.6, 0),
    "KalMork": (SD + "Metal/ST_Metal_Hammer_01", (.060, .130, .035), 9, 1.2, 0),
    "KalBlad": (SD + "Metal/ST_Metal_Hammer_01", (.125, .215, .070), 9, 1.5, 0),
    "VagGron": (SD + "Metal/ST_Metal_Hammer_01", (.055, .095, .068), 9, 1.2, .05),            # vågens lack
    "KorgVidja": (SD + "Wood/ST_WoodPlain_Rough_01", (.46, .33, .19), 3, 1.1, 0),              # cykelkorgen
    "GriffelSvart": (SD + "Metal/ST_Metal_Hammer_01", (.022, .024, .024), 9, 1.7, 0),
    "KritVit": (SD + "Metal/ST_Metal_Hammer_01", (.36, .36, .34), 9, 1.8, 0),
    "Papper": (SD + "Wood/ST_WoodPlain_Clean_01", (.42, .30, .185), 2, 1.5, 0),
})
MAT.update({                                                                 # byn.py (etapp 2, omgång 3)
    "RestSten": (SD + "Stone/Granite_01", (.43, .415, .385), 2, 1.15, 0),
    "RestStenRod": (SD + "Stone/Granite_01", (.45, .365, .315), 2, 1.15, 0),
    "RestStenLjus": (SD + "Stone/Granite_01", (.54, .52, .47), 2, 1.15, 0),
    "MilSten": (SD + "Stone/Granite_01", (.50, .48, .44), 3, 1.1, 0),
    "MilText": (SD + "Stone/Granite_01", (.060, .057, .052), 3, 1.2, 0),                    # inmålad text, blekt svart
    "Porslin": (SD + "Metal/ST_Metal_Hammer_01", (.42, .41, .37), 9, .7, 0),
    "MuggBla": (SD + "Metal/ST_Metal_Hammer_01", (.055, .095, .185), 9, .8, 0),               # blå emalj
    "MuggVit": (SD + "Metal/ST_Metal_Hammer_01", (.37, .355, .30), 9, .85, 0),
    "BestickMatt": (SD + "Metal/ST_Metal_Hammer_01", (.24, .235, .22), 9, 1.0, .6),
    "HinkZink": (SD + "Metal/ST_Metal_Hammer_01", (.20, .205, .20), 1, 1.2, .4),             # hinken på brunnslocket
    "Linne": (SD + "Fabric/ST_Fabric_Rough01_1m", (.60, .57, .49), 3, 1.4, 0),                # oblekt linne
})
MAT.update({                                                                 # vatten.py (etapp 2, omgång 3)
    "Timmer": (SD + "Wood/ST_WoodPlain_Rough_01", (.36, .30, .235), 1, 1.1, 0),               # grånat rundtimmer
    "TimmerMork": (SD + "Wood/ST_WoodPlain_Rough_01", (.26, .215, .165), 1, 1.15, 0),
    "TimmerAnde": (SD + "Wood/ST_WoodPlain_Rough_01", (.40, .32, .225), 1, 1.2, 0),
    "FogMossa": ("Assets/_SharedData/Moss/ST_Moss_Green_01", (.30, .35, .20), 2, 1.3, 0),       # mossan i vindskyddets fogar
    "Torv": (SD + "Soil/ST_Soil_01_1m", (.27, .34, .13), 2, 1.3, 0),
    "SotSten": (SD + "Stone/Granite_01", (.19, .18, .17), 2, 1.25, 0),
    "SotJarn": (SD + "Metal/ST_Metal_Hammer_01", (.030, .029, .028), 9, 1.5, .1),
    "Aska": (SD + "Soil/ST_Soil_01_1m", (.40, .39, .38), 4, 1.4, 0),
    "Kol": (SD + "Wood/ST_WoodPlain_Rough_01", (.050, .046, .043), 2, 1.3, 0),
    "BryggPale": (SD + "Wood/ST_WoodPlain_Rough_01", (.27, .23, .18), 1, 1.1, 0),
    "AlgPale": (SD + "Wood/ST_WoodPlain_Rough_01", (.075, .100, .045), 1, .8, 0),              # blött och algigt vid vattnet
    "BojVit": (SD + "Metal/ST_Metal_Hammer_01", (.42, .41, .36), 9, 1.4, 0),
    "BojRod": (SD + "Metal/ST_Metal_Hammer_01", (.29, .050, .026), 9, 1.4, 0),
    "BojGlas": (SD + "Metal/ST_Metal_Hammer_01", (.055, .125, .085), 9, .35, 0),
    "AnkarJarn": (SD + "Metal/ST_Metal_Hammer_01", (.050, .050, .049), 4, 1.5, .1),
    "Rep": (SD + "Wood/ST_WoodPlain_Rough_01", (.33, .27, .175), 3, 1.3, 0),
    "Kork": (SD + "Wood/ST_WoodPlain_Rough_01", (.34, .235, .135), 3, 1.3, 0),
})
MAT.update({                                                                 # residens_delar.py (Residensstadens torg)
    "LindBark": ("Assets/Vegetation/_Barks/bark_tilia_cordata", (.84, .80, .80), 2, 1., 0),
    "ResGranit": (SD + "Stone/Granite_01", (.50, .485, .46), 2, 1.1, 0),                    # grå, huggen granit: steg och fontän
    "ResGranitMork": (SD + "Stone/Granite_01", (.20, .197, .19), 2, 1.1, 0),
    "ResGranitRod": (SD + "Stone/Granite_01", (.52, .33, .26), 2, 1., 0),                   # rödbrun: bänkar och stenarna i fontänen
    "ResGranitVat": (SD + "Stone/Granite_01", (.15, .148, .135), 2, .6, 0),
    "ResBetong": (SD + "Concrete/ST_Concrete_Clean_01", (.56, .545, .505), 1, 1.05, 0),
    "ResVit": (SD + "Metal/ST_Metal_Hammer_01", (.40, .375, .315), 9, 1.35, 0),            # kioskernas gamla linoljevita
    "ResPlat": (SD + "Metal/ST_Metal_Hammer_01", (.155, .185, .172), 2, 1.5, .10),            # tak av åldrad plåt
    "ResRuta": (SD + "Metal/ST_Metal_Hammer_01", (.030, .036, .038), 9, .35, .05),            # mörka fönster
})
GOLV = ("ResBage", "ResRod", "ResMork")                                    # residens_tex.py: egna stentexturer, fläckkartan ligger på UV set 2
# Växtmaterialen ärver av spelets egna lövmaterial (genomsläppt ljus, vind). Se NOTES.md, Vind i växter.
# namn: (spelets .emat eller None, egna rader). Grundformen står stilla vid roten oavsett höjd och fladdrar efter vertexfärgens röda kanal.
_K = "Assets/Clutter/Vegetation/Plant/"
LINDFARG = "0.564 0.462 0.648"                                                 # samma ljushet som bladen på spelets egen lind; ljuset ska gå genom bladen (NTC-kartan), inte komma från en ljus färg: den blev vitgrå i lyktljuset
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
    "VxSyren": (None, """ Color 1.62 1.72 1.45 1
 SpecularIBL 0.25 0.27 0.2 1
 SpecularMul 0.4
 RoughnessScale 1.1
 BCRMap "@Assets/Vegetation/_Polyplanes/polyplane_tilia_cordata_BCR.edds"
 OpacityMap "@Assets/Vegetation/_Polyplanes/polyplane_tilia_cordata_A.edds"
 NTCMap "@Assets/Vegetation/_Polyplanes/polyplane_tilia_cordata_NTC.edds"
 ThicknessScale 0.7
 SSSIndirectionIntensity 0.9
 SSSColor 0.392 0.392 0.392 1
 SSSColorMultiply 1
"""),
    "VxNat": (None, """ Color 0.50 0.47 0.37 1
 SpecularMul 0.3
 RoughnessScale 1.2
 BCRMap "@Assets/Props/Naval/FishingGear_01/Data/FishingNet_01_BCR.edds"
 OpacityMap "@Assets/Props/Naval/FishingGear_01/Data/FishingNet_01_A.edds"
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
    "VxAvenbok": (None, """ Color 1.05 1.12 0.80 1
 SpecularIBL 0.25 0.27 0.2 1
 SpecularMul 0.4
 RoughnessScale 1.1
 BCRMap "@Assets/Vegetation/_Polyplanes/polyplane_carpinus_betulus_BCR.edds"
 OpacityMap "@Assets/Vegetation/_Polyplanes/polyplane_carpinus_betulus_A.edds"
 NTCMap "@Assets/Vegetation/_Polyplanes/polyplane_carpinus_betulus_NTC.edds"
 ThicknessScale 0.7
 SSSIndirectionIntensity 0.9
 SSSColor 0.392 0.392 0.392 1
 SSSColorMultiply 1
"""),
    "VxAvenTorr": (None, """ Color 1.25 0.80 0.42 1
 SpecularIBL 0.25 0.27 0.2 1
 SpecularMul 0.4
 RoughnessScale 1.1
 BCRMap "@Assets/Vegetation/_Polyplanes/polyplane_carpinus_betulus_BCR.edds"
 OpacityMap "@Assets/Vegetation/_Polyplanes/polyplane_carpinus_betulus_A.edds"
 NTCMap "@Assets/Vegetation/_Polyplanes/polyplane_carpinus_betulus_NTC.edds"
 ThicknessScale 0.7
 SSSIndirectionIntensity 0.9
 SSSColor 0.392 0.392 0.392 1
 SSSColorMultiply 1
"""),
    "VxVass": (None, """ SpecularIBL 0.4 0.42 0.32 1
 SpecularMul 0.4
 RoughnessScale 1.1
 BCRMap "@Assets/Vegetation/_Polyplanes/polyplane_phragmites_australis_BCR.edds"
 OpacityMap "@Assets/Vegetation/_Polyplanes/polyplane_phragmites_australis_A.edds"
 NTCMap "@Assets/Vegetation/_Polyplanes/polyplane_phragmites_australis_NTC.edds"
 ThicknessScale 0.4
 SSSIndirectionIntensity 0.9
 SSSColor 0.157 0.157 0.157 1
 SSSColorMultiply 1
"""),
    "VxGras": ("Assets/Clutter/Vegetation/Grass/Arrhenatherum_elatius/Data/c_Arrhenatherum_elatius_polyplane.emat", " Color 1.15 1.2 0.95 1\n CastShadow 1\n"),
    **{b: (None, f""" Color { {"Syren": "0.2222 0.2342 0.1829", "Blom4": "0.2039 0.1942 0.1709"}.get(b, "0.75 0.75 0.75")} 1
 SpecularMul {.12 if b in ("Blom4", "Syren") else .4}
 RoughnessScale {1.4 if b in ("Blom4", "Syren") else 1}
 BCRMap "#{b}_BCR"
 OpacityMap "#{b}_A"
 ThicknessScale 0.4
 SSSIndirectionIntensity 0.6
 SSSColor 0.35 0.35 0.35 1
 SSSColorMultiply 1
""") for b in ("Blom", "Blom3", "Blom4", "Syren")},
    **{b: (None, f""" Color {f} 1
 SpecularIBL 0.25 0.27 0.2 1
 SpecularMul {.12 if b == "LindLov" else .4}
 RoughnessScale {1.4 if b == "LindLov" else 1.1}
 BCRMap "#LindLov_BCR"
 OpacityMap "#LindLov_A"
 NTCMap "@Assets/Vegetation/_Polyplanes/polyplane_tilia_cordata_NTC.edds"
 NormalPower 1
 ThicknessScale {.35 if b == "LindLov" else .7}
 SSSIndirectionIntensity {.9 if b == "LindLov" else .3}
 SSSColor {"1 1 1" if b == "LindLov" else "0.667 0.667 0.667"} 1
 SSSColorMultiply 1
""") for b, f in (("LindLov", LINDFARG), ("LindInne", "0.1853 0.1444 0.1694"))},
}
# (WindStiffness, WindLocalBranchLength). WindStiffness 0 stänger av all rörelse. Upphöjda växter: nästan ingen böjning, bara fladder. Växter i marken ("Mark"): böjer sig från roten som gräset.
STYV = {"": (.005, .12), "Mark": (.12, .02)}
BAKAT = ("AlgBrons", "AlgBerg", "Dala", "Runsten", "GardSnitt", "GrundBrons", "GrundBerg", "TantBrons", "TantBerg", "SvardBrons", "SvardBerg", "SvardHBerg", "TorgVara", "ByVara")                          # egna texturer BCR + NMO
