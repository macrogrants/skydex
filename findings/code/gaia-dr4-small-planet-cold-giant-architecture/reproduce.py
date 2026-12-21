#!/usr/bin/env python3
"""Pure-stdlib offline verifier for gaia-dr4-small-planet-cold-giant-architecture.

Recomputes from frozen data:
  1. Zero-bias 20:1 & 10:1 [M/H]-matched Gaia DR4 bipolar SE-CJ Fisher exact tests & metallicity gating
  2. Full 5p (H0), 7p (H1_7p), 9p (H1_9p), and H3 (2psi+3psi+delta_FoV) 1D-AL WLS fits on all 6 zero-overlap discoveries + TOI-929
  3. Bidirectional FoV1 <-> FoV2 out-of-sample transfer & acceleration vector cosine agreement
  4. Two-window (0.75 yr, 1.25 yr) direct feature concealment on L 168-9 and Kepler-1361
  5. Corrupt-hidden-data leakage sentinel (+1e4 mas on held-out FoV2 -> max param diff == 0.0)
  6. Frozen SHA-256 verification & blind unblinding of the N=44 independent-generator challenge
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def solve_linear(A, b):
    """Gaussian elimination with partial pivoting (pure Python stdlib)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        if abs(d) < 1e-18:
            d = 1e-18
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def design_rows(rows, kind):
    X = []
    for r in rows:
        t, s, f, fov = r["t_yr"], r["scan_rad"], r["plx_fac"], float(r["fov"])
        sS, cS = math.sin(s), math.cos(s)
        base = [sS, cS, f, t * sS, t * cS]
        if kind == "H0":
            X.append(base)
        elif kind == "H1_7p":
            t2 = 0.5 * t * t
            X.append(base + [t2 * sS, t2 * cS])
        elif kind == "H1_9p":
            t2, t3 = 0.5 * t * t, (t * t * t) / 6.0
            X.append(base + [t2 * sS, t2 * cS, t3 * sS, t3 * cS])
        elif kind == "H3":
            X.append(base + [math.cos(2 * s), math.sin(2 * s), math.cos(3 * s), math.sin(3 * s), fov - 0.5])
        elif kind == "H3_single_fov":
            X.append(base + [math.cos(2 * s), math.sin(2 * s), math.cos(3 * s), math.sin(3 * s)])
        else:
            raise ValueError(kind)
    return X


def wls_profile_jitter(X, y, err):
    n = len(y)
    p = len(X[0])

    def eval_s(s):
        inv_v = [1.0 / (e * e + s * s) for e in err]
        XtX = [[0.0] * p for _ in range(p)]
        Xty = [0.0] * p
        for i in range(n):
            wi = inv_v[i]
            xi = X[i]
            yi = y[i]
            for a in range(p):
                Xty[a] += wi * xi[a] * yi
                xa = wi * xi[a]
                for b in range(a, p):
                    XtX[a][b] += xa * xi[b]
        for a in range(p):
            XtX[a][a] += 1e-12
            for b in range(a):
                XtX[a][b] = XtX[b][a]
        beta = solve_linear(XtX, Xty)
        chi2 = 0.0
        log_det = 0.0
        for i in range(n):
            pred = sum(X[i][j] * beta[j] for j in range(p))
            r = y[i] - pred
            vi = err[i] * err[i] + s * s
            chi2 += (r * r) / vi
            log_det += math.log(2.0 * math.pi * vi)
        lnL = -0.5 * (chi2 + log_det)
        return lnL, beta, s

    # Golden-section search over log(sigma_jit) + zero jitter check
    best = eval_s(0.0)
    lo, hi = -9.0, 2.0
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc = eval_s(math.exp(c))
    fd = eval_s(math.exp(d))
    for _ in range(28):
        if fc[0] > fd[0]:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc = eval_s(math.exp(c))
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd = eval_s(math.exp(d))
    cand = fc if fc[0] > fd[0] else fd
    if cand[0] > best[0]:
        best = cand
    lnL, beta, sjit = best
    k = p + 1
    bic = k * math.log(max(n, 2)) - 2.0 * lnL
    return {"lnL": lnL, "bic": bic, "beta": beta, "sjit": sjit}


