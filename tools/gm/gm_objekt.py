"""Vad som ska ligga i Game Master-fliken "Swedish Objects": hus och föremål ur objektlista\\objekt.json
plus tavlor, affischer, foton och mattor. Bara det som finns på disk och inte är undantaget ur den
publika versionen (tools\\publicering\\undantag.json). Körs den ensam skriver den ut listan."""
import fnmatch, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mod/SkandinaviskaObjekt"
LABEL = 401100

# namn i fliken (engelska inom parentes, spelet är internationellt)
NAMN = {
 "SO_House_Wooden_E_1I01_Falu": "Trähus, falurött (wooden house, red)",
 "SO_FarmHouse_E_1L01_Falu": "Bondgård, falurött (farmhouse, red)",
 "SO_Villa60_TegelRod": "Villa, rött tegel (1960s house, brick)",
 "SO_Villa60_PanelBrun": "Villa, brun panel (1960s house, brown)",
 "SO_Villa60_PanelGul": "Villa, gul panel (1960s house, yellow)",
 "SO_Lamellhus_3van": "Lamellhus (apartment block)",
 "SO_Radhus_4": "Radhuslänga (terraced houses)",
 "SO_Garage_Vit": "Garage, vitt (garage, white)",
 "SO_Garage_Gul": "Garage, gult (garage, yellow)",
 "SO_Carport_01": "Carport",
 "SO_Friggebod_Falu": "Friggebod (garden cabin)",
 "SO_Forrad_Falu": "Förråd (shed)",
 "SO_Forrad_Liten_Falu": "Litet förråd (small shed)",
 "SO_Vedbod_Falu": "Vedbod (woodshed)",
 "SO_Sjobod_01": "Sjöbod, röd (fishing shed, red)",
 "SO_Sjobod_01_Gul": "Sjöbod, gul (fishing shed, yellow)",
 "SO_Sjobod_01_Gra": "Sjöbod, grå (fishing shed, grey)",
 "SO_Sjobod_01_Vit": "Sjöbod, vit (fishing shed, white)",
 "SO_Bathus_01": "Båthus, rött (boathouse, red)",
 "SO_Bathus_01_Gra": "Båthus, grått (boathouse, grey)",
 "SO_Ladugard_01": "Ladugård (barn)",
 "SO_Maskinhall_Falu": "Maskinhall, röd (machine shed, red)",
 "SO_Maskinhall_Ljusgra": "Maskinhall, ljusgrå (machine shed, grey)",
 "SO_Fabrik": "Fabrik (factory)",
 "SO_Kyrka_Landsort": "Kyrka (church)",
 "SO_Skola_Tegel": "Skola (school)",
 "SO_Skola_Tegel_UtanKlotter": "Skola utan klotter (school, no graffiti)",
 "SO_Lanthandel_01": "Livsmedelsbutik CIPCA (grocery store)",
 "SO_Bensinstation_Butik": "Bensinstation, butik (petrol station shop)",
 "SO_Bensinstation_Skarmtak": "Bensinstation, skärmtak (canopy)",
 "SO_Bensinstation_Prisskylt": "Bensinstation, prisskylt (price sign)",
 "SO_Bensinpump_01": "Bensinpump (petrol pump)",
 "SO_Bensinstation_Mackapar": "Bensinstation MACKAPÄR (petrol station)",
 "SO_Station_01": "Järnvägsstation, ljus (railway station)",
 "SO_Station_01_Rod": "Järnvägsstation, röd (railway station)",
 "SO_Perrong_20m": "Perrong, 20 m (platform)",
 "SO_Perrong_Ramp": "Perrongramp (platform ramp)",
 "SO_Spar_20m": "Järnvägsspår, 20 m (track)",
 "SO_Stoppbock": "Stoppbock (buffer stop)",
 "SO_Vattentorn_Svamp": "Vattentorn, svamp (water tower)",
 "SO_Vattentorn_Tegel": "Vattentorn, tegel (water tower, brick)",
 "SO_Korvkiosk_01": "Korvkiosk (hot dog stand)",
 "SO_Telefonkiosk_01_Rod": "Telefonkiosk, röd (phone booth, red)",
 "SO_Telefonkiosk_01_Gra": "Telefonkiosk, grå (phone booth, grey)",
 "SO_Brevlada_01_Svart": "Brevlåda, svart (mailbox, black)",
 "SO_Brevlada_01_Gron": "Brevlåda, grön (mailbox, green)",
 "SO_Brevlada_01_Vit": "Brevlåda, vit (mailbox, white)",
 "SO_Brevlada_01_Rod": "Brevlåda, röd (mailbox, red)",
 "SO_Brevlada_Rad3": "Brevlådor, 3 i rad (3 mailboxes)",
 "SO_Brevlada_Rad6": "Brevlådor, 6 i rad (6 mailboxes)",
 "SO_Postlada_Gul": "Postlåda, gul (post box, yellow)",
 "SO_Postlada_Bla": "Postlåda, blå (post box, blue)",
 "SO_Mjolkpall_01": "Mjölkpall (milk churn stand)",
 "SO_Mjolkpall_01_Kannor": "Mjölkpall med kannor (with churns)",
 "SO_Mjolkpall_01_Rod": "Mjölkpall, röd (milk churn stand, red)",
 "SO_Mjolkpall_01_Rod_Kannor": "Mjölkpall, röd med kannor (red, with churns)",
 "SO_Eka_01": "Eka (rowing boat)",
 "SO_Anslagstavla_01": "Anslagstavla (notice board)", "SO_Anslagstavla_Landsbygd_01": "Anslagstavla, landsbygd (notice board, village)",
 "SO_Anslagstavla_Tatort_01": "Anslagstavla, tätort (notice board, town)",
 "SO_Anslagstavla_Tatort_01_Sliten": "Anslagstavla, tätort, sliten (notice board, town, worn)",
 "SO_Telefonkiosk_01": "Telefonkiosk (phone booth)", "SO_Busskur_Glas_01": "Busskur, glas (bus shelter, glass)",
 "SO_Busskur_Tra_01": "Busskur, trä (bus shelter, wood)", "SO_Hallplats_01": "Hållplats (bus stop)",
 "SO_Flaggstang_Flagga": "Flaggstång med flagga (flagpole, flag)", "SO_Flaggstang_Vimpel": "Flaggstång med vimpel (flagpole, pennant)",
 "SO_Flaggstang_Tom": "Flaggstång, tom (flagpole, bare)", "SO_Atervinningsstation_01": "Återvinningsstation (recycling station)",
 "SO_Lekplats_01": "Lekplats (playground)", "SO_Dass_01": "Dass (outhouse)",
 "SO_Grep_01": "Grep (pitchfork)", "SO_Hotjuga_01": "Högaffel (hay fork)",
 "SO_Skyffel_01": "Skyffel (shovel)", "SO_Spade_01": "Spade",
 "SO_Systembolaget_01": "Systembolaget (Swedish liquor store)",
 "SO_Polishus_SE_Villa": "Polisstation med arrest, Sverige (police station with cell, Sweden)",
 "SO_Polishus_SE": "Polishus, Sverige (police station, Sweden)",
 "SO_Forskola_01": "Förskolan Älgkalven (preschool)",
 "SO_Brandstation_01": "Brandstation (fire station)",
 "SO_Stadshus_01": "Stadskärnehus, bostäder (town house)",
 "SO_Stadshus_02": "Stadskärnehus, konditori (town house, cafe)",
 "SO_Natstation_01": "Transformatorstation, tegeltorn (transformer tower, brick)",
 "SO_Natstation_02": "Transformatorstation, putsat torn (transformer tower, plaster)",
 "SO_Stallverk_01": "Ställverk, långt (switchgear building, long)",
 "SO_Stallverk_02": "Ställverk med torn (switchgear building, tower)",
 "SO_Fyr_01": "Fyr, Tärnholmen (lighthouse, tall)",
 "SO_Fyr_02": "Fyr, Kråkskär (lighthouse, medium)",
 "SO_Fyr_03": "Fyr, Måsklippan (lighthouse, slim)",
 "SO_Fyr_04": "Fyr, Lillhällan (light beacon)",
 "SO_Verkstad_01": "Bilverkstad (car workshop)",
 "SO_Verkstad_02": "Däckhotell, garage (tyre storage)",
 "SO_Verkstad_03": "Mekanisk verkstad (metal workshop)",
 "SO_Jakttorn_01": "Jakttorn, pass 7 (hunting tower)",
 "SO_Loge_01": "Loge, röd (hay barn, red)",
 "SO_Mansard_01_Rod": "Hus med brutet tak, rött (mansard house, red)", "SO_Mansard_01_Gul": "Hus med brutet tak, gult (mansard house, yellow)", "SO_Mansard_01_Vit": "Hus med brutet tak, vitt (mansard house, white)",
 "SO_Enplansvilla_01_TegelRod": "Enplansvilla, rött tegel (bungalow, red brick)", "SO_Enplansvilla_01_TegelGul": "Enplansvilla, gult tegel (bungalow, yellow brick)", "SO_Enplansvilla_01_TegelVit": "Enplansvilla, vitt tegel (bungalow, white brick)",
 "SO_Enplansvilla_01_TraGron": "Enplansvilla, grön träpanel (bungalow, green wood)", "SO_Enplansvilla_01_TraGul": "Enplansvilla, gul träpanel (bungalow, yellow wood)",
 "SO_Jakttorn_02": "Jakttorn med tak, pass 12 (hunting tower, roofed)",
}
MOTIV = {
 "Arvikafestivalen2004": "Arvikafestivalen 2004", "Allemansratten": "Allemansrätten", "Dansband": "Dansband", "Fika": "Fika", "Kraftskiva": "Kräftskiva",
 "Loppis": "Loppis", "Midsommar": "Midsommar", "Nationaldag": "Nationaldagen", "Norrland": "Norrland",
 "Socialmoderaterna": "Socialmoderaterna", "AlgarVinter": "Älgar i vinterskog",
 "BonadBortaBra": "Bonad, borta bra", "BonadHallTruten": "Bonad, håll truten",
 "BonadHallTrutenNabb": "Bonad, håll truten 2", "BonadHjarterum": "Bonad, hjärterum",
 "BonadVantar": "Bonad, vantar", "Molnet": "Molnet", "Stadshuset": "Stadshuset", "Tuvstarr": "Tuvstarr",
 "AlgSkogsbryn": "Älg i skogsbryn", "BonadEgenHard": "Bonad, egen härd",
 "BonadMorgonstund": "Bonad, morgonstund", "BonadSvenskTiger": "Bonad, en svensk tiger",
 "Dalahast": "Dalahäst", "Midsommardans": "Midsommardans", "RottHus": "Rött hus",
 "Dalarna": "Dalarna", "Sommarstugan": "Sommarstugan", "BlaVit": "blåvit", "RodGra": "röd och grå",
 "Algen": "Älgen", "Bjorkar": "Björkar", "Blabar": "Blåbär", "Eka": "Ekan", "Fjall": "Fjället", "Fyren": "Fyren",
 "GodJul": "God jul", "Lucia": "Lucia", "Norrsken": "Norrsken", "Skargarden": "Skärgården",
}
# affischer med hela namnet (tools/sexhus/affischer.py)
HELA = {
 "Vinprovning": "Systembolaget, vinprovning (wine tasting)",
 "Langning": "Systembolaget, köp inte ut (no sale to minors)",
 "Midsommarnubbe": "Systembolaget, glad midsommar (midsummer)",
 "Balte": "Polisen, bältet på (seat belt, Swedish)",
 "Tips": "Polisen, tipsa oss (tip line, Swedish)",
 "Inbrott": "Polisen, grannsamverkan (burglary, Swedish)",
}
sys.path.append(str(ROOT / "tools/forskola"))
from skyltnamn import NAMN as FORSKOLA  # noqa: E402
# lösa delar som också ska gå att placera (ägaren 2026-12-22: "alla typer av objekt allt från hus/fastigheter till tavlor").
# mapp: (tema, typ, {prefab: namn}); framsidan är lokal +Z
sys.path.append(str(ROOT / "tools/skyltar"))          # sist: mappen har en egen gen.py
from skyltnamn import TITEL as SKYLTAR  # noqa: E402

