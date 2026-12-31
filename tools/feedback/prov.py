"""Vad provet för ärende 53 sätter ut och fotograferar. Husens egna koordinater, framsidan mot +z. Se run_wb.py och SO_ForskProv.c."""
SPELET = {"Affisch_spel": "{B653EB7C7BEA285D}Prefabs/Props/Commercial/Posters/PosterSingle_A1_Moto_V2.et", "Bord_duk": "{53506DCB398C7EBE}Prefabs/Props/Furniture/Table_01.et", "Bord_tra": "{2CD0BA0D32115DD2}Prefabs/Props/Furniture/TableKitchen_01.et",
          "Dorr_stal": "{EA47C7B9C65402F8}Prefabs/Structures/BuildingParts/Doors/DoorSet_Metal_02_L_INT_COV_B.et", "Dorr_tra": "{66A908B66DC3277A}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_L_INT_COV_B.et"}
VARIANT = {"d_g1": ("SO_Butik_Gondol_A", "5 2 1.5 1 1 1"), "d_g2": ("SO_Butik_Gondol_A", "20 8 4 1 1 1"), "d_g3": ("SO_Butik_Gondol_A", "80 15 10 1 1"), "d_g4": ("SO_Butik_Gondol_A", "160 30 6 1 1"), "d_g5": ("SO_Butik_Gondol_A", "500 75 3")}
AFFISCH = {"Affisch_A0": "{195B9C73A17B132F}Assets/Props/Decorations/Rekvisita/Data/SO_Affisch_Norrland.emat"}
HUS = ["Station_01", "Kyrka_Landsort", "Villa60_TegelRod", "Radhus_4", "Bensinstation_Butik", "Lanthandel_01", "Korvkiosk_01", "Systembolaget_01"]
SMA = ["Telefonkiosk_01", "Busskur_Glas_01", "Gardesgard_Rak", "Lekplats_01"]


def kam(n, namn, a, b, t=2600, bild=600): return [f"{t} kam {n} {a} {b}", f"{bild} bild {namn}"]


def avstand(n, namn, mal, avst=(15, 30, 60, 100)):
    """Rakt framifrån på flera avstånd; siktlinjen hamnar i ögonhöjd."""
    x, y, z = mal; ut = []
    for d in avst: ut += kam(n, f"{namn}_{d}m", f"{x + d * .2:g} 1.9 {z + d:g}", f"{x} {y} {z}", 3200)
    return ut


