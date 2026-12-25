#!/bin/sh
# Bygger FBX + JSON + förhandsbilder för båda tornen i .tmp/vattentorn (kopieras till modden av run_vattentorn.py)
cd "$(dirname "$0")/../.." && W="$(cygpath -m "$PWD")"
for k in ${1:-svamp tegel svamp_ruin tegel_ruin}; do
  case $k in svamp*) n=SO_Vattentorn_Svamp;; *) n=SO_Vattentorn_Tegel;; esac; case $k in *_ruin) n=${n}_Ruin;; esac
  .tmp/blender/blender-4.5.18-windows-x64/blender.exe -b --factory-startup --python tools/vattentorn/vattentorn.py -- $k "$W/.tmp/vattentorn/$n.fbx" "$W/.tmp/vattentorn/$k.json" "$W/.tmp/vattentorn/prev/" 2>&1 | grep -v "^Saved\|^ Time\|^$\|^Fra:"
done
