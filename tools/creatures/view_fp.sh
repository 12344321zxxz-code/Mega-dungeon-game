#!/bin/bash
# view_fp.sh out.jpg '[["idle",0],["slash_r",0.24](,fov,pitch,yaw)...]' cols WxH [enemy id]   what the player sees
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; D=$(realpath "$(dirname "$0")"); C="$D/../../game/assets/creatures"; o=$(realpath -m "$1"); cd "$D/view"
timeout ${TMO:-300} xvfb-run -a -s "-screen 0 1920x1200x24" "$G" --path . --audio-driver Dummy --windowed --resolution ${4:-640x360} fp.tscn -- "$C/player_arms.glb" "$o" "$2" ${3:-3} ${5:+$C/$5.glb} 2>&1 | grep -vE "ALSA|^$|godot-cpu-note|Vulkan|Godot Engine|WARNING: .*sRGB"
