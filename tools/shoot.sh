#!/bin/bash
# tools/shoot.sh shots.json outdir [WxH]
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; R=${3:-1280x720}; mkdir -p "$2"
cd "$(dirname "$0")/../game" && xvfb-run -a -s "-screen 0 1920x1080x24" "$G" --path . --audio-driver Dummy --windowed --resolution $R tests/shot.tscn -- "$(realpath "$1")" "$(realpath "$2")" 2>&1 | grep -vE "ALSA|^$|godot-cpu-note|Vulkan API" 
