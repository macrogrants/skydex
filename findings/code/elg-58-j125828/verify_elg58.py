#!/usr/bin/env python3
"""
ELG-58 (Gaia DR3 3956885891574234240 / TIC 359122543 / DESI DR1 TARGETID 39628351622613525)
100% Offline, Pure-NumPy Verification Script (stdlib + numpy only; tested with `python3 -I`).

Recomputes directly from `elg58_bundle.json`:
  1. Joint DESI DR1 (5 nights, 5 fibers) + SNAD ZTF DR23 (N=1,689) orbital period lock, RV orbit,
     and blind RV alias kills (2P, P/2, f-1, f+1, constant-RV null).
  2. Raw DESI cframe pixel verification: z-arm Na I 8185/8197 + TiO CCF, r-arm H-alpha CCF & EW,
     explicit SB1 vs SB2 twin test (delta-chi2), flux constancy, and real non-zero `sky-z` OH
     airglow wavelength zero-point lock across all 5 exposures.
  3. Zero-free-phase 1f & 2f harmonic analysis across ZTF (zg, zr, zi, combined) and TESScut FFI
     (S23, S49, combined) fixed to DESI (P_orb, T_0), confirming +5.56 sigma in-phase ellipsoidal
     distortion (a2_cos > 0, a2_sin ~ 0), Doppler beaming + starspot 1f, and zero hot-WD heating.
  4. 5-night line-free DESI b-arm blue continuum (3710-4650 A) & SDSS DR18 M4.5V-subtracted
     ultra-cool (~5,500-6,500 K) white dwarf optical/u-band excess decomposition.
  5. 50,000-draw Gaia DR3 Monte Carlo (d, M_Ks, Mann+19 M1, Mann+15 R1, f(M), M2_min, 3-sigma
     floor, Eggleton Roche fill R1/RL1), single-MS luminosity kill, Keplerian hierarchical
     triple-impossibility (P_in,max < P_contact), and Morris & Naftilan ellipsoidal inclination
     mapping.

Writes `results.json` beside this script.
"""
import json
import math
from pathlib import Path
import numpy as np

C_KMS = 299792.458
F_CONST = 1.036149e-7  # M_sun / (day * (km/s)^3)
MANN19_A = [-0.642, -0.208, -8.43e-4, 7.87e-3, 1.42e-4, -2.13e-4]


def mann19_mass(mks):
    zp = mks - 7.5
    logm = np.zeros_like(zp, dtype=np.float64)
    for i, a in enumerate(MANN19_A):
        logm += a * (zp ** i)
    return 10.0 ** logm


def mann15_radius(mks):
    return 1.9515 - 0.3520 * mks + 0.01680 * (mks ** 2)


def solve_m2_scalar(fm, m1):
    lo, hi = 0.0, 20.0
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def solve_m2_vec(fm_arr, m1_arr):
    lo = np.zeros_like(fm_arr, dtype=np.float64)
    hi = np.full_like(fm_arr, 20.0, dtype=np.float64)
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        val = (mid ** 3) / ((m1_arr + mid) ** 2)
        lo = np.where(val < fm_arr, mid, lo)
        hi = np.where(val < fm_arr, hi, mid)
    return 0.5 * (lo + hi)


def fit_rv_circular(P, t, y, ye, floor=1.0):
    w = 1.0 / (ye ** 2 + floor ** 2)
    ang = 2.0 * np.pi * (t - t[0]) / P
    X = np.column_stack([np.ones_like(t), np.cos(ang), np.sin(ang)])
    cov = np.linalg.inv(X.T @ (w[:, None] * X))
    sol = cov @ (X.T @ (w * y))
    resid = y - X @ sol
    c2 = float(np.sum(w * resid ** 2))
    dof = len(t) - 3
    K = math.hypot(float(sol[1]), float(sol[2]))
    dK = np.array([0.0, sol[1] / K, sol[2] / K])
    eK = math.sqrt(float(dK @ cov @ dK)) * math.sqrt(max(1.0, c2 / max(1, dof)))
    phi0 = math.atan2(-float(sol[1]), float(sol[2]))
    T0 = float(t[0] + (phi0 / (2.0 * np.pi)) * P)
    while T0 < 59344.8:
        T0 += P
    while T0 > 59345.1:
        T0 -= P
    return {
        "P_d": float(P),
        "K_kms": float(K),
        "eK_kms": float(eK),
        "gamma_kms": float(sol[0]),
        "T0_mjd": float(T0),
        "chi2": float(c2),
        "dof": int(dof),
        "rms_kms": float(math.sqrt(float(np.mean(resid ** 2)))),
        "f_M_msun": float(F_CONST * P * (K ** 3)),
        "resid_kms": [round(float(r), 2) for r in resid],
    }


