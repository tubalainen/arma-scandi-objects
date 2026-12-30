"""Vad provet för ärende 53 sätter ut och fotograferar. Husens egna koordinater, framsidan mot +z. Se run_wb.py och SO_ForskProv.c."""
SPELET = {"Bord_duk": "{53506DCB398C7EBE}Prefabs/Props/Furniture/Table_01.et", "Bord_tra": "{2CD0BA0D32115DD2}Prefabs/Props/Furniture/TableKitchen_01.et",
          "Dorr_stal": "{EA47C7B9C65402F8}Prefabs/Structures/BuildingParts/Doors/DoorSet_Metal_02_L_INT_COV_B.et", "Dorr_tra": "{66A908B66DC3277A}Prefabs/Structures/BuildingParts/Doors/DoorSet_Village_E_01_L_INT_COV_B.et"}
VARIANT = {"d_g1": ("SO_Butik_Gondol_A", "5 2 1.5 1 1 1"), "d_g2": ("SO_Butik_Gondol_A", "20 8 4 1 1 1"), "d_g3": ("SO_Butik_Gondol_A", "80 15 10 1 1"), "d_g4": ("SO_Butik_Gondol_A", "160 30 6 1 1"), "d_g5": ("SO_Butik_Gondol_A", "500 75 3")}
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
MP = ["Kyrka_Landsort", "Villa60_TegelRod", "Fabrik", "Polishus_SE", "Bensinstation_Butik", "Radhus_4", "Station_01"]
# riktiga kulor: vår dörr mot spelets dörrar i trä och stål, spelets bord med och utan duk (duken är spelets egen), ett skott utan hinder som kontroll
SKJUT_D = ["d_SO_Radhus_Innerdorr", "d_SO_Radhus_Innerdorr_H", "d_SO_Station_Innerdorr", "Dorr_tra", "Dorr_stal"]; SKJUT_B = ["Bord_duk", "Bord_tra"]
SKJUT = ([f"700 skjut b0 fritt 3 .35 0 3 1.4 0"] + [f"700 skjut t{i} {n} {x} 1.2 3 {x} 1.2 -.5" for i, n in enumerate(SKJUT_D) for x in ("-.1", ".1")]
         + [f"700 skjut b{i} {n}_{v} {s}" for i, n in enumerate(SKJUT_B) for v, s in (("rakt_a", ".2 .35 0 .2 1.4 0"), ("rakt_b", "-.25 .35 .1 -.25 1.4 .1"), ("snett", "0 .3 .3 0 1.4 -.5"), ("fran_ovan", ".2 2 0 .2 .5 0"), ("fran_ovan_snett", "0 1.7 -1.2 0 .45 .1"))]
         + [f"300 skottalla b{i} Table 1" for i in range(2)] + kam("b0", "bord_duk", "1.6 1.7 1.8", "0 .7 0") + kam("b1", "bord_tra", "1.6 1.7 1.8", "0 .7 0"))
LANGT = [x for d in (5, 15, 30) for x in kam("t0", f"dorr_{d}m", f"0 1.6 {d}", "0 1 0", 1500, 500)]
STEG = {"dorr": {"plats": ["h0 Villa60_TegelRod 0.5 205 18", "h1 Radhus_4 0.5 205 18", "h2 Station_01 0.5 205 24"] + [f"t{i} {n} 0.5 205 5" for i, n in enumerate(SKJUT_D)] + [f"b{i} {n} 0.5 205 5" for i, n in enumerate(SKJUT_B)], "plan": DORR + LANGT + SKJUT}, "mp": {"plats": [f"h{i} {h} 0 0 18" for i, h in enumerate(MP)], "plan": []}, "ute": {"plats": P_UTE, "plan": UTE}, "lod": {"plats": [f"g{i} d_g{i} 0 30 3" for i in range(1, 6)], "plan": LOD}}
