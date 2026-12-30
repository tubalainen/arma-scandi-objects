import provgem
D = "DeerStand_01"
provgem.kameror = lambda hus: ({k + n: v for k in "ad" for n, v in {"_fram": ("-7.5 1.75 11.5", "0 4 0"), "_bak": ("8.5 1.75 -11", "0 4 0"), "_hytt": ("3.6 6.6 -4.6", "0 6.1 -.2"), "_tak": ("-4 9.6 4.6", "0 6.7 0")}.items()}, {k + "_i_hytt": ("-.75 6.45 .95", ".45 5.45 -.65") for k in "ad"})
PLATS, plan, VANILJ = provgem.gor("jakt", {"a": ("Jakttorn_01", D), "d": ("Jakttorn_02", D)}, 10, vanilj={"torn": (f"Prefabs/Structures/Forest/DeerStands/{D}.et", "a")})
