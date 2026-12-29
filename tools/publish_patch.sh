#!/bin/bash
# tools/publish_patch.sh : small fix for a demo that is already out. Needs builds/base/Stonehell.pck of exactly that demo (do not export over it before).
# Players get it with ./update.sh. For large changes use tools/publish_demo.sh.
set -e; cd "$(dirname "$0")/.."; G=$(ls /home/claude/tools/godot/Godot_* | head -1); ROOT=$PWD
(cd game; flock /tmp/godot.lock $G --headless --path . --export-patch Linux ../builds/patch.pck --patches ../builds/base/Stonehell.pck 2>&1 | grep -i error || true); ls -la builds/patch.pck
for b in demo-linux demo-mac; do D=$(mktemp -d); git clone -q --depth 1 -b $b "$(git remote get-url origin)" "$D/r"; cp builds/patch.pck "$D/r/"; (cd "$D/r"; git add patch.pck; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Small fix"; git push -q origin $b 2>&1 | grep -iE "error|reject" || true); rm -rf "$D"; done
