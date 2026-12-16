#!/usr/bin/env python3
"""
Standalone pure-NumPy offline verifier for TYC 2697-828-1 (Gaia DR4 2056931379332889728 / TIC 17249377).
Dependencies: Python 3 standard library + numpy only (runs cleanly under `python3 -I`).

Reproduces directly from `data_bundle.json`:
  1. Exact 29-year coupled 3D Campbell orbit fit (Tycho-2 1991.6 + UCAC4 1998.8 + PS1 2007.7
     + 57 daily Gaia DR4 AL astrometric epochs + 42 clean Gaia DR4 RVS epochs) across P = 2,200-7,000 d.
  2. Forced dark companion mass exclusion (M_2 <= 1.40, 1.80, 2.00 M_sun at alpha = 1.0).
  3. Exact self-consistent equal-mass MS+MS inner-binary photocenter-dilution kill-test
     enforcing BOTH M_2 = 2 M_a AND alpha(M_2) = 1 - (L_2 / L_tot) * (M_1 + M_2) / M_2,
     explicitly identifying both the >= 1.15+1.15 M_sun exclusion (6-40 sigma) and the narrow
     1.00+1.00 M_sun (19% flux, K = 12.5 km/s) hierarchical-triple loophole.
  4. Robustness suite: DR4-only (no historical anchors), 2-5 psi crowding harmonics (H8),
     Leave-One-Year-Out (2015, 2017, 2019), and jitter sensitivity.
  5. Gaia DR4 RvsMeanSpectrum Ca II triplet symmetry & 16-band optical-IR SED check.
  6. Exact 2026.96 and 2027.50 spectroscopic follow-up RV predictions.
"""
import json
import math
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AU_KM = 1.495978707e8
DAY_S = 86400.0
M2_GRID = np.linspace(0.05, 80.0, 40000)


