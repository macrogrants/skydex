#!/usr/bin/env python3
"""
Standalone pure-NumPy offline verifier (v2.0) for the Static VIM-Blend &
Scan-Angle Harmonic Audit of Kaczmarek et al. (2026, arXiv:2612.06217v1).

Fixes and guarantees:
- Pure Python standard library + NumPy only (`python3 -I`, RC = 0).
- Clips >5-sigma OOT photometric glitches cleanly before coupled fitting.
- Enforces strictly physical non-negative blending (0.02 <= f_s <= 1.0) in
  apples-to-apples Luminous-Lens (K26 Eq. 7+8) vs Static VIM comparisons.
- Evaluates BOTH free-angle and physically locked (vec(pi_E) || vec(mu_rel)) GR.
- Scales ONLY astrometric chi2 by max(1, rchi2_joint_as); reports exact 2-dof
  chi2_2 p-values and equivalent Gaussian sigma alongside 1D theta_E/sigma.
- Propagates exact 1-sigma uncertainty on PA_VIM (never hiding large PA errors).
- Evaluates Anubysia across the full diluted-GR free-f_s degeneracy curve
  (f_s in [0.25, 1.00]) and runs a 5,000-trial parametric bootstrap directly
  under H_0 = Pure Dark GR (not zero-signal noise).
- Evaluates Donnisia with its actual 97 Gaia DR4 EpochPhotometry points and
  parallax (~0.55) across 5p vs 5p+3,5psi.

Run with:
    python3 -I findings/code/gaia-dr4-microlensing-bh-vim-harmonic-audit/verify_gaia_dr4_bh_vim_audit.py
"""

import json
import math
import os
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE_PATH = os.path.join(HERE, "gaia_dr4_bh_vim_audit_bundle.json")
RESULTS_PATH = os.path.join(HERE, "results.json")


def nelder_mead(f, x0, steps=None, maxiter=1600, tol=1e-4):
    x0 = np.asarray(x0, dtype=float)
    n = len(x0)
    if steps is None:
        steps = np.where(np.abs(x0) > 1e-4, 0.08 * np.abs(x0), 0.05)
    simplex = np.zeros((n + 1, n), dtype=float)
    simplex[0] = x0
    for i in range(n):
        simplex[i + 1] = x0
        simplex[i + 1, i] += steps[i]
    fvals = np.array([f(v) for v in simplex], dtype=float)
    for _ in range(maxiter):
        order = np.argsort(fvals)
        simplex, fvals = simplex[order], fvals[order]
        if fvals[-1] - fvals[0] < tol and np.max(np.abs(simplex[1:] - simplex[0])) < tol:
            break
        centroid = np.mean(simplex[:-1], axis=0)
        xr = centroid + (centroid - simplex[-1])
        fr = f(xr)
        if fvals[0] <= fr < fvals[-2]:
            simplex[-1], fvals[-1] = xr, fr
        elif fr < fvals[0]:
            xe = centroid + 2.0 * (xr - centroid)
            fe = f(xe)
            simplex[-1], fvals[-1] = (xe, fe) if fe < fr else (xr, fr)
        else:
            xc = centroid + 0.5 * (simplex[-1] - centroid)
            fc = f(xc)
            if fc < fvals[-1]:
                simplex[-1], fvals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    simplex[i] = simplex[0] + 0.5 * (simplex[i] - simplex[0])
                    fvals[i] = f(simplex[i])
    idx = int(np.argmin(fvals))
    return simplex[idx], float(fvals[idx])


def wls(X, y, w):
    XtW = X.T * w
    cov = np.linalg.pinv(XtW @ X)
    beta = cov @ (XtW @ y)
    res = y - X @ beta
    chi2 = float(np.sum((res ** 2) * w))
    return chi2, beta, cov, res


def p_to_sigma_2sided(p):
    if p <= 0.0:
        return 12.0
    if p >= 1.0:
        return 0.0
    lo, hi = 0.0, 20.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if math.erfc(mid / math.sqrt(2.0)) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def chi2_2dof_stats(dchi2):
    d = max(0.0, float(dchi2))
    p = math.exp(-0.5 * d)
    return round(p, 6), round(p_to_sigma_2sided(p), 2)


def build_design(t, psi, pf, mode):
    dt = (t - 2739.375) / 365.25
    sa, ca = np.sin(psi), np.cos(psi)
    X5 = np.column_stack([sa, ca, dt * sa, dt * ca, pf])
    if mode == "5p":
        return X5
    if mode == "5p+35":
        return np.column_stack([X5, np.sin(3.0 * psi), np.cos(3.0 * psi), np.sin(5.0 * psi), np.cos(5.0 * psi)])
    if mode == "5p+25":
        cols = [X5]
        for k in (2, 3, 4, 5):
            cols.extend([np.sin(k * psi), np.cos(k * psi)])
        return np.column_stack(cols)
    if mode == "5p+27":
        cols = [X5]
        for k in (2, 3, 4, 5, 6, 7):
            cols.extend([np.sin(k * psi), np.cos(k * psi)])
        return np.column_stack(cols)
    raise ValueError(mode)


def collapse_daily(t, psi, pf, y, e, sN, sE, gap=0.75):
    order = np.argsort(t)
    t, psi, pf, y, e, sN, sE = t[order], psi[order], pf[order], y[order], e[order], sN[order], sE[order]
    groups = []
    cur = [0]
    for i in range(1, len(t)):
        if t[i] - t[cur[-1]] < gap:
            cur.append(i)
        else:
            groups.append(cur)
            cur = [i]
    groups.append(cur)
    out = []
    for g in groups:
        w = 1.0 / (e[g] ** 2)
        sw = np.sum(w)
        out.append((
            float(np.sum(w * t[g]) / sw),
            float(np.arctan2(np.sum(w * np.sin(psi[g])), np.sum(w * np.cos(psi[g])))),
            float(np.sum(w * pf[g]) / sw),
            float(np.sum(w * y[g]) / sw),
            float(1.0 / np.sqrt(sw)),
            float(np.sum(w * sN[g]) / sw),
            float(np.sum(w * sE[g]) / sw),
        ))
    arr = np.asarray(out, dtype=float)
    return arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4], arr[:, 5], arr[:, 6]


def vec_norm_and_pa_err(v2, cov22, scale=1.0):
    dE, dN = float(v2[0]), float(v2[1])
    amp = math.hypot(dE, dN)
    cov_s = cov22 * scale
    if amp < 1e-9:
        return 0.0, math.sqrt(max(1e-18, float(np.trace(cov_s)) * 0.5)), 0.0, 180.0
    gv = np.array([dE / amp, dN / amp])
    se_amp = math.sqrt(max(1e-18, float(gv @ cov_s @ gv)))
    pa = math.degrees(math.atan2(dE, dN)) % 360.0
    g_pa = np.array([dN / (amp ** 2), -dE / (amp ** 2)])
    se_pa = min(180.0, math.degrees(math.sqrt(max(0.0, float(g_pa @ cov_s @ g_pa)))))
    return amp, se_amp, pa, se_pa


def angle_diff_mod180(a, b):
    d = abs((a % 180.0) - (b % 180.0))
    return min(d, 180.0 - d)


