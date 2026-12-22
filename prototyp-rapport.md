# Prototyprapport: Skandinaviska objekt (steg 4)

Datum: 2026-12-21. Allt arbete gjordes på den här datorn i `Q:\Claude\skandinaviska objekt`,
med Workbench-verktygen i `..\workbench-api-baseline`. Inget är publicerat på Workshop och inget
ligger i git. Vanilla-filer är inte ändrade: allt är arv eller nya filer i addonen.

## Kort sammanfattning

| | Resultat |
|---|---|
| **Prototyp A: omfärgning av vanilla-hus** | **Fungerar.** Två falurödda hus (trähus och gård) med vita detaljer. De är byggda helt genom arv: ett nytt material som ärver vanilla-materialet och byter färg, och en ny prefab som ärver vanilla-huset. Fönster, dörrar, interiör och förstörelsekomponent följer med oförändrade. |
| **Prototyp B: eget lamellhus från skript** | **Fungerar som prototyp.** Ett 3-vånings lamellhus (24 × 10 m, 6 lägenheter, trapphus, balkonger) byggs av ett Python-skript i Blender och importeras till Workbench. Prefaben har 57 vanilla-fönster och -dörrar och 54 vanilla-möbler och står i testvärlden. |
| Tid | Cirka 2 timmar totalt (14:20–16:25), varav cirka 1 timme på prototyp B. |
| Testvärld | `mod\SkandinaviskaObjekt\Worlds\SO_Test.ent` (bygger på EmptyArland) |
| Skärmbilder | `skarmbilder\` (hela Workbench-fönstret) och `skarmbilder\visning\` (bara 3D-vyn) |

## Prototyp A: omfärgning (re-skin)

**Vad jag gjorde**

- Jag skapade addonen `Skandinaviska objekt` (`mod\SkandinaviskaObjekt\addon.gproj`), som bara är beroende av basspelet.
- `tools\gen_prototyp_a.py` skriver alla filer. De nya filerna är:
  - `Prefabs/Structures/Houses/Nordic/SO_House_Wooden_E_1I01_Falu.et`, som ärver `House_Wooden_E_1I01`.
  - `SO_FarmHouse_E_1L01_Falu.et`, som ärver `FarmHouse_E_1L01_Wood` och har vanillamöblerna som barn.
  - En falu-ruin (`Dst/SO_House_Wooden_E_1I01_Ruin_Falu.et`). Trähusets förstörelsekomponent pekar på den.
  - Två felsökningsvarianter där varje färglager har en egen färg.
  - 8 material (`.emat`) i `Assets/Structures/Houses/Nordic/Falu/Data/`. De ärver vanilla-materialen och ändrar bara färgerna (`Color_n`).
- Jag placerade husen i testvärlden med ett eget plugin och kontrollerade i Workbench att materialbytet och ruinbytet slog igenom.

**Vad jag lärde mig om materialen (uppmätt med felsökningsvarianten)**

- **House_Wooden_E_1I01**: ytterväggens material (EXT) har 4 färglager. Lager 1 är fläckar och puts, lager 2 grunden, lager 3 alla väggbrädor och lager 4 taket. **Väggar och knutbrädor ligger i samma lager**, så vita knutar går inte att få bara med färg. Det kräver en ny masktextur. De vita fönsterbågarna kommer från fönsterprefaberna, inte från väggen.
- **FarmHouse_E_1L01**: lager 1 och 2 är väggarna, lager 3 vindskivor och list. Där blev det falurött med vita detaljer direkt.
- Fjärrmodellen (MLOD) har en egen, bakad textur. Den behöver ett eget material för att huset ska vara rött på avstånd, och det har jag lagt till.
- Materialplatser: trähusets huvudmodell har EXT, INT, INT_MLOD, EXT_MLOD och portalmaterial. Ruinen har Bricks, EXT, INT_brick, INT, wall_Ruin_INT, UVwood och Ruin_MLOD. Gården har Ext1, Ext2, Int1, Int2, INT_MLOD och EXT_MLOD.

**Begränsningar**

- Gårdens ruin har vanilla-färgerna kvar, eftersom jag inte gjorde någon falu-ruin för den.
- Själva förstörelsen är inte provad i spelläge. Jag har bara kontrollerat att komponenten och ruinreferensen finns kvar och pekar rätt.
- Brevlådan (Mailbox_02) står bredvid i testvärlden men är inte ett barn i prefaben.

## Prototyp B: lamellhus från Blender-skript

**Vad jag gjorde**

1. Jag laddade ner en portabel Blender 4.5.18 LTS, med ditt godkännande och kontrollerad checksumma. Den ligger i `.tmp\blender`.
2. `tools\blender\lamellhus.py` bygger hela huset från parametrar:
   - Ytterväggar, 30 cm puts, med hål för fönster (130 × 142 cm, bröstning 85 cm) och dörrar.
   - Bjälklag, trapphus med tvåloppstrappa och vilplan, lägenhetsväggar och mellanväggar med dörröppningar.
   - Balkonger på gårdssidan och ett sadeltak med 22° lutning.
   - Tre visuella LOD-nivåer: LOD0 med 2 756 trianglar och interiör, LOD1 bara utsida och LOD2 bara skal.
   - Kollisionsmodeller för byggnad och skott (`UTM_`, med `usage` Building och FireGeo) och 57 portaler (`PRT_`).
   - UV-koordinater i meter. Skriptet exporterar FBX och en JSON-fil med alla öppningar.
3. `tools\gen_prototyp_b.py` skriver de 8 materialen. De använder vanilla-texturer från `_SharedData`, med färgton: ockragul puts, betongsockel, vita detaljer, rött tegeltak, vit invändig puts, trägolv, granittrappa och metallräcken. Inga egna texturer behövdes.
4. Samma skript skriver prefaben `Prefabs/Structures/Houses/Nordic/SO_Lamellhus_3van.et`. Den är en `SCR_DestructibleBuildingEntity` med förstörelsekomponenten Brick_Huge, och fönster och dörrar ligger som barn på exakta koordinater från JSON-filen.
5. Möblerna ligger i en egen möbelprefab, som hos vanilla: `Furniture/SO_Lamellhus_3van_furniture_01.et`. Varje lägenhet har kök, kylskåp, köksbord, soffa, soffbord, fåtölj, dubbelsäng, garderob och enkelsäng. Placeringen räknas fram från möblernas uppmätta mått.

**Problem på vägen och hur jag löste dem**

| Problem | Orsak | Lösning |
|---|---|---|
| Importen gav "Build failed" utan förklaring | Probvolymerna (`BOXVOL_`) | Jag delade upp modellen i delar och importerade dem var för sig. LOD, kolliders och portaler byggde, men allt med BOXVOL föll. Jag tog bort BOXVOL. Det är en öppen fråga hur de ska se ut. |
| Väggar syntes bara inifrån | Varje sida av en vägglåda hade egna hörn, så Blenders "räkna om normaler" kunde inte veta var utsidan var | Skriptet vänder nu varje sida bort från lådans mitt. |
| Balkongerna hamnade på gatusidan och fönstren satt fel | Workbench speglar z-axeln vid FBX-import, eftersom Enfusion är vänsterhänt | Ny axelmappning i skriptet. Nu sitter alla 57 fönster och dörrar i sina hål. |
| Materialen hittades inte ("Wrong GUID") | Workbench skapade tomma `.emat` utan `.meta` | Skriptet skriver nu materialen med exakt de GUID:er som modellens `.meta` redan pekar på. |
| Förstörelse skulle ha gett en hangar-ruin | `Brick_Huge`-komponenten har en hangar-ruin som standard | Jag tömde ruinlistan i prefaben. |
| Golvet blev ett rutmönster | `ST_Floor_House_E_01` är en atlas med flera golv | Jag bytte till trägolvet `ST_WoodPlanks_Floor_01`. |

**Begränsningar**

- Huset är **inte provat i spelläge**. Jag har inte gått in, provat dörrarna, skjutit eller förstört något. Kollisionsmodellerna och portalerna är alltså byggda men inte verifierade.
- Det finns ingen ruin, inga probvolymer (BOXVOL) och ingen ljusprob. Interiören kan därför bli för ljus eller för mörk i spelet.
- LOD-växlingen syns inte i mina bilder. Avståndsbilden blev för långt bort.
- Fönstren är vanilla-trähusets fönster med bruna bågar, och fasaden är enfärgad puts utan detaljer. Det ser "svenskt 50-tal" ut på håll men enkelt på nära håll.
- Inga sockets används. Fönster och dörrar sitter på fasta koordinater, vilket fungerar men är mindre flexibelt än vanillas socketsystem.

## Lärdomar från speltesten i GM-läget (2026-12-21)

Ägaren provspelade lamellhuset i sex omgångar. Det här är reglerna jag tog fram, så att nästa husprojekt slipper upptäcka dem igen. De gäller för egna Blender-modeller med vanilla-fönster och vanilla-möbler som barn.

**Fönster och glas på avstånd:**
- Fönster och dörrar är vanilla-prefaber som barn i väggens hål. Ingen LOD av husets modell får ha en yta i hålen. Annars blir glaset dolt i väggen.
- Mitt första LOD2 var en massiv låda med mörka rutor utanpå. Det gav svarta rutor med vit karm från cirka 100 m, och det tog fem varv att hitta orsaken.
- `lamellhus.py` skriver nu `HAL_BLOCKERADE` för varje LOD, och värdet ska vara 0.
- Prefabens MeshObject har `LODFactors { 500 75 3 }`, som vanilla-trähuset. Det har inte lika stor betydelse som att hålen är öppna.

**Flimmer (z-fighting):**
- Två ytor i samma plan flimrar. Gäller till exempel ledstång mot trappsteg, sockel mot fasad, takdetaljer mot taket och tavlor eller affischer mot vägg.
- `coplanar_report` kontrollerar varje LOD.
- Förskjut med 1 cm: räcken kortas 1 cm vid vilplanen och dörrhålen börjar 1 cm under golvet.
- Affischer sitter 5 mm från väggen och mattor 5 mm över golvet.
- Hål i väggarna måste begränsas till sitt band. Ett hål som gick utanför sockelbandet dubblerade väggbitarna, och det var det som flimrade på fasaden.

**Dörrar:**
- Huvudentrén går utåt.
- Lägenhetsdörrarna går inåt, eftersom de annars blockerar trappan.
- Balkongdörrarna på bottenvåningen behöver en uteplats med trappsteg.

**Framkomlighet:**
- `gen_prototyp_b.py` kontrollerar varje dörrblads fulla svep, 1,42 m, på båda sidor av dörren mot alla möbler. Det täcker även köksbordet vid diskbänken och balkongdörren mot soffbordet.
- Resultatet i sista omgången: 193 av 193 OK.
- Kylskåpet står med dörren utåt, mot rummet, och kompressorn mot väggen, direkt intill diskbänken.

**Stege och taklucka:**
- Ägaren föredrog vanilla, så takluckan är fyrens lucka (`HatchSet_Lightbeacon`, 1,48 × 1,48 m, öppningsbar). Den sitter med pitch 112° i takfallet.
- Stegen är `Ladder_ApartmentBuilding_5I01_294_B`. Underkanten står på golvet och toppen slutar under den stängda luckan.
- Stegkontrollen har 5 punkter.

**Rekvisita:**
- Tavlor och bonader (`SO_Tavla_*`), affischer A1/A3, fotoramar och trasmattor (`Prefabs/Props/Decorations/Rekvisita`) ärver vanilla-ramar. De placeras alltså med samma mått som vanilla-föräldern.
- Måtten finns i `tools/furniture_bounds.json`.
- I trähuset och bondgården byts vanilla-tavlorna mot svenska, och rekvisitan läggs på byråer och bord, i `gen_prototyp_a.py`.
- Inga tavlor får sitta framför fönster.

**Arbetssätt:**
- Varje rättning: bygg, generera, ta bilder med `capture.py` och titta på dem, och starta sedan GM för ägaren.
- Workbench-editorns bilder visar rätt LOD på avstånd. De duger som kontroll men ersätter inte ägarens test i GM-läget.

## Tidsåtgång (ungefärlig)

| Del | Tid |
|---|---|
| Inventering, addon, läsning av vanilla-filer | 20 min |
| Prototyp A, inklusive placering och 8 bilder | 35 min |
| Nedladdning av Blender och skriptet för lamellhuset | 35 min |
| Felsökning av importen (BOXVOL) | 15 min |
| Material, prefab, möbler, placering och tre bildrundor med rättningar | 25 min |

Varje Workbench-start tog 10–160 sekunder: placering cirka 10 s, import cirka 30 s, 8 bilder 80–160 s.

## Rekommendationer för nästa steg

1. **Omfärgning är vägen för trähus.** Falurött med vita detaljer går direkt på gården. För trähuset och liknande hus behövs en egen masktextur som skiljer knutbrädor från väggar. Det är en liten texturjobb per hustyp och inget nytt 3D-arbete.
2. **Skriptvägen fungerar för enkla, rätvinkliga hus** som lamellhus, radhus, Konsum-butiker och förråd. När skriptet väl finns tar en ny variant minuter, till exempel 4 våningar, annan längd eller en annan fasadfärg.
3. **Nästa tekniska steg för lamellhuset:**
   - Ett speltest i Workbench Play-läge: gå in, öppna dörrar, skjut genom väggar och förstör.
   - Ta reda på hur BOXVOL och ljusprob ska byggas. Jämför med en vanilla-byggnads modell.
   - En ruinmodell, även en enkel.
   - Egna texturer för svensk puts och fönster med vita bågar.
4. **Fler hustyper att prova:** ett rött tvåplanshus med vita knutar (omfärgning plus ny mask), en ladugård (omfärgning), ett radhus och en lägre villa från 70-talet (skript).

## Filer

| Fil | Vad |
|---|---|
| `tools\gen_prototyp_a.py` | Skriver allt för prototyp A |
| `tools\blender\lamellhus.py` | Bygger lamellhuset i Blender. Körs med `blender -b --factory-startup --python tools\blender\lamellhus.py -- <fbx> <json>` |
| `tools\blender\lamellhus.json` | Öppningar och mått från senaste körningen (läses av gen_prototyp_b.py) |
| `tools\blender\preview.py` | Snabba förhandsbilder ur Blender |
| `tools\gen_prototyp_b.py` | Skriver material, möbelprefab och byggnadsprefab för prototyp B |
| `tools\plugins\SO_PlacePlugin.c` | Placerar prefaber i testvärlden och rapporterar mått och material |
| `tools\plugins\SO_SocketProbePlugin.c` | Mäter barn och mått i prefaber, som fönster, dörrar och möbler |
| `tools\guids.json` | Sparade GUID:er, så att en omkörning ger samma filer |
| `.tmp\blender\` | Portabel Blender 4.5.18 (904 MB), sparad för omkörning av skriptet. Övrigt i `.tmp` är städat |
| `skarmbilder\` | 15 skärmbilder: A_* (omfärgning) och B_* (lamellhus) |
