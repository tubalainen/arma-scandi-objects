# material + modeller + kontroller (utan Workbench). Kör från projektroten i Git Bash.
python tools/smaobjekt/gen_smaobjekt.py pre || exit 1
.tmp/blender/*/blender.exe -b --factory-startup --python tools/smaobjekt/smaobjekt.py -- mod/SkandinaviskaObjekt/Assets/Props/Nordic/Smaobjekt .tmp/smaobjekt/mats.json .tmp/smaobjekt/smaobjekt.json 2>&1 | grep -E "MODELL|CP|NORMALFEL|Error|error|line|OK"
python tools/smaobjekt/gen_smaobjekt.py dry