def clean_phot(target):
    """Load Gaia DR4 EpochPhotometry and clip >5-sigma OOT flux glitches cleanly."""
    k26 = target["k26"]
    t0_i, tE_i = float(k26["t0_init"]), float(k26["tE"])
    raw = target["gaia_phot"]
    arr_p = np.asarray([[r[0], r[1], r[2], r[3], r[6], r[7]] for r in raw], dtype=float)
    m_oot = np.abs(arr_p[:, 0] - t0_i) > 2.5 * tE_i
    med_f = float(np.median(arr_p[m_oot, 1])) if np.sum(m_oot) >= 5 else float(np.median(arr_p[:, 1]))
    mad_f = 1.4826 * float(np.median(np.abs(arr_p[m_oot, 1] - med_f))) if np.sum(m_oot) >= 5 else 0.01 * med_f
    keep = (~m_oot) | (np.abs(arr_p[:, 1] - med_f) < 5.0 * np.hypot(arr_p[:, 2], max(mad_f, 0.005 * med_f)))
    n_dropped = int(np.sum(~keep))
    ap = arr_p[keep]
    gt, gf, gfe, gm, sNg, sEg = ap[:, 0], ap[:, 1], ap[:, 2], ap[:, 3], ap[:, 4], ap[:, 5]
    m_oot2 = np.abs(gt - t0_i) > 2.5 * tE_i
    f0 = float(np.median(gf[m_oot2])) if np.sum(m_oot2) >= 5 else float(np.median(gf))
    y_g = gf / f0
    mad_y = 1.4826 * float(np.median(np.abs(y_g[m_oot2] - np.median(y_g[m_oot2])))) if np.sum(m_oot2) >= 8 else 0.005
    e_g = np.hypot(gfe / f0, max(0.005, mad_y) * y_g)
    return gt, y_g, e_g, gm, sNg, sEg, n_dropped, raw


def linear_shootout(t, psi, pf, y, e, sN, sE, t0, tE, u0, pN, pE, mode, fs_val=1.0):
    Xb = build_design(t, psi, pf, mode)
    sa, ca = np.sin(psi), np.cos(psi)
    w = 1.0 / (e ** 2)
    tau = (t - t0) / tE + pN * sN + pE * sE
    beta = u0 - pN * sE + pE * sN
    u2 = tau ** 2 + beta ** 2 + 1e-12
    u = np.sqrt(u2)
    A = (u2 + 2.0) / (u * np.sqrt(u2 + 4.0))
    dil = (fs_val * A) / (fs_val * A + 1.0 - fs_val)
    gp, gq = dil * tau / (u2 + 2.0), dil * beta / (u2 + 2.0)
    vim = (fs_val * (A - 1.0)) / (fs_val * A + 1.0 - fs_val)

    cn, _, _, _ = wls(Xb, y, w)
    cg, bg, covg, _, _ = min((wls(np.column_stack([Xb, gp * sa - s * gq * ca, gp * ca + s * gq * sa]), y, w) + (s,) for s in (1.0, -1.0)), key=lambda z: z[0])
    cv, bv, covv, _ = wls(np.column_stack([Xb, vim * sa, vim * ca]), y, w)
    cj, bj, covj, _, _ = min((wls(np.column_stack([Xb, gp * sa - s * gq * ca, gp * ca + s * gq * sa, vim * sa, vim * ca]), y, w) + (s,) for s in (1.0, -1.0)), key=lambda z: z[0])

    dof_j = max(1, len(t) - Xb.shape[1] - 4)
    r2_j = cj / dof_j
    sc = max(1.0, r2_j)
    r2_v = cv / max(1, len(t) - Xb.shape[1] - 2)
    sc_v = max(1.0, r2_v)

    th_g, eth_g, _, _ = vec_norm_and_pa_err(bg[-2:], covg[-2:, -2:], scale=sc)
    th_j, eth_j, _, _ = vec_norm_and_pa_err(bj[-4:-2], covj[-4:-2, -4:-2], scale=sc)
    d_vim, se_dvim, pa_vim, se_pa_vim = vec_norm_and_pa_err(bv[-2:], covv[-2:, -2:], scale=sc_v)
    gr_on_vim = (cv - cj) / sc
    p2, z2 = chi2_2dof_stats(gr_on_vim)

    return {
        "N": int(len(t)),
        "chi2_null": round(cn, 2),
        "chi2_gr": round(cg, 2),
        "chi2_vim": round(cv, 2),
        "chi2_joint": round(cj, 2),
        "rchi2_joint": round(r2_j, 3),
        "dx_gr_null": round((cn - cg) / sc, 2),
        "gr_minus_vim": round((cv - cg) / sc, 2),
        "gr_minus_vim_raw": round(cv - cg, 2),
        "gr_on_vim": round(gr_on_vim, 2),
        "gr_on_vim_p2dof": p2,
        "gr_on_vim_z2dof": z2,
        "vim_on_gr": round((cg - cj) / sc, 2),
        "thE_gr": round(th_g, 3),
        "ethE_gr": round(eth_g, 3),
        "thE_joint": round(th_j, 3),
        "ethE_joint": round(eth_j, 3),
        "snr_joint_1d": round(th_j / max(eth_j, 1e-9), 2),
        "d_vim_mas": round(d_vim, 3),
        "se_d_vim_mas": round(se_dvim, 3),
        "vim_peak_mas": round(d_vim * float(np.max(vim)), 3),
        "pa_vim_deg": round(pa_vim, 1),
        "se_pa_vim_deg": round(se_pa_vim, 1),
        "pa_vim_mod180_deg": round(pa_vim % 180.0, 1),
    }


