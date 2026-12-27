#!/bin/zsh
cd ${0:a:h}; node promo.mjs
ffmpeg -v error -y -loop 1 -framerate 30 -i work/pg_bg.png -i ~/Movies/my-talking-clip.mp4 -loop 1 -framerate 30 -i work/pg_m1.png -loop 1 -framerate 30 -i work/pg_sh.png -i new-setup-violet-9x16.mp4 -loop 1 -framerate 30 -i work/pg_m2.png -loop 1 -framerate 30 -i work/pg_top.png -filter_complex "
[1:v]fps=30,scale=360:640:flags=lanczos:in_color_matrix=bt709,format=gbrap[b];[2]format=gray[bm];[b][bm]alphamerge[B];
[4:v]scale=604:1074:flags=lanczos:in_color_matrix=bt709,format=gbrap[a];[5]format=gray[am];[a][am]alphamerge[A];
[0][B]overlay=84:476:format=gbrp[x];[x][3]overlay=format=gbrp[y];[y][A]overlay=376:262:format=gbrp[z];[z][6]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" \
 -map "[v]" -map 4:a -frames:v 896 -r 30 -c:v libx264 -crf 17 -preset fast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart work/promo.mp4 && mv work/promo.mp4 before-after-promo-9x16.mp4
