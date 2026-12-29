#!/bin/bash
# tools/tour.sh outdir [names…]: pictures of the real level from tests/tour.json (RES=960x540). FAST=1 without soft edges
cd "$(dirname "$0")/.."; o=$(tools/check.sh); echo "$o" | grep -q ERROR && { echo "$o"; exit 1; }; D=$1; shift; mkdir -p "$D"; D=$(realpath "$D")
T=/tmp/tour_$$.json; trap "rm -f $T" EXIT; python3 -c "
import json,sys; L=json.load(open('${LIST:-tests/tour.json}')); n=sys.argv[1:]; json.dump([l for l in L if not n or any(l[0].startswith(a) for a in n)],open('/tmp/tour_'+'$$'+'.json','w'))" "$@"
G=$(ls /home/claude/tools/godot/Godot_* | head -1); cd game; export NOCOL=1; flock /tmp/godot.lock timeout ${TMO:-1500} xvfb-run -a -s "-screen 0 ${RES:-960x540}x24" $G --path . --audio-driver Dummy tests/shot.tscn -- /tmp/tour_$$.json "$D" 2>&1 | grep -E "ERROR|gd:|tris|load ms" | grep -v godot-cpu
