# Nya hustyper (ärende 14)

Spelets hus kläs om till svenska: spelets stomme behålls, material byts och egna delar läggs på.

| Fil | Gör |
|---|---|
| `vanilj.py`, `spelmat.py`, `pynt.py` | Läser spelets prefabar, modeller och material, och moddens befintliga pynt |
| `scenrit.py`, `egnamat.py`, `ark.py` | Ritar huset i Blender med spelets delar och våra egna |
| `form.py`, `rutor.json` | Byggsats, delvis lånad från förskolan |
| `brand/` | Brandstationen: `ute.py`, `inne.py`, `plan.py` (möblering), `tex.py`, `mat.py`, `hela.py` (bilder) |
| `loge/` | Den röda logen (ärende 77): panel, knutar, inredning och fjärrtextur på spelets trälada |
| `mansard/` | Huset med brutet tak (ärende 81): helt egen stomme i `plan.py`, `ute.py` och `inne.py`, slitage, ruin, bilder och spelfiler. `prov.py` mäter möbler, dörrslag och fri väg |
| `enplan/` | Enplansvillan (ärende 82): tegel eller träpanel i fem färger, indragen entré, öppen spis och altan. Egna trädgårdsmöbler och grill i `prylar.py`, i övrigt samma delar som `mansard/` |
| `brand/jacka.py` | Räknar larmjackornas tygfall till `jackor.npz` |

Bygg en modell: `blender -b --factory-startup --python tools\nyahus\brand\bygg.py -- <fbx-mapp> <mats.json> <ut.json> [namn]`

Bilder: `blender -b --factory-startup --python tools\nyahus\brand\hela.py -- fram,i_hall [prov]`

Spelets egna filer läses på plats och följer inte med här. Förskolans texturer och växter (ärende 13) måste finnas.
