"""Fontänens material, delas av gen_miljo.py och preview.py. Egna namn: inget annat objekt använder dem."""
SD = "Assets/_SharedData/"
# namn: (texturens stam, linjär färg, upprepning per UV-enhet (2 m), strävhet x, metall x)
MAT = {
    "FontJarn": (SD + "Metal/ST_Metal_Hammer_01", (.104, .185, .138), 3, 1.15, .25),        # gjutjärn, målat i parkgrönt
    "FontJarnKant": (SD + "Metal/ST_Metal_Hammer_01", (.18, .25, .195), 3, 1.0, .35),     # kanter där färgen är nött
    "FontSten": (SD + "Stone/Granite_01", (.62, .60, .57), 2, 1.1, 0),
    "FontStenVat": (SD + "Stone/Granite_01", (.13, .155, .125), 2, 1.25, 0),                   # insidan: mörkare, lite alger
    "FontLovGul": (SD + "Stone/Granite_01", (.62, .36, .05), 6, 1, 0),
    "FontLovRod": (SD + "Stone/Granite_01", (.46, .13, .035), 6, 1, 0),
    "FontLovBrun": (SD + "Stone/Granite_01", (.22, .115, .05), 6, 1.1, 0),
}
VATTEN = ("FontVatten", "FontStrale")                                       # genomskinliga, egna mallar i gen_miljo.py
