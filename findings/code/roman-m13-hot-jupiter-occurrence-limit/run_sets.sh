#!/bin/bash
# run_sets.sh <ds> <nproc> <inj rounds> <rows all|targets> <set> [<set> ...]   (set = wfiNN:date)
# Runs code/exoplanet/05_search.py for each set, nproc at a time, niced, single-threaded numerics.
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ds=$1; np=$2; inj=$3; rowsel=$4; shift 4
mkdir -p work/exoplanet/search/$ds/logs
printf "%s\n" "$@" | xargs -P $np -I{} bash -c 's={}; det=${s%%:*}; date=${s##*:}; nice -n 19 ionice -c3 .venv/bin/python -u code/exoplanet/05_search.py '$ds' $det $date --inj '$inj' --rows '$rowsel' > work/exoplanet/search/'$ds'/logs/${det}_d${date}.log 2>&1'
