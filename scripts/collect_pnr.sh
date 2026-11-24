#!/bin/bash
# ESE 5700 Project 2 -- copy Innovus results into git so the other machine can read them.
# Usage (repo top, after a make pnr run):  bash scripts/collect_pnr.sh <tag>
#   e.g. bash scripts/collect_pnr.sh base_floorplan
# Copies out/reports/* -> part2/reports/<tag>/ and the newest Innovus log ->
# part2/logs/<tag>.innovus.txt (.txt because .gitignore skips *.log), then
# stages them for commit. Databases, GDS and DEF stay in out/ (not in git).
set -eu
TAG=${1:?usage: bash scripts/collect_pnr.sh <tag>}
mkdir -p part2/reports/$TAG part2/logs
for f in out/reports/*; do
  case $(basename "$f") in syn_*|lec*) ;; *) cp -r "$f" part2/reports/$TAG/ ;; esac
done
LOG=$(ls -t out/innovus.log* 2>/dev/null | grep -v logv | head -1 || true)
if [ -n "$LOG" ]; then
  cp "$LOG" part2/logs/$TAG.innovus.txt
  echo "log: $LOG -> part2/logs/$TAG.innovus.txt"
  grep -E "^\*\*ERROR|^ERROR" "$LOG" | head -20 || true
fi
git add part2/reports/$TAG part2/logs/$TAG.innovus.txt 2>/dev/null || git add part2/reports/$TAG
echo "Staged part2/reports/$TAG. Now: git commit -m \"pnr $TAG\" && git push github main"
