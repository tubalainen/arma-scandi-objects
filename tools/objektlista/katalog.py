"""Handskrivna uppgifter per prefab: det som inte går att läsa ur filerna. Nyckel = filnamnet utan .et.

En post utan prefab i modden listas som "planerad". En ny husprefab utan post listas under "saknar uppgifter".
kat     kartgeneratorns kategori (BUILDING_TYPE_CATEGORY i webapp/config/buildings.py), "landmark" eller "objekt"
osm     OSM-taggar som ska ge huset; lm = Lantmäteriets ändamål (webapp/config/lm_buildings.py)
front   framsidans bäring medurs från prefabens lokala +Z (0 = +Z, 90 = +X, 180 = -Z, 270 = -X); None = okänd
golv    golvhöjd över origo; golv_kalla säger varifrån. Mätning i Workbench (matning.json) går före.
golv_fast  True: golvvärdet här gäller före mätningen (skälet står i golv_kalla)
lag_del  True: en stor del av golvet ligger lägre än resten, listan tar den låga nivån
trappa  True om entrén har trappsteg ute
grupp   prefabs med samma mått som kan bytas mot varandra (varianter)
status  speltestad | delvis | bilder | otestad      bevis = vad som faktiskt är sett, och när
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / "skyltar"))          # sist: mappen har en egen gen.py
from skyltnamn import NAMN as SKYLTNAMN  # noqa: E402
V = "vanilla-huset det bygger på (generatorns mätning)"
S = "byggskriptet"
SMA = dict(status="bilder", bevis="Bilder i Workbench 2026-12-21. Inte provad i spelet, raset inte sett.")
VILLA = dict(namn="Villa, 1960-tal", kat="Building_House", osm=["building=detached", "building=house"], lm=["Bostad;Småhus friliggande"],
             front=180, golv=None, lag_del=True, trappa=True, anm="Entréer med trappa och garageportar finns på båda långsidorna, så 0 grader fungerar också.", grupp="villa60_panel", status="bilder",
             bevis="Bilder i Workbench 2026-12-22. Ytterdörrarna som går utåt och raset är inte sedda i spelet.")
HALL = dict(status="otestad", bevis="Inte mätt eller fotad än, väntar på sin Workbench-tid.")
NY = dict(status="otestad", bevis="Byggs i en annan tråd, inte importerad än.")
SJO = dict(kat="Building_Shed", front=0, vatten="vattensidan är +Z", **NY)
VT = dict(kat="landmark", osm=["man_made=water_tower"], lm=[], front=0, golv=None, trappa=None, **NY)
OBJ = dict(kat="objekt", lm=[], golv=0.0, golv_kalla=S, trappa=False, **NY)

MILJO = "Provad i Workbench på 0, 8 och 15 graders lutning och med server och två klienter 2026-12-29."
MILJO3 = "Provad av skript i Workbench och med server och en klient i taget 2026-12-31."
NYH = dict(status="skript", bevis="Provad i Workbench och med server och två klienter 2026-12-30: dörrar, sen anslutning och rivning.")
SFPE = dict(status="otestad", bevis="Byggd 2027-01-01, inte provad i Workbench än.")
KATALOG = {
    # bostäder
    "SO_House_Wooden_E_1I01_Falu": dict(namn="Trähus, falurött", kat="Building_House", osm=["building=detached", "building=house", "building=cabin"],
        lm=["Bostad;Småhus friliggande"], front=0, golv=1.16, golv_kalla=V, trappa=True, status="delvis",
        bevis="Stod med när ägaren spelade i Game Master 2026-12-21, inga fel rapporterade. Raset är inte sett."),
    "SO_FarmHouse_E_1L01_Falu": dict(namn="Bondgård, falurött", kat="Building_Farmhouse", osm=["building=farm"], lm=["Bostad;Småhus friliggande (vid jordbruk)"],
        front=0, golv=0.09, golv_kalla=V + "; vår mätning gav 0.28 i bostaden och 0.18 i ladan", golv_fast=True, trappa=True, status="delvis",
        bevis="Stod med när ägaren spelade i Game Master 2026-12-21, inga fel rapporterade. Raset är inte sett."),
    "SO_Villa60_TegelRod": {**VILLA, "farg": "rött tegel", "grupp": None},
    "SO_Villa60_PanelBrun": dict(VILLA, farg="brun panel"),
    "SO_Villa60_PanelGul": dict(VILLA, farg="gul panel"),
    "SO_Lamellhus_3van": dict(namn="Lamellhus, 3 våningar", kat="Building_Apartments", osm=["building=apartments"], lm=["Bostad;Flerfamiljshus"],
        front=0, golv=0.45, golv_kalla=S, trappa=True, status="speltestad",
        bevis="Provspelat av ägaren i Game Master i flera omgångar 2026-12-21. Raset är inte provat."),
    "SO_Radhus_4": dict(namn="Radhuslänga, 4 bostäder", kat="Building_House", osm=["building=terrace", "building=semidetached_house"],
        lm=["Bostad;Småhus radhus", "Bostad;Småhus kedjehus"], front=0, golv=0.30, golv_kalla=S, trappa=None, rad=dict(bostader=4, delning_m=6.60),
        status="delvis", bevis="Rivet i spelläge av byggtråden 2026-12-22, bara raset blev kvar. Inte provspelat av ägaren."),
    # komplementbyggnader
    "SO_Garage_Vit": dict(namn="Garage, vit puts", kat="Building_Garage", osm=["building=garage", "building=garages"], lm=["Komplementbyggnad"],
        front=0, golv=0.0, golv_kalla="porten och golvet står på 0.00 (mätt i Workbench); rampen utanför är lägre", golv_fast=True, trappa=False, grupp="garage", **SMA),
    "SO_Garage_Gul": dict(namn="Garage, gul puts", kat="Building_Garage", osm=["building=garage", "building=garages"], lm=["Komplementbyggnad"],
        front=0, golv=0.0, golv_kalla="porten och golvet står på 0.00 (mätt i Workbench); rampen utanför är lägre", golv_fast=True, trappa=False, grupp="garage", **SMA),
    "SO_Carport_01": dict(namn="Carport", kat="Building_Garage", osm=["building=carport"], lm=[], front=0, golv=0.0, golv_kalla="öppen mot marken, plattan mätt till 0.05", golv_fast=True, trappa=False, **SMA),
    "SO_Friggebod_Falu": dict(namn="Friggebod, faluröd", kat="Building_Shed", osm=["building=shed", "building=hut"], lm=["Komplementbyggnad"],
        front=0, golv=0.12, golv_kalla="dörrens höjd (mätt i Workbench)", trappa=None, **SMA),
    "SO_Forrad_Falu": dict(namn="Förråd, falurött", kat="Building_Shed", osm=["building=shed"], lm=["Komplementbyggnad"],
        front=270, golv=0.13, golv_kalla="dörrens höjd (mätt i Workbench)", trappa=None, **SMA),
    "SO_Forrad_Liten_Falu": dict(namn="Litet förråd, falurött", kat="Building_Shed", osm=["building=shed"], lm=["Komplementbyggnad"],
        front=0, golv=0.04, golv_kalla="dörrens höjd (mätt i Workbench)", trappa=None, **SMA),
    "SO_Vedbod_Falu": dict(namn="Vedbod, faluröd", kat="Building_Shed", osm=["building=shed"], lm=["Komplementbyggnad"], front=0,
        golv=0.0, golv_kalla="inget golv, marken syns", golv_fast=True, trappa=False, **SMA),
    **{f"SO_Sjobod_01{s}": dict(SJO, namn="Sjöbod, " + f, osm=["building=boathouse", "building=shed nära vatten"], lm=["Komplementbyggnad nära vatten"],
        golv=None, lag_del=True, trappa=None, grupp="sjobod") for s, f in (("", "faluröd"), ("_Gul", "gul"), ("_Gra", "grå"), ("_Vit", "vit"))},
    **{f"SO_Bathus_01{s}": dict(SJO, namn="Båthus, " + f, osm=["building=boathouse"], lm=[], golv=None, trappa=None, grupp="bathus",
        hojd_origo="vattenytan", anm="Origo är vattenytan, inte marken. Får bara stå i strandkanten.") for s, f in (("", "falurött"), ("_Gra", "grått"))},
    # lantbruk och industri
    "SO_Ladugard_01": dict(namn="Ladugård med brutet tak", kat="Building_Barn", osm=["building=barn", "building=cowshed", "building=stable"], lm=["Ekonomibyggnad"],
        front=0, golv=None, trappa=False, anm="Logen har portar på båda långsidorna.", status="bilder", bevis="Importerad och fotad i Workbench 2026-12-22. Inte provad i spelet."),
    "SO_Maskinhall_Falu": dict(namn="Maskinhall, faluröd", kat="Building_Barn", osm=["building=farm_auxiliary (stor)", "building=barn (stor)"], lm=["Ekonomibyggnad"],
        front=0, golv=-0.13, golv_kalla=V + "; vår median är 0.02, ramperna ligger lägre", golv_fast=True, trappa=None, grupp="maskinhall", **HALL),
    "SO_Maskinhall_Ljusgra": dict(namn="Maskinhall, ljusgrå", kat="Building_Industrial", osm=["building=warehouse", "building=industrial", "building=farm_auxiliary (stor)"],
        lm=["Industri", "Ekonomibyggnad"], front=0, golv=-0.13, golv_kalla=V + "; vår median är 0.02, ramperna ligger lägre", golv_fast=True, trappa=None, grupp="maskinhall", **HALL),
    "SO_Fabrik": dict(namn="Fabrik", kat="Building_Industrial", osm=["building=industrial", "building=manufacture", "building=factory"], lm=["Industri"],
        front=0, golv=0.10, golv_kalla=V, trappa=None, **HALL),
    # samhälle
    "SO_Kyrka_Landsort": dict(namn="Kyrka (Landsort)", kat="Building_Church", osm=["building=church", "building=chapel"], lm=["Samhällsfunktion;Samfund"],
        front=0, golv=0.19, golv_kalla=V, trappa=None, torn=0, status="bilder", bevis="Bilder i Workbench. Dörrarnas rörelse och raset är inte provade i spelet."),
    "SO_Skola_Tegel": dict(namn="Skola, tegel", kat="Building_School", osm=["building=school", "building=kindergarten"], lm=["Samhällsfunktion;Skola"],
        front=0, golv=0.18, golv_kalla="mätt i Workbench med golvdelarna", golv_fast=True, trappa=None, status="delvis", bevis="Öppnad i spelläge för ägaren, men inget omdöme är antecknat."),
    "SO_Skola_Tegel_UtanKlotter": dict(namn="Skola, tegel, utan klotter", kat="Building_School", osm=["building=school", "building=kindergarten"], lm=["Samhällsfunktion;Skola"],
        front=0, golv=0.18, golv_kalla="mätt i Workbench med golvdelarna", golv_fast=True, trappa=None, status="bilder", bevis="Samma hus som SO_Skola_Tegel, utan klotterdekalerna. Fotad i Workbench 2026-12-23."),
    "SO_Forskola_01": dict(namn="Förskolan Älgkalven", kat="Building_School", osm=["building=kindergarten", "amenity=kindergarten"], lm=["Samhällsfunktion;Skola"],
        front=0, golv=0.12, golv_kalla=V, trappa=False, status="skript", bevis="Dedikerad server med två klienter 2026-12-29: dörrar, lampor, sen anslutning och rivning. Vanliga huset ska stå på nästan plan mark."),
    "SO_Lanthandel_01": dict(namn="Livsmedelsbutik CIPCA", kat="Building_Commercial", osm=["building=supermarket", "shop=supermarket", "shop=convenience"],
        lm=["Verksamhet"], front=0, golv=None, trappa=None, **NY),
    **{n: dict(namn=t, kat="Building_Commercial", osm=["shop=alcohol"], lm=["Verksamhet"], front=0, golv=0.16, golv_kalla=S, trappa=False, status="otestad", bevis="Inte provad i spelet än.")
       for n, t in {"SO_Systembolaget_01": "Systembolaget, butik (Sverige)"}.items()},
    **{f"SO_Polishus_{l}": dict(namn=f"Polishus, {t}", kat="Building_Civic", osm=["amenity=police"], lm=["Samhällsfunktion;Polisstation"], front=0, golv=0.16, golv_kalla=S, trappa=False, status="otestad", bevis="Inte provad i spelet än.")
       for l, t in {"SE": "Sverige"}.items()},
    "SO_Polishus_SE_Villa": dict(namn="Polisstation med arrest, Sverige", kat="Building_Civic", osm=["amenity=police"], lm=["Samhällsfunktion;Polisstation"], front=0, golv=0.0, golv_kalla=V, trappa=True, status="speltestad", bevis="Spelets polisstation (Villa_E_2I01_Police) med svenska material, skyltar och möbler. Speltestad 2026-12-26: 8 dörrar, 7 gångvägar, rivning och cellåset."),
    "SO_Bensinstation_Butik": dict(namn="Bensinstation MACKAPÄR, butik", kat="Building_Commercial", osm=["amenity=fuel (byggnaden)"], lm=[], front=0, golv=None, trappa=None, **NY),
    "SO_Bensinstation_Skarmtak": dict(namn="Bensinstation, skärmtak", kat="objekt", osm=["amenity=fuel + building=roof"], lm=[], front=0, golv=0.0, golv_kalla="inget golv", golv_fast=True, trappa=None, **NY),
    "SO_Bensinstation_Prisskylt": dict(OBJ, namn="Bensinstation, prisskylt", osm=["amenity=fuel (vid vägen)"], front=None, ingen_front=True, anm="Skylten är bred längs x, så kortsidan ska stå mot vägen för att den ska läsas i färdriktningen."),
    "SO_Bensinpump_01": dict(OBJ, namn="Bensinpump", osm=["amenity=fuel (under skärmtaket)"], front=None, ingen_front=True, anm="Bred längs x."),
    "SO_Bensinstation_Mackapar": dict(namn="Bensinstation MACKAPÄR, hela macken", kat="landmark", osm=["amenity=fuel (punkt eller yta)"], lm=[], front=0, golv=None, trappa=None,
        anm="Enklast för kartan: en prefab för hela macken.", **NY),
    **{n: dict(namn="Järnvägsstation, " + f, kat="Building_Civic", osm=["building=train_station", "railway=station"], lm=["Samhällsfunktion;Järnvägsstation"],
        front=0, golv=None, trappa=None, grupp="station", anm="Gatan ligger mot +Z och spåret mot -Z, så huset ska vridas efter spåret.", **NY)
        for n, f in (("SO_Station_01", "ljus"), ("SO_Station_01_Rod", "röd"))},
    "SO_Perrong_20m": dict(OBJ, namn="Perrong, 20 m", osm=["railway=platform"], front=0),
    "SO_Perrong_Ramp": dict(OBJ, namn="Perrongramp", osm=["railway=platform (ändarna)"], front=0),
    "SO_Spar_20m": dict(OBJ, namn="Järnvägsspår, 20 m", osm=["railway=rail"], front=None, ingen_front=True, anm="Ligger längs x och följer spåret."),
    "SO_Stoppbock": dict(OBJ, namn="Stoppbock", osm=["railway=buffer_stop"], front=0, anm="Framsidan är bomsidan: spåret kommer från +Z."),
    "SO_Vattentorn_Svamp": dict(VT, namn="Vattentorn, svampformat"),
    "SO_Vattentorn_Tegel": dict(VT, namn="Vattentorn, tegel"),
    # småobjekt
    "SO_Korvkiosk_01": dict(namn="Korvkiosk", kat="Building_Kiosk", osm=["amenity=fast_food (fristående punkt)", "building=kiosk", "shop=kiosk"], lm=[],
        front=0, golv=None, trappa=None, **NY),
    "SO_Telefonkiosk_01": dict(OBJ, namn="Telefonkiosk", osm=["amenity=telephone", "emergency=phone"], front=0),
    **{"SO_Anslagstavla_" + n: dict(OBJ, namn="Anslagstavla, " + f, osm=o, front=0) for n, f, o in (
        ("01", "tom", ["information=board"]), ("Landsbygd_01", "landsbygd", ["information=board (utanför tätort)"]),
        ("Tatort_01", "tätort", ["information=board (i tätort)"]), ("Tatort_01_Sliten", "tätort, sliten", ["information=board (i tätort)"]))},
    # utemiljö
    **{"SO_Busskur_" + n: dict(OBJ, namn="Busskur, " + f, osm=["highway=bus_stop + shelter=yes " + o], front=0, krav="Plan mark under hela ytan.", anm="Framsidan mot vägen, som generatorns busskurar i dag.")
       for n, f, o in (("Glas_01", "glas", "(i tätort)"), ("Tra_01", "trä", "(på landet)"))},
    "SO_Hallplats_01": dict(OBJ, namn="Hållplats", osm=["highway=bus_stop utan shelter=yes"], front=0, anm="Framsidan mot vägen."),
    **{"SO_Flaggstang_" + n: dict(OBJ, namn="Flaggstång, " + f, osm=["man_made=flagpole", o], front=0, grupp="flaggstang") for n, f, o in (
        ("Flagga", "med flagga", "vid skola, kyrka och bondgård"), ("Vimpel", "med vimpel", "på villatomter"), ("Tom", "utan flagga", "på villatomter"))},
    "SO_Atervinningsstation_01": dict(OBJ, namn="Återvinningsstation", osm=["amenity=recycling + recycling_type=container"], front=0, krav="Plan mark under hela ytan.", anm="Cirka 14 × 3 m. Framsidan mot vägen eller parkeringen."),
    "SO_Lekplats_01": dict(OBJ, namn="Lekplats", osm=["leisure=playground (minst cirka 12 × 9 m)"], front=0, krav="Plan mark under hela ytan.", anm="Cirka 12 × 9 m. Mindre lekplatser kan få enstaka redskap (SO_Lek_*)."),
    **{n: dict(OBJ, namn=f, osm=o, front=None, ingen_front=True, krav="Högst 15 graders lutning.", status="speltestad", bevis="Provad i Workbench och med server och klient 2026-12-28.",
        anm="4,3 m bred. Står alltid lodrätt. Grunden går 1,1 m under marken.") for n, f, o in (
        ("SO_Fontan_01", "Fontän, gjutjärn", ["amenity=fountain"]), ("SO_Fontan_01_Lov", "Fontän, avstängd med höstlöv", ["amenity=fountain (höst och vinter)"]))},
    **{"SO_Lommannen" + n: dict(OBJ, namn="Lommannen, " + f, osm=["tourism=artwork + artwork_type=statue"], front=0, krav="Högst 15 graders lutning.", status="speltestad",
        bevis="Provad i Workbench och med server och klient 2026-12-28.", anm="Egen påhittad staty. Bara en per karta.") for n, f in (
        ("", "staty på sten"), ("_Sno", "staty på sten, snö"), ("_Lag", "staty på låg sten"), ("_Lag_Sno", "staty på låg sten, snö"))},
    # torget (ärende 12)
    **{"SO_Fontan_02" + n: dict(OBJ, namn="Fontän, granit" + f, osm=[o], front=None, ingen_front=True, krav="Högst 15 graders lutning.", status="speltestad", bevis=MILJO, anm="Står alltid lodrätt.") for n, f, o in (
        ("", "", "amenity=fountain (liten)"), ("_Torr", ", avstängd", "amenity=fountain (liten, höst och vinter)"))},
    **{"SO_Gatlykta_" + n: dict(OBJ, namn="Gatlykta i gjutjärn, " + f, osm=[o], front=0, krav="Högst 15 graders lutning.", status="speltestad", bevis=MILJO, anm="Tänds själv när det blir mörkt. Står alltid lodrätt." + x) for n, f, o, x in (
        ("01", "en arm", "highway=street_lamp (torg, park och gammal stadskärna)", " Armen pekar åt framsidan."), ("02", "två armar", "highway=street_lamp (mitt på torg)", ""))},
    **{"SO_Parksoffa_01" + n: dict(OBJ, namn="Parksoffa" + f, osm=["amenity=bench"], front=0, status="speltestad", bevis=MILJO, anm="Följer markens lutning. Framsidan är där man sitter.") for n, f in (("", ""), ("_Sliten", ", lite sliten"))},
    **{"SO_Blomurna_" + n: dict(OBJ, namn="Blomurna, " + f, osm=["man_made=planter", o], front=None, ingen_front=True, status="speltestad", bevis=MILJO, anm="Står alltid lodrätt.") for n, f, o in (
        ("Pense", "penséer", "vår"), ("Pelargon", "pelargoner", "sommar"), ("Ljung", "ljung", "höst"))},
    "SO_Pollare_01": dict(OBJ, namn="Pollare", osm=["barrier=bollard"], front=None, ingen_front=True, status="speltestad", bevis=MILJO, anm="Följer markens lutning."),
    "SO_Pollare_01_Kedja": dict(OBJ, namn="Pollare med kedja, 2 m", osm=["barrier=chain"], front=0, status="speltestad", bevis=MILJO, anm="En stolpe och 2 m kedja längs x. Ställ dem 2 m isär och avsluta med SO_Pollare_01."),
    # park, by och skog (ärende 12)
    **{n: dict(OBJ, namn=f, osm=[o], front=0, krav="Högst 15 graders lutning.", status="speltestad", bevis=MILJO, anm="Står alltid lodrätt." + x) for n, f, o, x in (
        ("SO_Alg_Brons", "Älg i brons, staty", "tourism=artwork + artwork_type=statue", ""), ("SO_Dalahast", "Dalahäst, 3 m", "tourism=artwork + artwork_type=statue", " Sällan: högst en per karta."),
        ("SO_Runsten_01", "Runsten, Ulvs sten", "historic=runestone", ""), ("SO_Runsten_02", "Runsten, Gunnhilds sten", "historic=runestone", ""), ("SO_Runsten_03", "Runsten, Håkans sten", "historic=runestone", ""),
        ("SO_Midsommarstang", "Midsommarstång", "man_made=maypole (sommar)", " 9 m hög."), ("SO_Midsommarstang_Kal", "Midsommarstång utan löv", "man_made=maypole (övriga året)", " 9 m hög."))},
    **{"SO_Gardesgard_" + n: dict(OBJ, namn="Gärdesgård, " + f, osm=[o], front=0, status="speltestad", bevis=MILJO, anm="Följer markens lutning. Ligger längs x." + x) for n, f, o, x in (
        ("Rak", "mittdel 2 m", "barrier=fence + fence_type=roundpole", " Ställ delarna 2 m isär. Börja och sluta med SO_Gardesgard_Ande_V och _Ande_H."), ("Ande_V", "vänster ände 2 m", "barrier=fence + fence_type=roundpole", " Sågad ände i +x, till vänster framifrån."), ("Ande_H", "höger ände 2 m", "barrier=fence + fence_type=roundpole", " Sågad ände i -x, till höger framifrån."), ("Kort", "fristående 2 m", "barrier=fence + fence_type=roundpole", " Sågad i båda ändarna."), ("Horn", "hörn", "barrier=fence + fence_type=roundpole", ""), ("Grind", "grind", "barrier=gate (i gärdesgård)", " Grinden går att öppna."))},
    **{f"SO_Rabatt_{a}_{b}": dict(OBJ, namn=f"Rabatt, {c}, {d}", osm=["landuse=flowerbed"], front=None if a == "Rund" else 0, **({"ingen_front": True} if a == "Rund" else {}), grupp="rabatt_" + a.lower(),
        status="speltestad", bevis=MILJO, anm="Följer markens lutning. Välj årstid efter kartan.") for a, c in (("Rund", "rund"), ("Rak", "rak del"), ("Horn", "hörn"), ("Ande", "ände"))
        for b, d in (("Var", "vår"), ("Sommar", "sommar"), ("Host", "höst"))},
    # stadsparken och kyrkogården (ärende 16)
    "SO_Musikpaviljong": dict(OBJ, namn="Musikpaviljong", osm=["leisure=bandstand"], front=0, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Trappan är på framsidan."),
    "SO_Trabro": dict(OBJ, namn="Välvd träbro", osm=["bridge=yes + highway=footway (liten bäck i park)"], front=None, ingen_front=True, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Går längs x, 4,9 m."),
    "SO_Nacken": dict(OBJ, namn="Näcken, staty på sten, ställs i vatten", osm=["tourism=artwork + artwork_type=statue (vid vatten)"], front=0, krav="Origo ska ligga på vattenytan, 0,2 till 0,7 m djupt.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Egen påhittad staty. Bara en per karta."),
    "SO_Damm_Nackros": dict(OBJ, namn="Damm med näckrosor", osm=["natural=water + water=pond (liten, i park)"], front=0, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Egen vattenyta. Står alltid lodrätt."),
    "SO_Damm_Nacken": dict(OBJ, namn="Damm med Näcken", osm=["natural=water + water=pond (liten, i park)"], front=0, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Bara en per karta. Står alltid lodrätt."),
    "SO_Hack_Rak": dict(OBJ, namn="Häck, rak del 2 m", osm=["barrier=hedge"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Följer markens lutning. Ligger längs x, ställ delarna 2 m isär."),
    "SO_Hack_Horn": dict(OBJ, namn="Häck, hörn", osm=["barrier=hedge"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Följer markens lutning. Grannarna börjar 1 m bort, i -x och +z."),
    "SO_Hack_Port": dict(OBJ, namn="Häck, bågport", osm=["barrier=hedge + entrance"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Öppning 1,3 m."),
    "SO_Kyrkogardsmur_Rak": dict(OBJ, namn="Kyrkogårdsmur, 3 m", osm=["barrier=wall (runt landuse=cemetery)"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Ligger längs x, ställ delarna 3 m isär."),
    "SO_Kyrkogardsmur_Horn": dict(OBJ, namn="Kyrkogårdsmur, hörn", osm=["barrier=wall (runt landuse=cemetery)"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Grannarna börjar 1,5 m bort, i -x och +z."),
    "SO_Kyrkogrind": dict(OBJ, namn="Kyrkogrind med stolpar", osm=["barrier=gate (runt landuse=cemetery)"], front=0, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Två blad som går att öppna. Muren börjar 1,75 m åt var sida."),
    "SO_Minneslund": dict(OBJ, namn="Minneslund", osm=["landuse=cemetery (en per kyrkogård)"], front=0, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt."),
    "SO_Jarnkors": dict(OBJ, namn="Järnkors", osm=["cemetery=grave (äldre)"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt."),
    "SO_Gravstaket": dict(OBJ, namn="Grav med järnstaket", osm=["cemetery=grave (äldre)"], front=0, krav="Högst 8 graders lutning.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt."),
    "SO_Vattenpost": dict(OBJ, namn="Vattenpost", osm=["man_made=water_tap"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt."),
    "SO_Kannstall": dict(OBJ, namn="Ställ med vattenkannor", osm=["landuse=cemetery (vid vattenposten)"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt."),
    "SO_Gravsten_01": dict(OBJ, namn="Gravsten, svart och hög", osm=["cemetery=grave"], front=0, grupp="gravsten", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Texten är åt framsidan. Påhittade namn."),
    "SO_Gravsten_02": dict(OBJ, namn="Gravsten, grå familjegrav", osm=["cemetery=grave"], front=0, grupp="gravsten", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Texten är åt framsidan. Påhittade namn."),
    "SO_Gravsten_03": dict(OBJ, namn="Gravsten, röd granit", osm=["cemetery=grave"], front=0, grupp="gravsten", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Texten är åt framsidan. Påhittade namn."),
    "SO_Gravsten_04": dict(OBJ, namn="Gravsten, gammal kalksten", osm=["cemetery=grave"], front=0, grupp="gravsten", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Texten är åt framsidan. Påhittade namn."),
    "SO_Gravsten_05": dict(OBJ, namn="Gravsten, natursten", osm=["cemetery=grave"], front=0, grupp="gravsten", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Texten är åt framsidan. Påhittade namn."),
    "SO_Gravsten_06": dict(OBJ, namn="Gravsten, liggande", osm=["cemetery=grave"], front=0, grupp="gravsten", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Står alltid lodrätt. Texten är åt framsidan. Påhittade namn."),
    # byn, forntiden, vattnet och Residensstadens torg (ärende 16)
    "SO_Torgstand_Rod": dict(OBJ, namn="Torgstånd med rött tak", osm=["amenity=marketplace"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Torgstand_Bla": dict(OBJ, namn="Torgstånd med blått tak", osm=["amenity=marketplace"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Bautasten_01": dict(OBJ, namn="Bautasten, hög", osm=["historic=archaeological_site + site_type=megalith"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Bautasten_02": dict(OBJ, namn="Bautasten, låg", osm=["historic=archaeological_site + site_type=megalith"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Domarsten_01": dict(OBJ, namn="Domarsten 1", osm=["historic=archaeological_site + site_type=megalith"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Nio stenar i ring finns som färdig plats i Game Master."),
    "SO_Domarsten_02": dict(OBJ, namn="Domarsten 2", osm=["historic=archaeological_site + site_type=megalith"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Nio stenar i ring finns som färdig plats i Game Master."),
    "SO_Domarsten_03": dict(OBJ, namn="Domarsten 3", osm=["historic=archaeological_site + site_type=megalith"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Nio stenar i ring finns som färdig plats i Game Master."),
    "SO_Milsten": dict(OBJ, namn="Milsten", osm=["historic=milestone"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Texten är åt framsidan."),
    "SO_Brunn": dict(OBJ, namn="Brunn med vev", osm=["man_made=water_well"], front=0, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Vindskydd": dict(OBJ, namn="Vindskydd", osm=["amenity=shelter + shelter_type=lean_to"], front=0, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Öppningen är framsidan."),
    "SO_Badbrygga": dict(OBJ, namn="Badbrygga", osm=["man_made=pier (liten, vid badplats)"], front=0, krav="Ställs vid strandkanten. Framsidan pekar ut mot vattnet.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Ankare": dict(OBJ, namn="Gammalt ankare", osm=["historic=anchor"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Lind_Klippt_01": dict(OBJ, namn="Klippt lind 1", osm=["natural=tree_row (i stad)"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Kronan är 8 m lång. Ställ träden 6 m isär i rad."),
    "SO_Lind_Klippt_02": dict(OBJ, namn="Klippt lind 2", osm=["natural=tree_row (i stad)"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Som lind 1, annan krona."),
    "SO_Lind_Klippt_03": dict(OBJ, namn="Klippt lind 3", osm=["natural=tree_row (i stad)"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Som lind 1, annan krona."),
    "SO_Blomtrad": dict(OBJ, namn="Blomträd med korgar", osm=["place=square (pynt)"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Papperskorg": dict(OBJ, namn="Papperskorg, grön", osm=["amenity=waste_basket"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Stenbank": dict(OBJ, namn="Stenbänk, röd granit", osm=["amenity=bench + material=stone"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30."),
    "SO_Vagbank": dict(OBJ, namn="Vågformad bänk, betong", osm=["amenity=bench + material=concrete"], front=0, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="7 m lång."),
    "SO_Torgkiosk": dict(OBJ, namn="Torgkiosk med kupoltak", osm=["shop=kiosk (på torg)"], front=0, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Går inte att gå in i."),
    "SO_Torgfontan": dict(OBJ, namn="Torgfontän, avlång", osm=["amenity=fountain (på torg)"], front=0, ingen_front=True, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Ligger längs x, 12 m. Vattnet rör sig och hörs."),
    "SO_Torglykta": dict(OBJ, namn="Torglykta", osm=["highway=street_lamp (på torg)"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Tänds när det blir mörkt."),
    "SO_Svardsbryterskan": dict(OBJ, namn="Svärdsbryterskan, staty på låg sten", osm=["tourism=artwork + artwork_type=statue"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Egen påhittad staty. Bara en per karta."),
    "SO_Svardsbryterskan_Hog": dict(OBJ, namn="Svärdsbryterskan, hög sockel", osm=["tourism=artwork + artwork_type=statue"], front=0, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Bara en per karta."),
    "SO_Svardsbryterskan_Torg": dict(OBJ, namn="Svärdsbryterskan, hög sockel med trappsteg", osm=["tourism=artwork + artwork_type=statue"], front=0, krav="Plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Bara en per karta."),
    "SO_Residens_Golv": dict(OBJ, namn="Stenläggning till Residensstadens torg, 128 x 52 m", osm=["place=square + surface=sett"], front=0, ingen_front=True, krav="Bara helt plan mark.", status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Går inte att förstöra."),
    "SO_Langbord": dict(OBJ, namn="Långbord, dukat", osm=["tourism=picnic_site"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Följer markens lutning."),
    "SO_Eldstad": dict(OBJ, namn="Eldstad med stockar", osm=["leisure=firepit"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Följer markens lutning."),
    "SO_Natstall": dict(OBJ, namn="Nätställ med fiskenät", osm=["vid hamn eller fiskeläge"], front=0, ingen_front=True, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Följer markens lutning. Ligger längs x."),
    "SO_Syrenbersa": dict(OBJ, namn="Syrenberså", osm=["leisure=garden"], front=0, status="skript", bevis="Provad av skript i Workbench ur modden 2026-12-30: ställd ut, fotad och krockprovad. Provad med server och två klienter 2026-12-30.", anm="Följer markens lutning. Öppningen är framsidan."),
    "SO_Dass_01": dict(namn="Dass", kat="Building_Shed", osm=["building=toilets (på landet)", "amenity=toilets (på landet)", "vid fritidshus och sjöbodar"], lm=[], front=0, golv=None, trappa=None, **NY),
    **{f"SO_Brevlada_01_{f}": dict(OBJ, namn=f"Brevlåda, {t}", osm=["vid infarten till villor"], front=0, grupp="brevlada")
       for f, t in (("Svart", "svart"), ("Gron", "grön"), ("Vit", "vit"), ("Rod", "röd"))},
    "SO_Brevlada_Rad3": dict(OBJ, namn="Brevlådor, rad med 3", osm=["där en mindre väg möter en större"], front=0),
    "SO_Brevlada_Rad6": dict(OBJ, namn="Brevlådor, rad med 6", osm=["där en mindre väg möter en större"], front=0),
    "SO_Postlada_Gul": dict(OBJ, namn="Postlåda, gul", osm=["amenity=post_box"], front=0),
    "SO_Postlada_Bla": dict(OBJ, namn="Postlåda, blå", osm=["amenity=post_box (tillsammans med den gula)"], front=0),
    **{f"SO_Mjolkpall_01{a}{b}": dict(OBJ, namn="Mjölkpall" + (", röd" if a else "") + (" med kannor" if b else ""), osm=["vid vägen utanför building=farm"],
        front=0, grupp="mjolkpall") for a in ("", "_Rod") for b in ("", "_Kannor")},
    "SO_Eka_01": dict(OBJ, namn="Eka", osm=["leisure=marina", "man_made=pier"], front=None, ingen_front=True, hojd_origo="vattenytan", anm="Origo är vattenytan. Ligger längs z."),
    # etapp 3 (ärende 17)
    "SO_Glasskiosk": dict(OBJ, namn="Glasskiosk, öppen lucka", osm=["amenity=ice_cream + building=kiosk"], front=0, status="skript", bevis=MILJO3, anm="Liten halmgul träkiosk med snickarglädje, 2,3 x 2,3 m. Påhittade glassar på prislistan. Står alltid lodrätt."),
    "SO_Glasskiosk_Stangd": dict(OBJ, namn="Glasskiosk, stängd lucka", osm=["amenity=ice_cream + building=kiosk"], front=0, status="skript", bevis=MILJO3, anm="Liten halmgul träkiosk med snickarglädje, 2,3 x 2,3 m. Påhittade glassar på prislistan. Står alltid lodrätt."),
    "SO_Kraftlyktor": dict(OBJ, namn="Kräftskivelyktor på lina, två stolpar", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Kraftlyktor_Lina": dict(OBJ, namn="Kräftskivelyktor på lina utan stolpar, 5 m", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Kraftlykta_1": dict(OBJ, namn="Kräftskivelykta, randig röd och grön", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Kraftlykta_2": dict(OBJ, namn="Kräftskivelykta, farbror", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Kraftlykta_3": dict(OBJ, namn="Kräftskivelykta, måne som blinkar", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Kraftlykta_4": dict(OBJ, namn="Kräftskivelykta, gumma", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Kraftlykta_5": dict(OBJ, namn="Kräftskivelykta, randig blå", osm=["vid sommarstugor och uteplatser, augusti"], front=0, status="skript", bevis=MILJO3, anm="Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor. Står alltid lodrätt."),
    "SO_Skogstroll": dict(OBJ, namn="Skogstroll av rötter och sten", osm=["tourism=artwork (i skogen)"], front=0, status="skript", bevis=MILJO3, anm="Rotvälte runt ett mossigt block där man anar ett ansikte. Drygt 2 m högt. Står alltid lodrätt."),
    "SO_Vardkas": dict(OBJ, namn="Vårdkas, otänd", osm=["historic=beacon (på höjder vid kusten)"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Stockar resta som en kon, cirka 4,6 m hög. Finns otänd och brinnande. Står alltid lodrätt."),
    "SO_Vardkas_Brinner": dict(OBJ, namn="Vårdkas som brinner", osm=["historic=beacon (på höjder vid kusten)"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Stockar resta som en kon, cirka 4,6 m hög. Finns otänd och brinnande. Står alltid lodrätt."),
    "SO_Sjojungfru": dict(OBJ, namn="Sjöjungfru på sten, staty, ställs i vatten", osm=["tourism=artwork + artwork_type=statue (vid strand)"], front=0, status="skript", bevis=MILJO3, anm="Bronsfigur på en sten som går ned under vattenytan, så att den kan stå på olika djup. Står alltid lodrätt."),
    "SO_Sjomansminne": dict(OBJ, namn="Sjömansminne med ankare", osm=["historic=memorial (vid hamn)"], front=0, status="skript", bevis=MILJO3, anm="Rest granitsten med påhittat skepp och påhittade namn, och ett gammalt ankare. Står alltid lodrätt."),
    "SO_Kummel": dict(OBJ, namn="Kummel, sjömärke av sten", osm=["man_made=cairn (vid kust)"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Vitkalkat, väderbitet stenröse som sjömärke, drygt 2 m högt. Står alltid lodrätt."),
    "SO_Gravlykta_Jarn": dict(OBJ, namn="Gravlykta i gjutjärn, släckt", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravlykta_Jarn_Tand": dict(OBJ, namn="Gravlykta i gjutjärn, tänd", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravlykta_Rund": dict(OBJ, namn="Gravlykta i mässing, släckt", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravlykta_Rund_Tand": dict(OBJ, namn="Gravlykta i mässing, tänd", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravljus_Vitt": dict(OBJ, namn="Gravljus, vitt, släckt", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravljus_Vitt_Tand": dict(OBJ, namn="Gravljus, vitt, tänt", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravljus_Rott": dict(OBJ, namn="Gravljus, rött, släckt", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    "SO_Gravljus_Rott_Tand": dict(OBJ, namn="Gravljus, rött, tänt", osm=["landuse=cemetery"], front=0, ingen_front=True, status="skript", bevis=MILJO3, anm="Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd. Följer markens lutning."),
    # sex hustyper (ärende 14, tools/nyahus)
    "SO_Brandstation_01": dict(namn="Brandstation", kat="Building_Civic", osm=["amenity=fire_station", "building=fire_station"], lm=["Samhällsfunktion;Brandstation"], front=0, golv=0.05, golv_kalla=S, trappa=None, **NYH),
    **{f"SO_Stadshus_{n}": dict(namn="Stadskärnehus, " + t, kat=k, osm=o, lm=l, front=0, golv=0.20, golv_kalla=S, trappa=None, **NYH) for n, t, k, o, l in (
        ("01", "bostäder", "Building_Apartments", ["building=apartments (två våningar, gammal stadskärna)"], ["Bostad;Flerfamiljshus"]),
        ("02", "konditori i bottenvåningen", "Building_Commercial", ["shop=bakery", "shop=pastry", "amenity=cafe (gammal stadskärna)"], ["Verksamhet"]))},
    **{f"SO_Natstation_{n}": dict(namn="Transformatorstation, " + t, kat="landmark", osm=["building=transformer_tower", "power=substation + substation=minor_distribution"], lm=[], front=0, golv=0.01, golv_kalla=S, trappa=None,
        anm="Ledningsfästena sitter som på spelets TransformerSubstation_01.", **NYH) for n, t in (("01", "tegeltorn"), ("02", "putsat torn"))},
    **{f"SO_Stallverk_{n}": dict(namn="Ställverk" + t, kat="landmark", osm=["power=substation + substation=distribution"], lm=[], front=0, golv=0.04, golv_kalla=S, trappa=None, **NYH) for n, t in (("01", ", långt"), ("02", " med torn"))},
    **{f"SO_Fyr_{n}": dict(namn="Fyr, " + t, kat="landmark", osm=["man_made=lighthouse" + o], lm=[], front=0, golv=g, golv_kalla="golvet innanför dörren; mätningen träffar även sockeln och trappan", golv_fast=True, trappa=None, **NYH) for n, t, o, g in (
        ("01", "Tärnholmen", " (hög, över 25 m)", 0.60), ("02", "Kråkskär", " (18 till 25 m)", 0.75), ("03", "Måsklippan", " (smal)", 0.37), ("04", "Lillhällan", " (liten)", 0.33))},
    **{f"SO_Verkstad_{n}": dict(namn=t, kat="Building_Industrial", osm=o, lm=["Industri"], front=0, golv=g, golv_kalla=S, trappa=None, **NYH) for n, t, o, g in (
        ("01", "Bilverkstad", ["shop=car_repair"], 0.19), ("02", "Däckhotell, garage", ["shop=tyres"], 0.19), ("03", "Mekanisk verkstad", ["craft=metal_construction", "building=workshop"], 0.50))},
    **{f"SO_Jakttorn_{n}": dict(OBJ, namn="Jakttorn" + t, osm=["amenity=hunting_stand"], front=0, golv_kalla="står på marken", **NYH) for n, t in (("01", ", pass 7"), ("02", " med tak, pass 12"))},
    # ersätter SFP Objects (ärende 74): logen, huset med brutet tak, enplansvillan och vägskyltarna
    "SO_Loge_01": dict(namn="Loge, röd", kat="Building_Barn", osm=["building=barn"], lm=[], front=0, golv=None, trappa=None, **SFPE),
    **{f"SO_Mansard_01_{n}": dict(namn="Hus med brutet tak, " + t, kat="Building_House", osm=["building=house + roof:shape=gambrel"], lm=["Bostad;Småhus friliggande"], front=0, golv=0.45, golv_kalla=S, trappa=True, grupp="mansard", **SFPE)
       for n, t in (("Rod", "rött"), ("Gul", "gult"), ("Vit", "vitt"))},
    **{f"SO_Enplansvilla_01_{n}": dict(namn="Enplansvilla, " + t, kat="Building_House", osm=["building=detached + building:levels=1"], lm=["Bostad;Småhus friliggande"], front=0, golv=0.30, golv_kalla=S, trappa=False, grupp="enplansvilla", **SFPE)
       for n, t in (("TegelRod", "rött tegel"), ("TegelGul", "gult tegel"), ("TegelVit", "vitt tegel"), ("TraGron", "grön träpanel"), ("TraGul", "gul träpanel"))},
    **{f"SO_Vagskylt_{k}": dict(OBJ, namn="Vägskylt, " + s[0].lower() + s[1:], osm=[o], front=0, grupp="vagskylt", anm="Framsidan mot trafiken, stolpen vid vägkanten.", **SFPE) for k, (s, _, o) in SKYLTNAMN.items()},
}

# Delar som andra prefabs bär med sig. Kartan ska aldrig placera dem själva. (mönster mot sökvägen, etikett)
DELAR = [
    ("Miljo/SO_(Gatlykta_Glas|Blomurna_Tom|Gardesgard_Grindblad|Rabatt_[A-Za-z]+_Tom)", "del som andra objekt bär med sig eller ärver"),
    ("Miljo/SO_Fontan_01_Torr", "fontänens bas utan vatten, de andra fontänerna ärver den"),
    ("/Debug/|_Debug\\.et$", "färgdebug, inte för spel"),
    ("/Dst/", "ras, byts in av huset när det förstörs"),
    ("/Furniture/", "möblering, ingår i huset"),
    ("/Base/", "bas som andra hus ärver"),
    ("/Doors/|_Innerdorr\\.et$|_Port\\.et$|Pabyggnad/", "byggdel, ingår i huset"),
    ("/Moraklocka/", "möbel (moraklocka), ställs inne i husen"),
    ("/Nordic/Skyltar/", "skyltar som sitter i industrihusen"),
    ("/Inredning/|/Delar/|Korvkiosk_Dorr|Telefonkiosk_(Dorr|Glas)|Dass_Dorr", "byggdel eller butiksinredning, ingår i huset"),
    ("/Reklam/", "reklamaffischer, hängs på väggar"),
    ("Utemiljo/SO_(Atervinning|Lek)_", "enstaka del av återvinningsstationen eller lekplatsen, kan placeras för sig"),
    ("Forskola/SO_Fsk_", "förskolans möbler, skyltar, staket och gårdssaker, ingår i huset eller gården, kan placeras för sig"),
    ("BuildingParts/Skola/", "skolans anslag och klotter, ingår i skolan"),
    ("BuildingParts/", "byggdel eller fast inredning (till exempel kakelugn), ingår i huset"),
    ("Props/Nordic/Redskap/", "redskap, står inne i ladan och bodarna"),
    ("Props/Decorations/", "inredning (tavlor, affischer, mattor), hängs eller ställs inne i husen"),
]
