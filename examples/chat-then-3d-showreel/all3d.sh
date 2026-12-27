# one scene at a time (memory and disk); stops by itself under 2 GB free
B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P"
run(){ [ $(df -m /System/Volumes/Data | tail -1 | awk '{print $4}') -lt 2000 ] && { echo "STOP low disk before $2" >> work/3d.log; exit 1; }; $B b3d/$1 -- $2 2>&1 | grep --line-buffered -E "FRAME|Error|line [0-9]" >> work/3d.log; }
for s in cafe bags tablet tiles crt case cloud toys phone; do run props.py $s; done
for s in A C B; do run rooms.py $s; done; run props.py keys; echo DONE >> work/3d.log
