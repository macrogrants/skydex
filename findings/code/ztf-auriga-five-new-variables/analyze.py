"""Rebuild every number in this Skydex entry from public ZTF DR24 light curves (IRSA).

Usage:  python analyze.py            (needs numpy, pandas, astropy, requests; ~10 min, ~3 MB download)
Writes: ztf_cache/<oid>_cone.csv (raw IRSA downloads), results.json, catalog.csv, plot_points.json

Steps, per candidate (ZTF DR24 objectid of the r-band source in ZTF field 744):
 1. Download every ZTF source within 15" (IRSA light-curve API, all bands and fields, BAD_CATFLAGS_MASK=32768);
    keep catflags == 0 and magerr > 0. Time = HJD - 2400000.5 (HMJD).
 2. Period: Lomb-Scargle on r (1/300..20 c/d, 10 samples per peak), doubled if a 6-harmonic fit at 2P lowers
    BIC by more than 10 (rule fixed before the search).
 3. Pre-registered hold-out test: re-search the period on r epochs before HMJD 59945 (2023-01-01), fit a
    6-harmonic model there, predict 59945..60611.4 (end of DR23) with only a constant offset free; PASS needs
    weighted R^2 > 0.3 and above all 500 models at random periods (uniform 1/300..20 c/d, seed 42).
 4. DR24-only test: the same 6-harmonic model at the adopted period, fitted to all r epochs up to HMJD 60611.4,
    predicts the DR24-only epochs (HMJD > 60611.4); controls as in step 3 (seed 99).
 5. Ephemeris: 15-harmonic Fourier fit to all r epochs (one 5-sigma clip); chi2 scan in period; sigma_P from
    delta chi2 = 1 after scaling chi2_red to 1. T0 = deepest model minimum. Depths are relative to the median
    model level. g band is fitted at the same period.
 6. Independent period check: phase-dispersion minimisation (20 bins, no harmonic model) near P and P/2.
 7. Split-half: Lomb-Scargle period of each half of the r data (by time).
 8. Blend check: Lomb-Scargle power at f, 2f and f/2 for every other ZTF source within 15"; the same
    power for the target's own light curves in other bands and ZTF fields (sources within 1.5").
"""
import json, os, time
import numpy as np, pandas as pd, requests
from astropy.timeseries import LombScargle

CANDS = [  # objectid (r), RA, Dec (ZTF DR23 mean position, deg)
    (744215400018835, 81.431969, 49.918133),
    (744210200003054, 82.326920, 49.411167),
    (744215400014187, 81.027252, 50.079041),
    (744215400004683, 81.233284, 50.430714),
    (744211100024350, 80.821602, 49.310955),
]
API = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
FMIN, FMAX = 1 / 300.0, 20.0
SPLIT, DR23_END = 59945.0, 60611.4
CACHE = "ztf_cache"


def fetch(oid, ra, dec):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{oid}_cone.csv")
    if not os.path.exists(path):
        for k in range(5):
            try:
                r = requests.get(API, params={"POS": f"CIRCLE {ra} {dec} 0.0042", "FORMAT": "CSV",
                                              "BAD_CATFLAGS_MASK": "32768"}, timeout=600)
                r.raise_for_status()
                if not r.text.startswith("oid,"):
                    raise RuntimeError("unexpected IRSA response")
                open(path, "w").write(r.text)
                break
            except Exception:
                if k == 4:
                    raise
                time.sleep(30)
    d = pd.read_csv(path)
    d = d[(d.catflags == 0) & (d.magerr > 0)].copy()
    d["t"] = d.hjd - 2400000.5
    return d


def design(t, P, nh=6):
    ph = 2 * np.pi * t / P
    cols = [np.ones_like(t)]
    for k in range(1, nh + 1):
        cols += [np.sin(k * ph), np.cos(k * ph)]
    return np.vstack(cols).T


def fit(t, y, dy, P, nh=6):
    A = design(t, P, nh)
    c, *_ = np.linalg.lstsq(A / dy[:, None], y / dy, rcond=None)
    return c, float(np.sum(((y - A @ c) / dy) ** 2))


def r2_pred(t, y, dy, c, P):
    pred = design(t, P) @ c
    w = 1 / dy ** 2
    off = np.sum(w * (y - pred)) / np.sum(w)
    tot = y - np.sum(w * y) / np.sum(w)
    return float(1 - np.sum(w * (y - pred - off) ** 2) / np.sum(w * tot ** 2))


def ls_peak(t, y, dy):
    f, p = LombScargle(t, y, dy).autopower(minimum_frequency=FMIN, maximum_frequency=FMAX, samples_per_peak=10)
    return f[np.argmax(p)], float(p.max())


