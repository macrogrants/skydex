"""Check the 2026-12-12 precovery numbers for NSCM001 (numpy + pandas; kep.py from this folder).
Recomputes the 38-detection refit RMS / max (overall and for the 6 precovery detections) and the
osculating elements from the fitted state vector.  Run from the repository root:
    python3 findings/code/nsc-dr2-mba-candidate-nscm001/verify_precovery.py"""
import json, os, sys
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from kep import state_to_elements
S = json.load(open(os.path.join(here, "NSCM001_refit38_summary.json")))
R = pd.read_csv(os.path.join(here, "NSCM001_refit38_residuals.csv"))
N = pd.read_csv(os.path.join(here, "NSCM001_precovery_astrometry.csv"))
r = np.hypot(R.dra_nb, R.dde_nb); new = R.measid.isin(N.measid)
rms = np.sqrt(np.mean(r ** 2)); rms_new = np.sqrt(np.mean(r[new] ** 2))
print(f"detections {len(R)} ({new.sum()} precovery), nights {R.night.nunique()}, arc {R.tmid.max() - R.tmid.min():.2f} d")
print(f"refit RMS {rms:.3f}\" (summary {S['rms_nb']:.3f}), max {r.max():.3f}\"; precovery RMS {rms_new:.3f}\", max {r[new].max():.3f}\"")
x = np.array(S["state_nb"]); el = state_to_elements(x[:3], x[3:])
print("elements from state:", {k: round(float(el[k]), 4) for k in ("a", "e", "i", "node", "peri", "M", "q")})
print("summary elements:   ", {k: round(S['elements'][k], 4) for k in ("a", "e", "i", "node", "peri", "M", "q")})
assert len(R) == 38 and new.sum() == 6 and R.night.nunique() == 7
assert abs(rms - S["rms_nb"]) < 1e-3 and abs(el["a"] - S["elements"]["a"]) < 1e-4
print("OK")
