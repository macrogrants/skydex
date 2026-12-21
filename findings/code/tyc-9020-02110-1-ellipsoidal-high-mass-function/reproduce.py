#!/usr/bin/env python3
"""Standalone offline verifier for TYC 9020-02110-1 (Gaia DR4 5874632597976076928)."""
import csv
import math
import pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
P_ORB = 51.716442916927  # ESA gaiadr4.nss_two_body_orbit_supp AstroSpectroSB1
JYR_NS = 365.25 * 86400.0 * 1e9
T_REF_NS = 7.5 * JYR_NS


def parse_tuple(s):
    s = str(s).strip()
    if s.startswith("(") and s.endswith(")"):
        s = s[1:-1]
    out = []
    for p in s.split(","):
        p = p.strip().lower()
        if p == "true":
            out.append(1.0)
        elif p == "false":
            out.append(0.0)
        elif p in ("", "nan", "null", "none"):
            out.append(np.nan)
        else:
            out.append(float(p))
    return np.array(out, dtype=float)


def load_astrom_transits(path):
    rows = list(csv.DictReader(path.open()))
    excess = float(rows[0]["agis_source_excess_noise"]) if rows[0].get("agis_source_excess_noise") else 0.0
    if not np.isfinite(excess):
        excess = 0.0
    out = []
    for r in rows:
        t_ns = parse_tuple(r["obs_time_tcb"])
        psi_deg = parse_tuple(r["scan_pos_angle"])
        y = parse_tuple(r["centroid_pos_al"])
        ye = parse_tuple(r["centroid_pos_error_al"])
        ok = parse_tuple(r["used_by_agis_al"])
        n = min(len(t_ns), len(psi_deg), len(y), len(ye))
        m = np.isfinite(t_ns[:n]) & np.isfinite(psi_deg[:n]) & np.isfinite(y[:n]) & np.isfinite(ye[:n]) & (ye[:n] > 0)
        if len(ok) >= n:
            m &= ok[:n] > 0.5
        if m.sum() == 0:
            continue
        yy, ee = y[:n][m], ye[:n][m]
        tt = (t_ns[:n][m] - T_REF_NS) / JYR_NS
        pp = np.radians(psi_deg[:n][m])
        if len(yy) >= 4:
            med = np.median(yy)
            mad = np.median(np.abs(yy - med)) * 1.4826
            if mad > 0:
                keep = np.abs(yy - med) <= 5.0 * max(mad, np.median(ee))
                if keep.sum() >= 2:
                    yy, ee, tt, pp = yy[keep], ee[keep], tt[keep], pp[keep]
        w = 1.0 / (ee**2 + excess**2)
        out.append((
            float(np.sum(w * tt) / np.sum(w)),
            float(math.atan2(np.sum(w * np.sin(pp)), np.sum(w * np.cos(pp)))),
            float(r["parallax_factor_al"]),
            float(np.sum(w * yy) / np.sum(w)),
            math.sqrt(1.0 / np.sum(w)),
            (int(r["transit_id"]) >> 15) & 1,
        ))
    out.sort(key=lambda z: z[0])
    return np.array(out, dtype=float)


