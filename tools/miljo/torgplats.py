r"""Färdiga platser i Game Master (torget och domarringen), byggda som spelets egna platser (SCR_EditorLinkComponent).

Varje del är ett eget föremål: den ställer sig efter marken där den står, går att flytta och går att riva.
Ingen egen stenläggning. Fram är +Z, och +X är åt vänster sett framifrån."""
import math

TORG = [("Fontan_02", 0, 0, 0),                                              # prefab, x, z, vridning (0 = framsidan mot +Z)
         ("Parksoffa_01", 0, 3.6, 180), ("Parksoffa_01", 3.6, 0, 270), ("Parksoffa_01", -3.6, 0, 90),
         ("Blomurna_Pelargon", 2.7, 2.7, 0), ("Blomurna_Pelargon", -2.7, 2.7, 0), ("Blomurna_Pelargon", 2.7, -2.7, 0), ("Blomurna_Pelargon", -2.7, -2.7, 0),
         ("Grundlaggaren", 0, -7.2, 0),
         ("Torgstand", 8.2, 3.4, 276), ("Torgstand", 8.0, -.6, 268), ("Torgstand_Tomt", 8.3, -4.7, 273),
         ("Torgtanten", 5.3, 5.6, 330),
         ("Torgklocka", -5.6, 5.4, 0),
         ("Cykelstall", -8.0, -.8, 90),
         ("Gatlykta_01", 5.0, -6.0, 320), ("Gatlykta_01", -5.6, -6.0, 40), ("Gatlykta_01", -7.6, 3.4, 90)]
RING = [(f"Domarsten_0{1 + i * 2 % 3}", round(4.6 * math.sin(2 * math.pi * i / 9), 2), round(4.6 * math.cos(2 * math.pi * i / 9), 2), (40 * i + (0, 23, -17, 31, 9, -28, 14, -8, 37)[i]) % 360) for i in range(9)]      # nio stenar, udda antal som i de riktiga
PLATSER = {"SO_Torg_01": ("Torg med fontän och torgstånd", TORG, "torg"), "SO_Domarring_01": ("Domarring, nio stenar (stone circle)", RING, "domring")}      # titel, delar, provets kortnamn
rel = lambda namn: f"PrefabsEditable/Auto/Compositions/Nordic/Miljo/E_{namn}.et"


def text(namn, gor_e, bas, epost, guid, bild=""):
    """bas(namn) = prefabens "{GUID}sökväg", epost(namn) = Game Master-filens, guid(nyckel) = 16 hextecken."""
    TITEL, DELAR, _ = PLATSER[namn]
    tal = lambda v: f"{v:g}"
    t = f'GenericEntity {{\n ID "{guid("ID")}"\n components {{\n'
    t += f'  SCR_EditableEntityComponent "{{{guid("E")}}}" : "{{996046FE206C699A}}Prefabs/Editor/Components/Default_SCR_EditableEntityComponent.ct" {{\n'
    t += f'   m_UIInfo SCR_EditableEntityUIInfo "{{5298E609432D192D}}" {{\n    Name "{TITEL}"\n    m_Image "{bild}"\n'
    t += "    m_aAuthoredLabels {\n     401100 401102\n    }\n    m_aAutoLabels {\n     THEME_CULTURAL ENTITYTYPE_COMPOSITION SIZE_L\n    }\n"
    t += f'    m_EntityChildrenBudgetCost {{\n     SCR_EntityBudgetValue "{{{guid("B")}}}" {{\n      m_BudgetType PROPS\n      m_Value {len(DELAR)}\n     }}\n    }}\n   }}\n   m_Flags 1793\n  }}\n'      # 769 som allt annat + ORIENT_CHILDREN (1024): utan den läggs delarna i ett plant plan och svävar i ojämn mark
    t += f'  SCR_EditorLinkComponent "{{{guid("L")}}}" {{\n   m_aEntries {{\n'
    for i, (n, x, z, v) in enumerate(DELAR):
        t += f'    SCR_EditorLinkEntry "{{{guid(f"L{i}")}}}" {{\n     m_Prefab "{epost(n)}"\n     m_vPosition {tal(x)} 0 {tal(z)}\n     m_vAngles 0 {tal(v)} 0\n     m_fScale 1\n    }}\n'
    t += "   }\n  }\n"
    P = [dict(far=-1, mesh="", pivot="", skala="1", pos="0 0 0", vink="0 0 0", flagga=258)]                  # 258 = spelets flagga: delarna följer marken var för sig
    for n, x, z, v in DELAR:
        i0 = len(P)
        r = bas(n)
        fil = r.split("}", 1)[1]
        for k, m in enumerate(gor_e.modeller(gor_e.las(fil), 257 if fil.startswith("Prefabs/Structures/") else 256)):
            P.append(dict(m, far=0, pos=f"{tal(x)} 0 {tal(z)}", vink=f"0 {tal(v)} 0") if k == 0 else dict(m, far=m["far"] + i0))
    t += f'  SCR_PreviewEntityComponent "{{{guid("P")}}}" : "{{6CADA7A88A6265FD}}Prefabs/Editor/Components/PreviewEntityComponentClass.ct" {{\n   m_bRuntime 0\n   m_aEntries {{\n'
    for i, m in enumerate(P):
        s = m["skala"]
        t += (f'    SCR_BasePreviewEntry "{{{guid(f"P{i}")}}}" {{\n     m_iParentID {m["far"]}\n     m_Mesh "{m["mesh"]}"\n     m_Flags {m["flagga"]}\n     m_Shape MESH\n'
              f'     m_iPivotID "{m["pivot"]}"\n     m_vScale {s} {s} {s}\n     m_vPosition {m["pos"]}\n     m_vAngles {m["vink"]}\n    }}\n')
    t += f'   }}\n  }}\n  Hierarchy "{{{guid("H")}}}" {{\n  }}\n  RplComponent "{{{guid("R")}}}" : "{{B193E926C1935A4C}}Prefabs/Editor/Components/Default_RplComponent.ct" {{\n  }}\n }}\n Flags 0x403 0\n}}\n'
    assert t.count("{") == t.count("}")
    return t


def krock(DELAR, matt):
    """Delar som står i varandra. matt(namn) = (minx, minz, maxx, maxz)."""
    def horn(d):
        n, x, z, v = d
        a, b, c, e = matt(n)
        co, si = math.cos(math.radians(v)), math.sin(math.radians(v))
        return [(x + p * co + q * si, z - p * si + q * co) for p, q in ((a, b), (c, b), (c, e), (a, e))]
    def isar(P, Q):
        for A in (P, Q):
            for i in range(4):
                nx, nz = A[(i + 1) % 4][1] - A[i][1], A[i][0] - A[(i + 1) % 4][0]
                p, q = [u * nx + w * nz for u, w in P], [u * nx + w * nz for u, w in Q]
                if max(p) < min(q) or max(q) < min(p):
                    return True
        return False
    H = [horn(d) for d in DELAR]
    return [(DELAR[i][0], DELAR[j][0]) for i in range(len(H)) for j in range(i) if not isar(H[i], H[j])]
