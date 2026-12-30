r"""Residensstadens torg: planen, i samma mått som Stora torget i Karlstad. Bara torget, inga hus.

Källor (lästa 2026-12-30): OpenStreetMap (ODbL) för lägen och mått, foton på Wikimedia Commons bara att titta på.
u = meter österut från statyns gamla plats, v = meter norrut, torgets egna axlar (långsidan har bäring 92 grader).
I spelet: fram är +Z (mot skolan), +X är åt vänster sett framifrån. x = -v, z = u - MITT."""
MITT = 32.0                                                                 # halvvägs mellan gatan vid rådhuset (u -32) och gatan vid skolan (u 96)
LANG, BRED = 128.0, 52.0                                                    # stenläggningen, mellan gatorna runt om. Husen står 169 x 100 m isär
FACK = 16.0                                                                 # en stenlagd platta är 16 m lång: 8 stycken på längden
p = lambda n, u, v, r=0: (n, round(-v, 2), round(u - MITT, 2), r)           # r = 0 tittar mot skolan, 90 mot söder (+X)
LINDAR = [p("Lind_Klippt", u, v) for v in (22.45, -22.2) for u in (-18.9, -13.1, -7.0, -.9, 5.6, 11.9, 18.0, 24.4)] + [p("Lind_Klippt", 94.4, v) for v in (21.5, 15.0, 8.8, 2.3, -4.1, -10.1, -16.3)]
LYKTOR = [p("Torglykta", u, v) for v in (16.5, -17.7) for u in (-27.7, -20.1, -8.0, 3.8, 15.4, 27.8)] + [p("Torglykta", 92.6, v) for v in (19.0, 6.3, -6.8, -18.7)]
STATY = [p("Svardsbryterskan", 0, 0)] + [p("Stenbank", u, v, r) for u, v, r in ((.5, -5.2, 90), (-.4, 4.9, 90), (6.1, .6, 0), (-6.0, -.3, 0))]
FLAGG = [p("Torgflagga", u, v) for u in (-9.5, 9.5) for v in (9.5, -9.5)]   # läget uppskattat från foton
VATTEN = [p("Torgfontan", 64.8, .6)] + [p("Trabank", u, v, r) for u, v, r in ((59.9, -2.6, 90), (64.8, -2.5, 90), (69.4, -2.4, 90), (60.0, 3.9, 270), (64.5, 4.1, 270), (69.2, 4.3, 270))]
SKOLA = [p("Torgkiosk", 87.4, 10.0, 180), p("Torgkiosk", 87.4, -9.8, 180), p("Vagbank", 54.5, .6, 90)] + [p("Blomtrad", u, v, r) for u, v, r in ((52.0, 8.6, 0), (52.0, -8.2, 180), (77.0, 6.4, 90), (77.0, -5.6, 270))]
SKYDD = [p("Busskur", u, v, r) for u, v, r in ((55.4, -23.4, 90), (68.9, -23.4, 90), (52.7, 23.6, 270), (67.1, 23.7, 270))]
KORGAR = [p("Papperskorg", u, v) for u, v in ((-9.7, 15.2), (42.6, 21.8), (54.3, 12.9), (73.4, -4.8), (78.0, 14.0))]
BODAR = [p("Torgstand_Rod", 13.0, 12.6, 90), p("Torgstand", 18.0, 12.9, 94), p("Torgstand_Rod", 23.2, 12.5, 88), p("Torgstand_Bla", 32.6, -13.0, 270), p("Torgstand_Rod", 26.8, -13.4, 273), p("Torgstand_Tomt", 38.2, -12.8, 266)]
DELAR = STATY + FLAGG + LINDAR + LYKTOR + VATTEN + SKOLA + SKYDD + KORGAR + BODAR
if __name__ == "__main__":
    import collections
    print(len(DELAR), "delar", dict(collections.Counter(d[0] for d in DELAR)))
