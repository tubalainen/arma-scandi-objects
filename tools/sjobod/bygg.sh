#!/bin/sh
# Bygger FBX + JSON + förhandsbilder i .tmp\sjobod (run_sjobod.py kopierar FBX till modden)
cd "$(dirname "$0")/../.." && W="$(cygpath -m "$PWD")" && .tmp/blender/blender-4.5.18-windows-x64/blender.exe -b --factory-startup --python tools/sjobod/hus.py -- "$W/.tmp/sjobod/out" "$W/tools/sjobod/hus.json" "$W/.tmp/sjobod/prev" 2>&1 | grep -v "^Saved\|^ Time\|^$\|^Fra:"
