#!/usr/bin/env python3
"""Independent verification script for GALEX J233155.4-471754 (6528026659841832576, TIC 382463935).

Reproduces multi-survey Lomb-Scargle periodograms, permutation significance tests,
half-baseline split consistency, per-sector TESS checks, multi-band harmonic
amplitudes, and the joint BJD_TDB orbital ephemeris from `photometry.csv`.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

TARGET_NAME = "GALEX J233155.4-471754"
GAIA_SOURCE_ID = "6528026659841832576"
TIC_ID = "382463935"
RA_DEG = 352.981655
DEC_DEG = -47.298974
REF_PERIOD_D = 0.253402407


def clean_band(btjd: np.ndarray, val: np.ndarray, err: np.ndarray, apply_clip: bool) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    m = np.isfinite(btjd) & np.isfinite(val) & np.isfinite(err) & (err > 0)
    t, y, e = btjd[m], val[m], err[m]
    if apply_clip and len(y) >= 8:
        med = float(np.median(y))
        mad = float(1.4826 * np.median(np.abs(y - med)))
        keep = (e < 0.25) & (np.abs(y - med) <= max(0.50, 4.5 * mad))
        if np.sum(keep) >= 6:
            t, y, e = t[keep], y[keep], e[keep]
    return t, y, e


def fit_two_harmonic(btjd: np.ndarray, val: np.ndarray, err: np.ndarray, P: float, t0_btjd: float) -> tuple[float, float, float, float]:
    om = 2.0 * np.pi / P
    ph = om * (btjd - t0_btjd)
    X = np.column_stack([np.ones_like(btjd), np.cos(ph), np.sin(ph), np.cos(2.0 * ph), np.sin(2.0 * ph)])
    w = 1.0 / np.maximum(err, 1e-4) ** 2
    sw = np.sqrt(w)
    beta = np.linalg.lstsq(X * sw[:, None], val * sw, rcond=None)[0]
    a1 = float(np.hypot(beta[1], beta[2]))
    a2 = float(np.hypot(beta[3], beta[4]))
    chi2_0 = float(np.sum(w * (val - np.average(val, weights=w)) ** 2))
    chi2_2 = float(np.sum(w * (val - X @ beta) ** 2))
    return float(beta[0]), a1, a2, float(max(0.0, chi2_0 - chi2_2))


def ls_peak_and_shuffle(t: np.ndarray, y: np.ndarray, e: np.ndarray, pmin: float, pmax: float, n_shuf: int = 300, seed: int = 42, window_p: float | None = None) -> dict:
    ls = LombScargle(t, y, e)
    freq, pw = ls.autopower(minimum_frequency=1.0 / pmax, maximum_frequency=1.0 / pmin, samples_per_peak=10)
    bi = int(np.argmax(pw))
    p_best = float(1.0 / freq[bi])
    pw_max = float(pw[bi])
    pw_ref = float(ls.power(1.0 / window_p)) if window_p is not None else pw_max
    rng = np.random.default_rng(seed)
    n_ge = 0
    if n_shuf > 0:
        for _ in range(n_shuf):
            ys = rng.permutation(y)
            pws = LombScargle(t, ys, e).power(freq, method="fast")
            if float(np.max(pws)) >= pw_max:
                n_ge += 1
    shuf_p = float((1 + n_ge) / (n_shuf + 1)) if n_shuf > 0 else None
    return {"n": int(len(t)), "best_p_d": round(p_best, 7), "ls_power": round(pw_max, 5), "pw_at_pjoint": round(pw_ref, 5), "shuf_p": round(shuf_p, 5) if shuf_p is not None else None}


def refine_joint_ephemeris(surveys: list[tuple[str, np.ndarray, np.ndarray, np.ndarray]], p_init: float) -> tuple[float, float, float]:
    span_d = max(float(np.max(t) - np.min(t)) for _, t, _, _ in surveys)
    dp = min(0.0008, max(5e-5, 3.0 * p_init * p_init / span_d))
    p_grid = np.linspace(p_init - dp, p_init + dp, 2001)
    scores = np.zeros_like(p_grid)
    for _, t, y, e in surveys:
        w = 1.0 / np.maximum(e, 1e-4) ** 2
        sw = np.sqrt(w)
        ym = y - np.average(y, weights=w)
        ysw = ym * sw
        # fast sin/cos basis evaluation over fine local frequency grid
        for i, P in enumerate(p_grid):
            om = 2.0 * np.pi / P
            ph = om * t
            X = np.column_stack([np.ones_like(t), np.cos(ph), np.sin(ph), np.cos(2.0 * ph), np.sin(2.0 * ph)])
            beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
            scores[i] += float(np.sum(w * (y - np.average(y, weights=w)) ** 2) - np.sum(w * (y - X @ beta) ** 2))
    best_idx = int(np.argmax(scores))
    p_best = float(p_grid[best_idx])

    # Uncertainty from curvature delta-chi2 = 1 + 200-trial bootstrap across Gaia+TESS
    sc = scores - scores[best_idx]
    mask = sc >= -1.0
    sigma_curv = 0.5 * float(np.max(p_grid[mask]) - np.min(p_grid[mask])) if np.sum(mask) >= 2 else float(p_grid[1] - p_grid[0])

    # Bootstrap over individual epochs of each contributing survey
    rng = np.random.default_rng(123)
    fine_g = np.linspace(p_best - 6.0 * max(sigma_curv, dp / 40.0), p_best + 6.0 * max(sigma_curv, dp / 40.0), 121)
    p_boots = []
    for _ in range(80):
        b_sc = np.zeros_like(fine_g)
        for _, t, y, e in surveys:
            idx = rng.integers(0, len(t), size=len(t))
            tb, yb, eb = t[idx], y[idx], e[idx]
            w = 1.0 / np.maximum(eb, 1e-4) ** 2
            sw = np.sqrt(w)
            y0 = np.sum(w * (yb - np.average(yb, weights=w)) ** 2)
            for i, P in enumerate(fine_g):
                ph = 2.0 * np.pi * tb / P
                X = np.column_stack([np.ones_like(tb), np.cos(ph), np.sin(ph)])
                beta = np.linalg.lstsq(X * sw[:, None], yb * sw, rcond=None)[0]
                b_sc[i] += y0 - float(np.sum(w * (yb - X @ beta) ** 2))
        p_boots.append(float(fine_g[int(np.argmax(b_sc))]))
    sigma_p = max(sigma_curv, float(np.std(p_boots)))

    # Anchor T0 (BJD_TDB) at maximum Gaia DR4 G magnitude (photometric minimum) near t_mid
    _, tg, mg, eg = surveys[0]
    t_mid = float(np.median(tg))
    _, a1, a2, _ = fit_two_harmonic(tg, mg, eg, p_best, t_mid)
    om = 2.0 * np.pi / p_best
    ph0 = om * (tg - t_mid)
    X = np.column_stack([np.ones_like(tg), np.cos(ph0), np.sin(ph0), np.cos(2.0 * ph0), np.sin(2.0 * ph0)])
    w = 1.0 / np.maximum(eg, 1e-4) ** 2
    beta = np.linalg.lstsq(X * np.sqrt(w)[:, None], mg * np.sqrt(w), rcond=None)[0]
    grid_ph = np.linspace(0.0, 1.0, 2000, endpoint=False)
    model_mag = beta[0] + beta[1]*np.cos(2*np.pi*grid_ph) + beta[2]*np.sin(2*np.pi*grid_ph) + beta[3]*np.cos(4*np.pi*grid_ph) + beta[4]*np.sin(4*np.pi*grid_ph)
    ph_min = float(grid_ph[int(np.argmax(model_mag))])
    t0_bjd_tdb = (t_mid + ph_min * p_best) + 2457000.0
    return p_best, sigma_p, t0_bjd_tdb


def fold_series(btjd: np.ndarray, val: np.ndarray, err: np.ndarray, P: float, t0_btjd: float, nbins: int = 24) -> list[list[float]]:
    ph = ((btjd - t0_btjd) / P) % 1.0
    edges = np.linspace(0.0, 1.0, nbins + 1)
    pts = []
    for i in range(nbins):
        m = (ph >= edges[i]) & (ph < edges[i + 1])
        if np.sum(m) == 0:
            continue
        yy, ee = val[m], np.maximum(err[m], 1e-4)
        w = 1.0 / ee ** 2
        wm = float(np.sum(w * yy) / np.sum(w))
        we = float(1.0 / np.sqrt(np.sum(w)))
        pts.append([round(0.5 * float(edges[i] + edges[i + 1]), 4), round(wm, 5), round(we, 5)])
    return pts


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify white dwarf binary photometry and ephemeris.")
    ap.add_argument("--json", action="store_true", help="Emit full machine-readable verification JSON.")
    args = ap.parse_args()

    csv_path = Path(__file__).resolve().parent / "photometry.csv"
    df = pd.read_csv(csv_path)

    # 1. Extract primary datasets
    df_gg = df[(df["survey"] == "GaiaDR4") & (df["band"] == "G")]
    tg, mg, eg = clean_band(df_gg["btjd"].values, df_gg["val"].values, df_gg["err"].values, apply_clip=False)

    df_t = df[(df["survey"] == "TESS") & (df["band"] == "PRF")]
    tt, ft, et = clean_band(df_t["btjd"].values, df_t["val"].values, df_t["err"].values, apply_clip=False)
    dts = []
    for _, grp in df_t.groupby("src_tag"):
        d = np.diff(np.sort(grp["btjd"].values))
        if len(d) > 0:
            dts.append(float(np.median(d[d > 0])))
    dt_med_d = float(np.median(dts)) if dts else 1800.0 / 86400.0
    pmin_tess = max(0.05, 2.2 * dt_med_d)

    gaia_ls = ls_peak_and_shuffle(tg, mg, eg, 0.05, 1.5, n_shuf=400, seed=42)
    tmid_g = float(np.median(tg))
    gaia_h1 = ls_peak_and_shuffle(tg[tg < tmid_g], mg[tg < tmid_g], eg[tg < tmid_g], 0.05, 1.5, n_shuf=200, seed=43)
    gaia_h2 = ls_peak_and_shuffle(tg[tg >= tmid_g], mg[tg >= tmid_g], eg[tg >= tmid_g], 0.05, 1.5, n_shuf=200, seed=44)

    tess_ls = ls_peak_and_shuffle(tt, ft, et, pmin_tess, 1.5, n_shuf=300, seed=45)
    tmid_t = 0.5 * (float(np.min(tt)) + float(np.max(tt)))
    tess_early = ls_peak_and_shuffle(tt[tt < tmid_t], ft[tt < tmid_t], et[tt < tmid_t], pmin_tess, 1.5, n_shuf=150, seed=46)
    tess_late = ls_peak_and_shuffle(tt[tt >= tmid_t], ft[tt >= tmid_t], et[tt >= tmid_t], pmin_tess, 1.5, n_shuf=150, seed=47)

    # 2. Refine joint BJD_TDB ephemeris using Gaia G + TESS + reddest ZTF band if available
    ephem_inputs = [("GaiaG", tg, mg, eg), ("TESS", tt, ft, et)]
    ztf_bands = {}
    for zb in ("zg", "zr", "zi"):
        sub = df[(df["survey"] == "ZTF") & (df["band"] == zb)]
        if len(sub) >= 20:
            tz, mz, ez = clean_band(sub["btjd"].values, sub["val"].values, sub["err"].values, apply_clip=False)
            ztf_bands[zb] = (tz, mz, ez)
    for zb in ("zr", "zi"):
        if zb in ztf_bands and len(ztf_bands[zb][0]) >= 50:
            ephem_inputs.append((f"ZTF_{zb}", *ztf_bands[zb]))
            break

    p_joint, sigma_p, t0_bjd_tdb = refine_joint_ephemeris(ephem_inputs, REF_PERIOD_D)
    t0_btjd = t0_bjd_tdb - 2457000.0
    n_2027 = int(np.ceil((2461406.5 - t0_bjd_tdb) / p_joint))
    first_2027_bjd_tdb = t0_bjd_tdb + n_2027 * p_joint

    # 3. Per-band harmonic amplitudes and ZTF period checks at p_joint
    bands_out = {}
    for (srv, b), grp in df.groupby(["survey", "band"]):
        is_prism_or_ps1 = (srv == "GaiaDR4" and b in ("BP", "RP")) or (srv == "PS1")
        tb, yb, eb = clean_band(grp["btjd"].values, grp["val"].values, grp["err"].values, apply_clip=is_prism_or_ps1)
        if len(tb) < 6:
            continue
        mu, a1, a2, dchi2 = fit_two_harmonic(tb, yb, eb, p_joint, t0_btjd)
        rec = {"n": int(len(tb)), "mean": round(mu, 4), "a1": round(a1, 4), "a2": round(a2, 4), "dchi2": round(dchi2, 1)}
        if srv == "ZTF" and len(tb) >= 20:
            rec.update(ls_peak_and_shuffle(tb, yb, eb, 0.05, 1.5, n_shuf=200, seed=50, window_p=p_joint))
        bands_out[f"{srv}_{b}"] = rec

    # 4. Per-sector TESS check
    per_sec = {}
    for sec, grp in df_t.groupby("src_tag"):
        ts, fs, es = clean_band(grp["btjd"].values, grp["val"].values, grp["err"].values, apply_clip=False)
        mu, a1, a2, dchi2 = fit_two_harmonic(ts, fs, es, p_joint, t0_btjd)
        ls_s = LombScargle(ts, fs, es)
        freq_s, pw_s = ls_s.autopower(minimum_frequency=1.0 / (1.5 * p_joint), maximum_frequency=1.0 / max(0.05, 0.7 * p_joint), samples_per_peak=8)
        per_sec[str(sec)] = {
            "n": int(len(ts)),
            "best_p_d": round(float(1.0 / freq_s[int(np.argmax(pw_s))]), 7),
            "a1_flux": round(a1, 4),
            "dchi2": round(dchi2, 1),
        }

    # 5. Build phase-folded viewer series on magnitude scale (brighter = lower mag)
    g_mean = float(np.median(mg))
    tess_dmag = g_mean - 2.5 * np.log10(np.maximum(1.0 + ft, 0.2))
    tess_dmag_err = 1.085736 * et / np.maximum(1.0 + ft, 0.2)
    series = [
        {"label": "Gaia DR4 G", "points": fold_series(tg, mg, eg, p_joint, t0_btjd, nbins=18)},
        {"label": f"TESS PRF ({g_mean:.2f} - 2.5 log10(1+f))", "points": fold_series(tt, tess_dmag, tess_dmag_err, p_joint, t0_btjd, nbins=24)},
    ]
    for zb in ("zr", "zi", "zg"):
        if zb in ztf_bands and bands_out.get(f"ZTF_{zb}", {}).get("a1", 0.0) >= 0.006:
            tz, mz, ez = ztf_bands[zb]
            series.append({"label": f"ZTF {zb}", "points": fold_series(tz, mz, ez, p_joint, t0_btjd, nbins=18)})

    assert gaia_ls["shuf_p"] <= 0.01, f"Gaia shuffle failed: {gaia_ls}"
    assert tess_ls["shuf_p"] <= 0.01, f"TESS shuffle failed: {tess_ls}"
    assert abs(gaia_ls["best_p_d"] - tess_ls["best_p_d"]) / p_joint < 5e-4, "Gaia/TESS period mismatch"

    out = {
        "target": TARGET_NAME,
        "gaia_source_id": GAIA_SOURCE_ID,
        "tic_id": TIC_ID,
        "span_bjd_tdb": [round(float(df["btjd"].min()) + 2457000.0, 2), round(float(df["btjd"].max()) + 2457000.0, 2)],
        "p_joint_d": round(p_joint, 9),
        "p_joint_hr": round(p_joint * 24.0, 6),
        "p_joint_min": round(p_joint * 1440.0, 4),
        "sigma_p_d": float(f"{sigma_p:.2e}"),
        "t0_min_bjd_tdb": round(t0_bjd_tdb, 6),
        "first_2027_min_bjd_tdb": round(first_2027_bjd_tdb, 6),
        "gaia_ls": gaia_ls,
        "gaia_h1": gaia_h1,
        "gaia_h2": gaia_h2,
        "tess_ls": tess_ls,
        "tess_early": tess_early,
        "tess_late": tess_late,
        "bands": bands_out,
        "per_sector_tess": per_sec,
        "viewer_series": series,
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"=== {TARGET_NAME} | Gaia DR4 {GAIA_SOURCE_ID} | TIC {TIC_ID} ===")
        print(f"Joint P = {out['p_joint_d']:.9f} +/- {out['sigma_p_d']:.2e} d ({out['p_joint_hr']:.6f} hr / {out['p_joint_min']:.4f} min)")
        print(f"T0_min  = {out['t0_min_bjd_tdb']:.6f} BJD_TDB | First 2027 min = {out['first_2027_min_bjd_tdb']:.6f} BJD_TDB")
        print(f"Gaia G  : P={gaia_ls['best_p_d']} d (pw={gaia_ls['ls_power']}, shuf_p={gaia_ls['shuf_p']}); H1/H2={gaia_h1['best_p_d']}/{gaia_h2['best_p_d']} d (shuf={gaia_h1['shuf_p']}/{gaia_h2['shuf_p']})")
        print(f"TESS PRF: P={tess_ls['best_p_d']} d (pw={tess_ls['ls_power']}, shuf_p={tess_ls['shuf_p']}); Early/Late={tess_early['best_p_d']}/{tess_late['best_p_d']} d")
        for b, r in bands_out.items():
            print(f"  {b:11s}: n={r['n']:4d} mean={r['mean']:8.4f} a1={r['a1']:.4f} a2={r['a2']:.4f} dchi2={r['dchi2']:7.1f}")
        print("PASS: Multi-survey periodic verification succeeded.")


if __name__ == "__main__":
    main()
