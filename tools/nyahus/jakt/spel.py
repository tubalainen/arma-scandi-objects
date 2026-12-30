"""Jakttornens spelfiler: obehandlat virke med plåttak och faluröd panel med papptak, på spelets jakttorn. Tornet rivs med spelets virkeshög, som inte har någon egen ruin."""
PRE, A, P = "Jakt", "Assets/Structures/Nordic/Jakttorn", "Prefabs/Structures/Nordic/Jakttorn"
K, D = "Prefabs/Structures/Forest/DeerStands/DeerStand_01", "Assets/Structures/Forest/DeerStands/DeerStand_01/Data/DeerStand_01_wood.emat"
MATT = ((-1.6, -.67, -1.6), (1.6, 7.95, 2.55))


def bygg(s):
    from gen import ref
    tr = next(p for p in s.spelfiler("ST_WoodPlain_Rough_01_BCR.edds")).replace("_BCR.edds", ""); w = {}                # ett enda grånat virke i hela tornet
    for i, m in ((1, 1.25), (2, 1.2), (3, 1.05), (4, 1.3)): w.update({f"Color_{i}": " ".join(f"{x * m:.4g}" for x in (.136, .119, .09)) + " 1", f"BCR_{i}": f'"{ref(tr + "_BCR.edds")}"', f"NMO_{i}": f'"{ref(tr + "_NMO.edds")}"'})
    virke = s.arv(f"{A}/Data/SO_Jakttorn_Virke.emat", D, {**w, "MudOpacity": .5, "DirtOpacity": .4}); mat = {"DeerStand_01_wood": virke}
    ben = s.ut(f"{P}/Delar/SO_Jakttorn_Ben.et", f'GenericEntity : "{ref(K + "_struts.et")}" {{\n ID "51D89213AD479A84"\n components {{\n  MeshObject "{{5111E74D5E891458}}" {{\n{s.assigns(mat, "ben:")}  }}\n }}\n}}\n')
    for v, namn in (("A", "SO_Jakttorn_01"), ("B", "SO_Jakttorn_02")):
        s.hus(namn, K + ".et", mat, "5DA867F37316B77C", None, None, s.delar([f"Fasad_{v}", f"Slit_{v}"]), matt=MATT, extra=f'  BaseSlotComponent "{{5196D02A5385672E}}" {{\n   EntityPrefab "{ben}"\n  }}\n')
