#!/bin/zsh
# full render in 5 parts side by side, then the sound: ./build.sh <out.mp4>
cd ${0:a:h}; rm -f work/part_*.mp4(N); OUT=${1:-film-1x1.mp4}
for r in "0 115" "115 215" "215 245" "245 380" "380 555"; do set -- ${=r}; nice -n 5 node render.mjs video work/part_$(printf %04d $1).mp4 $1 $2 || touch work/FAILED & done; wait
[ -e work/FAILED ] && { rm work/FAILED; echo "a part failed"; exit 1; }
[ -e work/mix.wav ] || python3 $([ -d sounds ] && echo sound-mix.py || echo sound.py)
ls work/part_*.mp4 | sed "s#work/#file '#;s#\$#'#" > work/parts.txt
ffmpeg -v error -y -f concat -i work/parts.txt -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 18.5 -movflags +faststart work/tmp.mp4 && mv work/tmp.mp4 $OUT && ls -l $OUT
