#!/usr/bin/env python3
"""Standalone offline verifier for five Gaia DR4 accelerating warm/temperate/single-transit TOI hosts."""
import math
import pathlib
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
T_STEP_YR = 2018.920
MJ_PER_MSUN = 1047.5655


def design_matrix(df, accel=False, jerk=False, step=False, harm3=False, fov_off=False, colour=False):
    t = df["t_yr"].values
    s = np.sin(df["psi_rad"].values)
    c = np.cos(df["psi_rad"].values)
    cols = [s, c, df["pf_al"].values, t * s, t * c]
    if accel:
        cols += [0.5 * t**2 * s, 0.5 * t**2 * c]
    if jerk:
        cols += [(1.0 / 6.0) * t**3 * s, (1.0 / 6.0) * t**3 * c]
    if colour:
        cols += [df["col_al"].values]
    if step:
        cols += [(df["epoch_yr"].values >= T_STEP_YR).astype(float)]
    if harm3:
        psi = df["psi_rad"].values
        cols += [np.sin(2 * psi), np.cos(2 * psi), np.sin(3 * psi), np.cos(3 * psi)]
    if fov_off:
        cols += [df["fov"].values.astype(float) - 0.5]
    return np.column_stack(cols)


def wls(X, y, ye):
    w = 1.0 / ye**2
    b = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
    chi2 = float(np.sum(w * (y - X @ b) ** 2))
    return b, chi2, len(y) - X.shape[1]


def vec_cos(u, v):
    nu, nv = math.hypot(u[0], u[1]), math.hypot(v[0], v[1])
    return float((u[0] * v[0] + u[1] * v[1]) / (nu * nv)) if nu > 0 and nv > 0 else float("nan")


def vet_df(df):
    y, ye = df["y_mas"].values, df["y_err_mas"].values
    b5, c5, _ = wls(design_matrix(df), y, ye)
    b7, c7, d7 = wls(design_matrix(df, accel=True), y, ye)
    _, c9, _ = wls(design_matrix(df, accel=True, jerk=True), y, ye)
    _, c5s, _ = wls(design_matrix(df, step=True), y, ye)
    _, c7s, _ = wls(design_matrix(df, accel=True, step=True), y, ye)
    _, c5h, _ = wls(design_matrix(df, harm3=True, fov_off=True), y, ye)
    _, c7h, _ = wls(design_matrix(df, accel=True, harm3=True, fov_off=True), y, ye)
    _, c5a, _ = wls(design_matrix(df, colour=True, step=True, harm3=True, fov_off=True), y, ye)
    _, c7a, _ = wls(design_matrix(df, accel=True, colour=True, step=True, harm3=True, fov_off=True), y, ye)
    fvecs = {}
    for fv in (0, 1):
        sub = df[df["fov"] == fv]
        bf, _, _ = wls(design_matrix(sub, accel=True), sub["y_mas"].values, sub["y_err_mas"].values)
        fvecs[fv] = (bf[5], bf[6])
    return {
        "n": len(df), "plx": b7[2], "ara": b7[5], "adec": b7[6], "atot": math.hypot(b7[5], b7[6]),
        "c5": c5, "c7": c7, "c9": c9, "rchi2_7": c7 / d7,
        "d7v5": c5 - c7, "d9v7": c7 - c9, "dStep": c5s - c7s, "dH3": c5h - c7h, "dAll": c5a - c7a,
        "cosFoV": vec_cos(fvecs[0], fvecs[1]),
    }


