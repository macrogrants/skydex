#!/usr/bin/env python3
"""Pure-stdlib Python 3.9+ verifier for canonical multiple-star parameters in results.json."""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DATA = json.loads((HERE / "results.json").read_text(encoding="utf-8"))


def mass_function_msun(a0_mas: float, plx_mas: float, p_days: float) -> float:
    return ((a0_mas / plx_mas) ** 3) / ((p_days / 365.25) ** 2)


def solve_dark_m2(f_m: float, m1: float) -> float:
    lo, hi = 1e-6, 20.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < f_m:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main() -> int:
    orb = DATA["primary_orbit"]
    plx = orb["parallax_corr_mas"]
    dist_calc = 1000.0 / plx
    if abs(dist_calc - DATA["distance_pc"]) > 0.3:
        raise AssertionError(f"distance drift: {dist_calc:.2f} vs {DATA['distance_pc']}")

    fm = mass_function_msun(orb["a0_mas"], plx, orb["period_days"])
    if abs(fm - orb["mass_function_msun"]) / orb["mass_function_msun"] > 0.01:
        raise AssertionError(f"mass function drift: {fm:.6g} vs {orb['mass_function_msun']}")

    m2_dark = solve_dark_m2(fm, orb["m1_msun"])
    if abs(m2_dark - orb["m2_dark_msun"]) / orb["m2_dark_msun"] > 0.01:
        raise AssertionError(f"m2_dark drift: {m2_dark:.4f} vs {orb['m2_dark_msun']}")

    pairs = DATA.get("binding_pairs") or []
    if not pairs:
        raise AssertionError("binding_pairs must be non-empty")

    G_AU_KMS2 = 887.128
    for pair in pairs:
        s_calc = pair["sep_arcsec"] * 1000.0 / plx
        if abs(s_calc - pair["proj_sep_au"]) / pair["proj_sep_au"] > 0.02:
            raise AssertionError(f"{pair['name']} proj_sep drift: {s_calc:.1f} vs {pair['proj_sep_au']}")
        v_esc = math.sqrt(2.0 * G_AU_KMS2 * pair["m_total_msun"] / pair["proj_sep_au"])
        if abs(v_esc - pair["v_esc_kms"]) / pair["v_esc_kms"] > 0.015:
            raise AssertionError(f"{pair['name']} v_esc drift: {v_esc:.3f} vs {pair['v_esc_kms']}")
        if pair["dv_tan_kms"] / v_esc >= 1.0:
            raise AssertionError(f"{pair['name']} unbound: dv/v_esc = {pair['dv_tan_kms']/v_esc:.3f}")

    bic_keys = [k for k in orb if "bic" in k]
    if not bic_keys:
        raise AssertionError("no Delta BIC entry in primary_orbit")
    for k in bic_keys:
        if orb[k] <= 0:
            raise AssertionError(f"{k} must be positive, got {orb[k]}")

    print(
        f"PASS {DATA['slug']}: d={dist_calc:.1f} pc, P={orb['period_days']:.2f} d, "
        f"a0={orb['a0_mas']:.3f} mas, f_M={fm:.5f} Msun, M2_dark={m2_dark:.3f} Msun, "
        f"{len(pairs)} bound link(s) and {len(bic_keys)} Delta BIC check(s) verified."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
