# material-ID, modeller och kontroller (utan Workbench, rör inte modden). Kör från projektroten i Git Bash.
python tools/utemiljo/gen_utemiljo.py pre || exit 1
.tmp/blender/*/blender.exe -b --factory-startup --python tools/utemiljo/utemiljo.py -- .tmp/utemiljo/in .tmp/utemiljo/mats.json .tmp/utemiljo/utemiljo.json 2>&1 | grep -E "MODELL|CP|NORMALFEL|Error|error|line|OK"
python tools/utemiljo/gen_utemiljo.py dry
