#!/usr/bin/env python3
"""Rotation search in ASAS-SN and Gaia DR4 epoch photometry of UCAC4 301-056063.

    curl -fL --compressed -o asassn.csv "https://asassn-v3.ifa.hawaii.edu/v3/r/db0f41e10a70de2f/stars/116304087/lc?format=csv"
    python3 longterm_photometry.py asassn.csv /path/to/tess-galah-ucac4-301-056063-roap [out.json]

Inputs: the ASAS-SN Sky Patrol V3 light curve of star 116304087 (release 85548276addd484b,
serve id db0f41e10a70de2f; the audit used the unpinned curve fetched 2026-12-16, which also
holds 56 preliminary rows) and data/gaia_dr4_epoch_photometry.csv of the parent's bundle.
Needs numpy, pandas, astropy. Takes a few minutes (shuffles and injections).
"""
import json
import sys

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

SYNODIC = 29.530588853      # days
NEW_MOON = 2451550.09765    # JD of the new moon of 2000 January 6


def sfit(t, y, period):
    A = np.c_[np.sin(2 * np.pi * t / period), np.cos(2 * np.pi * t / period), np.ones_like(t)]
    c = np.linalg.lstsq(A, y, rcond=None)[0]
    r = y - A @ c
    cov = np.linalg.inv(A.T @ A) * r.var(ddof=3)
    return float(np.hypot(c[0], c[1])), float(np.sqrt(0.5 * (cov[0, 0] + cov[1, 1]))), float(np.arctan2(c[1], c[0]))


def search(t, y, freq, rng, groups=None, n_shuffle=300, periods=(2, 5, 20, 100, 500), amps=(2, 3, 4, 5, 6, 8), match=True):
    """Lomb-Scargle peak, shuffle false-alarm level, and the amplitude recovered in >= 90% of injections."""
    spec = lambda yy: LombScargle(t, yy).power(freq, method="fast")
    p = spec(y)
    mx = []
    for _ in range(n_shuffle):
        ys = y.copy()
        if groups is None:
            ys = rng.permutation(ys)
        else:
            for g in np.unique(groups):
                m = groups == g
                ys[m] = rng.permutation(ys[m])
        mx.append(spec(ys).max())
    mx = np.array(mx)
    thr = np.percentile(mx, 99)
    limit = {}
    for P in periods:
        limit[P] = None
        for A in amps:
            ok = 0
            for _ in range(40):
                f0 = 1 / (P * rng.uniform(0.9, 1.1))
                pi = spec(y + A * np.sin(2 * np.pi * f0 * t + rng.uniform(0, 2 * np.pi)))
                j = np.argmax(pi)
                ok += (pi[j] > thr) and ((not match) or abs(freq[j] - f0) < max(0.01 * f0, 2 / 3000))
            if ok >= 36:
                limit[P] = A
                break
    i = np.argmax(p)
    return dict(best_period_d=round(float(1 / freq[i]), 3), power=round(float(p[i]), 4),
                amp_ppt=round(float(np.sqrt(max(p[i], 0) * 2 * y.var())), 2),
                shuffle_max_99pct=round(float(thr), 4), fap=round(float((mx >= p[i]).mean()), 3),
                amp_ppt_recovered_90pct_by_period_d=limit)


def main(asassn_csv, bundle, out_json):
    rng = np.random.default_rng(3)
    out = {}
    # ---- ASAS-SN: quality-0 detections, relative flux per camera and band, nightly medians ----
    df = pd.read_csv(asassn_csv, comment="#")
    d = df[(df.quality == 0) & (df.detected == 1)].copy()
    d["grp"] = d.camera + "_" + d.band
    parts = []
    for g, gdf in d.groupby("grp"):
        if len(gdf) < 100:
            continue
        r = gdf.flux / np.median(gdf.flux) - 1
        s = 1.4826 * np.median(np.abs(r - np.median(r)))
        gdf = gdf[np.abs(r) < 5 * s].copy()
        gdf["rel"] = (gdf.flux / np.median(d.flux[d.grp == g]) - 1) * 1e3
        parts.append(gdf)
    a = pd.concat(parts)
    a["night"] = np.floor(a.bjd - 0.3).astype(int)
    nb = a.groupby(["grp", "night"]).agg(t=("bjd", "mean"), y=("rel", "median"), n=("rel", "size")).reset_index()
    nb.to_csv("asassn_nightly.csv", index=False)
    t, y, grp = nb.t.values, nb.y.values, nb.grp.values
    out["asassn"] = dict(n_rows=len(df), n_good=len(a), n_nights=len(nb), span_yr=round(float(np.ptp(t)) / 365.25, 1),
                         nightly_robust_scatter_ppt=round(float(1.4826 * np.median(np.abs(y - np.median(y)))), 1))
    out["asassn"]["search"] = search(t, y, np.linspace(1 / 3000, 0.95, 60000), rng, groups=grp)
    lunar = {}
    for g in ["all"] + sorted(set(grp)):
        m = np.ones(len(t), bool) if g == "all" else grp == g
        A, e, ph = sfit(t[m] - NEW_MOON, y[m], SYNODIC)
        lunar[g] = dict(n=int(m.sum()), amp_ppt=round(A, 1), err=round(e, 1),
                        brightest_at_lunar_phase=round(float(((np.pi / 2 - ph) / (2 * np.pi)) % 1), 2))
    out["asassn"]["synodic_month_fit_phase0_is_new_moon"] = lunar
    # ---- Gaia DR4 G epochs ----
    ep = pd.read_csv(f"{bundle}/data/gaia_dr4_epoch_photometry.csv")
    ok = np.isfinite(ep.g_flux)
    tg = 2455197.5 + ep.g_obs_time.values[ok]
    yg = (ep.g_flux.values[ok] / np.median(ep.g_flux.values[ok]) - 1) * 1e3
    s = 1.4826 * np.median(np.abs(yg - np.median(yg)))
    k = np.abs(yg - np.median(yg)) < 5 * s
    tg, yg = tg[k], yg[k]
    A, e, _ = sfit(tg - NEW_MOON, yg, SYNODIC)
    out["gaia_g"] = dict(n=int(k.sum()), n_clipped=int((~k).sum()), span_d=round(float(np.ptp(tg))), robust_scatter_ppt=round(float(s), 2),
                         amp_at_synodic_month_ppt=[round(A, 2), round(e, 2)])
    out["gaia_g"]["search"] = search(tg, yg, np.linspace(1 / 2000, 2.0, 40000), np.random.default_rng(5),
                                     periods=(1.5, 5, 20, 100, 500), amps=(0.5, 0.75, 1.0, 1.5, 2.0, 3.0), match=False)
    with open(out_json, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "longterm_numbers.json")
