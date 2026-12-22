# material + modeller + kontroller (utan Workbench). Kör från projektroten i Git Bash.
set -e
python tools/bensin/gen_bensin.py pre
.tmp/blender/*/blender.exe -b --factory-startup --python tools/bensin/bensin.py -- mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Bensin .tmp/bensin/mats.json .tmp/bensin/bensin.json 2>&1 | grep -E "MODELL|CP|HAL|Error|error|OK"
python tools/bensin/gen_bensin.py dry
