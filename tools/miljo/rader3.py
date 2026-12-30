"""Etapp 2, omgång 3 och Residensstadens torg i de delade listorna. python rader3.py <rot> [status bevis]. Körs först när proven är godkända."""
import re, sys
from pathlib import Path
R = Path(sys.argv[1])
# namn: (titel, osm, framsida, krav, not)
STR = {
 "SO_Torgstand_Rod": ("Torgstånd med rött tak (market stall, red)", "amenity=marketplace", 0, "", ""),
 "SO_Torgstand_Bla": ("Torgstånd med blått tak (market stall, blue)", "amenity=marketplace", 0, "", ""),
 "SO_Bautasten_01": ("Bautasten, hög (standing stone, tall)", "historic=archaeological_site + site_type=megalith", 0, "", ""),
 "SO_Bautasten_02": ("Bautasten, låg (standing stone, low)", "historic=archaeological_site + site_type=megalith", 0, "", ""),
 **{f"SO_Domarsten_0{i}": (f"Domarsten {i} (stone circle, single stone {i})", "historic=archaeological_site + site_type=megalith", None, "", "Nio stenar i ring finns som färdig plats i Game Master.") for i in (1, 2, 3)},
 "SO_Milsten": ("Milsten (milestone)", "historic=milestone", 0, "", "Texten är åt framsidan."),
 "SO_Brunn": ("Brunn med vev (well with winch)", "man_made=water_well", 0, "Plan mark.", ""),
 "SO_Vindskydd": ("Vindskydd (lean-to shelter)", "amenity=shelter + shelter_type=lean_to", 0, "Plan mark.", "Öppningen är framsidan."),
 "SO_Badbrygga": ("Badbrygga (swimming jetty)", "man_made=pier (liten, vid badplats)", 0, "Ställs vid strandkanten. Framsidan pekar ut mot vattnet.", ""),
 "SO_Ankare": ("Gammalt ankare (old anchor)", "historic=anchor", 0, "", ""),
 "SO_Lind_Klippt_01": ("Klippt lind 1 (pollarded lime tree 1)", "natural=tree_row (i stad)", None, "", "Kronan är 8 m lång. Ställ träden 6 m isär i rad."),
 "SO_Lind_Klippt_02": ("Klippt lind 2 (pollarded lime tree 2)", "natural=tree_row (i stad)", None, "", "Som lind 1, annan krona."),
 "SO_Lind_Klippt_03": ("Klippt lind 3 (pollarded lime tree 3)", "natural=tree_row (i stad)", None, "", "Som lind 1, annan krona."),
 "SO_Blomtrad": ("Blomträd med korgar (flower tree, baskets)", "place=square (pynt)", None, "", ""),
 "SO_Papperskorg": ("Papperskorg, grön (litter bin, green)", "amenity=waste_basket", 0, "", ""),
 "SO_Stenbank": ("Stenbänk, röd granit (stone bench, red granite)", "amenity=bench + material=stone", 0, "", ""),
 "SO_Vagbank": ("Vågformad bänk, betong (wave-shaped bench, concrete)", "amenity=bench + material=concrete", 0, "Plan mark.", "7 m lång."),
 "SO_Torgkiosk": ("Torgkiosk med kupoltak (square kiosk, domed roof)", "shop=kiosk (på torg)", 0, "Plan mark.", "Går inte att gå in i."),
 "SO_Torgfontan": ("Torgfontän, avlång (square fountain, oblong)", "amenity=fountain (på torg)", None, "Plan mark.", "Ligger längs x, 12 m. Vattnet rör sig och hörs."),
 "SO_Torglykta": ("Torglykta (square lamp)", "highway=street_lamp (på torg)", None, "", "Tänds när det blir mörkt."),
 "SO_Svardsbryterskan": ("Svärdsbryterskan, staty på låg sten (statue, the sword breaker)", "tourism=artwork + artwork_type=statue", 0, "", "Egen påhittad staty. Bara en per karta."),
 "SO_Svardsbryterskan_Hog": ("Svärdsbryterskan, hög sockel (statue, the sword breaker, high plinth)", "tourism=artwork + artwork_type=statue", 0, "Plan mark.", "Bara en per karta."),
 "SO_Svardsbryterskan_Torg": ("Svärdsbryterskan, hög sockel med trappsteg (statue, the sword breaker, on steps)", "tourism=artwork + artwork_type=statue", 0, "Plan mark.", "Bara en per karta."),
 "SO_Residens_Golv": ("Stenläggning till Residensstadens torg, 128 x 52 m (paving, 128 x 52 m)", "place=square + surface=sett", None, "Bara helt plan mark.", "Går inte att förstöra."),
}
PRO = {
 "SO_Langbord": ("Långbord, dukat (long table, laid)", "tourism=picnic_site", None, "", "Följer markens lutning."),
 "SO_Eldstad": ("Eldstad med stockar (fire pit with logs)", "leisure=firepit", None, "", "Följer markens lutning."),
 "SO_Natstall": ("Nätställ med fiskenät (net drying rack)", "vid hamn eller fiskeläge", None, "", "Följer markens lutning. Ligger längs x."),
 "SO_Syrenbersa": ("Syrenberså (lilac arbour)", "leisure=garden", 0, "", "Följer markens lutning. Öppningen är framsidan."),
}
def las(f):
    b = f.read_bytes().decode("utf-8")
    return b.replace("\r\n", "\n"), "\r\n" if "\r\n" in b else "\n"
f = R / "tools/gm/gm_objekt.py"
s, nl = las(f)
for rub, D in (('"Structures/Cultural/Nordic/Miljo": (107, "sak", {', STR), ('"Props/Nordic/Miljo": (107, "sak", {', PRO)):
    nya = {k: v for k, v in D.items() if f'"{k}":' not in s}
    if not nya:
        continue
    i = s.index(rub)
    j = s.index("\n  }),", i) if "\n  })," in s[i:i + 9000] else -1
    assert j > 0 and '": (10' not in s[i + len(rub):j], rub
    s = s[:j] + "".join(f'\n  "{k}": "{v[0]}",' for k, v in nya.items()) + s[j:]
if '"SO_Torglykta_Glas"' not in s:
    a = 'INTE = {"SO_Dass_Dorr", '
    assert s.count(a) == 1
    s = s.replace(a, a + '"SO_Torglykta_Glas", ')
compile(s, str(f), "exec")
f.write_bytes(s.replace("\n", nl).encode("utf-8"))
print("gm_objekt klar")
if len(sys.argv) > 3:
    f = R / "tools/objektlista/katalog.py"
    s, nl = las(f)
    A = {k: v for k, v in (STR | PRO).items() if f'"{k}"' not in s}
    rad = "    # byn, forntiden, vattnet och Residensstadens torg (ärende 16)\n" if A else ""
    for k, (t, o, fr, kr, no) in A.items():
        rad += f'    "{k}": dict(OBJ, namn="{t.rsplit(" (", 1)[0]}", osm=["{o}"], front={0 if fr is None else fr}, ' + ("ingen_front=True, " if fr is None else "") + (f'krav="{kr}", ' if kr else "") + f'status="{sys.argv[2]}", bevis="{sys.argv[3]}"' + (f', anm="{no}"' if no else "") + "),\n"
    a = '    "SO_Dass_01": dict(namn="Dass"'
    assert s.count(a) == 1
    s = s.replace(a, rad + a)
    compile(s, str(f), "exec")
    f.write_bytes(s.replace("\n", nl).encode("utf-8"))
    print("katalog", len(A))
