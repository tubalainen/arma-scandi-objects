#!/bin/bash
# ARG="--layer" bash ... skickar flaggor vidare. Kör en generator och behåller bara prefabs och indata: materialen dämpas efteråt av tools/ljus och ska inte skrivas tillbaka ljusa.
#   bash tools/feedback/kor.sh tools/radhus/gen_radhus.py [emat]     emat: låt materialändringar stå kvar
M=mod/SkandinaviskaObjekt; n=$(basename $1); ut=.tmp/fb/ut_$n.txt; mkdir -p .tmp/fb
mkdir -p $M/Worlds/SO_Test_GM_Layers; [ -f $M/Worlds/SO_Test_GM_Layers/default.layer ] || : > $M/Worlds/SO_Test_GM_Layers/default.layer
timeout 100 python $1 $ARG > $ut 2>&1; r=$?
[ "$2" = emat ] || git diff --name-only -- '*.emat' | tr '\n' '\0' | xargs -0 -r git checkout -q --
rm -rf $M/Worlds $M/Prefabs/Structures/Houses/Nordic/Smahus/Debug; find $M/Assets -name '*_dbg_*' -delete; find $M \( -name "SO_Villa60_Debug*" \) -delete
echo "== $1 exit $r"; [ $r -ne 0 ] && tail -4 $ut; grep -iE "ratta|varning|krock|FEL|error" $ut | head -12
git status --short -- mod tools ':!tools/feedback'