def main():
    # 1. Gaia DR4 RVS circular fit & linear drift test
    rv_rows = list(csv.DictReader((HERE / "gaia_rvs_5874632597976076928.csv").open()))
    rv_t = np.array([float(r["obs_time_rv"]) for r in rv_rows if r.get("obs_time_rv") and r.get("radial_velocity")])
    rv_v = np.array([float(r["radial_velocity"]) for r in rv_rows if r.get("obs_time_rv") and r.get("radial_velocity")])
    rv_e = np.array([float(r["radial_velocity_error"]) for r in rv_rows if r.get("obs_time_rv") and r.get("radial_velocity")])
    w = 1.0 / rv_e**2
    ph = 2.0 * np.pi * rv_t / P_ORB
    Arv = np.column_stack([np.ones_like(ph), np.cos(ph), np.sin(ph)])
    brv = np.linalg.lstsq(Arv * np.sqrt(w)[:, None], rv_v * np.sqrt(w), rcond=None)[0]
    res_rv = rv_v - Arv @ brv
    K1 = math.hypot(brv[1], brv[2])
    phi_rv_max = math.atan2(brv[2], brv[1])
    fm = 1.036149e-7 * P_ORB * K1**3
    Arv_tr = np.column_stack([Arv, (rv_t - np.mean(rv_t)) / 365.25])
    brv_tr = np.linalg.lstsq(Arv_tr * np.sqrt(w)[:, None], rv_v * np.sqrt(w), rcond=None)[0]
    cov_tr = np.linalg.inv(Arv_tr.T @ (Arv_tr * w[:, None]))
    print(f"RVS (n={len(rv_t)}): gamma={brv[0]:.2f} km/s, K1={K1:.2f} km/s, f(M)={fm:.3f} Msun, rms={res_rv.std():.2f} km/s, chi2={np.sum(w*res_rv**2):.2f}/{len(rv_t)-3}")
    print(f"RVS linear drift: {brv_tr[3]:+.3f} +/- {math.sqrt(cov_tr[3,3]):.3f} km/s/yr")

    # 2. Gaia DR4 BP/G/RP ellipsoidal phase lock & 1,000-trial phase-shuffle FAP
    ep = list(csv.DictReader((HERE / "gaia_ep_5874632597976076928.csv").open()))
    amps = {}
    for band, tc, mc in [("G", "g_obs_time", "g_mag"), ("BP", "bp_obs_time", "bp_mag"), ("RP", "rp_obs_time", "rp_mag")]:
        gt = np.array([float(r[tc]) for r in ep if r.get(tc) and r.get(mc)])
        gm = np.array([float(r[mc]) for r in ep if r.get(tc) and r.get(mc)])
        phi_orb = ((2.0 * np.pi * gt / P_ORB - phi_rv_max) / (2.0 * np.pi)) % 1.0
        Ap = np.column_stack([np.ones_like(phi_orb), np.cos(2*np.pi*phi_orb), np.sin(2*np.pi*phi_orb), np.cos(4*np.pi*phi_orb), np.sin(4*np.pi*phi_orb)])
        bp = np.linalg.lstsq(Ap, gm, rcond=None)[0]
        res = gm - Ap @ bp
        cov = (np.sum(res**2) / (len(gm) - 5)) * np.linalg.inv(Ap.T @ Ap)
        a2 = math.hypot(bp[3], bp[4])
        ea2 = math.sqrt((bp[3]**2 * cov[3, 3] + bp[4]**2 * cov[4, 4] + 2 * bp[3] * bp[4] * cov[3, 4]) / a2**2)
        phi_faint = (math.atan2(bp[4], bp[3]) / (4.0 * np.pi)) % 0.5
        off_cyc = min(abs(phi_faint - 0.25), abs(phi_faint - 0.75))
        amps[band] = (a2 * 1000.0, ea2 * 1000.0)
        extra = ""
        if band == "G":
            rng = np.random.default_rng(42)
            A2 = np.column_stack([np.ones_like(phi_orb), np.cos(4*np.pi*phi_orb), np.sin(4*np.pi*phi_orb)])
            pinv2 = np.linalg.pinv(A2)
            null_a2 = []
            for _ in range(1000):
                bs = pinv2 @ rng.permutation(gm)
                null_a2.append(math.hypot(bs[1], bs[2]))
            fap = (1 + sum(x >= a2 for x in null_a2)) / 1001.0
            extra = f" | 1000-shuffle FAP={fap:.4f} (max_null={max(null_a2)*1000:.2f} mmag)"
        print(f"  {band:2s} (n={len(gt):3d}): A2={a2*1000:.2f}+/-{ea2*1000:.2f} mmag, faint_phi={phi_faint:.4f} (exp 0.2500), offset={off_cyc:.4f} cyc ({off_cyc*360:.1f} deg){extra}")
    rat = amps["BP"][0] / amps["RP"][0]
    erat = rat * math.hypot(amps["BP"][1] / amps["BP"][0], amps["RP"][1] / amps["RP"][0])
    print(f"Chromatic amplitude ratio A(BP)/A(RP) = {rat:.3f} +/- {erat:.3f}")

    # 3. Raw Gaia DR4 EPOCH_ASTROMETRY 1D-AL refit (5p, 9p_jerk, 5p+orb51.7, 7p+orb51.7, 9p+orb51.7 + FoV split)
    arr = load_astrom_transits(HERE / "gaia_astrom_5874632597976076928.csv")
    t, psi, pf, y, ye, fov = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4], arr[:, 5]
    s, c = np.sin(psi), np.cos(psi)
    X5 = np.column_stack([s, c, pf, t * s, t * c])
    A2 = np.column_stack([0.5 * t**2 * s, 0.5 * t**2 * c])
    J2 = np.column_stack([(1.0 / 6.0) * t**3 * s, (1.0 / 6.0) * t**3 * c])
    ph_a = 2.0 * np.pi * (t * 365.25) / P_ORB
    O4 = np.column_stack([s * np.cos(ph_a), s * np.sin(ph_a), c * np.cos(ph_a), c * np.sin(ph_a)])
    wa = 1.0 / ye**2
    for lbl, X in [("5p", X5), ("9p_jerk", np.hstack([X5, A2, J2])), ("5p+orb51.7", np.hstack([X5, O4])),
                   ("7p_acc+orb51.7", np.hstack([X5, A2, O4])), ("9p_jerk+orb51.7", np.hstack([X5, A2, J2, O4]))]:
        b = np.linalg.lstsq(X * np.sqrt(wa)[:, None], y * np.sqrt(wa), rcond=None)[0]
        chi2 = float(np.sum(wa * (y - X @ b) ** 2))
        dof = len(y) - X.shape[1]
        extra = ""
        if "orb" in lbl:
            B, G, A, F = b[-4], b[-3], b[-2], b[-1]
            u = 0.5 * (A**2 + B**2 + F**2 + G**2)
            v = A * G - B * F
            a0 = math.sqrt(u + math.sqrt(max(0.0, u**2 - v**2)))
            inc = math.degrees(math.acos(max(-1.0, min(1.0, v / a0**2))))
            extra = f" | a0={a0:.4f} mas, i={inc:.1f} deg"
        print(f"  AL {lbl:16s}: k={X.shape[1]:2d}, chi2={chi2:6.1f}, rchi2={chi2/dof:.2f}, plx={b[2]:.4f}{extra}")
    for fv in (0, 1):
        m = fov == fv
        Xf = np.hstack([X5[m], O4[m]])
        bf = np.linalg.lstsq(Xf * np.sqrt(wa[m])[:, None], y[m] * np.sqrt(wa[m]), rcond=None)[0]
        B, G, A, F = bf[-4], bf[-3], bf[-2], bf[-1]
        u = 0.5 * (A**2 + B**2 + F**2 + G**2)
        v = A * G - B * F
        a0 = math.sqrt(u + math.sqrt(max(0.0, u**2 - v**2)))
        inc = math.degrees(math.acos(max(-1.0, min(1.0, v / a0**2))))
        print(f"  AL FoV{fv} (n={m.sum():2d}): a0={a0:.4f} mas, i={inc:.1f} deg")


if __name__ == "__main__":
    main()
