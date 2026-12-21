#!/usr/bin/env python3
"""Reproduce independent two-AI weighted eclipse-timing fit for TIC 88459227 (NSVS 2352349)."""
import json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
rows = []
with open(HERE / "timings_88459227.csv") as f:
    for line in f:
        if line.startswith("#") or not line.strip():
            continue
        v = [float(x) for x in line.strip().split(",")]
        rows.append(v)

arr = np.array(rows)
btjd, sec, oc, err, orb = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]
w = 1.0 / np.maximum(err, 3.0) ** 2
dt = (btjd - btjd.mean()) / 365.25
is_p = (sec == 0).astype(float)
is_s = (sec == 1).astype(float)

X = np.column_stack([is_p, is_p * dt, is_s, is_s * dt, orb])
W = np.diag(w)
beta = np.linalg.lstsq(X.T @ W @ X, X.T @ W @ oc, rcond=None)[0]
cov = np.linalg.inv(X.T @ W @ X)
X0 = X[:, :4]
beta0 = np.linalg.lstsq(X0.T @ W @ X0, X0.T @ W @ oc, rcond=None)[0]

chi2_full = float(np.sum(w * (oc - X @ beta) ** 2))
chi2_lin = float(np.sum(w * (oc - X0 @ beta0) ** 2))
out = {
    "tic": "88459227",
    "common_name": "NSVS 2352349",
    "gaia_dr4": "1003078204548479872",
    "n_eclipses": int(len(arr)),
    "K_joint_s": round(float(beta[4]), 2),
    "K_err_s": round(float(math.sqrt(cov[4, 4])), 2),
    "chi2_full": round(chi2_full, 2),
    "dof": int(len(arr) - 5),
    "delta_chi2": round(chi2_lin - chi2_full, 2),
}
print(json.dumps(out, indent=2))
