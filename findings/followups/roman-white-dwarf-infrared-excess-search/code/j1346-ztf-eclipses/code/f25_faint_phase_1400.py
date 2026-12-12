"""POST HOC (E18): phases of the faint ZTF points of SDSS J134604.41+494957.3 on its highest periodogram peak (0.21499 d, not a claimed
period), with phase 0 = maximum light of a joint g+r sinusoid fit. Also the same for 1000 random periods in 0.1-1 d as a reference for
how often 7 points fall within +-0.05 cycles of one phase by chance.  -> work/wd/fu/faint_phase_1400.json"""
import os, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd
P = json.load(open("work/wd/fu/ztf_1400_before_inject.json"))["peak"]["period_d"]
z = pd.read_csv("work/wd/fu/raw/1400/ztf_target.csv"); z = z[(z.catflags == 0) & (z.magerr > 0)].copy(); z["y"] = z.mag - z.groupby("oid").mag.transform("median"); z["t"] = z.hjd - 2400000.5
F = pd.read_csv("work/wd/fu/faint_points_1400.csv"); tf = F.hjd.values - 2400000.5
q = z[z.filtercode.isin(["zg", "zr"])]
def phmax(P):
    w = 2 * np.pi * q.t.values / P; cols = [np.ones(len(q))] + [(q.filtercode == b).values * 1.0 for b in ("zr",)] + [np.cos(w) * (q.filtercode == b) for b in ("zg", "zr")] + [np.sin(w) * (q.filtercode == b) for b in ("zg", "zr")]
    A = np.column_stack(cols) / q.magerr.values[:, None]; p = np.linalg.lstsq(A, q.y.values / q.magerr.values, rcond=None)[0]
    c, s = p[3], p[5]   # r band: y = c cos + s sin; maximum light = minimum of magnitude
    return float((np.arctan2(-s, -c) / (2 * np.pi)) % 1)
def spread(ph):   # largest number of points within +-0.05 cycles of any phase
    return max(int(np.sum(np.abs(((ph - c0 + 0.5) % 1) - 0.5) <= 0.05)) for c0 in np.linspace(0, 1, 200, endpoint=False))
p0 = phmax(P); ph = ((tf / P - p0) % 1); n_at_P = spread(ph)
rng = np.random.default_rng(1); ref = [spread((tf / Pr) % 1) for Pr in rng.uniform(0.1, 1.0, 1000)]
res = dict(post_hoc=True, period_d=P, faint_point_phases_after_max=[round(float(x), 3) for x in ph], bands=list(F.filtercode), max_within_0p05=n_at_P,
           random_periods=dict(n=1000, frac_ge=float(np.mean(np.array(ref) >= n_at_P)), median=float(np.median(ref))))
json.dump(res, open("work/wd/fu/faint_phase_1400.json", "w"), indent=1); print(json.dumps(res))
