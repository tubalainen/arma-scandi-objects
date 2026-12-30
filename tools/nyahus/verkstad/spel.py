"""Verkstädernas spelfiler: Lillberga Bil & Däck, dess däckhotell och Storängens Mekaniska, på spelets tre verkstäder. Masklagren är mätta med lager.py."""
import re
import plan
PRE, A, P = "Verk", "Assets/Structures/Houses/Nordic/Verk", "Prefabs/Structures/Houses/Nordic/Verk"
K, D1, D2 = "Prefabs/Structures/Industrial/Houses/", "Assets/Structures/Industrial/Houses/Workshop_01/Data/", "Assets/Structures/Industrial/Houses/Workshop_02/Data/"
HUS = {"m": ("SO_Verkstad_01", "Workshop_01/Workshop_01_Main", "_Ruin", "5D7AD095C7B87B9E", ((-6.28, -2.36, -3.78), (6.08, 4.19, 3.99))),
       "g": ("SO_Verkstad_02", "Workshop_01/Workshop_01_Garage", "_Ruin", "5D7AD095F24AAD04", ((-4.02, -2.36, -2.96), (4.47, 4.21, 3.01))),
       "w": ("SO_Verkstad_03", "Workshop_02/Workshop_02", "_ruin", "5D7AD0957CDC1DDC", ((-4.47, -3, -9.27), (4.44, 6.18, 6.49)))}