n = {h: f"h{i}" for i, h in enumerate(HUS)} | {h: f"s{i}" for i, h in enumerate(SMA)}
P_UTE = [f"{n[h]} {h} 0.5 205 {24 if h in ('Station_01',) else 18}" for h in HUS] + [f"{n[h]} {h} 0.5 205 {9 if h == 'Lekplats_01' else 5}" for h in SMA]
B, C, K, S, Y, V, R, O = (n[h] for h in ("Bensinstation_Butik", "Lanthandel_01", "Korvkiosk_01", "Station_01", "Kyrka_Landsort", "Villa60_TegelRod", "Radhus_4", "Systembolaget_01"))
KL = "SO_Kyrka_Korglas_V1"
UTE = (
    kam(B, "varm", "0 2 18", "0 2 0", 9000) + avstand(B, "mack", (0, 1.6, 6)) + kam(B, "mack_korg", "2.2 1.75 2.6", "0.5 .5 5") + kam(B, "mack_fika", "-2.2 1.8 2.2", "-5 .7 4.3") + kam(B, "mack_varor", "3.5 1.7 4.6", "4.2 .9 1.2")
    + avstand(C, "cipca", (0, 1.6, 6)) + kam(C, "cipca_korg", "-5.2 1.75 4", "-7.4 .6 6.5") + kam(C, "cipca_hyllor", "9.6 1.7 3.5", "5 .9 3.9") + kam(C, "cipca_prislapp", "4.4 1.2 3.4", "4.4 .9 4.4")
    + avstand(K, "kiosk", (0, 1.5, 1)) + avstand(O, "bolag", (0, 1.6, 6), (15, 60)) + kam(O, "bolag_korg", "-6 1.75 3.4", "-8.1 .6 5.5") + kam(O, "bolag_vin", "4.5 1.7 1", "4.5 .9 0")
    + kam(S, "klocka_a", "-6 2.6 -6.3", "-3 3.18 -6") + kam(S, "klocka_b", "0 2.6 -6.3", "-3 3.18 -6") + kam(S, "station_fram", "16 4 22", "4 2 4") + kam(S, "station_perrong", "14 3 -20", "0 2 -5")
    + kam(Y, "kyrka_fram", "14 5 24", "0 5 0") + [x for a, z in (("inne", 2.6), ("ute", -2.6)) for x in (f"2600 kamdel {Y} {KL} 0 0 {z} 0 0 0", f"600 bild korglas_{a}", f"1200 kamdel {Y} {KL} 0 0 {-z / 2.6 * .9:g} 0 0 0", f"600 bild korglas_{a}_nara")]
    + [f"300 krossa {Y} Korglas_V2 1", f"300 krossa {Y} Korglas_H4 1", f"2500 kamdel {Y} {KL} 0 0 1.6 0 0 0", "600 bild korglas_trasig", f"600 kamdel {Y} {KL} 0 0 -1.6 0 0 0", "600 bild korglas_trasig_b"]
    + kam(V, "villa_fram", "10 4 18", "3 1.5 0") + kam(V, "villa_garage", "6.5 1.7 11", "6.5 .4 0") + [f"300 yta {V} garage 6.5 9 6.5 -9", f"300 gang {V} garage 6.5 -9 6.5 9"] + kam(R, "radhus_fram", "14 5 20", "3 2 0") + kam(R, "radhus_bak", "10 3 -16", "4 2 -4")
    + kam("s0", "telefon", "2 1.7 3", "0 1.2 0") + ["300 krossa s0 las 2", "300 krossa s0 lass 1"] + kam("s0", "telefon_trasig", "2 1.7 3", "0 1.2 0") + kam("s1", "busskur", "2.5 1.7 4.5", "0 1.2 0") + ["300 krossa s1 las 2"] + kam("s1", "busskur_trasig", "2.5 1.7 4.5", "0 1.2 0")
    + kam("s2", "gard", "3 1.6 3", "0 .6 0") + kam("s3", "gungor", "-3.6 1.6 4", "-3.6 1 -1.2") + kam("s3", "lekplats", "9 3.5 10", "0 1 0")
    + [f"300 skottalla {h} DORR" for h in (R, V, S, B)] + [f"300 skottalla {h} Table 1" for h in (R, V)] + [f"300 dorrar {V} stangd -9", f"3500 dorrar {V} oppnar 1"] + kam(V, "villa_garage_oppen", "9 2.2 11", "6.5 .4 3") + kam(V, "villa_garage_nara", "3 1.2 7.5", "6.5 .05 4.7")
    + ["14000 tid 23"] + kam(B, "natt_mack", "3 1.9 20", "0 1.6 6") + kam(Y, "natt_kyrka", "14 5 24", "0 5 0"))
LOD = kam("g1", "varm", "0 1.6 4", "0 .8 0", 6000) + [x for g in range(1, 6) for d in (5, 10, 15, 30, 60, 100) for x in kam(f"g{g}", f"g{g}_{d}m", f"0 1.6 {d}", "0 .8 0", 1500, 500)]
# omtaget: garagegolvet utan gräs, radhusens och stationens nya innerdörrar i trä, spelets egna dörrar som jämförelse
DORR = (kam("h0", "varm", "10 4 18", "3 1.5 0", 9000) + ["300 dorrar h0 stangd -9", "3500 dorrar h0 oppnar 1"] + kam("h0", "garage_oppen", "9 2.2 11", "6.5 .4 3") + kam("h0", "garage_nara", "3 1.2 7.5", "6.5 .05 4.7") + kam("h0", "garage_inne", "8.6 1.7 -3", "5.4 0 4")
        + ["300 skottalla h1 DORR", "300 skottalla h2 DORR", "300 dorrar h1 stangd -9", "300 dorrar h2 stangd -9"] + [x for h, m in (("h1", "radhus"), ("h2", "station")) for x in
           (f"2600 kamdel {h} SO_Innerdorr_Tra 0.46 1.3 1.9 0.46 1 0", f"600 bild {m}_dorr_a", f"1500 kamdel {h} SO_Innerdorr_Tra 0.46 1.3 -1.9 0.46 1 0", f"600 bild {m}_dorr_b", f"1500 kamdel {h} SO_Innerdorr_Tra 0.6 1.35 0.7 0.82 1 0", f"600 bild {m}_handtag",
            f"3500 dorrar {h} oppnar 1", f"1500 kamdel {h} SO_Innerdorr_Tra 0.46 1.3 1.6 0.2 1 0", f"600 bild {m}_oppen")])
