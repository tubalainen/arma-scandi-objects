"""Brandstationens spelfiler: spelets FireStation_E_01 med gult tegel, svart tak, röda portar och en tillbyggd vagnhall."""
import plan
PRE, A, P = "Bst", "Assets/Structures/Services/Nordic/Brandstation", "Prefabs/Structures/Services/Nordic/Brandstation"
NAMN = "SO_Brandstation_01"
EJ = ()                                                                             # slitlagren för garagedörrar, elskåp och transformatorer används av de andra husen och ligger här
BLAD = ("Port_H", "Port_V")
INNEYTOR = ("Bst_tputs", "Bst_tband", "Fsk_malat_gra", "Fsk_malat_ljus")                          # tillbyggnadens insida
SP = "Prefabs/Structures/Services/Fire/FireStation_E_01/FireStation_E_01"
D = "Assets/Structures/Services/Fire/FireStation_E_01/Data/"
SD = "Assets/_SharedData/"


def bygg(s):
    from gen import ref, V
    tx = lambda n: (f'"{ref(SD + n + "_BCR.edds")}"', f'"{ref(SD + n + "_NMO.edds")}"')
    te, pu, pl = tx("Brick/ST_Bricks_Clean_01"), tx("Plaster/ST_Plaster_Clean_White_01"), tx("Metal/ST_MetalPaint_Mate_1m")
    lager = lambda n, c, t, ro=1: {f"Color_{n}": c, f"BCR_{n}": t[0], f"NMO_{n}": t[1], f"Roughness_{n}": ro, f"Metalness_{n}": 0}
    E = lambda n: f"{A}/Data/SO_Brandstation_{n}.emat"
    TEGEL = {**lager(1, ".47 .40 .235 1", te), "Enabled_2": 0, "Enabled_3": 0, "Enabled_4": 0, "NormalPower": .2, "MudOpacity": .12, "MudColor": ".20 .17 .12 1", "DirtOpacity": .22}
    SVART = {**{k: v for i in (1, 2, 3, 4) for k, v in lager(i, ".035 .037 .04 1", pl, 1.8).items()}, "MudOpacity": .10, "MudColor": ".07 .065 .06 1", "DirtOpacity": .18, "DirtColor": ".09 .085 .075 1"}
    PUTS = {**lager(1, ".56 .545 .475 1", pu), **lager(4, ".42 .41 .37 1", pu), "MudOpacity": .12, "MudColor": ".45 .43 .37 1", "DirtOpacity": .12}
    GOLV = {"DirtOpacity": .30, "MudOpacity": .3}
    m = {k: s.arv(E(k), D + f + ".emat", p) for k, f, p in (("Tegel", "Firestation_external_walls", TEGEL), ("Tak", "Firestation_external_details", SVART), ("Puts", "Firestation_internal_walls", PUTS), ("Golv", "Firestation_internal_floor", GOLV), ("MLOD", "Firestation_MLod", {"Color": ".80 .78 .62 1"}),
        ("Tegel_Ruin", "Firestation_external_walls_Ruin", {**TEGEL, "MudOpacity": .5, "DirtOpacity": .5}), ("Stenar_Ruin", "FireStation_E_01_brick_Ruin", {"Color": ".86 .76 .50 1", "Color2": ".78 .69 .45 1"}), ("Puts_Ruin", "Firestation_internal_walls_Ruin", {k: v for k, v in PUTS.items() if k[:3] != "Mud" and k[:3] != "Dir"}), ("MLOD_Ruin", "FireStation_E_01_Ruin_MLOD", {"Color": ".85 .80 .62 1"}))}
    dorr = s.arv(E("Dorr"), "Assets/Structures/BuildingsParts/Doors/Data/Doors_Industial_V1.emat", {"DirtOpacity": .12})
    HUSMAT = {"Firestation_external_walls": m["Tegel"], "firestation_external_details": m["Tak"], "firestation_internal_walls": m["Puts"], "firestation_internal_floor": m["Golv"], "Firestation_MLod": m["MLOD"], "Firestation_INT_decals_A1DF3F6767BA64A2": s.arv(E("Putsslitage"), "Assets/_SharedData/Decals/ST_Decal_Structures_Interior.emat", {"Color": ".60 .52 .40 1", "AlphaMul": .4})}          # spelets avflagade puts lyste ljusgrå mot den beige väggen

    # portarna: spelets karm med våra blad
    DP = "Prefabs/Structures/BuildingParts/Doors/"; gar = ref(DP + "DoorSet_Garage_E_03_EXT.et"); mt = "door_garage_e_02_EXT_COV_Metal_0"
    blad = lambda i, n: f'''  GenericEntity {{
   ID "{i}"
   components {{
    DoorComponent "{{221C667A9F7D4B69}}" {{
     TestCollider "UTM_Bst_{n}"
    }}
    MeshObject "{{309366462BDAFB24}}" {{
     Object "{s.xob(n)}"
    }}
   }}
   {{
{s.barn(s.egen(s.prel("Slit_" + n)), "slit:" + n, tab="    ")}   }}
  }}
'''
    port = s.ut(f"{P}/Delar/SO_Bst_Portar.et", f'GenericEntity : "{gar}" {{\n ID "51DEB810936D4A06"\n components {{\n  MeshObject "{{61B367470698533A}}" {{\n{s.assigns({mt + "4_handle" + i: ref(f"Assets/Structures/BuildingsParts/Doors/Data/{mt}6{i}.emat") for i in ("", "_INT")}, "portkarm:")}  }}\n }}\n {{\n{blad("5864884E712012FA", "Port_H")}{blad("5864884E7120121A", "Port_V")} }}\n}}\n')
    s.hang = port

    def over(n, piv, i):
        if n == "DoorSet_Garage_E_03_EXT_red":
            return f'  GenericEntity : "{port}" {{\n   ID "{i}"\n   components {{\n    Hierarchy "{{612AE78C85563E26}}" {{\n     Enabled 1\n     PivotID "{piv}"\n     AutoTransform 1\n    }}\n   }}\n   coords 0 0 0\n  }}\n'
        if n == "DoorSet_Industrial_01_EXT_red":
            inne = "Inne_";          # samma slitage på båda dörrarna: med olika barn på samma dörrprefab visar klienterna ändå bara det ena
            ma = lambda g: f'Materials {{\n        MaterialAssignClass "{{{g}}}" {{\n         SourceMaterial "Doors_Industial_A"\n         AssignedMaterial "{dorr}"\n        }}\n       }}'
            bl = "".join(f'    GenericEntity {{\n     ID "{b}"\n     components {{\n      MeshObject "{{309366462BDAFB24}}" {{\n       {ma(g)}\n      }}\n     }}\n     {{\n{s.barn(s.egen(s.prel(f"Slit_{inne}Door_Industrial_A_{sida}_EXT_COV_B")), f"slit:{i}:{sida}", tab="      ")}     }}\n    }}\n' for b, g, sida in (("5868A440C9B6E700", "5868A44018B77E7C", "LEFT"), ("5868A440C9B6E7E2", "5868A4401BA3F54C", "RIGHT")))
            return f'  GenericEntity : "{ref(DP + n + ".et")}" {{\n   ID "{i}"\n   components {{\n    MeshObject "{{61B367470698533A}}" {{\n       {ma("5466D1A85781C333")}\n    }}\n    Hierarchy "{{612AE78C85563E26}}" {{\n     Enabled 1\n     PivotID "{piv}"\n     AutoTransform 1\n    }}\n   }}\n   coords 0 0 0\n   {{\n{bl}   }}\n  }}\n'
        return None
    kids = s.spelets_barn(SP + ".et", bort=("FireStation_E_01_furniture_01", "FireStation_E_01_hose_hanger"), over=over)
    kids += s.delar(("Fasad", "Gavel", "Tillbygge", "Rum", "Fonster", "Smygar", "Hallsaker", "Slit")) + s.barn(port, "hus:port2", (-10.95, .05, 4.12))
    kids += "".join(s.barn(ref(f), "ute:" + f.split("/")[-1], (x, y, z), yaw) for f, x, y, z, yaw in plan.UTE)

    # inne: spelets fasta saker, våra möbler och tända lampor
    ror = s.ut(s.prel("Lysror"), f'''GenericEntity : "{ref("Prefabs/Props/Furniture/LampFluorescent/LampFluorescent_02.et")}" {{
 ID "{s.gid("root:Lysror")}"
 components {{
  MeshObject "{{5872F0EB7FA40561}}" {{
{s.assigns({"LampFluorescent_01_cover": ref("Assets/Props/Furniture/LampFluorescent_01/Data/LampFluorescent_01_cover_lit.emat")}, "lysror:")}  }}
 }}
 {{
{s.barn(s.ljus("Ljus_Rum", 7), "lysror:ljus", (0, -.45, 0))} }}
}}
''')
    hall = s.ljus("Ljus_Hall", 10, (11, 6.2))
    lampor = "".join(s.barn(hall, f"ljus:{i}", (x, y - .35, z)) for i, (x, y, z, *_) in enumerate(q for q in plan.LJUS if q[1] > 4 or q[2] > 5))
    inne = s.inredning(NAMN, s.spelets_mobler(SP + "_furniture_01.et", plan.BORT, {"LampFluorescent_02": ror}), lampor)

    DP_ = "Prefabs/Structures/Debris/DebrisPile_HouseVillage/DebrisPile_HouseVillage_01_"
    skrot = "".join(f'  StaticModelEntity : "{ref(DP_ + k + ".et")}" {{\n   ID "{s.gid(f"ruinhog:{i}")}"\n   coords {f3(p)}\n   angles 0 {y} 0\n  }}\n' for i, (k, p, y) in enumerate((("Large", (-11.0, .05, -4.4), 20), ("Medium", (-10.6, .05, -.6), 110), ("Large", (-11.2, .05, 2.0), 200))))
    ruin = s.ruin(NAMN, SP + "_Ruin.et", {"Firestation_external_walls": m["Tegel_Ruin"], "FireStation_E_01_ruin_Bricks": m["Stenar_Ruin"], "firestation_internal_walls": m["Puts_Ruin"], "FireStation_E_01_Ruin_MLOD": m["MLOD_Ruin"]}, s.barn(s.egen(s.prel("Ruin_Till")), "ruin:till") + skrot)
    s.hus(NAMN, SP + "_base.et", HUSMAT, "5D7E937DA002536F", ruin, inne, kids, lador=(((-10.95, 2.4, -1.45), (6.2, 6, 12)),), matt=((-13.79, -4.45, -8.61), (7.78, 11.2, 9.4)))


f3 = lambda v: " ".join(f"{x:g}" for x in v)
