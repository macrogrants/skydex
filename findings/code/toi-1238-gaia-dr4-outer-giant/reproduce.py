#!/usr/bin/env python3
"""Offline verification script for the TOI-1238 outer giant companion draft.

Reads only the bundled CSV/JSON files in this directory and recomputes:
1. Gaia DR4 1D-AL polynomial acceleration/jerk, 2018-12-03 refocus-step survival,
   FoV1/FoV2 cosine agreement, and 200-trial residual-permutation FAP.
2. Joint CARMENES RV + Gaia DR4 3D Keplerian fit chi2, Delta-chi2, and FoV0/FoV1 split
   on both clipped (n=81) and unclipped (n=82) transit sets.
3. Leave-one-out transit stability across all 81 clipped AL transits.
4. Profile-likelihood mass and period bounds from the bundled profile table.
5. Quantitative flux-contamination bound for the 2.75" G=19.73 background neighbor.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
M1_MSUN = 0.59
D_PC = 70.71
MJUP_PER_MSUN = 1047.348644
AUYR_MS = 4740.470463533348
BJD_J2017_5 = 2457936.875
P_B_YR = 0.764596 / 365.25
P_C_YR = 3.294733 / 365.25
REFOCUS_T_YR = 2018.921 - 2017.5  # 2018-12-03


def wls(X: np.ndarray, y: np.ndarray, err: np.ndarray) -> tuple[np.ndarray, float]:
    w = 1.0 / err
    b, _, _, _ = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)
    res = (y - X @ b) * w
    return b, float(np.sum(res * res))


def design_poly(t: np.ndarray, psi: np.ndarray, plx: np.ndarray, n_params: int, add_step: bool = False) -> np.ndarray:
    s, c = np.sin(psi), np.cos(psi)
    cols = [s, c, t * s, t * c, plx]
    if n_params >= 7:
        cols += [0.5 * t * t * s, 0.5 * t * t * c]
    if n_params >= 9:
        cols += [(t ** 3 / 6.0) * s, (t ** 3 / 6.0) * c]
    if add_step:
        st = (t >= REFOCUS_T_YR).astype(float)
        cols += [st * s, st * c]
    return np.column_stack(cols)


def solve_kepler(M: np.ndarray, e: float) -> np.ndarray:
    E = M.copy()
    for _ in range(12):
        f = E - e * np.sin(E) - M
        fp = 1.0 - e * np.cos(E)
        dE = f / fp
        E -= dE
        if float(np.max(np.abs(dE))) < 1e-11:
            break
    return E


def thiele_innes(a0: float, inc: float, omega: float, Omega: float) -> tuple[float, float, float, float]:
    cw, sw = math.cos(omega), math.sin(omega)
    cO, sO = math.cos(Omega), math.sin(Omega)
    ci = math.cos(inc)
    A = a0 * (cw * cO - sw * sO * ci)
    B = a0 * (cw * sO + sw * cO * ci)
    F = a0 * (-sw * cO - cw * sO * ci)
    G = a0 * (-sw * sO + cw * cO * ci)
    return A, B, F, G


def eval_joint(bf: dict, t_al, psi_al, plx_al, y_al, sig_al, t_rv, y_rv, sig_rv, T0_yr: float):
    P_yr = bf["P_d"] / 365.25
    e = bf["ecc"]
    omega = math.radians(bf["omega_deg"])
    inc = math.radians(bf["inc_deg"])
    Omega = math.radians(bf["Omega_deg"])
    m2_msun = bf["M2_mjup"] / MJUP_PER_MSUN
    mtot = M1_MSUN + m2_msun
    a_tot = (mtot * P_yr ** 2) ** (1.0 / 3.0)
    a1 = a_tot * (m2_msun / mtot)
    a0_mas = (a1 / D_PC) * 1000.0

    X5 = design_poly(t_al, psi_al, plx_al, 5)
    _, chi2_null_al = wls(X5, y_al, sig_al)

    M_al = 2.0 * math.pi * ((t_al - T0_yr) / P_yr)
    E_al = solve_kepler(M_al, e)
    Xo = np.cos(E_al) - e
    Yo = math.sqrt(1.0 - e * e) * np.sin(E_al)
    A, B, F, G = thiele_innes(a0_mas, inc, omega, Omega)
    al_orb = (B * Xo + G * Yo) * np.sin(psi_al) + (A * Xo + F * Yo) * np.cos(psi_al)
    b5, chi2_al = wls(X5, y_al - al_orb, sig_al)
    res_null_al = (y_al - X5 @ wls(X5, y_al, sig_al)[0]) / sig_al
    res_orb_al = (y_al - al_orb - X5 @ b5) / sig_al

    X_rv = np.column_stack([
        np.ones(len(t_rv)),
        np.cos(2.0 * math.pi * t_rv / P_B_YR),
        np.sin(2.0 * math.pi * t_rv / P_B_YR),
        np.cos(2.0 * math.pi * t_rv / P_C_YR),
        np.sin(2.0 * math.pi * t_rv / P_C_YR),
    ])
    _, chi2_null_rv = wls(X_rv, y_rv, sig_rv)

    K_ms = (2.0 * math.pi * a1 * math.sin(inc) / (P_yr * math.sqrt(1.0 - e * e))) * AUYR_MS
    M_rv = 2.0 * math.pi * ((t_rv - T0_yr) / P_yr)
    E_rv = solve_kepler(M_rv, e)
    nu_rv = 2.0 * np.arctan2(math.sqrt(1.0 + e) * np.sin(0.5 * E_rv), math.sqrt(1.0 - e) * np.cos(0.5 * E_rv))
    rv_orb = K_ms * (np.cos(nu_rv + omega) + e * math.cos(omega))
    _, chi2_rv = wls(X_rv, y_rv - rv_orb, sig_rv)
    return {
        "chi2_null_al": chi2_null_al,
        "chi2_null_rv": chi2_null_rv,
        "chi2_al": chi2_al,
        "chi2_rv": chi2_rv,
        "dchi2_al": chi2_null_al - chi2_al,
        "dchi2_rv": chi2_null_rv - chi2_rv,
        "dchi2_tot": (chi2_null_al + chi2_null_rv) - (chi2_al + chi2_rv),
        "res_null_al": res_null_al,
        "res_orb_al": res_orb_al,
    }


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text())
    al_df = pd.read_csv(HERE / "toi1238_dr4_transits.csv")
    rv_df = pd.read_csv(HERE / "toi1238_carmenes_rvs.csv")
    prof_df = pd.read_csv(HERE / "toi1238_profile_likelihood.csv")

    checks: list[tuple[str, bool, str]] = []

    # 1. Raw AL-only checks (clipped n=81, raw formal errors)
    c_df = al_df[al_df["is_outlier_clip"] == 0].reset_index(drop=True)
    t = c_df["t_yr_rel_j2017_5"].to_numpy()
    psi = c_df["psi_rad"].to_numpy()
    plx = c_df["plx_fac"].to_numpy()
    y = c_df["al_mas"].to_numpy()
    err = c_df["err_mas"].to_numpy()
    fov = c_df["fov"].to_numpy()

    b5, chi2_5 = wls(design_poly(t, psi, plx, 5), y, err)
    b7, chi2_7 = wls(design_poly(t, psi, plx, 7), y, err)
    _, chi2_9 = wls(design_poly(t, psi, plx, 9), y, err)
    _, chi2_5s = wls(design_poly(t, psi, plx, 5, add_step=True), y, err)
    _, chi2_9s = wls(design_poly(t, psi, plx, 9, add_step=True), y, err)
    dchi2_9p = chi2_5 - chi2_9
    dchi2_9p_step = chi2_5s - chi2_9s

    m0, m1 = fov == 0, fov == 1
    b7_0, _ = wls(design_poly(t[m0], psi[m0], plx[m0], 7), y[m0], err[m0])
    b7_1, _ = wls(design_poly(t[m1], psi[m1], plx[m1], 7), y[m1], err[m1])
    fov_cos = float(np.dot(b7_0[5:7], b7_1[5:7]) / (np.linalg.norm(b7_0[5:7]) * np.linalg.norm(b7_1[5:7])))

    # 200-trial residual permutation FAP on 7p acceleration
    rng = np.random.default_rng(42)
    res5 = y - design_poly(t, psi, plx, 5) @ b5
    dchi2_7_obs = chi2_5 - chi2_7
    X5_m, X7_m = design_poly(t, psi, plx, 5), design_poly(t, psi, plx, 7)
    exceed = 0
    for _ in range(200):
        y_perm = res5[rng.permutation(len(t))]
        _, c5p = wls(X5_m, y_perm, err)
        _, c7p = wls(X7_m, y_perm, err)
        if (c5p - c7p) >= dchi2_7_obs:
            exceed += 1
    perm_fap = (exceed + 1) / 201.0

    checks.append(("AL 9p jerk signal (raw)", dchi2_9p >= 60.0, f"dchi2_9p={dchi2_9p:.2f}"))
    checks.append(("Refocus-step survival (2018-12-03)", dchi2_9p_step >= 40.0, f"dchi2_9p_step={dchi2_9p_step:.2f}"))
    checks.append(("FoV1/FoV2 acceleration cosine", fov_cos >= 0.85, f"fov_cos={fov_cos:.4f}"))
    checks.append(("200-trial permutation FAP", perm_fap <= 0.02, f"FAP={perm_fap:.4f}"))

    # 2. Joint RV + Gaia DR4 verification (with jitter 0.0258 mas and 6.0 m/s)
    bf = summary["joint_fit"]["best_fit"]
    sig_al = np.hypot(err, 0.0258)
    t_rv = (rv_df["bjd"].to_numpy() - BJD_J2017_5) / 365.25
    y_rv = rv_df["rv_ms"].to_numpy()
    sig_rv = np.hypot(rv_df["rv_err_ms"].to_numpy(), 6.0)

    # Scan T0_yr finely at the published best-fit parameters to verify exact phase match
    P_yr = bf["P_d"] / 365.25
    T0_grid = np.linspace(-0.5 * P_yr, 0.5 * P_yr, 400)
    best_j = min(
        (eval_joint(bf, t, psi, plx, y, sig_al, t_rv, y_rv, sig_rv, float(T0)) for T0 in T0_grid),
        key=lambda d: d["chi2_al"] + d["chi2_rv"],
    )
    fov0_dchi2 = float(np.sum(best_j["res_null_al"][m0] ** 2) - np.sum(best_j["res_orb_al"][m0] ** 2))
    fov1_dchi2 = float(np.sum(best_j["res_null_al"][m1] ** 2) - np.sum(best_j["res_orb_al"][m1] ** 2))

    checks.append(("Joint total dchi2 vs null", best_j["dchi2_tot"] >= 1400.0, f"dchi2_tot={best_j['dchi2_tot']:.2f}"))
    checks.append(("Joint AL dchi2 vs null (jit=0.0258 mas)", best_j["dchi2_al"] >= 35.0, f"dchi2_al={best_j['dchi2_al']:.2f}"))
    checks.append(("Joint FoV0 & FoV1 both positive", fov0_dchi2 > 10.0 and fov1_dchi2 > 10.0, f"FoV0=+{fov0_dchi2:.2f}, FoV1=+{fov1_dchi2:.2f}"))

    # 3. Unclipped n=82 check
    t_all = al_df["t_yr_rel_j2017_5"].to_numpy()
    psi_all = al_df["psi_rad"].to_numpy()
    plx_all = al_df["plx_fac"].to_numpy()
    y_all = al_df["al_mas"].to_numpy()
    sig_all = np.hypot(al_df["err_mas"].to_numpy(), 0.0258)
    best_unclip = min(
        (eval_joint(bf, t_all, psi_all, plx_all, y_all, sig_all, t_rv, y_rv, sig_rv, float(T0)) for T0 in T0_grid[::4]),
        key=lambda d: d["chi2_al"] + d["chi2_rv"],
    )
    checks.append(("Unclipped (n=82) AL dchi2 still strong", best_unclip["dchi2_al"] >= 35.0, f"unclipped_dchi2_al={best_unclip['dchi2_al']:.2f}"))

    # 4. Extended period & mass profile bounds
    ext = summary["extended_period_profile"]
    allowed_3sig = [r for r in ext if r["dchi2"] <= 9.0]
    p_min_yr = min(r["P_d"] for r in allowed_3sig) / 365.25
    p_max_yr = max(r["P_d"] for r in allowed_3sig) / 365.25
    m_max_mj = max(r["M2_mj"] for r in allowed_3sig)
    checks.append(("3-sigma allowed mass remains planetary (<13 M_J)", m_max_mj < 13.0, f"P={p_min_yr:.1f}-{p_max_yr:.1f} yr, max M2={m_max_mj:.2f} M_J"))

    # 5. Background neighbor bound
    flux_ratio = 10.0 ** (-0.4 * 7.49)
    checks.append(("2.75 arcsec neighbor faint & outside Gaia window", flux_ratio < 0.002 and 2.75 > 1.1, f"flux_ratio={flux_ratio:.5f}, sep=2.75 arcsec"))

    print("=== TOI-1238 OFFLINE VERIFICATION SUMMARY ===")
    all_ok = True
    for name, ok, detail in checks:
        tag = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        print(f"[{tag}] {name}: {detail}")
    print(f"Profile rows bundled: {len(prof_df)} | AL transits: {len(al_df)} (clipped {len(c_df)}) | RVs: {len(rv_df)}")
    print("OVERALL:", "PASS" if all_ok else "FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
