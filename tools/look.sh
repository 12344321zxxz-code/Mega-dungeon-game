#!/bin/bash
# tools/look.sh before|after outdir [camera numbers]   : pictures of the look test, same cameras. RES=1280x720
cd "$(dirname "$0")/.."; o=$(tools/check.sh); if echo "$o" | grep -q ERROR; then echo "$o"; exit 1; fi
G=${GODOT:-$(ls /home/claude/tools/godot/Godot_* | head -1)}; mkdir -p "$2"; O=$(realpath "$2"); W=$1; shift 2; cd game
flock /tmp/godot.lock timeout ${TMO:-570} xvfb-run -a -s "-screen 0 ${RES:-960x540}x24" "$G" --path . --audio-driver Dummy --windowed --resolution ${RES:-960x540} look/look.tscn -- "$O" $W "$@" 2>&1 | grep -E "ERROR|gd:|tris"
