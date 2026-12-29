#!/bin/bash
# rebuild the improved look test and take pictures: tools/look_all.sh outdir [cameras]
cd "$(dirname "$0")/look" && python3 rooms.py 2>&1 | grep -E "tris|Error|error|settled"; cd ../../game; G=$(ls /home/claude/tools/godot/Godot_* | head -1); flock /tmp/godot.lock timeout 300 $G --headless --path . look/pack.tscn -- after 2>&1 | grep -E "cells|SCRIPT"; cd ..; tools/look.sh after "$@" | grep -v note