def coupled_shootout(target, dataset_key, mode):
    """Coupled nonlinear phot + ast shootout with physical non-negative blending,
    proper astrometry-only rchi2 scaling, and locked (pi_E || mu_rel) check."""
    k26 = target["k26"]
    t0_i, tE_i, u0_i = float(k26["t0_init"]), float(k26["tE"]), float(k26["u0_init"])
    arr_a = np.asarray(target[dataset_key], dtype=float)
    t_a, psi_a, pf_a, y_a, e_a0 = arr_a[:, 0], np.radians(arr_a[:, 1]), arr_a[:, 2], arr_a[:, 3], arr_a[:, 4]
    sNa, sEa = arr_a[:, -2], arr_a[:, -1]
    sa, ca = np.sin(psi_a), np.cos(psi_a)

    X9 = build_design(t_a, psi_a, pf_a, "5p+35")
    m_oot_a = np.abs(t_a - t0_i) > 2.2 * tE_i
    w0 = 1.0 / (e_a0 ** 2)
    c9o, _, _, _ = wls(X9[m_oot_a], y_a[m_oot_a], w0[m_oot_a])
    infl = max(1.0, math.sqrt(c9o / max(1, int(np.sum(m_oot_a)) - 9)))
    e_a = e_a0 * infl
    w_a = 1.0 / (e_a ** 2)
    Xb = build_design(t_a, psi_a, pf_a, mode)

    gt, y_g, e_g, _, sNg, sEg, n_phot_clip, _ = clean_phot(target)
    wg = 1.0 / (e_g ** 2)

    def eval_mod(p, kind, locked_sign=None, detail=False):
        if kind in ("lum", "vim_free"):
            t0, tE, u0, pN, pE, fs = p
            if not (0.02 <= fs <= 1.0):
                return (1e12, {}) if detail else 1e12
        else:
            t0, tE, u0, pN, pE = p
            fs = 1.0
        pe = math.hypot(pN, pE)
        if not (20.0 < tE < 450.0 and 0.01 < abs(u0) < 2.2 and abs(t0 - t0_i) < 120.0 and pe < 1.5):
            return (1e12, {}) if detail else 1e12
        if locked_sign is not None and pe < 1e-4:
            return (1e12, {}) if detail else 1e12

        tau_g = (gt - t0) / tE + pN * sNg + pE * sEg
        beta_g = u0 - pN * sEg + pE * sNg
        ug = np.sqrt(tau_g ** 2 + beta_g ** 2 + 1e-12)
        Ag = (ug ** 2 + 2.0) / (ug * np.sqrt(ug ** 2 + 4.0))
        mod_g = fs * Ag + (1.0 - fs)
        F0_hat = float(np.sum(wg * y_g * mod_g) / np.sum(wg * mod_g ** 2))
        c_ph = float(np.sum(wg * (y_g - F0_hat * mod_g) ** 2))

        tau_a = (t_a - t0) / tE + pN * sNa + pE * sEa
        beta_a = u0 - pN * sEa + pE * sNa
        u2_a = tau_a ** 2 + beta_a ** 2 + 1e-12
        u_a = np.sqrt(u2_a)
        Aa = (u2_a + 2.0) / (u_a * np.sqrt(u2_a + 4.0))
        gp, gq = tau_a / (u2_a + 2.0), beta_a / (u2_a + 2.0)
        vim_f = (fs * (Aa - 1.0)) / (fs * Aa + (1.0 - fs))

        if kind == "null":
            c_as, _, _, _ = wls(Xb, y_a, w_a)
            det = {"c_ph": c_ph, "c_as": c_as, "fs": fs}
        elif kind == "gr":
            c_as, ba, cov, _ = min((wls(np.column_stack([Xb, gp * sa - s * gq * ca, gp * ca + s * gq * sa]), y_a, w_a) for s in (1.0, -1.0)), key=lambda z: z[0])
            th, eth, _, _ = vec_norm_and_pa_err(ba[-2:], cov[-2:, -2:])
            det = {"c_ph": c_ph, "c_as": c_as, "fs": fs, "thE": th, "ethE": eth}
        elif kind == "gr_locked":
            cE_h, cN_h = locked_sign * pE / pe, locked_sign * pN / pe
            best_l = (1e12, 0.0, 1.0)
            for s in (1.0, -1.0):
                col = cE_h * (gp * sa - s * gq * ca) + cN_h * (gp * ca + s * gq * sa)
                cl, bl, covl, _ = wls(np.column_stack([Xb, col]), y_a, w_a)
                if float(bl[-1]) > 0.0 and cl < best_l[0]:
                    best_l = (cl, float(bl[-1]), math.sqrt(max(1e-18, float(covl[-1, -1]))))
            c_as, th, eth = best_l
            det = {"c_ph": c_ph, "c_as": c_as, "fs": fs, "thE": th, "ethE": eth}
        elif kind == "lum":
            fac = (fs * Aa) / (fs * Aa + 1.0 - fs) * (1.0 + 1.0 / (u2_a + 2.0)) - fs
            lp, lq = fac * tau_a, fac * beta_a
            c_as, ba, cov, _ = min((wls(np.column_stack([Xb, lp * sa - s * lq * ca, lp * ca + s * lq * sa]), y_a, w_a) for s in (1.0, -1.0)), key=lambda z: z[0])
            th, eth, _, _ = vec_norm_and_pa_err(ba[-2:], cov[-2:, -2:])
            det = {"c_ph": c_ph, "c_as": c_as, "fs": fs, "thE": th, "ethE": eth}
        elif kind in ("vim", "vim_free"):
            c_as, ba, cov, _ = wls(np.column_stack([Xb, vim_f * sa, vim_f * ca]), y_a, w_a)
            d_v, se_dv, pa_v, se_pa = vec_norm_and_pa_err(ba[-2:], cov[-2:, -2:])
            det = {"c_ph": c_ph, "c_as": c_as, "fs": fs, "d_vim": d_v, "se_d_vim": se_dv,
                   "vim_peak": d_v * float(np.max(vim_f)), "pa_vim": pa_v, "se_pa_vim": se_pa, "cov_v": cov[-2:, -2:], "bv": ba[-2:]}
        elif kind == "joint":
            c_as, ba, cov, _ = min((wls(np.column_stack([Xb, gp * sa - s * gq * ca, gp * ca + s * gq * sa, vim_f * sa, vim_f * ca]), y_a, w_a) for s in (1.0, -1.0)), key=lambda z: z[0])
            th, eth, _, _ = vec_norm_and_pa_err(ba[-4:-2], cov[-4:-2, -4:-2])
            det = {"c_ph": c_ph, "c_as": c_as, "fs": fs, "thE": th, "ethE": eth}
        tot = c_ph + c_as
        return (tot, det) if detail else tot

    def opt(kind):
        best = (1e18, None, None)
        if kind in ("lum", "vim_free"):
            seeds = [
                [t0_i, tE_i,  u0_i, 0.0, 0.0, 0.98],
                [t0_i, tE_i, -u0_i, 0.0, 0.0, 0.98],
                [t0_i, min(280.0, tE_i * 1.7),  max(0.15, u0_i * 0.45), 0.0, 0.0, 0.35],
                [t0_i, min(280.0, tE_i * 1.7), -max(0.15, u0_i * 0.45), 0.0, 0.0, 0.35],
            ]
            steps = np.array([4.0, 9.0, 0.08, 0.04, 0.04, 0.12])
            for s in seeds:
                xo, fo = nelder_mead(lambda p: eval_mod(p, kind, None, False), s, steps=steps, maxiter=1300, tol=1e-3)
                if fo < best[0]:
                    best = (fo, xo, None)
        elif kind == "gr_locked":
            steps = np.array([4.0, 9.0, 0.08, 0.04, 0.04])
            pe_s = max(0.03, float(k26["piE"]))
            for sp in (-1.0, 1.0):
                for su in (1.0, -1.0):
                    for ang in (0, 90, 180, 270):
                        s = [t0_i, tE_i, su * u0_i, pe_s * math.cos(math.radians(ang)), pe_s * math.sin(math.radians(ang))]
                        xo, fo = nelder_mead(lambda p: eval_mod(p, "gr_locked", sp, False), s, steps=steps, maxiter=1000, tol=1e-3)
                        if fo < best[0]:
                            best = (fo, xo, sp)
        else:
            seeds = [
                [t0_i, tE_i,  u0_i,  0.0,  0.0],
                [t0_i, tE_i, -u0_i,  0.0,  0.0],
                [t0_i, tE_i,  0.40,  0.05, -0.05],
                [t0_i, tE_i, -0.40, -0.05,  0.05],
            ]
            steps = np.array([4.0, 9.0, 0.08, 0.04, 0.04])
            for s in seeds:
                xo, fo = nelder_mead(lambda p: eval_mod(p, kind, None, False), s, steps=steps, maxiter=1300, tol=1e-3)
                if fo < best[0]:
                    best = (fo, xo, None)
        tot, det = eval_mod(best[1], kind, best[2], True)
        det["tot"] = tot
        det["params"] = [round(float(v), 4) for v in best[1]]
        return det

    d_null = opt("null")
    d_gr = opt("gr")
    d_gr_lock = opt("gr_locked")
    d_vim = opt("vim")
    d_vim_free = opt("vim_free")
    d_jnt = opt("joint")
    d_lum = opt("lum")

    dof_j = max(1, len(t_a) - Xb.shape[1] - 4)
    r2_j = d_jnt["c_as"] / dof_j
    sc_as = max(1.0, r2_j)
    r2_v = d_vim["c_as"] / max(1, len(t_a) - Xb.shape[1] - 2)
    sc_v = max(1.0, r2_v)
    d_v, se_dv, pa_v, se_pa = vec_norm_and_pa_err(d_vim["bv"], d_vim["cov_v"], scale=sc_v)

    # Proper scaling: scale ONLY astrometric delta-chi2 by sc_as, leave calibrated photometric delta-chi2 unscaled!
    gr_minus_vim = (d_vim["c_as"] - d_gr["c_as"]) / sc_as + (d_vim["c_ph"] - d_gr["c_ph"])
    gr_lock_minus_vim = (d_vim["c_as"] - d_gr_lock["c_as"]) / sc_as + (d_vim["c_ph"] - d_gr_lock["c_ph"])
    lum_minus_vim = (d_vim_free["c_as"] - d_lum["c_as"]) / sc_as + (d_vim_free["c_ph"] - d_lum["c_ph"])
    gr_on_vim = (d_vim["c_as"] - d_jnt["c_as"]) / sc_as + (d_vim["c_ph"] - d_jnt["c_ph"])
    vim_on_gr = (d_gr["c_as"] - d_jnt["c_as"]) / sc_as + (d_gr["c_ph"] - d_jnt["c_ph"])
    p2_gv, z2_gv = chi2_2dof_stats(gr_on_vim)
    eth_j_sc = d_jnt["ethE"] * math.sqrt(sc_as)

    return {
        "N_ast": int(len(t_a)),
        "N_phot_clean": int(len(gt)),
        "N_phot_clipped": n_phot_clip,
        "oot_infl": round(infl, 3),
        "rchi2_joint_as": round(r2_j, 3),
        "as_null": round(d_null["c_as"], 2),
        "ph_null": round(d_null["c_ph"], 2),
        "as_gr": round(d_gr["c_as"], 2),
        "as_gr_locked": round(d_gr_lock["c_as"], 2),
        "as_lum_eq78": round(d_lum["c_as"], 2),
        "lum_fs": round(d_lum["fs"], 3),
        "as_vim": round(d_vim["c_as"], 2),
        "as_vim_free": round(d_vim_free["c_as"], 2),
        "vim_free_fs": round(d_vim_free["fs"], 3),
        "as_joint": round(d_jnt["c_as"], 2),
        "gr_minus_vim": round(gr_minus_vim, 2),
        "gr_locked_minus_vim": round(gr_lock_minus_vim, 2),
        "gr_minus_vim_raw": round(d_vim["tot"] - d_gr["tot"], 2),
        "lum_minus_vim": round(lum_minus_vim, 2),
        "gr_on_vim": round(gr_on_vim, 2),
        "gr_on_vim_p2dof": p2_gv,
        "gr_on_vim_z2dof": z2_gv,
        "vim_on_gr": round(vim_on_gr, 2),
        "thE_gr": round(d_gr["thE"], 3),
        "ethE_gr": round(d_gr["ethE"] * math.sqrt(sc_as), 3),
        "thE_gr_locked": round(d_gr_lock["thE"], 3),
        "thE_joint": round(d_jnt["thE"], 3),
        "ethE_joint": round(eth_j_sc, 3),
        "snr_joint_1d": round(d_jnt["thE"] / max(eth_j_sc, 1e-9), 2),
        "d_vim_mas": round(d_v, 3),
        "se_d_vim_mas": round(se_dv, 3),
        "vim_peak_mas": round(d_vim["vim_peak"], 3),
        "pa_vim_deg": round(pa_v, 1),
        "se_pa_vim_deg": round(se_pa, 1),
        "pa_vim_mod180_deg": round(pa_v % 180.0, 1),
        "params_gr": d_gr["params"],
        "params_gr_locked": d_gr_lock["params"],
        "params_vim": d_vim["params"],
    }, (t_a, psi_a, pf_a, y_a, e_a, sNa, sEa)


