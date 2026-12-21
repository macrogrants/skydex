#!/usr/bin/env python3
"""Standalone pure-NumPy verifier for the Gaia DR4 vari_microlensing negative-theta_E sign-flip analysis.

Runs strictly offline under `python3 -I` with zero dependencies beyond the Python standard library and NumPy.
Reads `data_bundle.json` in the same directory and regenerates `results.json`.
"""
import json
import math
import pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BUNDLE_PATH = HERE / "data_bundle.json"
OUT_PATH = HERE / "results.json"


def wls(X: np.ndarray, y: np.ndarray, sig: np.ndarray):
    w = 1.0 / (sig * sig)
    XtW = X.T * w
    cov = np.linalg.pinv(XtW @ X)
    beta = cov @ (XtW @ y)
    resid = y - X @ beta
    chi2 = float(np.sum((resid / sig) ** 2))
    return beta, cov, chi2, resid


def two_sided_z_from_p(p: float) -> float:
    """Exact two-sided Gaussian equivalent sigma = Phi^-1(1 - p/2) via Acklam's rational approximation."""
    if p <= 0.0:
        return 38.0
    if p >= 1.0:
        return 0.0
    q_tail = 0.5 * p
    # Exact high-precision inverse normal CDF for upper/lower tail probability q_tail in (0, 0.5]
    if q_tail < 1e-300:
        return 37.1
    # Use asymptotic expansion for very small tails, Acklam rational for moderate tails, then 2 Halley steps
    if q_tail < 0.02425:
        q = math.sqrt(-2.0 * math.log(q_tail))
        c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
             -2.549732539343734e+00,  4.374664141464968e+00,  2.938163982698783e+00)
        d = ( 7.784695709041462e-03,  3.224671290700398e-01,  2.445134137142996e+00,
              3.754408661907416e+00)
        z = (((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1.0)
        z = abs(z)
    else:
        q = q_tail - 0.5
        r = q * q
        a = (-3.969683028665376e+01,  2.209460984245205e+02, -2.759285104469687e+02,
              1.383577518672690e+02, -3.066479806614716e+01,  2.506628277459239e+00)
        b = (-5.447609879822406e+01,  1.615858368580409e+02, -1.556989798598866e+02,
              6.680131188771972e+01, -1.328068155288572e+01)
        z = abs((((((a[0]*r + a[1])*r + a[2])*r + a[3])*r + a[4])*r + a[5])*q / (((((b[0]*r + b[1])*r + b[2])*r + b[3])*r + b[4])*r + 1.0))
    # One Newton polish step using math.erfc (exact in Python stdlib)
    for _ in range(2):
        err = 0.5 * math.erfc(z / math.sqrt(2.0)) - q_tail
        pdf = math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)
        if pdf > 0:
            z = max(0.0, z + err / pdf)
    return float(z)


def exact_2dof_and_F_sigma(dchi2: float, chi2_full: float, dof_full: int) -> dict:
    """Exact 2-dof chi2_2 and exact finite-sample F(2, dof_full) significances.

    For 2 numerator dof, the survival functions have exact elementary closed forms:
      P(chi2_2 >= dchi2) = exp(-dchi2 / 2)
      P(F_{2, nu} >= f)  = (1 + 2*f / nu)^(-nu / 2), where f = (dchi2 / 2) / (chi2_full / nu).
    """
    dchi2 = max(0.0, float(dchi2))
    p_chi2 = math.exp(-0.5 * dchi2)
    z_chi2 = two_sided_z_from_p(p_chi2)
    z_chi2_bonf2 = two_sided_z_from_p(min(1.0, 2.0 * p_chi2))

    nu = max(1, int(dof_full))
    rchi2 = max(1e-12, float(chi2_full) / nu)
    f_stat = (0.5 * dchi2) / rchi2
    p_F = (1.0 + (2.0 * f_stat) / nu) ** (-0.5 * nu)
    z_F = two_sided_z_from_p(p_F)
    z_F_bonf2 = two_sided_z_from_p(min(1.0, 2.0 * p_F))
    return {
        "chi2_2_sigma": round(z_chi2, 2),
        "chi2_2_bonf2_sigma": round(z_chi2_bonf2, 2),
        "F_stat": round(f_stat, 2),
        "F_sigma": round(z_F, 2),
        "F_bonf2_sigma": round(z_F_bonf2, 2),
    }


def collapse_daily(tr_rows: np.ndarray, t0_dr4: float, gap_days: float = 0.5) -> np.ndarray:
    """Gap-based daily clustering (dt < 0.5 d) so same-day FOV1/FOV2 pairs straddling noon never split."""
    order = np.argsort(tr_rows[:, 0])
    srows = tr_rows[order]
    clusters = [[srows[0]]]
    for row in srows[1:]:
        if float(row[0] - clusters[-1][-1][0]) < gap_days:
            clusters[-1].append(row)
        else:
            clusters.append([row])
    daily = []
    for cl in clusters:
        arr = np.asarray(cl, dtype=np.float64)
        w = 1.0 / (arr[:, 2] ** 2)
        tm = float(np.sum(w * arr[:, 0]) / np.sum(w))
        pm = float(np.sum(w * arr[:, 1]) / np.sum(w))
        em = float(1.0 / math.sqrt(float(np.sum(w))))
        psi_m = float(math.atan2(float(np.mean(np.sin(arr[:, 3]))), float(np.mean(np.cos(arr[:, 3])))))
        pf_m = float(np.mean(arr[:, 4]))
        daily.append((tm, (tm - t0_dr4) / 365.25, pm, em, psi_m, pf_m, len(arr)))
    return np.asarray(daily, dtype=np.float64)


def build_design_base(arr: np.ndarray, harmonics: tuple[int, ...] = ()) -> np.ndarray:
    dt, psi, pf = arr[:, 1], arr[:, 4], arr[:, 5]
    sp, cp = np.sin(psi), np.cos(psi)
    cols = [sp, cp, dt * sp, dt * cp, pf]
    for m in harmonics:
        cols.append(np.cos(m * psi))
        cols.append(np.sin(m * psi))
    return np.column_stack(cols)


def fit_2d_and_1d(arr: np.ndarray, t0: float, tE: float, u0: float, piN: float, piE: float, harmonics: tuple[int, ...] = ()):
    t, y, sig, psi = arr[:, 0], arr[:, 2], arr[:, 3], arr[:, 4]
    sp, cp = np.sin(psi), np.cos(psi)
    X0 = build_design_base(arr, harmonics=harmonics)
    _, _, c0, _ = wls(X0, y, sig)
    u_par = (t - t0) / tE

    best = None
    for sgn in (+1, -1):
        u_perp = sgn * u0
        denom = u_par * u_par + u_perp * u_perp + 2.0
        c_cos = (-u_par * cp - u_perp * sp) / denom
        c_sin = (-u_par * sp + u_perp * cp) / denom
        X2 = np.column_stack([X0, c_cos, c_sin])
        beta, cov, c2, resid = wls(X2, y, sig)
        tc, ts = float(beta[-2]), float(beta[-1])
        thE = float(math.hypot(tc, ts))
        var_thE = (tc * tc * cov[-2, -2] + ts * ts * cov[-1, -1] + 2.0 * tc * ts * cov[-2, -1]) / max(thE * thE, 1e-12)
        thE_err = float(math.sqrt(max(var_thE, 1e-12)))
        phi_L = float(math.degrees(math.atan2(ts, tc)))
        dchi2 = c0 - c2
        if best is None or dchi2 > best["dchi2"]:
            dof = max(1, len(y) - X2.shape[1])
            sig_stats = exact_2dof_and_F_sigma(dchi2, c2, dof)
            best = {
                "thE": thE, "thE_err": thE_err, "wald_snr": thE / thE_err,
                "dchi2": dchi2, "c0": c0, "c2": c2, "dof": dof, "rchi2": c2 / dof,
                "phi_L": phi_L, "u0_sgn": sgn, "plx": float(beta[4]), "resid": resid,
                **sig_stats,
            }

    pi_mag = math.hypot(piN, piE)
    if pi_mag > 1e-9:
        phi_lock = math.atan2(piE, piN)
        lock_mode = "piE_dr4"
    else:
        phi_lock = 0.0
        lock_mode = "north_fallback"

    best_1d = None
    for sgn in (+1, -1):
        u_perp = sgn * u0
        denom = u_par * u_par + u_perp * u_perp + 2.0
        c_cos = (-u_par * cp - u_perp * sp) / denom
        c_sin = (-u_par * sp + u_perp * cp) / denom
        c_1d = math.cos(phi_lock) * c_cos + math.sin(phi_lock) * c_sin
        X1 = np.column_stack([X0, c_1d])
        b1, cov1, c1, _ = wls(X1, y, sig)
        th1 = float(b1[-1])
        e1 = float(math.sqrt(max(float(cov1[-1, -1]), 1e-12)))
        if best_1d is None or c1 < best_1d["c1"]:
            best_1d = {"thE_1d": th1, "err_1d": e1, "snr_1d": th1 / e1, "c1": c1, "dchi2_1d": c0 - c1, "mode": lock_mode}
    return best, best_1d


def analyze_event(ev: dict, t0_dr4: float, run_perm_and_blind: bool = False) -> dict:
    raw = np.asarray(ev["transits"], dtype=np.float64)
    tr_arr = np.column_stack([raw[:, 0], (raw[:, 0] - t0_dr4) / 365.25, raw[:, 1], raw[:, 2], raw[:, 3], raw[:, 4]])
    day_arr = collapse_daily(raw, t0_dr4, gap_days=0.5)

    t0, tE, u0 = float(ev["t0"]), float(ev["tE"]), float(ev["u0"])
    piN, piE = float(ev["piN"]), float(ev["piE"])

    tr_2d, tr_1d = fit_2d_and_1d(tr_arr, t0, tE, u0, piN, piE)
    day_2d, day_1d = fit_2d_and_1d(day_arr, t0, tE, u0, piN, piE)
    day_h6, _ = fit_2d_and_1d(day_arr, t0, tE, u0, piN, piE, harmonics=(2, 3, 5))
    day_h12, _ = fit_2d_and_1d(day_arr, t0, tE, u0, piN, piE, harmonics=(2, 3, 4, 5, 6, 7))

    # Peak/wing decomposition: days within |tau| <= 4 and |tau| <= 6, plus OOT 5p rchi2 (|tau| > 4)
    tau = (day_arr[:, 0] - t0) / tE
    n_day_4tE = int(np.sum(np.abs(tau) <= 4.0))
    n_day_6tE = int(np.sum(np.abs(tau) <= 6.0))
    oot_mask = np.abs(tau) > 4.0
    X5_oot = build_design_base(day_arr[oot_mask])
    _, _, c5_oot, _ = wls(X5_oot, day_arr[oot_mask, 2], day_arr[oot_mask, 3])
    oot_5p_rchi2 = c5_oot / max(1, int(np.sum(oot_mask)) - 5)
    # Wing-only 2D dchi2 (excluding |tau| <= 4)
    wing_2d, _ = fit_2d_and_1d(day_arr[oot_mask], t0, tE, u0, piN, piE)

    # Leave-One-Day-Out (LODO) jackknife on in-event days (|tau| <= 4)
    win_idx = np.where(np.abs(tau) <= 4.0)[0]
    lodo_min_dchi2 = day_2d["dchi2"]
    for wi in win_idx:
        sub = np.delete(day_arr, wi, axis=0)
        if len(sub) < 10:
            continue
        rsub, _ = fit_2d_and_1d(sub, t0, tE, u0, piN, piE)
        lodo_min_dchi2 = min(lodo_min_dchi2, rsub["dchi2"])
    lodo_retain = 100.0 * lodo_min_dchi2 / max(day_2d["dchi2"], 1e-6)

    if math.hypot(piN, piE) > 1e-9:
        phi_dr4 = float(math.degrees(math.atan2(piE, piN)))
        dphi = abs(((day_2d["phi_L"] - phi_dr4 + 180.0) % 360.0) - 180.0)
    else:
        phi_dr4 = None
        dphi = None

    perm_summary = None
    blind_t0 = None
    if run_perm_and_blind:
        t, y, sig, psi = day_arr[:, 0], day_arr[:, 2], day_arr[:, 3], day_arr[:, 4]
        sp, cp = np.sin(psi), np.cos(psi)
        X5 = build_design_base(day_arr)
        _, _, c5_obs, _ = wls(X5, y, sig)
        u_par = (t - t0) / tE
        X7s = []
        for sgn in (+1, -1):
            up = sgn * u0
            den = u_par * u_par + up * up + 2.0
            X7s.append(np.column_stack([X5, (-u_par * cp - up * sp) / den, (-u_par * sp + up * cp) / den]))
        z_res = (day_2d["resid"] / sig) * math.sqrt(len(y) / max(1, len(y) - 7))
        rng = np.random.default_rng(12345)
        w = 1.0 / (sig * sig)
        P5 = X5 @ np.linalg.pinv((X5.T * w) @ X5) @ (X5.T * w)
        P7s = [X7 @ np.linalg.pinv((X7.T * w) @ X7) @ (X7.T * w) for X7 in X7s]
        exceed = 0
        max_null = 0.0
        for _ in range(2000):
            ys = rng.permutation(z_res) * sig
            r0 = ys - P5 @ ys
            c0_s = float(np.sum((r0 / sig) ** 2))
            dc_s = 0.0
            for P7 in P7s:
                r7 = ys - P7 @ ys
                dc_s = max(dc_s, c0_s - float(np.sum((r7 / sig) ** 2)))
            if dc_s > max_null:
                max_null = dc_s
            if dc_s >= day_2d["dchi2"]:
                exceed += 1
        perm_summary = {
            "n_trials": 2000, "exceed": exceed,
            "p_upper": round((exceed + 1) / 2001.0, 6),
            "max_null_dchi2": round(max_null, 2),
        }
        t0_grid = np.linspace(float(t.min()) + 40.0, float(t.max()) - 40.0, 200)
        best_t, best_dc = float(t0), -1.0
        for tt in t0_grid:
            up_t = (t - tt) / tE
            dc_t = 0.0
            for sgn in (+1, -1):
                up = sgn * u0
                den = up_t * up_t + up * up + 2.0
                X7t = np.column_stack([X5, (-up_t * cp - up * sp) / den, (-up_t * sp + up * cp) / den])
                _, _, c7t, _ = wls(X7t, y, sig)
                dc_t = max(dc_t, c5_obs - c7t)
            if dc_t > best_dc:
                best_dc = dc_t
                best_t = float(tt)
        blind_t0 = {
            "t0_ast_days": round(best_t, 2),
            "dt0_days": round(best_t - t0, 2),
            "dt0_over_tE": round((best_t - t0) / tE, 3),
            "peak_dchi2": round(best_dc, 2),
        }

    return {
        "source_id": ev["source_id"],
        "g0": ev["g0"], "t0": t0, "tE": tE, "u0": u0,
        "esa_thE": ev["esa_thE"], "esa_thE_err": ev["esa_thE_err"],
        "esa_snr": round(ev["esa_thE"] / ev["esa_thE_err"], 2),
        "esa_chi2_dof": ev.get("esa_chi2_dof"),
        "n_tr": len(tr_arr), "n_day": len(day_arr),
        "n_day_4tE": n_day_4tE, "n_day_6tE": n_day_6tE,
        "oot_5p_rchi2": round(oot_5p_rchi2, 3),
        "wing_only_dchi2": round(wing_2d["dchi2"], 2),
        "wing_only_thE": round(wing_2d["thE"], 4),
        "wing_only_phi_L": round(wing_2d["phi_L"], 1),
        "n_mp": ev["n_mp"], "n_bl": ev["n_bl"],
        "sea_env_flag": ev.get("sea_env_flag", 0),
        "matched_mp_tr": ev.get("matched_mp_tr", 0),
        "ipd_gof": ev.get("ipd_gof"), "sig35": ev.get("sig35"),
        "n_nb_3as": ev.get("n_nb_3as"), "closest_sep_as": ev.get("closest_sep_as"),
        "locked_1d_mode": tr_1d["mode"],
        "locked_1d_thE": round(tr_1d["thE_1d"], 4),
        "tr_2d_thE": round(tr_2d["thE"], 4), "tr_2d_err": round(tr_2d["thE_err"], 4),
        "tr_2d_dchi2": round(tr_2d["dchi2"], 2), "tr_2d_rchi2": round(tr_2d["rchi2"], 3),
        "day_2d_thE": round(day_2d["thE"], 4), "day_2d_err": round(day_2d["thE_err"], 4),
        "day_2d_wald_snr": round(day_2d["wald_snr"], 2),
        "day_2d_dchi2": round(day_2d["dchi2"], 2), "day_2d_rchi2": round(day_2d["rchi2"], 3),
        "day_2d_chi2_2_sigma": day_2d["chi2_2_sigma"],
        "day_2d_F_sigma": day_2d["F_sigma"],
        "day_2d_F_bonf2_sigma": day_2d["F_bonf2_sigma"],
        "day_h6_thE": round(day_h6["thE"], 4), "day_h6_dchi2": round(day_h6["dchi2"], 2),
        "day_h6_rchi2": round(day_h6["rchi2"], 3),
        "day_h6_chi2_2_sigma": day_h6["chi2_2_sigma"],
        "day_h6_F_sigma": day_h6["F_sigma"],
        "day_h12_dchi2": round(day_h12["dchi2"], 2),
        "lodo_min_dchi2": round(lodo_min_dchi2, 2),
        "lodo_retain_pct": round(lodo_retain, 1),
        "phi_L_deg": round(day_2d["phi_L"], 1),
        "phi_dr4_deg": round(phi_dr4, 1) if phi_dr4 is not None else None,
        "dphi_deg": round(dphi, 1) if dphi is not None else None,
        "mu_rel_mas_yr": round(day_2d["thE"] / (tE / 365.25), 2),
        "perm_null": perm_summary,
        "blind_t0": blind_t0,
    }


def verify_ulens0007_ztf_and_u0_sensitivity(bundle: dict, t0_dr4: float) -> dict:
    """Verify ULENS-0007's ZTF DR24 achromatic peak and astrometric sensitivity to ZTF-implied u0."""
    ztf = bundle["ulens0007_ztf_dr24"]
    ev = [e for e in bundle["neg_events"] if e["source_id"] == "4288641363257025664"][0]
    arr = np.asarray(ztf["in_event_epochs"], dtype=np.float64)
    fmap = {1: "zg", 2: "zr"}
    peak_summary = {}
    for fid, fn in fmap.items():
        sub = arr[arr[:, 1] == fid]
        m0 = ztf["oot_stats"][fn]["oot_median"]
        pk = sub[(sub[:, 0] >= 58290.0) & (sub[:, 0] <= 58315.0)]
        peak_summary[fn] = {
            "n_inev_90d": int(len(sub)),
            "n_peak_window": int(len(pk)),
            "peak_dmag": round(float(pk[:, 2].min() - m0), 4),
            "oot_median": m0,
            "oot_sigma_mad": ztf["oot_stats"][fn]["oot_sigma_mad"],
        }
    # Fit unblended Paczynski u0 on zg & zr in-event points (fixed t0_mjd = 55197 + ev["t0"], tE = ev["tE"])
    t0_mjd = 55197.0 + float(ev["t0"])
    tE = float(ev["tE"])
    u0_grid = np.linspace(0.45, 0.95, 101)
    best_u0 = {}
    for fid, fn in fmap.items():
        sub = arr[arr[:, 1] == fid]
        m0 = ztf["oot_stats"][fn]["oot_median"]
        u_par = (sub[:, 0] - t0_mjd) / tE
        dm_obs = sub[:, 2] - m0
        sig = np.hypot(sub[:, 3], 0.015)
        chi2s = []
        for u0_try in u0_grid:
            u = np.hypot(u_par, u0_try)
            A = (u * u + 2.0) / (u * np.sqrt(u * u + 4.0))
            dm_mod = -2.5 * np.log10(A)
            chi2s.append(float(np.sum(((dm_obs - dm_mod) / sig) ** 2)))
        bi = int(np.argmin(chi2s))
        best_u0[fn] = round(float(u0_grid[bi]), 3)

    # Check ULENS-0007 daily astrometric fit at ZTF-implied u0 = 0.68 vs Gaia catalog u0 = 0.918
    raw = np.asarray(ev["transits"], dtype=np.float64)
    day_arr = collapse_daily(raw, t0_dr4, gap_days=0.5)
    u0_sens = {}
    for u0_val in (0.65, 0.68, 0.70, float(ev["u0"])):
        r2d, _ = fit_2d_and_1d(day_arr, float(ev["t0"]), tE, u0_val, float(ev["piN"]), float(ev["piE"]))
        u0_sens[f"u0_{u0_val:.3f}"] = {
            "thE": round(r2d["thE"], 4), "err": round(r2d["thE_err"], 4),
            "dchi2": round(r2d["dchi2"], 2), "F_sigma": r2d["F_sigma"],
            "phi_L_deg": round(r2d["phi_L"], 1),
        }
    return {
        "n_clean_total": ztf["n_clean_total"],
        "n_inev_90d": len(arr),
        "peak_by_band": peak_summary,
        "unblended_paczynski_u0": best_u0,
        "astrometric_u0_sensitivity": u0_sens,
    }


def main():
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    t0_dr4 = float(bundle["t0_dr4_days"])

    pos_out = [analyze_event(ev, t0_dr4, run_perm_and_blind=False) for ev in bundle["pos_controls"]]
    neg_out = []
    for ev in bundle["neg_events"]:
        res = analyze_event(ev, t0_dr4, run_perm_and_blind=True)
        # Strict reproducible tier filter incorporating sea_env_flag == 0, 0 mp/bl, exact 2-dof H6 >= 3.0 sigma, LODO >= 50%, 0/2000 perm
        if (res["sea_env_flag"] == 0 and res["n_mp"] == 0 and res["n_bl"] == 0 and res["matched_mp_tr"] == 0
                and res["day_2d_chi2_2_sigma"] >= 4.0 and res["day_h6_chi2_2_sigma"] >= 3.0
                and res["lodo_retain_pct"] >= 50.0 and res["perm_null"]["exceed"] == 0):
            if res["n_day_6tE"] >= 5:
                res["tier"] = "Tier-A1 (isolated flagship)"
            else:
                res["tier"] = "Tier-A2 (unblended, sparse peak / wing-dominated)"
        elif (res["day_2d_chi2_2_sigma"] >= 3.9 and res["day_h6_chi2_2_sigma"] >= 2.7
                and res["lodo_retain_pct"] >= 50.0 and res["perm_null"]["exceed"] == 0):
            res["tier"] = "Tier-B (caveated: blend/environment/prior)"
        else:
            res["tier"] = "Rejected / marginal"
        neg_out.append(res)

    neg_out.sort(key=lambda x: -x["day_2d_dchi2"])
    pos_dphis = [r["dphi_deg"] for r in pos_out if r["dphi_deg"] is not None]
    neg_nonzero_dphis = [r["dphi_deg"] for r in neg_out if r["dphi_deg"] is not None]
    neg_opp_count = sum(1 for d in neg_nonzero_dphis if d > 90.0)
    zero_pi_phis = [r["phi_L_deg"] for r in neg_out if r["dphi_deg"] is None]
    ztf_ulens = verify_ulens0007_ztf_and_u0_sensitivity(bundle, t0_dr4)

    results = {
        "global_stats": bundle["global_stats"],
        "sign_convention_summary": {
            "n_pos_controls": len(pos_out),
            "pos_dphi_min_deg": min(pos_dphis),
            "pos_dphi_median_deg": round(float(np.median(pos_dphis)), 1),
            "pos_dphi_max_deg": max(pos_dphis),
            "pos_1d_locked_all_positive": all(r["locked_1d_thE"] > 0 for r in pos_out),
            "n_neg_nonzero_piE": len(neg_nonzero_dphis),
            "n_neg_opposite_hemisphere": neg_opp_count,
            "neg_opp_dphi_range_deg": [min(d for d in neg_nonzero_dphis if d > 90.0), max(neg_nonzero_dphis)],
            "neg_1d_locked_all_negative": all(r["locked_1d_thE"] < 0 for r in neg_out),
            "zero_piE_phi_L_deg": zero_pi_phis,
            "zero_piE_all_southward_cos_lt_0": all(math.cos(math.radians(p)) < 0 for p in zero_pi_phis),
        },
        "tier_counts": {
            "tier_a1_flagship": sum(1 for r in neg_out if r["tier"].startswith("Tier-A1")),
            "tier_a2_sparse_peak": sum(1 for r in neg_out if r["tier"].startswith("Tier-A2")),
            "tier_b_caveated": sum(1 for r in neg_out if r["tier"].startswith("Tier-B")),
            "rejected_marginal": sum(1 for r in neg_out if r["tier"].startswith("Rejected")),
        },
        "ulens0007_ztf_validation": ztf_ulens,
        "pos_controls": pos_out,
        "neg_events": neg_out,
    }
    OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    sc = results["sign_convention_summary"]
    print("=== POSITIVE-CONTROL BENCHMARK (N=6) ===")
    for r in pos_out:
        print(f"  {r['source_id']}: ESA={r['esa_thE']:+.3f}±{r['esa_thE_err']:.3f} | 1D_lock={r['locked_1d_thE']:+.3f} | 2D=+{r['day_2d_thE']:.3f} (F={r['day_2d_F_sigma']}σ) | dphi={r['dphi_deg']:.1f}°")
    print(f"  Summary: 6/6 positive 1D_lock={sc['pos_1d_locked_all_positive']}, dphi={sc['pos_dphi_min_deg']}–{sc['pos_dphi_max_deg']}° (med {sc['pos_dphi_median_deg']}°)")
    print("\n=== ALL 12 CLEAN NEGATIVE-theta_E EVENTS (GAP-CLUSTERED DAILY + EXACT 2-DOF & F-TESTS) ===")
    for r in neg_out:
        print(f"  {r['source_id']} [{r['tier'][:7]}]: ESA={r['esa_thE']:+.3f} | 1D={r['locked_1d_thE']:+.3f} | "
              f"DAY=+{r['day_2d_thE']:.3f} (dχ²={r['day_2d_dchi2']:.1f}, χ²_2={r['day_2d_chi2_2_sigma']}σ, F={r['day_2d_F_sigma']}σ, rχ²={r['day_2d_rchi2']}) | "
              f"H6: χ²_2={r['day_h6_chi2_2_sigma']}σ, F={r['day_h6_F_sigma']}σ | LODO={r['lodo_min_dchi2']:.1f} ({r['lodo_retain_pct']:.0f}%) | "
              f"N6tE={r['n_day_6tE']} | sea={r['sea_env_flag']} | dphi={r['dphi_deg']}° | phi={r['phi_L_deg']}°")
    print("\n=== ULENS-0007 ZTF DR24 PEAK VALIDATION ===")
    print(" ", ztf_ulens)
    print(f"Saved {OUT_PATH.name} | Tiers: {results['tier_counts']} | 1D_lock all negative={sc['neg_1d_locked_all_negative']}")


if __name__ == "__main__":
    main()
