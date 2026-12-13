import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json
sys.path.insert(0, "code/muse_quench")
import numpy as np
import pandas as pd
from quench_lib import FIELDS, PRIMARY, SECONDARY, load_galaxies, colour_key, colour_name

TH = json.load(open("work/muse_quench/thresholds.json"))["colours"]
EDGES = np.arange(20.0, 26.75, 0.5)
CENTRES = 0.5 * (EDGES[:-1] + EDGES[1:])


def faint_c(prog):
    inj = pd.read_csv(f"work/muse_faintcounts/results/inject_{prog}.csv")
    inj = inj[inj.kind == "gal"].sort_values("mag_true")
    return {round(float(r.mag_true), 2): float(r.frac) for r in inj.itertuples()}


def wilson(k, n, z=1.959964):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    den = 1 + z * z / n
    cen = p + z * z / (2 * n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (cen - half) / den), min(1.0, (cen + half) / den))


def frac_table(d, prog, pair, snmin_cut, fc):
    key = colour_key(pair)
    sep = TH[f"{prog}|{colour_name(pair)}"]["separator"]
    col_ok = (d[f"snmin{pair[0]}_{pair[1]}"].values >= snmin_cut) & np.isfinite(d[key].values)
    rows = []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        inbin = (d.m158.values >= lo) & (d.m158.values < hi)
        n_gal = int(inbin.sum())
        sel = inbin & col_ok
        n_col = int(sel.sum())
        n_red = int((sel & (d[key].values >= sep)).sum())
        f = n_red / n_col if n_col else np.nan
        err = np.sqrt(f * (1 - f) / n_col) if n_col else np.nan
        wlo, whi = wilson(n_red, n_col)
        cmid = round(0.5 * (lo + hi), 2)
        cgal = fc.get(cmid, np.nan)
        reliable = bool(n_col >= 100 and np.isfinite(cgal) and cgal >= 0.30
                        and n_gal > 0 and (n_col / n_gal) >= 0.30)
        rows.append(dict(prog=prog, colour=colour_name(pair), mag_lo=lo, mag_hi=hi, mag_c=cmid,
                         separator=sep, snmin_cut=snmin_cut, n_gal=n_gal, n_col=n_col, n_red=n_red,
                         f_red=f, f_err=err, wilson_lo=wlo, wilson_hi=whi,
                         colour_meas_frac=(n_col / n_gal if n_gal else np.nan),
                         faintcounts_Cgal=cgal, reliable=reliable))
    return pd.DataFrame(rows)


