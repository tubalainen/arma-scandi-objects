"""Slitaget på stadskärnehusen: lätt, de är skötta. Putsen är ojämnt blekt och sotig under takfoten, taket har smuts och lite mossa, portarna är solblekta."""
import form
from form import at, MN
import patina as p
import ute
H = {"b": "House_Town_E_2I01", "k": "ShopHouse_E_2I01t_foodstore"}; E_ = "House_Town_E_2I01_Ext_"


def hus(k):
    n = H[k]; fas = 0. if k == "b" else 4.7; f = p.egen(ute.fasad, k == "k")
    p.vaggar(n, (E_ + "Front", E_ + "Back", E_ + "Sides"), "putsl", lambda x, z: .69, fas, lambda c, m: c[1] > .5 and not (c[1] > 11 and abs(c[0]) < 5.5), fot=False)
    p.plan(n, (E_ + "Details",), "pgolv", lambda c, m: c[1] > 8.2, 5.2, e=.006, fas=(fas / 9, .3))
    p.vaggar("sockel" + k, (MN("psock"),), "puts", lambda x, z: -.12, fas + 2.2, topp=False, mitt=False, tri=f)
    v = k == "k"
    with at(6.055, 0, 0, rz=-90):                                                                   # gavlarna: några lagningar, sprickor och rinnspår
        p.marke("spricka0", 3.2 - 2 * v, 6.4, .6, 1.1); p.marke("lag1", -2.6 + 3 * v, 3.1, 1.3, .9); p.rinn(1, -4.8, 9.2, 1.7, .4); p.rinn(2, 1.9, 10.4, 1.5, .4)
    with at(-6.0, 0, 0, rz=90):
        p.marke("spricka1", -2.2 + 3 * v, 4.8, .6, 1.2); p.marke("lag0", 2.9 - 2 * v, 2.2, 1.1, .8); p.rinn(3, 4.6, 9.0, 1.6, .4); p.rinn(0, -4.2, 8.8, 1.3, .4)
    with at(0, -8.23, 0, rz=180): p.rinn(0, -5.7, 8.4, 1.6, .4); p.marke("mossa0", -4.4, .80, 1.7, .22)
    with at(0, -6.52, 0, rz=180): p.marke("mossa1", 5.0, .80, 1.3, .22); p.rinn(1, 2.3, 8.6, 1.5, .4)
    with at(0, 7.54, 0): p.rinn(2 + v, -5.75, 7.4, 1.3, .3); p.rinn(1, 5.8, 7.4, 1.1, .3); p.marke("spricka0", -1.75, 6.0, .4, .8)


L = lambda s: (p.dorr, H["b"], f"Door_House_Town_E_A_{s}_EXT_COV_B")
SLIT = {"Slit_B": (hus, "b"), "Slit_K": (hus, "k"), "Slit_Door_House_Town_E_A_Left_EXT_COV_B": (*L("Left"), 0), "Slit_Door_House_Town_E_A_Right_EXT_COV_B": (*L("Right"), 1)}
