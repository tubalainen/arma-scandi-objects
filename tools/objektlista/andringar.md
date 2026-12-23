## Vad som behöver ändras i verktygen

Läst i kartgeneratorn v2.4.0 och importören v0.12.0. Inget är ändrat där. Generatorn har sedan kommit i v2.4.1, som inte är genomläst.

### Kartgeneratorn

1. **Växeln.** Lägg till ett `ObjectPack` för Arma Scandinavian Objects i `webapp/config/object_packs.py`. Dagens växel väljer mellan `auto` och `none`, och `auto` tar det första paketet som passar landet. Med två paket för Sverige skulle det alltid bli SFP Objects. Därför behövs antingen ett val mellan paketen eller stöd för båda samtidigt.
2. **Båda samtidigt är bäst.** Vägskyltarna hämtas bara när SFP Objects är valt (`SIGN_PACK_KEY` i `config/road_signs.py`). Väljer man Arma Scandinavian Objects i stället försvinner alltså de svenska vägskyltarna. SFP Objects saknar dessutom kyrkor, flerfamiljshus, garage och bodar, som vår mod har. Förslag: två växlar, där vår mod går först och SFP Objects fyller i resten.
3. **Tabellerna per hus.** Varje prefab behöver en rad för GUID, klass, höjdläge, mått, centrum, grund, golvhöjd och entré i `webapp/config/buildings.py`. Allt finns i `objekt.json` utom det som står under "Uppgifter som saknas".
4. **Storleksstegen per kategori.** `PACK_BUILDING_PREFABS`, `PACK_BUILDING_SIZE_CLASSES` och `PACK_BUILDING_LARGE_STOCK` behöver våra hus för bostad, flerfamiljshus, kyrka, skola, garage, bod, lada, bondgård, industri och samhälle. Prefabs med samma `variantgrupp` är färgvarianter och passar i `BUILDING_PREFAB_VARIANTS`.
5. **Regler som saknas eller hindrar oss i dag:**
   - Carportar hoppas över helt (`BUILDING_SKIP_TYPES`).
   - Hus i vatten hoppas över. Båthusen behöver ett undantag, och deras origo är vattenytan.
   - Radhus läggs med 12,25 m mellan husen (`TERRACE_ROW_PITCH_M`). Vår länga är fyra bostäder i ett hus med 6,60 m mellan bostäderna.
   - Vattentorn väljs efter höjd i `config/landmarks.py`. Våra två torn behöver läggas till där.
   - Det finns ingen regel för bensinstationer (`amenity=fuel`), brevlådor, postlådor, telefonkiosker, anslagstavlor, flaggstänger eller återvinningsstationer.
   - Busskurar har redan en regel (`BUS_SHEDS` i `config/landmarks.py`), och våra kurar har framsidan åt samma håll. Där räcker det att byta prefab: glaskuren i tätort, träkuren på landet.
   - Lekplatser byggs i dag av enstaka redskap (`config/land_use_sites.py`). Vår lekplats är en färdig samling och kräver plan mark, liksom återvinningsstationen. Generatorns gräns för lekredskap är 0,35 m höjdskillnad och kan användas även här.
   - Stationen måste vridas efter spåret, inte bara mot närmaste väg.
6. **Test.** `object_pack_arma_scandi_objects.json` har samma format som testfilen för SFP Objects och kan läggas i `webapp/tests/fixtures/`.

### Importören

Ingen kodändring ser ut att behövas. Den läser vilka moddar kartan kräver ur kartpaketet, letar efter mappen `<Namn>_<GUID>` och varnar om modden saknas. Modden finns på Workshop som version 1.0.0 och behöver vara nedladdad på datorn som importerar. Det är inte provat med vår mod än. Utvecklingsmappen `SkandinaviskaObjekt` hittas inte, eftersom namnet saknar GUID.

### Ordning

Modden är publicerad (1.0.0, 2026-12-22), så generatorn kan börja använda den. Workbench öppnar inte ett projekt vars mod saknas, så den måste laddas ner först. Prefabs får inte längre flyttas eller byta GUID.

### Om golvhöjderna

Golven är mätta i Workbench 2026-12-22 med strålar rakt ner genom husen. Kyrkan, fabriken, trähuset, lamellhuset och radhuset ger samma värde som tidigare kända tal. Bondgården gör det inte: generatorn har 0.09, vi mäter 0.28 i bostaden och 0.18 i ladan. Listan behåller 0.09 tills orsaken är utredd. Där en stor del av golvet ligger lägre än resten står den låga nivån, till exempel garagedelen i villorna.
