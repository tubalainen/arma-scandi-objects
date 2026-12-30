"""Stadskärnehusens spelfiler: bostadshuset i gul puts och konditorihuset i gröngrå puts, på spelets två stadshus."""
import plan
PRE, A, P = "Sta", "Assets/Structures/Houses/Nordic/Stad", "Prefabs/Structures/Houses/Nordic/Stad"
EJ = ("Rum_B", "Rum_K", "Bokhylla", "Byra", "Hatthylla", "Kakelugn", "Koksbord", "Sang", "Spis")                                                        # grundformer, varianterna används
T, S = "Prefabs/Structures/Houses/Town/House_Town_E_2I01/House_Town_E_2I01", "Prefabs/Structures/Commercial/Shops/ShopHouse_E_2l01/ShopHouse_E_2I01t"
RT, RS = "Prefabs/Structures/Houses/Town/House_Town_E_2I01/Dst/House_Town_E_2I01_Ruin.et", "Prefabs/Structures/Commercial/Shops/ShopHouse_E_2l01/Dst/Ruins/ShopHouse_E_2I01t_Ruin.et"
DT, DS = "Assets/Structures/Houses/Town/House_Town_E_2I01/Data/House_Town_E_2I01_", "Assets/Structures/Commercial/Shop/ShopHouse_E_2I01/Data/ShopHouse_E_2I01"
SD, W = "Assets/_SharedData/", "Prefabs/Structures/BuildingParts/Windows/"
PUTS = {"b": (.60, .43, .185), "k": (.41, .47, .355)}; PORT = {"b": (.050, .105, .072), "k": (.155, .072, .036)}


def bygg(s):
    from gen import R, dov, ref
    pl = SD + "Plaster/ST_Plaster_Clean_White_01"; bc, nm = f'"{ref(pl + "_BCR.edds")}"', f'"{ref(pl + "_NMO.edds")}"'
    fr = lambda c, m=1: " ".join(f"{x * m:.4g}" for x in c) + " 1"
    puts = lambda c, d=.20, n=4: {**{k: v for i, m in zip(range(1, n + 1), (.93, 1, .97, .90)) for k, v in ((f"Color_{i}", fr(c, m)), (f"BCR_{i}", bc), (f"NMO_{i}", nm), (f"Roughness_{i}", 1))}, "MudOpacity": d, "MudColor": fr(c, .62), "DirtOpacity": d}      # spelets fläckmasker ger samma puts i fyra närliggande toner
    for h, namn, bas, ruin, komp in (("b", "SO_Stadshus_01", T + "_Base.et", RT, "5D7AD09C0C0D488C"), ("k", "SO_Stadshus_02", S + "_Base.et", RS, "5D7AD09D69ED6F0E")):
        c = dov(PUTS[h], pl); so = dov((.255, .25, .235), pl); m = lambda n, far, p: s.arv(f"{A}/Data/{namn}_{n}.emat", far, p)
        TAK = {"Color_3": ".86 .52 .36 1", "MudOpacity": .55, **{k + "_1": v for k, v in (("Color", fr(dov((.42, .40, .35), pl))), ("BCR", bc), ("NMO", nm))}}
        d = (lambda n: DT + n + ".emat") if h == "b" else (lambda n: DS + f"_{n}.emat")
        mat = {**{f"House_Town_E_2I01_{n}": m(n, d(n), puts(c)) for n in ("Ext_Front", "Ext_Back", "Ext_Sides")}, "House_Town_E_2I01_Ext_Foundation": m("Ext_Foundation", d("Ext_Foundation"), puts(so, .25)), "House_Town_E_2I01_Ext_Details": m("Ext_Details", DT + "Ext_Details.emat", TAK),
               "House_Town_E_2I01_Int_Details": m("Int_Details", DT + "Int_Details.emat", {"Color_4": ".62 .58 .50 1", "BCR_4": bc}), "House_Town_E_2I01_Ext_MLOD": m("MLOD", d("Ext_MLOD"), {"Color": fr((1.0, .82, .52) if h == "b" else (.78, .92, .80))})}
        rd = (lambda n: DT + n + "_Ruin.emat") if h == "b" else (lambda n: DS + f"t_Ruin_{n}.emat")
        rmat = {(f"House_Town_E_2I01_{n}_Ruin" if h == "b" else f"ShopHouse_E_2I01t_Ruin_{n}"): m("Ruin_" + n, rd(n), puts(c, .5)) for n in (("Ext_Front", "Ext_Back", "Ext_Sides") if h == "b" else ("Ext_Back", "Ext_Sides"))}
        p = {f"Color_{i}": fr(PORT[h], q) for i, q in ((1, 1), (2, 1.6), (3, 1.1))}; vit = {**p, **{f"Color_{i}": fr((.62, .58, .50), q) for i, q in ((1, .6), (2, .75), (3, 1))}}
        port = m("Port", "Assets/Structures/BuildingsParts/Doors/Data/House_Town_E_2I02_Brown_B.emat", p); pin = m("Port_Inne", "Assets/Structures/BuildingsParts/Doors/Data/House_Town_E_2I02_Brown_B_INT.emat", {f"Color_{i}": fr(PORT[h], q) for i, q in ((1, 1.6), (2, 2.4), (3, 3))})

        def over(n, piv, i):
            if n.startswith("DoorSet_House_Town"): return s.malad(ref("Prefabs/Structures/BuildingParts/Doors/" + n + ".et"), i, piv, {"Door_E_2I02_01_Brown": port, "Door_E_2I02_01_Brown_INT": pin})
        byt = lambda n: next((q for q in R if q.startswith(W) and q.lower() == (W + n.replace("_brown", "") + ".et").lower()), n) if n.lower().startswith("win_village") and n.endswith("_brown") else n
        kids = s.spelets_barn((T if h == "b" else S + "_foodstore") + ("_Base.et" if h == "b" else ".et"), bort=("*furniture*", "SignCommercial*", "SignPub*"), over=over, byt=byt) + s.delar((f"Fasad_{h.upper()}", f"Slit_{h.upper()}"))
        lampor = "".join(s.barn(s.ljus("Ljus_Rum", 6.5), f"ljus:{h}:{i}", (q[0], q[1] - .35, q[2])) for i, q in enumerate(plan.LJUS[h]))
        if h == "k": lampor += "".join(s.barn(s.ljus("Ljus_Skylt", 2.4, (1, 2.4), "1 .72 .42", 0, 0), f"ljus:skylt:{i}", (x, 4.13, 7.535 + .42)) for i, x in enumerate((.7, 3.45)))          # svagt varmt sken på skylten, släckt på dagen
        inne = s.inredning(namn, s.spelets_mobler("Prefabs/Structures/Houses/Town/House_Town_E_2I01/Furniture/House_Town_E_2I01_furniture_01.et" if h == "b" else "Prefabs/Structures/Commercial/Shops/ShopHouse_E_2l01/Furniture/ShopHouse_E_2I01t_furniture_foodstore_01.et", (*plan.BORT[h], "SignPub*"), borta=lambda n, p: n.startswith("Faucet") and 2.9 < p[2] < 3.3 or n == "LightCeiling_01" and p[0] > 0 or h == "k" and n.startswith("LampFluorescent") and p[2] > -1), lampor, plan.INNE[h], plan.PYNT[h])
        s.hus(namn, bas, mat, komp, s.ruin(namn, ruin, rmat), inne, kids, matt=((-6.2, -5.45, -8.78), (6.26, 15.11, 8.05)))
