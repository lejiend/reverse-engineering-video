# bash setup.sh : run once in a new film's folder. Reuses the finished 3D shots (no 30 minute render) and makes stills possible straight away.
cd "$(dirname "$0")"; F=output/reverse-engineering-video/chat-then-3d-showreel/rebuild
mkdir -p work/s; for d in seq tex; do [ -d $d ] || { [ -d "$F/$d" ] && cp -Rc "$F/$d" $d; } || echo "$d is missing: make it with node tex.mjs, python3 clouds.py, bash all3d.sh, bash long3d.sh (about 45 minutes)"; done
ls seq | wc -l | xargs echo "3D shots ready:"
