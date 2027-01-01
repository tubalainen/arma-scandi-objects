# Swedish Objects

Svenska byggnader och rekvisita till Arma Reforger. En del är vanilla-hus som fått ny färg och svensk
inredning, en del är egna modeller som byggs av skript i Blender.

*Swedish buildings and props for Arma Reforger: re-skinned vanilla houses plus our own script-built models.
Our own work is MIT licensed. Some textures and prefabs are built on Bohemia Interactive's game data and are
**not** covered by the MIT license, see [below](#licens).*

**Katalog för kartbyggare (PDF):** [svenska](katalog/Swedish_Objects_katalog_sv.pdf) · [English](katalog/Swedish_Objects_catalogue_en.pdf).
Alla objekt med namnet i Workbench, beskrivning, mått och bilder. Modversionen som katalogen gäller står på omslaget och på varje sida.

![Villa från 60–70-talet i tre utföranden](skarmbilder/villa/villa60_oversikt.png)

## Läge

Senaste version på Workshop är 1.0.11 (2026-12-29). Modden hette tidigare Arma Scandinavian Objects. Repot, addonets ID och
GUID, prefabnamnen och sökvägarna är oförändrade. De norska, danska och finska objekten och Alko togs bort i 1.0.8.

Pågående arbete. Husen och sakerna är importerade i Arma Reforger Workbench, men det samlade testet i spelet (dörrar,
gångvägar, rivning) är inte klart, och några hus har kända fel att rätta. Se [speltest/resultat.md](speltest/resultat.md).
Repot fylls på löpande.

## Innehåll

| Del | Vad | Bygger på |
|---|---|---|
| Falurött trähus och gård | `SO_House_Wooden_E_1I01_Falu`, `SO_FarmHouse_E_1L01_Falu` | vanilla-hus, nya färger |
| Lamellhus, 3 våningar | `SO_Lamellhus_3van` | egen modell |
| Radhus, fyra hus i länga | `Radhus/` | egen modell |
| Villa från 60–70-talet | `SO_Villa60_*` | vanilla-hus, tre fasader |
| Tegelskola från 60–70-talet | `SO_Skola_Tegel`, `SO_Skola_Tegel_UtanKlotter` | vanilla-kasern, nytt tegel och ny inredning |
| Garage, förråd, friggebod, vedbod | `Smahus/SO_*` | vanilla-bodar, nya färger |
| Carport och utedass | `SO_Carport_01`, `SO_Dass_01` | egna modeller |
| Vitputsad landsortskyrka | `SO_Kyrka_Landsort` | vanilla-kyrka, ny puts och nytt tak |
| Ladugård med brutet tak | `Agriculture/Nordic/Ladugard/` | egen modell |
| Bensinstation Mackapär | `SO_Bensinstation_*`, `SO_Bensinpump_01` | egen modell |
| Livsmedelsbutik CIPCA och korvkiosk | `SO_Lanthandel_01`, `SO_Korvkiosk_01` | egna modeller |
| Systembolaget | `SO_Systembolaget_01`, med egna hyllor, kassor och skyltar | egen modell |
| Svenskt polishus | `SO_Polishus_SE`, med reception, arrest med låsbara celler (låset går att dyrka upp inifrån) och egen inredning | egen modell |
| Svensk polisstation i spelets villa | `SO_Polishus_SE_Villa`, spelets polisstation med arrest, omklädd | vanilla-hus, nya färger, skyltar och möbler, vårt lås på celldörren |
| Järnvägsstation Älgsjö | `Station/`, med perrong, spår och reklamaffischer | egen modell |
| Vattentorn, betong och tegel | `SO_Vattentorn_*` | egna modeller |
| Maskinhall och fabrik | `SO_Maskinhall_*`, `SO_Fabrik` | vanilla-hallar, nya färger, skyltar och egna påbyggnader |
| Sjöbod, båthus och eka | `Sjobod/` | egna modeller |
| Busskurar, flaggstång, återvinning, lekplats | `Props/Nordic/Utemiljo/` | egna modeller |
| Torget och parken: fontäner, statyn Lommannen, bronsälg, dalahäst, runstenar, midsommarstång, gatlyktor, soffor, gärdesgård och rabatter | `Structures/Cultural/Nordic/Miljo/`, `Props/Nordic/Miljo/` | egna modeller |
| Förskolan Älgkalven med gård och 110 lösa föremål | `Houses/Nordic/Forskola/`, `Props/Nordic/Forskola/` | spelets barack omklädd, egna modeller |
| Två Viggen: skenmål i plywood och AJ 37 | `Props/Nordic/Military/SO_Viggen_*` | modeller av andra, [egen licens](#licens) |
| Brevlådor, mjölkpallar, anslagstavlor, telefonkiosk, kakelugnar | `Smaobjekt/`, `Telefonkiosk/`, `Kakelugnar/` | egna modeller |
| Moraklocka i tre färger | `Moraklocka/` | egen modell |
| Flik i Game Master, "Swedish Objects", med 379 objekt | `PrefabsEditable/`, `Scripts/`, `Configs/` | eget skript |
| Tavlor, bonader, affischer, fotoramar, trasmattor, kyrkkonst | `Props/Decorations/` | egna och fria motiv i vanilla-ramar |
| Brandstation | `SO_Brandstation_01`, med två vagnhallar, larmställ och dagrum | spelets brandstation omklädd, egen tillbyggnad och inredning |
| Stadskärnehus: bostäder och konditori | `Houses/Nordic/Stad/` | spelets stadshus omklädda, egna skyltar och inredning |
| Transformatorstationer och ställverk | `Houses/Nordic/Nat/` | spelets hus omklädda |
| Fyra fyrar | `Industrial/Nordic/Fyr/` | spelets fyrar omklädda, egna målade band |
| Bilverkstad, däckhotell och mekanisk verkstad | `Houses/Nordic/Verk/` | spelets verkstäder omklädda, egen inredning |
| Jakttorn, öppet och med tak | `Structures/Nordic/Jakttorn/` | spelets jakttorn omklätt, eget tak |

Mått och kartdata för varje hus står i [objektlista/objektlista.md](objektlista/objektlista.md). Beslut och lärdomar står
i [NOTES.md](NOTES.md) och [prototyp-rapport.md](prototyp-rapport.md).

## Bygga själv

Lägg till `mod/SkandinaviskaObjekt/addon.gproj` i Arma Reforger Workbench. Testvärldarna och de färgade
felsökningshusen ingår inte, även om skripten och anteckningarna nämner dem.

Skripten i `tools/` är skrivna för utvecklarens dator. De gör `.tif`, `.fbx`, material och prefabs, medan `.edds`, `.xob`
och `.txo` skapas när Workbench importerar filerna. Skripten har fasta sökvägar till spelet, läser spelets avkodade
texturer och motiven ur `.tmp/` (motiven finns här i `motiv/`), och använder verktyg (`workbench-api-baseline`: `pak.py`,
`wb.py`, `import_asset.py`, samt `tools/wb_fix`) som inte ingår i repot. Räkna med att behöva anpassa dem.
`tools/synka.py` är det som fyller på repot.

## Licens

[MIT](LICENSE) gäller det vi själva har gjort: skripten, modellerna, våra egna motiv, texterna och det vi själva har
skrivit i material- och prefabfilerna.

**Workshop-versionen har en annan licens.** Den färdiga modden,
[Swedish Objects](https://reforger.armaplatform.com/workshop/4011137F1A614505), ges ut under
Arma Public License (APL), eftersom den även innehåller filer som bygger på spelets data. Hämtar du vårt eget material
härifrån gäller MIT, hämtar du den packade modden från Workshop gäller APL.

MIT gäller **inte**:

- **De två Viggen** (`Assets/Props/Nordic/Military/`, `Prefabs/Props/Nordic/Military/` och bilderna `SO_Viggen_*`). Modellerna är gjorda av andra och har Creative Commons-licenser:
  - `SO_Viggen_Skenmal*`: bygger på "[SAAB 37 Viggen decoy](https://sketchfab.com/3d-models/saab-37-viggen-decoy-277a4caaeb0e4b3eba95eeae05d545d6)" av [LuddePudde](https://sketchfab.com/ludde5000), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ändrat: full storlek, origo på marken, delade material, omgjorda texturer, kollision, brädhög och fallande brädor.
  - `SO_Viggen_AJ37*`: bygger på "[Saab 37 Viggen](https://sketchfab.com/3d-models/saab-37-viggen-c9f7b7de9d104d78b0e4a209d3628720)" av [42manako](https://sketchfab.com/42manako), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). **Får inte användas kommersiellt.** Ändrat: full storlek, origo på marken, omgjorda texturer, tonat glas och kollision.
- **Arma Reforger.** Prefabs och material här ärver från och hänvisar till spelets egna filer (`"{GUID}Prefabs/..."`).
  De filerna tillhör Bohemia Interactive, ingår inte och lyder under Bohemias villkor. Spelet krävs för att använda
  innehållet.
- **Texturer som bygger på Bohemias bilder.** Våra motiv är inlagda i spelets egna texturer, som tillhör Bohemia
  Interactive. Det gäller `.tif` och `.edds` för:
  - `Assets/Props/Decorations/**/*_BCR` (tavlor, affischer, bordsfoton, mattor och kyrkkonst)
  - `Assets/Structures/Cultural/Nordic/Kyrka/Data/SO_Kyrka_EXT_MLOD_BCR`
  - `Assets/Structures/Houses/Nordic/Skola/Data/SO_Skola_Anslag*_BCR`
  - `Assets/Structures/Infrastructure/Nordic/Station/Data/SO_Reklam_*_BCR`
- **Prefabs som är omarbetade kopior av spelets prefabs.** Det gäller, under `Prefabs/Structures/`:
  - `Houses/Nordic/Base/*_Sv.et`, `Houses/Nordic/Villa60/Base/*_Sv.et` och alla `*_furniture_sv.et`
  - `Houses/Nordic/SO_Skola_Tegel*.et` och `Houses/Nordic/Furniture/SO_Skola_Tegel*_furniture.et`
  - `Houses/Nordic/Smahus/Furniture/SO_Garage_*_furniture.et`
  - `Cultural/Nordic/SO_Kyrka_Landsort.et` och `Cultural/Nordic/Furniture/SO_Kyrka_Landsort_furniture.et`
  - `Services/Nordic/Furniture/SO_Polishus_SE_Villa_furniture_01.et`
- **Fontänens ljudprojekt** (`Sounds/Nordic/SO_Fontan.acp` och mallen `tools/miljo/fontan_mall.acp`), som är spelets eget vattenfall med ändrade värden.
- **Affischen från Arvikafestivalen 2004** (`motiv/affisch_arvika2004.png` och tavlorna med samma motiv). Namnet och
  affischen är inte våra att licensiera.
- **Verkliga varumärken och vapen**: Systembolagets och svenska polisens märken, samt Alkos och de norska, danska och finska polisernas
  märken i äldre versioner och bildkällor. De tillhör sina ägare och licensieras inte här. Det gäller `Assets/Structures/Services/Nordic/Statligt/Data/SO_Skylt_*`, `SO_Bolag_Varor_BCR` och
  affischerna med samma märken. Husen är inte kopplade till eller godkända av bolagen eller myndigheterna. Svenska polisens
  vapen är ritat av Koyos, efter Lokal_Profils `Polisen vapen.svg`
  ([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Polisen_vapen_bra.svg)), licens
  [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/). Bilden är ändrad: nedskalad och inlagd i skyltar och affischer.
- **Typsnittet Barlow** (`tools/publicering/foto/Barlow-Medium.ttf`), som har licensen
  [SIL OFL 1.1](tools/publicering/foto/Barlow-OFL.txt).
- **Skärmbilderna**, i den mån de visar spelets innehåll och Workbench.
- **Målningarna** nedan. De är i public domain och fria att använda, men är inte våra att licensiera.

| Fil i `motiv/` | Verk | Källa |
|---|---|---|
| `liljefors_algar_vinter.jpg` | Bruno Liljefors, Älgar i vinterlandskap (1922) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Bruno_Liljefors_-_%C3%84lgar_i_vinterlandskap_1922.jpg) |
| `liljefors_moose_forest.jpg` | Bruno Liljefors, Älg vid skogsbrynet (1920) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Bruno_Liljefors_-_Moose_at_the_edge_of_the_forest_1920.jpg) |
| `larsson_rott_hus.jpg` | Carl Larsson, Rött hus, Dalarö (1895) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Carl_Larsson_-_R%C3%B6tt_hus_Dalar%C3%B6_1895.jpg) |
| `zorn_midsommardans.jpg` | Anders Zorn, Midsommardans (1897) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Anders_Zorn_-_Midsummer_Dance_-_Google_Art_Project.jpg) |
| `eugen_molnet.jpg` | Prins Eugen, Molnet (1896), foto CC0 | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:The_Cloud_by_Prince_Eugen_of_Sweden_(Waldemarsudde).jpg) |
| `bauer_tuvstarr.jpg` | John Bauer, Ännu sitter Tuvstarr kvar (1913) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:John_Bauer_-_Princess_Tuvstarr_gazing_down_into_the_dark_waters_of_the_forest_tarn._-_Google_Art_Project.jpg) |

En del bilder är gjorda med AI (via PixelDojo): reklamaffischerna i `tools/station/reklam/`, matbilderna i
`tools/butik/motiv/`, åtta affischbilder för Systembolaget, Alko och polisen (`motiv/`), delar av `tools/smaobjekt/kalla/`, trä- och sandytorna till lekplatsen (`tools/utemiljo/kalla/lek_*_nb3.png`), varubilderna till Systembolaget (`tools/bolag/kalla/`), `motiv/affisch.png` och `motiv/koppar_raw.png`. Varumärkena på dem är påhittade, utom på affischerna för Systembolaget, Alko och polisen.

Socialmoderaterna är ett påhittat parti. Projektet är inte kopplat till eller godkänt av Bohemia Interactive.
