r"""De sex husen som data: mått, öppningar, mellanväggar, fasad och inredningsplan. Läses av modell.py (Blender) och gen.py.

Enfusion: x öster, y upp, z norr. Framsidan är -z. Speglade hus räknas ut här, så allt nedströms ser färdiga lägen."""
F0, T, TP, BURY = 0.16, 0.30, 0.12, 1.0
ASSET = "Assets/Structures/Services/Nordic/Statligt"
PREFAB = "Prefabs/Structures/Services/Nordic"

HUS = {
    "SO_Systembolaget_01": dict(typ="butik", land="Bolag", sida=1, L=18.0, D=12.0, CEIL=3.70, tak="valm", lut=20, oh=.7, fasad="TegelGul", band=None, takmat="TakPlat", gavel="TegelGul", trim="Vit", karm="Mork"),
    "SO_Alko_01": dict(typ="butik", land="Alko", sida=-1, L=18.0, D=12.0, CEIL=3.70, tak="platt", lut=0, oh=0, fasad="PutsLjus", band=(3.62, "Trapanel"), takmat="TakPapp", gavel=None, trim="Vit", karm="Mork"),
    "SO_Polishus_SE": dict(typ="polis", land="SE", sida=1, L=22.0, D=13.0, CEIL=2.96, tak="sadel", lut=14, oh=.6, fasad="TegelBrun", band=None, takmat="TakPlat", gavel="PanelBrun", trim="Vit", karm="Vit"),
    "SO_Polishus_NO": dict(typ="polis", land="NO", sida=-1, L=22.0, D=13.0, CEIL=2.96, tak="sadel", lut=24, oh=.6, fasad="PanelRod", band=None, takmat="TakSkiffer", gavel="PanelRod", trim="Vit", karm="Vit"),
    "SO_Polishus_DK": dict(typ="polis", land="DK", sida=1, L=22.0, D=13.0, CEIL=2.96, tak="sadel", lut=36, oh=.35, fasad="TegelRod", band=None, takmat="TakTegel", gavel="TegelRod", trim="Vit", karm="Vit"),
    "SO_Polishus_FI": dict(typ="polis", land="FI", sida=-1, L=22.0, D=13.0, CEIL=2.96, tak="platt", lut=0, oh=0, fasad="KakelVit", band=(3.02, "PlatBla"), takmat="TakPapp", gavel=None, trim="Vit", karm="Vit"),
}
# Alko och de norska, danska och finska polishusen togs bort ur modden 2026-12-27 (ägaren), se NOTES.md. Måtten står kvar ovan;
# ta bort namnen här och hämta filerna ur commit 13fbb4b om de ska tillbaka.
BORTTAGET = {"SO_Alko_01", "SO_Polishus_NO", "SO_Polishus_DK", "SO_Polishus_FI"}
HUS = {k: v for k, v in HUS.items() if k not in BORTTAGET}
SKYLT = {"butik": "Skylt_{}", "polis": "Skylt_Polis{}"}


def grafik(h):
    """Husets grafikmaterial utan prefixet SO_."""
    return SKYLT[h["typ"]].format(h["land"])


def vaggar(h):
    """[(namn, axel, läge, från, till)]; axel x = väggen löper längs x på z = läge."""
    X, Z = h["L"] / 2 - T, h["D"] / 2 - T
    if h["typ"] == "butik":
        r = [("part", "x", 2.6, -X, X), ("xs", "z", 1.0, 2.6 + TP / 2, Z), ("xw", "z", 5.6, 2.6 + TP / 2, Z)]
    else:
        P1, P2 = 0.0, 2.0
        r = [("p1", "x", P1, -X, X), ("p2", "x", P2, -X, X)]
        r += [(f"f{i}", "z", x, -Z, P1 - TP / 2) for i, x in enumerate((-4.2, 4.2, 7.6))]
        r += [(f"b{i}", "z", x, P2 + TP / 2, Z) for i, x in enumerate((-4.26, 2.34, 4.94, 7.84))]
    if h["sida"] < 0:
        r = [(n, a, c, -v, -u) if a == "x" else (n, a, -c, u, v) for n, a, c, u, v in r]
    return r


