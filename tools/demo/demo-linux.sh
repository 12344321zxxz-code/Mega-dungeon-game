#!/bin/bash
# Joins the parts at the first start, then starts the game.
cd "$(dirname "$0")" || exit 1
if [ ! -f game/VERSION ] || ! cmp -s VERSION game/VERSION; then
	echo "First start: the game is unpacked. This takes about a minute."
	sha256sum -c --quiet SUMS || { echo "The download is damaged. Please download it again."; exit 1; }
	rm -rf game; mkdir game; cat part_* | tar -xJ -C game --strip-components=1 || { echo "Could not unpack. Is xz installed? (sudo apt install xz-utils)"; rm -rf game; exit 1; }
	cp VERSION game/VERSION
fi
exec ./game/Stonehell.x86_64 "$@"
