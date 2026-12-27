#!/bin/zsh
# full render in 6 parallel parts, then sound: ./build.sh
cd ${0:a:h}; rm -f work/part_*.mp4
PARTS=("0 95" "95 200" "200 400" "400 610" "610 750" "750 896")
for r in $PARTS; do set -- ${=r}; node render.mjs video work/part_$(printf %04d $1).mp4 $1 $2 & done; wait
ls work/part_*.mp4 | sed "s#work/#file '#;s#\$#'#" > work/parts.txt
ffmpeg -v error -y -f concat -i work/parts.txt -i sound/mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart work/tmp.mp4 && mv work/tmp.mp4 new-setup-violet-9x16.mp4
