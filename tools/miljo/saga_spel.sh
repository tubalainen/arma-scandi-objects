# bash e3s.sh <karta> <steg>
cd "/q/Claude/skandinaviska objekt"; BL=$(ls .tmp/blender/*/blender.exe|head -1); O=.tmp/miljo/e3spel; mkdir -p $O
timeout ${TID:-590} "$BL" -b --factory-startup --disable-autoexec --python tools/miljo/saga_spel.py -- "Q:/Claude/skandinaviska objekt/$O" "Q:/Claude/skandinaviska objekt/$O/mats.json" "Q:/Claude/skandinaviska objekt/$O/ut_$1.json" $1 $2 > $O/log_$1.txt 2>&1; echo slut $?
grep -E "HÄMT|GÖMT|GLES|LOD|KLAR|BAKAT|MODELL|NORMALF|GRAFIK|Error|error|File|assert" $O/log_$1.txt | tail -${RADER:-40} | cut -c1-260