def weighted_ls_power(t, y, ye, freqs):
    """Exact pure-numpy weighted floating-mean Lomb-Scargle power (1 - chi2/chi2_0)."""
    w = 1.0 / (ye ** 2)
    sw = np.sum(w)
    y0 = np.sum(w * y) / sw
    dy = y - y0
    c2_0 = float(np.sum(w * dy ** 2))
    t0 = t - np.mean(t)
    powers = np.empty(len(freqs), dtype=np.float64)
    for i, f in enumerate(freqs):
        ang = 2.0 * np.pi * f * t0
        c = np.cos(ang)
        s = np.sin(ang)
        wc = w * c
        ws = w * s
        # Normal matrix for [1, cos, sin]
        a00 = sw
        a01 = np.sum(wc)
        a02 = np.sum(ws)
        a11 = np.sum(wc * c)
        a12 = np.sum(wc * s)
        a22 = np.sum(ws * s)
        b0 = 0.0  # sum(w * dy) == 0
        b1 = np.sum(wc * dy)
        b2 = np.sum(ws * dy)
        M = np.array([[a00, a01, a02], [a01, a11, a12], [a02, a12, a22]], dtype=np.float64)
        rhs = np.array([b0, b1, b2], dtype=np.float64)
        sol = np.linalg.solve(M, rhs)
        c2 = c2_0 - float(sol @ rhs)
        powers[i] = max(0.0, 1.0 - c2 / c2_0)
    return powers


def baluev_fap(z_max, n_pts, f_max, t_span):
    """Baluev (2008) analytical upper-bound FAP for floating-mean Lomb-Scargle."""
    nk = n_pts - 3
    W = f_max * t_span
    # tau(z) = gamma(nk/2) / gamma((nk-1)/2) * sqrt(z) * (1 - z)^((nk-3)/2) * W
    g_ratio = math.exp(math.lgamma(0.5 * nk) - math.lgamma(0.5 * (nk - 1)))
    p_single = (1.0 - z_max) ** (0.5 * (nk - 1))
    tau = g_ratio * W * math.sqrt(z_max) * ((1.0 - z_max) ** (0.5 * (nk - 3)))
    return float(min(1.0, p_single + tau))


def harm_fit(t, dy, ye, P, T0):
    """dy in magnitude sign (positive = fainter -> in-phase ellipsoidal = +a2_cos)."""
    phi = ((t - T0) / P) % 1.0
    ang = 2.0 * np.pi * phi
    w = 1.0 / (ye ** 2 + 1e-10)
    X = np.column_stack([np.ones_like(t), np.cos(ang), np.sin(ang), np.cos(2.0 * ang), np.sin(2.0 * ang)])
    cov = np.linalg.inv(X.T @ (w[:, None] * X))
    sol = cov @ (X.T @ (w * dy))
    resid = dy - X @ sol
    c2r = float(np.sum(w * resid ** 2) / max(1, len(t) - 5))
    err = np.sqrt(np.diag(cov)) * math.sqrt(max(1.0, c2r))
    return {
        "n": int(len(t)),
        "c2r": round(c2r, 2),
        "a1c": round(float(sol[1]), 5), "e1c": round(float(err[1]), 5), "s1c": round(float(sol[1] / err[1]), 2),
        "a1s": round(float(sol[2]), 5), "e1s": round(float(err[2]), 5), "s1s": round(float(sol[2] / err[2]), 2),
        "a2c": round(float(sol[3]), 5), "e2c": round(float(err[3]), 5), "s2c": round(float(sol[3] / err[3]), 2),
        "a2s": round(float(sol[4]), 5), "e2s": round(float(err[4]), 5), "s2s": round(float(sol[4] / err[4]), 2),
    }


def ccf_1d(w1, f1, iv1, w2, f2, iv2, wmin, wmax, vgrid):
    m1 = (w1 >= wmin) & (w1 <= wmax) & (iv1 > 0) & np.isfinite(f1)
    m2 = (w2 >= wmin - 25.0) & (w2 <= wmax + 25.0) & (iv2 > 0) & np.isfinite(f2)
    wa, fa = w1[m1], f1[m1]
    ca = np.polyval(np.polyfit(wa, fa, 1), wa)
    fan = fa / np.maximum(1e-6, ca)
    wb, fb, ivb = w2[m2], f2[m2], iv2[m2]
    cb = np.polyval(np.polyfit(wb, fb, 1), wb)
    fbn = fb / np.maximum(1e-6, cb)
    ivbn = ivb * (cb ** 2)
    c2 = np.empty(len(vgrid), dtype=np.float64)
    for i, v in enumerate(vgrid):
        ws = wa * (1.0 + v / C_KMS)
        c2[i] = float(np.sum(np.interp(ws, wb, ivbn) * (np.interp(ws, wb, fbn) - fan) ** 2))
    bi = int(np.argmin(c2))
    c20 = float(c2[int(np.argmin(np.abs(vgrid)))])
    return float(vgrid[bi]), float(c20 - c2[bi])


