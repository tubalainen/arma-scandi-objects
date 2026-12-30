"""Fyrarnas spelfiler: Tärnholmen (sten, svart lanternin), Kråkskär (vit med röd kupol), Måsklippan (hög betongfyr) och Lillhällan (liten båk), på spelets fyra fyrar. Masklagren är mätta med lager.py."""
import plan
PRE, A, P = "Fyr", "Assets/Structures/Industrial/Nordic/Fyr", "Prefabs/Structures/Industrial/Nordic/Fyr"
K, D, D4 = "Prefabs/Structures/Infrastructure/Naval/Lighthouse/", "Assets/Structures/Infrastructure/Naval/Lighthouse/Data/", "Assets/Structures/Infrastructure/Naval/Lighthouse/Lighthouse_04/"
HUS = {"m": ("SO_Fyr_01", "LighthouseMedium_01/LighthouseMedium_01", "", "5DA867E665C3076A", ((-5.59, -6, -5.59), (5.59, 35.69, 5.59))),
       "s": ("SO_Fyr_02", "LighthouseSmall_01/LighthouseSmall_01", "", "5D7AD094B200541C", ((-5.05, -6.01, -5.05), (5.05, 26.45, 7.94))),
       "o": ("SO_Fyr_03", "Lighthouse_04/Lighthouse_04", "_base", "65A755116970EA89", ((-2.38, -5.78, -2.38), (2.38, 30.19, 2.38))),
       "b": ("SO_Fyr_04", "LightBeacon_01/LightBeacon_01", "", "5D7AD094A2BF2C98", ((-2.13, -3.79, -2.62), (2.11, 10.12, 2.5)))}


