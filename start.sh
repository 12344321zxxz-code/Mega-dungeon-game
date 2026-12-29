#!/bin/bash
# Joins the parts at the first start, then starts the game.
cd "$(dirname "$0")" || exit 1
if [ ! -f game/VERSION ] || ! cmp -s VERSION game/VERSION; then
	echo "First start: the game is unpacked. This takes about a minute."
	shasum -a 256 -c SUMS >/dev/null || { echo "The download is damaged. Please download it again."; exit 1; }
	rm -rf game; mkdir game; cat part_* > game/all.zip; unzip -q game/all.zip -d game && rm game/all.zip || { echo "Could not unpack."; rm -rf game; exit 1; }
	cp VERSION game/VERSION
fi
open game/*.app