def lodo_and_h0_gr_bootstrap(t, psi, pf, y, e, sN, sE, params_gr, prefer="vim", n_boot=5000, seed=20261219):
    """Leave-One-Day-Out jackknife AND exact parametric bootstrap under H_0 = Pure Dark GR."""
    t0, tE, u0, pN, pE = params_gr
    X9 = build_design(t, psi, pf, "5p+35")
    sa, ca = np.sin(psi), np.cos(psi)
    w = 1.0 / (e ** 2)
    tau = (t - t0) / tE + pN * sN + pE * sE
    beta = u0 - pN * sE + pE * sN
    u2 = tau ** 2 + beta ** 2 + 1e-12
    u = np.sqrt(u2)
    A = (u2 + 2.0) / (u * np.sqrt(u2 + 4.0))
    gp, gq = tau / (u2 + 2.0), beta / (u2 + 2.0)
    vim = (A - 1.0) / A

    # LODO jackknife across all in-event days (|t - t0| < 1.8 * tE)
    day_ids = np.zeros(len(t), dtype=int)
    cur = 0
    for i in range(1, len(t)):
        if t[i] - t[i - 1] >= 0.75:
            cur += 1
        day_ids[i] = cur
    in_days = sorted(set(day_ids[np.abs(t - t0) < 1.8 * tE]))
    lodo_vals = []
    for d in in_days:
        m = day_ids != d
        rd = linear_shootout(t[m], psi[m], pf[m], y[m], e[m], sN[m], sE[m], t0, tE, u0, pN, pE, "5p+35")
        val = -rd["gr_minus_vim"] if prefer == "vim" else rd["gr_minus_vim"]
        lodo_vals.append({"drop_t": round(float(np.mean(t[day_ids == d])), 2), "stat": round(val, 2)})
    worst = min(lodo_vals, key=lambda r: r["stat"])

    # Fit observed Pure Dark GR (H_0 truth for parametric bootstrap!)
    cg, bg, _, _, sg = min((wls(np.column_stack([X9, gp * sa - s * gq * ca, gp * ca + s * gq * sa]), y, w) + (s,) for s in (1.0, -1.0)), key=lambda z: z[0])
    cv, _, _, _ = wls(np.column_stack([X9, vim * sa, vim * ca]), y, w)
    cj = min(wls(np.column_stack([X9, gp * sa - s * gq * ca, gp * ca + s * gq * sa, vim * sa, vim * ca]), y, w)[0] for s in (1.0, -1.0))
    dof_j = max(1, len(t) - 13)
    r2_j = cj / dof_j
    sc_obs = max(1.0, r2_j)
    obs_stat = ((cg - cv) / sc_obs) if prefer == "vim" else ((cv - cg) / sc_obs)

    # Simulate 5,000 realizations under H_0 = Pure Dark GR (or H_0 = Pure VIM for Izanamisia positive control!)
    if prefer == "vim":
        y_h0 = np.column_stack([X9, gp * sa - sg * gq * ca, gp * ca + sg * gq * sa]) @ bg
        h0_name = "H0=PureDarkGR"
    else:
        _, bv, _, _ = wls(np.column_stack([X9, vim * sa, vim * ca]), y, w)
        y_h0 = np.column_stack([X9, vim * sa, vim * ca]) @ bv
        h0_name = "H0=PureStaticVIM"

    sig_noise = e * math.sqrt(sc_obs)
    sw = 1.0 / e
    def pmat(X):
        Q, _ = np.linalg.qr(X * sw[:, None])
        return Q
    Qgp = pmat(np.column_stack([X9, gp * sa - gq * ca, gp * ca + gq * sa]))
    Qgm = pmat(np.column_stack([X9, gp * sa + gq * ca, gp * ca - gq * sa]))
    Qv  = pmat(np.column_stack([X9, vim * sa, vim * ca]))
    Qjp = pmat(np.column_stack([X9, gp * sa - gq * ca, gp * ca + gq * sa, vim * sa, vim * ca]))
    Qjm = pmat(np.column_stack([X9, gp * sa + gq * ca, gp * ca - gq * sa, vim * sa, vim * ca]))

    rng = np.random.default_rng(seed)
    Ysim = (y_h0[None, :] + rng.normal(0.0, sig_noise[None, :], size=(n_boot, len(t)))) * sw[None, :]
    y2 = np.sum(Ysim ** 2, axis=1)
    c_gr = np.minimum(y2 - np.sum((Ysim @ Qgp) ** 2, axis=1), y2 - np.sum((Ysim @ Qgm) ** 2, axis=1))
    c_vm = y2 - np.sum((Ysim @ Qv) ** 2, axis=1)
    c_jn = np.minimum(y2 - np.sum((Ysim @ Qjp) ** 2, axis=1), y2 - np.sum((Ysim @ Qjm) ** 2, axis=1))
    sc_sim = np.maximum(1.0, c_jn / dof_j)
    sim_stat = ((c_gr - c_vm) / sc_sim) if prefer == "vim" else ((c_vm - c_gr) / sc_sim)
    n_exc = int(np.sum(sim_stat >= obs_stat))

    return {
        "n_in_days": len(in_days),
        "lodo_min_stat": worst["stat"],
        "lodo_worst_drop_t": worst["drop_t"],
        "h0_model": h0_name,
        "obs_stat": round(obs_stat, 2),
        "boot_n_trials": n_boot,
        "boot_exceedances": n_exc,
        "boot_p": round((n_exc + 1) / (n_boot + 1), 6) if n_exc == 0 else round(n_exc / n_boot, 6),
        "boot_median": round(float(np.median(sim_stat)), 2),
        "boot_p95": round(float(np.percentile(sim_stat, 95)), 2),
        "boot_max": round(float(np.max(sim_stat)), 2),
    }