MP = ["Kyrka_Landsort", "Villa60_TegelRod", "Fabrik", "Polishus_SE", "Bensinstation_Butik", "Radhus_4", "Station_01", "Bensinstation_Mackapar"]
import os  # noqa: E402
MP = os.environ["MP_HUS"].split(",") if os.environ.get("MP_HUS") else MP             # högst sex hus ryms på provplatsen
# riktiga kulor: vår dörr mot spelets dörrar i trä och stål, spelets bord med och utan duk (duken är spelets egen), ett skott utan hinder som kontroll
SKJUT_D = ["d_SO_Radhus_Innerdorr", "d_SO_Radhus_Innerdorr_H", "d_SO_Station_Innerdorr", "v_Dorr_tra", "v_Dorr_stal"]; SKJUT_B = ["v_Bord_duk", "v_Bord_tra"]
SKJUT = ([f"700 skjut b0 fritt 3 .35 0 3 1.4 0"] + [f"700 skjut t{i} {n} {x} 1.2 3 {x} 1.2 -.5" for i, n in enumerate(SKJUT_D) for x in ("-.1", ".1")]
         + [f"700 skjut b{i} {n}_{v} {s}" for i, n in enumerate(SKJUT_B) for v, s in (("rakt_a", ".2 .35 0 .2 1.4 0"), ("rakt_b", "-.25 .35 .1 -.25 1.4 .1"), ("snett", "0 .3 .3 0 1.4 -.5"), ("fran_ovan", ".2 2 0 .2 .5 0"), ("fran_ovan_snett", "0 1.7 -1.2 0 .45 .1"))]
         + [f"300 skottalla b{i} Table 1" for i in range(2)] + kam("b0", "bord_duk", "1.6 1.7 1.8", "0 .7 0") + kam("b1", "bord_tra", "1.6 1.7 1.8", "0 .7 0"))
LANGT = [x for d in (5, 15, 30) for x in kam("t0", f"dorr_{d}m", f"0 1.6 {d}", "0 1 0", 1500, 500)]
# ägarens och testspelarens vinklar: macken, badrummen, vardagsrummet, godsmagasinets trappa (en figur går den)
NARA = (kam("m0", "varm", "0 1.8 11", "0 1.5 5", 9000)
        + kam("m0", "gangbana", "4 1.75 10", "0 .1 6") + kam("m0", "gangbana_nara", "-2.5 1.7 8", "-4.5 .1 5.8") + kam("m0", "stupror_gavel", "-9 1.3 6.1", "-7.6 .5 4.7") + kam("m0", "stupror_gavel_b", "9 1.3 6.1", "7.6 .5 4.7")
        + kam("m0", "stupror_lager", "3 1.7 -8", "4.2 .8 -5.5") + kam("m0", "stupror_hornet", "-5.4 1.5 -7.6", "-7 .5 -5.5")
        + ["200 kamdel m0 SO_Bensin_Skarmtak 7.9 1.6 1.9 6.15 .9 0", "2600 kamdel m0 SO_Bensin_Skarmtak 7.9 1.6 1.9 6.15 .9 0", "600 bild pelarfot", "2600 kamdel m0 SO_Bensin_Skarmtak 4.6 1.4 -1.5 6.15 .9 0", "600 bild pelarfot_b"]
        + kam("m0", "luftvatten", "-10.1 1.65 11", "-10.1 1.1 8.7") + kam("m0", "luftvatten_b", "-12 1.65 7", "-10.1 1.1 8.7") + kam("m0", "fika", "-2.2 1.8 2.2", "-5 .7 4.3")
        + kam("m0", "handfat_mack", "-5.7 1.75 -3.4", "-7.2 1.0 -3.95")
        + [x for d, cx, cz in (("4m", 3.4, -4.7), ("2m", 5.4, -4.2), ("1m", 6.2, -3.6)) for x in kam("m0", f"aff_lager_{d}", f"{cx} 1.75 {cz}", "7.2 1.65 -3.6", 1200, 5000) + [f"600 bild aff_lager_{d}_sen"]] + kam("m0", "aff_timmer", "5.6 1.75 -4", "5.6 1.7 -1.97")
        + [x for d in (1, 2, 4, 8) for i in range(3) for x in kam(f"a{i}", f"aff{i}_{d}m", f"0 .2 {d}", "0 .2 0", 1200, 4000 if d in (2, 4) else 600) + ([f"600 bild aff{i}_{d}m_sen"] if d in (2, 4) else [])]
        + [x for h, m in (("h1", "radhus"), ("h2", "station")) for x in (f"2600 kamdel {h} Sink_01 .5 1.8 1.5 0 1 0", f"600 bild handfat_{m}")]
        + kam("h1", "vardagsrum", "-6 1.95 -4", "-3 1.1 -.4") + kam("h1", "vardagsrum_b", "-4.4 1.95 -3.9", "-.8 1.2 .3") + kam("h1", "gitarr", "-4.6 1.7 -1.9", "-4.1 1 -.4") + kam("h1", "lampa", "-3.6 1.95 -4.2", "-2.1 2.3 -2.6") + kam("h1", "trappa", "-1.9 1.95 -1.2", "-.6 1.4 1.6")
        + kam("h2", "magasin", "-9.5 1.8 9", "-12.5 .6 4.4") + ["300 dorrar h2 oppnar 1"] + kam("h2", "magasin_oppen", "-15 1.8 8", "-12.5 .8 4", 3500)
        + ["300 yta h2 magasin -12.5 7 -12.5 3 2", "300 folk h2 magasin_upp -12.5 .1 7.2 -12.5 .55 2", "300 folk h2 magasin_ner -11.9 .6 2 -11.9 .1 7.2", "300 folk h2 entre_upp -.78 .1 8.6 -.78 .55 3", "2500 kam h2 -9 1.8 8 -12.5 .8 4.4", "300 bild folk_a", "1500 bild folk_b", "1500 bild folk_c", "11000 tid 14.5"])
