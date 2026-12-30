r"""Färdiga platser i Game Master (torget och domarringen), byggda som spelets egna platser (SCR_EditorLinkComponent).

Varje del är ett eget föremål: den ställer sig efter marken där den står, går att flytta och går att riva.
Ingen egen stenläggning. Fram är +Z, och +X är åt vänster sett framifrån."""
import math, os
import residens

# Tre torg med olika storlek, form och pynt (ägaren 2026-12-30: "minst tre. Gärna i olika storlekar och med olika pynt").
# Varje rad: prefab, x, z, vridning (0 = framsidan mot +Z, 90 = mot +X)
mot = lambda x, z, mx=0, mz=0: round(math.degrees(math.atan2(mx - x, mz - z))) % 360      # vridningen som tittar mot en punkt
rad = lambda n, *P: [(n, x, z, v) for x, z, v in P]
STOR = [("Fontan_01", 0, 0, 0), ("Grundlaggaren", 1.2, -8.7, 356),                # cirka 30 x 24 m: högtidligt, runt fontänen
        *rad("Blomurna_Pense", (3.4, -8.0, 0), (-1.2, -8.3, 0)),
        *rad("Parksoffa_01", *((x, z, mot(x, z)) for x, z in ((3.7, 4.1), (-4.0, 3.9), (5.5, -1.2), (-5.7, .2))), (-7.8, -5.9, 0), (9.6, 4.0, 215)),
        ("Rabatt_Rund_Sommar", 8.6, -4.6, 20), ("Rabatt_Rund_Sommar", -9.4, 4.4, 75),
        ("Rabatt_Ande_Sommar", -9.9, -7.6, 180), ("Rabatt_Rak_Sommar", -8.9, -7.6, 0), ("Rabatt_Rak_Sommar", -6.9, -7.6, 0), ("Rabatt_Ande_Sommar", -5.9, -7.6, 0),
        *rad("Gatlykta_02", (5.6, -10.4, 0), (-3.9, -10.6, 0)), *rad("Gatlykta_01", *((x, z, mot(x, z)) for x, z in ((13.2, -7.4), (-13.4, -4.2), (12.6, 7.4), (-12.2, 8.6)))),
        *rad("Pollare_01_Kedja", (5.2, 11.4, 0), (7.2, 11.4, 0), (9.2, 11.4, 0), (-13.0, 11.4, 0), (-11.0, 11.4, 0)), *rad("Pollare_01", (11.2, 11.4, 0), (-9.0, 11.4, 0), (3.0, 11.4, 0), (.8, 11.4, 0), (-6.8, 11.4, 0))]
DAG = [("Torgstand", 6.7, -5.5, 4), ("Torgstand_Rod", 2.5, -5.2, 357), ("Torgstand_Bla", 8.5, -1.1, 266), ("Torgstand", 8.3, 3.2, 274), ("Torgstand_Tomt", -1.7, -5.8, 2),      # cirka 20 x 16 m: torgdag, stånden i vinkel och handeln i mitten
       ("Torgtanten", 2.2, .6, 25), ("Torgklocka", -2.7, 5.5, 14), ("Cykelstall", -8.6, -1.6, 90), ("Cykelstall_Tomt", -8.7, 1.6, 90),
       ("Parksoffa_01", -5.2, 4.6, 118), ("Parksoffa_01", -5.6, -6.2, 8), ("Blomurna_Pelargon", -5.9, 6.0, 0), ("Blomurna_Pelargon", -7.2, -6.0, 0),
       ("Gatlykta_01", 5.6, 6.3, 205), ("Gatlykta_01", -8.6, -6.6, 52)]
LILLA = [("Fontan_02", 1.5, .9, 0), ("Lommannen", -2.7, -2.9, 28),              # cirka 12 x 10 m: liten vrå med vatten
         ("Parksoffa_01", 1.9, -2.6, 352), ("Parksoffa_01", 4.6, 1.5, 262),
         ("Blomurna_Pelargon", 3.6, -2.5, 0), ("Blomurna_Pelargon", 4.7, 3.2, 0), ("Blomurna_Pelargon", -2.6, 3.1, 0), ("Gatlykta_01", 5.1, -3.6, 312)]