def oppningar(h):
    """Dörrar slår mot lokal +Z: yaw 180 på framsidan = utåt."""
    Z, X = h["D"] / 2 - T / 2, h["L"] / 2 - T / 2
    V = {n: (a, c) for n, a, c, _, _ in vaggar(dict(h, sida=1))}
    V |= {"front": ("x", -Z), "back": ("x", Z), "left": ("z", -X), "right": ("z", X)}
    r = []

    def op(kind, wall, u, sill, w, hh, yaw, name):
        r.append(dict(kind=kind, wall=wall, ax=V[wall][0], c=V[wall][1], u=u, y=F0 + sill, w=w, h=hh, yaw=yaw, name=name))
    win = lambda wall, u, yaw, big=True, sill=None: op("window", wall, u, sill if sill is not None else .95 if big else 1.70, 1.30, 1.42 if big else .72, yaw, "130x142" if big else "130x72")
    inre = lambda wall, u, yaw, name: op("door_int", wall, u, 0, 1.42, 2.45, yaw, name)
    if h["typ"] == "butik":
        for x in (-6.6, -3.0, .6):
            op("window", "front", x, .6, 3.05, 2.40, 0, "skylt")
        op("door_ext", "front", 6.2, 0, 2.70, 3.14, 180, "entre")
        op("door_ext", "back", -6.5, 0, 1.42, 2.45, 0, "ytter")
        win("back", -4.75, 180, False, 1.9)
        win("back", 4.5, 180)
        op("window", "back", 7.3, 1.5, .90, .72, 180, "90x72")
        inre("part", -4.0, 0, "lager"); inre("part", 3.0, 0, "personal"); inre("xw", 4.6, 90, "wc")
    else:
        op("door_ext", "front", -.78, 0, 1.42, 2.45, 180, "glas_L"); op("door_ext", "front", .78, 0, 1.42, 2.45, 180, "glas_R")
        for x in (-9.2, -6.4, -2.9, 2.9, 5.9):
            win("front", x, 0)
        win("front", 9.2, 0, False)
        for x in (-9.0, -6.2, -2.9, .2):
            win("back", x, 180)
        op("window", "back", 3.6, 1.5, .90, .72, 180, "90x72")
        for x in (6.4, 9.3):
            op("window", "back", x, 1.75, .90, .72, 180, "cell")
        win("left", -3.2, 90); win("left", 4.2, 90)
        win("right", -3.2, 270, False)
        op("door_ext", "left", 1.0, 0, 1.42, 2.45, 270, "ytter")
        for x, n in ((-5.2, "kontor"), (2.9, "reception"), (5.9, "forhor"), (9.1, "utrustning")):
            inre("p1", x, 180, n)
        for x, n in ((-5.3, "arkiv"), (-1.5, "personal"), (3.6, "wc")):
            inre("p2", x, 0, n)
        for x, n in ((6.4, "cell_2"), (9.3, "cell_1")):
            op("door_int", "p2", x, 0, 1.42, 2.45, 0, n)
    if h["sida"] < 0:
        for o in r:
            o["yaw"] = -o["yaw"] % 360
            if o["ax"] == "x":
                o["u"] = -o["u"]
            else:
                o["c"] = -o["c"]
            o["wall"] = {"left": "right", "right": "left"}.get(o["wall"], o["wall"])
    for o in r:
        o["x"], o["z"] = (o["u"], o["c"]) if o["ax"] == "x" else (o["c"], o["u"])
    # stationens regel: yaw 180 på framsidan ger L på +x-sidan, oavsett spegling
    for o in r:
        if o["name"].startswith("glas_"):
            o["name"] = "glas_L" if o["x"] > 0 else "glas_R"
    return r


