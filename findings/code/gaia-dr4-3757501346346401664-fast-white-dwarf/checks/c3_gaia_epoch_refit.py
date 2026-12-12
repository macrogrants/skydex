"""C3: refit parallax and proper motion from Gaia DR4 per-transit astrometry.

Gaia DR4 publishes, for every source, the along-scan position of the star on
each CCD of each field-of-view transit (`epoch_astrometry`, served by DataLink).
The catalogue parallax and proper motion are a least-squares fit to those
numbers. This script downloads them and redoes the fit, so the headline
tangential velocity does not rest on the catalogue row alone.

Model per CCD observation (Gaia DR4 data model, table epoch_astrometry):
    w = (da + pmra*t) sin(theta) + (dd + pmdec*t) cos(theta) + parallax * f_w
        [+ dnu * colour_factor_al]
w = centroid_pos_al (mas, from the fixed reference point ra0/dec0),
theta = scan_pos_angle, f_w = parallax_factor_al, t = barycentric time in
Julian years from J2017.5. Weights: centroid_pos_error_al and
agis_source_excess_noise added in quadrature, as the data model prescribes.

Tests per star: (1) does the refit reproduce the catalogue; (2) bootstrap over
transits; (3) drop one calendar year at a time; (4) a robust fit that also uses
the CCD observations Gaia rejected; (5) a null where the parallax factors are
shuffled between transits, so no real parallax can survive.

Usage: python c3_gaia_epoch_refit.py <cache_dir> <out.json> [controls.json] [table.csv]
"""
import csv
import io
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import GAIA_TAP, K, TARGETS, cached, csv_rows, fnum, gaia_tap, http, write_json

DATALINK = "https://gea.esac.esa.int/data-server/data"
YEAR_NS = 365.25 * 86400.0 * 1e9
N_BOOT = 2000
N_NULL = 1000
RNG = np.random.default_rng(20261211)

CAT_COLS = ("source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,pseudocolour,"
            "parallax_pmra_corr,parallax_pmdec_corr,pmra_pmdec_corr,astrometric_params,ruwe,"
            "astrometric_excess_noise,astrometric_n_good_obs_al,visibility_periods_used,"
            "astrometric_matched_transits,unreliable_astrometry,tentative_parallax_bias,phot_g_mean_mag,"
            "phot_bp_mean_mag,phot_rp_mean_mag,phot_bp_mean_flux_over_error,phot_rp_mean_flux_over_error,"
            "phot_g_mean_flux_over_error,bp_rp,l,b,ipd_frac_multi_peak,astrometry_origin,phot_variable_flag")


def arr(cell, cast=float):
    """Parse a DataLink array cell such as '(1.0, NaN, 3.0)'."""
    out = []
    for tok in cell.strip().strip("()").split(","):
        tok = tok.strip()
        if cast is bool:
            out.append(tok.lower() == "true")
        elif tok in ("", "NaN", "null"):
            out.append(float("nan"))
        else:
            out.append(cast(tok))
    return out


def fetch_epochs(source_id, cache_dir):
    url = (f"{DATALINK}?ID=Gaia+DR4+{source_id}&RETRIEVAL_TYPE=EPOCH_ASTROMETRY"
           "&FORMAT=csv&RELEASE=Gaia+DR4")
    blob = cached(cache_dir, f"epoch_astrometry:{source_id}", lambda: http(url, timeout=180))
    text = blob.decode("utf-8", "replace")
    if not text.startswith("solution_id"):
        raise RuntimeError("no epoch astrometry returned: " + text[:100])
    return list(csv.DictReader(io.StringIO(text)))


