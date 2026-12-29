#!/bin/bash
# tools/cost.sh names… : where triangles and draw calls come from (cameras of tests/tour.json). LODT=2 sets the detail threshold
cd "$(dirname "$0")/.."; o=$(tools/check.sh); echo "$o" | grep -q ERROR && { echo "$o"; exit 1; }; python3 -c "
import json,sys; L=json.load(open('${LIST:-tests/tour.json}')); n=sys.argv[1:]; json.dump([l for l in L if not n or any(l[0].startswith(a) for a in n)],open('/tmp/cost.json','w'))" "$@"
G=$(ls /home/claude/tools/godot/Godot_* | head -1); cd game; flock /tmp/godot.lock timeout ${TMO:-900} xvfb-run -a -s "-screen 0 ${RES:-1920x1080}x24" $G --path . --audio-driver Dummy tests/cost.tscn 2>&1 | grep -E "ERROR|gd:|all \["
