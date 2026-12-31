#!/bin/zsh
# usage: ref.sh <lesson number>   -> merges the reader's chunks, confirms them against the machine reading, builds the phrase list
S=${WORK:?set WORK to the folder holding wav/, asr/ and v2/}; R=${0:A:h:h}; L=$1
cd $S
python3 -I -c "
import json,sys
a=[x for f in sys.argv[2:] for x in json.load(open(f,encoding='utf-8'))]
json.dump(a,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=0); print('reader entries',len(a))" v2/ref/u$L-a.json v2/read/u$L-a1.json v2/read/u$L-a2.json
python3 -I $R/tools/ocr_confirm.py v2/ref/u$L-b.json v2/ref/u$L-unconfirmed.json v2/ref/u$L-a.json "$(cat v2/known.txt)" v2/ocr-1400.json v2/ocr-2000.json v2/ocr-2800.json
[ -f v2/ref/u$L-fixes.json ] || cp v2/ref/fixes-base.json v2/ref/u$L-fixes.json
[ -f v2/ref/u$L-extra.json ] || echo '[]' > v2/ref/u$L-extra.json
python3 -I $R/tools/mkref.py v2/ref/u$L.json "FSI Vietnamese Basic Course, volume 2 (1967), lesson $L. Text: one reader's transcription of the scanned pages, kept where the Mac's text recognition reads the same" v2/ref/u$L-a.json v2/ref/u$L-b.json v2/ref/u$L-extra.json v2/ref/u$L-fixes.json | cut -c1-1500
