import provgem
_k = provgem.kameror
provgem.kameror = lambda hus: [{("l_i_" + n[2:] if n.startswith("i_") else "l_" + n): v for n, v in d.items()} for d in _k(hus)]          # kamerorna heter fram, bak och i_vast: lägg till husets bokstav
def _dela(hus): a = {**provgem_k(hus)[0], **provgem_k(hus)[1]}; return {n: v for n, v in a.items() if "_i_" not in n}, {n: v for n, v in a.items() if "_i_" in n}
provgem_k, provgem.kameror = provgem.kameror, _dela
PLATS, plan, VANILJ = provgem.gor("loge", {"l": ("Loge_01", "Hayloft_E_01_wood")}, 22, vanilj={"lada": ("Prefabs/Structures/Agriculture/Hayloft/Hayloft_E_01/Hayloft_E_01_wood.et", "l")})
