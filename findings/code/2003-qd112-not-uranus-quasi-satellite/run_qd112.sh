#!/bin/bash
# Reproduces the 2003 QD112 and 2007 RW10 controls, the IAS15 checks and the figure. Run from an empty directory.
# Clones are drawn for these two objects only, so individual clone counts can differ by a few from the census run.
set -e
D=$(cd "$(dirname "$0")" && pwd)
mkdir -p data/sbdb_cov ctrl out
[ -f data/de440s.bsp ] || curl -s -o data/de440s.bsp https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp
echo '{"2003 QD112": {"src": "sbdb", "zone": "U"}, "309239": {"src": "sbdb", "zone": "N"}}' > data/candidates.json
python3 "$D/fetch_cov.py"
python3 "$D/make_clones.py" 100
python3 "$D/control.py" "2003 QD112" U 20000
python3 "$D/ctrl_stats.py" "2003 QD112" U
python3 "$D/control.py" 309239 N 20000
python3 "$D/ctrl_stats.py" 309239 N
python3 "$D/encounters.py" ctrl/2003_QD112_states.npz "2003 QD112#0" 3000 ctrl/qd112_ias15_all.npz
python3 "$D/encounters.py" ctrl/2003_QD112_states.npz "2003 QD112#0" 3000 ctrl/qd112_ias15_noU.npz 7
python3 "$D/encounters.py" ctrl/2003_QD112_states.npz "2003 QD112#0" 3000 ctrl/qd112_ias15_noS.npz 6
python3 "$D/fig_qd112.py" out/figure.png
echo done
