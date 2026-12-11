#!/bin/sh
# Independent check of ELS25A. Needs numpy scipy astropy jplephem matplotlib requests, and rebound<5 for the dynamics.
# Run from this folder. Inputs: the finder's ADES files in findings/code/els25a, DECam InstCal detectors from the
# NOIRLab Astro Data Archive (public frames only), Legacy Surveys DR10 catalogues, JPL DE440s.
set -e
ADES=../../../../code/els25a
mkdir -p out raw
cp $ADES/ELS25A_W84_FULL.ades.psv $ADES/ELS25A_X05_Rubin.ades.psv raw/
cp results/decam_exposures.json results/sep2026_plan.json out/
python3 fit_all.py raw out                       # refit, hold-outs; writes state_*.npy, cov_*.npy
# fits used by the later steps: recent (2025-26 only) and opp2025 (Oct 2025-Jan 2026 only)
python3 - <<'PY'
import sys, numpy as np; sys.path.insert(0, '.'); import orb
rows = orb.parse_ades('raw/ELS25A_W84_FULL.ades.psv') + orb.parse_ades('raw/ELS25A_X05_Rubin.ades.psv'); O = orb.Obs(rows)
mon = np.array([int(r['obsTime'][5:7]) for r in rows]); yr = np.array([int(r['obsTime'][:4]) for r in rows]); opp = np.where(mon >= 7, yr, yr - 1)
s_all = np.load('out/state_all.npy'); t0 = 2460671.29034
for name, m in [('recent', opp >= 2025), ('opp2025', opp == 2025)]:
    s, cov, *_ = orb.fit(s_all, t0, O, use=m); np.save(f'out/state_{name}.npy', s); np.save(f'out/cov_{name}.npy', cov)
PY
python3 plan.py out                              # predictions in the 2013-2018 DES frames (frame list from CADC SSOIS)
python3 fetch_hdus.py out/old_plan.json raw/frames 6
python3 stack_search.py out raw/frames raw/lscat out/stack_search.json 200
python3 inject.py out raw/frames raw/lscat
python3 fetch_hdus.py out/sep2026_plan.json raw/frames_sep2026 4
python3 sep2026_measure.py out raw/frames_sep2026 raw/lscat
for d in 2000000 -2000000; do python3 dyn.py out out/dyn_$d.npz 64 $d 7; done
python3 dyn_analyse.py out/dyn_-2000000.npz out/dyn_2000000.npz out/dyn2myr
for d in 400000 -400000; do python3 dyn.py out out/dyn400k_$d.npz 64 $d 7 100; done
