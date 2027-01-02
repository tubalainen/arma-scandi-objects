"""Den röda logens spelfiler, på spelets trälada. Masklagren är mätta med lager.py."""
import re
import plan
PRE, A, P = "Loge", "Assets/Structures/Houses/Nordic/Loge", "Prefabs/Structures/Houses/Nordic/Loge"
K, D = "Prefabs/Structures/Agriculture/Hayloft/Hayloft_E_01/", "Assets/Structures/Agriculture/Hayloft/Hayloft_E_01/Data/"
NAMN, MATT = "SO_Loge_01", ((-12.7, -2, -8.7), (12, 11.3, 8.7))

INNEYTOR = ("Loge_lbrun",)                                                                                 # panelens baksida syns bara inifrån, genom brädväggens springor


def bygg(s):
    from gen import EP, KARM, ref, van
    sm = s.smuts(.15, .28, (.20, .18, .15)); fil = lambda n: s.spelfiler(n + ".emat")[0]; M = "Hayloft_01_Wood_"

    def e(namn, k, lager, n=1, **mer):
        f = D + k + ".emat"; p = {}
        for i, y in lager: p.update(s.lager(i, "Loge_" + y, (1, 1.04, .97, 1.02)[i - 1], s.uv(f, i, .5 if y == "lplat" else n)))
        return s.arv(f"{A}/Data/SO_Loge_{namn}.emat", f, {**p, **sm, **mer})
    alla = lambda y, *L: [(i, y) for i in L or (1, 2, 3, 4)]; trasig = {"MudOpacity": .4, "DirtOpacity": .6}
    TAK, VP, PU, IN, GO, IB = [(1, "lsock"), *alla("lplat", 2, 3, 4)], [*alla("lrod", 1, 2), *alla("lstolpe", 3, 4)], alla("lputs"), alla("linne"), alla("lgolv", 2, 3, 4), alla("lstolpe", 1, 2)
    fjarr = s.arv(f"{A}/Data/SO_Loge_Fjarr_A.emat", D + M + "Exterior_Mlod.emat", {"Color": "1 1 1 1", "BCRMap": f'"{s.texref("Loge_Fjarr_A", "BCR")}"'})
    mat = {M + "EXT_Roof": e("Tak", M + "EXT_Roof", TAK), M + "EXT_WoodWalls": e("Panel", M + "EXT_Woodwalls", VP), M + "EXT_Walls": e("Puts", M + "EXT_Walls", PU), M + "INT_Walls": e("Inne", M + "INT_Walls", IN), M + "INT_Floor": e("Golv", M + "INT_Floor", GO), M + "INT_WoodWalls": e("Inne_Bradvagg", M + "INT_WoodWalls", IB), "Hayloft_Exterior_Mlod": fjarr}
    rmat = {M + "EXT_Roof": e("Ruin_Tak", M + "EXT_Roof_Ruin", TAK, **trasig), M + "EXT_Walls": e("Ruin_Puts", M + "EXT_Walls_Ruin", PU[1:], **trasig), M + "INT_Walls": e("Ruin_Inne", M + "INT_Walls_Ruin", IN[1:], **trasig), M + "INT_Floor": e("Ruin_Golv", M + "INT_Floor_Ruin", GO, **trasig), M + "EXT_WoodWalls": mat[M + "EXT_WoodWalls"], M + "INT_WoodWalls": mat[M + "INT_WoodWalls"]}

    rod = {}
    for a, b, k, L in (("Doors_Village_E", "Doors_Village_E", "Dorr", (1, 2)), ("Doors_Village_E_INT", "Doors_Village_E_INT", "Dorr_Inne", (1, 2)), ("door_garage_e_02_EXT_COV_Metal_04_handle", "door_garage_e_02_EXT_COV_Metal_04", "Port", (1, 2, 3)), ("door_garage_e_02_EXT_COV_Metal_04_handle_INT", "door_garage_e_02_EXT_COV_Metal_04_INT", "Port_Inne", (1, 2, 3)), ("Hayloft_Woodgate", "Door_Hayloft_Woodgate", "Grind", (1, 2)), ("Hayloft_Woodgate_INT", "Door_Hayloft_Woodgate_INT", "Grind_Inne", (1, 2))):
        rod[a] = s.dorrfarg(k, fil(b), "Loge_lrod", L, farg=not k.startswith("Port"))
    rod["Assets/Structures/BuildingsParts/Doors/Data/Doors_Village_E"] = rod["Doors_Village_E"]; karm = {q: s.matref("SO_Bst_fonster_x") for q in KARM}; tr = s.ute("SO_Bst_btrapp_x"); trapp = {"Entry_slope_01": tr, "Entry_direct_01": tr}

    def over(n, piv, i):
        if n.startswith("Door"): return s.malad(s.hela(n), i, piv, karm if "_INT_" in n else rod)
        if n.startswith("Entry_"): return s.malad(s.hela(n), i, piv, trapp)
    byt = lambda n: s.spelfiler_i(re.sub("_brown$", "", n) + ".et") if n.lower().startswith("win_") else n
    ruin = s.ruin(NAMN, K + "Dst/Hayloft_E_01_wood_Ruin.et", rmat); far = K + "Hayloft_E_01_wood.et"
    kids = s.delar([n for n in ("Fasad_A", "Golv_A", "Slit_A") if n in s.INFO]) + s.spelets_barn(far, bort=["*furniture*"], over=over, byt=byt)
    mobler = s.spelets_mobler(K + "Furniture/Hayloft_E_01_wood_furniture_01.et", [b + "*" for b in plan.BORT])
    def hoj(m): return f"{m[1]}{float(m[2]) + plan.GOLV:.6g}{m[3]}" if float(m[2]) < 2.4 else m[0]                                            # allt på bottenvåningen upp på vår betongplatta, loftet ligger kvar
    mobler, n = re.subn(r"(?m)^( {3,4}coords \S+ )(\S+)( \S+)$", hoj, mobler); print("höjda möbler", n); assert n > 50, n; inne = s.inredning(NAMN, mobler)

    # Spelets bas är plåtladan: trämodellen, ljuden och raset står i prefaben själv, så huvudet kopieras. Trapporna ligger där både som fack och som barn; barnen räcker.
    h = van(far); h = h[:re.search(r"^ \{\n", h, re.M).start()]; h, a = re.subn(r"^  BaseSlotComponent .*?^  \}\n", "", h, flags=re.S | re.M); h, b = re.subn(r'(^  MeshObject "[^"]+" \{\n   Object "[^"]+"\n)', lambda m: m[1] + s.assigns(mat, "hus:" + NAMN), h, flags=re.M); h, c = re.subn(r'(SCR_TimedPrefab Prefab_Ruins_01 \{\n     m_sRuinsPrefab )"[^"]+"', lambda m: f'{m[1]}"{ruin}"', h); assert (a, b, c) == (4, 1, 1), (a, b, c)
    s.MATT[NAMN] = MATT; s.ut(f"{P}/{NAMN}.et", h + f' {{\n{kids}  GenericEntity : "{inne}" {{\n   ID "{s.gid("ent:inne:" + NAMN)}"\n   coords 0 0 0\n  }}\n }}\n}}\n')
