"""Transformatorstationernas spelfiler: putsat torn, tegeltorn, stort ställverk och ställverk med torn, på spelets tre stationer. Masklagren är mätta med lager.py."""
import re
import plan
PRE, A, P = "Nat", "Assets/Structures/Houses/Nordic/Nat", "Prefabs/Structures/Houses/Nordic/Nat"
K, KD, SD = "Prefabs/Structures/Infrastructure/Power/", "Assets/Structures/Infrastructure/Power/", "Assets/_SharedData/"
HUS = {"t": ("SO_Natstation_01", "TransformerSubstation_01/TransformerSubstation_01", "5D7AD08CDAC15A57", "ntorn", "ntakrod", "T", ((-2.0, -3, -2.29), (2.16, 10.0, 2.6))),
       "r": ("SO_Natstation_02", "TransformerSubstation_01/TransformerSubstation_01", "5D7AD08CDAC15A57", "ntegel", "ntaksvart", "R", ((-2.0, -3, -2.29), (2.16, 10.0, 2.6))),
       "s": ("SO_Stallverk_01", "TransformerStation_E_01/TransformerStation_E_01", "5D7AD08C91BD11D1", "ntegel", None, "S", ((-11.19, -6, -4.54), (12.14, 6.09, 5.45))),
       "n": ("SO_Stallverk_02", "TransformerStation_E_02/TransformerStation_E_02", "5D7AD08CFC749B66", "ntegel_gul", None, "N", ((-7.08, -4.95, -5.89), (7.14, 12.32, 6.96)))}


