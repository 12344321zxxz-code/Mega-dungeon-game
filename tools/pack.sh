#!/bin/bash
# tools/pack.sh level|after : stones.bin -> stones.scn with detail levels
cd "$(dirname "$0")/../game"; G=$(ls /home/claude/tools/godot/Godot_* | head -1); flock /tmp/godot.lock timeout 900 $G --headless --path . look/pack.tscn -- $1 2>&1 | grep -E "cells|SCRIPT"