def anubysia_deep_diagnostics(tgt, arr_ag, c_agis_35):
    """Diluted-GR free-f_s degeneracy grid, BP-RP chromaticity, in-event table, and DR3-subset PM test."""
    t, psi, pf, y, e, sN, sE = arr_ag
    sa, ca = np.sin(psi), np.cos(psi)
    X9 = build_design(t, psi, pf, "5p+35")
    w = 1.0 / (e ** 2)
    gt, y_g, e_g, _, sNg, sEg, n_clip, raw_ph = clean_phot(tgt)
    wg = 1.0 / (e_g ** 2)

    # 1. Free-f_s diluted-GR Joint GR+VIM degeneracy scan!
    fs_grid = []
    for fs_v in (1.00, 0.95, 0.90, 0.80, 0.60, 0.40, 0.25):
        def f_ph(p):
            t0x, tEx, u0x, pNx, pEx = p
            if not (20 < tEx < 500 and 0.01 < abs(u0x) < 2.2 and abs(t0x - 2627.1) < 60 and math.hypot(pNx, pEx) < 0.8):
                return 1e12
            tg = (gt - t0x) / tEx + pNx * sNg + pEx * sEg
            bg = u0x - pNx * sEg + pEx * sNg
            ug = np.sqrt(tg ** 2 + bg ** 2 + 1e-12)
            Ag = (ug ** 2 + 2.0) / (ug * np.sqrt(ug ** 2 + 4.0))
            mod = fs_v * Ag + (1.0 - fs_v)
            F0 = float(np.sum(wg * y_g * mod) / np.sum(wg * mod ** 2))
            return float(np.sum(wg * (y_g - F0 * mod) ** 2))

        p_opt, c_ph = nelder_mead(f_ph, [2627.1, 86.4 / math.sqrt(fs_v), 0.63 * fs_v, -0.04, 0.0],
                                  steps=np.array([3.0, 10.0, 0.08, 0.04, 0.04]), maxiter=1500)
        ls = linear_shootout(t, psi, pf, y, e, sN, sE, *p_opt, "5p+35", fs_val=fs_v)
        rho = round(ls["d_vim_mas"] / (1.0 - fs_v), 1) if fs_v < 1.0 else None
        fs_grid.append({
            "fs": fs_v, "c_ph": round(c_ph, 2), "tE": round(float(p_opt[1]), 1), "u0": round(float(p_opt[2]), 3),
            "gr_minus_vim": ls["gr_minus_vim"], "gr_on_vim": ls["gr_on_vim"], "gr_on_vim_z2dof": ls["gr_on_vim_z2dof"],
            "thE_joint_diluted": ls["thE_joint"], "ethE_joint_diluted": ls["ethE_joint"],
            "d_vim_mas": ls["d_vim_mas"], "rho_blend_mas": rho
        })

    # 2. BP-RP chromaticity (clean epochs, |BP-RP - med| < 0.8)
    ph_c = np.asarray([[r[0], r[4], r[5]] for r in raw_ph if r[4] is not None and r[5] is not None], dtype=float)
    bprp = ph_c[:, 1] - ph_c[:, 2]
    med_b = float(np.median(bprp))
    m_base = (np.abs(ph_c[:, 0] - 2627.1) > 250.0) & (np.abs(bprp - med_b) < 0.8)
    m_peak = (np.abs(ph_c[:, 0] - 2627.1) < 50.0) & (np.abs(bprp - med_b) < 0.8)
    mu_b, se_b = float(np.mean(bprp[m_base])), float(np.std(bprp[m_base]) / math.sqrt(np.sum(m_base)))
    mu_p, se_p = float(np.mean(bprp[m_peak])), float(np.std(bprp[m_peak]) / math.sqrt(np.sum(m_peak)))
    dbr = mu_p - mu_b; sdbr = math.hypot(se_p, se_b)

    # 3. Exact DR3-subset (t <= 2704.5) synthetic Pure VIM vs Pure GR proper-motion pull!
    m_dr3 = t <= 2704.5
    X5 = build_design(t, psi, pf, "5p")
    w0 = 1.0 / (np.asarray(tgt["transits_agis"], dtype=float)[:, 4] ** 2)
    t0v, tEv, u0v, pNv, pEv = c_agis_35["params_vim"]
    tv = (t - t0v) / tEv + pNv * sN + pEv * sE; bv_ = u0v - pNv * sE + pEv * sN
    u2v = tv ** 2 + bv_ ** 2 + 1e-12; Av = (u2v + 2.0) / (np.sqrt(u2v) * np.sqrt(u2v + 4.0))
    vim_v = (Av - 1.0) / Av
    _, b_vim, _, _ = wls(np.column_stack([X9, vim_v * sa, vim_v * ca]), y, w)
    y_syn_vim = b_vim[-2] * vim_v * sa + b_vim[-1] * vim_v * ca

    t0g, tEg, u0g, pNg, pEg = c_agis_35["params_gr"]
    tg = (t - t0g) / tEg + pNg * sN + pEg * sE; bg_ = u0g - pNg * sE + pEg * sN
    u2g = tg ** 2 + bg_ ** 2 + 1e-12; gpg, gqg = tg / (u2g + 2.0), bg_ / (u2g + 2.0)
    _, b_gr, _, _, sg = min((wls(np.column_stack([X9, gpg * sa - s * gqg * ca, gpg * ca + s * gqg * sa]), y, w) + (s,) for s in (1.0, -1.0)), key=lambda z: z[0])
    y_syn_gr = b_gr[-2] * (gpg * sa - sg * gqg * ca) + b_gr[-1] * (gpg * ca + sg * gqg * sa)

    def dr3_dpm(ysig):
        _, b3, _, _ = wls(X5[m_dr3], ysig[m_dr3], w0[m_dr3])
        _, b4, _, _ = wls(X5, ysig, w0)
        return round(float(b3[2] - b4[2]), 3), round(float(b3[3] - b4[3]), 3)

    dpm_cat = (round(tgt["dr3"]["pmra"] - tgt["dr4"]["pmra"], 3), round(tgt["dr3"]["pmdec"] - tgt["dr4"]["pmdec"], 3))
    dpm_obs_ep = dr3_dpm(y)
    dpm_vim_syn = dr3_dpm(y_syn_vim)
    dpm_gr_syn = dr3_dpm(y_syn_gr)

    # 4. Exact in-event sign-aligned epochs table (matches Figure Panel B 1-to-1!)
    y_sub = y - X9 @ b_vim[:9]
    pa_v_rad = math.radians(c_agis_35["pa_vim_deg"])
    in_ep = []
    for i in range(len(t)):
        dte = (t[i] - t0v) / tEv
        if abs(dte) < 1.2:
            pr = math.cos(psi[i] - pa_v_rad)
            sg_p = 1.0 if pr >= 0 else -1.0
            vp = (b_vim[-2] * sa[i] + b_vim[-1] * ca[i]) * vim_v[i]
            in_ep.append({
                "t": round(float(t[i]), 2), "dt_tE": round(float(dte), 2),
                "psi_deg": round(math.degrees(psi[i]), 1), "cos_psi_PA": round(pr, 2),
                "sgn_y_sub": round(float(sg_p * y_sub[i]), 3), "e": round(float(e[i]), 3),
                "sgn_vim_pred": round(float(sg_p * vp), 3)
            })

    return {
        "diluted_fs_degeneracy_grid": fs_grid,
        "bprp_chromaticity": {
            "N_base": int(np.sum(m_base)), "mean_base": round(mu_b, 4), "se_base": round(se_b, 4),
            "N_peak": int(np.sum(m_peak)), "mean_peak": round(mu_p, 4), "se_peak": round(se_p, 4),
            "delta_bprp_mag": round(dbr, 4), "se_delta": round(sdbr, 4), "snr": round(dbr / max(sdbr, 1e-9), 2)
        },
        "dr3_subset_pm_compression": {
            "n_dr3_transits": int(np.sum(m_dr3)),
            "catalog_dr3_minus_dr4_mas_yr": list(dpm_cat),
            "local_epoch_dr3_minus_dr4_mas_yr": list(dpm_obs_ep),
            "synthetic_pure_vim_mas_yr": list(dpm_vim_syn),
            "synthetic_pure_gr_mas_yr": list(dpm_gr_syn),
        },
        "in_event_epochs": in_ep,
    }


