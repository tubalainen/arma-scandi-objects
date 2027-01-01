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
