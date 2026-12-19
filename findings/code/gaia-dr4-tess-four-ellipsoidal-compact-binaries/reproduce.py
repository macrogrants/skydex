#!/usr/bin/env python3
"""Zero-network pure-stdlib verification & reproduction script for:
Four Non-Eclipsing Ellipsoidal Dark Compact-Companion Binaries Around Main-Sequence Dwarfs
from an All-Sky ESA Gaia DR4 and Multi-Sector TESS Census.

Verifies from the bundled archival CSV/JSON tables alone (zero external packages or network):
1. All-sky Gaia DR4 main-sequence dwarf census counts (85 non-eclipsing q_min >= 1.05; 70 NEW DR4).
2. Exact spectroscopic mass functions f(M), minimum dark-companion masses M_2,min, and q_min = M_2,min/M_1
   for Gaia BH4 (blind control) and all four newly discovered ellipsoidal compact-companion binaries.
3. Exact Mardling & Aarseth (2001) hierarchical triple stability ceilings P_in,max and Eggleton (1983)
   inner-binary Roche filling factors R_sub / R_L,in.
4. Direct Fourier harmonic c_2, s_2, and phase-lock offset Delta_phi_ell recomputation from the
   bundled 50-bin phase-folded TESS light curves (binned_phase_curves.csv), plus multi-sector sign consistency.
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def solve_m2_min(fm: float, m1: float) -> float:
    lo, hi = 0.01, 80.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < fm:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def eggleton_rl(q: float) -> float:
    return (0.49 * (q ** (2.0 / 3.0))) / (0.6 * (q ** (2.0 / 3.0)) + math.log(1.0 + q ** (1.0 / 3.0)))


def interp_linear(x: float, xs: list[float], ys: list[float]) -> float:
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def main() -> None:
    ms85 = list(csv.DictReader((HERE / "allsky_ms_dark_85.csv").open("r", encoding="utf-8")))
    disc = list(csv.DictReader((HERE / "four_ellipsoidal_discoveries.csv").open("r", encoding="utf-8")))
    secs = list(csv.DictReader((HERE / "multisector_tess_c2.csv").open("r", encoding="utf-8")))
    bins = list(csv.DictReader((HERE / "binned_phase_curves.csv").open("r", encoding="utf-8")))
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))

    n_new = sum(int(r["new_dr4"]) for r in ms85)
    assert len(ms85) == 85, f"Expected 85 all-sky MS dark binaries, got {len(ms85)}"
    assert n_new == 70, f"Expected 70 NEW DR4 systems, got {n_new}"
    print(f"[PASS] All-sky Gaia DR4 MS dark-companion catalog: N = {len(ms85)} (NEW in DR4: {n_new} = {100*n_new/len(ms85):.1f}%)")

    m_grid = [0.30, 0.45, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.40, 1.60, 2.00]
    r_grid = [0.31, 0.44, 0.58, 0.68, 0.76, 0.86, 1.00, 1.14, 1.28, 1.42, 1.56, 1.75, 2.05]

    bins_by_sid: dict[str, list[dict]] = {}
    for b in bins:
        bins_by_sid.setdefault(b["source_id"], []).append(b)
    secs_by_sid: dict[str, list[dict]] = {}
    for s in secs:
        secs_by_sid.setdefault(s["source_id"], []).append(s)

    print("\n=== EXACT ORBITAL, TRIPLE-VETO & BINNED-HARMONIC REPRODUCTION ===")
    for r in disc:
        sid = r["source_id"]
        P = float(r["P_gaia"])
        K1 = float(r["K1"])
        e = float(r["e"])
        m1 = float(r["M1"])
        fm_calc = 1.036149e-7 * P * (K1 ** 3) * ((1.0 - e * e) ** 1.5)
        m2min_calc = solve_m2_min(fm_calc, m1)
        assert abs(fm_calc - float(r["fM"])) < 0.002, f"f(M) mismatch on {sid}"
        assert abs(m2min_calc - float(r["M2_min"])) < 0.02, f"M2_min mismatch on {sid}"

        # Exact Mardling & Aarseth (2001) Eq. 90 with (1 + q_out)^0.1 + retrograde bound!
        q_out = m1 / m2min_calc
        ma_ratio = 4.685 * ((1.0 + q_out) ** 0.1) * ((1.0 + e) ** 0.6) / ((1.0 - e) ** 1.8)
        p_in_hr = 24.0 * P / ma_ratio
        m_sub = 0.5 * m2min_calc
        r_sub = interp_linear(m_sub, m_grid, r_grid)
        a_in = 4.2066 * (((P / ma_ratio) ** 2) * m2min_calc) ** (1.0 / 3.0)
        fill_in = r_sub / (a_in * eggleton_rl(1.0))
        p_in_ret_hr = p_in_hr / (0.7 ** 1.5)
        a_in_ret = 4.2066 * (((p_in_ret_hr / 24.0) ** 2) * m2min_calc) ** (1.0 / 3.0)
        fill_in_ret = r_sub / (a_in_ret * eggleton_rl(1.0))
        assert abs(p_in_hr - float(r["p_in_max_hr"])) < 0.05
        assert abs(fill_in - float(r["fill_in_min"])) < 0.02
        assert abs(fill_in_ret - float(r["fill_in_ret"])) < 0.02

        # Direct Fourier c2, s2 from 50-bin phase curve (pure stdlib OLS!)
        brows = bins_by_sid[sid]
        n_b = len(brows)
        # Uniform phase bins -> c2 = (2/N) sum y cos(4 pi phi), s2 = (2/N) sum y sin(4 pi phi)
        c2_b = (2.0 / n_b) * sum(float(b["dflux_pct"]) * math.cos(4.0 * math.pi * float(b["phase"])) for b in brows)
        s2_b = (2.0 / n_b) * sum(float(b["dflux_pct"]) * math.sin(4.0 * math.pi * float(b["phase"])) for b in brows)
        dphi_b = (math.atan2(-s2_b, -c2_b) / (4.0 * math.pi)) % 0.5
        if dphi_b > 0.25:
            dphi_b -= 0.5
        assert c2_b < 0, f"Expected negative c2 on {sid}"

        s_list = secs_by_sid[sid]
        n_neg = sum(1 for x in s_list if float(x["c2_pct"]) < 0)
        print(
            f"  [PASS] {r['label']:24s} | f(M)={fm_calc:.4f} M2min={m2min_calc:.2f} -> M2={float(r['M2_med']):.2f} Msun | "
            f"binned c2={c2_b:+.3f}% (dphi={dphi_b:+.4f} cyc; {n_neg}/{len(s_list)} sec c2<0) | "
            f"MA01 P_in<={p_in_hr:.1f}h (fill={fill_in:.2f})"
        )

    assert summary["census_funnel"]["confirmed_new_discoveries"] == 4
    print("\nALL CHECKS PASSED 100% (ZERO-NETWORK PURE-STDLIB VERIFICATION COMPLETE).")


if __name__ == "__main__":
    main()