# ------------------------------------------------------------------ inredningen
AFFISCH = {"Bolag": ["Vinprovning", "Langning", "Midsommarnubbe"], "Alko": ["Viinimessut", "Ikaraja", "Juhannus"],
           "SE": ["Balte", "Tips", "Inbrott"], "NO": ["Belte", "TipsNO", "Fjellvett"], "DK": ["Sele", "Tip", "Cykellygte"], "FI": ["Turvavyo", "Vihje", "Hirvivaara"]}


def plan(h):
    """[(rum, möbel, x, z, yaw, läge, höjd)] som i gen_butik.py: wall = baksidans mitt på väggen, free = mitten, höjd = över golv eller ("c", mitt)."""
    r, l = [], h["land"]
    X, Z, C = h["L"] / 2 - T, h["D"] / 2 - T, h["CEIL"]

    def add(rum, item, x, z, yaw=0, mode="free", hh=0.0):
        r.append((rum, item, x, z, yaw, mode, hh))
    if h["typ"] == "butik":
        S, WZ, NZ = f"SO_{l}_", 2.6 - TP / 2, 2.6 + TP / 2
        for i, k in enumerate(("Rott", "Rott", "Rott", "Vitt", "Vitt", "Bubbel")):
            add("butik", S + "Vagghylla_" + k, -X, -4.9 + 1.28 * i, 90, "wall")
        for x, k in ((-7.45, "Sprit"), (-6.17, "Sprit"), (-2.5, "Sprit"), (-1.22, "Ol"), (.06, "Ol"), (1.34, "Ol"), (4.55, "Ol"), (5.83, "Alkoholfritt"), (7.11, "Alkoholfritt")):
            add("butik", S + "Vagghylla_" + k, x, WZ, 180, "wall")
        for z, k in ((.1, "Vin"), (-2.1, "Ol")):
            for i in range(4):
                add("butik", S + "Gondol_" + k, -6.4 + 1.28 * i, z, 180 * (i % 2))
        add("butik", S + "Ronddisk", .3, .1)
        for x in (-6.2, -3.6):
            add("butik", S + "Flak", x, -4.7)
        add("butik", S + "Flak", 8.05, -1.7, 90); add("butik", S + "Flak", 8.05, -.2, 90)
        add("butik", S + ("Kassa_V" if h["sida"] > 0 else "Kassa_H"), 3.2, -3.9); add("butik", S + ("Kassa_H" if h["sida"] > 0 else "Kassa_V"), .4, -3.9)
        add("butik", "ChairOffice_01", 4.0, -3.95, 270); add("butik", "ChairOffice_01", -.4, -3.95, 90)
        add("butik", S + "Broschyrstall", X, 1.45, 270, "wall")
        add("butik", "SO_Kundkorg_Stall_Gron", 8.12, -Z + .012, 0, "wall")       # korgställ mot väggen intill entrén (ärende 53)
        add("butik", "-", 0, 0); add("butik", "-", 0, 0)                          # två borttagna korgar: möblernas ID följer ordningen
        add("butik", "PlantRoom_02", 8.3, -4.4); add("butik", "PlantRoom_01", 2.0, -5.35)
        add("butik", "FireExtinguisher_01", 4.35, -5.55, 0); add("butik", "BinInterior_01_white", 4.35, -4.95)
        a = AFFISCH[l]
        add("butik", "aff:" + a[0], X, -4.3, 270, "wall", ("c", 1.75)); add("butik", "aff:" + a[1], X, -3.3, 270, "wall", ("c", 1.75))
        add("butik", "aff:" + a[2], X, .7, 270, "wall", ("c", 1.75)); add("butik", "ClockWall_01", 3.35, -Z, 0, "wall", ("c", 2.5))
        for x in (-7, -4.2, -1.4, 1.4, 4.2, 7):
            for z in (-4.4, -1.9, .9):
                add("tak", "LampFluorescent_02", x, z, 0, "ceil")
        # lager
        for x in (-2.8, -.3):
            add("lager", "Rack_01_Long", x, Z, 180, "wall")
            for k, y in enumerate((.385, .88, 1.38)):                     # hyllplanen uppmätta i Workbench (tools/butik/rack.json)
                for j, dx in enumerate((-1.0, -.5, 0, .5, 1.0)):
                    if (k * 5 + j + (x > -1) * 3) % 4:
                        add("lager", "CardboardBox_0" + "1257"[(j + k * 2 + (x > -1)) % 4], x + dx, Z - .36, 2 * ((j * 7 + k * 3) % 5) - 4, "free", y)
        add("lager", "Pallet_01", -8.15, 3.45); add("lager", "CardboardBoxStack_01", -8.15, 3.45, 0, "free", .142)
        add("lager", "Crate_01_red", -8.35, 4.6, 90); add("lager", "Crate_01_green", -8.35, 4.6, 90, "free", .226); add("lager", "Crate_01_yellow", -8.35, 4.6, 90, "free", .452)
        add("lager", "SackTruck_01", -1.9, 3.05, 180); add("lager", S + "Flak", -.1, 3.3, 0)
        for x in (-7, -4, -1):
            add("tak", "LampFluorescent_01", x, 4.2, 0, "ceil")
        # personalrum och toalett
        add("personal", "Kitchen_02", 2.2, Z, 180, "wall"); add("personal", "TableSmall_01_LightWood", 1.6, 3.35); add("personal", "ChairOld_01", 1.6, 4.05, 180)
        add("personal", "LitterInterior_USSR_01_mug", 1.5, 3.3, 30, "free", .701); add("personal", "RadioSmall_01_black", 1.75, 3.5, 200, "free", .701)
        add("personal", "CabinetMetal_01_grey_V1", 4.62, NZ, 0, "wall"); add("personal", "FirstAidBox_01", 1.06, 4.4, 90, "wall", ("c", 1.5))
        add("personal", "RadiatorCastIron_01_130_v2", 4.5, Z, 180, "wall", ("c", .47)); add("personal", "CoatRack_04", 5.18, 3.62)
        add("personal", "aff:" + a[2], 1.06, 3.3, 90, "wall", ("c", 1.65)); add("personal", "PlantRoom_04", 3.9, 2.95)
        add("tak", "LampFluorescent_01", 3.2, 4.2, 0, "ceil")
        add("wc", "Toilet_01", X, 4.95, 270, "wall"); add("wc", "Sink_01", 7.75, NZ, 0, "wall", ("abs", 0)); add("wc", "MirrorBathroom_01", 7.75, NZ, 0, "wall", ("c", 1.65))
        add("wc", "BinInterior_01_white", 8.4, 3.75); add("wc", "TowelRack_01", X, 3.35, 270, "wall", ("c", 1.2)); add("tak", "LampFluorescent_01", 7.2, 4.2, 0, "ceil")
        # ute
        add("mark", S + "Skyltpelare", 10.6, -8.2, 0)
        add("ute", "TrashBin_02", 8.3, -6.8, 180); add("mark", "BenchStreet_01_green", -4.8, -7.0, 180)
        add("ute", "AshtrayStreet_01", 4.2, -6.4); add("ute", "Pallet_01", -8.0, 7.0); add("ute", "Crate_01_green", -4.9, 6.6, 0)
    else:
        S, A, a = "SO_Polis_", f"SO_Polis_{{}}_{l}", AFFISCH[l]
        # reception
        for x in (-3.13, -1.12, .89):
            add("reception", A.format("Disk"), x, -3.1, 180)
        add("reception", "ChairOffice_01", -2.7, -2.35, 180); add("reception", "ChairOffice_01", -.3, -2.35, 180)
        add("reception", "Computer_E_01_on", -2.4, -2.98, 0, "free", .78); add("reception", "PhoneTable_01_grey", -1.4, -2.95, 0, "free", .78)
        add("reception", "Notebook_01_Open", .3, -2.98, 0, "free", .78); add("reception", "FileOffice_01_Stack", 1.4, -2.98, 0, "free", .78)
        add("reception", A.format("Radiobord"), -2.7, -TP / 2, 180, "wall"); add("reception", "PoliceControlPanel_01", -.75, -TP / 2, 180, "wall")
        add("reception", "CabinetMetal_01_grey_V1", 1.3, -TP / 2, 180, "wall")
        add("reception", S + "Vantbank", -4.14, -4.85, 90, "wall"); add("reception", S + "Vantbank", 4.14, -4.85, 270, "wall")
        add("reception", A.format("Anslagstavla"), 4.14, -4.85, 270, "wall", ("c", 1.65))
        add("reception", "aff:" + a[0], -4.14, -5.35, 90, "wall", ("c", 1.65)); add("reception", "aff:" + a[1], -4.14, -4.4, 90, "wall", ("c", 1.65))
        add("reception", "PlantRoom_02", 3.75, -3.3); add("reception", "ClockWall_01", 0.35, -TP / 2, 180, "wall", ("c", 2.25))
        add("reception", "BinInterior_01_white", 3.85, -1.6); add("reception", "aff:" + a[2], 4.14, -1.15, 270, "wall", ("c", 1.65))
        for x in (-2.9, 2.9):
            add("reception", "RadiatorCastIron_01_130_v2", x, -Z, 0, "wall", ("c", .47))
        # kontor
        add("kontor", "Desk_01_long", -X, -3.2, 90, "wall"); add("kontor", "Desk_01_long", -6.4, -Z, 0, "wall"); add("kontor", "Desk_01_long", -8.35, -TP / 2, 180, "wall")
        add("kontor", "ChairOffice_01", -9.5, -3.2, 270); add("kontor", "ChairOffice_01", -6.4, -5.0, 180); add("kontor", "ChairOffice_01", -8.35, -1.2, 0)
        for x, z, y in ((-10.3, -3.0, 90), (-6.2, -5.8, 0), (-8.2, -.45, 180)):
            add("kontor", "Computer_E_01_on", x, z, y, "free", .907)
        add("kontor", "PhoneTable_01_grey", -10.3, -3.75, 90, "free", .907); add("kontor", "FileOffice_01_Stack", -5.7, -5.85, 0, "free", .907)
        add("kontor", "FileOffice_01_Stack", -9.0, -.4, 180, "free", .907); add("kontor", "LitterInterior_USSR_01_mug", -6.65, -5.56, 40, "free", .907)
        add("kontor", "Notebook_01_Single_Blue", -7.7, -.4, 170, "free", .907); add("kontor", "LitterInterior_USSR_01_mug", -10.2, -2.5, 200, "free", .907)
        add("kontor", "CabinetMetal_01_grey_V1", -4.26, -5.82, 270, "wall"); add("kontor", "CabinetMetal_01_grey_V1", -4.26, -5.07, 270, "wall")
        add("kontor", A.format("Whiteboard"), -4.26, -3.75, 270, "wall", ("c", 1.55)); add("kontor", "PlantRoom_01", -10.3, -5.8); add("kontor", "BinInterior_01_red", -7.7, -5.8)
        add("kontor", "Typewriter_01_grey", -7.05, -5.85, 0, "free", .907); add("kontor", "Notebook_01_Stack", -6.65, -5.95, 15, "free", .907); add("kontor", "RadiatorCastIron_01_130_v2", -9.2, -Z, 0, "wall", ("c", .47))
        add("kontor", A.format("Anslagstavla"), -8.35, -TP / 2, 180, "wall", ("c", 1.75)); add("kontor", "aff:" + a[0], -X, -1.75, 90, "wall", ("c", 1.65)); add("kontor", "Flipchart_01", -10.15, -.68, 135)
        add("kontor", "Dresser_01", -4.26, -2.35, 270, "wall")
        for z in (-2.9, -2.6, -2.25):
            add("kontor", "FileOffice_01_Stack", -4.65, z, 270, "free", 1.0)
        add("kontor", "PlantRoom_03", -4.65, -1.85, 0, "free", 1.0)
        # förhör
        add("forhor", S + "Forhorsbord", 5.9, -3.9); add("forhor", "Chair_01_blue", 5.9, -4.75, 0); add("forhor", "Chair_01_blue", 5.9, -3.05, 180)
        add("forhor", "Chair_01_red", 7.1, -5.7, 270); add("forhor", "ClockWall_01", 7.54, -3.9, 270, "wall", ("c", 2.1))
        add("forhor", "CabinetMetal_01_grey_V1", 7.54, -.52, 270, "wall"); add("forhor", "aff:" + a[1], 4.26, -2.6, 90, "wall", ("c", 1.65)); add("forhor", "PlantRoom_04", 4.55, -5.85)
        add("forhor", "RadiatorCastIron_01_130_v2", 5.9, -Z, 0, "wall", ("c", .47))
        # utrustning
        for z in (-5.6, -4.65):
            add("utrustning", S + "Vapenskap", X, z, 270, "wall")
        for z in (-5.7, -4.8, -3.9):
            add("utrustning", S + "Klappskap", 7.66, z, 90, "wall")
        add("utrustning", S + "Kon", 10.4, -2.2); add("utrustning", S + "Kon", 10.4, -2.2, 20, "free", .07); add("utrustning", S + "Kon", 10.4, -1.75, 10)
        add("utrustning", "FirstAidBox_01", 7.66, -2.6, 90, "wall", ("c", 1.5))
        add("utrustning", "CoatRack_04", 8.02, -.42); add("utrustning", "aff:" + a[0], 7.66, -1.8, 90, "wall", ("c", 1.65))
        add("utrustning", "CardboardBox_02", 10.45, -3.45); add("utrustning", "CardboardBox_07", 10.45, -3.45, 6, "free", .433)
        # arkiv och omklädning
        for i in range(4):
            add("arkiv", S + "Klappskap", -10.2 + .92 * i, 2.0 + TP / 2, 0, "wall")
        add("arkiv", S + "Vantbank", -8.4, 4.2); add("arkiv", "CabinetMetal_01_grey_V1", -4.32, 5.7, 270, "wall"); add("arkiv", "CabinetMetal_01_grey_V1", -4.32, 4.9, 270, "wall")
        add("arkiv", "Safe_01", -7.6, Z, 180, "wall"); add("arkiv", "CardboardBox_01", -10.3, 5.8); add("arkiv", "CardboardBox_05", -10.3, 5.8, 5, "free", .425)
        add("arkiv", "RadiatorCastIron_01_130_v2", -9.0, Z, 180, "wall", ("c", .47)); add("arkiv", "RadiatorCastIron_01_130_v2", -6.2, Z, 180, "wall", ("c", .47)); add("arkiv", "RadiatorCastIron_01_130_v2", -X, 4.2, 90, "wall", ("c", .47))
        add("arkiv", "CoatRack_04", -4.66, 4.12); add("arkiv", "aff:" + a[2], -X, 2.95, 90, "wall", ("c", 1.65))
        # personalrum
        add("personal", "Kitchen_02", 2.28, 4.95, 270, "wall"); add("personal", "Fridge_01", 2.28, 3.35, 270, "fridge")
        add("personal", "Sofa_01", -4.2, 4.5, 90, "wall"); add("personal", "TableKitchen_01", -.4, 4.72); add("personal", "ChairOld_01", -.4, 3.97, 0); add("personal", "ChairOld_01", -.4, 5.45, 180)
        add("personal", "CoatRack_01", .1, 2.4); add("personal", "aff:" + a[2], -4.2, 2.65, 90, "wall", ("c", 1.65))
        add("personal", "RadiatorCastIron_01_130_v2", -2.9, Z, 180, "wall", ("c", .47)); add("personal", "SO_Matta_RodGra", -1.35, 3.95, 90)
        add("personal", "TableSmall_01_LightWood", -1.72, 5.82); add("personal", "RadioSmall_01_black", -1.75, 5.9, 175, "free", .701); add("personal", "PlantRoom_03", -1.5, 5.62, 0, "free", .701)
        add("personal", A.format("Anslagstavla"), -3.15, 2.0 + TP / 2, 0, "wall", ("c", 1.6)); add("personal", "aff:" + a[0], 1.2, 2.0 + TP / 2, 0, "wall", ("c", 1.65))
        # wc
        add("wc", "Toilet_01", 4.35, Z, 180, "wall"); add("wc", "Sink_01", 2.4, 4.75, 90, "wall", ("abs", 0)); add("wc", "MirrorBathroom_01", 2.4, 4.75, 90, "wall", ("c", 1.65))
        add("wc", "BinInterior_01_white", 2.7, 5.9)
        # celler
        add("cell_2", S + "Brits", 5.0, 5.15, 90, "wall"); add("cell_2", S + "Celltoalett", 7.78, 5.6, 270, "wall")
        add("cell_1", S + "Brits", X, 5.15, 270, "wall"); add("cell_1", S + "Celltoalett", 7.9, 5.6, 90, "wall")
        # korridor
        add("korridor", A.format("Fotovagg"), X, 1.0, 270, "wall")
        add("korridor", "FireExtinguisher_01", -3.2, 1.79, 180); add("korridor", "NoticeBoardCork_01", -2.6, TP / 2, 0, "wall", ("c", 1.6))
        add("korridor", "aff:" + a[1], .6, TP / 2, 0, "wall", ("c", 1.65))
        add("korridor", "aff:" + a[2], -3.4, 2.0 - TP / 2, 180, "wall", ("c", 1.65)); add("korridor", "aff:" + a[0], 1.0, 2.0 - TP / 2, 180, "wall", ("c", 1.65)); add("korridor", A.format("Anslagstavla"), -8.4, TP / 2, 0, "wall", ("c", 1.6))
        for x in (-8.8, -6.2):
            for z in (-4.4, -1.7):
                add("tak", "LampFluorescent_02", x, z, 90, "ceil")
        for x, z in ((-2, -4.6), (2, -4.6), (-2, -1.6), (2, -1.6), (5.9, -3.2), (9.2, -3.2), (-8.6, 4.2), (-6, 4.2), (-2.6, 4.2), (.6, 4.2), (6.4, 4.0), (9.3, 4.0)):
            add("tak", "LampFluorescent_02", x, z, 90, "ceil")
        for x in (-8.5, -4.2, 0, 4.4, 8.4):
            add("tak", "LampFluorescent_01", x, 1.0, 0, "ceil")
        add("tak", "LampFluorescent_01", 3.6, 4.4, 90, "ceil")
        # ute
        add("mark", A.format("Skyltstolpe"), 4.9, -9.6); add("mark", "SO_Flaggstang_Flagga", -5.9, -9.6, 270)
        add("mark", "BenchStreet_01_green", 5.0, -7.15, 180); add("ute", "TrashBin_02", 2.3, -7.0, 180)
        add("mark", A.format("Avsparrning"), 9.2, -8.6, 0); add("mark", S + "Kon", 7.7, -8.6); add("mark", S + "Kon", 10.7, -8.6)
    if h["sida"] < 0:
        r = [(rum, i, -x, z, -y % 360, m, hh) for rum, i, x, z, y, m, hh in r]
    return r


HYLLOR = {"Rott": [0], "Vitt": [1], "Bubbel": [2], "Sprit": [5, 6], "Ol": [3, 4], "Alkoholfritt": [7, 3]}
GEMENSAMT = ["Brits", "Celltoalett", "Vapenskap", "Klappskap", "Vantbank", "Kon", "Forhorsbord"]
PERLAND = ["Disk", "Anslagstavla", "Fotovagg", "Avsparrning", "Skyltstolpe", "Flagga", "Radiobord", "Whiteboard"]
BUTIKSDELAR = [f"Vagghylla_{k}" for k in HYLLOR] + ["Gondol_Vin", "Gondol_Ol", "Ronddisk", "Kassa_H", "Kassa_V", "Broschyrstall", "Flak", "Skyltpelare"]
PROPS = [f"SO_{l}_{d}" for l in ("Bolag",) for d in BUTIKSDELAR] + ["SO_Polis_" + d for d in GEMENSAMT] + [f"SO_Polis_{d}_{l}" for l in ("SE",) for d in PERLAND]
