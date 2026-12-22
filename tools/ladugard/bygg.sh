#!/bin/sh
# Bygger FBX + JSON + förhandsbilder i .tmp (kopieras till modden av run_ladugard.py)
cd "$(dirname "$0")/../.." && W="$(cygpath -m "$PWD")" && .tmp/blender/blender-4.5.18-windows-x64/blender.exe -b --factory-startup --python tools/ladugard/ladugard.py -- "$W/.tmp/ladugard/SO_Ladugard_01.fbx" "$W/tools/ladugard/ladugard.json" "$W/.tmp/ladugard/prev/" 2>&1 | grep -v "^Saved\|^ Time\|^$\|^Fra:"
