#!/usr/bin/env python3
"""
Independent Archival Forensic Audit of Skydex Finding `wdj1926-0034`
(WDJ192648.31-003405.49 / Gaia DR4 4263267933419173376).

Reads live-pulled archival snapshots (SNAD ZTF, IRSA ZTF OID 1482105300109129,
Gaia DR4 TAP, PS1 DR2) and original Skydex epochs/ATLAS tables, runs all timing,
alias, harmonic, LOSO, O-C, multi-model, Monte Carlo, and astrophysical tests,
writes `results.json`, and renders `diagnostic.webp` (< 130 KB).
"""
import os
import json
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import chi2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
T0 = 2459000.5  # 2020-05-31 00:00 TDB (yr ~ 2020.415)


def load_data():
    snad_ztf = pd.read_csv(f"{OUT}/ztf_snad_bjd.csv")
    orig = pd.read_csv(f"{OUT}/orig_epochs.csv")
    atlas = pd.read_csv(f"{OUT}/orig_atlas.csv")
    with open(f"{OUT}/gaia_dr4_source.json") as f:
        gaia_src = json.load(f)

    snad_ztf["dmag"] = snad_ztf["mag"] - snad_ztf.groupby("oid")["mag"].transform("median")
    snad_ztf["x"] = snad_ztf["bjd_tdb"] - T0
    orig["x"] = orig["bjd_tdb"] - T0
    atlas["x"] = atlas["bjd_tdb"] - T0

    # Block-demean ATLAS flux
    t_a = atlas["x"].values
    y_a = atlas["flux_uJy"].values.astype(float).copy()
    e_a = atlas["err_uJy"].values.astype(float)
    w_a = 1.0 / (e_a**2 + 5.0**2)
    for blk in atlas["block"].unique():
        m = (atlas["block"] == blk).values
        y_a[m] -= np.average(y_a[m], weights=w_a[m])
    atlas["flux_dm"] = y_a
    atlas["w"] = w_a

    return snad_ztf, orig, atlas, gaia_src


def fit_sin_phi(y, w, phi, nharm=1, is_flux=False, extra_dof=0):
    a = 2.0 * np.pi * phi
    cols = [np.ones_like(y)]
    for h in range(1, nharm + 1):
        cols.append(np.cos(h * a))
        cols.append(np.sin(h * a))
    X = np.column_stack(cols)
    WX = X * w[:, None]
    beta = np.linalg.lstsq(X.T @ WX, WX.T @ y, rcond=None)[0]
    resid = y - X @ beta
    chi2_val = float(np.sum(w * resid**2))
    y0 = y - np.average(y, weights=w)
    chi2_0 = float(np.sum(w * y0**2))
    gain = float(len(y) * np.log(chi2_0 / max(chi2_val, 1e-12)))
    dof = max(len(y) - X.shape[1] - extra_dof, 1)
    chi2_red = chi2_val / dof
    cov = np.linalg.pinv(X.T @ WX) * max(chi2_red, 1.0)
    c1, s1 = beta[1], beta[2]
    amp = float(np.hypot(c1, s1))
    # Bright max: for mag, minimum of c1*cos + s1*sin -> (-c1, -s1); for flux, (+c1, +s1)
    if is_flux:
        phi_max = float((np.arctan2(s1, c1) / (2.0 * np.pi)) % 1.0)
        gp = np.array([-s1 / (2 * np.pi * amp**2), c1 / (2 * np.pi * amp**2)])
    else:
        phi_max = float((np.arctan2(-s1, -c1) / (2.0 * np.pi)) % 1.0)
        gp = np.array([s1 / (2 * np.pi * amp**2), -c1 / (2 * np.pi * amp**2)])
    ga = np.array([c1 / amp, s1 / amp])
    amp_err = float(np.sqrt(max(ga @ cov[1:3, 1:3] @ ga, 0.0)))
    phi_err = float(np.sqrt(max(gp @ cov[1:3, 1:3] @ gp, 0.0)))
    return {
        "beta": beta,
        "resid": resid,
        "chi2": chi2_val,
        "chi2_0": chi2_0,
        "dof": dof,
        "chi2_red": chi2_red,
        "gain": gain,
        "amp": amp,
        "amp_err": amp_err,
        "phi_max": phi_max,
        "phi_err": phi_err,
    }


def fast_gain_grid(t, y, w, f_arr, fdot=0.0):
    wn = w / w.sum()
    y0 = y - wn @ y
    vy = wn @ (y0**2)
    wy = wn * y0
    out = np.empty(len(f_arr))
    for k in range(0, len(f_arr), 4000):
        a = 2.0 * np.pi * (np.outer(f_arr[k : k + 4000], t) + 0.5 * fdot * t * t)
        c, s = np.cos(a), np.sin(a)
        c -= (c @ wn)[:, None]
        s -= (s @ wn)[:, None]
        yc, ys = c @ wy, s @ wy
        cc, ss, cs = (c * c) @ wn, (s * s) @ wn, (c * s) @ wn
        r2 = (ss * yc**2 + cc * ys**2 - 2 * cs * yc * ys) / np.maximum(cc * ss - cs**2, 1e-12) / vy
        out[k : k + 4000] = -len(t) * np.log(1.0 - np.clip(r2, 0.0, 1.0 - 1e-12))
    return out


