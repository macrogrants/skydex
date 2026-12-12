"""Measure one target in TESS pixels and run the controls (checks C3, C4, C5).

Follows PROTOCOL.md. For one Gaia DR4 source it:
  - builds the target light curve from the TESSCut pixel stacks, sector by sector;
  - runs the period search and the period-match test against the Gaia period;
  - maps which pixel carries the signal;
  - runs the same code blind on the known VSX variables in the cutout;
  - runs the same test on brightness-matched comparison stars (chance rate);
  - writes <out_dir>/tess_<id>.json and <lc_dir>/<id>.csv (30-minute bins).

Usage:
  uv run --no-project --with numpy --with astropy python -I checks/tess_measure.py \
      <gaia_dr4_id> checks/targets.json checks/field_stars.json <cache_dir> checks lightcurves
"""
import glob
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tesslib as T  # noqa: E402

POSITIVE_TYPES = {"EA", "EB", "EW", "ELL", "E", "DSCT", "RRAB", "RRC"}
EDGE = 3            # pixels from the cutout edge
MAX_COMP = 40


def vsx_types(s):
    return {p.strip().rstrip(":") for p in (s or "").replace("/", "|").replace("+", "|").split("|")}


def to_float(s):
    try:
        return float(str(s).strip().rstrip(":"))
    except (TypeError, ValueError):
        return None


def lcs_for(cuts, ra, dec):
    """One light curve per usable sector for a sky position, plus its pixel positions."""
    out, pix = [], {}
    for c in cuts:
        x, y = T.pixel_of(c, ra, dec)
        ny, nx = c["sub"].shape[1:]
        pix[c["sector"]] = (x, y)
        if not (EDGE <= x < nx - EDGE and EDGE <= y < ny - EDGE):
            continue
        lc = T.aperture_lc(c, x, y)
        if lc is not None:
            out.append(lc)
    return out, pix


def star_summary(res):
    keep = ("tess_peak_freq_c_per_d", "tess_peak_period_d", "peak_power", "tolerance_c_per_d",
            "catalogue_period_d", "in_band", "harmonic_matched", "shuffle_max_power", "shuffle_p",
            "beats_all_shuffles", "match", "n_sectors")
    return {k: res[k] for k in keep if k in res}