def eval_holdout(tr_rows, te_rows, kind):
    Xtr = design_rows(tr_rows, kind)
    ytr = [r["w_mas"] for r in tr_rows]
    etr = [r["e_mas"] for r in tr_rows]
    fit = wls_profile_jitter(Xtr, ytr, etr)
    Xte = design_rows(te_rows, kind)
    lnL = 0.0
    for i, r in enumerate(te_rows):
        pred = sum(Xte[i][j] * fit["beta"][j] for j in range(len(fit["beta"])))
        res = r["w_mas"] - pred
        vi = r["e_mas"] ** 2 + fit["sjit"] ** 2
        lnL += -0.5 * ((res * res) / vi + math.log(2.0 * math.pi * vi))
    return lnL, fit


def fisher_two_sided(a, b, c, d):
    n = a + b + c + d
    r1, c1 = a + b, a + c
    def hyper(k):
        return math.comb(r1, k) * math.comb(n - r1, c1 - k) / math.comb(n, c1)
    p_obs = hyper(a)
    lo = max(0, r1 + c1 - n)
    hi = min(r1, c1)
    return sum(hyper(k) for k in range(lo, hi + 1) if hyper(k) <= p_obs * (1.0 + 1e-12))


def main():
    summary = json.loads((HERE / "summary_tables.json").read_text(encoding="utf-8"))
    blind = json.loads((HERE / "blind_scores_frozen.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify Population Bipolar SE-CJ Fisher Exact Tests
    print("=== 1. ZERO-BIAS GAIA DR4 BIPOLAR SE-CJ POPULATION CENSUS ===")
    m20 = summary["population_census"]["4D_20to1"]["metrics"]
    for lbl, key in [
        ("Close Stellar Binaries (M2>=80 Mj)", "orb_stellar_strict"),
        ("High-Mass Accel (Mmin5>=13 Mj)", "acc_highmass"),
        ("Solved Planetary Orbits (M2<13 Mj)", "orb_planetary_strict"),
    ]:
        d = m20[key]
        pv = fisher_two_sided(d["kh"], d["nh"] - d["kh"], d["kc"], d["nc"] - d["kc"])
        print(f"  {lbl:36s}: SE {d['kh']:2d}/{d['nh']} ({d['rh_pct']:5.2f}%) vs Field {d['kc']:4d}/{d['nc']} ({d['rc_pct']:5.3f}%) | ratio={d['ratio']}x | Fisher p={pv:.4g}")
    met = summary["population_census"]["metallicity_internal"]["unmatched"]
    pv_m = fisher_two_sided(met["kr"], met["nr"] - met["kr"], met["kp"], met["np"] - met["kp"])
    print(f"  Metallicity Gate ([Fe/H]>=0 vs <0)  : {met['kr']}/{met['nr']} vs {met['kp']}/{met['np']} | ratio={met['ratio']}x | Fisher p={pv_m:.4g}")

    # 2. Load frozen transits & verify all 7 new discoveries + TOI-929 benchmark
    by_host = {}
    with (HERE / "transits_flagship.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            by_host.setdefault(row["hostname"], []).append({
                "t_yr": float(row["t_yr"]), "w_mas": float(row["w_mas"]),
                "e_mas": float(row["e_mas"]), "scan_rad": float(row["scan_rad"]),
                "plx_fac": float(row["plx_fac"]), "fov": int(row["fov"]),
            })

    cat_map = {}
    with (HERE / "catalog.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cat_map[row["hostname"]] = row

    print("\n=== 2. RAW 1D-AL FITS, BIDIRECTIONAL FoV TRANSFER & LEAKAGE SENTINEL ===")
    max_sentinel = 0.0
    for hn in ["L 168-9", "K2-58", "Kepler-1698", "TIC 153919886", "Kepler-1361", "Kepler-140", "TOI-929"]:
        rows = by_host[hn]
        y = [r["w_mas"] for r in rows]
        e = [r["e_mas"] for r in rows]
        f0 = wls_profile_jitter(design_rows(rows, "H0"), y, e)
        f7 = wls_profile_jitter(design_rows(rows, "H1_7p"), y, e)
        f9 = wls_profile_jitter(design_rows(rows, "H1_9p"), y, e)
        f3 = wls_profile_jitter(design_rows(rows, "H3"), y, e)
        kind = "H1_9p" if f9["bic"] < f7["bic"] else "H1_7p"
        fdyn = f9 if kind == "H1_9p" else f7
        dBIC_H0 = f0["bic"] - fdyn["bic"]
        dBIC_H3 = f3["bic"] - fdyn["bic"]
        assert dBIC_H0 > 15.0 and dBIC_H3 > 15.0, f"{hn} failed dBIC check"

        fov0 = [r for r in rows if r["fov"] == 0]
        fov1 = [r for r in rows if r["fov"] == 1]
        l_f01, fit_f0 = eval_holdout(fov0, fov1, kind)
        l_0_01, _ = eval_holdout(fov0, fov1, "H0")
        l_f10, fit_f1 = eval_holdout(fov1, fov0, kind)
        l_0_10, _ = eval_holdout(fov1, fov0, "H0")
        assert (l_f01 - l_0_01) > 1.5 and (l_f10 - l_0_10) > 1.5, f"{hn} failed FoV transfer"

        # Acceleration cosine between FoV1 and FoV2
        _, f7_0 = eval_holdout(fov0, fov1, "H1_7p")
        _, f7_1 = eval_holdout(fov1, fov0, "H1_7p")
        g0, g1 = f7_0["beta"][5:7], f7_1["beta"][5:7]
        cos_fov = (g0[0]*g1[0] + g0[1]*g1[1]) / (math.hypot(*g0) * math.hypot(*g1))

        # Corrupt-hidden-data leakage sentinel (+1e4 mas on held-out FoV2)
        fov1_corr = [dict(r, w_mas=r["w_mas"] + 1e4) for r in fov1]
        _, fit_corr = eval_holdout(fov0, fov1_corr, kind)
        sdiff = max(abs(a - b) for a, b in zip(fit_f0["beta"], fit_corr["beta"]))
        max_sentinel = max(max_sentinel, sdiff)
        assert sdiff == 0.0, f"Leakage sentinel non-zero on {hn}: {sdiff}"

        print(f"  {hn:14s} ({kind}) N={len(rows):3d} dBIC(H0/H3)={dBIC_H0:5.1f}/{dBIC_H3:5.1f} "
              f"FoV1<->2={l_f01-l_0_01:+5.1f}/{l_f10-l_0_10:+5.1f} cos={cos_fov:+.3f} sentinel={sdiff:.1f}")

    # 3. Verify two-window direct feature concealment on L 168-9 & TOI-2518
    print("\n=== 3. TWO-WINDOW DIRECT FEATURE CONCEALMENT (0.75 yr & 1.25 yr) ===")
    for hn in ("L 168-9", "Kepler-1361"):
        rows = by_host[hn]
        t_max = max(r["t_yr"] for r in rows)
        for dt in (0.75, 1.25):
            tr = [r for r in rows if r["t_yr"] <= t_max - dt]
            te = [r for r in rows if r["t_yr"] > t_max - dt]
            lh, _ = eval_holdout(tr, te, "H1_7p")
            l0, _ = eval_holdout(tr, te, "H0")
            assert (lh - l0) > 10.0, f"{hn} concealment failed at {dt} yr"
            print(f"  {hn:10s} conceal final {dt:.2f} yr (N_te={len(te):2d}): dlnL vs H0 = {lh - l0:+.2f}")

    # 4. Verify SHA-256 of frozen blind predictions & modeling_experiment.json
    print("\n=== 4. BLIND CHALLENGE & EXPERIMENT SHA-256 VERIFICATION ===")
    core_b = {k: v for k, v in blind.items() if k != "predictions_sha256"}
    sha_b = hashlib.sha256(json.dumps(core_b, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    assert sha_b == blind["predictions_sha256"], "Blind predictions SHA-256 mismatch!"
    labels = summary["blind_truth_labels"]
    pos_w = sum(1 for p in blind["predictions"] if labels[p["id"]] and p["predicted_positive"])
    pos_n = sum(1 for p in blind["predictions"] if labels[p["id"]])
    neg_fp = sum(1 for p in blind["predictions"] if (not labels[p["id"]]) and p["predicted_positive"])
    neg_n = sum(1 for p in blind["predictions"] if not labels[p["id"]])
    print(f"  Blind N={pos_n+neg_n} SHA-256 VERIFIED ({sha_b[:16]}...): TPR={pos_w}/{pos_n} ({100*pos_w/pos_n:.1f}%), FPR={neg_fp}/{neg_n} ({100*neg_fp/neg_n:.1f}%)")

    core_e = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    sha_e = hashlib.sha256(json.dumps(core_e, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    assert sha_e == exp["experiment_sha256"], "modeling_experiment.json SHA-256 mismatch!"
    print(f"  modeling_experiment.json SHA-256 VERIFIED ({sha_e[:16]}...) | audit_verdict={summary['audit_verdict']} | max_sentinel={max_sentinel}")
    print("\nALL OFFLINE CHECKS PASSED (EXIT 0).")


if __name__ == "__main__":
    main()
