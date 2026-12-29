#!/bin/bash
# tools/play.sh outdir part ...   : robot plays a fixed script in the real game and takes pictures (parts: start arms talk kick ghosts)
cd "$(dirname "$0")/.."; o=$(tools/check.sh); if echo "$o" | grep -q ERROR; then echo "$o"; exit 1; fi
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; mkdir -p "$1"; O=$(realpath "$1"); shift; cd game
timeout ${TMO:-570} xvfb-run -a -s "-screen 0 ${RES:-960x540}x24" "$G" --path . --audio-driver Dummy --fixed-fps 60 --windowed --resolution ${RES:-960x540} tests/play.tscn -- "$O" --bot "$@" 2>&1 | grep -E "ERROR|gd:|pic|hint"
