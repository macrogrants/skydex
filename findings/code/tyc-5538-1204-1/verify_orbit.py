"""Standalone physics verification for TYC 5538-1204-1 (Gaia DR4 3529644118588281344).

Recomputes the astrometric mass function, minimum dark companion mass,
predicted radial-velocity semi-amplitude, and observed Gaia DR4 RV consistency
from public Gaia DR4 astrometry and epoch RVs.
"""
import json
import math
from pathlib import Path


def solve_companion_mass(f_ast_msun: float, m1_msun: float) -> float:
    """Solve M2^3 / (M1 + M2)^2 = f_ast for dark companion mass M2 (M_sun)."""
    lo, hi = 0.0, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        val = (mid ** 3) / ((m1_msun + mid) ** 2)
        if val < f_ast_msun:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main() -> None:
    data = json.loads((Path(__file__).resolve().parent / "results.json").read_text())
    gs = data["gaia_dr4_static"]
    orb = data["gaia_dr4_nss_two_body_orbit"]
    fit = data["astrometry_fit"]
    rv = data["rv_epochs"]

    plx = gs["parallax_mas"]
    p_days = orb["period_days"]
    e = orb["eccentricity"]
    inc_rad = math.radians(orb["inclination_deg"])
    a0 = orb["semi_major_axis_mas"]

    # Astrometric mass function f_ast = (a0 / plx)^3 / (P_yr)^2
    f_ast = ((a0 / plx) ** 3) / ((p_days / 365.25) ** 2)
    m1 = 1.21  # Mamajek dwarf sequence at M_G = 3.68, BP-RP = 0.68
    m2_min = solve_companion_mass(f_ast, m1)

    # Predicted RV semi-amplitude K1 assuming negligible companion light
    a1_au = a0 / plx
    au_km = 149_597_870.7
    k1_pred = (2.0 * math.pi * a1_au * au_km * math.sin(inc_rad)) / (p_days * 86400.0 * math.sqrt(1.0 - e * e))

    rv_vals = rv["radial_velocity_kms"]
    rv_ptp = max(rv_vals) - min(rv_vals)
    rms_single = fit["rms_single_star_mas"]
    rms_orbit = fit["rms_orbit_mas"]
    rms_ratio = rms_single / rms_orbit

    print(f"Object: {data['name']} (Gaia DR4 {data['source_id']})")
    print(f"  Parallax: {plx:.4f} +/- {gs['parallax_error_mas']:.4f} mas (d = {1000.0/plx:.1f} pc)")
    print(f"  Orbit: P = {p_days:.1f} d, e = {e:.3f}, i = {orb['inclination_deg']:.2f} deg, a0 = {a0:.3f} mas")
    print(f"  Along-scan RMS collapse (5-param single-star -> orbit): {rms_single:.4f} -> {rms_orbit:.4f} mas ({rms_ratio:.1f}x; orbital signal RMS = {fit['orbital_signal_rms_mas']:.4f} mas)")
    print(f"  Astrometric mass function f_ast = {f_ast:.4f} M_sun")
    print(f"  Min dark companion mass (M1={m1:.2f} M_sun): M2_min = {m2_min:.2f} M_sun")
    print(f"  Predicted astrometric K1 = {k1_pred:.2f} km/s (2*K1 = {2*k1_pred:.2f} km/s)")
    print(f"  Observed Gaia DR4 RV ({rv['n_valid']} valid epochs): peak-to-peak = {rv_ptp:.2f} km/s")


if __name__ == "__main__":
    main()