DELAR = {
 "Structures/Signs/Nordic": (112, "sak", SKYLTAR),
 "Props/Nordic/Moraklocka": (105, "sak", {
  "SO_Moraklocka_Bla": "Moraklocka, blå (Mora clock, blue)", "SO_Moraklocka_Gra": "Moraklocka, grå (Mora clock, grey)",
  "SO_Moraklocka_Rod": "Moraklocka, röd (Mora clock, red)"}),
 "Structures/BuildingParts/Nordic/Kakelugnar": (105, "sak", {
  "SO_Kakelugn_Rak_Vit": "Kakelugn, rak, vit (tiled stove, white)", "SO_Kakelugn_Rak_Blommig": "Kakelugn, rak, blommig (tiled stove, floral)",
  "SO_Kakelugn_Rund_Vit": "Kakelugn, rund, vit (tiled stove, round, white)", "SO_Kakelugn_Rund_Gron": "Kakelugn, rund, grön (tiled stove, round, green)"}),
 "Props/Nordic/Utemiljo": (107, "sak", {
  "SO_Atervinning_Glas_Fargat": "Återvinning, färgat glas (recycling, coloured glass)", "SO_Atervinning_Glas_Ofargat": "Återvinning, ofärgat glas (recycling, clear glass)",
  "SO_Atervinning_Metall": "Återvinning, metall (recycling, metal)", "SO_Atervinning_Papper": "Återvinning, papper (recycling, paper)",
  "SO_Atervinning_Plast": "Återvinning, plast (recycling, plastic)", "SO_Atervinning_Tidningar": "Återvinning, tidningar (recycling, newspapers)",
  "SO_Atervinning_Plank_3m": "Återvinning, plank 3 m (recycling, fence)", "SO_Atervinning_Tavla": "Återvinning, tavla (recycling, sign)",
  "SO_Atervinning_Skrap": "Återvinning, skräp (recycling, litter)",
  "SO_Lek_Torn": "Lekplats, torn (playground, tower)", "SO_Lek_Gungor": "Lekplats, gungor (playground, swings)",
  "SO_Lek_Sandlada": "Lekplats, sandlåda (playground, sandbox)", "SO_Lek_Alg": "Lekplats, gungälg (playground, spring moose)",
  "SO_Lek_Skylt": "Lekplats, skylt (playground, sign)"}),
 "Structures/Commercial/Nordic/Inredning": (102, "sak", {
  **{f"SO_Butik_Gondol_{x}": f"Butikshylla {x} (shop shelf)" for x in "ABCD"}, **{f"SO_Butik_Vagghylla_{x}": f"Butik, vägghylla {x} (shop wall shelf)" for x in "ABC"},
  **{f"SO_Butik_Fruktdisk_{x}": f"Fruktdisk {x} (fruit stand)" for x in "AB"},
  "SO_Butik_Gavel_Falukorv": "Butiksgavel, falukorv (shop display, sausage)", "SO_Butik_Gavel_Glass": "Butiksgavel, glass (shop display, ice cream)",
  "SO_Butik_Gavel_Kaffe": "Butiksgavel, kaffe (shop display, coffee)", "SO_Butik_Gavel_Knacke": "Butiksgavel, knäckebröd (shop display, crispbread)",
  "SO_Butik_Gavel_Sill": "Butiksgavel, sill (shop display, herring)", "SO_Butik_Kassa_H": "Kassadisk, höger (checkout, right)",
  "SO_Butik_Kassa_V": "Kassadisk, vänster (checkout, left)", "SO_Butik_Kioskhylla": "Kioskhylla (magazine shelf)", "SO_Butik_Mejerikyl": "Mejerikyl (dairy fridge)"}),
 "Structures/Services/Nordic/Inredning": (107, "sak", {
  **{f"SO_{k}_{p}": f"{n}, {t}" for k, n in (("Bolag", "Systembolaget"),) for p, t in {
   "Vagghylla_Rott": "vägghylla, rött vin (wall shelf, red wine)", "Vagghylla_Vitt": "vägghylla, vitt vin (wall shelf, white wine)", "Vagghylla_Bubbel": "vägghylla, bubbel (wall shelf, sparkling)",
   "Vagghylla_Sprit": "vägghylla, sprit (wall shelf, spirits)", "Vagghylla_Ol": "vägghylla, öl (wall shelf, beer)", "Vagghylla_Alkoholfritt": "vägghylla, alkoholfritt (wall shelf, alcohol-free)",
   "Gondol_Vin": "golvhylla, vin (floor shelf, wine)", "Gondol_Ol": "golvhylla, öl (floor shelf, beer)", "Ronddisk": "runt vinbord (round wine table)", "Kassa_H": "kassadisk, höger (checkout, right)",
   "Kassa_V": "kassadisk, vänster (checkout, left)", "Broschyrstall": "broschyrställ (brochure rack)", "Flak": "ölflak på pall (beer trays)", "Skyltpelare": "skyltpelare (sign pylon)"}.items()},
  **{f"SO_Polis_{p}_{l}": f"Polis {n}, {t}" for l, n in (("SE", "Sverige"),) for p, t in {
   "Disk": "receptionsdisk (front desk)", "Anslagstavla": "anslagstavla (notice board)", "Fotovagg": "fotovägg (mugshot wall)", "Avsparrning": "avspärrning (barrier)",
   "Skyltstolpe": "skyltstolpe (sign post)", "Flagga": "flagga (flag)", "Radiobord": "radiobord (radio desk)", "Whiteboard": "whiteboard"}.items()},
  "SO_Polis_Brits": "Polis, cellbrits (cell bunk)", "SO_Polis_Celltoalett": "Polis, celltoalett (cell toilet)", "SO_Polis_Vapenskap": "Polis, vapenskåp (gun locker)",
  "SO_Polis_Klappskap": "Polis, klädskåp (lockers)", "SO_Polis_Vantbank": "Polis, väntbänk (waiting bench)", "SO_Polis_Kon": "Polis, trafikkon (traffic cone)",
  "SO_Polis_Forhorsbord": "Polis, förhörsbord (interview table)",
  "SO_Polis_Vaggskylt_SE": "Polis Sverige, väggskylt (wall sign)", "SO_Polis_Flaggskylt_SE": "Polis Sverige, flaggskylt (projecting sign)"}),
 "Structures/Cultural/Nordic/Miljo": (107, "sak", {
  "SO_Fontan_01": "Fontän, gjutjärn (fountain, cast iron)", "SO_Fontan_01_Lov": "Fontän, avstängd med höstlöv (fountain, off, autumn leaves)",
  "SO_Lommannen": "Lommannen, staty (statue, the Loon Man)", "SO_Lommannen_Sno": "Lommannen, staty med snö (statue, the Loon Man, snow)",
  "SO_Lommannen_Lag": "Lommannen, låg sten (statue, the Loon Man, low rock)", "SO_Lommannen_Lag_Sno": "Lommannen, låg sten med snö (statue, the Loon Man, low rock, snow)",
  "SO_Fontan_02": "Fontän, granit (fountain, granite)", "SO_Fontan_02_Torr": "Fontän, granit, avstängd (fountain, granite, off)",
  "SO_Gatlykta_01": "Gatlykta i gjutjärn, en arm (street lamp, one arm)", "SO_Gatlykta_02": "Gatlykta i gjutjärn, två armar (street lamp, two arms)",
  "SO_Blomurna_Pense": "Blomurna, penséer (flower urn, pansies)", "SO_Blomurna_Pelargon": "Blomurna, pelargoner (flower urn, geraniums)", "SO_Blomurna_Ljung": "Blomurna, ljung (flower urn, heather)",
  "SO_Alg_Brons": "Älg i brons, staty (statue, bronze moose)", "SO_Dalahast": "Dalahäst, 3 m (Dala horse, 3 m)",
  "SO_Runsten_01": "Runsten, Ulvs sten (runestone, Ulv)", "SO_Runsten_02": "Runsten, Gunnhilds sten (runestone, Gunnhild)", "SO_Runsten_03": "Runsten, Håkans sten (runestone, Håkan)",
  "SO_Midsommarstang": "Midsommarstång (maypole)", "SO_Midsommarstang_Kal": "Midsommarstång utan löv (maypole, bare)",
  "SO_Musikpaviljong": "Musikpaviljong (bandstand)",
  "SO_Trabro": "Välvd träbro (arched wooden bridge)",
  "SO_Nacken": "Näcken, staty på sten, ställs i vatten (statue, the Neck, place in water)",
  "SO_Damm_Nackros": "Damm med näckrosor (pond with water lilies)",
  "SO_Damm_Nacken": "Damm med Näcken (pond with the Neck statue)",
  "SO_Hack_Port": "Häck, bågport (hedge, arch)",
  "SO_Gravsten_01": "Gravsten, svart och hög (headstone, tall black)",
  "SO_Gravsten_02": "Gravsten, grå familjegrav (headstone, grey family grave)",
  "SO_Gravsten_03": "Gravsten, röd granit (headstone, red granite)",
  "SO_Gravsten_04": "Gravsten, gammal kalksten (headstone, old limestone)",
  "SO_Gravsten_05": "Gravsten, natursten (headstone, natural stone)",
  "SO_Gravsten_06": "Gravsten, liggande (headstone, flat)",
  "SO_Kyrkogardsmur_Rak": "Kyrkogårdsmur, 3 m (churchyard wall, 3 m)",
  "SO_Kyrkogardsmur_Horn": "Kyrkogårdsmur, hörn (churchyard wall, corner)",
  "SO_Kyrkogrind": "Kyrkogrind med stolpar (churchyard gate)",
  "SO_Minneslund": "Minneslund (memorial garden)",
  "SO_Jarnkors": "Järnkors (iron cross)",
  "SO_Gravstaket": "Grav med järnstaket (grave with iron fence)",
  "SO_Vattenpost": "Vattenpost (water tap)",
  "SO_Kannstall": "Ställ med vattenkannor (watering can rack)",
  "SO_Grundlaggaren": "Grundläggaren, staty på sockel (statue, the town founder)",
  "SO_Torgtanten": "Torgtanten, staty på låg sten (statue, market lady)",
  "SO_Torgklocka": "Torgklocka på stolpe (town clock on post)",
  "SO_Torgstand": "Torgstånd med frukt och grönt (market stall, fruit and vegetables)", "SO_Torgstand_Tomt": "Torgstånd, tomt (market stall, empty)",
  "SO_Cykelstall": "Cykelställ med cyklar (bicycle rack with bicycles)", "SO_Cykelstall_Tomt": "Cykelställ, tomt (bicycle rack, empty)",
  "SO_Torgstand_Rod": "Torgstånd med rött tak (market stall, red)",
  "SO_Torgstand_Bla": "Torgstånd med blått tak (market stall, blue)",
  "SO_Bautasten_01": "Bautasten, hög (standing stone, tall)",
  "SO_Bautasten_02": "Bautasten, låg (standing stone, low)",
  "SO_Domarsten_01": "Domarsten 1 (stone circle, single stone 1)",
  "SO_Domarsten_02": "Domarsten 2 (stone circle, single stone 2)",
  "SO_Domarsten_03": "Domarsten 3 (stone circle, single stone 3)",
  "SO_Milsten": "Milsten (milestone)",
  "SO_Brunn": "Brunn med vev (well with winch)",
  "SO_Vindskydd": "Vindskydd (lean-to shelter)",
  "SO_Badbrygga": "Badbrygga (swimming jetty)",
  "SO_Ankare": "Gammalt ankare (old anchor)",
  "SO_Lind_Klippt_01": "Klippt lind 1 (pollarded lime tree 1)",
  "SO_Lind_Klippt_02": "Klippt lind 2 (pollarded lime tree 2)",
  "SO_Lind_Klippt_03": "Klippt lind 3 (pollarded lime tree 3)",
  "SO_Blomtrad": "Blomträd med korgar (flower tree, baskets)",
  "SO_Papperskorg": "Papperskorg, grön (litter bin, green)",
  "SO_Stenbank": "Stenbänk, röd granit (stone bench, red granite)",
  "SO_Vagbank": "Vågformad bänk, betong (wave-shaped bench, concrete)",
  "SO_Torgkiosk": "Torgkiosk med kupoltak (square kiosk, domed roof)",
  "SO_Torgfontan": "Torgfontän, avlång (square fountain, oblong)",
  "SO_Torglykta": "Torglykta (square lamp)",
  "SO_Svardsbryterskan": "Svärdsbryterskan, staty på låg sten (statue, the sword breaker)",
  "SO_Svardsbryterskan_Hog": "Svärdsbryterskan, hög sockel (statue, the sword breaker, high plinth)",
  "SO_Svardsbryterskan_Torg": "Svärdsbryterskan, hög sockel med trappsteg (statue, the sword breaker, on steps)",
  "SO_Residens_Golv": "Stenläggning till Residensstadens torg, 128 x 52 m (paving, 128 x 52 m)",
  "SO_Glasskiosk": "Glasskiosk, öppen lucka (ice cream kiosk, open)",
  "SO_Glasskiosk_Stangd": "Glasskiosk, stängd lucka (ice cream kiosk, closed)",
  "SO_Kraftlyktor": "Kräftskivelyktor på lina, två stolpar (crayfish party lanterns, two posts)",
  "SO_Kraftlyktor_Lina": "Kräftskivelyktor på lina utan stolpar, 5 m (crayfish party lanterns, line only, 5 m)",
  "SO_Kraftlykta_1": "Kräftskivelykta, randig röd och grön (crayfish party lantern, striped 1)",
  "SO_Kraftlykta_2": "Kräftskivelykta, farbror (crayfish party lantern, old man)",
  "SO_Kraftlykta_3": "Kräftskivelykta, måne som blinkar (crayfish party lantern, winking moon)",
  "SO_Kraftlykta_4": "Kräftskivelykta, gumma (crayfish party lantern, old lady)",
  "SO_Kraftlykta_5": "Kräftskivelykta, randig blå (crayfish party lantern, striped 2)",
  "SO_Skogstroll": "Skogstroll av rötter och sten (forest troll, roots and rock)",
  "SO_Vardkas": "Vårdkas, otänd (beacon pyre, unlit)",
  "SO_Vardkas_Brinner": "Vårdkas som brinner (beacon pyre, burning)",
  "SO_Sjojungfru": "Sjöjungfru på sten, staty, ställs i vatten (statue, mermaid on rock, place in water)",
  "SO_Sjomansminne": "Sjömansminne med ankare (seamen's memorial with anchor)",
  "SO_Kummel": "Kummel, sjömärke av sten (stone cairn, sea mark)",
  }),
 "Props/Nordic/Miljo": (107, "sak", {
  "SO_Parksoffa_01": "Parksoffa (park bench)", "SO_Parksoffa_01_Sliten": "Parksoffa, lite sliten (park bench, worn)",
  "SO_Pollare_01": "Pollare (bollard)", "SO_Pollare_01_Kedja": "Pollare med kedja, 2 m (bollard with chain, 2 m)",
  "SO_Gardesgard_Rak": "Gärdesgård, mittdel 2 m (wooden fence, middle, 2 m)", "SO_Gardesgard_Ande_V": "Gärdesgård, vänster ände 2 m (wooden fence, left end, 2 m)", "SO_Gardesgard_Ande_H": "Gärdesgård, höger ände 2 m (wooden fence, right end, 2 m)", "SO_Gardesgard_Kort": "Gärdesgård, fristående 2 m (wooden fence, single, 2 m)", "SO_Gardesgard_Horn": "Gärdesgård, hörn (wooden fence, corner)", "SO_Gardesgard_Grind": "Gärdesgård, grind (wooden fence, gate)",
  "SO_Rabatt_Rund_Var": "Rabatt, rund, vår (flower bed, round, spring)",
  "SO_Rabatt_Rund_Sommar": "Rabatt, rund, sommar (flower bed, round, summer)",
  "SO_Rabatt_Rund_Host": "Rabatt, rund, höst (flower bed, round, autumn)",
  "SO_Rabatt_Rak_Var": "Rabatt, rak del, vår (flower bed, straight, spring)",
  "SO_Rabatt_Rak_Sommar": "Rabatt, rak del, sommar (flower bed, straight, summer)",
  "SO_Rabatt_Rak_Host": "Rabatt, rak del, höst (flower bed, straight, autumn)",
  "SO_Rabatt_Horn_Var": "Rabatt, hörn, vår (flower bed, corner, spring)",
  "SO_Rabatt_Horn_Sommar": "Rabatt, hörn, sommar (flower bed, corner, summer)",
  "SO_Rabatt_Horn_Host": "Rabatt, hörn, höst (flower bed, corner, autumn)",
  "SO_Rabatt_Ande_Var": "Rabatt, ände, vår (flower bed, end, spring)",
  "SO_Rabatt_Ande_Sommar": "Rabatt, ände, sommar (flower bed, end, summer)",
  "SO_Rabatt_Ande_Host": "Rabatt, ände, höst (flower bed, end, autumn)",
  "SO_Hack_Rak": "Häck, rak del 2 m (hedge, straight, 2 m)",
  "SO_Hack_Horn": "Häck, hörn (hedge, corner)",
  "SO_Langbord": "Långbord, dukat (long table, laid)",
  "SO_Eldstad": "Eldstad med stockar (fire pit with logs)",
  "SO_Natstall": "Nätställ med fiskenät (net drying rack)",
  "SO_Syrenbersa": "Syrenberså (lilac arbour)",
  "SO_Gravlykta_Jarn": "Gravlykta i gjutjärn, släckt (grave lantern, cast iron, unlit)",
  "SO_Gravlykta_Jarn_Tand": "Gravlykta i gjutjärn, tänd (grave lantern, cast iron, lit)",
  "SO_Gravlykta_Rund": "Gravlykta i mässing, släckt (grave lantern, brass, unlit)",
  "SO_Gravlykta_Rund_Tand": "Gravlykta i mässing, tänd (grave lantern, brass, lit)",
  "SO_Gravljus_Vitt": "Gravljus, vitt, släckt (grave candle, white, unlit)",
  "SO_Gravljus_Vitt_Tand": "Gravljus, vitt, tänt (grave candle, white, lit)",
  "SO_Gravljus_Rott": "Gravljus, rött, släckt (grave candle, red, unlit)",
  "SO_Gravljus_Rott_Tand": "Gravljus, rött, tänt (grave candle, red, lit)",
  }),
 "Props/Nordic/Forskola": (103, "sak", {k: v for k, v in FORSKOLA.items() if not re.search("Forrad|Vagntak", k)}),
 "Structures/Houses/Nordic/Forskola": (103, "sak", {k: v for k, v in FORSKOLA.items() if re.search("Forrad|Vagntak", k)}),
 "Props/Decorations/Kyrka": (103, "vagg", {
  "SO_Kyrkkonst_Altartavla": "Altartavla (altarpiece)", "SO_Kyrkkonst_Psalmtavla": "Psalmtavla (hymn board)",
  "SO_Kyrkkonst_Bonad_Barnen": "Kyrkbonad, barnen (church tapestry)", "SO_Kyrkkonst_Bonad_Frid": "Kyrkbonad, frid (church tapestry)",
  "SO_Kyrkkonst_Bonad_GudKarlek": "Kyrkbonad, Gud är kärlek (church tapestry)", "SO_Kyrkkonst_Bonad_Herde": "Kyrkbonad, herden (church tapestry)",
  "SO_Kyrkkonst_Bonad_Kommen": "Kyrkbonad, kommen (church tapestry)", "SO_Kyrkkonst_Bonad_Valkommen": "Kyrkbonad, välkommen (church tapestry)"}),
 "Structures/Industrial/Nordic/Skyltar": (106, "vagg", {
  "SO_Skylt_Glasogon": "Skylt, skyddsglasögon (sign, eye protection)", "SO_Skylt_Rokning": "Skylt, rökning förbjuden (sign, no smoking)", "SO_Skylt_Obehoriga": "Skylt, tillträde förbjudet för obehöriga (sign, no unauthorised access)"}),
 "Structures/Infrastructure/Nordic/Station/Reklam": (102, "vagg", {
  "SO_Reklam_" + k: f"Reklam, {v} (advert)" for k, v in {
   "Algkaffe": "Älgkaffe", "Bavertand": "Bävertand", "Bergvall": "Bergvall", "Krasch": "Krasch", "Lingona": "Lingona", "Myggfritt": "Myggfritt",
   "Plaskens": "Plaskens", "Polarglass": "Polarglass", "Skogsnet": "Skogsnet", "Tallfon": "Tallfon", "TimmerTage": "Timmer-Tage", "Tuffsing": "Tuffsing"}.items()}),
}
INTE = {"SO_Dass_Dorr", "SO_Torglykta_Glas", "SO_Stralkastare", "SO_Stralkastare_Glas", "SO_Damm_Tom", "SO_Kyrkogrind_Blad_V", "SO_Kyrkogrind_Blad_H", "SO_Fsk_Fasad", "SO_Fsk_Entre", "SO_Fsk_Altan", "SO_Fsk_Rum", "SO_Fsk_Fonster", "SO_Fsk_Lysror", "SO_Fsk_Vimplar", "SO_Fsk_Mobil", "SO_Fontan_01_Torr", "SO_Gatlykta_Glas", "SO_Blomurna_Tom", "SO_Gardesgard_Grindblad", "SO_Rabatt_Rund_Tom", "SO_Rabatt_Rak_Tom", "SO_Rabatt_Horn_Tom", "SO_Rabatt_Ande_Tom"}                                                 # lös dörr, hör till dasset
SMA = re.compile(r"SO_(Brevlada|Postlada|Mjolkpall|Bensinpump|Telefonkiosk|Stoppbock|Eka)_")   # fotas tätt i en gemensam värld
TEMA = {"Building_House": 105, "Building_Farmhouse": 105, "Building_Apartments": 105, "Building_Garage": 105,
        "Building_Shed": 105, "Building_Barn": 100, "Building_Industrial": 106, "Building_Church": 103,
        "Building_School": 103, "Building_Commercial": 102, "Building_Kiosk": 102, "Building_Civic": 107}


