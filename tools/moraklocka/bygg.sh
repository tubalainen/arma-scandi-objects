# texturer, modell och kontroller (utan Workbench, rör inte modden). Kör från projektroten i Git Bash.
python tools/moraklocka/make_texturer.py && python tools/moraklocka/gen_mora.py pre || exit 1
.tmp/blender/*/blender.exe -b --factory-startup --python tools/moraklocka/mora.py -- .tmp/moraklocka/in .tmp/moraklocka/mats.json .tmp/moraklocka/mora.json 2>&1 | grep -E "MODELL|CP|NORMALFEL|Error|error|line|OK"
python tools/moraklocka/gen_mora.py dry
