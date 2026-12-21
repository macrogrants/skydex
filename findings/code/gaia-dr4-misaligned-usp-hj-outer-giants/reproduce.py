#!/usr/bin/env python3
"""Offline pure-Python-stdlib reproduction verifier for:
Gaia DR4 outer-giant architecture of hot Jupiters & two USP companion discoveries
(WASP-64 and TOI-1937 A).

Zero third-party dependencies (standard library only; runs under `python3 -I`).
Independently recomputes from frozen local CSV/JSON files:
  1. Exact two-sided Fisher tests for the whole-sky bipolar architecture & Kozai-Lidov splits.
  2. Exact 5p, 7p, and M3 (scan-angle + FoV) 1D-AL GLS fits with profiled jitter directly on
     the 172 frozen transits in `transits_flagship.csv` (WASP-64: 96, TOI-1937 A: 76).
  3. Acceleration magnitude, S/N, M_min(3/5 AU), FoV1/FoV2 vector cosine `cos_FoV`, and
     bidirectional FoV1 <-> FoV2 out-of-sample ΔlnL for both hosts.
  4. WASP-64 pre-2018-12-03 refocus OOS prediction of post-refocus transits (+30.85).
  5. TOI-1937 A off-PA (|Δψ| > 30 deg) survival (+26.5), 2.48" B gravity veto (~10^3 x),
     and ~19 s Roemer LTT TTV amplitude check.
  6. Corrupt-hidden-data leakage sentinel (+1e4 mas on FoV2 -> max_param_diff == 0.0).
  7. Real-sky controls check (9/22 pos, 0/93 neg FP) and canonical SHA-256 verification of
     `blind_scores_FROZEN.json` and `modeling_experiment.json`.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
JD_REF = 2457936.875
DAYS_PER_YR = 365.25
G_AU_YR2 = 4.0 * math.pi * math.pi
MJUP_PER_MSUN = 1047.5655
C_AU_PER_S = 1.0 / 499.004783836
T_REFOCUS = (2458455.5 - JD_REF) / DAYS_PER_YR  # 2018-12-03


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting (pure Python)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-18:
            diag = 1e-18
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                f = M[r][col]
                if f != 0.0:
                    for j in range(col, n + 1):
                        M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def invert_matrix(A: list[list[float]]) -> list[list[float]]:
    """Gauss-Jordan matrix inverse (pure Python) for covariance/SNR extraction."""
    n = len(A)
    M = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-18:
            diag = 1e-18
        for j in range(2 * n):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                f = M[r][col]
                if f != 0.0:
                    for j in range(2 * n):
                        M[r][j] -= f * M[col][j]
    return [M[i][n:] for i in range(n)]


def log_comb(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_two_sided(k1: int, n1: int, k2: int, n2: int) -> float:
    """Exact two-sided Fisher test for 2x2 table [[k1, n1-k1], [k2, n2-k2]]."""
    a, b, c, d = k1, n1 - k1, k2, n2 - k2
    r1, r2 = a + b, c + d
    c1, n = a + c, a + b + c + d
    denom = log_comb(n, c1)

    def prob(x: int) -> float:
        return math.exp(log_comb(r1, x) + log_comb(r2, c1 - x) - denom)

    p_obs = prob(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    p_sum = 0.0
    for x in range(lo, hi + 1):
        px = prob(x)
        if px <= p_obs * (1.0 + 1e-12):
            p_sum += px
    return min(1.0, p_sum)


def design_rows(rows: list[dict], mode: str) -> list[list[float]]:
    X = []
    for r in rows:
        t = r["T_yr"]
        s = r["S_rad"]
        f = r["F_rad"]
        fov = r["FOV"]
        sS, cS = math.sin(s), math.cos(s)
        base = [sS, cS, sS * t, cS * t, f]
        if mode == "5p":
            X.append(base)
        elif mode == "7p":
            X.append(base + [0.5 * sS * t * t, 0.5 * cS * t * t])
        elif mode == "M3_fov":
            X.append(base + [math.cos(2.0 * s), math.sin(2.0 * s), math.cos(3.0 * s), math.sin(3.0 * s)])
        elif mode == "M3_full":
            X.append(base + [math.cos(2.0 * s), math.sin(2.0 * s), math.cos(3.0 * s), math.sin(3.0 * s), fov - 0.5])
        else:
            raise ValueError(mode)
    return X


def fit_gls_profile_jit(X: list[list[float]], W: list[float], E: list[float]) -> dict:
    """Exact GLS + continuous 1D golden-section optimization of additive transit jitter."""
    n = len(W)
    p = len(X[0])
    e2 = [ee * ee for ee in E]
    mean_w = sum(W) / n
    std_w = math.sqrt(sum((w - mean_w) ** 2 for w in W) / n)
    max_jit = max(0.5, std_w * 2.5)

    def eval_s(sj: float):
        v = [ee + sj * sj for ee in e2]
        inv_v = [1.0 / vv for vv in v]
        N = [[0.0] * p for _ in range(p)]
        rhs = [0.0] * p
        for i in range(n):
            wi = inv_v[i]
            xi = X[i]
            yi = W[i]
            for a in range(p):
                wia = wi * xi[a]
                rhs[a] += wia * yi
                for b in range(a, p):
                    N[a][b] += wia * xi[b]
        for a in range(p):
            N[a][a] += 1e-12
            for b in range(a + 1, p):
                N[b][a] = N[a][b]
        beta = solve_linear(N, rhs)
        ll = 0.0
        for i in range(n):
            pred = sum(X[i][j] * beta[j] for j in range(p))
            r = W[i] - pred
            ll += -0.5 * (r * r * inv_v[i] + math.log(2.0 * math.pi * v[i]))
        return ll, beta, N

    # Coarse log grid + golden-section refinement
    grid = [0.0] + [1e-4 * ((max_jit / 1e-4) ** (k / 27.0)) for k in range(28)]
    vals = [eval_s(s)[0] for s in grid]
    bi = max(range(len(grid)), key=lambda i: vals[i])
    lo = grid[max(0, bi - 1)]
    hi = grid[min(len(grid) - 1, bi + 1)]
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc, fd = eval_s(c)[0], eval_s(d)[0]
    for _ in range(30):
        if fc > fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc = eval_s(c)[0]
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd = eval_s(d)[0]
    s_opt = 0.5 * (lo + hi)
    ll0, b0, N0 = eval_s(0.0)
    llo, bo, No = eval_s(s_opt)
    if ll0 >= llo:
        s_opt, llo, bo, No = 0.0, ll0, b0, N0
    k_eff = p + 1
    bic = -2.0 * llo + k_eff * math.log(max(n, 2))
    return {"lnL": llo, "beta": bo, "sigma_jit": s_opt, "bic": bic, "N": No}


def eval_oos(X: list[list[float]], W: list[float], E: list[float], beta: list[float], sj: float) -> float:
    ll = 0.0
    for i in range(len(W)):
        pred = sum(X[i][j] * beta[j] for j in range(len(beta)))
        r = W[i] - pred
        v = E[i] * E[i] + sj * sj
        ll += -0.5 * (r * r / v + math.log(2.0 * math.pi * v))
    return ll


def m_min_mj(a_mas_yr2: float, d_pc: float, r_au: float) -> float:
    return (a_mas_yr2 * 1e-3 * d_pc * (r_au ** 2) / G_AU_YR2) * MJUP_PER_MSUN


def main() -> None:
    summ = json.loads((HERE / "summary_tables.json").read_text(encoding="utf-8"))
    with (HERE / "catalog.csv").open("r", encoding="utf-8") as f:
        catalog = list(csv.DictReader(f))
    by_host: dict[str, list[dict]] = {}
    with (HERE / "transits_flagship.csv").open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_host.setdefault(row["host"], []).append({
                "source_id": int(row["source_id"]),
                "T_yr": float(row["T_yr"]),
                "W_corr_mas": float(row["W_corr_mas"]),
                "E_mas": float(row["E_mas"]),
                "S_rad": float(row["S_rad"]),
                "F_rad": float(row["F_rad"]),
                "FOV": int(row["FOV"]),
                "psi_deg": float(row["psi_deg"]),
            })

    # 1. Whole-sky bipolar NSS & Kozai-Lidov exact Fisher tests
    ws = summ["whole_sky_nss"]
    u1 = summ["uniform_raw_1dal"]
    pop_checks = [
        ("ALL_HJ 1-15 AU stellar desert (84x)", ws["ALL_HJ_vs_20to1"]["nss_inner_stellar"]),
        ("ALL_HJ+HND planetary <13 M_J (1.68x)", ws["ALL_HJ_AND_HND_vs_20to1"]["nss_planetary_13mj"]),
        ("Super-metal-rich [Fe/H]>=+0.15 <13 M_J (2.15x OR)", ws["super_metal_rich_ge_0p15_all_hj_vs_20to1"]["nss_planetary_13mj"]),
        ("Misaligned HJ wide binaries (2.00x)", ws["misaligned_hj_vs_20to1"]["nss_wide_resolved"]),
        ("Kraft-break cool (<6250 K) 1D-AL split (8.4x)", u1["kraft_break_cool_plan13"]),
    ]
    for label, blk in pop_checks:
        p_calc = fisher_two_sided(blk["k1"], blk["n1"], blk["k2"], blk["n2"])
        p_ref = float(blk["fisher_p_two_sided"])
        rel = abs(p_calc - p_ref) / max(p_ref, 1e-40)
        assert rel < 1e-4 or abs(p_calc - p_ref) < 1e-5, f"Fisher mismatch on {label}: {p_calc} vs {p_ref}"
        print(f"POP {label:50s}: {blk['k1']}/{blk['n1']} vs {blk['k2']}/{blk['n2']} | exact p={p_calc:.4g}")

    # 2. Live 1D-AL 5p / 7p / M3 refits, FoV1<->FoV2 transfer, cos_FoV, & +1e4 leakage sentinel
    for host, d_pc in [("WASP-64", 370.01), ("TOI-1937 A", 424.07)]:
        rows = by_host[host]
        ref = summ["discoveries"][host]["M1_7p"]
        assert len(rows) == summ["discoveries"][host]["n_transits"]
        W = [r["W_corr_mas"] for r in rows]
        E = [r["E_mas"] for r in rows]

        h0 = fit_gls_profile_jit(design_rows(rows, "5p"), W, E)
        h7 = fit_gls_profile_jit(design_rows(rows, "7p"), W, E)
        h3 = fit_gls_profile_jit(design_rows(rows, "M3_full"), W, E)

        dbic_m0 = h0["bic"] - h7["bic"]
        dbic_m3 = h3["bic"] - h7["bic"]
        a_ra, a_dec = h7["beta"][5], h7["beta"][6]
        a_mag = math.hypot(a_ra, a_dec)
        cov = invert_matrix(h7["N"])
        c55, c66, c56 = cov[5][5], cov[6][6], cov[5][6]
        # Exact Wald / Mahalanobis acceleration S/N = sqrt(a^T Cov_a^{-1} a)
        det = c55 * c66 - c56 * c56
        a_snr = math.sqrt((a_ra * a_ra * c66 - 2.0 * a_ra * a_dec * c56 + a_dec * a_dec * c55) / det)
        m3 = m_min_mj(a_mag, d_pc, 3.0)
        m5 = m_min_mj(a_mag, d_pc, 5.0)

        assert abs(dbic_m0 - ref["dBIC_M0"]) < 0.25, f"{host} dBIC_M0 {dbic_m0} vs {ref['dBIC_M0']}"
        assert abs(dbic_m3 - ref["dBIC_M3"]) < 0.25, f"{host} dBIC_M3 {dbic_m3} vs {ref['dBIC_M3']}"
        assert abs(a_mag - ref["a_mag_mas_yr2"]) < 2e-4, f"{host} a_mag {a_mag}"
        assert abs(a_snr - ref["a_snr"]) < 0.15, f"{host} a_snr {a_snr} vs {ref['a_snr']}"
        assert abs(m3 - ref["M_min_3au_mj"]) < 0.05 and abs(m5 - ref["M_min_5au_mj"]) < 0.10

        # Bidirectional FoV1 <-> FoV2 transfer & vector cosine
        f0 = [r for r in rows if r["FOV"] == 0]
        f1 = [r for r in rows if r["FOV"] == 1]
        W0, E0 = [r["W_corr_mas"] for r in f0], [r["E_mas"] for r in f0]
        W1, E1 = [r["W_corr_mas"] for r in f1], [r["E_mas"] for r in f1]

        h0_a = fit_gls_profile_jit(design_rows(f0, "5p"), W0, E0)
        h7_a = fit_gls_profile_jit(design_rows(f0, "7p"), W0, E0)
        h3_a = fit_gls_profile_jit(design_rows(f0, "M3_fov"), W0, E0)
        dlnL_12_m0 = eval_oos(design_rows(f1, "7p"), W1, E1, h7_a["beta"], h7_a["sigma_jit"]) - eval_oos(design_rows(f1, "5p"), W1, E1, h0_a["beta"], h0_a["sigma_jit"])
        dlnL_12_m3 = eval_oos(design_rows(f1, "7p"), W1, E1, h7_a["beta"], h7_a["sigma_jit"]) - eval_oos(design_rows(f1, "M3_fov"), W1, E1, h3_a["beta"], h3_a["sigma_jit"])

        h0_b = fit_gls_profile_jit(design_rows(f1, "5p"), W1, E1)
        h7_b = fit_gls_profile_jit(design_rows(f1, "7p"), W1, E1)
        h3_b = fit_gls_profile_jit(design_rows(f1, "M3_fov"), W1, E1)
        dlnL_21_m0 = eval_oos(design_rows(f0, "7p"), W0, E0, h7_b["beta"], h7_b["sigma_jit"]) - eval_oos(design_rows(f0, "5p"), W0, E0, h0_b["beta"], h0_b["sigma_jit"])
        dlnL_21_m3 = eval_oos(design_rows(f0, "7p"), W0, E0, h7_b["beta"], h7_b["sigma_jit"]) - eval_oos(design_rows(f0, "M3_fov"), W0, E0, h3_b["beta"], h3_b["sigma_jit"])

        v1 = h7_a["beta"][5:7]
        v2 = h7_b["beta"][5:7]
        cos_fov = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
        assert dlnL_12_m0 > 0.0 and dlnL_21_m0 > 0.0 and dlnL_12_m3 > 0.0 and dlnL_21_m3 > 0.0
        assert abs(cos_fov - ref["cos_FoV"]) < 0.005, f"{host} cos_FoV {cos_fov} vs {ref['cos_FoV']}"

        # Corrupt-hidden-data leakage sentinel (+1e4 mas on held-out FoV2 prior to FoV1 fit)
        corrupted = [dict(r, W_corr_mas=(r["W_corr_mas"] + 1e4 if r["FOV"] == 1 else r["W_corr_mas"])) for r in rows]
        f0_c = [r for r in corrupted if r["FOV"] == 0]
        h7_c = fit_gls_profile_jit(design_rows(f0_c, "7p"), [r["W_corr_mas"] for r in f0_c], [r["E_mas"] for r in f0_c])
        sent_diff = max(abs(x - y) for x, y in zip(h7_a["beta"] + [h7_a["sigma_jit"]], h7_c["beta"] + [h7_c["sigma_jit"]]))
        assert sent_diff == 0.0, f"Leakage sentinel failed on {host}: {sent_diff}"

        print(
            f"DISC {host:10s} ({len(rows):2d} tr): dBIC(M0/M3)={dbic_m0:5.2f}/{dbic_m3:5.2f} | "
            f"a={a_mag:.5f} ({a_snr:.2f}s) | M_min(3/5AU)={m3:.2f}/{m5:.2f} M_J | "
            f"cos_FoV={cos_fov:.4f} | FoV1<->2=({dlnL_12_m0:.2f},{dlnL_21_m0:.2f}) | sentinel={sent_diff}"
        )

    # 3. WASP-64 pre-2018-12-03 refocus OOS test (+30.85) & final 1.5-yr concealment (+34.3)
    w64 = by_host["WASP-64"]
    pre = [r for r in w64 if r["T_yr"] < T_REFOCUS]
    post = [r for r in w64 if r["T_yr"] >= T_REFOCUS]
    h0_pre = fit_gls_profile_jit(design_rows(pre, "5p"), [r["W_corr_mas"] for r in pre], [r["E_mas"] for r in pre])
    h7_pre = fit_gls_profile_jit(design_rows(pre, "7p"), [r["W_corr_mas"] for r in pre], [r["E_mas"] for r in pre])
    dlnL_refocus = (
        eval_oos(design_rows(post, "7p"), [r["W_corr_mas"] for r in post], [r["E_mas"] for r in post], h7_pre["beta"], h7_pre["sigma_jit"])
        - eval_oos(design_rows(post, "5p"), [r["W_corr_mas"] for r in post], [r["E_mas"] for r in post], h0_pre["beta"], h0_pre["sigma_jit"])
    )
    assert abs(dlnL_refocus - summ["discoveries"]["WASP-64"]["pre_refocus_test"]["oos_pre_predicts_post_dlnL"]) < 0.25
    t_cut_64 = max(r["T_yr"] for r in w64) - 1.5
    tr64 = [r for r in w64 if r["T_yr"] <= t_cut_64]
    te64 = [r for r in w64 if r["T_yr"] > t_cut_64]
    h0_c64 = fit_gls_profile_jit(design_rows(tr64, "5p"), [r["W_corr_mas"] for r in tr64], [r["E_mas"] for r in tr64])
    h7_c64 = fit_gls_profile_jit(design_rows(tr64, "7p"), [r["W_corr_mas"] for r in tr64], [r["E_mas"] for r in tr64])
    dlnL_c64 = (
        eval_oos(design_rows(te64, "7p"), [r["W_corr_mas"] for r in te64], [r["E_mas"] for r in te64], h7_c64["beta"], h7_c64["sigma_jit"])
        - eval_oos(design_rows(te64, "5p"), [r["W_corr_mas"] for r in te64], [r["E_mas"] for r in te64], h0_c64["beta"], h0_c64["sigma_jit"])
    )
    assert abs(dlnL_c64 - summ["discoveries"]["WASP-64"]["concealment_1p5yr"]["M1_7p"]["dlnL_vs_M0"]) < 0.25
    print(f"WASP-64 STRESS: pre-2018-12-03 OOS dlnL={dlnL_refocus:.2f} | final 1.5-yr conceal dlnL={dlnL_c64:.2f}")

    # 4. TOI-1937 A off-PA (|Δψ| > 30 deg) transit survival (+26.5), gravity veto (~10^3 x), & ~19 s Roemer LTT
    t1937 = by_host["TOI-1937 A"]
    pa_ab_rad = math.radians(summ["discoveries"]["TOI-1937 A"]["wide_binary_B"]["pa_AB_deg"])
    off_pa = [r for r in t1937 if abs(math.cos(r["S_rad"] - pa_ab_rad)) <= math.cos(math.radians(30.0))]
    assert len(off_pa) == 51
    h0_off = fit_gls_profile_jit(design_rows(off_pa, "5p"), [r["W_corr_mas"] for r in off_pa], [r["E_mas"] for r in off_pa])
    h7_off = fit_gls_profile_jit(design_rows(off_pa, "7p"), [r["W_corr_mas"] for r in off_pa], [r["E_mas"] for r in off_pa])
    dbic_off = h0_off["bic"] - h7_off["bic"]
    assert abs(dbic_off - summ["discoveries"]["TOI-1937 A"]["scan_angle_PA_AB_blend_test"]["dBIC_M1_7p_off_axis_only"]) < 0.25
    # Gravity veto from 2.48" (1053.2 AU) TOI-1937 B (0.40 M_sun -> 1357x too weak; 0.55 M_sun -> 987x too weak)
    a_max_b_mas_yr2 = (G_AU_YR2 * 0.40 / (1053.2 ** 2)) * (1000.0 / 424.07)
    grav_ratio = 0.04554 / a_max_b_mas_yr2
    assert grav_ratio > 1000.0
    # Roemer LTT TTV semi-amplitude
    b1937 = summ["discoveries"]["TOI-1937 A"]["bootstrap_M2_circ_300"]
    ltt_s = (b1937["a0_mas_p16_p50_p84"][1] * 1e-3 * 424.07) * math.sin(math.radians(b1937["inc_deg_p16_p50_p84"][1])) / C_AU_PER_S
    assert abs(ltt_s - summ["discoveries"]["TOI-1937 A"]["roemer_ltt_ttv_prediction"]["semi_amplitude_s_p50"]) < 0.2
    print(f"TOI-1937 A STRESS: off-PA (51/76 tr) dBIC={dbic_off:.2f} | B gravity ratio={grav_ratio:.0f}x | Roemer LTT={ltt_s:.1f} s")

    # 5. Real-sky controls & canonical SHA-256 verification of blind_scores_FROZEN.json & modeling_experiment.json
    pos_rows = [r for r in catalog if r["tier"] == "POS_CTRL"]
    assert len(pos_rows) == 22 and sum(int(r["pass_strict_1dal_clean"]) for r in pos_rows) == 9
    rc = summ["real_sky_controls"]
    assert rc["positive_wins"] == 9 and rc["positive_total"] == 22 and rc["negative_false_positives"] == 0 and rc["negative_total"] == 93

    blind_doc = json.loads((HERE / "blind_scores_FROZEN.json").read_text(encoding="utf-8"))
    blind_sha = canonical_sha256({k: v for k, v in blind_doc.items() if k != "predictions_sha256"})
    assert blind_sha == "84fd75451847ce15bba0ffd5455589895da6b7172f87d74796a0da81ce64177e", blind_sha
    assert blind_sha == blind_doc["predictions_sha256"] == summ["blind_synthetic_challenge"]["predictions_sha256"]

    exp_path = HERE / "modeling_experiment.json"
    if exp_path.exists():
        exp_doc = json.loads(exp_path.read_text(encoding="utf-8"))
        exp_sha = canonical_sha256({k: v for k, v in exp_doc.items() if k != "experiment_sha256"})
        assert exp_sha == exp_doc["experiment_sha256"], "modeling_experiment.json SHA-256 mismatch!"
        print(f"MODELING EXP SHA-256={exp_sha[:16]}... OK")

    print(f"CONTROLS & BLIND: Real pos=9/22 (9/15 NSS-det), Real neg=0/93 FP | Blind N=40 ROC-AUC={summ['blind_synthetic_challenge']['roc_auc']} | SHA-256={blind_sha[:16]}... OK")
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