def slope(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    ok = np.isfinite(y)
    if ok.sum() < 3:
        return np.nan
    return float(np.polyfit(x[ok], y[ok], 1)[0])


prim_rows, sec_rows, split_rows, shuf_rows, slope_rows = [], [], [], [], []
rng_master = np.random.RandomState(20261212)
for prog in FIELDS:
    d = load_galaxies(prog)
    fc = faint_c(prog)
    prim = PRIMARY[prog]
    t = frac_table(d, prog, prim, 5, fc)
    prim_rows.append(t)
    # sensitivity: S/N>=3 in both bands (diagnostic only)
    t3 = frac_table(d, prog, prim, 3, fc)
    t3["reliable"] = False
    t3["snmin_cut"] = 3
    sec_rows.append(t3)
    for pair in SECONDARY[prog]:
        sec_rows.append(frac_table(d, prog, pair, 5, fc))
    # --- colour shuffle control (primary colour, S/N>=5) ---
    key = colour_key(prim)
    sep = TH[f"{prog}|{colour_name(prim)}"]["separator"]
    col_ok = (d[f"snmin{prim[0]}_{prim[1]}"].values >= 5) & np.isfinite(d[key].values)
    idx = np.where(col_ok)[0]
    cols = d[key].values[idx].astype(float)
    mags = d.m158.values[idx]
    rel = t[t.reliable]
    real_slope = slope(rel.mag_c.values, rel.f_red.values)
    shuf_slopes = []
    shuf_f = np.full((500, len(CENTRES)), np.nan)
    for s in range(500):
        rng = np.random.RandomState(20261212 + s)
        shuffled = cols[rng.permutation(len(cols))]
        for bi, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
            sel = (mags >= lo) & (mags < hi)
            if sel.sum() >= 20:
                shuf_f[s, bi] = float((shuffled[sel] >= sep).mean())
        xs, ys = [], []
        for bi, r in enumerate(rel.itertuples()):
            # bin index of this centre
            j = int(round((r.mag_c - 20.25) / 0.5))
            if np.isfinite(shuf_f[s, j]):
                xs.append(r.mag_c); ys.append(shuf_f[s, j])
        shuf_slopes.append(slope(xs, ys))
    shuf_slopes = np.array(shuf_slopes)
    for bi, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
        real = t.iloc[bi]
        vals = shuf_f[:, bi]
        vals = vals[np.isfinite(vals)]
        shuf_rows.append(dict(prog=prog, colour=colour_name(prim), mag_lo=lo, mag_hi=hi,
                              mag_c=CENTRES[bi], f_real=float(real.f_red) if np.isfinite(real.f_red) else np.nan,
                              f_shuffle_median=float(np.median(vals)) if len(vals) else np.nan,
                              f_shuffle_p16=float(np.quantile(vals, 0.16)) if len(vals) else np.nan,
                              f_shuffle_p84=float(np.quantile(vals, 0.84)) if len(vals) else np.nan,
                              ncolour_shuffle=int(len(vals))))
    slope_rows.append(dict(prog=prog, colour=colour_name(prim),
                           slope_real_permag=real_slope,
                           slope_shuffle_median=float(np.nanmedian(shuf_slopes)),
                           slope_shuffle_p16=float(np.nanquantile(shuf_slopes, 0.16)),
                           slope_shuffle_p84=float(np.nanquantile(shuf_slopes, 0.84)),
                           frac_shuffle_slopes_ge_abs_real=float(np.nanmean(np.abs(shuf_slopes) >= abs(real_slope))) if np.isfinite(real_slope) else np.nan,
                           n_reliable_bins=int(len(rel))))
    # --- half-field splits ---
    for axis, vals in (("ra", d.ra.values), ("dec", d.dec.values)):
        med = np.median(vals)
        for half, hmask in (("lo", vals <= med), ("hi", vals > med)):
            for glo, ghi in ((20.0, 22.0), (22.0, 24.0), (24.0, 26.0)):
                sel = (col_ok & hmask & (d.m158.values >= glo) & (d.m158.values < ghi))
                n = int(sel.sum()); k = int((sel & (d[key].values >= sep)).sum())
                f = k / n if n else np.nan
                split_rows.append(dict(prog=prog, colour=colour_name(prim), axis=axis, half=half,
                                       split_value=float(med), mag_lo=glo, mag_hi=ghi, n_col=n, n_red=k,
                                       f_red=f, f_err=(np.sqrt(f * (1 - f) / n) if n else np.nan),
                                       headline=(n >= 100)))
    print(prog, "done; reliable bins:", int(t.reliable.sum()), "slope_real=%.4f shuff_med=%.4f"
          % (real_slope, float(np.nanmedian(shuf_slopes))), flush=True)

os.makedirs("work/muse_quench/results", exist_ok=True)
pd.concat(prim_rows, ignore_index=True).to_csv("work/muse_quench/results/fractions_primary.csv", index=False)
pd.concat(sec_rows, ignore_index=True).to_csv("work/muse_quench/results/fractions_secondary.csv", index=False)
pd.DataFrame(shuf_rows).to_csv("work/muse_quench/results/shuffle_bins.csv", index=False)
pd.DataFrame(slope_rows).to_csv("work/muse_quench/results/shuffle_slopes.csv", index=False)
pd.DataFrame(split_rows).to_csv("work/muse_quench/results/splits.csv", index=False)
print("saved fractions_primary, fractions_secondary, shuffle_bins, shuffle_slopes, splits")
