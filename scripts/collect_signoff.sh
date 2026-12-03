#!/bin/bash
# ESE 5700 Project 2, Part 3 -- copy sign-off reports and logs into git.
# Usage (repo top):  bash scripts/collect_signoff.sh <tag>
#   e.g. bash scripts/collect_signoff.sh p3_base
# Copies out/reports/* (sign-off reports; not the Genus syn_* ones) to
# part3/<tag>/reports/, every tool log in out/ to part3/<tag>/logs/<name>.txt
# (.txt because .gitignore skips *.log), and stages them. Databases, SPEF,
# GDS, SDF and VCDs stay in out/ (large, regenerable, not in git).
set -u
TAG=${1:?usage: bash scripts/collect_signoff.sh <tag>}
D=part3/$TAG
mkdir -p $D/reports $D/logs
for f in out/reports/*; do
  case $(basename "$f") in syn_*|lec*) ;; *) cp -r "$f" $D/reports/ ;; esac
done
for f in out/*.log out/*.log[0-9]* out/drc/drc.log out/lvs/lvs.log; do
  [ -f "$f" ] || continue
  case $f in *.logv*) continue ;; esac
  n=$(echo "${f#out/}" | tr / _)
  cp "$f" "$D/logs/$n.txt"
done
[ -f out/claims.json ] && cp out/claims.json $D/
git add -f $D
echo "staged $D:"; ls $D/reports | head -40
echo "errors in logs:"; grep -lE "^\*\*ERROR|^ERROR" $D/logs/* 2>/dev/null || echo "  none"
echo "now: git commit -m \"p3 $TAG\" && git push github main"