HUSPROV = ["h0 Villa60_TegelRod 0.5 205 18", "h1 Radhus_4 0.5 205 18", "h2 Station_01 0.5 205 24"]
# omtag 2026-12-31: garaget på plan mark, borden på asfalt, spelets dörrar som jämförelse, gitarrerna, en figur i taget i magasinets trappa
REST = (kam("h0", "varm", "10 4 18", "3 1.5 0", 9000) + ["300 yta h0 garage 6.5 9 6.5 -9", "300 dorrar h0 oppnar 1"] + kam("h0", "garage_oppen", "9 2.2 11", "6.5 .4 3", 3500) + kam("h0", "garage_troskel", "6.5 1.7 8", "6.5 0 3") + kam("h0", "garage_inne", "8.6 1.7 -3", "5.4 0 4") + ["600 bild garage_inne_2"]
        + kam("h1", "gitarr_radhus", "-3.2 1.9 -2.4", "-4.1 .9 -.4") + kam("h2", "gitarr_station", "6.9 5.6 -1.8", "8.6 4.7 -2.95") + kam("h3", "gitarr_sjobod", "-.3 4.5 1.6", "-1 3.8 3.2")
        + [x.replace("b0", "m30").replace("b1", "m31") for x in SKJUT] + ["300 dorrar h2 oppnar 1", "2500 kam h2 -9 1.8 8 -12.5 .8 4.4", "300 folk h2 magasin_ner -12.5 .6 1.5 -12.5 .1 9.5", "1500 bild ner_a", "1500 bild ner_b", "5000 folk h2 magasin_upp -12.5 .1 7.2 -12.5 .55 1.5", "1500 bild upp_a", "1500 bild upp_b", "11000 tid 14.5"])
# skolan: hela rum i spelets ljus, dörrarna, slitaget på håll, flytten och rivningen
SK = [("klass", "-20.6 6.05 1.7", "-25 5.2 4.2"), ("klass_tavla", "-20.2 6 4.4", "-26 5.4 2.4"), ("klass_v0", "18.9 2.6 1.7", "14 1.7 4.2"), ("stor_v0", "22.3 2.6 -1.9", "14 1.5 -5"), ("stor_v1", "13.7 6 -1.9", "22 4.9 -5.5"), ("nosal", "22.3 9.45 -1.9", "14 8.4 -5"), ("matsal", "3.8 2.6 1.6", "9 1.5 4.4"),
      ("servering", "2.9 2.6 1.7", ".5 1.5 4.3"), ("bibliotek", "-1 6.05 1.7", "-5.5 5.2 4.2"), ("slojd", "5.9 9.5 1.7", "1.2 8.5 4.3"), ("textil", "7.3 9.5 1.6", "12.5 8.5 4.4"), ("bildsal", "-5.9 9.5 1.6", "-1 8.4 4.4"), ("musik", "-7.1 9.5 1.7", "-12.5 8.5 4"), ("korridor_v1", "-9 6.05 -.1", "-20 5.3 .1"), ("korridor_v0", "9 2.6 -.1", "-10 1.9 0"),
      ("korridor_langt", "25.5 6.05 -.1", "-10 4.9 0"), ("bank_nara", "-22.6 5.6 3.2", "-23.4 5 4.2"), ("vagg_nara", "-23 5.5 2.6", "-23 4.9 1.24"), ("strombrytare", "-21.4 5.8 2.6", "-20.9 5.5 1.24"), ("dorr_klass", "-22.9 5.9 4.2", "-21.1 5.35 1.24"), ("dorr_korridor", "-19.6 6 -.9", "-21.2 5.3 1.1"), ("dorr_klass_b", "-22.96 5.92 4.17", "-21.1 5.35 1.24"), ("skap", "10.8 9.3 4.3", "12 8.8 2"), ("klotter_textil", "10.3 9.5 3.6", "13 9.1 3.98")]
