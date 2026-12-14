import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Planted test (frozen, identical to muse_psfhalo): synthetic stamp, known
# wing + ring, independent expected bin means through the identical profile fn.
import sys
sys.path.insert(0, "code/muse_m13halo")
import numpy as np, pandas as pd
from profilelib import profile_stamp, EDGES_PIX, HALF, NB
OUT = "work/muse_m13halo"
def main():
    yy, xx = np.mgrid[-HALF:HALF+1, -HALF:HALF+1]
    r = np.hypot(xx, yy).astype(float)
    bg = 250.0
    wing = 8000.0 / (1.0 + (r / 25.0) ** 2) + 300.0 / (1.0 + (r / 200.0) ** 2)
    core = 1.0e6 * np.exp(-(r ** 2) / (2 * 3.0 ** 2))
    ring = np.where((r >= 109) & (r < 245), 37.0, 0.0)
    inj = wing + core + ring
    vals = (bg + inj).astype(np.float32)
    valid = np.ones(vals.shape, bool)
    valid[0:500, 0:300] = False
    got = profile_stamp(vals - bg, valid)
    rows = []
    for i in range(NB):
        m = (r >= EDGES_PIX[i]) & (r < EDGES_PIX[i + 1]) & valid
        exp = float(np.mean(inj[m].astype(float))) if m.any() else np.nan
        rec = float(got["mean"][i]); med = float(got["median"][i])
        rows.append(dict(bin=i, r_lo_pix=float(EDGES_PIX[i]), r_hi_pix=float(EDGES_PIX[i+1]),
                         expected_mean=exp, recovered_mean=rec,
                         frac_err=(rec - exp) / exp if exp else np.nan, recovered_median=med, n_good=int(got["n_good"][i])))
    df = pd.DataFrame(rows); df.to_csv(f"{OUT}/planted_proof.csv", index=False)
    mx = np.nanmax(np.abs(df.frac_err.values))
    print(df.to_string()); print(f"max |frac err| = {mx:.3e}")
    assert mx < 0.05, "planted recovery failed 5% frozen tolerance"
    print("PLANTED PASS")
if __name__ == "__main__": main()
