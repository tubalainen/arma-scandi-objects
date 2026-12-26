"""Vårt lås på spelets celldörr, som prefabtext. Används av tools/sexhus/gen.py och tools/polis_reskin/gen.py.

blad(gid) ger överskrivningen av dörrbladet inuti spelets DoorSet_PrisonCell_L_EXT_B.et (barnets ID är spelets eget).
Bladet är spelets prefab, bara utökat, och behöver sitt PivotID: utan det hamnar det mitt i karmen (se gen_villa.py).
RuntimeOnly 0 som spelets egna föremål med skriptade åtgärder: låset ska synkas även i hus som ligger fast i kartan.
minus_z=True när cellen ligger på karmens -Z-sida (skriptet utgår från +Z)."""
DORR = "{78AAA6575E980AE4}Prefabs/Structures/BuildingParts/Doors/DoorSet_PrisonCell_L_EXT_B.et"
BLAD = "{B597177F09247CE9}Prefabs/Structures/BuildingParts/Doors/Door_PrisonCell_E_A_Left_INT_ST_B.et"
DYRKTID, LASTID = 20, 1


def blad(gid, minus_z=False, indrag=2):
    atg = lambda k, n, t: [f"      {k} \"{{{gid(n)}}}\" {{", "       ParentContextList {", '        "SCR_DoorUserAction"', "       }", f"       Duration {t}", "      }"]
    r = [f'  GenericEntity : "{BLAD}" {{', '   ID "568ABA5656ABBD13"', "   components {", f'    SO_CellLockComponent "{{{gid("cell:las")}}}" {{'] + (["     m_bCellOnMinusZ 1"] if minus_z else []) + ["    }",
         '    ActionsManagerComponent "{F32B667C3C823800}" {', "     additionalActions {", *atg("SO_CellLockAction", "cell:las_atgard", LASTID), *atg("SO_CellPickLockAction", "cell:dyrk_atgard", DYRKTID), "     }", "    }",
         '    RplComponent "{9532A705752C8DA8}" {', "     RuntimeOnly 0", "    }", '    Hierarchy "{7642683606C70747}" {', '     PivotID "socket_door_int_left_01"', "    }", "   }", "  }"]
    return "".join(" " * (indrag - 2) + x + "\n" for x in r)