def adopt(t, y, dy):
    f1, pw = ls_peak(t, y, dy)
    b = [fit(t, y, dy, P)[1] + 13 * np.log(len(t)) for P in (1 / f1, 2 / f1)]
    return (2 / f1 if b[0] - b[1] > 10 else 1 / f1), 1 / f1, b[0] - b[1], pw


def blind(ttr, ytr, dtr, tte, yte, dte, P, seed):
    c, _ = fit(ttr, ytr, dtr, P)
    s = r2_pred(tte, yte, dte, c, P)
    rng = np.random.default_rng(seed)
    ctrl = np.array([r2_pred(tte, yte, dte, fit(ttr, ytr, dtr, 1 / f)[0], 1 / f)
                     for f in rng.uniform(FMIN, FMAX, 500)])
    return {"R2": s, "ctrl_R2_max": float(ctrl.max()), "n_train": int(len(ttr)), "n_test": int(len(tte)),
            "pass": bool(s > 0.3 and s > ctrl.max())}


def ephemeris(t, y, dy, P0, K=15):
    t0ref = float(np.round(np.median(t)))
    tt, yy, ee = t - t0ref, y.copy(), np.hypot(dy, 0.005)
    for span in (3e-4, 3e-4):
        grid = P0 * (1 + np.linspace(-span, span, 1201))
        P0 = grid[np.argmin([fit(tt, yy, ee, P, K)[1] for P in grid])]
        c, _ = fit(tt, yy, ee, P0, K)
        res = (yy - design(tt, P0, K) @ c) / ee
        keep = np.abs(res) < 5 * np.std(res)
        tt, yy, ee = tt[keep], yy[keep], ee[keep]
    span = max(2e-5, 3 * P0 / (tt.max() - tt.min()) * 0.01)
    grid = P0 * (1 + np.linspace(-span, span, 801))
    chi = np.array([fit(tt, yy, ee, P, K)[1] for P in grid])
    i = int(np.argmin(chi))
    P = float(grid[i])
    red = chi[i] / (len(tt) - 2 * K - 2)
    ok = chi <= chi[i] + red
    c, _ = fit(tt, yy, ee, P, K)
    ph = np.linspace(0, 1, 4001)
    m = design(ph * P, P, K) @ c
    jmin = int(np.argmax(m))
    dphi = np.abs((ph - ph[jmin] + 0.5) % 1 - 0.5)
    jsec = int(np.where(dphi > 0.25)[0][np.argmax(m[dphi > 0.25])])
    return {"P": P, "sigma_P": float((grid[ok].max() - grid[ok].min()) / 2), "T0": t0ref + ph[jmin] * P,
            "chi2_red": float(red), "n_used": int(len(tt)), "n_clipped": int(len(t) - len(tt)),
            "depth_primary": float(m[jmin] - np.median(m)), "depth_secondary": float(m[jsec] - np.median(m)),
            "phase_secondary": float((ph[jsec] - ph[jmin]) % 1), "peak_to_peak": float(m.max() - m.min())}, K


def g_fit(t, y, dy, P, T0, K, jref):
    c, _ = fit(t - T0, y, np.hypot(dy, 0.005), P, K)
    ph = np.linspace(0, 1, 4001)
    m = design(ph * P, P, K) @ c
    return {"n": int(len(t)), "depth_at_primary": float(m[0] - np.median(m)),
            "depth_at_secondary": float(m[jref] - np.median(m)), "peak_to_peak": float(m.max() - m.min())}


def pdm_theta(t, y, P, nb=20):
    idx = np.minimum(((t / P) % 1 * nb).astype(int), nb - 1)
    s = n = 0.0
    for b in range(nb):
        yb = y[idx == b]
        if len(yb) > 1:
            s += yb.var(ddof=1) * (len(yb) - 1)
            n += len(yb) - 1
    return (s / n) / y.var(ddof=1)


def pdm(t, y, Pc):
    T = t.max() - t.min()
    f = np.arange(1 / (Pc * 1.03), 1 / (Pc * 0.97), 0.01 / T)
    th = np.array([pdm_theta(t, y, 1 / x) for x in f])
    return float(1 / f[np.argmin(th)]), float(th.min())


def sep_arcsec(ra, dec, ra0, dec0):
    return float(np.hypot((ra - ra0) * np.cos(np.radians(dec0)), dec - dec0) * 3600)