def observations(rows):
    """One record per astrometric-field CCD observation (the sky-mapper CCD, index 0, is skipped)."""
    obs = []
    for r in rows:
        bary = fnum(r["obs_time_bary_corr"])
        f_w = fnum(r["parallax_factor_al"])
        if bary is None or f_w is None:
            continue
        t_ns = arr(r["obs_time_tcb"])
        theta = arr(r["scan_pos_angle"])
        w = arr(r["centroid_pos_al"])
        e = arr(r["centroid_pos_error_al"])
        used = arr(r["used_by_agis_al"], bool)
        cf = arr(r["colour_factor_al"])
        exc = fnum(r["agis_source_excess_noise"]) or 0.0
        for k in range(1, 10):
            if k >= len(w) or not all(math.isfinite(x) for x in (w[k], e[k], theta[k], t_ns[k])):
                continue
            if abs(w[k]) > 1e5 or e[k] > 1e4:  # documented gross outliers
                continue
            tau = (t_ns[k] + bary) / YEAR_NS - 7.5  # years from J2017.5 (TCB, barycentric)
            obs.append({"transit_id": r["transit_id"], "ccd": k, "tau": tau, "theta": theta[k], "w": w[k],
                        "err": e[k], "sig": math.hypot(e[k], exc), "f_w": f_w,
                        "cf": cf[k] if k < len(cf) and math.isfinite(cf[k]) else 0.0, "used": used[k]})
    return obs


def design(o, six):
    th = np.radians([x["theta"] for x in o])
    tau = np.array([x["tau"] for x in o])
    cols = [np.sin(th), np.cos(th), np.array([x["f_w"] for x in o]), tau * np.sin(th), tau * np.cos(th)]
    if six:
        cols.append(np.array([x["cf"] for x in o]))
    return np.column_stack(cols)


def wls(A, y, sig):
    w = 1.0 / sig
    Aw, yw = A * w[:, None], y * w
    cov = np.linalg.inv(Aw.T @ Aw)
    p = cov @ (Aw.T @ yw)
    res = y - A @ p
    chi2 = float(np.sum((res / sig) ** 2))
    return p, cov, chi2, res


def huber_fit(A, y, sig, k=2.0, iters=30):
    """Iteratively reweighted least squares with Huber weights; uses every finite observation."""
    s = sig.copy()
    p = None
    for _ in range(iters):
        p, cov, chi2, res = wls(A, y, s)
        z = np.abs(res / sig)
        s = sig * np.where(z > k, np.sqrt(z / k), 1.0)
    return p, cov, chi2, res


def fit_block(o, six):
    A = design(o, six)
    y = np.array([x["w"] for x in o])
    sig = np.array([x["sig"] for x in o])
    p, cov, chi2, res = wls(A, y, sig)
    err = np.sqrt(np.diag(cov))
    return {"parallax": p[2], "parallax_err": err[2], "pmra": p[3], "pmra_err": err[3], "pmdec": p[4],
            "pmdec_err": err[4], "dra_mas": p[0], "ddec_mas": p[1], "chi2": chi2, "dof": len(y) - len(p),
            "n_ccd_obs": len(y), "rms_mas": float(np.sqrt(np.mean(res ** 2))),
            "dnu": p[5] if six else None}


def by_transit(o):
    groups = {}
    for x in o:
        groups.setdefault(x["transit_id"], []).append(x)
    return list(groups.values())


def pct(a, qs=(2.5, 16, 50, 84, 97.5)):
    return [round(float(v), 3) for v in np.percentile(a, qs)]


