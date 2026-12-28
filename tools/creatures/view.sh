#!/bin/bash
# view.sh <id> out.jpg '[["clip",time,yaw,pitch,dist,target_y,fov(,target_z,target_x)],...]' [columns] [dark] [WxH]   picture of a creature .glb in the real engine
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; f=$1; [ -f "$f" ] || f="$(dirname "$0")/../../game/assets/creatures/$1.glb"; f=$(realpath "$f"); o=$(realpath -m "$2"); V=${VIEWDIR:-$(dirname "$0")/view}; cd "$V"
timeout ${TMO:-300} xvfb-run -a -s "-screen 0 1920x1080x24" "$G" --path . --audio-driver Dummy --windowed --resolution ${6:-480x640} v.tscn -- "$f" "$o" "$3" ${4:-4} ${5:-day} 2>&1 | grep -vE "ALSA|^$|godot-cpu-note|Vulkan API|Godot Engine|WARNING: .*sRGB"
