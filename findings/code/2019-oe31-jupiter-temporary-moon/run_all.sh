#!/bin/bash
# Full pipeline. usage: bash run_all.sh [WORKDIR]   (about 25 minutes on 4 cores; needs network
# access to ssd-api.jpl.nasa.gov and ssd.jpl.nasa.gov)
set -e
C=$(cd "$(dirname "$0")" && pwd); W=${1:-work}; mkdir -p "$W/data" "$W/run" "$W/out"
J(){ python3 -c "print(2451545+($1-2000)*365.25)"; }
# 1. every catalogued comet and asteroid with Jupiter MOID < 1 au and 2.7 < T_J < 3.3
Q='{"AND":["moid_jup|LT|1.0","t_jup|RG|2.7|3.3"]}'
for k in a c; do
  curl -s -G https://ssd-api.jpl.nasa.gov/sbdb_query.api \
    --data-urlencode "fields=full_name,pdes,epoch,e,q,tp,om,w,i,a,moid_jup,t_jup,condition_code,n_obs_used,data_arc,H,A1,A2,A3" \
    --data-urlencode "sb-kind=$k" --data-urlencode "sb-cdata=$Q" --data-urlencode "full-prec=1" > "$W/data/sbdb_$k.json"
done
# 2. coarse WHFast screen, 1700-2350, logging approaches within 1.5 Hill radii
python3 "$C/screen.py" stage "$W/data" "$W/run"
python3 "$C/screen.py" run "$W/run" fwd $(J 2350) & python3 "$C/screen.py" run "$W/run" bwd $(J 1700); wait
python3 "$C/candidates.py" "$W/run"; python3 "$C/multi.py" "$W/run"
# 3. JPL Horizons trajectories (non-gravitational forces, perturbers) for the hits, 1900-2150
python3 "$C/make_hzlist.py" "$W/run"
python3 "$C/hz_classify.py" "$W/run" "$W/run/hzlist.json" "$W/run/hzscan2.json"
# 4. covariance clones of 2019 OE31 (and 2002 GV28), controls, non-grav test, figure
for s in "2019%20OE31:oe31" "2002%20GV28:gv28"; do
  curl -s "https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=${s%%:*}&cov=mat&full-prec=1" > "$W/data/${s##*:}_sbdb.json"; done
python3 "$C/clones.py" "$W/data/oe31_sbdb.json" "$W/run/oe31_fwd.npz" 1000 $(J 2125) $(J 2085) $(J 2125) &
python3 "$C/clones.py" "$W/data/oe31_sbdb.json" "$W/run/oe31_bwd.npz" 500 $(J 1935) $(J 1935) $(J 2019.9) &
python3 "$C/clones.py" "$W/data/oe31_sbdb.json" "$W/run/oe31_ctl2.npz" 500 $(J 2125) $(J 2093.5) $(J 2125) jupiter0at:$(J 2093.5) &
python3 "$C/clones.py" "$W/data/gv28_sbdb.json" "$W/run/gv28_fwd.npz" 500 $(J 2125) $(J 2085) $(J 2125) &
wait
for a in "oe31_fwd 2085 2125" "oe31_bwd 2005 2020" "oe31_bwd 1935 1960" "oe31_ctl2 2093.5 2125" "gv28_fwd 2085 2125"; do
  set -- $a; echo "== $1 window $2-$3"; python3 "$C/clone_stats.py" "$W/run/$1.npz" $2 $3; done | tee "$W/out/clone_stats.txt"
python3 "$C/ngtest.py" "$W/data/oe31_sbdb.json" | tee "$W/out/ngtest.out"
python3 - "$W" <<'PY'
import sys, numpy as np
W = sys.argv[1]
for nm in ['oe31_fwd', 'gv28_fwd', 'oe31_ctl2']:
    f = np.load(f'{W}/run/{nm}.npz'); t = f['t']; R = f['r']; E = f['E']; yr = 2000 + (t - 2451545) / 365.25
    p = np.percentile(R[:, 1:], [5, 50, 95], axis=1); fb = (E[:, 1:] < 0).mean(1); k = slice(None, None, 5)
    np.savetxt(f'{W}/out/{nm}_r_percentiles.csv', np.c_[yr[k], R[k, 0], p[0][k], p[1][k], p[2][k], fb[k]], delimiter=',',
               fmt='%.5f', header='year,r_nominal_au,r_p05_au,r_p50_au,r_p95_au,fraction_clones_bound', comments='')
PY
python3 "$C/fig.py" "$W/data/oe31_sbdb.json" "$W/data/gv28_sbdb.json" "$W/out" "$W/out/figure.png"
