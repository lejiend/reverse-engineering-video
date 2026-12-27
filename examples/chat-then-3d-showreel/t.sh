# ./t.sh <file.py> <scene> <frames> [percent]   test frames into work/test_*
F=$3 P=${4:-50} /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P b3d/$1 -- $2 2>&1 | grep -E "FRAME|Error|line [0-9]" | tail -8