SKOLA = (kam("k0", "varm", "0 6 40", "0 5 0", 9000) + ["300 lista k0 start", "300 dorrar k0 stangd -9"] + [x for n_, a, b in SK for x in kam("k0", n_, a, b)] + ["300 dorrar k0 oppnar 1"] + kam("k0", "korridor_oppna", "-9 6.05 -.1", "-20 5.3 .1", 3500) + kam("k0", "klass_oppen", "-24.5 6.05 4.4", "-20.6 5.4 1.4") + kam("k0", "dorr_oppen", "-18.9 5.95 -1", "-20.8 5.3 -.2") + kam("k0", "dorr_oppen_b", "-18.97 5.97 -1.03", "-20.8 5.3 -.2", 900) + ["300 dorrar k0 oppen -9"]
         + ["300 folk k0 korridor_v1 -25 4.4 -.1 -14 4.4 -.1", "300 folk k0 klassdorr_v1 -21.06 4.4 -.3 -21.06 4.4 2.1", "300 folk k0 stordorr_v0 18.21 .98 0 18.21 .98 -3", "300 folk k0 matsalsdorr 5.12 .98 -.3 5.12 .98 2.1", "300 folk k0 slojddorr 5.12 7.83 -.3 5.12 7.83 2.1"]
         + kam("k0", "flimmer_a", "-9 6.05 -.1", "-20 5.3 .1", 16000) + kam("k0", "flimmer_b", "-9.07 6.07 -.13", "-20 5.3 .1", 900)
         + kam("k1", "uk_varm", "0 6 40", "0 5 0", 9000) + ["300 lista k1 start", "300 dorrar k1 stangd -9", "300 dorrar k1 oppnar 1"] + kam("k1", "uk_korridor", "-9 6.05 -.1", "-20 5.3 .1") + kam("k1", "uk_klass", "-20.6 6.05 1.7", "-25 5.2 4.2") + kam("k1", "uk_stor", "22.3 2.6 -1.9", "14 1.5 -5")
         + ["300 flytta k1 6 4 30"] + kam("k1", "uk_flyttad", "-9 6.05 -.1", "-20 5.3 .1", 5000) + ["300 riv k1"] + kam("k1", "uk_riven", "18 12 34", "0 4 0", 14000) + ["300 kvar k1 rivet"]
         + ["300 flytta k0 6 4 30"] + kam("k0", "flyttad", "-9 6.05 -.1", "-20 5.3 .1", 5000) + kam("k0", "flyttad_klass", "-20.6 6.05 1.7", "-25 5.2 4.2") + ["300 riv k0"] + kam("k0", "riven", "18 12 34", "0 4 0", 14000) + kam("k0", "riven_nara", "6 5 14", "0 2 0") + ["300 kvar k0 rivet", "9000 tid 14.5"])
