#!/bin/bash
# tools/props/sheet.sh shots.json out.jpg [columns] [WxH]   pictures of props with the game's materials, straight from the .glb (no import needed)
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; S=$(realpath "$0"); A=$(realpath "$1"); O=$(realpath -m "$2"); cd "$(dirname "$S")/../../game"
flock /tmp/godot.lock timeout ${TMO:-240} xvfb-run -a -s "-screen 0 1100x760x24" "$G" --path . --audio-driver Dummy --windowed --resolution ${4:-900x640} -s "$(dirname "$S")/sheet.gd" -- "$A" "$O" ${3:-2} 2>&1 | grep -vE "ALSA|^$|godot-cpu-note|Vulkan|Godot Engine|WARNING: .*sRGB" | head -${LINES_:-30}
