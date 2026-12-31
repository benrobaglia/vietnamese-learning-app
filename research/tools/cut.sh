#!/bin/zsh
# usage: cut.sh <lesson number>   -> cuts each tape of the lesson, then rechecks and exports the clips into the project
S=${WORK:?set WORK to the folder holding wav/, asr/ and v2/}; R=${0:A:h:h}; L=$1
cd $S
for w in wav/unit$L-*-16k.wav; do
  n=$(basename $w -16k.wav); t=${n#unit}
  asr/venv/bin/python -I $R/tools/cut_lesson.py $w wav/$n.wav asr/v2/$n-words.json cut/u$t v2/ref/u$L.json u$t 2>&1 | tail -4
done
asr/venv/bin/python -I $R/tools/finalize_lesson.py $R/fsi-lesson$L v2/ref/u$L.json cut/u$L-* 2>&1 | grep -v "%|" | tail -25
