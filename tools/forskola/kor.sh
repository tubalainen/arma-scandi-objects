# bash tools/forskola/kor.sh <regex> [json]   bygger och visar loggens viktiga rader
BL=.tmp/blender/blender-4.5.18-windows-x64/blender.exe
"$BL" -b --factory-startup --python tools/forskola/bygg.py -- .tmp/forskola/fbx .tmp/forskola/fbx/mats.json .tmp/forskola/fbx/${2:-ut_prov}.json "$1" > .tmp/forskola/bygg_${2:-ut_prov}.log 2>&1
grep -E "MODELL|Error|error|CP |NORMAL|File|  CP|SMAOBJEKT" .tmp/forskola/bygg_${2:-ut_prov}.log | cut -c1-210
