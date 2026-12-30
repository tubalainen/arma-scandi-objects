"""Transformatorstationernas egna material, samma form som brand/mat.py. Alla namn börjar på n: tabellerna delar namnrymd. Brandstationens och förskolans material används också."""
SD = "Assets/_SharedData/"
PU, PL, TE = SD + "Plaster/ST_Plaster_Clean_White_01", SD + "Metal/ST_MetalPaint_Mate_1m", SD + "Brick/ST_Bricks_Clean_01"
MAT = {
    "ntorn": (PU, (.52, .455, .315), 1, 1, 0, "plaster"), "nljus": (PU, (.50, .465, .37), 1, 1, 0, "plaster"), "ninne": (PU, (.42, .42, .355), 1, 1, 0, "plaster"), "nsock": (PU, (.235, .23, .215), 1, 1, 0, "plaster"), "nbrost": (PU, (.155, .215, .165), 1, .75, 0, "plaster"),
    "ntegel": (TE, (.33, .142, .097), 1, 1, 0, "brick"), "ntegel_mork": (TE, (.25, .095, .065), 1, 1, 0, "brick"), "ntegel_gul": (TE, (.47, .385, .215), 1, 1, 0, "brick"),
    "nsten": (PU, (.225, .088, .060), 1, 1, 0, "brick"), "nsten2": (PU, (.265, .112, .078), 1, 1, 0, "brick"), "nbruk": (PU, (.33, .30, .25), 1, 1, 0, "brick"), "nbetong": (PU, (.315, .31, .285), 1, 1, 0, "concrete"),
    "ntakrod": (PL, (.190, .040, .026), 1, 2.7, 0, "metal"), "ntaksvart": (PL, (.045, .047, .049), 1, 2.4, 0, "metal"),
    "ngron": (PL, (.045, .092, .062), 1, 1.4, 0, "metal"), "ngra": (PL, (.17, .185, .185), 1, 1.4, 0, "metal"), "nskap": (PL, (.185, .22, .175), 1, 1.4, 0, "metal"),
    "nnat": ("Nat_Nat", None, 1, 1, .3, "metal"), "ngraf": ("Nat_Grafik", None, 1, 1, 0, "metal"),
}