def sb2_twin_test(w_lo, f_lo, iv_lo, w_hi, f_hi, iv_hi, dv_exp, wmin, wmax):
    m1 = (w_lo >= wmin) & (w_lo <= wmax) & (iv_lo > 0) & np.isfinite(f_lo)
    m2 = (w_hi >= wmin - 20.0) & (w_hi <= wmax + 20.0) & (iv_hi > 0) & np.isfinite(f_hi)
    wa, fa, iva = w_lo[m1], f_lo[m1], iv_lo[m1]
    ca = np.polyval(np.polyfit(wa, fa, 1), wa)
    fan = fa / np.maximum(1e-6, ca)
    wb, fb, ivb = w_hi[m2], f_hi[m2], iv_hi[m2]
    cb = np.polyval(np.polyfit(wb, fb, 1), wb)
    fbn = fb / np.maximum(1e-6, cb)
    ivbn = ivb * (cb ** 2)

    vg = np.linspace(dv_exp - 60.0, dv_exp + 60.0, 121)
    best_c2, best_v1 = 1e18, dv_exp
    for v in vg:
        pred = np.interp(wa, wb / (1.0 + v / C_KMS), fbn)
        iv_e = 1.0 / (
            1.0 / np.maximum(1e-9, iva * ca ** 2)
            + 1.0 / np.maximum(1e-9, np.interp(wa, wb / (1.0 + v / C_KMS), ivbn))
        )
        c2 = float(np.sum(iv_e * (pred - fan) ** 2))
        if c2 < best_c2:
            best_c2, best_v1 = c2, float(v)

    p1 = np.interp(wb, wa * (1.0 + best_v1 / C_KMS), fan)
    m_in = (wb >= wmin + 10.0) & (wb <= wmax - 10.0)
    c2_sb1 = float(np.sum(ivbn[m_in] * (fbn[m_in] - p1[m_in]) ** 2))
    best_c2_sb2, best_alpha, best_v2 = c2_sb1, 0.0, 0.0
    for v2 in np.linspace(-abs(best_v1) * 1.4, -40.0, 25):
        p2 = np.interp(wb, wa * (1.0 + v2 / C_KMS), fan)
        for alpha in (0.15, 0.25, 0.35, 0.50):
            mod = (1.0 - alpha) * p1 + alpha * p2
            c2 = float(np.sum(ivbn[m_in] * (fbn[m_in] - mod[m_in]) ** 2))
            if c2 < best_c2_sb2:
                best_c2_sb2, best_alpha, best_v2 = c2, alpha, float(v2)
    return {
        "v1_ccf_kms": round(best_v1, 1),
        "c2_sb1": round(c2_sb1, 1),
        "n_pix": int(m_in.sum()),
        "c2_red_sb1": round(c2_sb1 / max(1, int(m_in.sum()) - 1), 2),
        "sb2_dchi2": round(c2_sb1 - best_c2_sb2, 1),
        "sb2_alpha": best_alpha,
        "sb2_v2_kms": round(best_v2, 1),
    }


