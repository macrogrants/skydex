import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_intragroupstars")
from igs_lib import primary_tier
from importlib import import_module
C3 = import_module("03_counts")

def sample_r(rng, n, h, rmax):
    # pdf prop to r*exp(-r/h) on [0,rmax] via numeric inverse CDF
    rr = np.linspace(0, rmax, 2001)
    cdf = np.cumsum(rr * np.exp(-rr / h)); cdf /= cdf[-1]
    return np.interp(rng.random(n), cdf, rr)

def main():
    rng = np.random.default_rng(20261213)
    C = pd.read_csv("work/muse_intragroupstars/results/centres19.csv")
    rows = []
    for prog in sorted(C.prog.astype(str).unique()):
        sub = C[C.prog.astype(str) == prog]
        pd_ = C3.ProgData(str(prog))
        # magnitude/colour pool for this program
        pool_m = pd_.P.m158.values; pool_c = pd_.P.C1.values
        for crow in sub.itertuples():
            is_abell = str(crow.is_abell).lower() in ("true", "1")
            ctx = C3.Ctx(pd_, float(crow.ra), float(crow.dec), is_abell)
            ap_lo, ap_hi = ctx.ap
            h = 150.0 if is_abell else 60.0
            # usable grid lookup: nearest grid point usable?
            from scipy.spatial import cKDTree
            gtree = cKDTree(np.column_stack([ctx.gx, ctx.gy]))
            for k, (cx, cy) in enumerate(C3.offset_centres(ctx)):
                base = ctx.centre_stats(cx, cy, "all")
                if not base["valid"]:
                    continue
                for ninj in (20, 50, 150):
                    r = sample_r(rng, ninj, h, ap_hi)
                    th = rng.random(ninj) * 2 * np.pi
                    ix = cx + r * np.sin(th); iy = cy + r * np.cos(th)
                    # usable check (nearest grid pt)
                    _, gi = gtree.query(np.column_stack([ix, iy]), k=1)
                    usable = ctx.usable[gi]
                    in_ap = (r >= ap_lo) & (r < ap_hi)
                    idx = rng.integers(0, len(pool_m), ninj)
                    tiers = primary_tier(pool_c[idx], str(prog))
                    eff = usable & in_ap
                    for tier in ("all", "blue", "mid", "red"):
                        if tier == "all":
                            ne = int(eff.sum())
                        else:
                            ne = int((eff & (tiers == tier)).sum())
                        rows.append(dict(prog=str(prog), name=crow.name, offset=k, tier=tier,
                                         n_inj=ninj, n_eff=ne, recovery=ne / ninj if ninj else np.nan))
            print(prog, crow.name, "inj done", flush=True)
        del pd_
    R = pd.DataFrame(rows)
    R.to_csv("work/muse_intragroupstars/results/injections.csv", index=False)
    if len(R):
        print(R.groupby(["tier", "n_inj"]).recovery.agg(["count", "median", "mean"]).to_string())

if __name__ == "__main__":
    main()