def main():
    results, catalog, plot = {}, [], {}
    for oid, ra0, dec0 in CANDS:
        d = fetch(oid, ra0, dec0)
        r = d[(d.oid == oid) & (d.filtercode == "zr")].sort_values("t")
        t, y, dy = r.t.values, r.mag.values, r.magerr.values
        out = {"oid": oid, "n_r_all": int(len(t)), "t_first": float(t.min()), "t_last": float(t.max())}
        P, P_ls, dBIC, pw = adopt(t[t <= DR23_END], y[t <= DR23_END], dy[t <= DR23_END])
        out["period_search_dr23"] = {"P_adopt": P, "P_ls": P_ls, "dBIC_2P": float(dBIC), "ls_power": pw}
        tr, te = t < SPLIT, (t >= SPLIT) & (t <= DR23_END)
        P_tr = adopt(t[tr], y[tr], dy[tr])[0]
        ho = blind(t[tr], y[tr], dy[tr], t[te], y[te], dy[te], P_tr, 42)
        ho["P_train"] = P_tr
        out["holdout_2023"] = ho
        a, b = t <= DR23_END, t > DR23_END
        out["dr24_only_test"] = blind(t[a], y[a], dy[a], t[b], y[b], dy[b], P, 99)
        eph, K = ephemeris(t, y, dy, P)
        out["ephemeris_r"] = eph
        # g band: the zg source within 1.5" in the same ZTF field with the most epochs
        field = int(r.field.mode().iloc[0])
        g = d[(d.filtercode == "zg") & (d.field == field)]
        gsep = g.groupby("oid").apply(lambda q: sep_arcsec(q.ra.median(), q.dec.median(), ra0, dec0))
        gid = g[g.oid.isin(gsep[gsep < 1.5].index)].groupby("oid").size().idxmax()
        gg = g[g.oid == gid]
        ph = np.linspace(0, 1, 4001)
        jref = int(round(eph["phase_secondary"] * 4000)) % 4001
        out["g"] = {"oid": int(gid), **g_fit(gg.t.values, gg.mag.values, gg.magerr.values, eph["P"], eph["T0"], K, jref)}
        pP, thP = pdm(t, y, eph["P"])
        pH, thH = pdm(t, y, eph["P"] / 2)
        out["pdm"] = {"P_near_P": pP, "theta_P": thP, "P_near_half": pH, "theta_half": thH,
                      "frac_diff": pP / eph["P"] - 1, "prefers_full_period": bool(thP < thH)}
        h = len(t) // 2
        f1 = ls_peak(t[:h], y[:h], dy[:h])[0]
        f2 = ls_peak(t[h:], y[h:], dy[h:])[0]
        out["split_half_ls_period"] = {"first": 1 / f1, "second": 1 / f2, "frac_diff": float(f1 / f2 - 1)}
        f0 = 1 / eph["P"]
        nb, same = [], []
        for o, q in d[d.oid != oid].groupby("oid"):
            s = sep_arcsec(q.ra.median(), q.dec.median(), ra0, dec0)
            if len(q) < 30:
                continue
            ls = LombScargle(q.t.values, q.mag.values, q.magerr.values)
            p = ls.power(np.array([f0, 2 * f0, f0 / 2]))
            row = {"oid": int(o), "band": q.filtercode.iloc[0], "field": int(q.field.iloc[0]), "sep": round(s, 1),
                   "n": int(len(q)), "median_mag": round(float(q.mag.median()), 2),
                   "max_power_at_f": round(float(p.max()), 3)}
            (same if s < 1.5 else nb).append(row)
        out["neighbours_15arcsec"] = nb
        out["same_star_other_lightcurves"] = same
        own = LombScargle(t, y, dy).power(np.array([f0, 2 * f0, f0 / 2]))
        out["own_power_at_f"] = float(own.max())
        results[str(oid)] = out
        catalog.append({"ztf_oid_r": oid, "ztf_oid_g": int(gid), "ra_deg": ra0, "dec_deg": dec0,
                        "median_r": round(float(np.median(y)), 3), "P_d": eph["P"], "sigma_P_d": eph["sigma_P"],
                        "T0_HMJD_min": round(eph["T0"], 5), "peak_to_peak_r": round(eph["peak_to_peak"], 4),
                        "holdout_R2": round(ho["R2"], 3), "holdout_ctrl_max": round(ho["ctrl_R2_max"], 3),
                        "dr24_R2": round(out["dr24_only_test"]["R2"], 3),
                        "dr24_ctrl_max": round(out["dr24_only_test"]["ctrl_R2_max"], 3),
                        "pdm_frac_diff": out["pdm"]["frac_diff"]})
        print(oid, json.dumps({k: out[k] for k in ("holdout_2023", "dr24_only_test", "ephemeris_r", "pdm")}),
              flush=True)
        if oid == CANDS[0][0]:
            for band, (tb, yb) in {"r": (t, y), "g": (gg.t.values, gg.mag.values)}.items():
                phb = ((tb - eph["T0"]) / eph["P"] + 0.15) % 1 - 0.15
                plot[band] = [[round(float(a_), 4), round(float(b_ - np.median(yb)), 4)] for a_, b_ in
                              sorted(zip(phb, yb))]
    json.dump(results, open("results.json", "w"), indent=1)
    pd.DataFrame(catalog).to_csv("catalog.csv", index=False)
    json.dump(plot, open("plot_points.json", "w"))


if __name__ == "__main__":
    main()
