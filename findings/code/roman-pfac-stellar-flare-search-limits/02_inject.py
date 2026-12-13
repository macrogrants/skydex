"""Injections per RULES sec.5: single-point and decaying multi-point flares
into real times/errors of seeded constant stars; recovery through the frozen
screen (peak/shape/aper/iso/wild/ens), per-star implementation mirroring
01_screen.py screen_star thresholds exactly. Threads=1 FIRST."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd

ROOT = "."; OUT = f"{ROOT}/work/muse_flare/results"
lc = pd.read_parquet(f"{OUT}/lc_norm.parquet")
ens = pd.read_csv(f"{OUT}/ensemble_stars.csv")
off = pd.read_csv(f"{ROOT}/work/muse_deepvar/results/ensemble_offsets.csv")
offdict = {(r.date, r.filt): (r.offset if pd.notna(r.offset) else 0.0) for r in off.itertuples()}
rng = np.random.default_rng(20261213)
const_rids = ens[ens.y_mad_sigma < 0.05].rid.values
sub = rng.choice(const_rids, size=150, replace=False)
groups = dict(tuple(lc.groupby("rid", observed=True)))

def screen_one(d, y, yap):
    """Return True if injected curve passes frozen screen for any event."""
    mjd = d.mjd.values; dyt = d.dyt.values; z = y / dyt
    # cell medians on injected y
    cs = pd.DataFrame({"date": d.date.values, "filt": d.filt.values, "y": y})
    cmap = cs.groupby(["date", "filt"], observed=True)["y"].agg(["median", "count"])
    idx = pd.MultiIndex.from_frame(cs[["date", "filt"]])
    cmed = cmap["median"].reindex(idx).values; ccnt = cmap["count"].reindex(idx).values.astype(int)
    elev = (y >= 0.15) & (z >= 5.0); ei = np.where(elev)[0]
    if len(ei) == 0: return False
    clusters = [[ei[0]]]
    for j in ei[1:]:
        if mjd[j] - mjd[clusters[-1][-1]] <= 0.5: clusters[-1].append(j)
        else: clusters.append([j])
    for cl in clusters:
        cl = np.array(cl); pk = cl[np.argmax(y[cl])]
        if not (y[pk] >= 0.30 and z[pk] >= 8.0): continue
        in_span = np.zeros(len(d), bool); in_span[cl] = True
        near = (~in_span) & (mjd >= mjd[cl[0]] - 0.5) & (mjd <= mjd[cl[-1]] + 0.5)
        if near.any() and np.nanmax(y[near]) >= 0.15: continue
        if len(cl) == 1:
            shape_ok = True
        else:
            pos = int(np.where(cl == pk)[0][0]); shape_ok = True
            if int((cl < pk).sum()) > 1: shape_ok = False
            for k in range(pos + 1, len(cl)):
                tol = np.sqrt(dyt[cl[k]]**2 + dyt[cl[k-1]]**2)
                if y[cl[k]] > y[cl[k-1]] + tol: shape_ok = False; break
            if shape_ok and not (y[cl[-1]] <= 0.6 * y[pk] + 0.05): shape_ok = False
        if not shape_ok: continue
        if not (yap[pk] >= 0.15 and yap[pk] >= 0.4 * y[pk]): continue
        if ccnt[pk] >= 2 and cmed[pk] >= 0.25: continue
        eo = offfail = abs(offdict.get((str(d.date.iloc[pk]), str(d.filt.iloc[pk])), 0.0))
        if eo >= 0.10: continue
        return True
    return False

rows = []
def trial(shape, A):
    rid = int(rng.choice(sub)); d = groups[rid]
    y = d.y.values.copy(); ya = d.yaper.values.copy(); mjd = d.mjd.values
    if shape == "single":
        i = int(rng.integers(0, len(d))); y[i] += A; ya[i] += A; nj = 1
    else:
        # start index with next (decay2) or next 2 (decay3) points within 0.5d and baseline-clean slots
        nneed = 2 if shape == "decay2" else 3
        ok = [i for i in range(len(d) - nneed + 1)
              if mjd[i+nneed-1] - mjd[i] <= 0.5 and np.max(y[i:i+nneed]) < 0.15 and np.max(ya[i:i+nneed]) < 0.15]
        if not ok: return None
        i = int(rng.choice(ok)); amps = [A, 0.5*A, 0.25*A][:nneed]
        for k, a in enumerate(amps): y[i+k] += a; ya[i+k] += a
        nj = nneed
    return dict(shape=shape, A=A, rid=rid, passed=bool(screen_one(d, y, ya)), start_i=i, n_inj=nj)

for shape, A in [("single", 0.3), ("single", 0.5), ("single", 1.0),
                 ("decay2", 0.5), ("decay2", 1.0), ("decay3", 0.5), ("decay3", 1.0)]:
    n = 0; tries = 0
    while n < 150 and tries < 3000:
        tries += 1; r = trial(shape, A)
        if r is None: continue
        rows.append(r); n += 1
    sub_df = pd.DataFrame(rows)
    s = sub_df[(sub_df["shape"] == shape) & (sub_df.A == A)]
    print(f"{shape} A={A}: n={len(s)} pass={int(s.passed.sum())} frac={s.passed.mean() if len(s) else np.nan:.3f}", flush=True)

df = pd.DataFrame(rows); df.to_csv(f"{OUT}/injections.csv", index=False)
summ = df.groupby(["shape", "A"])["passed"].agg(["sum", "count", "mean"]).reset_index()
summ.to_csv(f"{OUT}/injection_summary.csv", index=False)
print(summ.to_string(index=False))
print("DONE02")