RING = [(f"Domarsten_0{1 + i * 2 % 3}", round(4.6 * math.sin(2 * math.pi * i / 9), 2), round(4.6 * math.cos(2 * math.pi * i / 9), 2), (40 * i + (0, 23, -17, 31, 9, -28, 14, -8, 37)[i]) % 360) for i in range(9)]      # nio stenar, udda antal som i de riktiga
# Residensstadens torg (residens.py): 128 x 52 m. Utan sten följer varje del marken. Med sten är allt en enda stel, vågrät platta med delarna ovanpå: för plan mark.
ANNAN = {n: f"Prefabs/Props/Nordic/Utemiljo/SO_{n}.et" for n in ("Flaggstang_Flagga", "Busskur_Tra_01", "Busskur_Glas_01")}       # finns redan i modden
_S = {"Svardsbryterskan": "Svardsbryterskan_Torg", "Trabank": "Parksoffa_01", "Torgflagga": "Flaggstang_Flagga", "Busskur": "Busskur_Glas_01"}
RES, STENYTA, _i = [], .10, 0
for _n, _x, _z, _v in residens.DELAR:
    if _n == "Lind_Klippt":                                                 # tre olika träd, aldrig två lika intill varandra, och vartannat vänt
        _n, _v, _i = f"Lind_Klippt_0{1 + _i % 3}", (_v + (90 if abs(_x) > 20 and _z < 50 else 0) + 180 * (_i // 3 % 2)) % 360, _i + 1
    if _n in ("Torgfontan", "Vagbank"):                                     # fontänen ligger längs torget mellan sofforna, vågbänken på tvären framför
        _v = 90 if _n == "Torgfontan" else 0
    RES.append((_S.get(_n, _n), _x, _z, _v))
STELA = {"SO_Torg_Residensstaden_Sten"}
FINNS = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.tmp/miljo/fbx/ut_staty_svh.json"))
PLATSER = {"SO_Torg_Stortorget": ("Stortorget: fontän, staty och blommor (30 x 24 m)", STOR, "torgstor"), "SO_Torg_Torgdagen": ("Torgdagen: torgstånd, klocka och cyklar (20 x 16 m)", DAG, "torg"),
           "SO_Torg_Lilla": ("Lilla torget: liten fontän och Lommannen (12 x 10 m)", LILLA, "torglilla"),
           "SO_Domarring_01": ("Domarring, nio stenar (stone circle)", RING, "domring")}
if FINNS:
    PLATSER["SO_Torg_Residensstaden"] = ("Residensstadens torg: staty, fontän och lindar, utan stenläggning (128 x 52 m)", RES, "restorg")
    PLATSER["SO_Torg_Residensstaden_Sten"] = ("Residensstadens torg med stenläggning, för plan mark (128 x 52 m)", [("Residens_Golv", 0, 0, 0)] + RES, "restorgsten")      # titel, delar, provets kortnamn
rel = lambda namn: f"PrefabsEditable/Auto/Compositions/Nordic/Miljo/E_{namn}.et"


def text(namn, gor_e, bas, epost, guid, bild=""):
    """bas(namn) = prefabens "{GUID}sökväg", epost(namn) = Game Master-filens, guid(nyckel) = 16 hextecken."""
    TITEL, DELAR, _ = PLATSER[namn]
    tal = lambda v: f"{v:g}"
    STEL = namn in STELA
    hojd = lambda n: tal(STENYTA) if STEL and n != "Residens_Golv" else "0"
    t = f'GenericEntity {{\n ID "{guid("ID")}"\n components {{\n'
    t += f'  SCR_EditableEntityComponent "{{{guid("E")}}}" : "{{996046FE206C699A}}Prefabs/Editor/Components/Default_SCR_EditableEntityComponent.ct" {{\n'
    t += f'   m_UIInfo SCR_EditableEntityUIInfo "{{5298E609432D192D}}" {{\n    Name "{TITEL}"\n    m_Image "{bild}"\n'
    t += "    m_aAuthoredLabels {\n     401100 401102\n    }\n    m_aAutoLabels {\n     THEME_CULTURAL ENTITYTYPE_COMPOSITION SIZE_L\n    }\n"
    t += f'    m_EntityChildrenBudgetCost {{\n     SCR_EntityBudgetValue "{{{guid("B")}}}" {{\n      m_BudgetType PROPS\n      m_Value {len(DELAR)}\n     }}\n    }}\n   }}\n   m_Flags {833 if STEL else 1793}\n  }}\n'      # 769 som allt annat + ORIENT_CHILDREN (1024): utan den läggs delarna i ett plant plan och svävar i ojämn mark
    t += f'  SCR_EditorLinkComponent "{{{guid("L")}}}" {{\n   m_aEntries {{\n'
    for i, (n, x, z, v) in enumerate(DELAR):
        t += f'    SCR_EditorLinkEntry "{{{guid(f"L{i}")}}}" {{\n     m_Prefab "{epost(n)}"\n     m_vPosition {tal(x)} {hojd(n)} {tal(z)}\n     m_vAngles 0 {tal(v)} 0\n     m_fScale 1\n    }}\n'
    t += "   }\n  }\n"
    P = [dict(far=-1, mesh="", pivot="", skala="1", pos="0 0 0", vink="0 0 0", flagga=257 if STEL else 258)]                  # 258 = spelets flagga: delarna följer marken var för sig
    for n, x, z, v in DELAR:
        i0 = len(P)
        r = bas(n)
        fil = r.split("}", 1)[1]
        for k, m in enumerate(gor_e.modeller(gor_e.las(fil), 257 if fil.startswith("Prefabs/Structures/") else 256)):
            P.append(dict(m, far=0, pos=f"{tal(x)} {hojd(n)} {tal(z)}", vink=f"0 {tal(v)} 0") if k == 0 else dict(m, far=m["far"] + i0))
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
    return [(DELAR[i][0], DELAR[j][0]) for i in range(len(H)) for j in range(i) if not isar(H[i], H[j]) and not (DELAR[i][0][:6] == DELAR[j][0][:6] in ("Rabatt", "Pollar", "Lind_K"))]      # rabattens delar och pollarna med kedja ska sitta ihop
