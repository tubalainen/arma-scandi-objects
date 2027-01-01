"""Enplansvillans spelfiler: egen stomme, dörrar och fönster ur spelet, rasar till egen ruin. Fem färger på samma modell."""
import re
import plan
PRE, A, P = "Enp", "Assets/Structures/Houses/Nordic/Enplansvilla", "Prefabs/Structures/Houses/Nordic/Enplansvilla"
UTESAKER = ("Tradbord", "Tradstol", "Klotgrill")
INNEYTOR = ("Enp_enspis", "Enp_enhall", "Enp_enkok", "Enp_envit", "Man_mhgron", "Man_mhtakv", "Man_mhlist", "Man_mhsteg", "Stad_golv_furu", "Stad_golv_schack", *(f"Stad_tapet_{b}" for b in "abcde"), "Fsk_farg", "Fsk_kakel")
MATT = ((-8.25, -.61, -8.40), (8.25, 7.30, 7.95))
VAGG = {"n": 0, "s": 180, "o": 90, "v": 270}
FARG = (("TegelRod", {"enpan": "Man_mhpan"}, "endorrt"), ("TegelGul", {"entegr": "Enp_entegg", "enmur": "Enp_entegg", "enspis": "Enp_entegg", "mhfod": "Enp_enfodb"}, "endorrt"), ("TegelVit", {"entegr": "Enp_entegv", "enmur": "Enp_entegv", "enspis": "Enp_entegv", "enpan": "Enp_enpans"}, "endorrb"),
        ("TraGron", {"entegr": "Enp_enbrad", "enpan": "Man_mhpan", "entak": "Enp_entakr"}, "endorrv"), ("TraGul", {"entegr": "Enp_enbradg", "enpan": "Man_mhpan", "entak": "Enp_entakr"}, "endorrt"))
BP, FP, VD = "Prefabs/Structures/BuildingParts/", "Prefabs/Structures/BuildingParts/Windows/", "Prefabs/Structures/Houses/Nordic/"


