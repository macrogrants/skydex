#!/bin/bash
# 2026-12-16 update: 2021 DECam precoveries, refit, ADES file, 2026 Rubin alert path, MPC ITF search, 100 Myr fate runs.
# Run from the same working directory as run_all.sh (needs ./mpc, ./data, ./fits from fetch_inputs.sh and fit_obj.py).
# About 2 GB of DECam CCD images are downloaded to ./ls/ccd; the fate runs take about 15 min on 4 cores.
set -e
C=$(cd "$(dirname "$0")" && pwd)
export RTP_DATA=./data
mkdir -p ls fink itf runs
python3 $C/fit_obj.py "2025 NM236" && cp fits/2025_NM236.json fits/fit_mpc_only.json          # MPC-only fit (35 positions)
python3 $C/ephem_back.py fits/fit_mpc_only.json ls/ephemeris_2005_2022.csv 2005 2022-05-01 5 100
python3 $C/ls_exposures.py fits/fit_mpc_only.json 2012-09-01 2022-05-08 ls/exposures.json   # DR10 DECam CCDs covering the path
python3 $C/fetch_ccds.py ls/exposures.json ls/ccd
python3 $C/measure_decam.py fits/fit_mpc_only.json ls/exposures.json ls/ccd ls/gaia ls/measure.json
python3 $C/static_check.py ls/measure.json ls/ccd ls/static_check.json
python3 $C/select_decam.py ls/measure.json ls/static_check.json ls/decam_rows.json ls/decam_2021.csv
python3 $C/fit_obj.py "2025 NM236" ls/decam_rows.json && cp fits/2025_NM236.json fits/fit_with_decam.json
python3 $C/make_ades.py ls/decam_2021.csv ls/2025-nm236-decam-2021.psv
# validate against submit.xsd from https://github.com/IAU-ADES/ADES-Master (xsd/submit.xsd)
[ -f submit.xsd ] && python3 $C/psv_to_xml_validate.py ls/2025-nm236-decam-2021.psv submit.xsd ls/2025-nm236-decam-2021.xml || true
python3 $C/redmag.py fits/fit_mpc_only.json mpc/2025_NM236_obs.json ls/mpc_reduced_mags.json
python3 $C/fink_path.py fits/fit_mpc_only.json 2026-02-24 2026-12-16 fink/path2026.json
curl -s -o itf/itf.txt.gz https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz
python3 $C/itf_search.py fits/fit_with_decam.json itf/itf.txt.gz itf/itf_search.json
# co-orbital episode with the new fit
python3 $C/mk_clones.py fits/fit_with_decam.json 100 runs/dec_cl.npz
INTEG=trace python3 $C/screen.py runs/dec_cl.npz runs/dec_fwd.npz 50000 2 0.25 &
INTEG=trace python3 $C/screen.py runs/dec_cl.npz runs/dec_bwd.npz -50000 2 0.25; wait
python3 $C/episode.py dec 2
# long-term fate: nominal + 199 clones of the MPC-only fit, 100 Myr forward and backward (TRACE), and an IAS15 check
python3 $C/mk_clones.py fits/fit_mpc_only.json 199 runs/fate_cl.npz 2026
for s in "0 100 1e8 f0" "100 200 1e8 f1" "0 100 -1e8 b0" "100 200 -1e8 b1"; do set -- $s
  python3 $C/fate.py runs/fate_cl.npz $1 $2 $3 1000 0.25 runs/fate_$4.npz & done; wait
python3 $C/fate_stats.py runs/fate_f0.npz,runs/fate_f1.npz runs/fate_b0.npz,runs/fate_b1.npz runs/fate_stats.json
INTEG=ias15 python3 $C/fate.py runs/fate_cl.npz 0 20 1e6 1000 0.25 runs/ias_f.npz &
INTEG=ias15 python3 $C/fate.py runs/fate_cl.npz 20 40 1e6 1000 0.25 runs/ias_g.npz; wait
python3 $C/fig_nm236_update.py ls/measure.json ls/decam_2021.csv ls/ccd runs/fate_f0.npz,runs/fate_f1.npz runs/fate_b0.npz,runs/fate_b1.npz decam2021_fate.png