# bara bilderna av rummen, efter en ändring av slitaget
SKOLBILD = kam("k0", "varm", "0 6 40", "0 5 0", 9000) + [x for n_, a, b in SK for x in kam("k0", n_, a, b)] + kam("k0", "matsal_bort", "9.4 2.6 4.5", "4 1.3 1.6") + kam("k0", "slojd_bort", ".6 9.5 4.5", "6 8.4 1.6") + kam("k0", "flimmer_a", "-20.6 6.05 1.7", "-25 5 3") + kam("k0", "flimmer_b", "-20.66 6.07 1.73", "-25 5 3", 900) + ["9000 tid 14.5"]
# de åtta klassrumsdörrarna på plan 1: en figur per dörr (13 m emellan), åt båda håll, tre varv med slitaget och tre utan. Först och sist samma fem figurer samtidigt som i provet där en fastnade
KD = [(-20.597, -1), (-18.636, 1), (-7.506, -1), (-5.546, 1), (5.584, -1), (7.546, 1), (18.676, -1), (20.636, 1)]
def _varv(m): return [r for v, dx in ((1, .463), (2, .463), (3, .65)) for z0, z1, h in ((-.3, 1.95, "ut"), (1.95, -.3, "in")) for j in (0, 1) for r in [f"{5000 if k == 3 else 100} folk k0 {m}_{h}{v}_d{2 * k + j + 1} {KD[2 * k + j][0] + KD[2 * k + j][1] * dx:.3f} 4.4 {z0} {KD[2 * k + j][0] + KD[2 * k + j][1] * dx:.3f} 4.4 {z1}" for k in range(4)]]
def _fem(m): return [f"{t} folk k0 {m}_{r}" for t, r in ((300, "korridor_v1 -25 4.4 -.1 -14 4.4 -.1"), (300, "klassdorr_v1 -21.06 4.4 -.3 -21.06 4.4 2.1"), (300, "stordorr_v0 18.21 .98 0 18.21 .98 -3"), (300, "matsalsdorr 5.12 .98 -.3 5.12 .98 2.1"), (12000, "slojddorr 5.12 7.83 -.3 5.12 7.83 2.1"))]
SKOLDORR = kam("k0", "varm", "0 6 40", "0 5 0", 9000) + ["300 dorrar k0 oppnar 1", "300 slitkoll k0 0"] + kam("k0", "folkdorr", "-24.5 6.05 4.4", "-20.6 5.4 1.4", 4000) + _fem("fem1") + _varv("med") + ["2000 slitkoll k0 1"] + _varv("utan") + ["2000 dorrar k0 oppen -9"] + _fem("fem2") + _fem("fem3") + ["1000 tid 14.5"]
SKOLD1 = ["9000 dorrar k0 oppnar 1"] + [f"{9500 if j == 2 else 100} folk k0 d1prov_{h}_{int(dx * 100)}_d{j + 1} {KD[j][0] + KD[j][1] * dx:.3f} 4.4 {z0} {KD[j][0] + KD[j][1] * dx:.3f} 4.4 {z1}" for dx in (.40, .463, .52, .58) for z0, z1, h in ((-.3, 1.95, "ut"), (1.95, -.3, "in")) for j in (0, 1, 2)]
STEG = {"skold1": {"plats": ["k0 Skola_Tegel 0.5 205 30"], "plan": SKOLD1}, "skoldorr": {"plats": ["k0 Skola_Tegel 0.5 205 30"], "plan": SKOLDORR}, "skolbild": {"plats": ["k0 Skola_Tegel 0.5 205 30"], "plan": SKOLBILD}, "skola": {"plats": ["k0 Skola_Tegel 0.5 205 30", "k1 Skola_Tegel_UtanKlotter 0.5 205 30"], "plan": SKOLA}, "mpskola": {"plats": ["h0 Skola_Tegel 0 0 18", "h1 Skola_Tegel_UtanKlotter 0 0 18"], "plan": []}, "rest": {"plats": HUSPROV + ["h3 Sjobod_01 0.5 205 14"] + [f"t{i} {n} 0.5 205 5" for i, n in enumerate(SKJUT_D)] + [f"m{30 + i} {n} 0.5 205 5" for i, n in enumerate(SKJUT_B)], "plan": REST}, "nara": {"plats": HUSPROV[1:] + ["m0 Bensinstation_Mackapar 0.5 205 30", "a0 d_SO_Affisch_Norrland 0.5 205 5", "a1 Affisch_spel 0.5 205 5", "a2 Affisch_A0 0.5 205 5"], "plan": NARA}, "dorr": {"plats": ["h0 Villa60_TegelRod 0.5 205 18", "h1 Radhus_4 0.5 205 18", "h2 Station_01 0.5 205 24"] + [f"t{i} {n} 0.5 205 5" for i, n in enumerate(SKJUT_D)] + [f"b{i} {n} 0.5 205 5" for i, n in enumerate(SKJUT_B)], "plan": DORR + LANGT + SKJUT}, "mp": {"plats": [f"h{i} {h} 0 0 18" for i, h in enumerate(MP)], "plan": []}, "ute": {"plats": P_UTE, "plan": UTE}, "lod": {"plats": [f"g{i} d_g{i} 0 30 3" for i in range(1, 6)], "plan": LOD}}
