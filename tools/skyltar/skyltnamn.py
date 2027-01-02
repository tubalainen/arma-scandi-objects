"""Skyltarnas namn i Game Master (svenska och engelska) och vad de motsvarar i OpenStreetMap."""
_T = "traffic_sign="
NAMN = {
 **{f"Hastighet_{v}": (f"Hastighet {v}", f"speed limit {v}", f"maxspeed={v}") for v in range(30, 130, 10)},
 "Cykelbana": ("Cykelbana", "cycle path", "highway=cycleway + foot=no"), "Gangbana": ("Gångbana", "footpath", "highway=footway"), "Gang_Cykelbana": ("Gång- och cykelbana", "shared path", "highway=cycleway + foot=designated"),
 "Overgangsstalle": ("Övergångsställe", "pedestrian crossing", "highway=crossing"), "Stopp": ("Stopp", "stop", "highway=stop"), "Vajningsplikt": ("Väjningsplikt", "give way", "highway=give_way"),
 "Kryssmarke": ("Kryssmärke, järnväg", "level crossing cross", "railway=level_crossing"), "Jarnvag_Bommar": ("Järnväg med bommar", "level crossing with barriers", "railway=level_crossing + crossing:barrier=yes (före korsningen)"),
 "Jarnvag_Utan_Bommar": ("Järnväg utan bommar", "level crossing, no barriers", "railway=level_crossing + crossing:barrier=no (före korsningen)"),
 "Huvudled": ("Huvudled", "priority road", "priority_road=designated"), "Huvudled_Upphor": ("Huvudled upphör", "end of priority road", "priority_road=end"),
 "Motesplats": ("Mötesplats", "passing place", "highway=passing_place"), "Parkering": ("Parkering", "parking", "amenity=parking (infarten)"), "Atervandsvag": ("Återvändsväg", "dead end", "noexit=yes"),
 "Busshallplats": ("Busshållplats", "bus stop", "highway=bus_stop"), "Taxi": ("Taxi", "taxi", "amenity=taxi"), "Enkelriktat": ("Enkelriktat", "one way", "oneway=yes"),
 "Sjukhus": ("Sjukhus", "hospital", "amenity=hospital"), "Industriomrade": ("Industriområde", "industrial area", "landuse=industrial"), "Flygplats": ("Flygplats", "airport", "aeroway=aerodrome"), "Information": ("Information", "information", "tourism=information"),
 "Bensinstation": ("Bensinstation", "petrol station", "amenity=fuel"), "Servering": ("Servering", "cafe", "amenity=cafe"), "Restaurang": ("Restaurang", "restaurant", "amenity=restaurant"), "Hotell": ("Hotell", "hotel", "tourism=hotel"),
 "Vandrarhem": ("Vandrarhem", "hostel", "tourism=hostel"), "Stuga": ("Stuga", "cabin", "tourism=chalet"), "Campingplats": ("Campingplats", "campsite", "tourism=camp_site"), "Rastplats": ("Rastplats", "rest area", "highway=rest_area"),
 "Badplats": ("Badplats", "bathing place", "leisure=swimming_area"), "Toalett": ("Toalett", "toilet", "amenity=toilets"), "Sevardhet": ("Sevärdhet", "place of interest", "tourism=attraction"), "Gagata": ("Gågata", "pedestrian street", "highway=pedestrian"),
 "Motorvag": ("Motorväg", "motorway", "highway=motorway"), "Motorvag_Upphor": ("Motorväg upphör", "end of motorway", "highway=motorway (slutet)"), "Motortrafikled": ("Motortrafikled", "expressway", "motorroad=yes"), "Motortrafikled_Upphor": ("Motortrafikled upphör", "end of expressway", "motorroad=yes (slutet)"),
 "Tatort": ("Tätort", "built-up area", _T + "city_limit"), "Tatort_Upphor": ("Tätort upphör", "end of built-up area", _T + "city_limit (slutet)"), "Fartkamera": ("Fartkamera", "speed camera", "highway=speed_camera"),
 **{"Varning_" + k: ("Varning, " + s, "warning, " + e, _T + "hazard" + o) for k, s, e, o in (
  ("Alg", "älg", "moose", " + hazard=animal_crossing"), ("Annan_Fara", "annan fara", "other danger", ""), ("Avsmalnande_Vag", "avsmalnande väg", "road narrows", ""), ("Barn", "barn", "children", " + hazard=children"),
  ("Cirkulation", "cirkulationsplats", "roundabout", " (före junction=roundabout)"), ("Cyklande", "cyklande", "cyclists", ""), ("Farthinder", "farthinder", "speed bump", " (före traffic_calming=*)"), ("Gaende", "gående", "pedestrians", ""),
  ("Korsning_Huvudled", "korsning med mindre väg", "crossing with minor road", ""), ("Kurva_Hoger", "högerkurva", "bend to the right", ""), ("Kurva_Vanster", "vänsterkurva", "bend to the left", ""), ("Kurvor", "flera kurvor", "several bends", ""),
  ("Motande_Trafik", "mötande trafik", "oncoming traffic", ""), ("Ojamn_Vag", "ojämn väg", "uneven road", ""), ("Overgangsstalle", "övergångsställe", "pedestrian crossing", " (före highway=crossing)"), ("Slirig_Vag", "slirig väg", "slippery road", ""),
  ("Trafiksignal", "trafiksignal", "traffic lights", " (före highway=traffic_signals)"), ("Vagarbete", "vägarbete", "road works", " (vid highway=construction)"), ("Vagkorsning", "vägkorsning", "crossroads", ""))},
}
TITEL = {f"SO_Vagskylt_{k}": f"Vägskylt, {s[0].lower() + s[1:]} (road sign, {e})" for k, (s, e, _) in NAMN.items()}
