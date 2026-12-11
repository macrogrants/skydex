"""Rank Gaia DR4 NSS orbits by eclipse probability and predict eclipse windows.
Usage: sb_rank.py IN1.csv [IN2.csv ...] OUT.csv
Inputs come from data/sblane/pull.py (nss_two_body_orbit joined with gaia_source + DR3 astrophysical_parameters).
Conventions (verified on TIC 321043595, 2026-12-11): DR4 t_periastron is days relative to J2017.5 = BTJD 936.875;
primary eclipse (primary star behind companion) at true anomaly nu = 90 deg - omega, secondary at 270 deg - omega."""
import sys, numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq

G_BTJD0 = 936.875

def mass_from_bprp(bprp):
    # crude main-sequence mapping; only used when FLAME mass is missing
    return float(np.interp(bprp, [0.0, 0.5, 0.8, 1.0, 1.5, 2.0, 2.5, 3.0], [2.5, 1.4, 1.05, 0.9, 0.7, 0.55, 0.4, 0.25]))

def m2_from_fm(fm, m1, sini):
    if not np.isfinite(fm) or fm <= 0: return np.nan
    f = lambda m2: (m2 * sini) ** 3 / (m1 + m2) ** 2 - fm
    try: return brentq(f, 1e-4, 200)
    except ValueError: return np.nan

def m2_from_a0(a0_mas, plx, m1, P):
    # astrometric photocentre orbit, dark companion: a0[AU] = a * m2/(m1+m2)
    if not (np.isfinite(a0_mas) and np.isfinite(plx) and plx > 0): return np.nan
    a0 = a0_mas / plx
    f = lambda m2: ((m1 + m2) * (P / 365.25) ** 2) ** (1 / 3) * m2 / (m1 + m2) - a0
    try: return brentq(f, 1e-4, 200)
    except ValueError: return np.nan

def nu_to_M(nu, e):
    E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
    return E - e * np.sin(E)

def row_geom(r):
    P, e = r.period, (r.eccentricity if np.isfinite(r.eccentricity) else 0.0)
    w = np.radians(r.arg_periastron if np.isfinite(r.arg_periastron) else 90.0)
    m1 = r.mass_flame if np.isfinite(r.mass_flame) else mass_from_bprp(r.bp_rp if np.isfinite(r.bp_rp) else 0.8)
    R1 = r.radius_flame if np.isfinite(r.radius_flame) else (r.radius_gspphot if np.isfinite(r.radius_gspphot) else m1 ** 0.8)
    st = r.solution_type
    inc = r.inclination if np.isfinite(r.inclination) else np.nan
    sini = np.sin(np.radians(inc)) if np.isfinite(inc) else 1.0
    if st == "SB2" and np.isfinite(r.semi_amplitude_secondary):
        K1, K2 = r.semi_amplitude_primary, r.semi_amplitude_secondary
        msum = 1.0361e-7 * (1 - e * e) ** 1.5 * (K1 + K2) ** 3 * P  # M sin^3 i, sum
        m1, m2 = msum * K2 / (K1 + K2), msum * K1 / (K1 + K2)
        R1, lum2 = m1 ** 0.8, True
    elif np.isfinite(r.semi_amplitude_primary):
        fm = 1.0361e-7 * (1 - e * e) ** 1.5 * r.semi_amplitude_primary ** 3 * P
        m2, lum2 = m2_from_fm(fm, m1, sini), False
    else:
        m2, lum2 = m2_from_a0(r.semi_major_axis, r.parallax, m1, P), False
    if not np.isfinite(m2): m2 = 0.3
    R2 = min(m2, 1.5) ** 0.8 if m2 > 0.08 else 0.1
    a = 215.032 * ((m1 + m2) * (P / 365.25) ** 2) ** (1 / 3)
    out = dict(m1=m1, m2=m2, R1=R1, R2=R2, a_rsun=a)
    for tag, nu in (("p", np.pi / 2 - w), ("s", 3 * np.pi / 2 - w)):
        rsep = a * (1 - e * e) / (1 + e * np.cos(nu))
        x = min((R1 + R2) / rsep, 1.0)
        if np.isfinite(inc):
            d = np.degrees(np.arcsin(x)); s = max(r.inclination_error if np.isfinite(r.inclination_error) else 1.0, 0.5)
            prob = norm.cdf((90 + d - inc) / s) - norm.cdf((90 - d - inc) / s)
        else:
            prob = x
        # duration at b=0 (approx), days
        vt = 2 * np.pi * a / P * (1 + e * np.cos(nu)) / np.sqrt(1 - e * e)  # transverse speed, R_sun/day
        out[f"prob_{tag}"] = prob
        out[f"T_{tag}"] = 2 * (R1 + R2) / vt
        Mecl = nu_to_M(nu, e) % (2 * np.pi)
        out[f"t0_{tag}"] = G_BTJD0 + r.t_periastron + Mecl / (2 * np.pi) * P
    out["prob"] = max(out["prob_p"], out["prob_s"])
    out["depth_dark"] = min((R2 / R1) ** 2, 1.0)
    out["lum2"] = lum2
    return out

if __name__ == "__main__":
    t = pd.concat([pd.read_csv(f) for f in sys.argv[1:-1]], ignore_index=True)
    t = t.drop_duplicates("source_id")
    g = pd.DataFrame([row_geom(r) for r in t.itertuples()])
    t = pd.concat([t.reset_index(drop=True), g], axis=1).sort_values("prob", ascending=False)
    t.to_csv(sys.argv[-1], index=False)
    print(len(t), "orbits; expected eclipsing (sum prob):", round(t.prob.sum(), 1))
    print(t.groupby("solution_type").prob.agg(["count", "sum"]))