def velysia_deep_diagnostics(tgt, arr_ag):
    """Ellipsoidal OOT variability, t=2865.86 mp=0 window-spike audit, and AGIS-minus-1 check."""
    raw_ph = tgt["gaia_phot"]
    ph = np.asarray([[r[0], r[1], r[2], r[3]] for r in raw_ph], dtype=float)
    m_oot = np.abs(ph[:, 0] - 2948.0) > 300.0
    oof, oofe, oog = ph[m_oot, 1], ph[m_oot, 2], ph[m_oot, 3]
    r2_oot_phot = float(np.sum(((oof - np.median(oof)) / oofe) ** 2)) / max(1, len(oof) - 1)

    arr_raw = np.asarray(tgt["transits_agis"], dtype=float)
    t, psi, pf, y, e, sN, sE = arr_ag
    X9 = build_design(t, psi, pf, "5p+35")
    _, _, _, r9 = wls(X9, y, 1.0 / (arr_raw[:, 4] ** 2))
    idx_spike = int(np.argmin(np.abs(t - 2865.86)))
    spike_info = {
        "t": round(float(t[idx_spike]), 2), "psi_deg": round(float(arr_raw[idx_spike, 1]), 2),
        "res_5p35_mas": round(float(r9[idx_spike]), 3), "z_5p35": round(float(r9[idx_spike] / arr_raw[idx_spike, 4]), 2),
        "mp_flag": int(arr_raw[idx_spike, 7]), "bl_flag": int(arr_raw[idx_spike, 8]),
        "n_transits_in_3day_sweep_2863_2867": int(np.sum((t >= 2863.0) & (t <= 2867.5))),
        "n_post_peak_epochs_gt_2948": int(np.sum((t > 2948.0) & (t < 3120.0))),
    }
    return {
        "oot_ellipsoidal_variability": {
            "N_oot": int(np.sum(m_oot)), "std_mag": round(float(np.std(oog)), 4),
            "ptp_mag": round(float(np.ptp(oog)), 4), "rchi2_vs_constant": round(r2_oot_phot, 2)
        },
        "window_spike_t2865_86": spike_info,
    }