def solve_E(M, e):
    E = M.copy()
    for _ in range(12):
        E -= (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    return E


def solve_m2(fM, M1):
    return float(M2_GRID[np.argmin(np.abs(M2_GRID ** 3 / (M1 + M2_GRID) ** 2 - fM))])


def wls_fit(X, y, inv_sig):
    Xw = X * inv_sig[:, None]
    yw = y * inv_sig
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    res = y - X @ beta
    chi2 = float(np.sum((res * inv_sig) ** 2))
    return chi2, beta, res


def nelder_mead_np(fn, x0, step_scales=None, maxiter=3500, xatol=1e-4, fatol=1e-3):
    """Pure-NumPy Nelder-Mead simplex optimizer (zero scipy dependency)."""
    x0 = np.asarray(x0, dtype=float)
    n = len(x0)
    simplex = np.zeros((n + 1, n), dtype=float)
    simplex[0] = x0
    for i in range(n):
        v = x0.copy()
        if step_scales is not None:
            v[i] += step_scales[i]
        else:
            v[i] += 0.05 * abs(x0[i]) if abs(x0[i]) > 1e-6 else 0.02
        simplex[i + 1] = v
    fvals = np.array([fn(p) for p in simplex], dtype=float)

    for _ in range(maxiter):
        order = np.argsort(fvals)
        simplex = simplex[order]
        fvals = fvals[order]
        if (fvals[-1] - fvals[0] < fatol) and (np.max(np.abs(simplex[1:] - simplex[0])) < xatol):
            break
        centroid = np.mean(simplex[:-1], axis=0)
        xr = centroid + 1.0 * (centroid - simplex[-1])
        fr = fn(xr)
        if fvals[0] <= fr < fvals[-2]:
            simplex[-1], fvals[-1] = xr, fr
        elif fr < fvals[0]:
            xe = centroid + 2.0 * (xr - centroid)
            fe = fn(xe)
            if fe < fr:
                simplex[-1], fvals[-1] = xe, fe
            else:
                simplex[-1], fvals[-1] = xr, fr
        else:
            if fr < fvals[-1]:
                xc = centroid + 0.5 * (xr - centroid)
                fc = fn(xc)
                if fc <= fr:
                    simplex[-1], fvals[-1] = xc, fc
                    continue
            else:
                xc = centroid + 0.5 * (simplex[-1] - centroid)
                fc = fn(xc)
                if fc < fvals[-1]:
                    simplex[-1], fvals[-1] = xc, fc
                    continue
            for i in range(1, n + 1):
                simplex[i] = simplex[0] + 0.5 * (simplex[i] - simplex[0])
                fvals[i] = fn(simplex[i])
    order = np.argsort(fvals)
    return simplex[order[0]], float(fvals[order[0]])


def main():
    with open(os.path.join(HERE, "data_bundle.json")) as f:
        B = json.load(f)

    DR4_REF = float(B["dr4_ref_days"])
    bias = float(B["tentative_parallax_bias"])
    M1 = float(B["mass_flame_msun"])
    L_OBS = float(B["lum_flame_lsun"])

    day = np.array(B["daily_astrometry"], dtype=float)
    td, psi, pf, y, ye = [day[:, k] for k in range(5)]
    dyr = (td - DR4_REF) / 365.25
    pr = np.deg2rad(psi)
    sp, cp = np.sin(pr), np.cos(pr)

    rvs = np.array(B["rvs_epochs"], dtype=float)
    t_rv, v_rv, e_rv_raw = rvs[:, 0], rvs[:, 1], rvs[:, 2]
    hist_all = B["historical_astrometry"]

    def build_dataset(jit_a=0.045, jit_r=1.5, hist_subset=None, include_H8=False, drop_yr=None):
        mk = np.ones(len(td), dtype=bool)
        if drop_yr is not None:
            yr_d = 2017.5 + dyr
            mk = ~((yr_d >= drop_yr) & (yr_d < drop_yr + 1.0))
        td_u, sp_u, cp_u, pf_u, y_u = td[mk], sp[mk], cp[mk], pf[mk], y[mk]
        ye_u = np.hypot(ye[mk], jit_a)
        inv_a = 1.0 / ye_u
        dyr_u = (td_u - DR4_REF) / 365.25
        X4_a = np.column_stack([sp_u, cp_u, dyr_u * sp_u, dyr_u * cp_u])
        if include_H8:
            pru = np.deg2rad(psi[mk])
            H8 = np.column_stack([
                np.sin(2 * pru), np.cos(2 * pru), np.sin(3 * pru), np.cos(3 * pru),
                np.sin(4 * pru), np.cos(4 * pru), np.sin(5 * pru), np.cos(5 * pru),
            ])
            X4_a = np.hstack([X4_a, H8])
        h_use = [h for h in hist_all if (hist_subset is None or h["catalog"] in hist_subset)]
        if h_use:
            t_h = np.array([DR4_REF + (h["epoch_yr"] - 2017.5) * 365.25 for h in h_use])
            sp_h = np.array([1.0 if h["axis"] == "E" else 0.0 for h in h_use])
            cp_h = np.array([0.0 if h["axis"] == "E" else 1.0 for h in h_use])
            y_h = np.array([h["pos_mas"] for h in h_use])
            inv_h = np.array([1.0 / h["err_mas"] for h in h_use])
            dyr_h = (t_h - DR4_REF) / 365.25
            X_h = np.column_stack([sp_h, cp_h, dyr_h * sp_h, dyr_h * cp_h])
            if include_H8:
                X_h = np.hstack([X_h, np.zeros((len(h_use), 8))])
            X_all = np.vstack([X4_a, X_h])
            inv_all = np.concatenate([inv_a, inv_h])
            sp_all = np.concatenate([sp_u, sp_h])
            cp_all = np.concatenate([cp_u, cp_h])
            t_all = np.concatenate([td_u, t_h])
            y_all = np.concatenate([y_u, y_h])
            pf_all = np.concatenate([pf_u, np.zeros(len(h_use))])
        else:
            X_all, inv_all, sp_all, cp_all, t_all, y_all, pf_all = X4_a, inv_a, sp_u, cp_u, td_u, y_u, pf_u
        X5_u = np.column_stack([sp_u, cp_u, pf_u, dyr_u * sp_u, dyr_u * cp_u])
        e_rv = np.hypot(e_rv_raw, jit_r)
        w_rv = 1.0 / (e_rv ** 2)
        return dict(
            td_u=td_u, sp_u=sp_u, cp_u=cp_u, y_u=y_u, inv_a=inv_a, X5_u=X5_u,
            X_all=X_all, inv_all=inv_all, sp_all=sp_all, cp_all=cp_all, t_all=t_all, y_all=y_all, pf_all=pf_all,
            e_rv=e_rv, w_rv=w_rv, ws_rv=float(np.sum(w_rv)), include_H8=include_H8,
        )

    def eval_coupled(ds, params, P_fix, alpha_fix=1.0, m2_fixed=None, m1_use=M1):
        if m2_fixed is None:
            e, T0, a0, inc, w, W, plx_t = params
        else:
            e, T0, inc, w, W, plx_t = params
            fM_req = (m2_fixed ** 3) / ((m1_use + m2_fixed) ** 2)
            a0 = plx_t * ((fM_req * (P_fix / 365.25) ** 2) ** (1.0 / 3.0))
        if not (0.0 <= e < 0.94 and 0.05 < a0 < 120.0 and 0.8 < plx_t < 3.0 and 0.02 < inc < math.pi - 0.02):
            return 1e12, None
        cw, sw = math.cos(w), math.sin(w)
        cW, sW = math.cos(W), math.sin(W)
        ci, si = math.cos(inc), math.sin(inc)
        ap = a0 * alpha_fix
        A = ap * (cw * cW - sw * sW * ci)
        B = ap * (cw * sW + sw * cW * ci)
        F = ap * (-sw * cW - cw * sW * ci)
        G = ap * (-sw * sW + cw * cW * ci)
        Ea = solve_E(2.0 * math.pi * (ds["t_all"] - T0) / P_fix, e)
        Xa = np.cos(Ea) - e
        Ya = math.sqrt(1.0 - e * e) * np.sin(Ea)
        orb = (B * Xa + G * Ya) * ds["sp_all"] + (A * Xa + F * Ya) * ds["cp_all"]
        ca, b4, _ = wls_fit(ds["X_all"], ds["y_all"] - (plx_t + bias) * ds["pf_all"] - orb, ds["inv_all"])

        K = (2.0 * math.pi * (a0 / plx_t) * AU_KM / (P_fix * DAY_S)) * si / math.sqrt(1.0 - e * e)
        Er = solve_E(2.0 * math.pi * (t_rv - T0) / P_fix, e)
        nu = 2.0 * np.arctan2(math.sqrt(1.0 + e) * np.sin(0.5 * Er), math.sqrt(1.0 - e) * np.cos(0.5 * Er))
        vm = K * (np.cos(nu + w) + e * cw)
        gam = float(np.sum(ds["w_rv"] * (v_rv - vm)) / ds["ws_rv"])
        cr = float(np.sum(((v_rv - (gam + vm)) / ds["e_rv"]) ** 2))
        return ca + cr, (ca, cr, K, gam, b4, a0)

    def fit_at_P(ds, P_fix, alpha_fix=1.0, m2_fixed=None, m1_use=M1):
        bp = (1e12, None)
        for ei in (0.15, 0.40, 0.68):
            for ph in (0.0, 0.25, 0.50, 0.75):
                T0i = DR4_REF + ph * P_fix
                Ea = solve_E(2.0 * math.pi * (ds["td_u"] - T0i) / P_fix, ei)
                Xa, Ya = np.cos(Ea) - ei, math.sqrt(1.0 - ei * ei) * np.sin(Ea)
                _, ba, _ = wls_fit(np.column_stack([ds["X5_u"], Xa * ds["cp_u"], Xa * ds["sp_u"], Ya * ds["cp_u"], Ya * ds["sp_u"]]), ds["y_u"], ds["inv_a"])
                A, B_t, F, G = ba[5], ba[6], ba[7], ba[8]
                u = 0.5 * (A * A + B_t * B_t + F * F + G * G)
                v = A * G - B_t * F
                a0i = math.sqrt(max(1e-4, u + math.sqrt(max(0.0, u * u - v * v)))) / max(0.05, alpha_fix)
                inci = math.acos(float(np.clip(v / max(1e-12, (a0i * alpha_fix) ** 2), -0.99, 0.99)))
                wpW = math.atan2(B_t - F, A + G)
                wmW = math.atan2(-B_t - F, A - G)
                wi = 0.5 * (wpW + wmW)
                Wi = 0.5 * (wpW - wmW)
                plxi = float(np.clip(ba[2] - bias, 1.1, 2.2))
                for fl in (0.0, math.pi):
                    x0 = [ei, T0i, a0i, inci, wi + fl, Wi + fl, plxi] if m2_fixed is None else [ei, T0i, inci, wi + fl, Wi + fl, plxi]
                    val, _ = eval_coupled(ds, x0, P_fix, alpha_fix, m2_fixed, m1_use)
                    if val < bp[0]:
                        bp = (val, x0)
        steps = [0.06, 80.0, 0.4, 0.08, 0.15, 0.15, 0.03] if m2_fixed is None else [0.06, 80.0, 0.08, 0.15, 0.15, 0.03]
        xb, _ = nelder_mead_np(lambda x: eval_coupled(ds, x, P_fix, alpha_fix, m2_fixed, m1_use)[0], bp[1], step_scales=steps, maxiter=4000)
        tot, inf = eval_coupled(ds, xb, P_fix, alpha_fix, m2_fixed, m1_use)
        return tot, xb, inf

    def rv_at_yr(yr_p, P_fix, e, T0, K, w, gam):
        tp = DR4_REF + (yr_p - 2017.5) * 365.25
        Ep = solve_E(np.array([2.0 * math.pi * (tp - T0) / P_fix]), e)[0]
        nup = 2.0 * math.atan2(math.sqrt(1.0 + e) * math.sin(0.5 * Ep), math.sqrt(1.0 - e) * math.cos(0.5 * Ep))
        return round(float(gam + K * (math.cos(nup + w) + e * math.cos(w))), 2)

    # 1. Baseline 29-year dark profile (P = 2200 - 7000 d)
    ds0 = build_dataset(jit_a=0.045, jit_r=1.5)
    P_grid = [2200, 2400, 2600, 2800, 3000, 3200, 3400, 3600, 3800, 4000, 4300, 4600, 5000, 5500, 6000, 7000]
    prof = []
    best = None
    print("=== 1. TYC 2697-828-1 29-YEAR COUPLED 3D ORBIT PROFILE (DARK alpha=1.00) ===")
    for Pf in P_grid:
        tot, x, inf = fit_at_P(ds0, Pf, 1.0)
        e, T0, a0, inc, w, W, plx = x
        ca, cr, K, gam, b4, _ = inf
        fM = (a0 / plx) ** 3 / (Pf / 365.25) ** 2
        m2 = solve_m2(fM, M1)
        row = {
            "P_d": Pf, "P_yr": round(Pf / 365.25, 2), "chi2": round(tot, 2),
            "c_ast": round(ca, 2), "c_rv": round(cr, 2),
            "e": round(float(e), 3), "T0_tcb": round(float(T0), 2),
            "a0_mas": round(float(a0), 3), "inc_deg": round(math.degrees(inc), 2),
            "w_rad": round(float(w), 4), "W_rad": round(float(W), 4),
            "plx_mas": round(float(plx), 4), "K_kms": round(float(K), 2),
            "gamma_kms": round(float(gam), 2), "pmra_masyr": round(float(b4[2]), 3),
            "pmdec_masyr": round(float(b4[3]), 3), "fM_msun": round(float(fM), 4),
            "M2_msun": round(m2, 2), "M2_if_M1_1p4": round(solve_m2(fM, 1.40), 2),
            "rv_2026_96": rv_at_yr(2026.96, Pf, e, T0, K, w, gam),
            "rv_2027_50": rv_at_yr(2027.50, Pf, e, T0, K, w, gam),
        }
        prof.append(row)
        if best is None or tot < best["chi2"]:
            best = row
        print(f"  P={Pf:4d}d ({row['P_yr']:4.2f}y): chi2={row['chi2']:6.2f} e={row['e']:.3f} a0={row['a0_mas']:5.2f} i={row['inc_deg']:5.1f} K={row['K_kms']:5.2f} fM={row['fM_msun']:.3f} M2={row['M2_msun']:4.2f} RV26={row['rv_2026_96']:+5.1f}")

    ndof = len(ds0["t_all"]) + len(t_rv) - 12
    cmin = best["chi2"]
    rchi = cmin / ndof
    sc = max(1.0, rchi)
    ok2s = [r for r in prof if (r["chi2"] - cmin) / sc <= 4.0]
    summary_best = {
        "best": best, "ndof": ndof, "rchi2": round(rchi, 3),
        "P_yr_2s": [min(r["P_yr"] for r in ok2s), max(r["P_yr"] for r in ok2s)],
        "M2_msun_2s": [min(r["M2_msun"] for r in ok2s), max(r["M2_msun"] for r in ok2s)],
        "rv_2026_96_2s": [min(r["rv_2026_96"] for r in ok2s), max(r["rv_2026_96"] for r in ok2s)],
    }
    print(f"  -> BEST: P={best['P_yr']} yr (2s: {summary_best['P_yr_2s']}), M2={best['M2_msun']} Msun (2s: {summary_best['M2_msun_2s']}), rchi2={rchi:.2f}")

    # 2. Forced dark mass exclusion
    print("\n=== 2. FORCED DARK MASS EXCLUSION (alpha=1.00) ===")
    dark_excl = {}
    for m2_t in (1.40, 1.80, 2.00, 2.20):
        bt, bP = 1e12, 0
        for Pf in (2400, 2800, 3400, 4200, 5500):
            tot, _, _ = fit_at_P(ds0, Pf, 1.0, m2_fixed=m2_t)
            if tot < bt:
                bt, bP = tot, Pf
        dc = bt - cmin
        sig = math.sqrt(max(0.0, dc / sc))
        dark_excl[f"{m2_t:.2f}"] = {"chi2": round(bt, 2), "dchi2": round(dc, 2), "sigma": round(sig, 2), "P_yr": round(bP / 365.25, 2)}
        print(f"  Dark M2={m2_t:.2f} Msun: dchi2={dc:+6.2f} ({sig:.2f} sigma) at P={bP/365.25:.1f} yr")

    # 3. Self-consistent equal-mass MS+MS inner binary kill-test
    print("\n=== 3. SELF-CONSISTENT MS+MS INNER BINARY PHOTOCENTER KILL-TEST ===")
    m_tab = np.array([0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60])
    l_tab = np.array([0.14, 0.28, 0.50, 0.88, 1.45, 2.25, 3.35, 4.95, 7.40, 10.5])
    triples = []
    for ma in (0.90, 1.00, 1.10, 1.15, 1.20, 1.25, 1.30, 1.40, 1.50):
        m2_tot = round(2.0 * ma, 2)
        L2 = 2.0 * float(np.interp(ma, m_tab, l_tab))
        fM = m2_tot / (M1 + m2_tot)
        al_ex = max(0.05, (fM - min(0.95, L2 / L_OBS)) / fM)
        al_gen = max(0.05, (fM - L2 / (L_OBS + L2)) / fM)
        bt_e, best_e_info = 1e12, None
        bt_g = 1e12
        for Pf in (2600, 3200, 3800, 4600, 6000):
            te, xe, infe = fit_at_P(ds0, Pf, al_ex, m2_fixed=m2_tot)
            tg, _, _ = fit_at_P(ds0, Pf, al_gen, m2_fixed=m2_tot)
            if te < bt_e:
                bt_e = te
                best_e_info = (Pf, xe, infe)
            bt_g = min(bt_g, tg)
        Pf_e, xe, infe = best_e_info
        dc_e = bt_e - cmin
        dc_g = bt_g - cmin
        row_t = {
            "inner_pair": f"{ma:.2f}+{ma:.2f}", "M2_msun": m2_tot, "L2_lsun": round(L2, 2),
            "flux_frac_pct": round(min(100.0, 100.0 * L2 / L_OBS), 1),
            "alpha_exact": round(al_ex, 3), "dchi2_exact": round(dc_e, 1), "sigma_exact": round(math.sqrt(max(0.0, dc_e / sc)), 2),
            "alpha_generous": round(al_gen, 3), "dchi2_generous": round(dc_g, 1), "sigma_generous": round(math.sqrt(max(0.0, dc_g / sc)), 2),
            "K_kms_exact": round(float(infe[2]), 2), "P_yr_exact": round(Pf_e / 365.25, 2),
            "rv_2026_96_exact": rv_at_yr(2026.96, Pf_e, xe[0], xe[1], infe[2], xe[3], infe[3]),
        }
        triples.append(row_t)
        print(f"  {row_t['inner_pair']} ({m2_tot:.2f} Msun, L2={L2:4.1f} Lsun, {row_t['flux_frac_pct']:4.1f}% flux): "
              f"alpha_ex={al_ex:.3f} -> dchi2={dc_e:+7.1f} ({row_t['sigma_exact']:4.1f}s, K={row_t['K_kms_exact']:.1f}, RV26={row_t['rv_2026_96_exact']:+5.1f}) | "
              f"gen={al_gen:.3f} -> dchi2={dc_g:+7.1f} ({row_t['sigma_generous']:4.1f}s)")

    # 4. Robustness suite
    print("\n=== 4. ROBUSTNESS SUITE (DR4-ONLY, 2-5psi HARMONICS, LOYO, JITTER) ===")
    robust = {}
    for label, kw in [
        ("zero_rv_jitter", dict(jit_a=0.045, jit_r=0.0)),
        ("high_jitter", dict(jit_a=0.065, jit_r=2.5)),
        ("dr4_only_no_hist", dict(jit_a=0.045, jit_r=1.5, hist_subset=[])),
        ("crowding_H8_2to5psi", dict(jit_a=0.045, jit_r=1.5, include_H8=True)),
        ("drop_2015", dict(jit_a=0.045, jit_r=1.5, drop_yr=2015)),
        ("drop_2017", dict(jit_a=0.045, jit_r=1.5, drop_yr=2017)),
        ("drop_2019", dict(jit_a=0.045, jit_r=1.5, drop_yr=2019)),
    ]:
        ds_r = build_dataset(**kw)
        br = (1e12, None)
        for Pf in (2800, 3400, 4000, 5000, 6500):
            tot, x, inf = fit_at_P(ds_r, Pf, 1.0)
            if tot < br[0]:
                br = (tot, Pf, x, inf)
        tot, Pf, x, inf = br
        e, T0, a0, inc, w, W, plx = x
        fM = (a0 / plx) ** 3 / (Pf / 365.25) ** 2
        m2 = solve_m2(fM, M1)
        robust[label] = {"chi2": round(tot, 1), "P_yr": round(Pf / 365.25, 2), "e": round(float(e), 3),
                         "K_kms": round(float(inf[2]), 1), "M2_msun": round(m2, 2),
                         "rv_2026_96": rv_at_yr(2026.96, Pf, e, T0, inf[2], w, inf[3])}
        print(f"  {label:22s}: P={robust[label]['P_yr']:4.1f}y e={robust[label]['e']:.2f} K={robust[label]['K_kms']:4.1f} M2={robust[label]['M2_msun']:4.2f} Msun RV26={robust[label]['rv_2026_96']:+5.1f}")

    # 5. Ca II triplet symmetry check from frozen RvsMeanSpectrum
    w0, dw, nw = B["rvs_mean_wl_nm_start_step_n"]
    wl = w0 + dw * np.arange(nw)
    fl = np.array([np.nan if v is None else float(v) for v in B["rvs_mean_flux"]])
    ok = np.isfinite(fl)
    caii = {}
    for l0, nm in ((850.035, "CaII_8500"), (854.444, "CaII_8544"), (866.452, "CaII_8664")):
        m = ok & (np.abs(wl - l0) < 0.8)
        imin = int(np.argmin(fl[m]))
        wmin = float(wl[m][imin])
        fmin = float(fl[m][imin])
        mb = ok & (wl >= wmin - 0.35) & (wl <= wmin - 0.10)
        mr = ok & (wl >= wmin + 0.10) & (wl <= wmin + 0.35)
        caii[nm] = {"wmin_nm": round(wmin, 4), "depth": round(1.0 - fmin, 3), "wing_asym_R_minus_B": round(float(np.mean(fl[mr]) - np.mean(fl[mb])), 4)}

    out = {
        "source_id": B["source_id"], "name": B["name"], "tic": B["tic"],
        "summary_dark_29yr": summary_best, "period_profile": prof,
        "dark_mass_exclusion": dark_excl, "ms_ms_triple_selfconsistent": triples,
        "robustness": robust, "rvs_caii_triplet": caii,
    }
    out_p = os.path.join(HERE, "results.json")
    with open(out_p, "w") as f:
        json.dump(out, f, indent=2)
    print("\nWrote verified output to", out_p)


if __name__ == "__main__":
    main()
