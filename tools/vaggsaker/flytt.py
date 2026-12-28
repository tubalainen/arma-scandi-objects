"""Flyttar av väggsaker, valda ur mätningen och bilderna (issue #5). Läses av plats.py. Nyckel: (omgång, hus), nummer ur omgångens dom.json."""
SK, IN, LUFT = "skymdes av annat", "satt inne i väggen", "hängde fritt i luften"
VILLA = {0: dict(dx=-.82, varfor="krockade med bonaden"), 1: dict(ut=.02, varfor=IN), 7: dict(dx=-2.85, ut=.003, varfor="bakom köksskåpet")}
FLYTT = {
    ("fore", "SO_Fabrik"): {
        38: dict(dx=-.15, dy=-.05, varfor=SK), 44: dict(dy=.25, varfor=SK), 42: dict(vid=31, dx=-3, ut=.004, varfor="bakom lasttaket"),
        50: dict(dx=1.8, varfor=SK), 52: dict(dx=-.3, varfor="klipptes av plåtskåpet"),
        # väggen x=-0,5 syns längre fram än sin kollision: affischerna hängs på väggar där bilderna visar att de syns
        59: dict(vid=57, dx=-1.2, ut=.006, varfor="inne i en pelare"), 49: dict(vid=54, dx=1.2, dy=-.04, ut=.006, varfor=LUFT), 58: dict(vid=52, dx=-1.2, ut=.006, varfor=IN), 53: dict(vid=54, dx=-1.2, dy=-.04, ut=.006, varfor=IN),
        55: dict(vid=54, dx=2.4, ut=.005, varfor="bakom trappan"), 56: dict(vid=54, dx=-2.4, ut=.006, varfor=LUFT)},
    ("fore", "SO_Villa60_PanelGul"): VILLA, ("fore", "SO_Villa60_TegelRod"): VILLA,
    ("fore", "SO_Friggebod_Falu"): {2: dict(dz=.022, varfor="en bräda gick igenom motivet")},
    ("fore", "SO_Forrad_Falu"): {0: dict(dx=-.55, dy=-.3, dz=.012, varfor="mellan bjälken och säcken")},
    ("fore", "SO_Vattentorn_Tegel"): {17: dict(dy=.1, varfor="elskåpet")},
    ("fore", "SO_Garage_Vit"): {0: dict(ut=.02, varfor=IN), 1: dict(ut=.02, varfor=IN)},
    ("fore", "SO_Radhus_4"): {10: dict(dz=.042, varfor=IN), 29: dict(dz=.042, varfor=IN)},
    ("fore2", "SO_Skola_Tegel"): {
        25: dict(dy=.25, varfor="sockeln"), 28: dict(dy=.2, varfor="sockeln"), 30: dict(dy=.25, varfor="sockeln"), 18: dict(dy=-.12, varfor="fönsterblecket"),
        26: dict(dx=-1.05, varfor="stupröret"), 35: dict(dx=-.2, varfor="stupröret"),
        38: dict(dx=-.6, ut=.02, varfor=SK), 42: dict(dx=.9, ut=.04, varfor=SK), 43: dict(dx=.75, ut=.02, varfor=SK), 44: dict(dx=-1.2, ut=.02, varfor=SK),
        56: dict(dx=1.35, ut=.04, varfor=SK), 57: dict(dx=1.35, ut=.02, varfor=SK), 61: dict(dx=-1.2, dy=-.3, ut=.02, varfor="krukväxten"),
        **{n: dict(ut=u, varfor=IN) for n, u in ((45, .02), (51, .028), (52, .04), (58, .02), (59, .02), (60, .024), (76, .028))},
        49: dict(dy=.12, ut=.03, varfor="röd text på den röda färgkanten"), 66: dict(dx=.36, varfor="spolröret"), 67: dict(dx=.36, varfor="spolröret"), 73: dict(dx=.34, varfor="spolröret"), 74: dict(dx=.2, varfor="spolröret"),
        80: dict(dx=.36, varfor="spolröret"), 81: dict(dx=.34, varfor="spolröret"),
        103: dict(vid=111, dx=.6, ut=.003, varfor=SK), 107: dict(dx=-.6, ut=.02, z=-.028, varfor=SK), 104: dict(ut=.02, varfor=IN), 106: dict(dx=-1.65, ut=.02, varfor=SK),
        109: dict(dx=-1.8, ut=.02, z=-.028, varfor=SK), 110: dict(dx=-.2, ut=.02, varfor=SK), 144: dict(dx=-3., ut=.012, z=-.055, varfor="svarta tavlan"), 92: dict(dy=.45, varfor="svarta tavlan"),
        146: dict(dy=.3, varfor="krukväxten")},
    ("fore2", "SO_Kyrka_Landsort"): {5: dict(dy=-.3, varfor="fönstret"), 9: dict(dx=-.6, dy=-.3, varfor="pelaren"), 10: dict(dx=.6, dy=-.3, varfor="pelaren")},
    ("fore2", "SO_Bensinstation_Butik"): {14: dict(dx=.15, varfor="förbandslådan"), 9: dict(vid=3, dx=1., ut=.006, varfor="läskkylen"), 10: dict(vid=5, dx=-.75, ut=.006, varfor="läskkylen"),
        11: dict(vid=1, dx=.7, dy=-.1, ut=.006, varfor="läskkylen")},
    ("fore2", "SO_Station_01"): {11: dict(ut=.03, varfor=IN), 14: dict(dy=.12, varfor="papperskorgen"), 10: dict(dy=.15, varfor="säcken")},
}
# annat än väggsaker: {fil: {ID: rad}} rakt in i rattat.json
OVRIGT = {}
