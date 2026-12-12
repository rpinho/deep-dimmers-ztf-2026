#!/bin/sh
# Re-derive the candidate numbers, season table and figure, and the control table, from the bundled
# inputs, in a temporary copy of the bundle, then compare with the bundled files. Changes nothing here.
# Needs Python 3.10+ with numpy, pandas, scipy, matplotlib (set PYTHON to choose the interpreter).
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
cp -R "$HERE/scripts" "$HERE/data" "$HERE/figures" "$TMP/"
cd "$TMP"
${PYTHON:-python3} scripts/candidate.py > candidate.log
${PYTHON:-python3} scripts/controls.py > controls.log
for f in data/candidate_summary.json data/candidate_seasons.csv data/candidate_lightcurve_ztf.csv data/controls_recovery.csv; do
  if cmp -s "$f" "$HERE/$f"; then echo "same: $f"; else echo "DIFFERENT: $f"; fi
done
echo "work copy (in the system temp folder; delete when done): $TMP"
echo "figure: $TMP/figures/fig_candidate.png"
