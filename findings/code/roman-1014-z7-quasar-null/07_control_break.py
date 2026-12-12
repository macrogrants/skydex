"""Control break statistic: for each candidate, load its control npz files,
stack them (just 2 frames, weighted by exposure) and compute the break statistic
at the same z grid. Compare with the real statistic.
Outputs: work/spec/control_break.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
HC = 6.62607015e-34 * 2.99792458e8
GRID = np.arange(1020.0, 1905.0, 2.0)
def grid_interp(lam, spec, grid):
    g = np.zeros(len(grid))
    for j in range(grid.size):
        g[j] = np.interp(grid[j], lam, spec, left=np.nan, right=np.nan)
    return g
def mad(a): return 1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a)))
def break_stats(lam, flux, sigma, zbrk):
    brk = 0.1216 * (1 + zbrk) * 1000.0
    win = (lam >= brk - 80) & (lam <= brk - 5) & np.isfinite(flux)
    red = (lam >= brk + 100) & (lam <= 1900) & np.isfinite(flux)
    if win.sum() < 4 or red.sum() < 8: return None
    blue = flux[win]; rw = flux[red]
    cont_red = np.nanmedian(rw)
    if not (np.isfinite(cont_red) and cont_red > 0): return None
    blue = blue[blue > 0]
    if len(blue) < 4: return None
    ratio = np.nanmedian(blue) / cont_red
    sn = (cont_red - np.nanmedian(blue)) / max(mad(blue), 1e-30)
    return dict(ratio=ratio, sn_blue_deficit=sn)
Z = np.arange(7.5, 10.01, 0.5)
if __name__ == "__main__":
    C = pd.read_csv("./candidates.csv")
    rows = []
    for r in C.itertuples():
        files = sorted(glob.glob("spec/ext_controls/%s__*.npz" % r.cid))
        if len(files) < 2: continue
        trace_grids = []
        for f in files:
            z = np.load(f, allow_pickle=False)
            lam = z["lam"]; spec = z["spec"].astype(np.float64)
            conv = HC / (lam * 1e-9) / (float(z["K"]) * z["aeff"]) * 1e3
            F = conv[None, :] * spec
            trace_grids.append(grid_interp(lam, F[0], GRID))
        T = np.array(trace_grids)
        stack = np.nanmedian(T, axis=0)
        sigma = np.array([1.4826 * np.nanmedian(np.abs(T - np.nanmedian(T, axis=0)), axis=0) for T_ in [T]]) if len(T) >= 2 else np.ones_like(stack)
        for zbrk in Z:
            s = break_stats(GRID, stack, sigma[0], zbrk)
            if s is None: continue
            rows.append(dict(cid=r.cid, z=zbrk, brk_nm=0.1216 * (1 + zbrk) * 1000.0, **s))
    R = pd.DataFrame(rows)
    R.to_csv("spec/control_break.csv", index=False)
    best = R.groupby("cid").sn_blue_deficit.apply(lambda s: s.max())
    print("candidates with any control stack:", len(best))
    print("controls with sn_blue_deficit >= 3:", (best >= 3).sum())
    print("controls with sn_blue_deficit >= 4:", (best >= 4).sum())
    print("controls with sn_blue_deficit >= 8:", (best >= 8).sum())
    print(best.sort_values(ascending=False).head(15).to_string())
