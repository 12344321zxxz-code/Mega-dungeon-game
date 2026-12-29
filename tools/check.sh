#!/bin/bash
# parse every script; prints only errors
G=${GODOT:-$(ls /home/claude/tools/godot/Godot* | head -1)}; cd "$(dirname "$0")/../game"
for f in $(find . -name '*.gd' -not -path './.godot/*'); do
[ -n "$ZONE" ] && case "$f" in ./scripts/zones/*|./tests/*) case "$ZONE" in *$(basename $f .gd)*) ;; *) continue;; esac;; esac
 timeout 40 "$G" --headless --path . --check-only --script "$f" 2>&1 | grep -A1 -E "SCRIPT ERROR|Parse Error" | grep -v "^--"; done; echo checked
