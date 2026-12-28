# bakar, gör TIF och LOD, bygger kiosken till .tmp/kioskinrede/bygge. Kör från projektroten i Git Bash, 4 till 12 min.
B=$(ls .tmp/blender/*/blender.exe); U=.tmp/kioskinrede/ut
$B -b --factory-startup --python tools/kioskinrede/baka.py -- $U baka 4096 > .tmp/kioskinrede/baka.log 2>&1
grep -q "BAKA OK" .tmp/kioskinrede/baka.log || { tail -20 .tmp/kioskinrede/baka.log; exit 1; }
grep -E "ATLAS|SPARAT" .tmp/kioskinrede/baka.log
python tools/kioskinrede/till_tif.py $U || exit 1
$B -b --factory-startup --python tools/kioskinrede/lod.py -- $U .34 | grep -E "LOD|Error"
$B -b --factory-startup --python tools/smaobjekt/smaobjekt.py -- .tmp/kioskinrede/bygge .tmp/smaobjekt/mats.json .tmp/smaobjekt/smaobjekt.json 2>&1 | grep -E "Korvkiosk:|Error|OBJEKT OK"
python tools/smaobjekt/gen_smaobjekt.py dry | grep -E "FEL|KONTROLL"