def bygg(s):
    from gen import YTOR, van, ref
    fr = lambda c, m=1: " ".join(f"{x * m:.4g}" for x in c) + " 1"

    lager = lambda i, y, m=1, tab=None: s.lager(i, "Bst_platsvart" if y == "platsvart" else "Nat_" + y, m, tab); sm = s.smuts
    U, E1, E2 = KD + "TransformerSubstation_01/Data/TransformerSubstation_01_", KD + "TransformerStation_E_01/Data/TransformerStation_01_", KD + "TransformerStation_E_02/Data/TransformerStation_E_02_"

    def vaggar(fil, lag, n, tegel):
        ut = {}
        for i, y, m in lag: ut.update(lager(i, y, m, s.uv(fil, i, n)))
        return {**ut, **(sm(.12, .25) if tegel else sm(.15, .30, (.22, .20, .16)))}
    dor = lambda fil, namn: s.dorrfarg(namn, fil, "Nat_ngron")
    DD = "Assets/Structures/BuildingsParts/Doors/Data/"
    gron = {"Door": dor(DD + "Door_Metal_01_multi_INT.emat", "Dorr_Plat_Inne"), "Door_INT": dor(DD + "Door_Metal_01_multi.emat", "Dorr_Plat"),
            "Doors_Industial_A": dor(DD + "Doors_Industial_A.emat", "Dorr_Industri"), "door_small_garage_e_02_EXT_COV_Metal": dor(DD + "door_garage_e_02_SMALL_EXT_COV_Metal_01.emat", "Dorr_Celle")}
    vit = {"win_office_white": s.arv(f"{A}/Data/SO_Nat_Fonster.emat", "Assets/Structures/BuildingsParts/Windows/Data/win_office_white.emat", {"DirtOpacity": .2})}
    skap = {"ElectricCabinet_Green_01": s.arv(f"{A}/Data/SO_Nat_Skap.emat", "Assets/Structures/BuildingsParts/Electrical/ElectricCabinet/Data/ElectricCabinet_Green_01.emat", {"Color_1": fr(YTOR["Nat_nskap"][1])})}

    def over(n, piv, i):
        r = next(ref(p) for p in s.kanda if p.endswith(f"/{n}.et"))
        for borj, m in (("DoorSet", gron), ("Door_Garage", gron), ("Door_Industrial", gron), ("Win_Office", vit), ("ElectricCabinet", skap), ("Transformer110kV", {}), ("TransformerStation_E_02_transformer", {})):
            if n.startswith(borj): return s.malad(r, i, piv, m)
    s.kanda = [m for f in ("TransformerSubstation_01/TransformerSubstation_01", "TransformerStation_E_01/TransformerStation_E_01", "TransformerStation_E_02/TransformerStation_E_02") for x in ("", "_Base") for m in re.findall(r'"\{\w+\}(Prefabs/[^"]+\.et)"', van(K + f + x + ".et"))]
    stolpe = lambda fil: re.search(r"^  SCR_JunctionPowerPole \{\n.*?^  \}\n", van(fil), re.S | re.M)[0]                                      # ledningsfästena, exakt som i spelet

    for k, (namn, sp, komp, vagg, tak, F, matt) in HUS.items():
        m = lambda n, far, p: s.arv(f"{A}/Data/{namn}_{n}.emat", far, p); tegel = vagg != "ntorn"
        if k in "tr":
            band = [(1, vagg, 1), (2, vagg, .93), (3, vagg if tegel else "nljus", .97), (4, vagg, .95)]
            mat = {"Walls": m("Vagg", U + "Walls.emat", vaggar(U + "Walls.emat", band, 1, tegel)), "Concrete": m("Betong", U + "Concrete.emat", {**lager(1, "nsock"), **lager(2, tak), **lager(3, "platsvart"), **lager(4, "nsock", .9), **sm(.12, .3)}),
                   "Details_exterior": m("Detaljer", U + "Details_Exterior.emat", {**lager(1, "platsvart", 1.3), **lager(2, "platsvart"), **lager(3, "ngron"), "MudOpacity": .15, "DirtOpacity": .25}),
                   "Interior": m("Inne", U + "Interior.emat", {**lager(2, "ninne"), **lager(4, "ninne", .8), "MudOpacity": .2}), "Details_interior": m("Skap", U + "Details_Interior.emat", {**lager(1, "nskap", .9), **lager(2, "nskap"), **lager(3, "nskap", .95), "MudOpacity": .15, "GlobalMCRMap": f'"{s.texref("Nat_Skap", "MCR")}"'}),
                   "MLOD": m("MLOD", U + "MLOD.emat", {"Color": fr((.80, .74, .56) if not tegel else (.62, .36, .28))})}
            rmat = {"Walls": m("Ruin_Vagg", U + "Walls_Ruin.emat", {**vaggar(U + "Walls_Ruin.emat", band[:3], 1, tegel), "MudOpacity": .4, "DirtOpacity": .6}), "Concrete": mat["Concrete"], "Details_exterior": mat["Details_exterior"]}
        elif k == "s":
            band = [(1, vagg, 1), (2, vagg, .93)]; sock = {**lager(3, "nbetong"), **lager(4, "nsock")}
            mat = {"TransformerStation_01_EXT_Walls": m("Vagg", E1 + "EXT_Walls.emat", {**vaggar(E1 + "EXT_Walls.emat", band, 1, True), **sock}), "TransformerStation_01_EXT_Details": m("Detaljer", E1 + "EXT_Details.emat", {**lager(1, "platsvart"), **lager(3, "platsvart", .9), **lager(4, "platsvart", 1.2), "DirtOpacity": .2}),
                   "TransformerStation_01_EXT_Roof": m("Tak", E1 + "EXT_Roof.emat", {**lager(4, "nsock"), "DirtOpacity": .5}), "TransformerStation_01_INT_Walls": m("Inne", E1 + "INT_Walls.emat", {**lager(2, "ninne"), **lager(3, "ninne", .97), **lager(4, "nbrost"), "MudOpacity": .25, "DirtOpacity": .45}),
                   "TransformerStation_01_EXT_MLOD": m("MLOD", E1 + "EXT_MLOD.emat", {"Color": fr((.62, .38, .30))})}
            rmat = {"TransformerStation_01_Ruin_EXT_Walls": m("Ruin_Vagg", E1 + "Ruin_EXT_Walls.emat", {**vaggar(E1 + "Ruin_EXT_Walls.emat", band, 1, True), **sock, "MudOpacity": .4, "DirtOpacity": .6})}
        else:
            band = [(1, "nljus", 1), (2, vagg, 1)]; sock = {**lager(3, "nsock"), **lager(4, "nbetong")}
            mat = {"TransformerStation_E_02_EXT_Walls": m("Vagg", E2 + "EXT_Walls.emat", {**vaggar(E2 + "EXT_Walls.emat", band, 2.5, True), **sock}), "TransformerStation_E_02_EXT_Details": m("Detaljer", E2 + "EXT_Details.emat", {**lager(1, "platsvart", 1.2), **lager(2, "platsvart"), **lager(3, "platsvart", .9), "MudOpacity": .15}),
                   "TransformerStation_E_02_EXT_Roof": m("Tak", E2 + "EXT_Roof.emat", {**lager(4, "nsock"), "DirtOpacity": .4}), "TransformerStation_E_02_INT_Walls": m("Inne", E2 + "INT_Walls.emat", {**lager(2, "ninne", .97), **lager(3, "ninne"), "MudOpacity": .25, "DirtOpacity": .4}),
                   "TransformerStation_E_02_INT_Details": m("Inne_Plat", E2 + "INT_Details.emat", {**lager(3, "ngra"), **lager(4, "ngra", .95), "MudOpacity": .3}), "TransformerStation_E_02_EXT_MLOD": m("MLOD", E2 + "EXT_MLOD.emat", {"Color": fr((.80, .72, .50))})}
            rmat = {"TransformerStation_E_02_Ruin_EXT_Walls": m("Ruin_Vagg", E2 + "Ruin_EXT_Walls.emat", {**vaggar(E2 + "Ruin_EXT_Walls.emat", [(1, "nljus", 1), (2, vagg, 1), (4, vagg, .95)], 2.5, True), "MudOpacity": .4, "DirtOpacity": .6})}
        ruin = s.ruin(namn, K + sp.split("/")[0] + "/Dst/" + sp.split("/")[1] + ("_ruin" if k == "s" else "_Ruin") + ".et", rmat)
        kids = s.delar([n for n in (f"Fasad_{F}", f"Slit_{F}") if n in s.INFO]); far = K + sp + "_Base.et"; helt = None; mobler = ""
        if k in "tr": kids += s.spelets_barn(K + sp + ".et", over=over)
        else:
            helt = s.spelets_barn(far, bort=("*furniture*",), over=over) + stolpe(K + sp + ".et")
            if k == "n": mobler = s.flytta(s.spelets_mobler(K + "TransformerStation_E_02/Furniture/TransformerStation_E_02_furniture.et", [b + "*" for b in plan.BORT[k]]), plan.FLYTT)
        lampor = "".join(s.barn(s.ljus("Ljus_Rum", 6.5), f"ljus:{k}:{i}", (q[0], q[1] - .35, q[2])) for i, q in enumerate(plan.LJUS[k]))
        inne = s.inredning(namn, mobler, lampor, plan.INNE[k], plan.PYNT[k])
        s.hus(namn, far, mat, komp, ruin, inne, kids + (helt or ""), matt=matt, helt=helt is not None)
