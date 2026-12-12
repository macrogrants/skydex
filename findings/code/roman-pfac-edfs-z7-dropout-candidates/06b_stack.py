"""Per-filter stacks of the per-visit forced photometry (06_forced.py), any number of visit tables (passes) together.
For each (cid, filter): visits with a finite flux, a positive empirical error and >= 90% valid aperture area (r = 0.2 arcsec) are combined
with inverse-variance weights; two interleaved visit sets A/B (even/odd in time order) are combined separately; chi-square of the visits
about the mean; number of distinct dates.  r = 0.4 arcsec likewise where measured.
usage: 06b_stack.py <out tag> <visits tag> [<visits tag> ...]   -> work/highz/phot/<out tag>_stack.parquet"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
def stack(V):
    V = V[np.isfinite(V.f2) & np.isfinite(V.e2) & (V.e2 > 0)].drop_duplicates(["cid", "visit", "filt"]).sort_values(["cid", "filt", "mjd"])
    rows = []
    for (cid, filt), g in V.groupby(["cid", "filt"], sort=False):
        f = g.f2.to_numpy("f8"); e = g.e2.to_numpy("f8"); w = 1 / e ** 2
        s = dict(cid=cid, filt=filt, nvis=len(g), exptime=float(g.exptime.sum()), mjd0=float(g.mjd.min()), mjd1=float(g.mjd.max()), ndates=int(g.mjd.round().nunique()))
        s["f2"] = float((w * f).sum() / w.sum()); s["e2"] = float(1 / np.sqrt(w.sum())); s["chi2v2"] = float((((f - s["f2"]) / e) ** 2).sum()); s["nv2"] = len(g)
        s["minsn2"] = float((f / e).min()); s["maxsn2"] = float((f / e).max())
        for half, sl in (("A", slice(0, None, 2)), ("B", slice(1, None, 2))):
            if len(f[sl]): wk = w[sl]; s["f2" + half] = float((wk * f[sl]).sum() / wk.sum()); s["e2" + half] = float(1 / np.sqrt(wk.sum()))
        k = np.isfinite(g.f4.to_numpy("f8")) & (g.e4.to_numpy("f8") > 0)
        if k.any(): f4 = g.f4.to_numpy("f8")[k]; w4 = 1 / g.e4.to_numpy("f8")[k] ** 2; s["f4"] = float((w4 * f4).sum() / w4.sum()); s["e4"] = float(1 / np.sqrt(w4.sum()))
        rows.append(s)
    return pd.DataFrame(rows)
if __name__ == "__main__":
    out = sys.argv[1]; fs = [f for t in sys.argv[2:] for f in sorted(glob.glob("work/highz/phot/%s_*_visits.parquet" % t))]
    V = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    for c in ("f2", "e2", "f4", "e4"):
        if c not in V: V[c] = np.nan
    nerr = int((V.err.fillna("") != "").sum()); S = stack(V); S.to_parquet("work/highz/phot/%s_stack.parquet" % out, index=False)
    print(out, ":", len(V), "visit measurements (", nerr, "with errors ) ->", len(S), "filter stacks for", S.cid.nunique(), "positions")
