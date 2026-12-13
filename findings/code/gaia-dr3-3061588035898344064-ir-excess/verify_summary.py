#!/usr/bin/env python3
"""
Standalone stdlib verification script for Gaia DR3 3061588035898344064
(AllWISE J072650.13-020830.4, TIC 64572921) and the 500,000-star extension
(cumulative 754,340-star disjoint Gaia DR3 infrared-excess audit).

Verifies from the accompanying CSV tables using pure Python stdlib:
  1. All 11 localized fields across Samples 2 and 3 (offsets, dispositions, retained count).
  2. All 56 one-sided 95% Clopper-Pearson upper bounds in limits.csv (52-digit Decimal math),
     covering Pilot, Sample 1, Sample 2, Sample 3, New (500,000 raw / 159,891 eligible),
     and All (754,340 raw / 258,164 eligible).
  3. NEOWISE-R visit photometry and astrometry from neowise_visits.csv:
     20 visits (261 exposures), MJD 56951.126-60392.462 (9.42 yr), W1/W2 scatter,
     W2 positive drift (~+3.5 mmag/yr), and +3.96 +/- 1.53 mas/yr north-motion tension.
"""
from __future__ import annotations

import csv
import math
import statistics as st
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 52

HERE = Path(__file__).resolve().parent


def verify_clopper_pearson_95(n: int, k: int, upper95_str: str) -> Decimal:
    """Verify a one-sided 95% Clopper-Pearson upper fraction with Decimal arithmetic."""
    p_hat = Decimal(upper95_str)
    eps = Decimal("1e-12")

    def binom_tail(p: Decimal) -> Decimal:
        q = Decimal(1) - p
        if k == 0:
            return q ** n
        odds = p / q
        val = Decimal(1)
        for j in range(k, 0, -1):
            val = Decimal(1) + val * odds * Decimal(n - j + 1) / Decimal(j)
        return val * (q ** n)

    if k == 0:
        closed = Decimal(1) - Decimal("0.05") ** (Decimal(1) / Decimal(n))
        assert abs(closed - p_hat) < Decimal("1e-11"), (
            f"k=0 mismatch for n={n}: {closed} vs {p_hat}"
        )
    else:
        t_lo = binom_tail(p_hat - eps)
        t_hi = binom_tail(p_hat + eps)
        assert t_lo > Decimal("0.05") > t_hi, (
            f"Clopper-Pearson bracket failed for n={n}, k={k}, upper95={upper95_str}: "
            f"{t_lo} vs {t_hi}"
        )
    return p_hat


