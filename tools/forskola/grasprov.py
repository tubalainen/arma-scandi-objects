"""Prov: vilka inställningar på en dekal eller modell tar bort kartans gräs? Nio varianter i rad på ängen vid flygfältet (steget gras)."""
import gen
ORIG = gen.ref("Assets/Decals/Dirt/Patch/Data/Decal_DirtPatch_01.emat")
PATCH = gen.ref("Prefabs/Decals/Dirt/Decal_Dirt_Patch_01.et")
MATTA, BAR = gen.egen(gen.mrel("matta")), gen.egen(gen.mrel("barmark"))


def dek(y=0., far=1.5, extra="", mat=ORIG, sk=4.):
    return lambda i: f' DecalEntity : "{PATCH}" {{\n  ID "5B0000000000{i:02X}01"\n  components {{\n   Hierarchy "{{5B0000000000{i:02X}02}}" {{\n   }}\n  }}\n  coords 0 {y:g} 0\n  angles -90 0 0\n  scale {sk:g}\n  FarPlane {far:g}\n{extra}  Mat "{mat}"\n }}\n'


V = [("som spelet", dek(), ""), ("TerrainOnly", dek(extra="  TerrainOnly 1\n"), ""), ("y 0,5 far 1,5", dek(.5), ""), ("y 0,5 far 0,35", dek(.5, .35), ""), ("matta", dek(mat=MATTA), ""), ("barmark SortBias", dek(mat=BAR), ""),
     ("matta y 3 far 7", dek(3, 7, mat=MATTA), ""), ("bara stran med occluder", None, "   ClutterOccluder 1\n"), ("stran, clip 1", None, "   ClutterOccluder 1\n   ClutterOccluderClipPlane 1\n")]
PLATS = [f"d{i} d_{i} 0.5 0 3" for i in range(len(V))] + ["r0 Staket_2m 0.5 0 3", "r1 Bord 0.5 0 3", "r2 Pelargon_01 0.5 0 3", "r3 Forrad 0.5 0 3", "r4 Grind 0.5 0 3"]
rel = lambda i: f"Prefabs/GrasProv/SO_GrasProv_{i}.et"
res = lambda i: f"{{5B1000000000{i:02X}00}}{rel(i)}"


def filer(src, skriv):
    k = "".join(f"  EntityPrefabResourceClass {p}{'' if p == 'PC' else ' : PC'} {{\n  }}\n" for p in ("PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"))
    for i, (_, d, m) in enumerate(V):
        mesh = f'  MeshObject "{{5B0000000000{i:02X}04}}" {{\n   Object "{gen.egen(gen.A + "/SO_Fsk_Grasmatta_01.xob")}"\n{m}  }}\n' if d is None else ""
        skriv(src / rel(i), f'GenericEntity {{\n ID "5B0000000000{i:02X}03"\n components {{\n{mesh}  Hierarchy "{{5B0000000000{i:02X}05}}" {{\n  }}\n }}\n' + (f' {{\n{d(i)} }}\n' if d else "") + "}\n")
        skriv(src / (rel(i) + ".meta"), f'MetaFileClass {{\n Name "{res(i)}"\n Configurations {{\n{k} }}\n}}\n')
    return [f"d_{i} {res(i)}" for i in range(len(V))]


def plan():
    L = ["2500 kam d4 0 16 22 0 0 0", "800 bild gp_alla"]
    for i in range(len(V)):
        L += [f"1800 kam d{i} 0 2.6 5.2 0 0 0", f"400 bild gp_{i}"]
    R = [f"r{i}" for i in range(5)]
    return L + [f"200 kvar {r} fore" for r in R] + [f"200 riv {r}" for r in R] + ["4000 kam r0 0 2 5 0 .3 0", "500 bild gp_riv"] + [f"200 kvar {r} rivet" for r in R]
