"""Apply the catalogue-only selection rules (see work/exomoon/PREREG_2026-12-11.md) and write target lists.
Outputs: work/exomoon/cat/targets_A.csv (moons), targets_B.csv (Trojans), hosts.txt (TIC ids to download)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import numpy as np, pandas as pd
W = "work/exomoon"
d = pd.read_csv(W + "/cat/predicted.csv")
B = d[(d.rT5_pred <= 1.0) & (d.e < 0.1) & (d.T14_h >= 0.5) & (d.tmag < 13) & (d.ntr_exp >= 10)].copy()
A = d[(d.P >= 10) & np.isfinite(d.rM5_pred) & (d.amax_Rp > d.aroche_Rp) & (d.amax_Rp >= 5) & (d.ntr_exp >= 4)
      & (d.rM5_pred <= 0.5 * d.Rp_e)].copy()
A.sort_values("rM5_pred").to_csv(W + "/cat/targets_A.csv", index=False)
B.sort_values("rT5_pred").to_csv(W + "/cat/targets_B.csv", index=False)
hosts = sorted(set(A.tic) | set(B.tic))
open(W + "/cat/hosts.txt", "w").write("\n".join(str(h) for h in hosts) + "\n")
print("A: %d planets / %d hosts ; B: %d planets / %d hosts ; union hosts %d ; files %d" % (
    len(A), A.tic.nunique(), len(B), B.tic.nunique(), len(hosts), d[d.tic.isin(hosts)].drop_duplicates("tic").nsec.sum()))
