# the calm version: longer, slower moves -> seq/<name>L (30 pictures a second, every second frame)
B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P"
g(){ SUF=L SLOW=$3 NN=$4 $B b3d/$1 -- $2 2>&1 | grep --line-buffered -E "FRAME|Error|line [0-9]" >> work/3dL.log; }
g props.py case 1.6 67; g props.py crt 1.6 45; g rooms.py A 1 194; g props.py keys 2.25 132; g rooms.py B 1 132; g rooms.py C 1.35 132; echo DONE >> work/3dL.log
