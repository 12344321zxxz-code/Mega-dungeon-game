#!/bin/bash
# tools/run.sh tests/fight.tscn [args]   : checks all scripts first, then runs a test without pictures at fixed 60 steps. TMO = seconds
cd "$(dirname "$0")/.."; G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}
o=$(tools/check.sh); if echo "$o" | grep -q "ERROR"; then echo "$o"; exit 1; fi
S=$1; shift; cd game; timeout ${TMO:-300} "$G" --headless --path . --audio-driver Dummy --fixed-fps 60 "$S" -- "$@" 2>&1 | grep -vE "^$|Godot Engine|WARNING|^ +at:"