def main():
    df = pd.read_csv(HERE / "gaia_dr4_transits.csv")
    cat = pd.read_csv(HERE / "finalists_catalog.csv")

    print("=== 1. NEWTONIAN CALIBRATION: Gl 725 A/B ===")
    rA = vet_df(df[df["label"] == "Gl_725_A"])
    rB = vet_df(df[df["label"] == "Gl_725_B"])
    print(f"Gl 725 A/B: cos(aA, aB)={vec_cos((rA['ara'], rA['adec']), (rB['ara'], rB['adec'])):+.4f}, "
          f"|aB|/|aA|={rB['atot']/rA['atot']:.3f}, cosFoV=({rA['cosFoV']:+.3f}, {rB['cosFoV']:+.3f})")

    print("\n=== 2. FIVE WARM/TEMPERATE/SINGLE-TRANSIT TOI SURVIVORS ===")
    for _, row in cat.iterrows():
        lbl = row["toi"]
        r = vet_df(df[df["label"] == lbl])
        m5 = (r["atot"] / r["plx"]) * (5.0**2) / (4.0 * math.pi**2) * MJ_PER_MSUN
        print(f"  {lbl:12s}: N={r['n']:3d}, a={r['atot']:.4f} mas/yr2, d7v5={r['d7v5']:5.1f}, dStep={r['dStep']:5.1f}, "
              f"dH3={r['dH3']:5.1f}, dAll={r['dAll']:5.1f}, cosFoV={r['cosFoV']:+.3f}, M_min(5AU)={m5:.2f} M_J")

    print("\n=== 3. TOI-4553.01 CLOSED 10-PARAM CIRCULAR ORBIT VS 7P & 9P_JERK ===")
    sub = df[df["label"] == "TOI-4553.01"]
    r4553 = vet_df(sub)
    t, s, c = sub["t_yr"].values, np.sin(sub["psi_rad"].values), np.cos(sub["psi_rad"].values)
    X5 = design_matrix(sub)
    best = (1e30, 0.0, None)
    for P_d in np.geomspace(200.0, 3500.0, 220):
        w = 2.0 * math.pi * t / (P_d / 365.25)
        Xc = np.hstack([X5, np.column_stack([np.cos(w)*c, np.cos(w)*s, np.sin(w)*c, np.sin(w)*s])])
        bc, cc, _ = wls(Xc, sub["y_mas"].values, sub["y_err_mas"].values)
        if cc < best[0]:
            best = (cc, float(P_d), bc)
    cc, pc, bc = best
    n = len(sub)
    A, B, F, G = bc[5], bc[6], bc[7], bc[8]
    u = 0.5 * (A**2 + B**2 + F**2 + G**2)
    v = A * G - B * F
    a0 = math.sqrt(u + math.sqrt(max(0.0, u**2 - v**2)))
    inc = math.degrees(math.acos(max(-1.0, min(1.0, v / a0**2))))
    rchi_c = cc / (n - 10)
    dbic_v7 = (r4553["c7"] - cc) / max(1.0, rchi_c) - 3.0 * math.log(n)
    dbic_v9 = (r4553["c9"] - cc) / max(1.0, rchi_c) - 1.0 * math.log(n)
    print(f"  TOI-4553.01 circ (10p): P={pc:.0f} d, a0={a0:.4f} mas, i={inc:.1f} deg, chi2={cc:.1f} (rchi2={rchi_c:.2f})")
    print(f"    vs 7p: dchi2={r4553['c7']-cc:+.1f}, dBIC_inf(3p)={dbic_v7:+.1f} | vs 9p_jerk: dchi2={r4553['c9']-cc:+.1f}, dBIC_inf(1p)={dbic_v9:+.1f}")

    print("\n=== 4. NEGATIVE CONTROLS (5 SAME-SKY FIELD STARS + KILLED CROWDED TOI-7591.01) ===")
    for lbl in sorted(df[df["role"].isin(["null_ctrl", "vetoed"])]["label"].unique()):
        r = vet_df(df[df["label"] == lbl])
        passed = (r["cosFoV"] >= 0.85) and (min(r["dStep"], r["dH3"]) >= 15.0)
        print(f"  {lbl:18s}: d7v5={r['d7v5']:5.1f}, dAll={r['dAll']:5.1f}, cosFoV={r['cosFoV']:+.3f} -> pass={passed}")


if __name__ == "__main__":
    main()
