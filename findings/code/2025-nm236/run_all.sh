#!/bin/bash
# Full reproduction (run from a working directory; C = this code directory). About 30 min on 4 cores.
set -e
C=$(cd "$(dirname "$0")" && pwd)
bash $C/fetch_inputs.sh
python3 $C/fit_obj.py "2025 NM236"                                    # N-body fit -> fits/2025_NM236.json
python3 $C/mk_clones.py fits/2025_NM236.json 100 runs/own_cl.npz      # 101 clones of our fit
python3 $C/mk_clones_mpc.py "2025 NM236" 100 runs/mpc_cl.npz          # 101 clones of the MPC orbit and covariance
for s in own mpc; do
  INTEG=trace python3 $C/screen.py runs/${s}_cl.npz runs/${s}_fwd.npz 50000 2 0.25 &
  INTEG=trace python3 $C/screen.py runs/${s}_cl.npz runs/${s}_bwd.npz -50000 2 0.25; wait
done
python3 $C/episode.py own 2; python3 $C/episode.py mpc 2              # co-orbital episode statistics
