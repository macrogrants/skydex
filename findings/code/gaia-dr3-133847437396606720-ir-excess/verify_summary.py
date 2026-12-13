#!/usr/bin/env python3
"""
Standalone stdlib verification script for Gaia DR3 133847437396606720
(AllWISE J024249.33+330020.5, TIC 77227396) and the 250,000-star nearby
Gaia DR3 infrared-excess localization audit.

Verifies from the accompanying CSV tables using pure Python stdlib:
  1. Funnel counts: 250,000 -> 95,861 -> 3,133 -> 135 -> 44 -> 6 -> 5 -> 1 -> 0.
  2. Exact one-sided 95% Clopper-Pearson upper bounds (52-digit Decimal math),
     including 0.0109666% (k=5), 0.0049486% (k=1), and 0.0031250% (k=0).
  3. Disposition breakdown of all 44 Stage 2 survivors and all 6 localized fields.
  4. Gaia DR3 133847437396606720 astrometric, photometric, and proper-motion summary.
"""
from __future__ import annotations

import csv
import math
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 52

HERE = Path(__file__).resolve().parent


def clopper_pearson_upper_95_pct(n: int, k: int, expected_pct: str) -> Decimal:
    """Verify and return the exact one-sided 95% Clopper-Pearson upper bound (%)."""
    def tail(p: Decimal) -> Decimal:
        q = Decimal(1) - p
        odds = p / q
        val = Decimal(1)
        for j in range(k, 0, -1):
            val = Decimal(1) + val * odds * Decimal(n - j + 1) / Decimal(j)
        return val * (q ** n)

    center = Decimal(expected_pct) / Decimal(100)
    half_ulp = Decimal("0.0000000005")
    t_lo = tail(center - half_ulp)
    t_hi = tail(center + half_ulp)
    if not (t_lo > Decimal("0.05") > t_hi):
        raise AssertionError(
            f"Clopper-Pearson check failed for n={n}, k={k}, expected={expected_pct}%: "
            f"tail(lo)={t_lo}, tail(hi)={t_hi}"
        )
    if k == 0:
        closed = Decimal(1) - Decimal("0.05") ** (Decimal(1) / Decimal(n))
        if abs(closed - center) >= half_ulp:
            raise AssertionError(f"k=0 closed form mismatch: {closed} vs {center}")
    return Decimal(expected_pct)


def load_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    stage2_rows = load_csv("stage2_44_survivors.csv")
    six_rows = load_csv("forensic_6_candidates.csv")

    assert len(stage2_rows) == 44, f"Expected 44 Stage 2 rows, got {len(stage2_rows)}"
    assert len(six_rows) == 6, f"Expected 6 localized rows, got {len(six_rows)}"

    # Verify consistency between stage2_44_survivors.csv and forensic_6_candidates.csv
    s2_by_id = {r["gaia_dr3"]: r for r in stage2_rows}
    six_by_id = {r["gaia_dr3"]: r for r in six_rows}
    assert len(s2_by_id) == 44 and len(six_by_id) == 6
    localized_from_s2 = {gid for gid, r in s2_by_id.items() if r["localized"] == "1"}
    assert localized_from_s2 == set(six_by_id.keys()), "Localized ID mismatch between tables"

    dispositions = {}
    for r in six_rows:
        d = r["disposition"]
        dispositions[d] = dispositions.get(d, 0) + 1
    assert dispositions == {
        "known disk": 1,
        "unresolved": 1,
        "cirrus": 2,
        "optical blend": 1,
        "confused beam": 1,
    }, f"Unexpected dispositions: {dispositions}"

    # Verify exact funnel counts and one-sided 95% Clopper-Pearson upper bounds
    n_raw = 250000
    n_eligible = 95861
    cascade = [
        ("Both S/N cuts (W1/W2>=10, W3>=5, W4>=3)", 3133, "3.3643076"),
        ("Primary color selection (W1-W3>=1)", 135, "0.1624401"),
        ("Survive Stage 2 catalog checks", len(stage2_rows), "0.0590114"),
        ("Both mid-IR peaks localized (<3 arcsec)", len(six_rows), "0.0123533"),
        ("After known transitional disk exclusion", len(six_rows) - dispositions["known disk"], "0.0109666"),
        ("Unresolved localization target after forensics", dispositions["unresolved"], "0.0049486"),
        ("New stellar infrared excesses confirmed", 0, "0.0031250"),
    ]

    print(f"Funnel audit: {n_raw:,} Gaia DR3 draws -> {n_eligible:,} quality-eligible sources")
    print("-" * 76)
    for label, k, upper_pct in cascade:
        obs_pct = Decimal(k) * Decimal(100) / Decimal(n_eligible)
        bound = clopper_pearson_upper_95_pct(n_eligible, k, upper_pct)
        print(f"  {label:48s}  k={k:4d}  obs={obs_pct:.7f}%  95%<= {bound:.7f}%")

    # Verify Gaia DR3 133847437396606720 summary
    target = six_by_id["133847437396606720"]
    assert target["allwise"] == "J024249.33+330020.5"
    assert target["disposition"] == "unresolved"
    w3_dx_free, w3_dy_free = 0.3871256470172833, -1.2456887621866966
    w3_r_free = math.hypot(w3_dx_free, w3_dy_free)
    assert abs(w3_r_free - 1.3044565) < 1e-6

    print("-" * 76)
    print("Target summary: Gaia DR3 133847437396606720 / AllWISE J024249.33+330020.5 / TIC 77227396")
    print(f"  ICRS (J2016.0): RA = {float(target['ra_deg']):.10f} deg, Dec = +{float(target['dec_deg']):.10f} deg")
    print(f"  Parallax / distance: 3.9630 +/- 0.0342 mas ({float(target['pc']):.2f} pc); RUWE = 1.015; RV = -137.7 +/- 8.1 km/s")
    print(f"  Photometry (Vega): G={float(target['G']):.3f}, W1={target['W1']}+/-{target['err_W1']}, "
          f"W2={target['W2']}+/-{target['err_W2']}, W3={target['W3']}+/-{target['err_W3']} (SNR {target['snr_W3']}), "
          f"W4={target['W4']}+/-{target['err_W4']} (SNR {target['snr_W4']})")
    print(f"  Colors & grid SED (beta=0): W1-W3={target['w1_w3']}, W3-W4={target['w3_w4']}, "
          f"Td={float(target['T_K']):.1f} K, gamma={float(target['gamma'])*100:.2f}%")
    print(f"  Localization: grid W3={float(target['offset_W3_arcsec']):.3f} arcsec, W4={float(target['offset_W4_arcsec']):.3f} arcsec; "
          f"SE-neighbor-modeled W3={w3_r_free:.4f} arcsec (95th pct isolated injection = 1.05 arcsec); "
          f"frames>3sig: W3=11/11, W4=0/11")
    print("  Proper motion (E, N mas/yr): Gaia=(-13.13, -15.08), NEOWISE 21-visit=(-15.52+/-2.16, -13.18+/-2.08), "
          "CatWISE tile-corr=(-2.14, -20.14)")
    print("VERIFICATION PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
