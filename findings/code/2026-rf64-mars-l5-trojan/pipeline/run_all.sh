#!/bin/bash
# Full pipeline for the 2026 RF64 Mars L5 Trojan finding. Run from this directory; inputs in ../data.
# Needs: python3 with rebound>=5, numpy, scipy, matplotlib, astropy, requests, pillow. About 1.5 h on 4 cores.
set -e
# inputs already in ../data (fetched 2026-12-15); to refetch:
#   curl -G https://ssd-api.jpl.nasa.gov/sbdb_query.api --data-urlencode 'fields=pdes,full_name,a,e,i,om,w,ma,epoch,H,data_arc,n_obs_used,condition_code,first_obs,last_obs,class' \
#        --data-urlencode 'sb-cdata={"AND":["a|RG|1.47|1.58"]}' --data-urlencode 'full-prec=true' -o ../data/sbdb_a147_158.json
#   python3 sbdb_to_csv.py ../data/sbdb_a147_158.json ../data/sbdb_a147_158.csv
#   python3 fetch_planets.py 2461200.5 ../data/planets_2461200.5.json
python3 prep_epoch.py ../data/sbdb_a147_158.csv ../data/states_2461200.5.npz        # all 3,188 orbits to JD 2461200.5
python3 screen.py ../data/states_2461200.5.npz ../data/screen20k 20000               # +-20 kyr, all planets
python3 screen.py ../data/states_2461200.5.npz ../data/screen20k_nomars 20000 0.0    # control: Mars massless
python3 classify.py ../data/screen20k && python3 select_followup.py                   # first pass -> 46 objects
python3 classify2.py ../data/screen20k && python3 classify2.py ../data/screen20k_nomars
# python3 fetch_cov.py ../data/followup_list.json ../data/sbdb_cov_followup.json     # JPL covariances (included)
python3 clones.py ../data/sbdb_cov_followup.json 100 ../data/clones_followup.npz
python3 screen.py ../data/clones_followup.npz ../data/cl20k 20000
python3 screen.py ../data/clones_followup.npz ../data/cl20k_nomars 20000 0.0
for p in cl20k cl20k_nomars; do python3 classify2.py ../data/$p && python3 clone_stats.py ../data/$p; done
python3 make_long_set.py
python3 screen.py ../data/clones_long.npz ../data/long200k 200000 1.0 20             # +-200 kyr, 20-yr output
python3 classify2.py ../data/long200k && python3 clone_stats.py ../data/long200k
for n in "2026 RF64" "2026 RF64 MPC" "2026 RF64 JPLx3" "2016 NZ55"; do python3 states.py ../data/long200k "$n"; done
python3 ias15_check.py                                                               # second integrator
python3 horizons_check.py "DES=2026 RF64;" 1600-01-10 2499-12-01 "1826 d" ../data/horizons_rf64.json
python3 fink_rf64.py "2026 RF64" 2026-07-10 2026-12-15 ../data/fink_rf64.json        # Rubin alerts along the path
python3 fink_coverage.py 2026-07-10 2026-12-15 ../data/fink_rf64_coverage.json
python3 fig.py ../data/figure.png
python3 results.py
