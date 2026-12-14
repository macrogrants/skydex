import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""C3 (3 epochs x 4 pooled repeats) LS diagnostic for capped finalists.
Uses cols3 from counts_inj.json. Reports pow3/per3 vs full-cadence per0. Diagnostic only."""
import sys, json, warnings
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
W = "work/muse_1043deepvar"
d = np.load(f"{W}/matrices.npz", allow_pickle=True); z = d["z"].astype("f4"); t = d["t"]
cols3 = np.array(json.load(open(f"{W}/counts_inj.json"))["cols3"]); t3 = t[cols3]
fin = pd.read_csv(f"{W}/finalists_L1L4.csv"); cap = fin[fin.pixel_cap].copy()
def ls1(row, td):
    ok = np.isfinite(row); y = row[ok].astype(float); tt = td[ok]
    if len(y) < 6: return np.nan, np.nan, len(y)
    y = y - y.mean(); var = max((y*y).sum()/len(y), 1e-12)
    T = td.max()-td.min(); f = np.arange(0.02, 20.0, 1/(5*T))
    a = 2*np.pi*np.outer(tt-tt.mean(), f); C = np.cos(a); S = np.sin(a)
    P = 0.5*((y@C)**2/np.maximum((C*C).sum(0),1e-9) + (y@S)**2/np.maximum((S*S).sum(0),1e-9))/var
    j = int(np.argmax(P)); return 1/f[j], float(P[j]), len(y)
rows = []
for r in cap.itertuples():
    per3, pow3, nv = ls1(z[int(r.row), cols3], t3)
    rows.append(dict(sid=int(r.sid), rank=int(r.rank), per_full=float(r.per0), pow_full=float(r.pow0), per_3x4=per3, pow_3x4=pow3, n_3x4=int(nv)))
out = pd.DataFrame(rows); out.to_csv(f"{W}/c3_finalists.csv", index=False); print(out.to_string())