def main():
    t_start = time.time()
    with open(BUNDLE_PATH, "r") as f:
        bundle = json.load(f)

    results = {
        "schema_version": "2.0",
        "audit_target": bundle["audit_target"],
        "total_published_candidates": len(bundle["catalog_28_screening_ledger"]),
        "astrometrically_audited": sum(1 for r in bundle["catalog_28_screening_ledger"] if r["status"] != "EA_HTTP500"),
        "deep_gold_silver_bronze": {},
        "harmonic_collapse_showcase": {},
        "anubysia_diagnostics": {},
        "velysia_diagnostics": {},
    }

    print("=" * 102)
    print("GAIA DR4 MICROLENSING BH VIM-BLEND & HARMONIC AUDIT v2.0 (Kaczmarek et al. 2026, arXiv:2612.06217)")
    print("=" * 102)

    for tgt in bundle["deep_targets"]:
        nm = tgt["name"]
        tier = tgt["tier"]
        k26 = tgt["k26"]

        if nm == "Donnisia":
            # Full coupled fit with actual 97 Gaia DR4 EpochPhotometry points + parallax (~0.55)!
            d5_ag, _ = coupled_shootout(tgt, "transits_agis", "5p")
            d35_ag, _ = coupled_shootout(tgt, "transits_agis", "5p+35")
            d5_k2, _ = coupled_shootout(tgt, "transits_k26_sec2", "5p")
            d35_k2, _ = coupled_shootout(tgt, "transits_k26_sec2", "5p+35")
            # Also evaluate exact K26 |piE|=0.550, tE=103.0 astrometric harmonic suppression
            arr = np.asarray(tgt["transits_agis"], dtype=float)
            t, psi, pf, y, e0, sN, sE = arr[:, 0], np.radians(arr[:, 1]), arr[:, 2], arr[:, 3], arr[:, 4], arr[:, -2], arr[:, -1]
            sa, ca = np.sin(psi), np.cos(psi)
            X5 = build_design(t, psi, pf, "5p"); X9 = build_design(t, psi, pf, "5p+35")
            m_oot = np.abs(t - k26["t0_init"]) > 2.2 * 103.0
            infl = max(1.0, math.sqrt(wls(X9[m_oot], y[m_oot], 1.0 / (e0[m_oot] ** 2))[0] / max(1, int(np.sum(m_oot)) - 9)))
            e = e0 * infl; w = 1.0 / (e ** 2)
            cn5 = wls(X5, y, w)[0]; cn35 = wls(X9, y, w)[0]
            b5, b35 = (1e18, 0.0, 1.0), (1e18, 0.0, 1.0)
            for ang in range(0, 360, 10):
                pN = 0.550 * math.cos(math.radians(ang)); pE = 0.550 * math.sin(math.radians(ang))
                for u0s in (k26["u0_init"], -k26["u0_init"]):
                    tau = (t - k26["t0_init"]) / 103.0 + pN * sN + pE * sE
                    beta = u0s - pN * sE + pE * sN
                    u2 = tau ** 2 + beta ** 2 + 1e-12; gp, gq = tau / (u2 + 2.0), beta / (u2 + 2.0)
                    for s in (1.0, -1.0):
                        c5, bb5, _, _ = wls(np.column_stack([X5, gp*sa - s*gq*ca, gp*ca + s*gq*sa]), y, w)
                        if c5 < b5[0]: b5 = (c5, math.hypot(bb5[-2], bb5[-1]), max(1.0, c5 / (len(t) - 7)))
                        c35, bb35, _, _ = wls(np.column_stack([X9, gp*sa - s*gq*ca, gp*ca + s*gq*sa]), y, w)
                        if c35 < b35[0]: b35 = (c35, math.hypot(bb35[-2], bb35[-1]), max(1.0, c35 / (len(t) - 11)))
            dx5_par = round((cn5 - b5[0]) / b5[2], 2); dx35_par = round((cn35 - b35[0]) / b35[2], 2)
            results["harmonic_collapse_showcase"]["Donnisia"] = {
                "source_id": tgt["source_id"], "s35": tgt["dr4"]["s35"], "k26_thE": k26["thE"], "k26_piE": k26["piE"],
                "coupled_agis_5p": d5_ag, "coupled_agis_35": d35_ag, "coupled_k26_5p": d5_k2, "coupled_k26_35": d35_k2,
                "k26_piE055_scan": {"dx_5p": dx5_par, "thE_5p": round(b5[1], 2), "dx_5p35": dx35_par, "thE_5p35": round(b35[1], 2)}
            }
            print(f"\n[HARMONIC SUPPRESSION SHOWCASE] Donnisia (s35={tgt['dr4']['s35']}, K26 thE={k26['thE']} mas, |piE|=0.550):")
            print(f"  Coupled AGIS (N_phot={d5_ag['N_phot_clean']}): 5p as_null={d5_ag['as_null']} -> as_GR={d5_ag['as_gr']} | 5p+3,5psi as_null={d35_ag['as_null']} -> as_GR={d35_ag['as_gr']} (GR|VIM={d35_ag['gr_on_vim']:+.2f}, z2={d35_ag['gr_on_vim_z2dof']:.2f}s)")
            print(f"  K26 |piE|=0.550 scan: 5p dx_GR={dx5_par:+.2f} (thE={b5[1]:.2f}) --> 5p+3,5psi dx_GR={dx35_par:+.2f} (thE={b35[1]:.2f})")
            continue

        c_ag_5p, arr_ag = coupled_shootout(tgt, "transits_agis", "5p")
        c_ag_35, _      = coupled_shootout(tgt, "transits_agis", "5p+35")
        c_k2_5p, arr_k2 = coupled_shootout(tgt, "transits_k26_sec2", "5p")
        c_k2_35, _      = coupled_shootout(tgt, "transits_k26_sec2", "5p+35")

        entry = {
            "source_id": tgt["source_id"], "ulens": tgt["ulens"], "tier": tier,
            "k26_M_L": k26["M_L"], "k26_thE": k26["thE"], "ipd_ha": tgt["dr4"]["ipd_ha"],
            "ipd_hp_dr4": tgt["dr4"]["ipd_hp"], "ipd_hp_dr3": tgt["dr3"]["ipd_hp"], "s35": tgt["dr4"]["s35"],
            "coupled_agis_5p": c_ag_5p, "coupled_agis_35": c_ag_35,
            "coupled_k26_5p": c_k2_5p,  "coupled_k26_35": c_k2_35,
        }

        if nm in ("Izanamisia", "Anubysia", "Velysia", "Acherysia", "Asphodelysia"):
            t_a, psi_a, pf_a, y_a, e_a, sNa, sEa = arr_ag
            p_ref = c_ag_35["params_gr"] if nm in ("Izanamisia", "Acherysia", "Asphodelysia") else c_ag_35["params_vim"]
            if nm == "Asphodelysia":
                entry["agis_all8_25"] = linear_shootout(t_a, psi_a, pf_a, y_a, e_a, sNa, sEa, *p_ref, "5p+25")
            else:
                td, psid, pfd, yd, ed, sNd, sEd = collapse_daily(t_a, psi_a, pf_a, y_a, e_a, sNa, sEa)
                entry["daily_agis_35"] = linear_shootout(td, psid, pfd, yd, ed, sNd, sEd, *p_ref, "5p+35")
                if len(td) > 22:
                    entry["daily_agis_27"] = linear_shootout(td, psid, pfd, yd, ed, sNd, sEd, *p_ref, "5p+27")
                if nm in ("Izanamisia", "Anubysia", "Velysia"):
                    pref = "gr" if nm == "Izanamisia" else "vim"
                    entry["lodo_boot_agis_35"] = lodo_and_h0_gr_bootstrap(t_a, psi_a, pf_a, y_a, e_a, sNa, sEa, c_ag_35["params_gr"], prefer=pref, n_boot=5000)
                    tk, psik, pfk, yk, ek, sNk, sEk = arr_k2
                    entry["lodo_boot_k26_35"] = lodo_and_h0_gr_bootstrap(tk, psik, pfk, yk, ek, sNk, sEk, c_k2_35["params_gr"], prefer=pref, n_boot=5000)

        if nm == "Anubysia":
            results["anubysia_diagnostics"] = anubysia_deep_diagnostics(tgt, arr_ag, c_ag_35)
        elif nm == "Velysia":
            results["velysia_diagnostics"] = velysia_deep_diagnostics(tgt, arr_ag)

        results["deep_gold_silver_bronze"][nm] = entry
        print(f"\n>>> {nm:12s} ({tier:6s} | K26 M={k26['M_L']:5.2f} Msun, thE={k26['thE']:.2f}, ipd_ha={tgt['dr4']['ipd_ha']:.3f}, s35={tgt['dr4']['s35']:.2f}, clip_ph={c_ag_35['N_phot_clipped']})")
        print(f"    AGIS 5p+35 : GR-VIM={c_ag_35['gr_minus_vim']:+6.2f} (lock {c_ag_35['gr_locked_minus_vim']:+6.2f}) | Lum-VIM={c_ag_35['lum_minus_vim']:+6.2f} | GR|VIM={c_ag_35['gr_on_vim']:+5.2f} (z2={c_ag_35['gr_on_vim_z2dof']:.2f}s) | VIM|GR={c_ag_35['vim_on_gr']:+5.2f} | thE_j={c_ag_35['thE_joint']:.2f}±{c_ag_35['ethE_joint']:.2f} | PA_VIM={c_ag_35['pa_vim_deg']:.1f}±{c_ag_35['se_pa_vim_deg']:.1f}")
        print(f"    K26  5p+35 : GR-VIM={c_k2_35['gr_minus_vim']:+6.2f} (lock {c_k2_35['gr_locked_minus_vim']:+6.2f}) | Lum-VIM={c_k2_35['lum_minus_vim']:+6.2f} | GR|VIM={c_k2_35['gr_on_vim']:+5.2f} (z2={c_k2_35['gr_on_vim_z2dof']:.2f}s) | VIM|GR={c_k2_35['vim_on_gr']:+5.2f} | thE_j={c_k2_35['thE_joint']:.2f}±{c_k2_35['ethE_joint']:.2f} | rX2={c_k2_35['rchi2_joint_as']:.2f} (infl=x{c_k2_35['oot_infl']:.2f})")
        if "lodo_boot_agis_35" in entry:
            la, lk = entry["lodo_boot_agis_35"], entry["lodo_boot_k26_35"]
            print(f"    LODO & H0  : AGIS LODO min={la['lodo_min_stat']:+.2f}, {la['h0_model']} boot={la['boot_exceedances']}/{la['boot_n_trials']} (p={la['boot_p']:.5f}, max={la['boot_max']:+.2f}) | K26 LODO min={lk['lodo_min_stat']:+.2f}, boot={lk['boot_exceedances']}/{lk['boot_n_trials']} (p={lk['boot_p']:.5f})")

    # Print Anubysia diluted-fs table & chromaticity & DR3 PM check
    ad = results["anubysia_diagnostics"]
    print("\n--- Anubysia Diluted-GR Free-f_s Degeneracy Curve (5p+3,5psi, OOT phot clipped) ---")
    for row in ad["diluted_fs_degeneracy_grid"]:
        print(f"  fs={row['fs']:.2f}: c_ph={row['c_ph']:5.1f} tE={row['tE']:5.1f}d | GR-VIM={row['gr_minus_vim']:+6.2f} | GR|VIM={row['gr_on_vim']:+5.2f} (z2={row['gr_on_vim_z2dof']:.2f}s) | thE_j={row['thE_joint_diluted']:.2f}±{row['ethE_joint_diluted']:.2f} | rho={row['rho_blend_mas']} mas")
    bc = ad["bprp_chromaticity"]
    print(f"  Anubysia BP-RP: base={bc['mean_base']:.4f}±{bc['se_base']:.4f} (N={bc['N_base']}) vs peak={bc['mean_peak']:.4f}±{bc['se_peak']:.4f} (N={bc['N_peak']}) -> d={bc['delta_bprp_mag']:+.4f}±{bc['se_delta']:.4f} ({bc['snr']:+.2f}s)")
    pm = ad["dr3_subset_pm_compression"]
    print(f"  Anubysia DR3-subset PM ({pm['n_dr3_transits']} tr): cat={pm['catalog_dr3_minus_dr4_mas_yr']} | obs_ep={pm['local_epoch_dr3_minus_dr4_mas_yr']} | syn_VIM={pm['synthetic_pure_vim_mas_yr']} | syn_GR={pm['synthetic_pure_gr_mas_yr']}")
    vd = results["velysia_diagnostics"]
    print(f"  Velysia OOT phot: N={vd['oot_ellipsoidal_variability']['N_oot']}, ptp={vd['oot_ellipsoidal_variability']['ptp_mag']:.3f} mag, rX2={vd['oot_ellipsoidal_variability']['rchi2_vs_constant']:.1f} | spike t=2865.86: z={vd['window_spike_t2865_86']['z_5p35']:+.1f}s, mp={vd['window_spike_t2865_86']['mp_flag']}, bl={vd['window_spike_t2865_86']['bl_flag']}, sweep_N={vd['window_spike_t2865_86']['n_transits_in_3day_sweep_2863_2867']}")

    # Strict self-consistency assertions
    iz = results["deep_gold_silver_bronze"]["Izanamisia"]
    an = results["deep_gold_silver_bronze"]["Anubysia"]
    ve = results["deep_gold_silver_bronze"]["Velysia"]
    asph = results["deep_gold_silver_bronze"]["Asphodelysia"]
    assert iz["coupled_agis_35"]["gr_minus_vim"] > 60.0 and iz["coupled_k26_35"]["gr_minus_vim"] > 60.0, "Clean K26 Izanamisia check failed!"
    assert an["coupled_agis_35"]["gr_minus_vim"] < -35.0 and an["coupled_k26_35"]["gr_minus_vim"] < -35.0, "Clean K26 Anubysia VIM dominance check failed!"
    assert an["lodo_boot_agis_35"]["boot_exceedances"] == 0 and an["lodo_boot_k26_35"]["boot_exceedances"] == 0, "Anubysia H0=PureGR bootstrap failed!"
    assert ve["coupled_agis_35"]["gr_on_vim_z2dof"] < 2.0 and ve["coupled_k26_35"]["gr_on_vim_z2dof"] < 2.0, "Velysia non-detection check failed!"
    assert abs(asph["coupled_agis_35"]["params_gr"][0] - 3090.0) < 115.0, "Asphodelysia hit optimizer wall!"

    results["runtime_sec"] = round(time.time() - t_start, 2)
    with open(RESULTS_PATH, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nALL v2.0 ASSERTIONS PASSED (RC = 0) in {results['runtime_sec']:.2f} s -> saved {RESULTS_PATH}")


if __name__ == "__main__":
    main()
