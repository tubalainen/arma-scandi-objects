"""Mansardhusets spelfiler: egen stomme, dörrar och fönster ur spelet, rasar till egen ruin. Tre färger på samma modell."""
import re
import plan
PRE, A, P = "Man", "Assets/Structures/Houses/Nordic/Mansard", "Prefabs/Structures/Houses/Nordic/Mansard"
INNEYTOR = ("Man_mhgul", "Man_mhgron", "Man_mhtakv", "Man_mhlist", "Man_mhsteg", "Stad_golv_furu", "Stad_golv_schack", *(f"Stad_tapet_{b}" for b in "abcde"), "Fsk_farg", "Fsk_kakel")
MATT = ((-5.74, -.61, -5.99), (5.74, 8.68, 6.57))
VAGG = {"n": 0, "s": 180, "o": 90, "v": 270}
FARG = (("Rod", {"mhpan": "Verk_vpan"}, "mhdorr"), ("Gul", {"mhpan": "Man_mhpang"}, "mhdorrb"), ("Vit", {"mhfod": "Man_mhfodg"}, "mhdorrg"))
BP, FP, VD = "Prefabs/Structures/BuildingParts/", "Prefabs/Structures/BuildingParts/Windows/", "Prefabs/Structures/Houses/Nordic/"


def bygg(s):
    from gen import imod, ref, f3
    KMAT = s.eget("Bst_fonster"); byggfil = "Prefabs/Structures/Core/"
    slot = lambda n, k: next(m for m in s.INFO[n]["mats"] if m.startswith(f"SO_Man_{k}_"))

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

    WF, WG = FP + "Win_Mountain/Win_Mountain_A_90x142_22_B.et", FP + "Win_village_E_A/Win_village_e_a_70x72_1_B.et"
    YD = imod(VD + "Villa60/Doors/SO_DoorSet_Village_E_01_R_EXT_COV_B_brown_Ut.et"); YS, YB = BP + "Doors/DoorSet_Village_E_01_R_EXT_COV_B_brown.et", BP + "Doors/Door_Village_E_A_RIGHT_EXT_COV_B.et"
    FB = "Assets/Structures/BuildingsParts/Windows/Data/window_white"; UT = s.ute("SO_Bst_fonster_x")
    FMAT = {"win_mountain_wood_brown": UT, "win_mountain_wood_brown_INT": KMAT, "Color_palette": UT, FB: UT, FB + "_INT": KMAT, "Common/Materials/ColorPalette/Color_palette_GREY_17_S0_R0": UT}
    lampor = "".join(s.barn(s.ljus("Ljus_Rum", 6.5), f"ljus:{i}", (q[0], q[1] - .35, q[2])) for i, q in enumerate(plan.LJUS))
    inne = s.inredning("SO_Mansard", "", lampor); dfil = lambda n: s.spelfiler(n + ".emat")[0]
    for namn, byt, dorr in FARG:
        N = f"SO_Mansard_01_{namn}"; mat = {slot("Fasad_A", a): s.ute(f"SO_{b}_x") for a, b in byt.items()}; rm = {slot("Ruin_A", a): s.ute(f"SO_{b}_x") for a, b in byt.items()}
        dm = {"Doors_Village_E": s.dorrfarg(f"Dorr_{namn}", dfil("Doors_Village_E"), f"Man_{dorr}", (1, 2)), "Doors_Village_E_INT": s.dorrfarg(f"Dorr_Inne_{namn}", dfil("Doors_Village_E_INT"), f"Man_{dorr}", (1, 2))}; dm["Assets/Structures/BuildingsParts/Doors/Data/Doors_Village_E"] = dm["Doors_Village_E"]
        kids = s.delar(["Slit_A", "Slit_I"])
        for i, (r, c, y, so) in enumerate(plan.UT):
            d = (plan.NZ if r in "ns" else plan.BX) - plan.T / 2; d = d if r in "no" else -d; x, z = (c, d) if r in "ns" else (d, c)
            if so in "fg":
                w = WF if so == "f" else WG; kids += del_(ref(w), f"fonster:{i}", (x, y + plan.MATT[so][1] / 2, z), VAGG[r] + 180, malat(w, FMAT))
            else: kids += del_(YD, f"ytterdorr:{i}", (x, y, z), VAGG[r] + 180, malat(YS, dm), f'    GenericEntity {{\n     ID "5564931ADBF597B6"\n     components {{\n{malat(YB, dm, "      ")}     }}\n    }}\n')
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