def analyse(source_id, cat, cache_dir, table_rows=None, label=""):
    rows = fetch_epochs(source_id, cache_dir)
    allobs = observations(rows)
    used = [x for x in allobs if x["used"]]
    flags = {"n_transits_multipeak": sum(1 for r in rows if str(r.get("multipeak", "")).lower() == "true"),
             "n_transits_blended": sum(1 for r in rows if str(r.get("blended", "")).lower() == "true")}
    out = {"label": label, "transit_flags": flags, "n_transits_delivered": len(rows), "n_ccd_obs_finite": len(allobs),
           "n_ccd_obs_used_by_gaia": len(used), "n_transits_used": len(by_transit(used)),
           "time_span_yr": [round(min(x["tau"] for x in used) + 2017.5, 3),
                            round(max(x["tau"] for x in used) + 2017.5, 3)]}
    six = int(float(cat["astrometric_params"])) == 95
    out["catalogue"] = {k: (fnum(cat[k]) if fnum(cat[k]) is not None else cat[k]) for k in cat}
    out["catalogue_solution_type"] = "6-parameter (pseudocolour fitted)" if six else "5-parameter"
    f5, f6 = fit_block(used, False), fit_block(used, True)
    out["refit_5p"], out["refit_6p"] = f5, f6
    main = f6 if six else f5
    out["refit_matching_catalogue_model"] = "refit_6p" if six else "refit_5p"
    cp, ce = fnum(cat["parallax"]), fnum(cat["parallax_error"])
    out["refit_minus_catalogue"] = {
        "parallax_mas": round(main["parallax"] - cp, 4),
        "parallax_in_catalogue_sigma": round((main["parallax"] - cp) / ce, 3),
        "pmra_masyr": round(main["pmra"] - fnum(cat["pmra"]), 4),
        "pmdec_masyr": round(main["pmdec"] - fnum(cat["pmdec"]), 4),
        "parallax_err_ratio": round(main["parallax_err"] / ce, 3)}

    # (2) bootstrap over transits (CCD observations inside a transit are not independent)
    groups = by_transit(used)
    boots = []
    for _ in range(N_BOOT):
        pick = RNG.integers(0, len(groups), len(groups))
        o = [x for i in pick for x in groups[i]]
        try:
            b = fit_block(o, six)
        except np.linalg.LinAlgError:
            continue
        boots.append((b["parallax"], b["pmra"], b["pmdec"]))
    boots = np.array(boots)
    ok = boots[:, 0] > 0
    vt = K * np.hypot(boots[ok, 1], boots[ok, 2]) / boots[ok, 0]
    out["bootstrap"] = {"n": int(len(boots)), "parallax_pct_2.5_16_50_84_97.5": pct(boots[:, 0]),
                        "parallax_sd": round(float(np.std(boots[:, 0])), 3),
                        "pmra_sd": round(float(np.std(boots[:, 1])), 3),
                        "pmdec_sd": round(float(np.std(boots[:, 2])), 3),
                        "frac_parallax_not_positive": round(float(np.mean(~ok)), 4),
                        "vtan_kms_pct_2.5_16_50_84_97.5": pct(vt),
                        "frac_vtan_above_200": round(float(np.mean(vt > 200.0)), 4),
                        "frac_vtan_above_150": round(float(np.mean(vt > 150.0)), 4)}

    # (3) drop one calendar year at a time
    jk = {}
    for yr in sorted({int(math.floor(x["tau"] + 2017.5)) for x in used}):
        o = [x for x in used if int(math.floor(x["tau"] + 2017.5)) != yr]
        try:
            j = fit_block(o, six)
            jk[str(yr)] = {"parallax": round(j["parallax"], 3), "parallax_err": round(j["parallax_err"], 3),
                           "pmra": round(j["pmra"], 3), "pmdec": round(j["pmdec"], 3),
                           "n_dropped": len(used) - len(o)}
        except np.linalg.LinAlgError:
            jk[str(yr)] = "singular"
    out["drop_one_year"] = jk
    vals = [v["parallax"] for v in jk.values() if isinstance(v, dict)]
    out["drop_one_year_parallax_range"] = [min(vals), max(vals)]
    out["drop_one_year_max_shift_in_sigma"] = round(
        max(abs(v - main["parallax"]) for v in vals) / main["parallax_err"], 2)

    # (4) robust fit on every finite CCD observation, including those Gaia rejected
    A = design(allobs, six)
    p, cov, chi2, res = huber_fit(A, np.array([x["w"] for x in allobs]), np.array([x["sig"] for x in allobs]))
    out["robust_all_obs"] = {"parallax": round(float(p[2]), 3), "pmra": round(float(p[3]), 3),
                             "pmdec": round(float(p[4]), 3), "n_ccd_obs": len(allobs)}

    # (5) null: shuffle the parallax factors between transits
    nulls = []
    fw_by_group = [g[0]["f_w"] for g in groups]
    for _ in range(N_NULL):
        perm = RNG.permutation(len(groups))
        o = [dict(x, f_w=fw_by_group[perm[i]]) for i, g in enumerate(groups) for x in g]
        nulls.append(fit_block(o, six)["parallax"])
    nulls = np.array(nulls)
    out["shuffled_parallax_factor_null"] = {
        "n": N_NULL, "null_parallax_sd": round(float(np.std(nulls)), 3),
        "null_abs_max": round(float(np.max(np.abs(nulls))), 3),
        "n_null_reaching_fit": int(np.sum(np.abs(nulls) >= abs(main["parallax"]))),
        "p_value_upper": round((int(np.sum(np.abs(nulls) >= abs(main["parallax"]))) + 1) / (N_NULL + 1), 5)}

    for key in ("refit_5p", "refit_6p"):
        out[key] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[key].items()}
    if table_rows is not None:
        for x in allobs:
            table_rows.append([source_id, x["transit_id"], x["ccd"], f"{x['tau'] + 2017.5:.6f}",
                               f"{x['theta']:.5f}", f"{x['w']:.4f}", f"{x['err']:.4f}", f"{x['sig']:.4f}",
                               f"{x['f_w']:.6f}", int(x["used"])])
    return out