def main():
    gid, targets_path, field_path, cache, out_dir, lc_dir = sys.argv[1:7]
    targets = json.load(open(targets_path, encoding="utf-8"))
    tgt = targets[gid]
    field = json.load(open(field_path, encoding="utf-8"))["fields"][gid]
    period = tgt["period_d"]
    all_periods = {g: t["period_d"] for g, t in targets.items()}

    cuts, sector_log = [], {}
    for path in sorted(glob.glob(os.path.join(cache, gid, "s*.fits"))):
        sec = int(os.path.basename(path)[1:5])
        c = T.load_cutout(path)
        if c is None:
            sector_log[sec] = "not usable: position off the live detector area or too few good cadences"
            continue
        T.subtract_background(c)
        cuts.append(c)
        sector_log[sec] = f"used: {c['n_good']} of {c['n_all']} cadences pass the quality flag, cadence {c['cadence_s']:.0f} s"
    out = {"gaia_dr4_source_id": gid, "claim": tgt["claim"], "catalogue_period_d": period,
           "catalogue_period_err_d": tgt["period_err_d"], "period_source": tgt["period_source"],
           "sectors": sector_log, "freq_grid_c_per_d": [T.F_MIN, T.F_MAX, T.F_STEP]}

    # ---------------- target ----------------
    lcs, pix = lcs_for(cuts, tgt["ra"], tgt["dec"])
    res, power = T.match_test(lcs, period, seed=1, null=T.shuffle_null(lcs, seed=1))
    out["target"] = star_summary(res)
    top = np.argsort(power)[::-1]
    peaks, used = [], []
    for i in top:                                    # five highest separated peaks
        if all(abs(T.FREQ[i] - u) > 0.05 for u in used):
            used.append(T.FREQ[i])
            peaks.append({"freq_c_per_d": round(float(T.FREQ[i]), 4), "period_d": round(1 / float(T.FREQ[i]), 5),
                          "power": round(float(power[i]), 4), "ratio_to_catalogue_period": round(1 / float(T.FREQ[i]) / period, 4)})
        if len(peaks) == 5:
            break
    out["target"]["top_peaks"] = peaks
    out["target"]["power_at_1_over_P"] = float(np.interp(1 / period, T.FREQ, power)) if period <= 5 else None
    out["target"]["power_at_2_over_P"] = float(np.interp(2 / period, T.FREQ, power)) if period <= 10 else None

    # per-sector peak near the matched (or dominant) frequency, and harmonic amplitudes at the Gaia period
    k = res["harmonic_matched"]
    f_sig = (k / period) if k else res["tess_peak_freq_c_per_d"]
    per_sector = []
    for lc in lcs:
        p1 = T.mean_power([lc])
        f1, pw1 = T.peak_of(p1)
        win = np.abs(T.FREQ - f_sig) <= 3 * res["tolerance_c_per_d"]
        fine = np.linspace(f_sig - 3 * res["tolerance_c_per_d"], f_sig + 3 * res["tolerance_c_per_d"], 1201)
        from astropy.timeseries import LombScargle
        pf = LombScargle(lc["t"], lc["y"]).power(fine)
        row = {"sector": lc["sector"], "n_points": len(lc["t"]), "t_mid_btjd": float(lc["t"].mean()),
               "span_d": lc["span_d"], "aperture_level_e_per_s": lc["level_e_per_s"],
               "rms_rel": float(lc["y"].std()),
               "strongest_peak_period_d": 1 / f1, "strongest_peak_power": pw1,
               "peak_near_signal_freq_c_per_d": float(fine[np.argmax(pf)]),
               "peak_near_signal_power": float(pf.max()), "window_has_grid_points": int(win.sum())}
        if period <= 5:
            coef, err, sig = T.harmonic_fit(lc, 1 / period, lc["t"].mean())
            for h in (1, 2, 3):
                a, b = coef[2 * h - 1], coef[2 * h]
                row[f"amp_{h}f_ppt"] = 1e3 * math.hypot(a, b)
                row[f"amp_{h}f_err_ppt"] = 1e3 * math.hypot(err[2 * h - 1], err[2 * h]) / math.sqrt(2)
            row["resid_rms_ppt"] = 1e3 * sig
        per_sector.append(row)
    out["target"]["per_sector"] = per_sector
    fs = np.array([r["peak_near_signal_freq_c_per_d"] for r in per_sector])
    out["target"]["signal_freq_mean_c_per_d"] = float(fs.mean())
    out["target"]["signal_freq_sector_scatter_c_per_d"] = float(fs.std(ddof=1)) if len(fs) > 1 else None

    # random-period version of the chance rate
    rng = np.random.default_rng(7)
    rand_p = np.exp(rng.uniform(np.log(0.083), np.log(10.0), 10000))
    hits = sum(T.freq_match(res["tess_peak_freq_c_per_d"], p, res["tolerance_c_per_d"]) is not None for p in rand_p)
    out["random_period_test"] = {"n_random_periods": 10000, "range_d": [0.083, 10.0],
                                 "n_matching_target_peak": int(hits), "fraction": hits / 10000}

    # ---------------- which pixel varies ----------------
    stars = field["gaia"]
    loc_rows, cents = [], []
    for c in cuts:
        x, y = pix[c["sector"]]
        parts = T.chunks_of(c, 4) if len(cuts) < 3 else [c]
        for j, part in enumerate(parts):
            vi = T.variability_image(part, x, y, f_sig)
            cx, cy = vi["centroid_xy"]
            cents.append((cx - x, cy - y))
            loc_rows.append({"sector": c["sector"], "chunk": j if len(parts) > 1 else None,
                             "target_xy": [round(x, 3), round(y, 3)], "centroid_xy": [round(cx, 3), round(cy, 3)],
                             "peak_pixel_xy": list(vi["peak_pixel_xy"]),
                             "offset_pix": [round(cx - x, 3), round(cy - y, 3)],
                             "peak_snr": round(vi["peak_snr"], 1),
                             "aperture_amp_e_per_s": round(vi["aperture_amp_e_per_s"], 3)})
    cents = np.array(cents)
    mean_off = cents.mean(axis=0)
    sem = cents.std(axis=0, ddof=1) / math.sqrt(len(cents)) if len(cents) > 1 else np.array([np.nan, np.nan])
    off = float(np.hypot(*mean_off))
    off_err = float(np.hypot(*sem))
    radius = max(3 * off_err, 0.5) if np.isfinite(off_err) else 0.5
    c0 = cuts[0]
    xs, ys = c0["wcs"].all_world2pix(np.array([[s["ra"], s["dec"]] for s in stars]), 0).T
    tx, ty = pix[c0["sector"]]
    near = []
    for s, x, y in zip(stars, xs, ys):
        d_c = math.hypot(x - (tx + mean_off[0]), y - (ty + mean_off[1]))
        if d_c <= 2.0 and s["source_id"] != gid:
            near.append({"source_id": s["source_id"], "g": round(s["g"], 2),
                         "sep_from_target_arcsec": round(math.hypot(x - tx, y - ty) * T.PIX_ARCSEC, 1),
                         "sep_from_centroid_pix": round(d_c, 2), "inside_unresolved_radius": bool(d_c <= radius)})
    tgt_star = next(s for s in stars if s["source_id"] == gid)
    out["localisation"] = {
        "signal_freq_c_per_d": f_sig, "rows": loc_rows,
        "mean_offset_pix": [round(float(mean_off[0]), 3), round(float(mean_off[1]), 3)],
        "offset_pix": round(off, 3), "offset_err_pix": round(off_err, 3),
        "offset_arcsec": round(off * T.PIX_ARCSEC, 1), "offset_err_arcsec": round(off_err * T.PIX_ARCSEC, 1),
        "on_target_radius_pix": round(radius, 3),
        "localised": bool(np.isfinite(off_err) and off_err <= 1.0),   # scatter small enough to say anything
        "on_target": bool(off <= radius and np.isfinite(off_err) and off_err <= 1.0),
        "target_g": round(tgt_star["g"], 3),
        "gaia_stars_within_2_pix_of_centroid": sorted(near, key=lambda r: r["sep_from_centroid_pix"]),
        "target_share_of_aperture_light": round(T.target_fraction(stars, gid, xs, ys), 3)}

    # ---------------- known positives (VSX), run blind ----------------
    ny, nx = c0["sub"].shape[1:]
    positives, pos_ids = [], set()
    for v in field["vsx"]:
        p = to_float(v["period"])
        if not (vsx_types(v["type"]) & POSITIVE_TYPES) or p is None or not (0.083 <= p <= 5.0):
            continue
        if math.hypot((v["ra"] - tgt["ra"]) * math.cos(math.radians(tgt["dec"])), v["dec"] - tgt["dec"]) * 3600 < 10:
            continue                                  # the target's own VSX entry is not a control
        x, y = T.pixel_of(c0, v["ra"], v["dec"])
        if not (EDGE <= x < nx - EDGE and EDGE <= y < ny - EDGE):
            continue
        vl, _ = lcs_for(cuts, v["ra"], v["dec"])
        rec = {"name": v["name"], "type": v["type"], "vsx_period_d": p, "max": v["max"], "min": v["min"]}
        if not vl:
            rec["result"] = "no usable light curve"
        else:
            r, _ = T.match_test(vl, p, seed=2)
            rec.update(star_summary(r))
        positives.append(rec)
        # remember nearby Gaia stars so that a known variable is not used as a comparison star
        for s, sx, sy in zip(stars, xs, ys):
            if math.hypot(sx - x, sy - y) < 1.0:
                pos_ids.add(s["source_id"])
    out["positives"] = {"rule": "VSX types EA/EB/EW/ELL/E/DSCT/RRAB/RRC, period 0.083-5 d, >=3 px from edge",
                        "n": len(positives), "n_recovered": sum(1 for r in positives if r.get("match")),
                        "stars": positives}

    # ---------------- comparison stars ----------------
    t_rp = tgt_star["rp"] if tgt_star["rp"] is not None else tgt_star["g"]
    cands = []
    for s, x, y in zip(stars, xs, ys):
        if s["source_id"] == gid or s["source_id"] in pos_ids or s["rp"] is None:
            continue
        if abs(s["rp"] - t_rp) > 1.0 or math.hypot(x - tx, y - ty) < 4:
            continue
        if not (EDGE <= x < nx - EDGE and EDGE <= y < ny - EDGE):
            continue
        cands.append((abs(s["rp"] - t_rp), s))
    cands.sort(key=lambda r: r[0])
    comps = []
    for _, s in cands[:MAX_COMP]:
        cl, _ = lcs_for(cuts, s["ra"], s["dec"])
        if not cl:
            continue
        pw = T.mean_power(cl)
        f1, p1 = T.peak_of(pw)
        tol = T.tolerance(cl)
        rec = {"source_id": s["source_id"], "rp": round(s["rp"], 2), "n_sectors": len(cl),
               "tess_peak_period_d": 1 / f1, "tess_peak_freq_c_per_d": f1, "peak_power": p1,
               "freq_match_by_target": {g: T.freq_match(f1, p, tol) for g, p in all_periods.items() if p <= 5}}
        if any(v is not None for v in rec["freq_match_by_target"].values()):
            null = T.shuffle_null(cl, seed=3)
            rec["beats_all_shuffles"] = bool(p1 > null.max())
        rec["match_own_target_period"] = bool(rec["freq_match_by_target"].get(gid) is not None
                                              and rec.get("beats_all_shuffles", False))
        comps.append(rec)
    out["comparison_stars"] = {
        "rule": "Gaia DR4 stars in the cutout within 1.0 mag in G_RP, >=4 px from target, >=3 px from edge, not a VSX positive; up to 40 closest in brightness",
        "n_available": len(cands), "n_tested": len(comps),
        "n_matching_target_period": sum(1 for r in comps if r["match_own_target_period"]),
        "stars": comps}

    json.dump(out, open(os.path.join(out_dir, f"tess_{gid}.json"), "w", encoding="utf-8"), indent=1)

    # light curve file: 30-minute bins
    with open(os.path.join(lc_dir, f"{gid}.csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("btjd,rel_flux,rel_flux_err,sector\n")
        for lc in lcs:
            tb, yb, eb = T.bin_series(lc["t"], lc["y"], lc["e"], 1800 / 86400)
            for a, b, c_ in zip(tb, yb, eb):
                f.write(f"{a:.5f},{b:.6f},{c_:.6f},{lc['sector']}\n")

    t = out["target"]
    print(json.dumps({"id": gid, "sectors": sector_log, "peak_period_d": t["tess_peak_period_d"],
                      "harmonic": t["harmonic_matched"], "match": t["match"], "shuffle_p": t.get("shuffle_p"),
                      "top_peaks": t["top_peaks"], "loc": {k_: out["localisation"][k_] for k_ in
                      ("offset_arcsec", "offset_err_arcsec", "localised", "on_target", "target_share_of_aperture_light")},
                      "positives": [out["positives"]["n_recovered"], out["positives"]["n"]],
                      "comparison": [out["comparison_stars"]["n_matching_target_period"], out["comparison_stars"]["n_tested"],
                                     out["comparison_stars"]["n_available"]],
                      "random_period_fraction": out["random_period_test"]["fraction"]}, indent=1))


if __name__ == "__main__":
    main()
