#!/bin/bash
# Gets small fixes for the installed demo. Big changes need the full download again.
cd "$(dirname "$0")" || exit 1; U=https://raw.githubusercontent.com/12344321zxxz-code/Mega-dungeon-game/demo-linux
N=$(curl -fsSL $U/VERSION) || { echo "No connection to GitHub."; exit 1; }
[ "$N" = "$(cat VERSION)" ] || { echo "There is a new big version. Please download the demo again."; exit 1; }
if curl -fsSL -o game/patch.new $U/patch.pck; then mv game/patch.new game/patch.pck; echo "Updated. Start with ./start.sh"; else rm -f game/patch.new; echo "You already have the newest version."; fi
