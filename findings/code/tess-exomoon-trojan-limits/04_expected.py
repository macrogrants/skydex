"""Channel A, step 1: expected moon signals for the selected planets and the count of planets dropped per rule.
usage: python -I code/exomoon/04_expected.py   -> work/exomoon/cat/targets_A_expected.csv, cat/selection_counts.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "code/exomoon")
import xlib as X
d = pd.read_csv(X.W + "/cat/predicted.csv"); A = pd.read_csv(X.W + "/cat/targets_A.csv")
c = {}
c["with_2min_data"] = len(d); s = d[d.P >= 10]; c["P_ge_10d"] = len(s)
s = s[np.isfinite(s.rM5_pred)]; c["and_mass_available"] = len(s)
s = s[(s.amax_Rp > s.aroche_Rp) & (s.amax_Rp >= 5)]; c["and_stable_zone_beyond_Roche_and_5Rp"] = len(s)
s = s[s.ntr_exp >= 4]; c["and_at_least_4_expected_transits"] = len(s)
s = s[s.rM5_pred <= 0.5 * s.Rp_e]; c["and_predicted_5sigma_moon_le_half_Rp"] = len(s)
B = pd.read_csv(X.W + "/cat/targets_B.csv"); c["channel_B_selected"] = len(B); c["channel_B_hosts"] = int(B.tic.nunique())
json.dump(c, open(X.W + "/cat/selection_counts.json", "w"), indent=1); print(c)
rows = []
for _, r in A.iterrows():
    Rs = r.Rs * X.RSUN; Rp = r.Rp_e * X.RE
    o = dict(pl_name=r.pl_name, tic=r.tic, tmag=r.tmag, P_d=r.P, T14_h=r.T14_h, Rp_Re=r.Rp_e, Mp_Me=r.Mp_e, e=r.e, n_sectors=r.nsec,
             RH_Rp=round(r.RH_Rp, 2), RH_km=round(r.RH_Rp * Rp / 1e3), a_roche_Rp=round(r.aroche_Rp, 2), a_max_Rp=round(r.amax_Rp, 2),
             moon_window_h=round(r.xmax_h + r.T14_h / 2, 2), predicted_5sigma_moon_Re=round(r.rM5_pred, 2))
    for R in (0.5, 1.0, 2.0, 4.0): o["depth_ppm_R%.1f" % R] = round((R * X.RE / Rs) ** 2 * 1e6, 1)
    for M in (0.1, 1.0, 10.0): o["ttv_amp_min_M%.1f_at_amax" % M] = round(r.ttv_1Me_s * M / 60.0, 2)
    rows.append(o)
pd.DataFrame(rows).to_csv(X.W + "/cat/targets_A_expected.csv", index=False)
