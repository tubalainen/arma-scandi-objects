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

# --- Innerdörrar som slår åt andra hållet i hus som också har den vanliga (issue #1, 2026-12-28) ---
# Spelarens dator ger alla dörrblad av samma prefab i ett hus SAMMA AngleRange. Därför: aldrig olika AngleRange på samma bladprefab i ett hus.
# Den avvikande dörren får ett eget blad i en egen dörrsats.
KLOD = "Prefabs/Structures/Houses/Nordic/Doors/"
INNER = {"COV": ("{E2C75A974A146D9F}", "RIGHT_INT_COV_B", "3D0B5A07E1100011"), "ST": ("{AFA2D68D932004AD}", "RIGHT_INT_ST_B", "3D0B5A07E1100012")}
INNER_REF = {"COV": ("{5A07E1D0CC000001}" + KLOD + "SO_Innerdorr_COV_Ut_Blad.et", "{5A07E1D0CC000002}" + KLOD + "SO_Innerdorr_COV_Ut.et"),
             "ST": ("{5A07E1D0CC000003}" + KLOD + "SO_Innerdorr_ST_Ut_Blad.et", "{5A07E1D0CC000004}" + KLOD + "SO_Innerdorr_ST_Ut.et")}
KARM = "{5CEDA642E28E68B1}Assets/Structures/BuildingsParts/Doors/Door_Village_E/DoorFrame_Village_E_A_INT_B.xob"


def innerdorr():
    """{sökväg: text} för bladen, satserna och deras .meta."""
    ut = {}
    for k, (g, namn, i) in INNER.items():
        blad, sats = INNER_REF[k]
        ut[blad[18:]] = f'GenericEntity : "{g}{D}Door_Village_E_A_{namn}.et" {{\n ID "{i}"\n components {{\n  DoorComponent "{{221C667A9F7D4B69}}" {{\n   AngleRange 90\n  }}\n }}\n}}\n'
        ut[sats[18:]] = (f'GenericEntity : "{{87CADB5ADC989993}}{D}DoorSet_Base.et" {{\n ID "26326831C74F1A1C"\n components {{\n  MeshObject "{{61B367470698533A}}" {{\n   Object "{KARM}"\n  }}\n }}\n {{\n'
                         f'  GenericEntity : "{blad}" {{\n   ID "{i[:-2]}{int(i[-2:]) + 10}"\n   components {{\n    Hierarchy "{{7642683606C70747}}" {{\n     PivotID "socket_door_right"\n    }}\n   }}\n  }}\n }}\n}}\n')
        for r in (blad, sats):
            ut[r[18:] + ".meta"] = f'MetaFileClass {{\n Name "{r}"\n Configurations {{\n' + "".join(
                f"  EntityPrefabResourceClass {c}{'' if c == 'PC' else ' : PC'} {{\n  }}\n" for c in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS")) + " }\n}\n"
    return ut


def skola(t):
    """Takdörrarna utåt som bakdörrarna (samma blad), klassrumsdörrarna (en per våning) till den egna satsen."""
    import re
    lugg = lambda blad, v: (f'    {{\n     GenericEntity {{\n      ID "{blad}"\n      components {{\n       DoorComponent "{{221C667A9F7D4B69}}" {{\n        AngleRange {v}\n       }}\n      }}\n     }}\n    }}\n')
    post = lambda s: f'      PivotID "{s}"\n      AutoTransform 1\n     }}\n    }}\n    coords 0 0 0\n'
    for n in ("01", "02", "03", "04"):
        a, b = post(f"socket_Door_Ext_{n}"), lugg("59C89781C6ED43DE", -90); assert t.count(a) == 1, n
        if a + b not in t:
            t = t.replace(a, a + b)
    egna = ""
    for n in ("25", "18", "09"):
        m = re.search(r'   \{\n    ID "[0-9A-F]{16}"\n    components \{\n     Hierarchy "\{612AE78C85563E26\}" \{\n      Enabled 1\n' + re.escape(post(f"socket_Door_Int_Right_{n}")) + f'(?:{re.escape(lugg("55649319921183B4", 90))})?   }}\n', t)
        assert m, n
        rad = m[0].replace(lugg("55649319921183B4", 90), "").splitlines(); t = t.replace(m[0], "")
        egna += f'  GenericEntity : "{INNER_REF["COV"][1]}" {{\n' + "".join(x[1:] + "\n" for x in rad[1:-1]) + "  }\n"
    g = '  $grp GenericEntity : "{3001595FE0D14B45}' + D + 'DoorSet_Village_E_01_R_INT_COV_B.et" {\n'; assert t.count(g) == 1
    return t.replace(g, egna + g)


def ladugard(dorr):
    """Dörren fähus-loge: barnet som gen_ladugard.py skrev, med den egna satsen."""
    a = D + "DoorSet_Village_E_01_R_INT_ST_B.et"; assert dorr.count(a) == 1
    return dorr.replace("{1623DE74CC2B83E5}" + a, INNER_REF["ST"][1]).replace(LADA_BLAD, "")


# fabriken: A_03 (avsatsen vid trappan) vrids ett halvt varv i sin karm. Samma håll som ett omvänt AngleRange, gångjärnet på andra sidan.
# Rör inte AutoTransform: med 0 hamnar satsen i världens origo (prov 2026-12-28)
FABRIK_A03 = '  GenericEntity {\n   ID "57132DCB367C873A"\n   coords 0 0 0\n   angles 0 180 0\n  }\n'


def fabrik(t):
    """Trapphusets plåtdörr slår ut på avsatsen som takdörren (samma blad), A_03 vrids."""
    inre = vand("57132DCB367C873A", "55649319921183B4", 90); tak = vand("58C87882DD2714AF", "568AF712D1ABDA6B", -90)
    assert t.count(inre) == 1 and t.count(tak) == 1 and "58C87882355526E6" not in t
    return t.replace(inre, FABRIK_A03).replace(tak, vand("58C87882355526E6", "568AF712D1ABDA6B", -90) + tak)


def installera(mod):
    """Skriver allt i en mod-mapp. Ger {fil: gammalt innehåll eller None} för återställning."""
    from pathlib import Path
    mod = Path(mod); P = "Prefabs/Structures/"; fore = {}; ny = dict(innerdorr()); las = lambda r: (mod / r).read_bytes().decode("utf-8")
    for r in (P + "Houses/Nordic/SO_Skola_Tegel.et", P + "Houses/Nordic/SO_Skola_Tegel_UtanKlotter.et"):
        ny[r] = skola(las(r))
    r = P + "Industrial/Nordic/Fabrik/SO_Fabrik.et"; ny[r] = fabrik(las(r))
    r = P + "Agriculture/Nordic/Ladugard/SO_Ladugard_01.et"; t = las(r); i = t.index('ID "7F2CB08F65E11C43"'); a = t.rindex("  GenericEntity : ", 0, i); b = t.index("\n  }\n", i) + 5
    ny[r] = t[:a] + ladugard(t[a:b]) + t[b:]
    for r, t in ny.items():
        f = mod / r; fore[r] = f.read_bytes() if f.exists() else None; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(t.encode("utf-8"))
    return fore
