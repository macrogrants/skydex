#!/bin/bash
# Channel B (anomalous dimming / occulting-structure search) of the "Dyson" task: regenerates every number.
#   bash code/dyson/run_all_B.sh [first_step]
# Rules fixed beforehand: work/dyson/chanB/cuts_B_2026-12-11.md.  At most 2 busy processes.
# Inputs (read-only, made by code/lmc/run_all.sh steps 1-2 and code/m13/01_build_lc.py):
#   work/lmc/lc/  work/lmc/results/ogle_match.csv  work/m13/lc/
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
N="nice -n 19 ionice -c3"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
B=work/dyson/chanB
FROM=${1:-1}
step() { [ "$FROM" -le "$1" ]; }
mkdir -p $B/results $B/vet $B/xmatch
# 1. LMC (program 1018): box trigger, trapezoid fits, shape statistics; real / inverted / scrambled; injections
if step 1; then $N $PY code/dyson/b03_run_all.py --par 2 > $B/b03_run_all.log 2>&1; fi
# 2. cut flow D0-D9, anomaly tests A1-A3, OGLE shape control, injection efficiency
if step 2; then $N $PY -W ignore code/dyson/b04_select.py > $B/results/b04_select.log 2>&1; fi
# 3. time-reversal shape control and figures of every flagged dip
if step 3; then $N $PY -W ignore code/dyson/b05_reverse_figs.py lmc --nproc 2 > $B/results/b05_reverse_figs.log 2>&1; fi
# 4. pixel-level verification of the flagged real dips (range-request cutouts of the cal images; nothing stored but 25x25 pix stamps)
if step 4; then
  $PY - <<'P'
import pandas as pd
d = pd.read_csv("work/dyson/chanB/results/clean_dips_real.csv")
d[d.pass_main & (d.A1b | d.A2)].to_csv("work/dyson/chanB/results/vet_list_anom.csv", index=False)
d[d.pass_main & ~(d.A1b | d.A2) & d.cls.eq("ecl") & (d.depth_frac > 0.1)].head(3).to_csv("work/dyson/chanB/results/vet_list_control.csv", index=False)
P
  $N $PY -W ignore code/dyson/b06_vet.py --list $B/results/vet_list_control.csv --label control > $B/vet/vet_control.log 2>&1
  $N $PY -W ignore code/dyson/b06_vet.py --list $B/results/vet_list_anom.csv --label anom > $B/vet/vet_anom.log 2>&1
fi
# 5. catalogue checks of the flagged real dips: Skydex index, OGLE (local tables), SIMBAD, Gaia DR3, VSX and other
#    VizieR tables (script of the LMC search, run unmodified with our own output prefix), Spitzer SAGE (IRSA)
if step 5; then
  $PY code/skydex/build_index.py > $B/xmatch/skydex_build.log 2>&1 || true
  $PY - <<'P'
import pandas as pd
d = pd.read_csv("work/dyson/chanB/results/vet_list_anom.csv")
d["name"] = d.det + "_d" + d.date.astype(str) + "_" + d.sid.astype(str)
d[["name", "ra", "dec"]].to_csv("work/dyson/chanB/xmatch/anom_positions.csv", index=False)
P
  $PY code/skydex/match.py --csv $B/xmatch/anom_positions.csv --ra-col ra --dec-col dec --id-col name --radius 5 --out $B/xmatch/skydex_matches.csv > $B/xmatch/skydex_matches.txt 2>&1 || true
  $PY code/lmc/08_crossmatch.py --list $B/xmatch/anom_positions.csv --out $B/xmatch/anom > $B/xmatch/08_crossmatch.log 2>&1
  $PY code/dyson/b07_sage.py $B/xmatch/anom_positions.csv $B/xmatch/anom 2 > $B/xmatch/b07_sage.log 2>&1
  # TNS through the Fink broker's public copy (direct scripted TNS queries are refused); control first
  $PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10 > $B/xmatch/tns_mirror_control.txt 2>&1 || true
  $PY code/skydex/tns_mirror.py csv $B/xmatch/anom_positions.csv ra dec name 5 > $B/xmatch/anom_tns_mirror.txt 2>&1 || true
fi
# 6. M13 (program 1055): same search with the M13 detrending; same selection
if step 6; then
  $N $PY code/dyson/b03_run_all.py --par 2 --field m13 --ninjB 300 --ninjA 300 > $B/b03_run_all_m13.log 2>&1
  mkdir -p $B/results_m13; $N $PY -W ignore code/dyson/b04_select.py m13 > $B/results_m13/b04_select.log 2>&1
  $N $PY -W ignore code/dyson/b05_reverse_figs.py m13 --nproc 2 > $B/results_m13/b05_reverse_figs.log 2>&1
fi
# 7. colours, known variables, periodicity of the flagged dips; final tables with classification step V7, star-hours
if step 7; then
  $N $PY -W ignore code/dyson/b08_enrich.py > $B/results/b08_enrich.log 2>&1
  $N $PY -W ignore code/dyson/b09_final.py lmc > $B/results/b09_final.log 2>&1
  $N $PY -W ignore code/dyson/b09_final.py m13 > $B/results_m13/b09_final.log 2>&1
fi
# 8. supplementary (date A of the LMC, excluded by D9): pixel cutouts and fixed-detector-pixel test of the flagged dips
if step 8; then
  $PY - <<'P'
import pandas as pd
c = pd.read_csv("work/dyson/chanB/results/clean_dips_real.csv")
c[(c.date == 0) & c.pass_noD9 & (c.A1b | c.A2)].to_csv("work/dyson/chanB/results/vet_list_dateA.csv", index=False)
c[(c.date == 0) & c.pass_noD9 & (c.cls == "ecl") & (c.depth_frac > 0.08)].sort_values("dchi2", ascending=False).head(3).to_csv("work/dyson/chanB/results/vet_list_dateA_control.csv", index=False)
P
  for L in dateA_control dateA; do
    $N $PY -W ignore code/dyson/b06_vet.py --list $B/results/vet_list_$L.csv --label $L --threads 6 --nin 60 --nout 60 > $B/vet/vet_$L.log 2>&1
    $N $PY -W ignore code/dyson/b06b_fixedpix.py $B/results/vet_list_$L.csv $L > $B/vet/fixedpix_$L.log 2>&1
  done
fi
echo "run_all_B finished $(date -u +%Y-%m-%dT%H:%M:%SZ)"
