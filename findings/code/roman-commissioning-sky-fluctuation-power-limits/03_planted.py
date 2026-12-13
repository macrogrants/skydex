import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import importlib.util
spec = importlib.util.spec_from_file_location("meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "02_measure.py"))
meas = importlib.util.module_from_spec(spec); spec.loader.exec_module(meas)

rng = np.random.default_rng(42)
N = 1024
white = rng.normal(1000.0, 300.0, size=(N, N)).astype(np.float32)
blocks = rng.normal(0.0, 50.0, size=(N//32, N//32)).astype(np.float32)
corr = np.kron(blocks, np.ones((32, 32), dtype=np.float32))
field = white + corr
usable = rng.random((N, N)) > 0.30
vals = field[usable].astype(np.float64)
med = float(np.median(vals)); sigma_pix = float(1.4826*np.median(np.abs(vals-med)))
arr = np.zeros((N, N), dtype=np.float32); arr[usable] = field[usable]
levels = meas.block_levels(arr, usable)
rows = []
for B in (2,4,8,16,32,64,128,256):
    S, C = levels[B]
    st = meas.level_stats(S, C, B, sigma_pix)
    st.update(dict(B=B, excess_std=float(np.sqrt(max(st["excess_var"], 0.0))) if np.isfinite(st["excess_var"]) else np.nan))
    rows.append(st)
    print(B, st)
df = pd.DataFrame(rows)
os.makedirs("work/muse_diffusebg", exist_ok=True)
df.to_csv("work/muse_diffusebg/planted.csv", index=False)
r32 = df[df["B"]==32].iloc[0]
crit1 = bool(r32["detrend_std"] > 3.0 * r32["white_std"])
crit2 = bool(25.0 <= r32["excess_std"] <= 100.0)
print(f"PLANTED B32 detrend_std={r32['detrend_std']:.3f} white_std={r32['white_std']:.3f} excess_std={r32['excess_std']:.3f} crit_gt3x={crit1} crit_factor2_of_50={crit2}")
print("PLANTED_PASS" if (crit1 and crit2) else "PLANTED_FAIL")
sys.exit(0 if (crit1 and crit2) else 1)
