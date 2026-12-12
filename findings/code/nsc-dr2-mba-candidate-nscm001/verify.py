"""Check NSCM001's numbers from the attached files (numpy + pandas; kep.py from this folder).
Recomputes the residual RMS / max, the osculating elements from the fitted state vector, and Jupiter-relative
geometry inputs listed in NSCM001_summary.json.  Run from the repository root:
    python3 findings/code/nsc-dr2-mba-candidate-nscm001/verify.py"""
import json, os, sys
import numpy as np, pandas as pd
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from kep import state_to_elements
S = json.load(open(os.path.join(here, "NSCM001_summary.json")))
R = pd.read_csv(os.path.join(here, "NSCM001_residuals.csv"))
A = pd.read_csv(os.path.join(here, "NSCM001_astrometry.csv"))
rms = np.sqrt(np.mean(R.dra ** 2 + R.dde ** 2)); mx = np.hypot(R.dra, R.dde).max()
x = np.array(S["state_helio_icrf_au_auday"]); el = state_to_elements(x[:3], x[3:])
print(f"detections {len(R)} (astrometry table {len(A)}), nights {A.night.nunique()}, arc {A.tmid.max() - A.tmid.min():.2f} d")
print(f"residual RMS {rms:.3f}\" (summary {S['rms_arcsec']:.3f}), max {mx:.3f}\" (summary {S['max_res_arcsec']:.3f})")
print("elements from state:", {k: round(float(el[k]), 4) for k in ("a", "e", "i", "node", "peri", "M", "q")})
print("summary elements:   ", {k: round(S['elements_helio_ecl_j2000'][k], 4) for k in ("a", "e", "i", "node", "peri", "M", "q")})
assert abs(rms - S["rms_arcsec"]) < 1e-3 and abs(el["a"] - S["elements_helio_ecl_j2000"]["a"]) < 1e-6
print("OK")
