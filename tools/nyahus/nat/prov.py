import provgem
S = "TransformerStation_E_0"
PLATS, plan, VANILJ = provgem.gor("nat", {"t": ("Natstation_01", "TransformerSubstation_01"), "r": ("Natstation_02", "TransformerSubstation_01"), "s": ("Stallverk_01", S + "1"), "n": ("Stallverk_02", S + "2")}, 18, vanilj={"nat": (f"Prefabs/Structures/Infrastructure/Power/{S}1/{S}1.et", "s")})