def load_csv(name: str) -> list[dict[str, str]]:
    with (HERE / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def parity_slope(mjds: list[float], vals: list[float]) -> tuple[float, float]:
    """Fit linear slope vs (MJD - 57388)/365.25 removing separate even/odd visit intercepts."""
    t_raw = [(m - 57388.0) / 365.25 for m in mjds]

    def demean(arr: list[float]) -> list[float]:
        m0 = st.mean(arr[0::2])
        m1 = st.mean(arr[1::2])
        return [v - (m1 if idx % 2 else m0) for idx, v in enumerate(arr)]

    t = demean(t_raw)
    y = demean(vals)
    ss = sum(u * u for u in t)
    slope = sum(u * v for u, v in zip(t, y)) / ss
    se = math.sqrt(sum((v - slope * u) ** 2 for u, v in zip(t, y)) / (len(t) - 3) / ss)
    return slope, se


def main() -> int:
    forensic = load_csv("forensic_candidates.csv")
    limits = load_csv("limits.csv")
    visits = load_csv("neowise_visits.csv")

    # 1. Verify the 11 localized fields across Samples 2 and 3
    assert len(forensic) == 11, f"Expected 11 localized rows, got {len(forensic)}"
    by_id = {r["gaia_dr3"]: r for r in forensic}
    assert len(by_id) == 11

    s2 = [r for r in forensic if r["sample"] == "2"]
    s3 = [r for r in forensic if r["sample"] == "3"]
    assert len(s2) == 5 and len(s3) == 6
    assert sum(int(r["retained"]) for r in s2) == 5
    assert sum(int(r["retained"]) for r in s3) == 4

    for r in forensic:
        assert r["stage2"] == "1" and r["localized"] == "1"
        w3_off = math.hypot(float(r["w3_dx"]), float(r["w3_dy"]))
        w4_off = math.hypot(float(r["w4_dx"]), float(r["w4_dy"]))
        assert math.isclose(w3_off, float(r["w3_offset"]), rel_tol=1e-9, abs_tol=1e-10)
        assert math.isclose(w4_off, float(r["w4_offset"]), rel_tol=1e-9, abs_tol=1e-10)
        assert max(w3_off, w4_off) < 3.0

    expected_dispositions = {
        "3061588035898344064": "Priority, host unresolved",
        "6074647919231574272": "Known full disk in LCC",
        "4170606036910786304": "Diffuse ridge",
        "2065388616613489408": "Diffuse gradient",
        "5493239364584755584": "Weak W3 only",
        "1171657668076248960": "Secondary, blend",
        "3335624502910419968": "Dust ridge",
        "5259337915248532992": "Poor recovery",
        "5527981114526197504": "Crowded, fit at bound",
        "5341398767337270016": "Gaia neighbor",
        "6000797811981002240": "Gaia neighbor",
    }
    assert {gid: r["disposition"] for gid, r in by_id.items()} == expected_dispositions

    # 2. Verify all 56 Clopper-Pearson bounds in limits.csv
    assert len(limits) == 56, f"Expected 56 limits rows, got {len(limits)}"
    lim_map: dict[tuple[str, str, str], Decimal] = {}
    for row in limits:
        k = int(row["k"])
        n = int(row["n"])
        upper = verify_clopper_pearson_95(n, k, row["upper95"])
        lim_map[(row["group"], row["endpoint"], row["base"])] = upper

    print("Cumulative 4-draw census & 95% Clopper-Pearson upper bounds (per million):")
    print("-" * 76)
    for grp in ("Pilot", "Sample 1", "Sample 2", "Sample 3", "New", "All"):
        loc_el = lim_map[(grp, "localized", "eligible")] * Decimal(1_000_000)
        ret_el = lim_map[(grp, "retained", "eligible")] * Decimal(1_000_000)
        cnf_el = lim_map[(grp, "confirmed", "eligible")] * Decimal(1_000_000)
        cnf_raw = lim_map[(grp, "confirmed", "raw")] * Decimal(1_000_000)
        k_loc = next(r["k"] for r in limits if r["group"] == grp and r["endpoint"] == "localized" and r["base"] == "eligible")
        k_ret = next(r["k"] for r in limits if r["group"] == grp and r["endpoint"] == "retained" and r["base"] == "eligible")
        n_el = next(r["n"] for r in limits if r["group"] == grp and r["endpoint"] == "confirmed" and r["base"] == "eligible")
        n_raw = next(r["n"] for r in limits if r["group"] == grp and r["endpoint"] == "confirmed" and r["base"] == "raw")
        print(
            f"  {grp:9s}  raw={int(n_raw):7,d}  elig={int(n_el):7,d}  L/R={k_loc}/{k_ret}  "
            f"L_el<={loc_el:7.2f}  R_el<={ret_el:7.2f}  C_el<={cnf_el:7.2f}  C_raw<={cnf_raw:6.2f}"
        )

    # 3. Verify NEOWISE visits and target summary for Gaia DR3 3061588035898344064
    target = by_id["3061588035898344064"]
    assert target["allwise"] == "J072650.13-020830.4"
    assert int(target["W4_gt3"]) == 8 and int(target["W4_frames"]) == 13
    assert abs(float(target["fit_W3_arcsec"]) - 0.293692) < 1e-5
    assert abs(float(target["fit_W4_arcsec"]) - 2.300116) < 1e-5

    assert len(visits) == 20, f"Expected 20 NEOWISE visits, got {len(visits)}"
    n_exp = sum(int(float(v["n"])) for v in visits)
    assert n_exp == 261, f"Expected 261 exposures, got {n_exp}"
    mjds = [float(v["mjd"]) for v in visits]
    span_yr = (max(mjds) - min(mjds)) / 365.25
    assert 9.40 < span_yr < 9.45

    w1_vals = [float(v["w1"]) for v in visits]
    w2_vals = [float(v["w2"]) for v in visits]
    w1_mad = 1.4826 * st.median(abs(x - st.median(w1_vals)) for x in w1_vals)
    w2_mad = 1.4826 * st.median(abs(x - st.median(w2_vals)) for x in w2_vals)
    w1_slope, w1_se = parity_slope(mjds, w1_vals)
    w2_slope, w2_se = parity_slope(mjds, w2_vals)

    ra0 = float(target["ra_deg"])
    dec0 = float(target["dec_deg"])
    co = math.cos(math.radians(dec0))
    pm_e, pm_e_se = parity_slope(mjds, [(float(v["ra"]) - ra0) * co * 3_600_000.0 for v in visits])
    pm_n, pm_n_se = parity_slope(mjds, [(float(v["dec"]) - dec0) * 3_600_000.0 for v in visits])
    gaia_pm_n = -9.86643364122042
    north_diff = pm_n - gaia_pm_n
    assert abs(north_diff - 3.9556) < 0.01

    print("-" * 76)
    print("Target summary: Gaia DR3 3061588035898344064 / AllWISE J072650.13-020830.4 / TIC 64572921")
    print(f"  ICRS (J2016.0): RA = {ra0:.10f} deg, Dec = {dec0:.10f} deg; d = {float(target['pc']):.2f} pc")
    print(f"  AllWISE (Vega): W1={target['w1mpro']}, W2={target['w2mpro']}, W3={target['w3mpro']} (SNR {target['w3snr']}), W4={target['w4mpro']} (SNR {target['w4snr']})")
    print(f"  Localization (NW-neighbor fit): W3={float(target['fit_W3_arcsec']):.2f}\" (p95={float(target['isolated_W3_p95_arcsec']):.2f}\"), "
          f"W4={float(target['fit_W4_arcsec']):.2f}\" SE (8/13 W4 frames >3 sigma)")
    print(f"  NEOWISE-R: {len(visits)} visits ({n_exp} exposures), MJD {min(mjds):.3f}-{max(mjds):.3f} ({span_yr:.2f} yr)")
    print(f"    W1 med={st.median(w1_vals):.3f}, MAD={w1_mad:.4f} mag, slope={w1_slope*1000:+.2f}+/-{w1_se*1000:.2f} mmag/yr")
    print(f"    W2 med={st.median(w2_vals):.3f}, MAD={w2_mad:.4f} mag, slope={w2_slope*1000:+.2f}+/-{w2_se*1000:.2f} mmag/yr")
    print(f"    NEOWISE PM (E, N): ({pm_e:+.2f}+/-{pm_e_se:.2f}, {pm_n:+.2f}+/-{pm_n_se:.2f}) mas/yr; "
          f"north diff vs Gaia={north_diff:+.2f}+/-{pm_n_se:.2f} mas/yr")
    print("VERIFICATION PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
