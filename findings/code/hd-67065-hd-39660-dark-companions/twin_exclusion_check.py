#!/usr/bin/env python3
"""Twin-star exclusion arithmetic for HD 67065 and HD 39660.

For each F0 subgiant this script takes the published Gaia DR4 catalogue values
(G magnitude, parallax, extinction), derives the absolute G magnitude and
bolometric luminosity of the primary, then asks how much G-band light an
equal 0.9 + 0.9 Msun main-sequence pair would add if it were hidden in the
unresolved point spread function.

Inputs are the values tabulated in the two source reports:
  - deep follow-up (HGCA barycentre test, twin-star audit, orbit flags)
  - SPHEREx detector-seam analysis (infrared artefact)

Stdlib only. Writes nothing unless --json is given.

    python3 twin_exclusion_check.py
    python3 twin_exclusion_check.py --json results.json
"""
from __future__ import annotations

import argparse
import json
import math

M_G_SUN = 4.74          # bolometric absolute magnitude of the Sun
M_G_PAIR = 4.57         # two 0.9 Msun MS stars, BC_G ~ -0.20 each
L_PAIR = 1.40           # 2 x 0.70 Lsun
BETA_BOUND = 0.02       # < 2% G-band light from the hidden companion

STARS = [
    {
        "name": "HD 67065",
        "aliases": ["HIP 39785", "TYC 2973-103-1", "Gaia DR4 908925688127793792"],
        "gaia_source_id": 908925688127793792,
        "G": 7.054, "bp_rp": 0.450,
        "parallax_mas": 5.296, "parallax_err_mas": 0.025,
        "A_G": 0.078, "BC_G": -0.05,
        "period_d": 1433.32, "period_err_d": 0.83,
        "ecc": 0.565, "a0_mas": 9.094, "incl_deg": 58.9,
        "M1": 2.21, "M2": 1.82, "M2_lo": 1.72, "M2_hi": 1.92,
        "beta_measured": -0.056, "beta_upper84": -0.033,
        "twin_beta_G_reported": 0.0250,
        "twin_beta_bol_reported": 0.029,
    },
    {
        "name": "HD 39660",
        "aliases": ["HIP 28054", "TYC 2920-201-1", "Gaia DR4 192035070208792832"],
        "gaia_source_id": 192035070208792832,
        "G": 6.596, "bp_rp": 0.404,
        "parallax_mas": 6.092, "parallax_err_mas": 0.087,
        "A_G": -0.027, "BC_G": -0.05,
        "period_d": 351.58, "period_err_d": 0.19,
        "ecc": 0.387, "a0_mas": 4.221, "incl_deg": 91.3,
        "M1": 2.24, "M2": 1.77, "M2_lo": 1.73, "M2_hi": 1.82,
        "beta_measured": -0.077, "beta_upper84": -0.047,
        "twin_beta_G_reported": 0.0239,
        "twin_beta_bol_reported": 0.027,
    },
]


def distance_modulus(parallax_mas: float) -> float:
    """Distance modulus from a parallax in milliarcseconds."""
    d_pc = 1000.0 / parallax_mas
    return 5.0 * math.log10(d_pc) - 5.0


def absolute_g(g: float, dm: float, a_g: float) -> float:
    return g - dm - a_g


def absmag_to_solar_lum(m_bol: float) -> float:
    return 10.0 ** (-0.4 * (m_bol - M_G_SUN))


def flux_fraction(m_target: float, m_primary: float) -> float:
    """Fraction of the combined light supplied by the fainter source."""
    f = 10.0 ** (-0.4 * (m_target - m_primary))
    return f / (1.0 + f)