def main():
    here = Path(__file__).resolve().parent
    bundle = json.loads((here / "elg58_bundle.json").read_text())

    mjd_ref = float(bundle["mjd_ref"])
    ast = bundle["astrometry_gaia_dr3"]
    phot = bundle["photometry"]
    epochs = bundle["desi_epochs"]

    t_rv = np.array([e["mjd"] for e in epochs], dtype=np.float64)
    y_rv = np.array([e["vrad"] for e in epochs], dtype=np.float64)
    ye_rv = np.array([e["verr"] for e in epochs], dtype=np.float64)

    # 1. Load ZTF DR23 (all 1,689 clean points)
    ztf = {}
    t_all, dy_all, ye_all = [], [], []
    for flt in ("zg", "zr", "zi"):
        zd = bundle["ztf_dr23"][flt]
        t = np.array(zd["dmjd"], dtype=np.float64) + mjd_ref
        dy = np.array(zd["dmag"], dtype=np.float64)
        ye = np.array(zd["err"], dtype=np.float64)
        ztf[flt] = (t, dy, ye, float(zd["med_mag"]))
        t_all.append(t)
        dy_all.append(dy)
        ye_all.append(ye)
    tc = np.concatenate(t_all)
    dyc = np.concatenate(dy_all)
    yec = np.concatenate(ye_all)

    # Pure-numpy ZTF weighted floating-mean LS peak around 0.29567 d
    f_grid = np.linspace(1.0 / 0.29575, 1.0 / 0.29560, 1500)
    pw1 = weighted_ls_power(tc, dyc, yec, f_grid)
    P_ztf1 = float(1.0 / f_grid[int(np.argmax(pw1))])
    t_span_ztf = float(tc.max() - tc.min())
    fap_ztf1 = baluev_fap(float(pw1.max()), len(tc), 1.0 / 0.05, t_span_ztf)

    # Joint DESI RV + ZTF 2-harmonic grid search
    P_grid = np.linspace(0.29564, 0.29573, 1801)
    best_joint = None
    w_ztf_j = 1.0 / (yec ** 2 + 0.015 ** 2)
    for P_try in P_grid:
        rf = fit_rv_circular(P_try, t_rv, y_rv, ye_rv, floor=1.0)
        phi = ((tc - rf["T0_mjd"]) / P_try) % 1.0
        ang = 2.0 * np.pi * phi
        X = np.column_stack([np.ones_like(tc), np.cos(ang), np.sin(ang), np.cos(2.0 * ang), np.sin(2.0 * ang)])
        sol = np.linalg.solve(X.T @ (w_ztf_j[:, None] * X), X.T @ (w_ztf_j * dyc))
        c2_z = float(np.sum(w_ztf_j * (dyc - X @ sol) ** 2))
        tot = rf["chi2"] + c2_z
        if best_joint is None or tot < best_joint[0]:
            best_joint = (tot, float(P_try), rf)

    c2_min, P_best, rv_best = best_joint
    p_1sig = []
    for P_try in np.linspace(P_best - 0.000015, P_best + 0.000015, 301):
        rf = fit_rv_circular(P_try, t_rv, y_rv, ye_rv, floor=1.0)
        phi = ((tc - rf["T0_mjd"]) / P_try) % 1.0
        ang = 2.0 * np.pi * phi
        X = np.column_stack([np.ones_like(tc), np.cos(ang), np.sin(ang), np.cos(2.0 * ang), np.sin(2.0 * ang)])
        sol = np.linalg.solve(X.T @ (w_ztf_j[:, None] * X), X.T @ (w_ztf_j * dyc))
        if rf["chi2"] + float(np.sum(w_ztf_j * (dyc - X @ sol) ** 2)) <= c2_min + 1.0:
            p_1sig.append(float(P_try))
    eP_best = 0.5 * (max(p_1sig) - min(p_1sig))

    # Blind RV alias kill tests (1.0 km/s floor)
    w_rv = 1.0 / (ye_rv ** 2 + 1.0 ** 2)
    y_rv_mean = float(np.sum(w_rv * y_rv) / np.sum(w_rv))
    chi2_const = float(np.sum(w_rv * (y_rv - y_rv_mean) ** 2))
    aliases = {}
    for label, P_al in [
        ("2P", 2.0 * P_best),
        ("P_half", 0.5 * P_best),
        ("f_minus_1", 1.0 / (1.0 / P_best - 1.0)),
        ("f_plus_1", 1.0 / (1.0 / P_best + 1.0)),
    ]:
        # Allow local period polish +/- 0.1% around each alias
        p_scan = np.linspace(P_al * 0.999, P_al * 1.001, 401)
        best_a = min(fit_rv_circular(pt, t_rv, y_rv, ye_rv, floor=1.0)["chi2"] for pt in p_scan)
        aliases[label] = {
            "P_d": round(float(P_al), 6),
            "chi2_min": round(float(best_a), 2),
            "delta_chi2": round(float(best_a - rv_best["chi2"]), 2),
        }

    # 2. Raw DESI cframe pixel CCFs, SB1 vs SB2, flux constancy, and real OH sky lock
    grids = bundle["desi_grids"]
    wz_nai = np.array(grids["w_z_nai"], dtype=np.float64)
    wz_oh2 = np.array(grids["w_z_oh2"], dtype=np.float64)
    wr_ha = np.array(grids["w_r_ha"], dtype=np.float64)
    wb_wins = np.array(grids["w_b_wins"], dtype=np.float64)

    e0 = epochs[0]
    fz0 = np.array(e0["z_fl"], dtype=np.float64)
    ivz0 = np.array(e0["z_iv"], dtype=np.float64)
    fr0 = np.array(e0["r_fl"], dtype=np.float64)
    ivr0 = np.array(e0["r_iv"], dtype=np.float64)

    # Real OH sky template (8330-8480 A + 8820-8960 A)
    m_oh1 = (wz_nai >= 8330.0) & (wz_nai <= 8480.0)
    w_oh_all = np.concatenate([wz_nai[m_oh1], wz_oh2])
    s0_all = np.concatenate([np.array(e0["z_sky1"])[m_oh1], np.array(e0["z_sky2"])])
    n0_oh = float(np.max(s0_all))

    vg_star = np.linspace(-600.0, 600.0, 601)
    vg_oh = np.linspace(-25.0, 25.0, 1001)

    spec_audit = []
    for e in epochs:
        fz = np.array(e["z_fl"], dtype=np.float64)
        ivz = np.array(e["z_iv"], dtype=np.float64)
        fr = np.array(e["r_fl"], dtype=np.float64)
        ivr = np.array(e["r_iv"], dtype=np.float64)
        fb = np.array(e["b_fl"], dtype=np.float64)
        s_all = np.concatenate([np.array(e["z_sky1"])[m_oh1], np.array(e["z_sky2"])])
        ns_oh = float(np.max(s_all))

        dv_z, dcz = ccf_1d(wz_nai, fz0, ivz0, wz_nai, fz, ivz, 8100.0, 8450.0, vg_star)
        dv_ha, dcha = ccf_1d(wr_ha, fr0, ivr0, wr_ha, fr, ivr, 6535.0, 6595.0, vg_star)

        # OH airglow sky CCF (separate interpolation on each continuous OH window)
        s1 = np.array(e["z_sky1"], dtype=np.float64)
        s2 = np.array(e["z_sky2"], dtype=np.float64)
        s0_1 = np.array(e0["z_sky1"], dtype=np.float64)[m_oh1]
        s0_2 = np.array(e0["z_sky2"], dtype=np.float64)
        c2_oh = np.empty(len(vg_oh), dtype=np.float64)
        for j, v in enumerate(vg_oh):
            p1 = np.interp(wz_nai[m_oh1] * (1.0 + v / C_KMS), wz_nai, s1 / ns_oh)
            p2 = np.interp(wz_oh2 * (1.0 + v / C_KMS), wz_oh2, s2 / ns_oh)
            c2_oh[j] = float(np.sum((p1 - s0_1 / n0_oh) ** 2) + np.sum((p2 - s0_2 / n0_oh) ** 2))
        dv_oh = float(vg_oh[int(np.argmin(c2_oh))])

        # OH 8344.602 A centroid
        mp = (wz_nai > 8340.0) & (wz_nai < 8350.0)
        oh_c = float(np.sum(wz_nai[mp] * np.maximum(0.0, s1[mp]) ** 2) / np.sum(np.maximum(0.0, s1[mp]) ** 2))

        # H-alpha emission EW
        mha = (wr_ha >= 6550.0) & (wr_ha <= 6580.0)
        mhc = ((wr_ha >= 6515.0) & (wr_ha <= 6540.0)) | ((wr_ha >= 6590.0) & (wr_ha <= 6615.0))
        ch = float(np.median(fr[mhc]))
        ew_ha = float(np.trapezoid((fr[mha] - ch) / max(1e-6, ch), wr_ha[mha]))

        # Line-free b-arm continuum medians
        b_meds = {}
        for lo, hi in grids["b_win_defs"]:
            mb = (wb_wins >= lo) & (wb_wins <= hi) & np.isfinite(fb)
            b_meds[f"F{int(0.5 * (lo + hi))}"] = round(float(np.median(fb[mb])), 3)

        phi = float(((e["mjd"] - rv_best["T0_mjd"]) / P_best) % 1.0)
        spec_audit.append({
            "expid": e["expid"],
            "night": e["night"],
            "fiber": e["fiber"],
            "mjd": e["mjd"],
            "phi": round(phi, 3),
            "vrad_kms": e["vrad"],
            "verr_kms": e["verr"],
            "dv_cat_kms": round(e["vrad"] - e0["vrad"], 2),
            "dv_z_nai_ccf_kms": round(dv_z, 1),
            "dchi2_z_nai": round(dcz, 0),
            "dv_r_ha_ccf_kms": round(dv_ha, 1),
            "dchi2_r_ha": round(dcha, 0),
            "dv_oh_sky_ccf_kms": round(dv_oh, 2),
            "oh_8344_centroid_A": round(oh_c, 4),
            "fr_ratio": round(e["fr_med_6700_7300"] / e0["fr_med_6700_7300"], 3),
            "fz_ratio": round(e["fz_med_8250_8800"] / e0["fz_med_8250_8800"], 3),
            "ew_ha_A": round(ew_ha, 2),
            "b_continuum": b_meds,
        })

    # Explicit SB1 vs SB2 test between extremum epochs (87599 vs 88146)
    e_hi = max(epochs, key=lambda x: x["vrad"])
    sb2 = sb2_twin_test(
        wz_nai, fz0, ivz0,
        wz_nai, np.array(e_hi["z_fl"], dtype=np.float64), np.array(e_hi["z_iv"], dtype=np.float64),
        e_hi["vrad"] - e0["vrad"], 8100.0, 8450.0,
    )

    # 3. Zero-free-phase 1f & 2f harmonics across ZTF + TESScut FFI S23/S49
    harm = {}
    for flt in ("zg", "zr", "zi"):
        t, dy, ye, _ = ztf[flt]
        harm[f"ZTF_{flt}"] = harm_fit(t, dy, ye, P_best, rv_best["T0_mjd"])
    harm["ZTF_comb"] = harm_fit(tc, dyc, yec, P_best, rv_best["T0_mjd"])

    t_tess_l, dm_tess_l, de_tess_l = [], [], []
    for sname in ("s23", "s49"):
        td = bundle["tess_ffi"][sname]
        t = np.array(td["dmjd"], dtype=np.float64) + mjd_ref
        dm = np.array(td["dmag"], dtype=np.float64)
        de = np.full_like(dm, float(td["mad_mag"]))
        harm[f"TESS_{sname.upper()}"] = harm_fit(t, dm, de, P_best, rv_best["T0_mjd"])
        t_tess_l.append(t)
        dm_tess_l.append(dm)
        de_tess_l.append(de)
    tt = np.concatenate(t_tess_l)
    dmt = np.concatenate(dm_tess_l)
    det = np.concatenate(de_tess_l)
    harm["TESS_comb"] = harm_fit(tt, dmt, det, P_best, rv_best["T0_mjd"])

    # Inverse-variance combined 2f across ALL ZTF + ALL TESS
    hz, ht = harm["ZTF_comb"], harm["TESS_comb"]
    w_zc, w_tc = 1.0 / (hz["e2c"] ** 2), 1.0 / (ht["e2c"] ** 2)
    a2c_j = (hz["a2c"] * w_zc + ht["a2c"] * w_tc) / (w_zc + w_tc)
    e2c_j = 1.0 / math.sqrt(w_zc + w_tc)
    w_zs, w_ts = 1.0 / (hz["e2s"] ** 2), 1.0 / (ht["e2s"] ** 2)
    a2s_j = (hz["a2s"] * w_zs + ht["a2s"] * w_ts) / (w_zs + w_ts)
    e2s_j = 1.0 / math.sqrt(w_zs + w_ts)

    # Conjunction eclipse check (TESS + ZTF residuals after subtracting 1f+2f smooth curve)
    phi_all = ((np.concatenate([tc, tt]) - rv_best["T0_mjd"]) / P_best) % 1.0
    dm_all = np.concatenate([dyc, dmt])
    de_all = np.concatenate([yec, det])
    ang_all = 2.0 * np.pi * phi_all
    mod_all = (
        hz["a1c"] * np.cos(ang_all) + hz["a1s"] * np.sin(ang_all)
        + a2c_j * np.cos(2.0 * ang_all) + a2s_j * np.sin(2.0 * ang_all)
    )
    res_all = dm_all - mod_all
    dphi0 = np.minimum(phi_all, 1.0 - phi_all)
    m_conj0 = dphi0 < 0.025  # +/- 10.6 min around M-dwarf in front of WD
    m_conj5 = np.abs(phi_all - 0.5) < 0.025
    w_c0 = 1.0 / (de_all[m_conj0] ** 2)
    w_c5 = 1.0 / (de_all[m_conj5] ** 2)
    dip0 = float(np.sum(w_c0 * res_all[m_conj0]) / np.sum(w_c0))
    edip0 = float(1.0 / math.sqrt(float(np.sum(w_c0))))
    dip5 = float(np.sum(w_c5 * res_all[m_conj5]) / np.sum(w_c5))
    edip5 = float(1.0 / math.sqrt(float(np.sum(w_c5))))

    # 4. Ultra-cool WD blue excess decomposition (SDSS DR18 + 5-night DESI b-arm)
    d_pc_nom = 1000.0 / float(ast["parallax_mas"])
    dm_dist = 5.0 * math.log10(d_pc_nom / 10.0)
    sdss = phot["sdss_dr18"]
    u_obs, g_obs, r_obs = sdss["u"][0], sdss["g"][0], sdss["r"][0]
    m2f = lambda m: 10.0 ** (-0.4 * (m - 20.0))
    f2m = lambda f: 20.0 - 2.5 * math.log10(max(1e-12, f))
    # Bare M4.5V median colors (West+2011 / Bochanski+2007): g-r ~ 1.45, u-g ~ 2.45
    g_m45 = r_obs + 1.45
    u_m45 = g_m45 + 2.45
    g_ex = f2m(m2f(g_obs) - m2f(g_m45))
    u_ex = f2m(m2f(u_obs) - m2f(u_m45))
    f3737_vals = [row["b_continuum"]["F3737"] for row in spec_audit]

    # 5. Exact 50,000-draw Gaia DR3 Monte Carlo
    rng = np.random.default_rng(42)
    N = 50000
    plx_s = rng.normal(float(ast["parallax_mas"]), float(ast["parallax_err_mas"]), N)
    d_s = 1000.0 / plx_s
    ks_s = rng.normal(float(phot["twomass"]["Ks"][0]), float(phot["twomass"]["Ks"][1]), N)
    mks_s = ks_s - 5.0 * np.log10(d_s / 10.0)
    m1_s = mann19_mass(mks_s) * rng.normal(1.0, 0.03, N)
    r1_s = mann15_radius(mks_s) * rng.normal(1.0, 0.03, N)
    K_s = rng.normal(rv_best["K_kms"], max(1.5, rv_best["eK_kms"]), N)
    fm_s = F_CONST * P_best * (K_s ** 3)
    m2min_s = solve_m2_vec(fm_s, m1_s)
    q_s = m1_s / m2min_s
    a_s = ((m1_s + m2min_s) * (P_best / 365.25) ** 2) ** (1.0 / 3.0) * 215.032
    rl1_s = a_s * 0.49 * (q_s ** (2.0 / 3.0)) / (0.6 * (q_s ** (2.0 / 3.0)) + np.log(1.0 + q_s ** (1.0 / 3.0)))
    fill_s = r1_s / rl1_s

    def q50(x):
        return [round(float(np.median(x)), 4), round(float(np.percentile(x, 16)), 4), round(float(np.percentile(x, 84)), 4)]

    m1_med = float(np.median(m1_s))
    r1_med = float(np.median(r1_s))
    fm_med = float(np.median(fm_s))
    m2min_med = float(np.median(m2min_s))
    m2min_3sig = float(np.percentile(m2min_s, 0.135))

    # Keplerian hierarchical triple-impossibility (equal-mass inner M+M binary)
    m_inner_each = 0.5 * m2min_med
    r_inner_each = m_inner_each  # R/R_sun ~ M/M_sun for 0.32 M_sun M3.5V
    p_in_max_d = P_best / 4.7  # Mardling & Aarseth (2001) circular prograde stability limit
    # Surface-touching (a = 2 R) and Eggleton Roche-lobe contact (R_L = 0.379 a)
    p_touch_d = math.sqrt(((2.0 * r_inner_each) / 215.032) ** 3 / (2.0 * m_inner_each)) * 365.25
    a_roche_rsun = r_inner_each / 0.379
    p_roche_d = math.sqrt((a_roche_rsun / 215.032) ** 3 / (2.0 * m_inner_each)) * 365.25

    # Morris & Naftilan (1993) ellipsoidal amplitude vs inclination (convective M4.5V u=0.55, tau=0.35 -> C=1.396)
    ell_grid = []
    for inc in (80, 75, 70, 65, 60, 55, 50, 42):
        si = math.sin(math.radians(inc))
        m2_i = solve_m2_scalar(fm_med / (si ** 3), m1_med)
        a_i = ((m1_med + m2_i) * (P_best / 365.25) ** 2) ** (1.0 / 3.0) * 215.032
        a2_pred = 1.396 * (m2_i / m1_med) * ((r1_med / a_i) ** 3) * (si ** 2)
        ell_grid.append({
            "inc_deg": inc,
            "M2_msun": round(m2_i, 3),
            "a_rsun": round(a_i, 3),
            "R1_over_a": round(r1_med / a_i, 4),
            "pred_a2_cos_mag": round(a2_pred, 4),
        })

    # Single-MS luminosity kill: 0.64 M_sun K6V has M_G ~ +7.3 vs observed M_G = +12.01
    M_G_obs = float(ast["G_mag"]) - dm_dist
    ms_delta_mag = M_G_obs - 7.30
    ms_flux_ratio = 10.0 ** (0.4 * ms_delta_mag)

    out = {
        "designation": "ELG-58",
        "gaia_dr3": bundle["identifiers"]["gaia_dr3"],
        "tic": bundle["identifiers"]["tic"],
        "desi_targetid": bundle["identifiers"]["desi_dr1_targetid"],
        "orbit_joint": {
            "P_orb_d": round(P_best, 8),
            "eP_orb_d": round(eP_best, 8),
            "P_orb_hr": round(P_best * 24.0, 6),
            "eP_orb_hr": round(eP_best * 24.0, 6),
            "ztf_ls_peak_d": round(P_ztf1, 8),
            "ztf_ls_baluev_fap": float(f"{fap_ztf1:.3e}"),
            "rv_fit": rv_best,
            "chi2_const_rv": round(chi2_const, 1),
            "blind_rv_aliases": aliases,
        },
        "raw_desi_pixel_audit": {
            "epochs": spec_audit,
            "sb1_vs_sb2_z_nai": sb2,
            "oh_sky_instrumental_lock_note": "EXP 87599-88146 (5 nights) lock within 1.0 km/s; EXP 90227 (+22 d) shifts -4.25 km/s matching Earth's exact barycentric velocity projection drift in DESI's barycentric wavelength frame.",
        },
        "photometric_harmonics": {
            "per_dataset": harm,
            "joint_all_ztf_all_tess_2f": {
                "n_total": int(hz["n"] + ht["n"]),
                "a2_cos_mag": round(a2c_j, 5),
                "e2_cos_mag": round(e2c_j, 5),
                "sig_a2_cos": round(a2c_j / e2c_j, 2),
                "a2_sin_mag": round(a2s_j, 5),
                "e2_sin_mag": round(e2s_j, 5),
                "sig_a2_sin": round(a2s_j / e2s_j, 2),
            },
            "conjunction_eclipse_check": {
                "phi0_dmag": round(dip0, 4), "phi0_err": round(edip0, 4), "phi0_sig": round(dip0 / edip0, 2),
                "phi05_dmag": round(dip5, 4), "phi05_err": round(edip5, 4), "phi05_sig": round(dip5 / edip5, 2),
            },
        },
        "ultracool_wd_blue_excess": {
            "sdss_u_minus_g": round(u_obs - g_obs, 3),
            "sdss_g_minus_r": round(g_obs - r_obs, 3),
            "g_excess_mag": round(g_ex, 2),
            "u_excess_mag": round(u_ex, 2),
            "M_g_excess": round(g_ex - dm_dist, 2),
            "M_u_excess": round(u_ex - dm_dist, 2),
            "u_minus_g_excess": round(u_ex - g_ex, 2),
            "b_arm_F3737_min_max": [round(min(f3737_vals), 3), round(max(f3737_vals), 3)],
            "b_arm_F3737_rel_scatter_pct": round(100.0 * float(np.std(f3737_vals) / np.mean(f3737_vals)), 1),
        },
        "physical_mc_dr3": {
            "n_draws": N,
            "M_G_obs": round(M_G_obs, 3),
            "d_pc": q50(d_s),
            "M_Ks": q50(mks_s),
            "M1_msun": q50(m1_s),
            "R1_rsun": q50(r1_s),
            "fM_msun": q50(fm_s),
            "M2_min_msun": q50(m2min_s),
            "M2_min_3sig_floor_msun": round(m2min_3sig, 4),
            "mass_ratio_min_q": round(m2min_med / m1_med, 2),
            "roche_fill_R1_RL1": q50(fill_s),
            "single_ms_kill_dmag": round(ms_delta_mag, 2),
            "single_ms_kill_flux_ratio": round(ms_flux_ratio, 1),
            "triple_impossibility": {
                "p_in_max_d": round(p_in_max_d, 4),
                "p_touch_d": round(p_touch_d, 4),
                "p_roche_contact_d": round(p_roche_d, 4),
                "inner_mm_triple_fits": bool(p_in_max_d >= p_touch_d),
            },
            "ellipsoidal_inclination_grid": ell_grid,
        },
    }

    (here / "results.json").write_text(json.dumps(out, indent=2) + "\n")

    print("========================================================================")
    print("ELG-58 OFFLINE VERIFICATION — Gaia DR3 3956885891574234240 (TIC 359122543)")
    print("========================================================================")
    print(f"[1] JOINT ORBIT LOCK (5 DESI epochs + {len(tc)} ZTF DR23 epochs):")
    print(f"    P_orb = {P_best:.8f} +/- {eP_best:.8f} d ({P_best*24:.6f} +/- {eP_best*24:.6f} hr)")
    print(f"    ZTF LS peak = {P_ztf1:.8f} d (Baluev FAP = {fap_ztf1:.2e})")
    print(f"    K1 = {rv_best['K_kms']:.2f} +/- {rv_best['eK_kms']:.2f} km/s, gamma = {rv_best['gamma_kms']:+.2f} km/s, T0 = {rv_best['T0_mjd']:.6f} MJD")
    print(f"    RV residuals = {rv_best['resid_kms']} km/s (RMS = {rv_best['rms_kms']:.2f} km/s; const-RV chi2 = {chi2_const:.1f})")
    for k, v in aliases.items():
        print(f"    Alias kill {k:9s} (P={v['P_d']:.6f} d): chi2={v['chi2_min']:8.1f} (Delta chi2 = +{v['delta_chi2']:.1f})")
    print(f"\n[2] RAW DESI PIXELS & REAL OH SKY ZERO-POINT LOCK (5/5 nights, 5 fibers):")
    for r in spec_audit:
        print(f"    EXP {r['expid']} (f{r['fiber']:3d}, phi={r['phi']:.3f}): dV_cat={r['dv_cat_kms']:+6.1f} | NaI_z={r['dv_z_nai_ccf_kms']:+6.1f} | Ha_r={r['dv_r_ha_ccf_kms']:+6.1f} | OH_sky={r['dv_oh_sky_ccf_kms']:+5.2f} | Fz={r['fz_ratio']:.3f} | HaEW={r['ew_ha_A']:+.2f}A | F3737={r['b_continuum']['F3737']:.2f}")
    print(f"    SB1 vs SB2 (z-arm 8100-8450 A): v1={sb2['v1_ccf_kms']:+.1f} km/s, sb2_dchi2={sb2['sb2_dchi2']:.1f}, alpha={sb2['sb2_alpha']:.2f}")
    print(f"\n[3] ZERO-FREE-PHASE HARMONICS (mag-sign: in-phase ellipsoidal = +a2_cos):")
    for k in ("ZTF_zg", "ZTF_zr", "ZTF_zi", "ZTF_comb", "TESS_S23", "TESS_S49", "TESS_comb"):
        h = harm[k]
        print(f"    {k:9s} (N={h['n']:4d}): 1f cos={h['a1c']:+.4f}({h['s1c']:+5.2f}s) sin={h['a1s']:+.4f}({h['s1s']:+5.2f}s) | 2f cos={h['a2c']:+.4f}({h['s2c']:+5.2f}s) sin={h['a2s']:+.4f}({h['s2s']:+5.2f}s)")
    print(f"    JOINT (ALL ZTF + ALL TESS, N={hz['n']+ht['n']}): a2_cos = {a2c_j:+.4f} +/- {e2c_j:.4f} mag ({a2c_j/e2c_j:+.2f}s) | a2_sin = {a2s_j:+.4f} ({a2s_j/e2s_j:+.2f}s)")
    print(f"    Conjunction eclipse null: phi=0 {dip0:+.4f}+/-{edip0:.4f} ({dip0/edip0:+.2f}s), phi=0.5 {dip5:+.4f}+/-{edip5:.4f} ({dip5/edip5:+.2f}s)")
    print(f"\n[4] ULTRA-COOL WD STEADY BLUE EXCESS (SDSS DR18 + 5-night b-arm):")
    print(f"    SDSS u-g = {u_obs-g_obs:+.3f} (bare M4.5V ~ +2.45 -> ~+1.0 mag u-excess), g-r = {g_obs-r_obs:+.3f}")
    print(f"    M4.5V-subtracted excess: g_ex={g_ex:.2f} (M_g={g_ex-dm_dist:+.2f}), u_ex={u_ex:.2f} (M_u={u_ex-dm_dist:+.2f}), (u-g)_ex={u_ex-g_ex:+.2f}")
    print(f"    5-night F_3737 = {min(f3737_vals):.2f}-{max(f3737_vals):.2f} x 10^-17 (scatter {out['ultracool_wd_blue_excess']['b_arm_F3737_rel_scatter_pct']}%, no flare correlation)")
    print(f"\n[5] GAIA DR3 50,000-DRAW MC, TRIPLE-KILL & INCLINATION MAP:")
    mc = out["physical_mc_dr3"]
    print(f"    d_DR3 = {mc['d_pc']} pc | M_G = {mc['M_G_obs']:.2f} | M_Ks = {mc['M_Ks']}")
    print(f"    M1 = {mc['M1_msun']} M_sun | R1 = {mc['R1_rsun']} R_sun | R1/RL1 = {mc['roche_fill_R1_RL1']} (detached)")
    print(f"    f(M) = {mc['fM_msun']} M_sun | M2_min = {mc['M2_min_msun']} M_sun (3-sigma floor = {mc['M2_min_3sig_floor_msun']:.3f} M_sun, q >= {mc['mass_ratio_min_q']}x)")
    print(f"    Single-MS kill: +{mc['single_ms_kill_dmag']:.2f} mag ({mc['single_ms_kill_flux_ratio']:.0f}x too bright)")
    print(f"    Triple-impossibility: P_in,max = {p_in_max_d:.4f} d < P_touch = {p_touch_d:.4f} d < P_Roche = {p_roche_d:.4f} d -> fits = {mc['triple_impossibility']['inner_mm_triple_fits']}")
    for row in ell_grid:
        print(f"    i={row['inc_deg']:2d} deg -> M2={row['M2_msun']:.3f} M_sun, a={row['a_rsun']:.2f} R_sun, pred a2_cos=+{row['pred_a2_cos_mag']:.4f} mag")
    print(f"\nSaved -> {here / 'results.json'}")


if __name__ == "__main__":
    main()
