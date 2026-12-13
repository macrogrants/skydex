"""Injections per RULES sec.5: box1n/box2n/Gaussian outbursts into seeded
constant stars at real times; recovery through cvlib screen (Tier A/B).
Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys
sys.path.insert(0, "./code/muse_cvnovae")
import numpy as np, pandas as pd
import cvlib

OUT = cvlib.OUT
lc = pd.read_parquet(f"{OUT}/lc_norm.parquet")
ens = pd.read_csv(f"{OUT}/ensemble_stars.csv")
offdict = cvlib.ensemble_tables()
rng = np.random.default_rng(20261213)
const_rids = ens[ens.y_mad_sigma < 0.05].rid.values
sub = rng.choice(const_rids, size=150, replace=False)
groups = dict(tuple(lc.groupby("rid", observed=True)))

def trial(shape, A):
    rid = int(rng.choice(sub)); d = groups[rid]
    y = d.y.values.copy(); ya = d.yaper.values.copy(); mjd = d.mjd.values
    dates = np.array(sorted(d.date.unique().astype(str)))
    if len(dates) < 2: return None
    di = int(rng.integers(0, len(dates) - 1 if shape == "box2n" else len(dates)))
    d0 = dates[di]
    mask_dates = [d0]
    if shape == "box2n": mask_dates.append(dates[di + 1])
    sel = np.isin(d.date.values.astype(str), mask_dates)
    if sel.sum() < 3: return None
    if shape in ("box1n", "box2n"):
        add = np.where(sel, A, 0.0)
    elif shape in ("gauss05", "gauss1d"):
        sig = 0.5 if shape == "gauss05" else 1.0
        t0 = float(np.mean(mjd[d.date.values.astype(str) == d0]))
        add = A * np.exp(-0.5 * ((mjd - t0) / sig) ** 2)
    else:
        raise ValueError(shape)
    y = y + add; ya = ya + add
    tier = cvlib.tier_of_injected(d, y, ya, offdict)
    return dict(shape=shape, A=A, rid=rid, tier=tier, passed=bool(tier in ("A", "B")),
                tierA=bool(tier == "A"), tierB=bool(tier == "B"), inj_date=d0, n_inj=int(sel.sum()))

rows = []
for shape, A in [("box1n", 0.3), ("box1n", 0.5), ("box1n", 1.0),
                 ("box2n", 0.5), ("box2n", 1.0),
                 ("gauss05", 1.0), ("gauss1d", 1.0)]:
    n = 0; tries = 0
    while n < 150 and tries < 6000:
        tries += 1; r = trial(shape, A)
        if r is None: continue
        rows.append(r); n += 1
    s = [r for r in rows if r["shape"] == shape and r["A"] == A]
    print(f"{shape} A={A}: n={len(s)} pass={sum(r['passed'] for r in s)} "
          f"A={sum(r['tierA'] for r in s)} B={sum(r['tierB'] for r in s)}", flush=True)

df = pd.DataFrame(rows); df.to_csv(f"{OUT}/injections.csv", index=False)
summ = df.groupby(["shape", "A"]).agg(n=("passed", "size"), npass=("passed", "sum"),
                                      nA=("tierA", "sum"), nB=("tierB", "sum")).reset_index()
summ["eff"] = summ.npass / summ.n; summ["effA"] = summ.nA / summ.n
summ.to_csv(f"{OUT}/injection_summary.csv", index=False)
print(summ.to_string(index=False))
print("DONE02")
