#!/bin/zsh
# zsh build.sh <wide|tall>...  draws the film in parts, joins them, adds the music. A silent copy is kept for a song added inside an app.
set -e; cd "${0:h}"; python3 words.py; python3 mix.py; N=1672; P=5
for f in "$@"; do n=16x9; [[ $f = tall ]] && n=9x16; pids=()
  for i in {0..$((P-1))}; do node film/render.mjs $f video work/p_${f}_$i.mp4 $((N*i/P)) $((N*(i+1)/P)) & pids+=($!); done
  for p in $pids; do wait $p; done
  : > work/l_$f.txt; for i in {0..$((P-1))}; do echo "file 'p_${f}_$i.mp4'" >> work/l_$f.txt; done
  ffmpeg -v error -y -f concat -safe 0 -i work/l_$f.txt -c copy -movflags +faststart work/silent_$f.mp4
  ffmpeg -v error -y -i work/silent_$f.mp4 -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart work/out_$f.mp4
  mv work/silent_$f.mp4 film-$n-no-music.mp4; mv work/out_$f.mp4 film-$n.mp4; rm work/p_${f}_*.mp4; done
