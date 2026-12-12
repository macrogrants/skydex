"""Stack per-frame spectra of one candidate over its frames.
Usage: 06_stack.py  -> work/spec/stack/<cid>.npz"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
HC = 6.62607015e-34 * 2.99792458e8
GRID = np.arange(1020.0, 1905.0, 2.0)
def mad(a): return 1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a)))
def grid_interp(lam, spec, grid):
    g = np.zeros(len(grid))
    for j in range(grid.size):
        g[j] = np.interp(grid[j], lam, spec, left=np.nan, right=np.nan)
    return g
if __name__ == "__main__":
    C = pd.read_csv("./candidates.csv")
    os.makedirs("spec/stack", exist_ok=True)
    rows = []
    for r in C.itertuples():
        files = sorted(glob.glob("spec/ext/%s__*.npz" % r.cid))
        if len(files) < 3: continue
        trace_grids = []
        for f in files:
            z = np.load(f, allow_pickle=False)
            lam = z["lam"]; spec = z["spec"].astype(np.float64)
            conv = HC / (lam * 1e-9) / (float(z["K"]) * z["aeff"]) * 1e3
            F = conv[None, :] * spec   # (noff, nlam)
            trace_grids.append(grid_interp(lam, F[0], GRID))
        T = np.array(trace_grids)  # (nframes, ngrid)
        valid = np.isfinite(T)
        stack = np.full(GRID.size, np.nan)
        var = np.full(GRID.size, np.nan)
        for j in range(GRID.size):
            v = valid[:, j]
            if v.sum() >= 3:
                vals = T[v, j]
                stack[j] = np.median(vals)
                var[j] = np.std(vals) ** 2 / v.sum()
            elif v.sum() == 1:
                stack[j] = T[v, j][0]
                var[j] = np.nan
        blank_g = np.full(GRID.size, np.nan)
        # blank: median of the first-offset frames to estimate noise floor
        noise_frames = []
        for i, f in enumerate(files):
            z = np.load(f, allow_pickle=False)
            lam = z["lam"]; spec = z["spec"].astype(np.float64)
            conv = HC / (lam * 1e-9) / (float(z["K"]) * z["aeff"]) * 1e3
            F = conv[None, :] * spec
            B = grid_interp(lam, F[1:].mean(axis=0), GRID)
            noise_frames.append(B)
        noise_frames = np.array(noise_frames)  # (nframes, ngrid)
        blank_sig = np.array([mad(noise_frames[:, j]) for j in range(GRID.size)])
        out = dict(lam=GRID, flux=stack, sigma=np.where(np.isfinite(var), np.sqrt(var), blank_sig),
                   blank=blank_sig, nframes=len(files), start=files[0].split("__")[1])
        np.savez("spec/stack/%s.npz" % r.cid, **out)
        sn = np.abs(stack) / np.where(np.isfinite(out["sigma"]) & (out["sigma"] > 0), out["sigma"], np.nan)
        rows.append(dict(cid=r.cid, nframes=len(files), max_snr=float(np.nanmax(sn))))
    pd.DataFrame(rows).to_csv("spec/stack_summary.csv", index=False)
