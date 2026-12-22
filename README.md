# Arma Scandi Objects

Skandinaviska byggnader och rekvisita till Arma Reforger. En del är vanilla-hus som fått ny färg och svensk
inredning, en del är egna modeller som byggs av skript i Blender.

*Scandinavian buildings and props for Arma Reforger: re-skinned vanilla houses plus our own script-built models.
Our own work is MIT licensed. Files copied from or built on the game's own data are left out, see below.*

![Villa från 60–70-talet i tre utföranden](skarmbilder/villa/villa60_oversikt.png)

## Innehåll

| Del | Vad | Bygger på |
|---|---|---|
| Falurött trähus och gård | `SO_House_Wooden_E_1I01_Falu`, `SO_FarmHouse_E_1L01_Falu` | vanilla-hus, nya färger |
| Lamellhus, 3 våningar | `SO_Lamellhus_3van` | egen modell (`tools/blender/lamellhus.py`) |
| Villa från 60–70-talet | `SO_Villa60_*` | vanilla-hus, tre fasader |
| Garage, förråd, friggebod, vedbod | `Smahus/SO_*` | vanilla-bodar, nya färger |
| Carport | `SO_Carport_01` | egen modell (`tools/smahus/carport.py`) |
| Vitputsad landsortskyrka | `SO_Kyrka_Landsort` | vanilla-kyrka, ny puts och nytt tak |
| Tavlor, bonader, affischer, fotoramar, trasmattor | `SO_Tavla_*`, `SO_Affisch_*`, `SO_Foto_*`, `SO_Matta_*` | egna och fria motiv i vanilla-ramar |

Fler byggnader är under arbete och läggs till när de är klara. Mått, beslut och lärdomar står i [NOTES.md](NOTES.md)
och [prototyp-rapport.md](prototyp-rapport.md), som även nämner delar som inte finns här än.

## Det här saknas, med flit

**Repot är källmaterial, inte en färdig modd.** Några filer innehåller data ur spelet och kan inte spridas under MIT.
De återskapas av skripten ur din egen installation av Arma Reforger Tools. Deras `.meta`-filer finns kvar, så att
GUID:erna blir desamma.

| Saknas | Varför | Skapas av |
|---|---|---|
| `SO_Tavla_*_BCR`, `SO_Affisch_*_BCR`, `SO_Foto_*_BCR`, `SO_Matta_*_BCR` (tif, edds) | motivet ligger i spelets texturatlas | `tools/tavlor/make_textures.py`, `tools/tavlor/rekvisita2.py tex` |
| `SO_Kyrka_EXT_MLOD_BCR` (tif, edds) | omfärgad textur ur spelet | `tools/kyrka/make_mlod.py` |
| Trähusets, gårdens och villans `*_Sv.et` och `*_furniture_sv.et` | kopior av spelets prefabs med våra tavlor | `tools/gen_prototyp_a.py`, `tools/gen_villa.py` |
| Kyrkans prefab och möblering, garagens möblering | samma sak | `tools/kyrka/gen_kyrka.py`, `tools/smahus/gen_smahus.py` |

Utan dem saknar trähuset, gården, villan, kyrkan och garagen delar, och tavlorna saknar bild. Lamellhuset pekar
dessutom på en affisch som inte ingår.

Testvärldarna och de färgade felsökningshusen ingår inte heller, även om skripten och anteckningarna nämner dem.

Skripten är skrivna för utvecklarens dator. De har fasta sökvägar till spelet, läser spelets avkodade texturer och
motiven ur `.tmp/tavlor/` (motiven finns här i `motiv/`), och använder verktyg (`workbench-api-baseline`: `pak.py`,
`wb.py`, `import_asset.py`) som inte ingår i repot. Räkna med att behöva anpassa dem.

## Licens

[MIT](LICENSE) gäller det vi själva har gjort: skripten, modellerna, våra egna motiv, texterna och det vi själva har
skrivit i material- och prefabfilerna.

**Workshop-versionen får en annan licens.** Den färdiga modden på Arma Reforger Workshop är tänkt att ges ut under
Arma Public License (APL), eftersom den även innehåller filer som bygger på spelets data. Källmaterialet i det här
repot är MIT. Hämtar du något härifrån gäller MIT, hämtar du den packade modden från Workshop gäller APL.

MIT gäller **inte**:

- **Arma Reforger.** Prefabs och material här ärver från och hänvisar till spelets egna filer (`"{GUID}Prefabs/..."`).
  De filerna tillhör Bohemia Interactive, ingår inte och lyder under Bohemias villkor. Spelet krävs för att använda
  innehållet.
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

Socialmoderaterna är ett påhittat parti. Projektet är inte kopplat till eller godkänt av Bohemia Interactive.