def rekvisita_namn(stem):
    for start, sv, en in (("SO_Affisch_", "Affisch", "poster"), ("SO_Foto_", "Fotoram", "photo frame"),
                          ("SO_Matta_", "Matta", "rug"), ("SO_Tavla_Big_Affisch", "Inramad affisch", "framed poster"),
                          ("SO_Tavla_Small_Affisch", "Inramad affisch, liten", "framed poster, small"),
                          ("SO_Tavla_Big_", "Tavla", "picture"), ("SO_Tavla_Small_", "Tavla, liten", "picture, small")):
        if stem.startswith(start):
            m = stem[len(start):]
            if m in HELA:
                return HELA[m]
            if m not in MOTIV:
                return None
            return f"{MOTIV[m]} ({en})" if m.startswith("Bonad") else f"{sv}, {MOTIV[m]} ({en})"
    return None


def undantagna():
    cfg = json.loads((ROOT / "tools/publicering/undantag.json").read_text(encoding="utf-8"))
    return [f for g in cfg["grupper"].values() if not g["med"] for f in g["filer"]]


def lista(mod=MOD):
    """[{namn, res '{GUID}väg', titel, tema, yaw, typ}] i flikens ordning."""
    bort, ut, saknas = undantagna(), [], []

    def add(p, titel, tema, yaw, typ):
        if p.stem in INTE:                                  # delar som bara sitter i hus
            return
        rel = p.relative_to(mod).as_posix()
        if any(fnmatch.fnmatchcase(rel, "*" + f.lstrip("*")) for f in bort):
            return
        meta = Path(str(p) + ".meta")
        if not meta.is_file():
            saknas.append(f"{p.stem}: ingen .meta (inte registrerad än)")
            return
        guid = re.search(r"\{([0-9A-F]{16})\}", meta.read_text(encoding="utf-8")).group(1)
        ut.append({"namn": p.stem, "res": f"{{{guid}}}{rel}", "titel": titel, "tema": tema, "yaw": yaw, "typ": typ})

    objekt = json.loads((ROOT / "objektlista/objekt.json").read_text(encoding="utf-8"))["objekt"]
    disk = {p.stem: p for p in (mod / "Prefabs").rglob("SO_*.et")}
    for o in objekt:
        n = o["namn"]
        if not o.get("publik", True) or any(n in d[2] for d in DELAR.values()):       # får sin rad ur DELAR nedan, med svenskt och engelskt namn
            continue
        if n not in disk:
            saknas.append(f"{n}: inte byggd än")
            continue
        titel = NAMN.get(n) or o["svenskt_namn"]
        if n not in NAMN:
            saknas.append(f"{n}: eget namn saknas i NAMN, tar listans '{titel}'")
        fram = o.get("framsida_grader")
        add(disk[n], titel, TEMA.get(o.get("kategori"), 107), (180 - (180 if fram is None else fram)) % 360, "sak" if SMA.match(n) else "hus")
    kanda = {o["namn"] for o in objekt}
    for p in sorted((mod / "Prefabs/Props/Nordic").rglob("SO_*.et")):       # småsaker som inte står i objektlistan
        if p.stem in NAMN and p.stem not in kanda:
            add(p, NAMN[p.stem], 107, 0, "sak")
        elif p.stem not in kanda and p.stem not in INTE and "/Delar/" not in p.as_posix() and not any(p.stem in d[2] for d in DELAR.values()):
            saknas.append(f"{p.stem}: namn saknas i NAMN, tas inte med")
    for d, (tema, typ, namn) in DELAR.items():
        for p in sorted((mod / "Prefabs" / d).glob("SO_*.et")):
            if p.stem in namn:
                add(p, namn[p.stem], tema, 180, "vagg" if p.stem.startswith(("SO_Polis_Vaggskylt", "SO_Polis_Flaggskylt")) else typ)     # väggskyltar fotas på 1,5 m höjd, inte i gräset
            elif p.stem not in kanda and p.stem not in NAMN and p.stem not in INTE:
                saknas.append(f"{p.stem}: namn saknas i DELAR, tas inte med")
    for d in ("Rekvisita", "Tavlor"):
        for p in sorted((mod / "Prefabs/Props/Decorations" / d).glob("SO_*.et")):
            t = rekvisita_namn(p.stem)
            if t:
                add(p, t, 103, 0 if "_Matta_" in p.stem else 180, "matta" if "_Matta_" in p.stem else "foto" if "_Foto_" in p.stem else "vagg")
            elif not any(fnmatch.fnmatchcase(p.name, "*" + f.lstrip("*")) for f in bort):
                saknas.append(f"{p.stem}: motivet saknas i MOTIV, tas inte med")
    return ut, saknas


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a, b = lista()
    for x in a:
        print(f"{x['namn']:36} {x['titel']}")
    print(f"\n{len(a)} i fliken\n" + "\n".join(b))
