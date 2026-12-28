"""Dörrsatser där ytterdörren slår utåt (ägarens regel): spelets sats ärvs och bladens AngleRange byter tecken.
Husets generator skriver satsen i modden. Hierarchy med PivotID måste följa med, annars hamnar bladet på karmens origo."""
D = "Prefabs/Structures/BuildingParts/Doors/"
METALL = [("{72A74605EEEF1A8D}" + D + "Door_Metal_01_RIGHT_EXT_COV_B.et", "590ED3D5A6904849", "Socket_Door_Right", 90),
          ("{DCB6EBE6C061D7F2}" + D + "Door_Metal_01_LEFT_EXT_COV_B.et", "590ED3D5A6904869", "Socket_Door_Left", -90)]


def metall(sats):
    """DoorSet_Metal_01_A_EXT_B (pardörr i plåt): spelets går mot karmens -Z, den här mot +Z."""
    return f'GenericEntity : "{sats}" {{\n ID "590ED3811ACFFFAA"\n {{\n' + "".join(
        f'  GenericEntity : "{b}" {{\n   ID "{i}"\n   components {{\n    DoorComponent "{{221C667A9F7D4B69}}" {{\n     AngleRange {v}\n    }}\n    Hierarchy "{{7642683606C70747}}" {{\n     PivotID "{p}"\n    }}\n   }}\n  }}\n'
        for b, i, p, v in METALL) + " }\n}\n"


def vand(sats, blad, grader):
    """Barn i ett hus som ärver spelets: bladet i dörrsatsen med ID sats får ny AngleRange (ID:n är spelets egna)."""
    return (f'  GenericEntity {{\n   ID "{sats}"\n   {{\n    GenericEntity {{\n     ID "{blad}"\n     components {{\n      DoorComponent "{{221C667A9F7D4B69}}" {{\n'
            f'       AngleRange {grader}\n      }}\n     }}\n    }}\n   }}\n  }}\n')


BONDGARD = vand("5690E48E37C4741B", "5682790023B8AF6E", -90) + vand("5690E48C117926FA", "568279007B95913E", -90)
# ladugårdens dörr mellan fähus och loge: spelets innerdörrsats, bladet slår in på logen (mot fähuset stod det tvärs över gången)
LADA_BLAD = '   {\n    GenericEntity {\n     ID "566A72C5C4238190"\n     components {\n      DoorComponent "{221C667A9F7D4B69}" {\n       AngleRange 90\n      }\n     }\n    }\n   }\n'
TRAHUS = vand("59B08DAC860610FC", "56C4E4016207F20D", 90)
