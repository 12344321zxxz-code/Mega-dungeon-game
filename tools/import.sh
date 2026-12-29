#!/bin/bash
# import new files, fix texture settings, import again (safe beside other runs)
cd "$(dirname "$0")/../game"; G=$(ls /home/claude/tools/godot/Godot_* | head -1)
flock /tmp/godot.lock timeout 900 $G --headless --path . --import >/tmp/import.log 2>&1; n=$(python3 ../tools/import_fix.py | grep -oE "[0-9]+$"); echo "changed $n"; [ "$n" != 0 ] && flock /tmp/godot.lock timeout 900 $G --headless --path . --import >>/tmp/import.log 2>&1; grep -E "^ERROR|SCRIPT" /tmp/import.log | grep -v leaked | sort | uniq -c | head -5
