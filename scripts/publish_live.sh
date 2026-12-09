#!/bin/bash
# 画面と動きの最新版を neochi-live（GitHub Pages）へ出す
set -e
SRC=/home/claude/live2; DST=/home/claude/neochi-live
STAMP=$(TZ=Asia/Tokyo date '+%m/%d %H:%M')
python3 - "$SRC/index.html" "$DST/index.html" "$STAMP" <<'P'
import sys
s=open(sys.argv[1]).read()
i=s.index('<head>')+6
open(sys.argv[2],'w').write(s[:i]+'<script>window.__LIVE="'+sys.argv[3]+'"</script>'+s[i:])
P
for f in aqua3d aquarium2 lantern scenes2 glfx rain2 sa; do cp $SRC/$f.js $DST/; done
touch $DST/.nojekyll
echo "published $STAMP"