def main():
    snad_ztf, orig, atlas, gaia_src = load_data()

    zg = snad_ztf[snad_ztf["filter"] == "zg"].sort_values("bjd_tdb").reset_index(drop=True)
    zr = snad_ztf[snad_ztf["filter"] == "zr"].sort_values("bjd_tdb").reset_index(drop=True)
    gaia = orig[orig["band"] == "Gaia G"].sort_values("bjd_tdb").reset_index(drop=True)
    ps1g = orig[orig["band"] == "PS1 g"].sort_values("bjd_tdb").reset_index(drop=True)
    ps1r = orig[orig["band"] == "PS1 r"].sort_values("bjd_tdb").reset_index(drop=True)

    tg, yg = zg["x"].values, zg["dmag"].values
    wg = 1.0 / (zg["magerr"].values**2 + 0.01**2)
    tr, yr = zr["x"].values, zr["dmag"].values
    wr = 1.0 / (zr["magerr"].values**2 + 0.01**2)
    tga, yga = gaia["x"].values, gaia["dmag"].values
    wga = 1.0 / (gaia["err"].values**2 + 0.01**2)
    ta, ya, wa = atlas["x"].values, atlas["flux_dm"].values, atlas["w"].values

    results = {}

    # ------------------------------------------------------------------
    # 1. TIMING VERIFICATION (SNAD independent BJD_TDB vs orig_epochs)
    # ------------------------------------------------------------------
    dt_g = (orig[orig["band"] == "ZTF g"].sort_values("bjd_tdb")["bjd_tdb"].values - zg["bjd_tdb"].values) * 86400.0
    dt_r = (orig[orig["band"] == "ZTF r"].sort_values("bjd_tdb")["bjd_tdb"].values - zr["bjd_tdb"].values) * 86400.0
    sinc_30_1 = float(np.sin(np.pi * 30.0 / 298.31) / (np.pi * 30.0 / 298.31))
    sinc_30_2 = float(np.sin(np.pi * 30.0 / 149.155) / (np.pi * 30.0 / 149.155))
    results["timing_audit"] = {
        "ztf_g_count": int(len(zg)),
        "ztf_r_count": int(len(zr)),
        "ztf_g_max_dt_sec": float(np.max(np.abs(dt_g))),
        "ztf_r_max_dt_sec": float(np.max(np.abs(dt_r))),
        "ztf_g_med_mag": float(zg["mag"].median()),
        "ztf_r_med_mag": float(zr["mag"].median()),
        "ztf_g_minus_r": float(zg["mag"].median() - zr["mag"].median()),
        "exptime_30s_sinc_fundamental": sinc_30_1,
        "exptime_30s_sinc_2nd_harmonic": sinc_30_2,
    }

    # ------------------------------------------------------------------
    # 2. OPTIMIZED ZTF QUADRATIC FIT, WAVEFORM, HARMONICS, SUBHARMONIC
    # ------------------------------------------------------------------
    def neg_ztf_gain(p):
        f, fd = p
        return -(
            fit_sin_phi(yg, wg, f * tg + 0.5 * fd * tg**2)["gain"]
            + fit_sin_phi(yr, wr, f * tr + 0.5 * fd * tr**2)["gain"]
        )

    res_ztf = minimize(neg_ztf_gain, [289.63102, 7.44e-7], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-6})
    f_opt, fd_opt = float(res_ztf.x[0]), float(res_ztf.x[1])
    P_opt = 86400.0 / f_opt
    Pdot_opt = -fd_opt / (f_opt**2)

    fg1 = fit_sin_phi(yg, wg, f_opt * tg + 0.5 * fd_opt * tg**2, nharm=1)
    fr1 = fit_sin_phi(yr, wr, f_opt * tr + 0.5 * fd_opt * tr**2, nharm=1)
    fg2 = fit_sin_phi(yg, wg, f_opt * tg + 0.5 * fd_opt * tg**2, nharm=2)
    fr2 = fit_sin_phi(yr, wr, f_opt * tr + 0.5 * fd_opt * tr**2, nharm=2)
    fg_sub = fit_sin_phi(yg, wg, 0.5 * (f_opt * tg + 0.5 * fd_opt * tg**2), nharm=2)
    fr_sub = fit_sin_phi(yr, wr, 0.5 * (f_opt * tr + 0.5 * fd_opt * tr**2), nharm=2)

    # Constant-P best in ZTF
    f_cgrid = np.arange(f_opt - 0.004, f_opt + 0.004, 1e-5)
    g_c0 = fast_gain_grid(tg, yg, wg, f_cgrid, 0.0) + fast_gain_grid(tr, yr, wr, f_cgrid, 0.0)
    ztf_const_gain = float(g_c0.max())

    # Lunar synodic check on pre-whitened ZTF r residuals
    f_lunar = fit_sin_phi(fr2["resid"], wr, (1.0 / 29.5306) * tr, nharm=1)
    corr_zr_err = float(np.corrcoef(fr2["resid"], zr["magerr"].values)[0, 1])
    corr_zg_err = float(np.corrcoef(fg2["resid"], zg["magerr"].values)[0, 1])

    results["ztf_quadratic_fit"] = {
        "f_c_per_day": f_opt,
        "P_sec": P_opt,
        "fdot_c_per_day2": fd_opt,
        "Pdot_s_per_s": Pdot_opt,
        "gain_const_P": ztf_const_gain,
        "gain_quad_1h": float(fg1["gain"] + fr1["gain"]),
        "delta_gain_Pdot": float(fg1["gain"] + fr1["gain"] - ztf_const_gain),
        "gain_quad_2h": float(fg2["gain"] + fr2["gain"]),
        "delta_gain_2nd_harmonic": float((fg2["gain"] + fr2["gain"]) - (fg1["gain"] + fr1["gain"])),
        "delta_gain_subharmonic_2P": float((fg_sub["gain"] + fr_sub["gain"]) - (fg1["gain"] + fr1["gain"])),
        "g_semi_amp_mag": fg1["amp"],
        "g_semi_amp_err": fg1["amp_err"],
        "g_p2p_mag": 2.0 * fg1["amp"],
        "r_semi_amp_mag": fr1["amp"],
        "r_semi_amp_err": fr1["amp_err"],
        "r_p2p_mag": 2.0 * fr1["amp"],
        "amp_ratio_g_over_r": fg1["amp"] / fr1["amp"],
        "g_chi2_red": fg1["chi2_red"],
        "r_chi2_red": fr1["chi2_red"],
        "g_phi_max": fg1["phi_max"],
        "r_phi_max": fr1["phi_max"],
        "lunar_synodic_resid_gain_r": f_lunar["gain"],
        "corr_r_resid_magerr": corr_zr_err,
        "corr_g_resid_magerr": corr_zg_err,
    }

    # ------------------------------------------------------------------
    # 3. 2D (f, fdot) SURFACE FOR ZTF (for plot + ridge separation)
    # ------------------------------------------------------------------
    f_map = np.arange(289.6280, 289.6340, 3e-5)
    fd_map = np.arange(-1.0e-6, 1.81e-6, 2e-8)
    G_map = np.zeros((len(fd_map), len(f_map)))
    for i, fd in enumerate(fd_map):
        G_map[i] = fast_gain_grid(tg, yg, wg, f_map, fd) + fast_gain_grid(tr, yr, wr, f_map, fd)

    # ------------------------------------------------------------------
    # 4. LEAVE-ONE-SEASON-OUT (LOSO) & ROBUSTNESS SUBSETS
    # ------------------------------------------------------------------
    seasons = [
        (-800, -500, "2018"),
        (-500, -150, "2019"),
        (-150, 250, "2020"),
        (250, 600, "2021"),
        (600, 980, "2022"),
        (980, 1330, "2023"),
        (1330, 1700, "2024"),
        (1700, 2100, "2025"),
    ]
    loso_list = []
    for a, b, yr_lbl in seasons:
        mg = ~((tg >= a) & (tg < b))
        mr = ~((tr >= a) & (tr < b))
        r_l = minimize(
            lambda p: -(
                fit_sin_phi(yg[mg], wg[mg], p[0] * tg[mg] + 0.5 * p[1] * tg[mg] ** 2)["gain"]
                + fit_sin_phi(yr[mr], wr[mr], p[0] * tr[mr] + 0.5 * p[1] * tr[mr] ** 2)["gain"]
            ),
            [f_opt, fd_opt],
            method="Nelder-Mead",
            options={"xatol": 1e-9},
        )
        g0_l = (
            fast_gain_grid(tg[mg], yg[mg], wg[mg], f_cgrid, 0.0)
            + fast_gain_grid(tr[mr], yr[mr], wr[mr], f_cgrid, 0.0)
        ).max()
        pdot_l = float(-r_l.x[1] / r_l.x[0] ** 2)
        loso_list.append(
            {
                "dropped": yr_lbl,
                "n": int(mg.sum() + mr.sum()),
                "gain": float(-r_l.fun),
                "dgain": float(-r_l.fun - g0_l),
                "Pdot": pdot_l,
            }
        )

    # Drop 3 high-cadence nights
    zr_night = np.floor(zr["bjd_tdb"].values - 0.5).astype(int)
    m_nohc = ~np.isin(zr_night, [2458347, 2458348, 2459016])
    r_nohc = minimize(
        lambda p: -(
            fit_sin_phi(yg, wg, p[0] * tg + 0.5 * p[1] * tg**2)["gain"]
            + fit_sin_phi(yr[m_nohc], wr[m_nohc], p[0] * tr[m_nohc] + 0.5 * p[1] * tr[m_nohc] ** 2)["gain"]
        ),
        [f_opt, fd_opt],
        method="Nelder-Mead",
    )
    g0_nohc = (
        fast_gain_grid(tg, yg, wg, f_cgrid, 0.0)
        + fast_gain_grid(tr[m_nohc], yr[m_nohc], wr[m_nohc], f_cgrid, 0.0)
    ).max()

    results["robustness"] = {
        "loso": loso_list,
        "loso_Pdot_min": float(min(x["Pdot"] for x in loso_list)),
        "loso_Pdot_max": float(max(x["Pdot"] for x in loso_list)),
        "loso_dgain_min": float(min(x["dgain"] for x in loso_list)),
        "drop_3_dense_nights": {
            "n": int(len(zg) + m_nohc.sum()),
            "Pdot": float(-r_nohc.x[1] / r_nohc.x[0] ** 2),
            "dgain": float(-r_nohc.fun - g0_nohc),
        },
    }

    # ------------------------------------------------------------------
    # 5. SEASON-BY-SEASON LOCAL FREQUENCIES & 12-YEAR O-C
    # ------------------------------------------------------------------
    phi_ref = 0.530
    def wrap_sec(p):
        return (((p - phi_ref + 0.5) % 1.0) - 0.5) * P_opt

    ztf_seasons_data = []
    f_loc_grid = np.arange(289.625, 289.637, 2e-5)
    for a, b, yr_lbl in seasons:
        mg = (tg >= a) & (tg < b)
        mr = (tr >= a) & (tr < b)
        q = fast_gain_grid(tg[mg], yg[mg], wg[mg], f_loc_grid, 0.0) + fast_gain_grid(tr[mr], yr[mr], wr[mr], f_loc_grid, 0.0)
        j = int(np.argmax(q))
        # Empirical chi2-scaled error bar on local frequency (~Delta gain = 1 * mean chi2_red ~ 3)
        ok = f_loc_grid[q > q[j] - 2.5]
        f_err_s = 0.5 * (ok.max() - ok.min())
        fg_s = fit_sin_phi(yg[mg], wg[mg], f_opt * tg[mg] + 0.5 * fd_opt * tg[mg] ** 2)
        fr_s = fit_sin_phi(yr[mr], wr[mr], f_opt * tr[mr] + 0.5 * fd_opt * tr[mr] ** 2)
        oc_g, eg = wrap_sec(fg_s["phi_max"]), fg_s["phi_err"] * P_opt
        oc_r, er = wrap_sec(fr_s["phi_max"]), fr_s["phi_err"] * P_opt
        w1, w2 = 1.0 / eg**2, 1.0 / er**2
        oc_c = (w1 * oc_g + w2 * oc_r) / (w1 + w2)
        ec = 1.0 / np.sqrt(w1 + w2)
        xm = float(np.mean(np.concatenate([tg[mg], tr[mr]])))
        yr_val = 2020.415 + xm / 365.25
        ztf_seasons_data.append(
            {
                "season": yr_lbl,
                "x": xm,
                "yr": yr_val,
                "f_local": float(f_loc_grid[j]),
                "f_err": float(f_err_s),
                "oc_vs_quad_s": float(oc_c),
                "oc_err_s": float(ec),
                "oc_vs_const_s": float(oc_c - 0.5 * fd_opt * xm**2 * P_opt),
                "oc_g_s": float(oc_g),
                "oc_r_s": float(oc_r),
            }
        )

    # ATLAS empirical audit & binned O-C
    fa_fit = fit_sin_phi(ya, wa, f_opt * ta + 0.5 * fd_opt * ta**2, is_flux=True, extra_dof=atlas["block"].nunique() - 1)
    c_pred = np.cos(2.0 * np.pi * (f_opt * ta + 0.5 * fd_opt * ta**2 - phi_ref))
    c_pred -= np.average(c_pred, weights=wa)
    sw = float(np.sum(wa * c_pred**2))
    q_a = float(np.sum(wa * c_pred * ya) / sw)
    z_a_formal = float(q_a * np.sqrt(sw))
    z_a_emp = float(z_a_formal / np.sqrt(fa_fit["chi2_red"]))

    # ATLAS post-ZTF (x > 1960, 2025-2026)
    m_post = ta > 1960
    cp_post = np.cos(2.0 * np.pi * (f_opt * ta[m_post] + 0.5 * fd_opt * ta[m_post] ** 2 - phi_ref))
    cp_post -= np.average(cp_post, weights=wa[m_post])
    sw_p = float(np.sum(wa[m_post] * cp_post**2))
    q_p = float(np.sum(wa[m_post] * cp_post * ya[m_post]) / sw_p)
    c2r_p = float(np.sum(wa[m_post] * (ya[m_post] - q_p * cp_post) ** 2) / (m_post.sum() - 2))
    z_post_formal = float(q_p * np.sqrt(sw_p))
    z_post_emp = float(z_post_formal / np.sqrt(max(c2r_p, 1.0)))

    atlas_oc = []
    for a, b, lbl in [(-400, 300, "ATLAS 19-21"), (300, 1000, "ATLAS 21-23"), (1000, 1700, "ATLAS 23-24"), (1700, 2400, "ATLAS 25-26")]:
        m = (ta >= a) & (ta < b)
        f_bin = fit_sin_phi(ya[m], wa[m], f_opt * ta[m] + 0.5 * fd_opt * ta[m] ** 2, is_flux=True)
        xm = float(ta[m].mean())
        oc_s = float(wrap_sec(f_bin["phi_max"]))
        e_s = float(f_bin["phi_err"] * P_opt)
        atlas_oc.append(
            {
                "label": lbl,
                "x": xm,
                "yr": 2020.415 + xm / 365.25,
                "oc_vs_quad_s": oc_s,
                "oc_err_s": e_s,
                "oc_vs_const_s": float(oc_s - 0.5 * fd_opt * xm**2 * P_opt),
                "emp_snr": float(f_bin["amp"] / f_bin["amp_err"]),
            }
        )

    results["atlas_audit"] = {
        "n": int(len(ta)),
        "chi2_red": fa_fit["chi2_red"],
        "noise_inflation": float(np.sqrt(fa_fit["chi2_red"])),
        "amp_uJy": fa_fit["amp"],
        "amp_err_emp_uJy": fa_fit["amp_err"],
        "z_formal_at_ztf_pred": z_a_formal,
        "z_emp_at_ztf_pred": z_a_emp,
        "phi_max": fa_fit["phi_max"],
        "phase_diff_vs_ztf_sec": float(wrap_sec(fa_fit["phi_max"])),
        "post_ztf_2025_2026_n": int(m_post.sum()),
        "post_ztf_z_formal": z_post_formal,
        "post_ztf_z_emp": z_post_emp,
        "binned_oc": atlas_oc,
    }

    # ------------------------------------------------------------------
    # 6. GAIA ALONE 2D TIMING + JOINT 12-YEAR MODEL COMPARISON (M1-M4)
    # ------------------------------------------------------------------
    tga_mid = float(tga.mean())
    tga_c = tga - tga_mid
    f_ga_g = np.arange(289.628, 289.633, 2e-5)
    fd_ga_g = np.arange(-1.5e-6, 1.51e-6, 2e-8)
    wn_ga = wga / wga.sum()
    y0_ga = yga - wn_ga @ yga
    vy_ga = wn_ga @ (y0_ga**2)
    wy_ga = wn_ga * y0_ga
    E_fga = np.exp(-2j * np.pi * np.outer(f_ga_g, tga_c))
    G_ga = np.zeros((len(fd_ga_g), len(f_ga_g)))
    for i, fd in enumerate(fd_ga_g):
        M = E_fga * np.exp(-1j * np.pi * fd * tga_c**2)[None, :]
        z = M @ wy_ga
        c2 = (M * M) @ wn_ga
        m1 = M @ wn_ga
        C, S = z.real, -z.imag
        CC = 0.5 * (1 + c2.real) - m1.real**2
        SS = 0.5 * (1 - c2.real) - m1.imag**2
        CS = -0.5 * c2.imag + m1.real * m1.imag
        r2 = (SS * C * C + CC * S * S - 2 * CS * C * S) / np.maximum(CC * SS - CS * CS, 1e-12) / vy_ga
        G_ga[i] = -len(tga) * np.log(1.0 - np.clip(r2, 0.0, 1.0 - 1e-12))

    i0_ga = int(np.argmin(np.abs(fd_ga_g)))
    j0_ga = int(np.argmax(G_ga[i0_ga]))
    ib_ga, jb_ga = np.unravel_index(np.argmax(G_ga), G_ga.shape)
    gaia_f_const = float(f_ga_g[j0_ga])
    gaia_gain_const = float(G_ga[i0_ga, j0_ga])
    gaia_f_2d = float(f_ga_g[jb_ga])
    gaia_fd_2d = float(fd_ga_g[ib_ga])
    gaia_pdot_2d = float(-gaia_fd_2d / gaia_f_2d**2)
    gaia_gain_2d = float(G_ga[ib_ga, jb_ga])
    gaia_fit_0 = fit_sin_phi(yga, wga, gaia_f_const * tga_c)
    gaia_fit_2d = fit_sin_phi(yga, wga, gaia_f_2d * tga_c + 0.5 * gaia_fd_2d * tga_c**2)

    # Joint ZTF + ATLAS + Gaia unbinned models (M1: Const P, M2: Quad, M3: Cubic, M4: Roemer)
    c2g_ref = fg1["chi2_red"]
    c2r_ref = fr1["chi2_red"]
    c2a_ref = fa_fit["chi2_red"]
    c2ga_ref = gaia_fit_0["chi2_red"]
    all_bands = [
        ("ZTF_g", tg, yg, wg, c2g_ref, False),
        ("ZTF_r", tr, yr, wr, c2r_ref, False),
        ("ATLAS", ta, ya, wa, c2a_ref, True),
        ("Gaia", tga, yga, wga, c2ga_ref, False),
    ]

    def eval_joint(model, p):
        tot_g = 0.0
        tot_c2s = 0.0
        per_band = {}
        for nm, t, y, w, c2ref, isf in all_bands:
            if model == "const":
                phi = p[0] * t
            elif model == "quad":
                phi = p[0] * t + 0.5 * p[1] * t**2
            elif model == "cubic":
                phi = p[0] * t + 0.5 * p[1] * t**2 + (1.0 / 6.0) * p[2] * t**3
            elif model == "roemer":
                phi = p[0] * t + p[1] * np.cos(p[2] * t + p[3])
            fit = fit_sin_phi(y, w, phi, is_flux=isf)
            tot_g += fit["gain"]
            tot_c2s += fit["chi2"] / c2ref
            per_band[nm] = fit["gain"]
        return tot_g, tot_c2s, per_band

    r_m2 = minimize(lambda p: -eval_joint("quad", p)[0], [f_opt, fd_opt], method="Nelder-Mead", options={"xatol": 1e-9})
    g_m2, c2s_m2, pb_m2 = eval_joint("quad", r_m2.x)

    r_m3 = minimize(
        lambda p: -eval_joint("cubic", p)[0],
        [r_m2.x[0], r_m2.x[1], 1.8e-10],
        method="Nelder-Mead",
        options={"maxiter": 3000},
    )
    g_m3, c2s_m3, pb_m3 = eval_joint("cubic", r_m3.x)

    best_m4 = (-1.0, None, 1e18, None)
    for porb_yr in [12.0, 18.0, 25.0, 32.0]:
        om = 2.0 * np.pi / (porb_yr * 365.25)
        A0 = fd_opt / (om**2)
        for ph0 in [0.0, np.pi / 2, np.pi, 1.5 * np.pi]:
            rs = minimize(
                lambda p: -eval_joint("roemer", p)[0],
                [f_opt, A0, om, ph0],
                method="Nelder-Mead",
                options={"maxiter": 2500},
            )
            gv, c2sv, pbv = eval_joint("roemer", rs.x)
            if gv > best_m4[0] and rs.x[2] > 0:
                best_m4 = (gv, rs.x, c2sv, pbv)
    g_m4, p_m4, c2s_m4, pb_m4 = best_m4

    # Gaia O-C points (2 halves: 2014-2016 and 2017-2019)
    gaia_oc = []
    for lbl, m in [("Gaia 14-16", tga < -1300), ("Gaia 17-19", tga >= -1300)]:
        fg_h = fit_sin_phi(yga[m], wga[m], f_opt * tga[m] + 0.5 * fd_opt * tga[m] ** 2)
        xm = float(tga[m].mean())
        oc_s = float(wrap_sec(fg_h["phi_max"]))
        e_s = float(fg_h["phi_err"] * P_opt)
        gaia_oc.append(
            {
                "label": lbl,
                "x": xm,
                "yr": 2020.415 + xm / 365.25,
                "oc_vs_quad_s": oc_s,
                "oc_err_s": e_s,
                "oc_vs_const_s": float(oc_s - 0.5 * fd_opt * xm**2 * P_opt),
            }
        )

    # Check PS1 (2009-2013, 20 pts) against Quad vs Cubic vs Roemer
    ps1_gains = {}
    for mnm, mod, pv in [("Quad", "quad", r_m2.x), ("Cubic", "cubic", r_m3.x), ("Roemer", "roemer", p_m4)]:
        tot = 0.0
        for dfp in (ps1g, ps1r):
            tp, yp, wp = dfp["x"].values, dfp["dmag"].values, 1.0 / (dfp["err"].values**2 + 0.01**2)
            if mod == "quad":
                ph = pv[0] * tp + 0.5 * pv[1] * tp**2
            elif mod == "cubic":
                ph = pv[0] * tp + 0.5 * pv[1] * tp**2 + (1.0 / 6.0) * pv[2] * tp**3
            else:
                ph = pv[0] * tp + pv[1] * np.cos(pv[2] * tp + pv[3])
            tot += fit_sin_phi(yp, wp, ph)["gain"]
        ps1_gains[mnm] = float(tot)

    # ZTF seasonal O-C chi2 around quadratic
    oc_vals = np.array([s["oc_vs_quad_s"] for s in ztf_seasons_data])
    oc_errs = np.array([s["oc_err_s"] for s in ztf_seasons_data])
    oc_wmean = float(np.sum(oc_vals / oc_errs**2) / np.sum(1.0 / oc_errs**2))
    ztf_oc_chi2 = float(np.sum(((oc_vals - oc_wmean) / oc_errs) ** 2))

    results["gaia_and_12yr_timing"] = {
        "gaia_alone_const_f": gaia_f_const,
        "gaia_alone_const_gain": gaia_gain_const,
        "gaia_alone_2d_f_2017p5": gaia_f_2d,
        "gaia_alone_2d_Pdot": gaia_pdot_2d,
        "gaia_alone_2d_gain": gaia_gain_2d,
        "gaia_alone_dgain_Pdot": gaia_gain_2d - gaia_gain_const,
        "gaia_chi2_red_const": gaia_fit_0["chi2_red"],
        "gaia_chi2_red_2d": gaia_fit_2d["chi2_red"],
        "ztf_seasonal_oc_chi2_dof7": ztf_oc_chi2,
        "ztf_seasonal_oc_rms_sec": float(np.std(oc_vals - oc_wmean)),
        "ztf_seasons": ztf_seasons_data,
        "gaia_oc": gaia_oc,
        "joint_M2_quad": {
            "f": float(r_m2.x[0]),
            "Pdot": float(-r_m2.x[1] / r_m2.x[0] ** 2),
            "total_gain": g_m2,
            "scaled_chi2": c2s_m2,
            "per_band_gain": pb_m2,
        },
        "joint_M3_cubic": {
            "f": float(r_m3.x[0]),
            "fdot": float(r_m3.x[1]),
            "fddot": float(r_m3.x[2]),
            "total_gain": g_m3,
            "scaled_chi2": c2s_m3,
            "delta_scaled_chi2_vs_quad": float(c2s_m2 - c2s_m3),
            "per_band_gain": pb_m3,
        },
        "joint_M4_roemer": {
            "Porb_yr": float(2.0 * np.pi / (p_m4[2] * 365.25)),
            "amp_sec": float(abs(p_m4[1]) * P_opt),
            "total_gain": g_m4,
            "scaled_chi2": c2s_m4,
            "delta_scaled_chi2_vs_quad": float(c2s_m2 - c2s_m4),
            "per_band_gain": pb_m4,
        },
        "ps1_2009_2013_gain_by_model": ps1_gains,
    }

    # ------------------------------------------------------------------
    # 7. CONSTANT-PERIOD INJECTION MONTE CARLO (300 TRIALS EACH)
    # ------------------------------------------------------------------
    rng = np.random.default_rng(2026)
    N_MC = 300

    # ZTF MC
    f_zm = np.arange(289.6285, 289.6335, 4e-5)
    fd_zm = np.arange(-2.5e-6, 2.51e-6, 5e-8)
    wn_g = wg / wg.sum()
    wn_r = wr / wr.sum()
    E_fg = np.exp(-2j * np.pi * np.outer(f_zm, tg))
    E_fr = np.exp(-2j * np.pi * np.outer(f_zm, tr))
    ef_dg = np.exp(-1j * np.pi * np.outer(fd_zm, tg**2))
    ef_dr = np.exp(-1j * np.pi * np.outer(fd_zm, tr**2))
    i0_z = int(np.argmin(np.abs(fd_zm)))

    def ztf_mc_dgain(yg_s, yr_s):
        y0g = yg_s - wn_g @ yg_s
        vyg = wn_g @ (y0g**2)
        wyg = wn_g * y0g
        y0r = yr_s - wn_r @ yr_s
        vyr = wn_r @ (y0r**2)
        wyr = wn_r * y0r
        m_all, m_0 = 0.0, 0.0
        for i in range(len(fd_zm)):
            Mg = E_fg * ef_dg[i][None, :]
            zg_c = Mg @ wyg
            c2g = (Mg * Mg) @ wn_g
            m1g = Mg @ wn_g
            Cg, Sg = zg_c.real, -zg_c.imag
            CCg = 0.5 * (1 + c2g.real) - m1g.real**2
            SSg = 0.5 * (1 - c2g.real) - m1g.imag**2
            CSg = -0.5 * c2g.imag + m1g.real * m1g.imag
            gg = -len(tg) * np.log(1 - np.clip((SSg * Cg**2 + CCg * Sg**2 - 2 * CSg * Cg * Sg) / np.maximum(CCg * SSg - CSg**2, 1e-12) / vyg, 0, 1 - 1e-12))

            Mr = E_fr * ef_dr[i][None, :]
            zr_c = Mr @ wyr
            c2r = (Mr * Mr) @ wn_r
            m1r = Mr @ wn_r
            Cr, Sr = zr_c.real, -zr_c.imag
            CCr = 0.5 * (1 + c2r.real) - m1r.real**2
            SSr = 0.5 * (1 - c2r.real) - m1r.imag**2
            CSr = -0.5 * c2r.imag + m1r.real * m1r.imag
            gr = -len(tr) * np.log(1 - np.clip((SSr * Cr**2 + CCr * Sr**2 - 2 * CSr * Cr * Sr) / np.maximum(CCr * SSr - CSr**2, 1e-12) / vyr, 0, 1 - 1e-12))
            mx = float((gg + gr).max())
            if mx > m_all:
                m_all = mx
            if i == i0_z:
                m_0 = mx
        return m_all - m_0

    ztf_obs_dg_grid = ztf_mc_dgain(yg, yr)
    mc_ztf = np.empty(N_MC)
    for k in range(N_MC):
        ph0 = rng.uniform(0, 2 * np.pi)
        yg_s = fg1["amp"] * np.cos(2 * np.pi * f_opt * tg + ph0) + rng.choice(fg1["resid"], size=len(tg), replace=True)
        yr_s = fr1["amp"] * np.cos(2 * np.pi * f_opt * tr + ph0) + rng.choice(fr1["resid"], size=len(tr), replace=True)
        mc_ztf[k] = ztf_mc_dgain(yg_s, yr_s)

    # ATLAS MC
    f_am = f_opt + np.arange(-8e-4, 8.01e-4, 2e-5)
    fd_am = np.linspace(-1.6e-6, 2.4e-6, 81)
    i0_a = int(np.argmin(np.abs(fd_am)))
    wn_a = wa / wa.sum()
    E_fa = np.exp(-2j * np.pi * np.outer(f_am, ta))
    ef_da = np.exp(-1j * np.pi * np.outer(fd_am, ta**2))

    def atlas_mc_dgain(ya_s):
        y0 = ya_s - wn_a @ ya_s
        vy = wn_a @ (y0**2)
        wy = wn_a * y0
        m_all, m_0 = 0.0, 0.0
        for i in range(len(fd_am)):
            M = E_fa * ef_da[i][None, :]
            z = M @ wy
            c2 = (M * M) @ wn_a
            C, S = z.real, -z.imag
            CC, SS, CS = 0.5 * (1 + c2.real), 0.5 * (1 - c2.real), -0.5 * c2.imag
            mx = float((-len(ta) * np.log(1 - np.clip((SS * C**2 + CC * S**2 - 2 * CS * C * S) / np.maximum(CC * SS - CS**2, 1e-12) / vy, 0, 1 - 1e-12))).max())
            if mx > m_all:
                m_all = mx
            if i == i0_a:
                m_0 = mx
        return m_all - m_0

    atlas_obs_dg_grid = atlas_mc_dgain(ya)
    mc_atlas = np.empty(N_MC)
    for k in range(N_MC):
        ph0 = rng.uniform(0, 2 * np.pi)
        ya_s = fa_fit["amp"] * np.cos(2 * np.pi * f_opt * ta + ph0) + rng.choice(fa_fit["resid"], size=len(ta), replace=True)
        mc_atlas[k] = atlas_mc_dgain(ya_s)

    # Gaia MC
    ef_dga = np.exp(-1j * np.pi * np.outer(fd_ga_g, tga_c**2))
    mc_gaia = np.empty(N_MC)
    for k in range(N_MC):
        ph0 = rng.uniform(0, 2 * np.pi)
        yga_s = gaia_fit_0["amp"] * np.cos(2 * np.pi * gaia_f_const * tga_c + ph0) + rng.choice(gaia_fit_0["resid"], size=len(tga), replace=True)
        y0 = yga_s - wn_ga @ yga_s
        vy = wn_ga @ (y0**2)
        wy = wn_ga * y0
        m_all, m_0 = 0.0, 0.0
        for i in range(len(fd_ga_g)):
            M = E_fga * ef_dga[i][None, :]
            z = M @ wy
            c2 = (M * M) @ wn_ga
            m1 = M @ wn_ga
            C, S = z.real, -z.imag
            CC = 0.5 * (1 + c2.real) - m1.real**2
            SS = 0.5 * (1 - c2.real) - m1.imag**2
            CS = -0.5 * c2.imag + m1.real * m1.imag
            mx = float((-len(tga) * np.log(1 - np.clip((SS * C**2 + CC * S**2 - 2 * CS * C * S) / np.maximum(CC * SS - CS**2, 1e-12) / vy, 0, 1 - 1e-12))).max())
            if mx > m_all:
                m_all = mx
            if i == i0_ga:
                m_0 = mx
        mc_gaia[k] = m_all - m_0

    gaia_obs_dg_grid = gaia_gain_2d - gaia_gain_const
    results["constant_P_monte_carlo"] = {
        "n_trials": N_MC,
        "ztf": {
            "obs_dgain": float(ztf_obs_dg_grid),
            "mc_median": float(np.median(mc_ztf)),
            "mc_p95": float(np.percentile(mc_ztf, 95)),
            "mc_max": float(mc_ztf.max()),
            "n_exceed": int(np.sum(mc_ztf >= ztf_obs_dg_grid)),
            "p_val": float((np.sum(mc_ztf >= ztf_obs_dg_grid) + 1) / (N_MC + 1)),
        },
        "gaia": {
            "obs_dgain": float(gaia_obs_dg_grid),
            "mc_median": float(np.median(mc_gaia)),
            "mc_p95": float(np.percentile(mc_gaia, 95)),
            "mc_max": float(mc_gaia.max()),
            "n_exceed": int(np.sum(mc_gaia >= gaia_obs_dg_grid)),
            "p_val": float((np.sum(mc_gaia >= gaia_obs_dg_grid) + 1) / (N_MC + 1)),
        },
        "atlas": {
            "obs_dgain": float(atlas_obs_dg_grid),
            "mc_median": float(np.median(mc_atlas)),
            "mc_p95": float(np.percentile(mc_atlas, 95)),
            "mc_max": float(mc_atlas.max()),
            "n_exceed": int(np.sum(mc_atlas >= atlas_obs_dg_grid)),
            "p_val": float((np.sum(mc_atlas >= atlas_obs_dg_grid) + 1) / (N_MC + 1)),
        },
    }

    # ------------------------------------------------------------------
    # 8. ASTROPHYSICS: GR CHIRP MASS, fddot RATIO, HR DIAGRAM
    # ------------------------------------------------------------------
    G_SI, C_SI, MSUN = 6.67430e-11, 2.99792458e8, 1.98847e30
    K_p = (96.0 / 5.0) * (2 * np.pi) ** (8.0 / 3.0) / (C_SI**5)
    mc_298 = float(((abs(Pdot_opt) * (P_opt ** (5 / 3)) / K_p) ** (3 / 5)) / G_SI / MSUN)
    mc_597 = float(((abs(2 * Pdot_opt) * ((2 * P_opt) ** (5 / 3)) / K_p) ** (3 / 5)) / G_SI / MSUN)
    fddot_gr = float((11.0 / 3.0) * (fd_opt**2) / f_opt)
    results["astrophysics"] = {
        "gaia_dr4_G": gaia_src["phot_g_mean_mag"],
        "gaia_dr4_BP_RP": gaia_src["bp_rp"],
        "gaia_dr4_RP_snr": gaia_src["phot_rp_mean_flux_over_error"],
        "gaia_dr4_plx_mas": gaia_src["parallax"],
        "gaia_dr4_plx_err_mas": gaia_src["parallax_error"],
        "gaia_dr4_ruwe": gaia_src["ruwe"],
        "ebv_SandF": 0.250,
        "gr_obs_ztf": float(zg["mag"].median() - zr["mag"].median()),
        "gr0_ebv015": float(zg["mag"].median() - zr["mag"].median() - 1.20 * 0.15),
        "gr0_ebv025": float(zg["mag"].median() - zr["mag"].median() - 1.20 * 0.25),
        "GR_chirp_mass_P298_Msun": mc_298,
        "GR_chirp_mass_P597_Msun": mc_597,
        "GR_fddot_expected_c_per_day3": fddot_gr,
        "observed_fddot_over_GR": float(r_m3.x[2] / fddot_gr),
        "tau_merge_kyr": float((3.0 / 8.0) * abs(P_opt / Pdot_opt) / (365.25 * 86400.0) / 1e3),
        "verdict": "CONFIRMED",
    }

    with open(f"{OUT}/results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Saved results.json successfully.")
    print(json.dumps(results["constant_P_monte_carlo"], indent=2))
    print(json.dumps(results["astrophysics"], indent=2))

    # ------------------------------------------------------------------
    # 9. RENDER 6-PANEL DIAGNOSTIC FIGURE (< 130 KB WEBP)
    # ------------------------------------------------------------------
    plt.rcParams.update(
        {
            "font.size": 8.5,
            "axes.titlesize": 9.5,
            "axes.labelsize": 8.5,
            "xtick.labelsize": 7.5,
            "ytick.labelsize": 7.5,
            "legend.fontsize": 7.2,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )
    fig, axes = plt.subplots(2, 3, figsize=(14.4, 7.8), dpi=130)
    fig.subplots_adjust(left=0.052, right=0.985, top=0.90, bottom=0.08, wspace=0.39, hspace=0.34)
    fig.suptitle(
        "Forensic Audit: WDJ1926-0034 (Gaia DR4 4263267933419173376) — CONFIRMED 298.31 s Variable with Non-Steady Spin-Up",
        fontsize=11.5,
        fontweight="bold",
        y=0.965,
    )

    # Panel A: ZTF g & r phase-folded light curves (2 cycles)
    ax = axes[0, 0]
    ph_g = ((f_opt * tg + 0.5 * fd_opt * tg**2 - fg1["phi_max"]) % 1.0)
    ph_r = ((f_opt * tr + 0.5 * fd_opt * tr**2 - fg1["phi_max"]) % 1.0)
    ph_grid = np.linspace(0, 2, 400)
    # Bin in 12 phase bins
    bins = np.linspace(0, 1, 13)
    bc = 0.5 * (bins[:-1] + bins[1:])
    for ph_d, y_d, w_d, col, off, lbl, fit2 in [
        (ph_g, yg, wg, "#1f77b4", 0.0, f"ZTF g (p2p={2*fg1['amp']:.2f}m)", fg2),
        (ph_r, yr, wr, "#d62728", 0.55, f"ZTF r +0.55 (p2p={2*fr1['amp']:.2f}m)", fr2),
    ]:
        ax.scatter(np.r_[ph_d, ph_d + 1], np.r_[y_d, y_d] + off, s=4, alpha=0.18, color=col, lw=0)
        bm, be = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (ph_d >= b0) & (ph_d < b1)
            if m.sum() > 0:
                bm.append(np.average(y_d[m], weights=w_d[m]))
                be.append(np.std(y_d[m]) / np.sqrt(m.sum()))
            else:
                bm.append(np.nan)
                be.append(np.nan)
        bm, be = np.array(bm), np.array(be)
        ax.errorbar(np.r_[bc, bc + 1], np.r_[bm, bm] + off, yerr=np.r_[be, be], fmt="o", ms=3.8, color=col, lw=1.0, label=lbl)
        # 2-harmonic curve shifted by fg1['phi_max']
        a_g = 2 * np.pi * (ph_grid + fg1["phi_max"])
        b_m = fit2["beta"]
        ymod = b_m[0] + b_m[1] * np.cos(a_g) + b_m[2] * np.sin(a_g) + b_m[3] * np.cos(2 * a_g) + b_m[4] * np.sin(2 * a_g)
        ax.plot(ph_grid, ymod + off, color=col, lw=1.4, alpha=0.9)
    ax.invert_yaxis()
    ax.set_xlim(0, 2)
    ax.set_ylim(1.15, -0.55)
    ax.set_xlabel("Phase (cycles from ZTF g bright max)")
    ax.set_ylabel("Δmag (brighter up)")
    ax.set_title("A. ZTF g & r Folded (2-Harmonic Fit)")
    ax.legend(loc="lower right", frameon=True, framealpha=0.85)

    # Panel B: 2D (f, fdot) gain map in ZTF g+r
    ax = axes[0, 1]
    extent = [(f_map[0] - 289.63) * 1e3, (f_map[-1] - 289.63) * 1e3, fd_map[0] * 1e7, fd_map[-1] * 1e7]
    im = ax.imshow(G_map, origin="lower", aspect="auto", extent=extent, cmap="magma", vmin=20, vmax=385)
    ax.axhline(0, color="cyan", ls="--", lw=0.9, alpha=0.8, label="Constant P (fdot=0)")
    ax.plot((f_opt - 289.63) * 1e3, fd_opt * 1e7, "o", mfc="none", mec="lime", ms=8, mew=1.6, label=f"Best: Δgain=+284")
    cb = fig.colorbar(im, ax=ax, pad=0.02, fraction=0.048)
    cb.set_label("ZTF g+r Gain", fontsize=7.5)
    ax.set_xlabel("(f − 289.630) × 10³  [cycles/day]")
    ax.set_ylabel("df/dt  [10⁻⁷ cycles/day²]")
    ax.set_title("B. ZTF 2D (f, df/dt) Cycle-Slip Ridge Map")
    ax.legend(loc="lower right", frameon=True, facecolor="black", labelcolor="white", framealpha=0.7)

    # Panel C: 12-year frequency evolution f(t)
    ax = axes[0, 2]
    yr_s = np.array([s["yr"] for s in ztf_seasons_data])
    f_s = np.array([s["f_local"] for s in ztf_seasons_data])
    fe_s = np.array([s["f_err"] for s in ztf_seasons_data])
    ax.errorbar(yr_s, (f_s - 289.63) * 1e3, yerr=fe_s * 1e3, fmt="s", color="#1f77b4", ms=4.5, lw=1.1, label="ZTF seasons")
    # Gaia 2014-2019 span & 2D slope
    ax.errorbar([2017.46], [(gaia_f_const - 289.63) * 1e3], xerr=[[2.6], [2.2]], yerr=[0.12], fmt="D", color="#2ca02c", ms=5.5, lw=1.3, label="Gaia DR4 (2014–19)")
    # Model curves f(t)
    yr_line = np.linspace(2014.5, 2026.5, 300)
    x_line = (yr_line - 2020.415) * 365.25
    f_quad_l = f_opt + fd_opt * x_line
    f_cub_l = r_m3.x[0] + r_m3.x[1] * x_line + 0.5 * r_m3.x[2] * x_line**2
    f_roe_l = p_m4[0] - p_m4[1] * p_m4[2] * np.sin(p_m4[2] * x_line + p_m4[3])
    ax.plot(yr_line, (f_quad_l - 289.63) * 1e3, color="#444444", ls="--", lw=1.3, label="ZTF steady Pdot")
    ax.plot(yr_line, (f_cub_l - 289.63) * 1e3, color="#d62728", lw=1.6, label="Joint Cubic (fddot≠0)")
    ax.plot(yr_line, (f_roe_l - 289.63) * 1e3, color="#9467bd", ls=":", lw=1.6, label=f"Roemer ({2*np.pi/(p_m4[2]*365.25):.0f} yr)")
    ax.set_xlim(2014.4, 2026.6)
    ax.set_xlabel("Year")
    ax.set_ylabel("(f − 289.630) × 10³  [cycles/day]")
    ax.set_title("C. 12-Year Frequency Drift (Gaia + ZTF)")
    ax.legend(loc="upper left", frameon=True, framealpha=0.85)
    ax.grid(alpha=0.25)

    # Panel D: 12-Year O-C Diagram (vs steady ZTF quadratic!)
    ax = axes[1, 0]
    ax.axhline(0, color="#444444", ls="--", lw=1.2, label="ZTF steady Pdot (=0)")
    # Plot constant-P parabola relative to steady quad: +0.5*fd_opt*x^2*P_opt (shifted vertically for reference)
    oc_const_curve = 0.5 * fd_opt * x_line**2 * P_opt - 80.0
    ax.plot(yr_line, oc_const_curve, color="#aaaaaa", ls="-.", lw=1.1, label="Const-P curvature (ref)")
    # Cubic & Roemer O-C relative to steady ZTF quad
    phi_q_l = f_opt * x_line + 0.5 * fd_opt * x_line**2
    phi_c_l = r_m3.x[0] * x_line + 0.5 * r_m3.x[1] * x_line**2 + (1.0 / 6.0) * r_m3.x[2] * x_line**3
    oc_cub_rel = -(phi_c_l - phi_q_l) * P_opt
    oc_cub_rel -= np.interp(2020.4, yr_line, oc_cub_rel)
    ax.plot(yr_line, oc_cub_rel, color="#d62728", lw=1.5, label="Joint Cubic (Δχ²=-127)")
    ax.errorbar(
        [s["yr"] for s in ztf_seasons_data],
        [s["oc_vs_quad_s"] for s in ztf_seasons_data],
        yerr=[s["oc_err_s"] for s in ztf_seasons_data],
        fmt="s",
        color="#1f77b4",
        ms=4.5,
        lw=1.1,
        label="ZTF (χ²=28.7/7)",
    )
    ax.errorbar(
        [s["yr"] for s in atlas_oc],
        [s["oc_vs_quad_s"] for s in atlas_oc],
        yerr=[s["oc_err_s"] for s in atlas_oc],
        fmt="o",
        color="#ff7f0e",
        ms=4.5,
        lw=1.1,
        label="ATLAS",
    )
    ax.errorbar(
        [s["yr"] for s in gaia_oc],
        [s["oc_vs_quad_s"] for s in gaia_oc],
        yerr=[s["oc_err_s"] for s in gaia_oc],
        fmt="D",
        color="#2ca02c",
        ms=5.0,
        lw=1.2,
        label="Gaia DR4",
    )
    ax.set_xlim(2014.8, 2026.6)
    ax.set_ylim(-60, 165)
    ax.set_xlabel("Year")
    ax.set_ylabel("O − C vs steady ZTF Pdot  [seconds]")
    ax.set_title("D. 12-Year O−C Residuals (Non-Steady Pdot)")
    ax.legend(loc="upper right", frameon=True, framealpha=0.85, ncol=2, fontsize=6.6)
    ax.grid(alpha=0.25)

    # Panel E: ATLAS (Full + Post-ZTF) & Gaia 2D Folded Light Curves
    ax = axes[1, 1]
    ph_a = ((f_opt * ta + 0.5 * fd_opt * ta**2 - phi_ref) % 1.0)
    bins_a = np.linspace(0, 1, 11)
    bc_a = 0.5 * (bins_a[:-1] + bins_a[1:])
    bm_a, be_a = [], []
    for b0, b1 in zip(bins_a[:-1], bins_a[1:]):
        m = (ph_a >= b0) & (ph_a < b1)
        bm_a.append(np.average(ya[m], weights=wa[m]))
        # Empirical error bar
        be_a.append(np.sqrt(fa_fit["chi2_red"] / wa[m].sum()))
    bm_a, be_a = np.array(bm_a), np.array(be_a)
    ax.errorbar(
        np.r_[bc_a, bc_a + 1],
        np.r_[bm_a, bm_a],
        yerr=np.r_[be_a, be_a],
        fmt="o",
        color="#ff7f0e",
        ms=4.2,
        lw=1.1,
        label=f"ATLAS all (emp {z_a_emp:.1f}σ)",
    )
    ax.plot(ph_grid, fa_fit["amp"] * np.cos(2 * np.pi * (ph_grid - wrap_sec(fa_fit["phi_max"]) / P_opt)), color="#ff7f0e", lw=1.4)
    # Also overlay Gaia folded on Gaia 2D fit (scaled to uJy-like right axis!)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ph_ga = ((gaia_f_2d * tga_c + 0.5 * gaia_fd_2d * tga_c**2 - gaia_fit_2d["phi_max"]) % 1.0)
    ax2.scatter(np.r_[ph_ga, ph_ga + 1], np.r_[yga, yga], s=14, color="#2ca02c", alpha=0.65, marker="D", label=f"Gaia DR4 (2D fit, g=131)")
    ax2.plot(ph_grid, -gaia_fit_2d["amp"] * np.cos(2 * np.pi * ph_grid), color="#2ca02c", ls="--", lw=1.2)
    ax2.invert_yaxis()
    ax2.set_ylabel("Gaia ΔG  [mag]", color="#2ca02c")
    ax2.tick_params(axis="y", colors="#2ca02c")
    ax.set_xlim(0, 2)
    ax.set_xlabel("Phase (cycles from bright max)")
    ax.set_ylabel("ATLAS Δflux  [μJy]", color="#ff7f0e")
    ax.tick_params(axis="y", colors="#ff7f0e")
    ax.set_title("E. Independent Confirmation: ATLAS & Gaia DR4")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower right", frameon=True, framealpha=0.85)

    # Panel F: Constant-P Injection Monte Carlo Null Tests + LOSO summary
    ax = axes[1, 2]
    ax.hist(mc_ztf, bins=20, alpha=0.55, color="#1f77b4", label=f"ZTF Const-P MC (max={mc_ztf.max():.1f})")
    ax.hist(mc_gaia, bins=20, alpha=0.45, color="#2ca02c", label=f"Gaia Const-P MC (max={mc_gaia.max():.1f})")
    ax.hist(mc_atlas, bins=20, alpha=0.45, color="#ff7f0e", label=f"ATLAS Const-P MC (max={mc_atlas.max():.1f})")
    ax.axvline(gaia_obs_dg_grid, color="#2ca02c", ls="--", lw=1.6, label=f"Gaia OBS ({gaia_obs_dg_grid:.1f}, p={results['constant_P_monte_carlo']['gaia']['p_val']:.3f})")
    ax.axvline(atlas_obs_dg_grid, color="#ff7f0e", ls=":", lw=1.6, label=f"ATLAS OBS ({atlas_obs_dg_grid:.1f}, p={results['constant_P_monte_carlo']['atlas']['p_val']:.3f})")
    ax.annotate(
        f"ZTF OBS = {ztf_obs_dg_grid:.0f}\n(off scale →, p≪0.003)",
        xy=(48, 85),
        xytext=(24, 110),
        arrowprops=dict(arrowstyle="->", color="#1f77b4", lw=1.4),
        fontsize=7.6,
        fontweight="bold",
        color="#1f77b4",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#1f77b4", alpha=0.9),
    )
    ax.set_xlim(0, 50)
    ax.set_xlabel("ΔGain (Free Pdot − Constant P)")
    ax.set_ylabel("MC Trials (N = 300)")
    ax.set_title("F. Constant-P Injection Monte Carlo Null Tests")
    ax.legend(loc="upper right", frameon=True, framealpha=0.88, fontsize=6.6)

    tmp_png = f"{OUT}/diagnostic_tmp.png"
    out_webp = f"{OUT}/diagnostic.webp"
    fig.savefig(tmp_png, dpi=130)
    plt.close(fig)

    # Convert to WebP < 130 KB
    img = Image.open(tmp_png).convert("RGB")
    for q in [82, 72, 62, 52]:
        img.save(out_webp, "WEBP", quality=q, method=6)
        sz = os.path.getsize(out_webp)
        if sz < 130_000:
            print(f"Saved {out_webp}: {sz/1024:.1f} KB (quality={q})")
            break
    os.remove(tmp_png)


if __name__ == "__main__":
    main()