def bygg(s):
    from gen import ref                                   # fvit har styrkan 1,4-1,6: vitmålade torn ska skilja sig från rå betong, spelets är ännu ljusare
    sm = s.smuts(.15, .35, (.22, .20, .16)); trans = ref("Common/Materials/Default_Transparent.emat"); DD = "Assets/Structures/BuildingsParts/Doors/Data/"

    def lag(fil, n, *rad, **mer):
        """n = upprepning, så att putsens korn blir lika stort på alla fyrar."""
        ut = {}
        for i, y, m in rad: ut.update(s.lager(i, "Fyr_" + y, m, s.uv(fil, i, n)))
        return {**ut, **sm, **mer}
    rod = s.arv(f"{A}/Data/SO_Fyr_02_Plat.emat", D + "Lighthouse_Small_01_mat2.emat", {**lag(D + "Lighthouse_Small_01_mat2.emat", 1, (2, "frodm", 1), (3, "frodm", 1.05), (4, "fsten", 1)), **s.smuts(.15, .3)})
    rodi = s.arv(f"{A}/Data/SO_Fyr_02_Plat_Inne.emat", D + "Lighthouse_Small_01_mat2_INT.emat", {**lag(D + "Lighthouse_Small_01_mat2_INT.emat", 1, (2, "frodm", 1), (3, "frodm", 1.05)), **s.smuts(.15, .3)})
    batt = lambda f, n, y: {**dict.fromkeys(("lightbeacon", "color_pallete"), s.dorrfarg(n, f + ".emat", y)), "lightbeacon_INT": s.dorrfarg(n + "_Inne", f + "_INT.emat", y)}
    sma = {"Lighthouse_Small_01_mat2": rod, "Lighthouse_Small_01_mat2_INT": rodi}
    dorr = {"m": {}, "s": sma, "o": batt(D + "LightBeacon_01", "Dorr_Gron", "Fyr_fgronm"), "b": batt(D + "LightBeacon_01", "Dorr_Rod", "Fyr_frodm")}
    lucka = {"lightbeacon_01": s.dorrfarg("Lucka", next(p for p in s.spelfiler("HatchDoor_LightBeacon_01.emat")), "Fyr_frodm"), "lightbeacon_01_INT": s.dorrfarg("Lucka_Inne", next(p for p in s.spelfiler("HatchDoor_LightBeacon_01_INT.emat")), "Fyr_frodm")}
    fjarr = lambda far, n: s.arv(f"{A}/Data/SO_Fyr_Fjarr_{n}.emat", far, {"BCRMap": f'"{s.texref("Fyr_Fjarr_" + n, "BCR")}"'})

    for k, (namn, sp, bas, komp, matt) in HUS.items():
        m = lambda n, far, p: s.arv(f"{A}/Data/{namn}_{n}.emat", far, p); F = k.upper()
        if k == "m":
            v = lambda f, n: lag(D + f, n, (1, "fvit", 1.41), (2, "fvit", 1.6), (3, "fvit", 1.55), (4, "fsten", 1))
            mat = {"LighthouseMedium_01_mat0": m("Puts", D + "LighthouseMedium_01_mat0.emat", v("LighthouseMedium_01_mat0.emat", 1)), "LighthouseMedium_01_mat1": m("Plat", D + "LighthouseMedium_01_mat1.emat", {**lag(D + "LighthouseMedium_01_mat1.emat", 1, (1, "fsvartm", 1), (2, "fsvartm", 1.2)), **s.smuts(.15, .3)}),
                   "Lighthouse_Medium_01_MLOD": fjarr(D + "Lighthouse_Medium_01_MLOD.emat", F)}
            rmat = {"LighthouseMedium_01_mat0_Ruin": m("Ruin_Puts", D + "LighthouseMedium_01_mat0_Ruin.emat", {**lag(D + "LighthouseMedium_01_mat0_Ruin.emat", 2, (2, "fvit", 1.6), (3, "fvit", 1.55), (4, "fsten", 1)), "MudOpacity": .4, "DirtOpacity": .6})}
        elif k == "s":
            v = lambda f, r: lag(D + f, 1, (1, "finne", 1), (2, "fvit", 1.6), (3, "fvit", 1.55), (4, "fsten", 1), **r)
            mat = {"Lighthouse_Small_01_mat0": m("Puts", D + "Lighthouse_Small_01_mat0.emat", v("Lighthouse_Small_01_mat0.emat", {})), "Lighthouse_Small_01_mat2": rod, "Lighthouse_Small_01_MLOD": fjarr(D + "Lighthouse_Small_01_MLOD.emat", F)}
            rmat = {"Lighthouse_Small_01_mat0_Ruin": m("Ruin_Puts", D + "Lighthouse_Small_01_mat0_Ruin.emat", v("Lighthouse_Small_01_mat0_Ruin.emat", {"MudOpacity": .4, "DirtOpacity": .6}))}
        elif k == "o":
            f = D4 + "Data/Lighthouse_04.emat"; puts = lag(f, 1, (1, "fvit", 1.52), (2, "fvit", 1.6), (3, "fvit", 1.55), (4, "fsten", 1.3))
            mat = {"Lighthouse_04": m("Puts", f, puts), "Lighthouse_04_Metal_EXT": trans, "Lighthouse_04_MLOD": fjarr(D4 + "Data/Lighthouse_04_MLOD.emat", F)}                      # vår huv, vårt räcke och vår gång ersätter spelets
            rmat = {"Lighthouse_04_CD8033DDDC368CF8": m("Ruin_Puts", f, {**puts, "MudOpacity": .4, "DirtOpacity": .7})}
        else:
            f, g = D + "LightBeacon_01.emat", D + "lightbeacon_interior.emat"
            mat = {"lightbeacon_01": m("Puts", f, lag(f, .25, (1, "fvit", 1.6), (2, "fvit", 1.44), (3, "fsten", 1), (4, "fsten", .9))), "lightbeacon_interior": m("Inne", g, lag(g, .25, (1, "finne", 1), (2, "finne", .95))), "lightbeacon_Mlod": fjarr(D + "lightbeacon_Mlod.emat", F)}
            f = D + "LightBeacon_01_Ruin.emat"; rmat = {"lightbeacon_01": m("Ruin_Puts", f, {**lag(f, .25, (1, "fvit", 1.6), (2, "fvit", 1.44), (3, "fsten", 1), (4, "fsten", .9)), "MudOpacity": .4, "DirtOpacity": .6})}

        def over(n, piv, i, k=k):
            r = s.hela(n)
            if n.startswith(("DoorSet", "Door_")): return s.malad(r, i, piv, dorr[k])
            if n.startswith("HatchSet"): return s.malad(r, i, piv, lucka)
            if k == "s" and n.lower().startswith("win_"): return s.malad(r, i, piv, sma)
        ruin = s.ruin(namn, K + sp.replace("/", "/Dst/") + "_Ruin.et", rmat); far = K + sp + bas + ".et"
        kids = s.delar([n for n in (f"Fasad_{F}", f"Slit_{F}") if n in s.INFO]) + s.spelets_barn(far, bort=[b + "*" for b in plan.BORT[k]], over=over)
        lampor = "".join(s.barn(s.ljus("Ljus_Rum", 6.5), f"ljus:{k}:{i}", (q[0], q[1] - .35, q[2])) for i, q in enumerate(plan.LJUS[k]))
        mitt, st, lampa = plan.LYKTA[k]; lampor += s.barn(s.sken(f"Sken_{F}", st), f"sken:{k}", mitt) + (s.barn(s.ljus("Ljus_Lykta", 5), f"lykta:{k}", lampa) if lampa else "")
        s.hus(namn, far, mat, komp, ruin, s.inredning(namn, "", lampor, plan.INNE[k], plan.PYNT[k]), kids, matt=matt, helt=True)
