#!/bin/sh
# Bygger FBX + JSON + blend i .tmp/station (run_station.py kopierar till modden)
cd "$(dirname "$0")/../.." && W="$(cygpath -m "$PWD")" && .tmp/blender/blender-4.5.18-windows-x64/blender.exe -b --factory-startup --python tools/station/station.py -- "$W/.tmp/station/out" "$W/tools/station/station.json" "$W/.tmp/station/out/s.blend" 2>&1 | grep -v "^Saved\|^ Time\|^$\|^Fra:\|^FBX\|export finished"
