"""Etapp 3 (ärende 17): namn i Game Masters lista och rader till objektlistan. Läggs in i tools/gm/gm_objekt.py och katalogen först i vår kötur.
Mappen avgör hur objektet står: Structures står lodrätt, Props följer marken."""
STRUCTURES = {
    "SO_Glasskiosk": "Glasskiosk, öppen lucka (ice cream kiosk, open)",
    "SO_Glasskiosk_Stangd": "Glasskiosk, stängd lucka (ice cream kiosk, closed)",
    "SO_Kraftlyktor": "Kräftskivelyktor på lina, två stolpar (crayfish party lanterns, two posts)",
    "SO_Kraftlyktor_Lina": "Kräftskivelyktor på lina utan stolpar, 5 m (crayfish party lanterns, line only, 5 m)",
    **{f"SO_Kraftlykta_{i}": f"Kräftskivelykta, {sv} (crayfish party lantern, {en})" for i, sv, en in ((1, "randig röd och grön", "striped 1"), (2, "farbror", "old man"), (3, "måne som blinkar", "winking moon"), (4, "gumma", "old lady"), (5, "randig blå", "striped 2"))},
    "SO_Skogstroll": "Skogstroll av rötter och sten (forest troll, roots and rock)",
    "SO_Vardkas": "Vårdkas, otänd (beacon pyre, unlit)",
    "SO_Vardkas_Brinner": "Vårdkas som brinner (beacon pyre, burning)",
    "SO_Sjojungfru": "Sjöjungfru på sten, staty, ställs i vatten (statue, mermaid on rock, place in water)",
    "SO_Sjomansminne": "Sjömansminne med ankare (seamen's memorial with anchor)",
    "SO_Kummel": "Kummel, sjömärke av sten (stone cairn, sea mark)",
}
PROPS = {f"SO_{n}{s}": f"{sv}{ts} ({en}, {te})" for n, sv, en in (("Gravlykta_Jarn", "Gravlykta i gjutjärn", "grave lantern, cast iron"), ("Gravlykta_Rund", "Gravlykta i mässing", "grave lantern, brass"), ("Gravljus_Vitt", "Gravljus, vitt", "grave candle, white"), ("Gravljus_Rott", "Gravljus, rött", "grave candle, red"))
         for s, ts, te in (("", ", släckt", "unlit"), ("_Tand", ", tänt" if n.startswith("Gravljus") else ", tänd", "lit"))}
KATALOG = {
    "SO_Glasskiosk": "Liten halmgul träkiosk med snickarglädje, 2,3 x 2,3 m. Påhittade glassar på prislistan.",
    "SO_Kraftlyktor": "Fem papperslyktor på en 5 m lång lina. De vajar i vinden och lyser svagt på natten. Finns utan stolpar, till att hänga mellan hus eller träd, och som lösa lyktor.",
    "SO_Skogstroll": "Rotvälte runt ett mossigt block där man anar ett ansikte. Drygt 2 m högt.",
    "SO_Vardkas": "Stockar resta som en kon, cirka 4,6 m hög. Finns otänd och brinnande.",
    "SO_Sjojungfru": "Bronsfigur på en sten som går ned under vattenytan, så att den kan stå på olika djup.",
    "SO_Sjomansminne": "Rest granitsten med påhittat skepp och påhittade namn, och ett gammalt ankare.",
    "SO_Kummel": "Vitkalkat, väderbitet stenröse som sjömärke, drygt 2 m högt.",
    "SO_Gravlykta_Jarn": "Till kyrkogården. Den tända har ett svagt ljus utan skuggor, som släcks på avstånd.",
}
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    A = {**STRUCTURES, **PROPS}
    assert set(KATALOG) <= set(A)
    print(len(A), "objekt, längsta namnet", max(map(len, A.values())), "tecken")
    print("\n".join(f"{k}: {v}" for k, v in A.items()))
