"""Svenska skyltserien (ärende 75): vilka märken som finns, deras mått och rutor i den gemensamma texturen. Delas av texturen, modellerna och prefaberna.
Mått i meter efter TSFS 2019:74, storlek normal: triangel och stopp 0,90, runda och övergångsställe 0,60, kryssmärke 1,35 x 0,20."""
W, H = 4096, 2048                                                           # texturen
# namn: (form, mått, ruta i texturen x, y, sida i pixlar)
S, T = 512, 768
SERIE = {}
RUND = [f"Hastighet_{v}" for v in range(30, 130, 10)] + ["Cykelbana", "Gangbana", "Gang_Cykelbana"]
for i, n in enumerate(RUND + ["Overgangsstalle"]):
    SERIE[n] = ("rund" if n in RUND else "fyrkant", .60, (i % 8) * S, (i // 8) * S, S)
for i, (n, f) in enumerate((("Varning_Overgangsstalle", "triangel"), ("Jarnvag_Bommar", "triangel"), ("Jarnvag_Utan_Bommar", "triangel"), ("Vajningsplikt", "triangel_ner"), ("Stopp", "atta"))):
    SERIE[n] = (f, .90, i * T, 2 * S, T)
KRYSS = ("Kryssmarke", 1.35, .20, (0, 1792, 1152, 171))                     # en arm: 1,35 x 0,20 m
STAL = (1216, 1808, 1408, 224)                                              # förzinkat stål: baksida, skenor, stolpe (upprepas inte)
BAKSIDA = (3076, 516, 1016, 504)                                           # valsad plåt, samma skala åt båda håll (530 px per meter)
BETONG = (2688, 1808, 800, 224)
SVART = (3552, 1808, 224, 224)                                              # plastlock och buntband
MARG = 10                                                                   # pixlar runt märket i rutan

# Fler märken (2027-01-01): varningsmärken, huvudled, anvisnings- och upplysningsmärken, i två egna texturer V och U i samma storlek som den första.
# namn: (form, bredd, höjd, textur, (x, y, bredd, höjd i pixlar)). Storlek normal i TSFS 2019:74.
FLER = {}
VARNING = ["Kurva_Vanster", "Kurva_Hoger", "Kurvor", "Avsmalnande_Vag", "Ojamn_Vag", "Farthinder", "Slirig_Vag", "Gaende", "Barn", "Cyklande", "Alg", "Vagarbete", "Trafiksignal", "Motande_Trafik", "Vagkorsning", "Korsning_Huvudled", "Cirkulation", "Annan_Fara"]
for i, n in enumerate(VARNING):
    FLER["Varning_" + n] = ("triangel", .90, .90, "V", (i % 7 * 576, i // 7 * 576, 576, 576))
x = 0
for n, form, b, h, p, q in (("Huvudled", "romb", .40, .40, 320, 320), ("Huvudled_Upphor", "romb", .40, .40, 320, 320), ("Motesplats", "skylt", .40, .40, 320, 320), ("Parkering", "skylt", .40, .40, 320, 320),
                            ("Atervandsvag", "skylt", .40, .50, 256, 320), ("Busshallplats", "skylt", .40, .20, 384, 192), ("Taxi", "skylt", .45, .30, 384, 256), ("Enkelriktat", "skylt", .75, .30, 640, 256)):
    FLER[n] = (form, b, h, "V", (x, 1728, p, q))
    x += p
SERVICE = ["Sjukhus", "Industriomrade", "Flygplats", "Information", "Bensinstation", "Servering", "Restaurang", "Hotell", "Vandrarhem", "Stuga", "Campingplats", "Rastplats", "Badplats", "Toalett", "Sevardhet"]
for i, n in enumerate(SERVICE + ["Gagata"]):
    FLER[n] = ("skylt", .80, .80, "U", (i % 8 * 512, i // 8 * 512, 512, 512))
FLER["Gagata"] = ("skylt", .60, .60, "U", FLER["Gagata"][4])
for i, n in enumerate(("Motorvag", "Motorvag_Upphor", "Motortrafikled", "Motortrafikled_Upphor")):
    FLER[n] = ("skylt", .60, .80, "U", (i * 480, 1024, 480, 640))
for i, n in enumerate(("Tatort", "Tatort_Upphor")):
    FLER[n] = ("skylt", 1.20, .60, "U", (1920, 1024 + 512 * i, 1024, 512))
FLER["Fartkamera"] = ("skylt", .60, .60, "U", (2944, 1024, 512, 512))
HORN = 26                                                                   # rundade hörn i enheten 500 = bredden, gånger 0,6 för den breda tätortsskylten