def bygg(s):
    from gen import imod, ref, f3
    KMAT = s.eget("Bst_fonster"); byggfil = "Prefabs/Structures/Core/"
    slot = lambda n, k: next((m for m in s.INFO[n]["mats"] if re.match(rf"SO_[A-Za-z]+_{k}_[0-9A-F]{{16}}$", m)), None)

    def del_(r, key, pos, yaw, karm="", kids=""):
        """Dörr eller fönster i huset. Hierarchy: annars blir den kvar i luften när huset rivs."""
        return f'  {s.klass(r)} : "{r}" {{\n   ID "{s.gid("ent:" + key)}"\n   components {{\n{karm}    Hierarchy "{{{s.gid("hier:" + key)}}}" {{\n    }}\n   }}\n   coords {f3(pos)}\n' + (f"   angles 0 {yaw % 360:g} 0\n" if yaw % 360 else "") + (f"   {{\n{kids}   }}\n" if kids else "") + "  }\n"

    def malat(rel, mat, tab="    "):
        """MeshObject med vår färg för en av spelets delar, med spelets egna ID."""
        from gen import V
        comp, idn, xob = None, {}, None
        for t in reversed(s.kedja(rel)):
            m = re.search(r'^  MeshObject "\{(\w+)\}"', t, re.M); comp = m[1] if m else comp; m = re.search(r'^  MeshObject .*?Object "\{\w+\}([^"]+)"', t, re.S | re.M); xob = m[1] if m else xob; idn.update({b: a for a, b in re.findall(r'MaterialAssignClass "\{(\w+)\}" \{\s+SourceMaterial "([^"]+)"', t)})
        finns = V.data(xob); par = {a: m for a, m in mat.items() if a.encode() + b"\0" in finns}; assert par, (rel, re.findall(rb"[\w/]{6,}", finns)[:40])
        return f'{tab}MeshObject "{{{comp}}}" {{\n{tab} Materials {{\n' + "".join(f'{tab}  MaterialAssignClass "{{{idn.get(a) or s.gid("mal:" + rel + a)}}}" {{\n{tab}   SourceMaterial "{a}"\n{tab}   AssignedMaterial "{m}"\n{tab}  }}\n' for a, m in par.items()) + f"{tab} }}\n{tab}}}\n"

    YS, YB = BP + "Doors/DoorSet_Village_E_01_R_EXT_ST_B_brown.et", BP + "Doors/Door_Village_E_A_RIGHT_EXT_ST_B_brown.et"; AS, AB = BP + plan.ALTDORR, BP + "Doors/Door_Office_E_Balcony_Right_SPE_ST_B.et"
    YI, AI = "56C4E4016207F20D", "566089F9F6E7CDE7"                          # bladets ID i spelets dörruppsättning

    def utat(n, rel, blad, id_, piv):
        """Spelets dörruppsättning som slår utåt: bara vinkeln är vänd."""
        return s.ut(f"{P}/Delar/SO_Enp_{n}_Ut.et", f'GenericEntity : "{ref(rel)}" {{\n {{\n  GenericEntity : "{ref(blad)}" {{\n   ID "{id_}"\n   components {{\n    DoorComponent "{{221C667A9F7D4B69}}" {{\n     AngleRange 90\n    }}\n    Hierarchy "{{7642683606C70747}}" {{\n     PivotID "{piv}"\n    }}\n   }}\n  }}\n }}\n}}\n')
    YD, AD = utat("Ytterdorr", YS, YB, YI, "socket_door_RIGHT"), utat("Altandorr", AS, AB, AI, "socket_door_RIGHT")
    UT, CP = s.ute("SO_Bst_fonster_x"), "Common/Materials/ColorPalette/Color_palette"; FB = "Assets/Structures/BuildingsParts/Windows/Data/window_white"
    FMAT = {"win_office_white": UT, "win_office_white_INT": KMAT, "win_office_white_90576C7DEA337E6A": UT, "win_office_white_INT_86DD5E38D3531FA5": KMAT, FB: UT, FB + "_INT": KMAT}
    lampor = "".join(s.barn(s.ljus("Ljus_Rum", 6.5), f"ljus:{i}", (q[0], q[1] - .35, q[2])) for i, q in enumerate(plan.LJUS))
    inne = s.inredning("SO_Enplansvilla", "", lampor); dfil = lambda n: s.spelfiler(n + ".emat")[0]
    for namn, byt, dorr in FARG:
        N = f"SO_Enplansvilla_01_{namn}"; mat = {slot("Fasad_A", a): (s.matref if a == "enspis" else s.ute)(f"SO_{b}_x") for a, b in byt.items()}; assert None not in mat; rm = {slot("Ruin_A", a): (s.matref if a == "enspis" else s.ute)(f"SO_{b}_x") for a, b in byt.items() if slot("Ruin_A", a)}
        dm = {}
        for m in ("Doors_Village_E", "Doors_Entrance_02"):
            for q in ("", "_INT"): dm[m + q] = s.dorrfarg(f"Dorr_{m.split('_')[1]}{q}_{namn}", dfil(m + q), f"Enp_{dorr}", (1, 2))
        dm["Assets/Structures/BuildingsParts/Doors/Data/Doors_Village_E"] = dm["Doors_Village_E"]
        kids = s.delar(["Slit_A", "Slit_I"])
        for i, (r, c, y, so) in enumerate(plan.UT):
            d = (plan.RZ if so == "d" else plan.NZ if r in "ns" else plan.BX) - plan.T / 2; d = d if r in "no" else -d; x, z = (c, d) if r in "ns" else (d, c)
            if so in plan.FONSTER: w = FP + plan.FONSTER[so]; kids += del_(ref(w), f"fonster:{i}", (x, y + plan.MATT[so][1] / 2, z), VAGG[r] + 180, malat(w, FMAT))
            else:
                D, S, B, I, m = (YD, YS, YB, YI, dm) if so == "d" else (AD, AS, AB, AI, FMAT)
                kids += del_(D, f"ytterdorr:{i}", (x, y, z), VAGG[r] + 180, malat(S, m), f'    GenericEntity {{\n     ID "{I}"\n     components {{\n{malat(B, m, "      ")}     }}\n    }}\n')
        for i, (x, y, z, yaw, h) in enumerate(plan.innerdorrar()): kids += del_(imod(VD + f"Radhus/SO_Radhus_Innerdorr{'_H' if h else ''}.et"), f"innerdorr:{i}", (x, y, z), yaw)
        ruin = s.ut(f"{P}/Delar/{N}_Ruin.et", f'StaticModelEntity : "{ref(byggfil + "BuildingRuin_base.et")}" {{\n ID "{s.gid("ruin")}"\n components {{\n  MeshObject "{{5CAE9B8B9983D35F}}" {{\n   Object "{s.xob("Ruin_A")}"\n{s.assigns(rm, "ruin:")}  }}\n }}\n}}\n')
        s.MATT[N] = MATT; s.ut(f"{P}/{N}.et", f'''SCR_DestructibleBuildingEntity : "{ref(byggfil + "Building_Base.et")}" {{
 ID "{s.gid("hus:" + namn)}"
 components {{
  MeshObject "{{506EDA9D46FC6C06}}" {{
   Object "{s.xob("Fasad_A")}"
{s.assigns(mat, "hus:mat:")}   LODFactors {{
    500 75 3
   }}
  }}
  RigidBody "{{506EDA9CBE1B57FF}}" {{
   ModelGeometry 1
   Static 1
  }}
  SCR_DestructibleBuildingComponent "{{{s.gid("cmp:dst")}}}" : "{ref(byggfil + "Destruction/DestructibleBuildingComponent_Wood_Huge.ct")}" {{
   m_aEffects {{
    SCR_TimedPrefab Prefab_Ruins_01 {{
     m_bPersistent 1
     m_sRuinsPrefab "{ruin}"
    }}
   }}
  }}
 }}
 {{
{kids}  GenericEntity : "{inne}" {{
   ID "{s.gid("ent:inne")}"
   coords 0 0 0
  }}
 }}
}}
''')