def analyse(star: dict) -> dict:
    dm = distance_modulus(star["parallax_mas"])
    d_pc = 1000.0 / star["parallax_mas"]
    m_g0 = absolute_g(star["G"], dm, star["A_G"])
    m_bol = m_g0 + star["BC_G"]
    lum1 = absmag_to_solar_lum(m_bol)

    beta_g = flux_fraction(M_G_PAIR, m_g0)
    beta_bol = L_PAIR / (lum1 + L_PAIR)

    # Hiding the pair under the 2% bound: two independent ways to state it.
    lum1_max = L_PAIR * (1.0 / BETA_BOUND - 1.0)          # bolometric
    m_g0_max = M_G_PAIR + 2.5 * math.log10(BETA_BOUND / (1.0 - BETA_BOUND))

    return {
        "name": star["name"],
        "gaia_source_id": star["gaia_source_id"],
        "distance_pc": round(d_pc, 1),
        "distance_modulus": round(dm, 3),
        "M_G0": round(m_g0, 2),
        "M_bol": round(m_bol, 2),
        "L1_Lsun": round(lum1, 1),
        "twin_beta_G": round(beta_g, 4),
        "twin_beta_bol": round(beta_bol, 4),
        "twin_beta_G_reported": star["twin_beta_G_reported"],
        "beta_upper84": star["beta_upper84"],
        "beta_bound": BETA_BOUND,
        "twin_above_bound": beta_g > BETA_BOUND,
        "L1_hiding_threshold_Lsun": round(lum1_max, 1),
        "M_G0_hiding_threshold": round(m_g0_max, 3),
        "shortfall_mag": round(m_g0 - m_g0_max, 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", help="write the derived table to this JSON path")
    args = ap.parse_args()

    rows = [analyse(s) for s in STARS]

    header = (
        f"{'star':10s} {'d(pc)':>7s} {'M_G0':>6s} {'L1(Lo)':>7s} "
        f"{'beta_G':>7s} {'bound':>6s} {'beta_bol':>8s} {'L1 hide':>8s}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['name']:10s} {r['distance_pc']:7.1f} {r['M_G0']:6.2f} {r['L1_Lsun']:7.1f} "
            f"{100*r['twin_beta_G']:6.2f}% {100*r['beta_bound']:5.0f}% "
            f"{100*r['twin_beta_bol']:7.1f}% {r['L1_hiding_threshold_Lsun']:7.1f}"
        )

    print()
    print(f"Twin pair assumed: 0.9 + 0.9 Msun main sequence, M_G = {M_G_PAIR}, "
          f"L = {L_PAIR} Lsun total.")
    print(f"Exclusion bound: companion supplies < {100*BETA_BOUND:.0f}% of the G-band light.")
    print()

    ok = True
    for r in rows:
        delta = abs(r["twin_beta_G"] - r["twin_beta_G_reported"])
        passed = delta <= 5e-4 and r["twin_above_bound"]
        ok = ok and passed
        print(
            f"{r['name']}: beta_G = {100*r['twin_beta_G']:.2f}% "
            f"(reported {100*r['twin_beta_G_reported']:.2f}%, delta {100*delta:.2f} pp) "
            f"-> {'ABOVE' if r['twin_above_bound'] else 'below'} the 2% bound; "
            f"hiding needs L1 > {r['L1_hiding_threshold_Lsun']:.0f} Lsun "
            f"against an observed {r['L1_Lsun']:.0f} Lsun "
            f"({r['shortfall_mag']:.2f} mag too faint)."
        )
        if not passed:
            print(f"  FAIL: {r['name']} does not reproduce the reported arithmetic")
    print()
    print("RESULT:", "PASS - equal 0.9+0.9 Msun twin pairs are excluded for both stars" if ok else "FAIL")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "assumed_twin": {"M_G_pair": M_G_PAIR, "L_pair_Lsun": L_PAIR,
                                     "component_mass_Msun": 0.9},
                    "beta_bound_G": BETA_BOUND,
                    "stars": rows,
                    "verdict": "twin pair excluded for both stars" if ok else "check failed",
                },
                fh,
                indent=2,
            )
            fh.write("\n")
        print(f"wrote {args.json}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