def bygg(s):
    from gen import KARM, ref
    sm = s.smuts(.15, .30, (.20, .18, .15)); fil = lambda n: s.spelfiler(n + ".emat")[0]

    def lag(f, n, *rad, **mer):
        ut = {}
        for i, y, m in rad: ut.update(s.lager(i, y if "_" in y else "Verk_" + y, m, s.uv(f, i, n)))
        return {**ut, **sm, **mer}
    by = lambda y, namn: {a: s.arv(f"{A}/Data/SO_Verk_{namn}{b}.emat", fil(a), {**s.lager(1, y), **s.lager(2, y, 1.05), "MudOpacity": .2, "DirtOpacity": .15}) for a, b in (("Doors_Village_E", ""), ("Doors_Village_E_INT", "_Inne"))}
    port = {"door": s.dorrfarg("Port", fil("Garage_E_01_multi03"), "Verk_vbla", (1, 2)), "door_INT": s.dorrfarg("Port_Inne", fil("Garage_E_01_multi03_INT"), "Verk_vbla", (1, 2))}
    ind = {"Doors_Industial_A": s.dorrfarg("Dorr_Industri", fil("Doors_Industial_A"), "Verk_vbla"), "Doors_Industial_A_INT": s.dorrfarg("Dorr_Industri_Inne", fil("Doors_Industial_A_INT"), "Verk_vbla")}
    dorr = {"b": {**by("Verk_vbla", "Dorr_Bla"), **port, **ind}, "g": by("Verk_vgron", "Dorr_Gron")}; tr = s.ute("SO_Bst_btrapp_x"); trapp = {"Entry_slope_01": tr, "Entry_direct_01": tr}
    byt = lambda n: s.spelfiler_i(re.sub("_(barewood|brown)$", "", n) + ".et") if n.lower().startswith("win_") else n                                                                   # vita fönster
    fjarr = lambda far, n: s.arv(f"{A}/Data/SO_Verk_Fjarr_{n}.emat", far, {"BCRMap": f'"{s.texref("Verk_Fjarr_" + n, "BCR")}"'})
    e = lambda n, far, p: s.arv(f"{A}/Data/SO_Verkstad_{n}.emat", far, p); trasig = {"MudOpacity": .4, "DirtOpacity": .6}
    f = D1 + "Workshop_01_"; bas = e("01_Sockel", f + "base.emat", lag(f + "base.emat", 1, (1, "vsock", 1), (2, "vsock", .9))); vagg = e("01_Vagg", f + "ext_walls.emat", lag(f + "ext_walls.emat", 1, (1, "vputs", .94), (2, "vputs", .97), (3, "vputs", .97), (4, "vputs", 1)))
    inne = e("01_Inne", f + "int_walls.emat", lag(f + "int_walls.emat", 1, (1, "vgolv", 1), (2, "vgolv", .95), (3, "vinne", .95), (4, "vinne", 1))); tak = e("01_Tak", f + "ext_roof.emat", lag(f + "ext_roof.emat", 1.4, (1, "vtak", 1), (2, "vtak", 1.1), (3, "vtak", 1.2), (4, "vtak", 1)))
    rv, ri = e("01_Ruin_Vagg", f + "ext_walls_Ruin.emat", lag(f + "ext_walls_Ruin.emat", 1, (2, "vputs", .97), (3, "vputs", 1), **trasig)), e("01_Ruin_Inne", f + "int_walls_Ruin.emat", lag(f + "int_walls_Ruin.emat", 1, (2, "vgolv", 1), (3, "vinne", .95), (4, "vinne", 1), **trasig))
    g = D2 + "workshop_02_exterior.emat"; ut2 = e("03_Ute", g, {**lag(g, 1, (1, "Bst_btrapp", 1), (2, "Bst_btrapp", .9)), **lag(g, 1.3, (3, "Bst_bgalv", 1), (4, "Bst_bgalv", .95))}); h = D2 + "workshop_02_walls.emat"; v2 = e("03_Vagg", h, lag(h, 1, *((i, "Bst_btrapp", 1) for i in (1, 2, 3, 4))))
    h = D2 + "workshop02_interior.emat"; rum = {"GlobalMCRMap": f'"{s.texref("Verk_Rum", "MCR")}"'}; i2 = e("03_Inne", h, {**lag(h, 4, (1, "vinne", 1), (2, "vgolv", 1), (3, "vinne", .95), (4, "vinne", .95)), **rum})
    h = D2 + "workshop_02_EXT_Ruin.emat"; r2 = e("03_Ruin_Vagg", h, lag(h, 1, (1, "vpan", 1), (2, "vpan", .9), (3, "Bst_btrapp", 1), (4, "Bst_btrapp", .9), **trasig)); h = D2 + "workshop02_INT_Ruin.emat"; r3 = e("03_Ruin_Inne", h, {**lag(h, 1, (1, "vinne", 1), (4, "vgolv", 1), **trasig), **rum})
    mat = {"m": {"Workshop_01_base": bas, "Workshop_01_ext_walls": vagg, "Workshop_01_int_walls": inne, "Workshop_01_ext_roof": tak, "Workshop_01_ext_MLOD_E7F847CF963405BC": fjarr(D1 + "Workshop_01_ext_MLOD.emat", "M")},
           "w": {"workshop_02_exterior": ut2, "workshop_02_walls": v2, "workshop02_interior": i2, "workshop02_MLod": fjarr(D2 + "workshop02_MLod.emat", "W")}}
    mat["g"] = {**{a: b for a, b in mat["m"].items() if "MLOD" not in a}, "Workshop_01_ext_MLOD": fjarr(D1 + "Workshop_01_ext_MLOD.emat", "G")}
    rmat = {"m": {"Workshop_01_ext_walls_Ruin": rv, "Workshop_01_base_Ruin": bas, "Workshop_01_int_walls_Ruin": ri}, "g": {"Workshop_01_ext_walls_Ruin": rv, "Workshop_01_base": bas, "Workshop_01_int_walls_Ruin": ri}, "w": {"workshop02_INT_Ruin": r3, "workshop_02_Base": ut2, "workshop_02_EXT_Ruin": r2}}

    for k, (namn, sp, ru, komp, matt) in HUS.items():
        def over(n, piv, i, k=k):
            if n.startswith("Door"): return s.malad(s.hela(n), i, piv, {q: s.matref("SO_Bst_fonster_x") for q in KARM} if "_INT_" in n else dorr["g" if k == "w" else "b"])
            if n.startswith("Entry_"): return s.malad(s.hela(n), i, piv, trapp)
        F = k.upper(); bort = [b + "*" for b in plan.BORT[k] if "@" not in b]; plats = [b.split("@") for b in plan.BORT[k] if "@" in b]
        ruin = s.ruin(namn, K + sp.replace("/", "/Dst/") + ru + ".et", rmat[k]); kids = s.delar([n for n in (f"Fasad_{F}", f"Slit_{F}") if n in s.INFO]) + s.spelets_barn(K + sp + ".et", bort=["*furniture*", *bort], over=over, byt=byt)
        mobler = s.spelets_mobler(f"{K}{sp.split('/')[0]}/Furniture/{sp.split('/')[1]}_furniture_01.et", bort, borta=lambda n, p: any(n.startswith(a) and abs(p[0] - float(x)) < .1 for a, x in plats))
        lampor = "".join(s.barn(s.ljus("Ljus_Rum", 6.5), f"ljus:{k}:{i}", (q[0], q[1] - .35, q[2])) for i, q in enumerate(plan.LJUS[k]))
        s.hus(namn, K + sp + "_base.et", mat[k], komp, ruin, s.inredning(namn, mobler, lampor, plan.INNE[k], plan.PYNT[k]), kids, matt=matt)
