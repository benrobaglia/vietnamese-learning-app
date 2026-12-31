#!/bin/zsh
# resumable: convert each tape, then transcribe with word timings (no digits)
S=${WORK:?set WORK to the folder holding wav/, asr/ and v2/}
R=${0:A:h:h}
cd $S
for f in $R/fsi-source/tapes/unit1[1-5]-*.mp3; do
  n=$(basename $f .mp3)
  [ -s wav/$n-16k.wav ] || afconvert -f WAVE -d LEI16@16000 -c 1 $f wav/$n-16k.wav
  [ -s wav/$n.wav ] || afconvert -f WAVE -d LEI16@22050 -c 1 $f wav/$n.wav
done
for f in $R/fsi-source/tapes/unit1[1-5]-*.mp3; do
  n=$(basename $f .mp3)
  [ -s asr/v2/$n-words.json ] && continue
  asr/venv/bin/python -I $R/tools/transcribe.py wav/$n-16k.wav asr/v2/$n-words.tmp mlx-community/whisper-large-v3-turbo nodigits 2>&1 | grep -v "%|" | tail -1
  [ -s asr/v2/$n-words.tmp ] && mv asr/v2/$n-words.tmp asr/v2/$n-words.json
  echo "done $n $(date +%H:%M)"
done
echo ALLDONE
