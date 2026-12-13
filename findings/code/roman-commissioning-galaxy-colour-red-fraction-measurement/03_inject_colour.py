import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json
sys.path.insert(0, "code/muse_quench")
import numpy as np
import pandas as pd
from quench_lib import FIELDS, PRIMARY, load_galaxies, colour_key, colour_name, ab_mag

# Catalogue-level colour recovery: bright templates split red/blue by the
# frozen separator, dimmed preserving flux ratios to F158, errors resampled
# from real sources in the same field/band near the true band magnitude.
# NOTE: for 1084 the primary colour is F106-F184; ratios to F158 are still
# preserved per band, so the colour is preserved exactly. Recovery =
# both colour bands observed S/N >= 5.
TH = json.load(open("work/muse_quench/thresholds.json"))["colours"]
NTRIAL = 2000
GRID = np.round(np.arange(20.25, 26.5, 0.5), 2)
rows = []
for prog in FIELDS:
    d = load_galaxies(prog)
    pair = PRIMARY[prog]
    a, b = pair
    key = colour_key(pair)
    sep = TH[f"{prog}|{colour_name(pair)}"]["separator"]
    tmpl_ok = (
        (d.m158.values >= 20.0) & (d.m158.values <= 24.0)
        & (d[f"snmin{a}_{b}"].values >= 10) & np.isfinite(d[key].values)
    )
    # donor pools per band: sorted observed band mags with their errors
    donors = {}
    for band in (a, b):
        mags = d[f"m{band}"].values.astype(float)
        errs = d[f"fe{band}"].values.astype(float)
        ok = np.isfinite(mags) & np.isfinite(errs) & (errs > 0)
        order = np.argsort(mags[ok])
        donors[band] = (mags[ok][order], errs[ok][order])

    def sample_errs(band, true_mag, rng):
        mags, errs = donors[band]
        true_mag = np.asarray(true_mag, dtype=float)
        lo = np.searchsorted(mags, true_mag - 1.0)
        hi = np.searchsorted(mags, true_mag + 1.0)
        narrow = (hi - lo) < 50
        if narrow.any():
            lo = np.where(narrow, np.searchsorted(mags, true_mag - 2.0), lo)
            hi = np.where(narrow, np.searchsorted(mags, true_mag + 2.0), hi)
        empty = (hi - lo) < 1
        lo = np.where(empty, 0, lo)
        hi = np.where(empty, len(mags), hi)
        idx = lo + (rng.random(len(true_mag)) * (hi - lo)).astype(int)
        idx = np.minimum(idx, len(mags) - 1)
        return errs[idx]

    for kind in ("blue", "red"):
        sel = tmpl_ok & ((d[key].values < sep) if kind == "blue" else (d[key].values >= sep))
        t = d.loc[sel]
        print(prog, kind, "templates", len(t), flush=True)
        assert len(t) >= 100, (prog, kind, len(t))
        ratio_a = (t[f"f{a}"].values / t["fl158"].values).astype(float)
        ratio_b = (t[f"f{b}"].values / t["fl158"].values).astype(float)
        ok_r = np.isfinite(ratio_a) & np.isfinite(ratio_b) & (ratio_a > 0) & (ratio_b > 0)
        ratio_a, ratio_b = ratio_a[ok_r], ratio_b[ok_r]
        for mtrue in GRID:
            rng = np.random.RandomState(20261212 + int(round(float(mtrue) * 100)) + (0 if kind == "blue" else 77))
            fa_true_158 = 10 ** ((31.4 - mtrue) / 2.5)
            pick = rng.randint(0, len(ratio_a), size=NTRIAL)
            fa_t = fa_true_158 * ratio_a[pick]
            fb_t = fa_true_158 * ratio_b[pick]
            ea = sample_errs(a, ab_mag(fa_t), rng)
            eb = sample_errs(b, ab_mag(fb_t), rng)
            fa_o = fa_t + rng.normal(0, ea)
            fb_o = fb_t + rng.normal(0, eb)
            rec = (fa_o > 0) & (fb_o > 0) & (fa_o / ea >= 5) & (fb_o / eb >= 5)
            col_o = np.where(rec, -2.5 * np.log10(np.where(rec, fa_o / np.where(fb_o > 0, fb_o, np.nan), np.nan)), np.nan)
            is_red = rec & (col_o >= sep)
            frac_rec = float(rec.mean())
            rows.append(dict(prog=prog, colour=colour_name(pair), kind=kind, mag_true=float(mtrue),
                             n=NTRIAL, frac_recovered=frac_rec,
                             err_recovered=float(np.sqrt(frac_rec * (1 - frac_rec) / NTRIAL)),
                             frac_recovered_and_red=float(is_red.mean()),
                             frac_red_among_recovered=(float(is_red.sum() / rec.sum()) if rec.sum() else np.nan)))
    print(prog, "done", flush=True)

pd.DataFrame(rows).to_csv("work/muse_quench/results/inject_colour.csv", index=False)
print("saved inject_colour.csv")
