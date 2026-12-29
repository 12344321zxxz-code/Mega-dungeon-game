#!/bin/bash
# tools/publish_demo.sh : puts builds/Stonehell-Linux.tar.xz and builds/Stonehell-Mac.zip on the branches demo-linux and demo-mac.
# GitHub takes files up to 100 MB in a branch, so the program is cut in parts; start.sh joins them at the first start.
# Each branch has one commit only (the old demo is replaced), so the repo does not grow with every demo.
set -e; cd "$(dirname "$0")/.."; ROOT=$PWD; URL=$(git remote get-url origin); V=$(date +%Y-%m-%d_%H%M)
one() { # name archive
	D=$(mktemp -d); cd "$D"; git init -q -b "$1"; split -b 95M -d "$ROOT/builds/$2" part_; echo "$V" > VERSION; cp "$ROOT/builds/CREDITS.md" .; cp "$ROOT/tools/demo/$1.sh" start.sh; sed "s/BRANCH/$1/" "$ROOT/tools/demo/update.sh" > update.sh; chmod +x start.sh update.sh; cp "$ROOT/tools/demo/README.md" .
	sha256sum part_* > SUMS; git add -A; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Stonehell demo $V"
	git -c http.postBuffer=524288000 push -q -f "$URL" "$1:$1" 2>&1 | grep -iE "error|fatal|reject" || true; cd "$ROOT"; rm -rf "$D"; }
one demo-linux Stonehell-Linux.tar.xz; one demo-mac Stonehell-Mac.zip; git ls-remote origin; mkdir -p builds/base; cp builds/linux/Stonehell.pck builds/base/
