"""Inject synthetic streams into block-rotated control catalogues (RULES section 6).
usage: 04_inject.py <prog> <L>
1062 with L=12, 1049 with L=24 (frozen plan; extra configs may be appended by amendment).
Outputs work/muse_streams/inject/<prog>_L<L>.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, importlib.util, numpy as np, pandas as pd
spec = importlib.util.spec_from_file_location("s03", "code/muse_streams/03_search.py")
m03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m03)
prog, L = sys.argv[1], float(sys.argv[2])
ntag = int(sys.argv[3]) if len(sys.argv) > 3 else 6
os.makedirs("work/muse_streams/inject", exist_ok=True)
S = pd.read_parquet("work/muse_streams/samples/%s_all.parquet" % prog)
sm = pd.read_csv("work/muse_streams/samples/summary_%s.csv" % prog)
ra0 = float(sm[sm.step == "ra0"].value.iloc[0]); dec0 = float(sm[sm.step == "dec0"].value.iloc[0])
mask = pd.read_parquet("work/muse_streams/samples/%s_mask.parquet" % prog)[["x", "y"]].to_numpy()
base = S[["x", "y"]].to_numpy()
xmin, ymin = base.min(axis=0) + L / 2 + 2; xmax, ymax = base.max(axis=0) - L / 2 - 2
rows = []
trial = 0
for Ninj in (25, 50, 100, 200):
    for sigma in (0.15, 0.35, 0.8):
        for k in range(ntag):
            trial += 1
            rng = np.random.default_rng(7000 + trial)
            xy_r, frac = m03.block_rotate(base, rng)
            cen = np.array([rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)])
            th = rng.uniform(0, np.pi)
            u = rng.uniform(-L / 2, L / 2, Ninj); v = rng.normal(0, sigma, Ninj)
            ct, st = np.cos(th), np.sin(th)
            inj = np.c_[cen[0] + u * ct - v * st, cen[1] + u * st + v * ct]
            xy = np.vstack([xy_r, inj])
            best, peaks, off = m03.search_xy(xy, mask, ra0, dec0)
            rec = 0; recS = np.nan
            for p in peaks:
                if p["S"] < 6.5 or p["N"] < 20 or p["N"] - p["mu"] < 15: continue
                dt = abs((np.degrees(th) - p["theta"] + 90) % 180 - 90)
                du = (p["cx"] - cen[0]) * ct + (p["cy"] - cen[1]) * st
                dv = -(p["cx"] - cen[0]) * st + (p["cy"] - cen[1]) * ct
                if dt <= 20 and abs(dv) < max(p["W"], 2 * sigma) and abs(du) <= L / 2:
                    rec = 1; recS = p["S"]; break
            surf = Ninj / (L * 4 * sigma)
            rows.append(dict(prog=prog, L=L, Ninj=Ninj, sigma=sigma, surf_dens=surf, trial=k,
                             cenx=cen[0], ceny=cen[1], theta_deg=np.degrees(th), maxS=best["S"], recovered=rec, recS=recS))
            print(prog, "L", L, "Ninj", Ninj, "sig", sigma, "k", k, "maxS %.2f rec %d" % (best["S"], rec), flush=True)
            pd.DataFrame(rows).to_csv("work/muse_streams/inject/%s_L%g.csv" % (prog, L), index=False)
print("done", prog, L, flush=True)
