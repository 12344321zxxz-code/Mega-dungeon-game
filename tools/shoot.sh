#!/bin/bash
# tools/shoot.sh shots.json outdir [WxH]
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; R=${3:-1280x720}; A=$(realpath "$1"); mkdir -p "$2"; B=$(realpath "$2"); SELF=$(realpath "$0")
cd "$(dirname "$0")/../game"; "$(dirname "$SELF")/check.sh" | grep -v checked && exit 1; TMO=${TMO:-500};  timeout $TMO xvfb-run -a -s "-screen 0 1920x1080x24" "$G" --path . --audio-driver Dummy ${FIXED:+--fixed-fps 60} --windowed --resolution $R ${SCENE:-tests/shot.tscn} -- $([ -z "$SCENE" ] && echo "$A") "$B" 2>&1 | grep -vE "ALSA|^$|godot-cpu-note|Vulkan API" 