def main():
    cache_dir, out_path = sys.argv[1], sys.argv[2]
    controls = json.load(open(sys.argv[3]))["controls"] if len(sys.argv) > 3 and sys.argv[3] != "-" else []
    table_path = sys.argv[4] if len(sys.argv) > 4 else None
    todo = [(n, i, "target") for n, i in TARGETS] + [(c["name"], int(c["source_id"]), c["role"]) for c in controls]
    ids = ",".join(str(i) for _, i, _ in todo)
    cat = {int(r["source_id"]): r for r in csv_rows(gaia_tap(
        f"SELECT {CAT_COLS} FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", cache_dir))}
    result = {"service": {"catalogue": GAIA_TAP, "epochs": DATALINK, "release": "Gaia DR4",
                          "retrieval_type": "EPOCH_ASTROMETRY"},
              "n_bootstrap": N_BOOT, "n_null": N_NULL, "stars": {}}
    table_rows = [] if table_path else None
    for name, sid, role in todo:
        try:
            if sid not in cat:
                raise RuntimeError("source not in gaiadr4.gaia_source")
            r = analyse(sid, cat[sid], cache_dir, table_rows if role == "target" else None, name)
            r["role"] = role
            result["stars"][str(sid)] = r
            m = r[r["refit_matching_catalogue_model"]]
            print(f"{name:28s} {sid} cat plx {fnum(cat[sid]['parallax']):7.3f}+-{fnum(cat[sid]['parallax_error']):.3f}"
                  f"  refit {m['parallax']:7.3f}+-{m['parallax_err']:.3f}  boot sd {r['bootstrap']['parallax_sd']:.3f}"
                  f"  jk {r['drop_one_year_parallax_range']}  null p<={r['shuffled_parallax_factor_null']['p_value_upper']}")
        except Exception as e:
            result["stars"][str(sid)] = {"label": name, "role": role, "status": "not checked", "error": str(e)}
            print(name, sid, "NOT CHECKED:", e)
        write_json(out_path, result)
    if table_path:
        with open(table_path, "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["source_id", "transit_id", "ccd_af", "epoch_jyr_tcb", "scan_pos_angle_deg",
                         "centroid_pos_al_mas", "centroid_pos_error_al_mas", "sigma_used_mas",
                         "parallax_factor_al", "used_by_gaia"])
            wr.writerows(table_rows)


if __name__ == "__main__":
    main()
