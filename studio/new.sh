#!/usr/bin/env bash
# new.sh <name>: a new reel folder from the example, in the studio
set -e; cd "$(dirname "$0")"; N="reels/${1:?usage: new.sh <name>}"; [ -e "$N" ] && { echo "$N exists"; exit 1; }
mkdir -p reels; cp -r assets/template "$N"; echo "$N: edit reel.json (script), shots.py (film), sounds.json (effects), post.md (title and description)"
