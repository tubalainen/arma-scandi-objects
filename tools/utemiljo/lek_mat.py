"""Lekplatsens material, delas av gen_lekplats.py och lek_preview.py. Egna namn: inget annat objekt använder dem."""
SD = "Assets/_SharedData/"
# namn: (texturens stam (egen = SO_...), linjär färg, upprepning per UV-enhet, strävhet x, metall x)
MAT = {
    "LekTra": ("SO_Utemiljo_LekTra", (.418, .463, .59), 1, 1, 0), "LekAnde": ("SO_Utemiljo_LekAnde", (.38, .41, .48), 1, 1, 0), "LekSand": ("SO_Utemiljo_LekSand", (.46, .52, .58), 1, 1, 0),
    "LekStal": (SD + "Metal/ST_Metal_Galv_01", (.36, .37, .385), 4, 1.5, .5), "LekRostfri": (SD + "Metal/ST_Metal_Stainles01_1m", (.30, .30, .295), 2, 1.5, 1),
    "LekGummi": (SD + "Rubber/ST_Rubber_Aged01_1m", (.055, .055, .058), 2, 1.15, 0),
    "LekGul": ("SO_Utemiljo_LekPlast", (.72, .42, .035), 2, 1, 0), "LekRod": ("SO_Utemiljo_LekPlast", (.46, .035, .028), 2, 1, 0),
    "LekBla": ("SO_Utemiljo_LekPlast", (.030, .125, .36), 2, 1, 0), "LekBrun": ("SO_Utemiljo_LekPlast", (.19, .085, .038), 2, 1, 0),
}
