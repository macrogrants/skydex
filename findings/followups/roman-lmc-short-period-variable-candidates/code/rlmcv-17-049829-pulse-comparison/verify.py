#!/usr/bin/env python3
"""Independent phase-locked modulation verification for OGLE-IV LMC/SMC double-mode stars."""

from __future__ import annotations

import argparse
import csv
import json
import math
import tarfile
from fractions import Fraction
from pathlib import Path

import numpy as np

PHASE_GRID = np.arange(1000, dtype=np.float64) / 1000.0
THETA_GRID = 2.0 * np.pi * PHASE_GRID
FULL_COLS, BASE_COLS, AUG_COLS = 26, 24, 25
FIELDS = ("LMC", "SMC")
CSV_COLUMNS = (
    "field", "star_id", "status", "p_slow", "p_fast", "p_ratio", "f1", "f2", "n_raw", "n_valid",
    "full_rank0", "full_rank1", "a1", "b1", "a2", "b2", "D", "D_pos", "peak_phase", "peak_ge_075",
    "fwd_valid", "fwd_phase_rank", "fwd_base_rank", "fwd_aug_rank",
    "fwd_coef", "fwd_coef_pos", "fwd_rss_gain", "fwd_rss_gain_pos",
    "rev_valid", "rev_phase_rank", "rev_base_rank", "rev_aug_rank",
    "rev_coef", "rev_coef_pos", "rev_rss_gain", "rev_rss_gain_pos",
    "both_half_coef_pos", "either_half_coef_pos",
)


def binom_upper_tail(k: int, n: int, p_num: int = 1, p_den: int = 2) -> float | None:
    """Exact one-sided upper-tail binomial probability P(X >= k) via math.comb."""
    if n <= 0:
        return None
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    q_num = p_den - p_num
    num = sum(math.comb(n, i) * (p_num ** i) * (q_num ** (n - i)) for i in range(k, n + 1))
    return float(Fraction(num, p_den ** n))


def build_design(t: np.ndarray, phi1: np.ndarray, phi2: np.ndarray, include_odd_inphase: bool = True) -> np.ndarray:
    """Design matrix: const, linear t, 6 slow pairs, 2 fast pairs, explicit product interactions."""
    c2, s2 = np.cos(phi2), np.sin(phi2)
    cols = [np.ones_like(t), t]
    for k in range(1, 7):
        cols.extend((np.cos(k * phi1), np.sin(k * phi1)))
    for m in range(1, 3):
        cols.extend((np.cos(m * phi2), np.sin(m * phi2)))
    for k in (1, 2):
        c1, s1 = np.cos(k * phi1), np.sin(k * phi1)
        cols.append(c1 * c2)
        if include_odd_inphase:
            cols.append(s1 * c2)
        cols.extend((c1 * s2, s1 * s2))
    return np.column_stack(cols)


def peak_of_m(a1: float, b1: float, a2: float, b2: float) -> tuple[float, bool]:
    """Evaluate M on phase grid 0.000..0.999 step 0.001 and return peak phase and >=0.75 flag."""
    curve = (
        a1 * np.cos(THETA_GRID) + b1 * np.sin(THETA_GRID)
        + a2 * np.cos(2.0 * THETA_GRID) + b2 * np.sin(2.0 * THETA_GRID)
    )
    peak = float(PHASE_GRID[int(np.argmax(curve))])
    return peak, bool(peak >= 0.75)


def fit_full(t: np.ndarray, y: np.ndarray, f1: float, f2: float) -> dict[str, object]:
    """Two-step unweighted OLS: unrotated parent phases, then phase-rotated refit."""
    p1 = 2.0 * np.pi * f1 * t
    p2 = 2.0 * np.pi * f2 * t
    b0, _, rank0, _ = np.linalg.lstsq(build_design(t, p1, p2, True), y, rcond=None)
    rank0 = int(rank0)
    if rank0 < FULL_COLS:
        return {"ok": False, "rank0": rank0, "rank1": 0}
    phi0_1 = math.atan2(float(b0[3]), float(b0[2]))
    phi0_2 = math.atan2(float(b0[15]), float(b0[14]))
    b1, _, rank1, _ = np.linalg.lstsq(build_design(t, p1 - phi0_1, p2 - phi0_2, True), y, rcond=None)
    rank1 = int(rank1)
    if rank1 < FULL_COLS:
        return {"ok": False, "rank0": rank0, "rank1": rank1}
    a1, b1_c, a2, b2_c = float(b1[18]), float(b1[19]), float(b1[22]), float(b1[23])
    peak, ge_075 = peak_of_m(a1, b1_c, a2, b2_c)
    return {
        "ok": True, "rank0": rank0, "rank1": rank1,
        "phi0_1": phi0_1, "phi0_2": phi0_2,
        "a1": a1, "b1": b1_c, "a2": a2, "b2": b2_c,
        "peak_phase": peak, "peak_ge_075": ge_075,
    }


def eval_half_split(
    t_phase: np.ndarray, y_phase: np.ndarray, t_eval: np.ndarray, y_eval: np.ndarray,
    f1: float, f2: float, ref_b1: float, ref_b2: float,
) -> dict[str, object]:
    """Set both phases on first slice; test fixed Roman odd template on evaluation slice."""
    p1_ph, p2_ph = 2.0 * np.pi * f1 * t_phase, 2.0 * np.pi * f2 * t_phase
    beta_ph, _, rank_ph, _ = np.linalg.lstsq(build_design(t_phase, p1_ph, p2_ph, True), y_phase, rcond=None)
    rank_ph = int(rank_ph)
    if rank_ph < FULL_COLS:
        return {"valid": False, "phase_rank": rank_ph, "base_rank": 0, "aug_rank": 0}
    phi0_1 = math.atan2(float(beta_ph[3]), float(beta_ph[2]))
    phi0_2 = math.atan2(float(beta_ph[15]), float(beta_ph[14]))
    th1 = 2.0 * np.pi * f1 * t_eval - phi0_1
    th2 = 2.0 * np.pi * f2 * t_eval - phi0_2
    x_base = build_design(t_eval, th1, th2, include_odd_inphase=False)
    pred = (ref_b1 * np.sin(th1) + ref_b2 * np.sin(2.0 * th1)) * np.cos(th2)
    b_base, _, rank_base, _ = np.linalg.lstsq(x_base, y_eval, rcond=None)
    b_aug, _, rank_aug, _ = np.linalg.lstsq(np.column_stack((x_base, pred)), y_eval, rcond=None)
    rank_base, rank_aug = int(rank_base), int(rank_aug)
    if rank_base < BASE_COLS or rank_aug < AUG_COLS:
        return {"valid": False, "phase_rank": rank_ph, "base_rank": rank_base, "aug_rank": rank_aug}
    # Baseline-projected RSS gain adding pred FIXED at coefficient 1 (no rescaling).
    b_fix1, _, _, _ = np.linalg.lstsq(x_base, y_eval - pred, rcond=None)
    r0 = y_eval - x_base @ b_base
    r1 = (y_eval - pred) - x_base @ b_fix1
    rss_gain = float(np.dot(r0, r0) - np.dot(r1, r1))
    coef = float(b_aug[-1])
    return {
        "valid": True, "phase_rank": rank_ph, "base_rank": rank_base, "aug_rank": rank_aug,
        "coef": coef, "coef_pos": bool(coef > 0.0),
        "rss_gain": rss_gain, "rss_gain_pos": bool(rss_gain > 0.0),
    }


def fit_roman_reference(frozen_path: Path, train_path: Path) -> dict[str, object]:
    """Fit Roman epochs A and B separately (t_days as given, flux/median-1) and average M."""
    with frozen_path.open("r", encoding="utf-8", newline="") as fh:
        fr = next(csv.DictReader(fh))
    target_id = fr["id"].strip()
    f1, f2 = float(fr["f1"]), float(fr["f2"])
    epochs: dict[str, tuple[list[float], list[float]]] = {"A": ([], []), "B": ([], [])}
    with train_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["id"].strip() == target_id and row["epoch"].strip() in epochs:
                ep = row["epoch"].strip()
                epochs[ep][0].append(float(row["t_days"]))
                epochs[ep][1].append(float(row["flux"]))
    ep_fits: dict[str, dict[str, object]] = {}
    for ep in ("A", "B"):
        t = np.asarray(epochs[ep][0], dtype=np.float64)
        fl = np.asarray(epochs[ep][1], dtype=np.float64)
        res = fit_full(t, fl / np.median(fl) - 1.0, f1, f2)
        if not res["ok"]:
            raise ValueError(f"Roman epoch {ep} rank-deficient: {res}")
        ep_fits[ep] = {"n": int(t.size), **{k: res[k] for k in ("rank0", "rank1", "a1", "b1", "a2", "b2", "peak_phase", "peak_ge_075")}}
    mean_ab = {k: 0.5 * (float(ep_fits["A"][k]) + float(ep_fits["B"][k])) for k in ("a1", "b1", "a2", "b2")}
    peak, ge_075 = peak_of_m(mean_ab["a1"], mean_ab["b1"], mean_ab["a2"], mean_ab["b2"])
    mean_ab.update({"b_norm_sq": mean_ab["b1"] ** 2 + mean_ab["b2"] ** 2, "peak_phase": peak, "peak_ge_075": ge_075})
    return {"id": target_id, "f1": f1, "f2": f2, "p_ratio": f1 / f2, "epoch_A": ep_fits["A"], "epoch_B": ep_fits["B"], "mean_AB": mean_ab}


def parse_catalog(path: Path) -> tuple[dict[str, tuple[float, float, float, float, float]], dict[str, int]]:
    """Select exact 2-period (19-token) OGLE catalog stars with min/max period in [0.76, 0.79]."""
    selected: dict[str, tuple[float, float, float, float, float]] = {}
    counts = {"catalog_rows": 0, "exact_two_period": 0, "ratio_selected": 0}
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            toks = line.split()
            if not toks:
                continue
            counts["catalog_rows"] += 1
            if len(toks) != 19:
                continue
            counts["exact_two_period"] += 1
            try:
                p_a, p_b = float(toks[3]), float(toks[11])
            except ValueError:
                continue
            if not (math.isfinite(p_a) and math.isfinite(p_b) and p_a > 0.0 and p_b > 0.0):
                continue
            p_fast, p_slow = (p_a, p_b) if p_a <= p_b else (p_b, p_a)
            ratio = p_fast / p_slow
            # Compare decimal catalog periods exactly at both endpoints.
            lo, hi = sorted((Fraction(toks[3]), Fraction(toks[11])))
            if 76 * hi <= 100 * lo <= 79 * hi:
                counts["ratio_selected"] += 1
                selected[toks[0]] = (p_slow, p_fast, ratio, 1.0 / p_slow, 1.0 / p_fast)
    return selected, counts


def parse_lc_stream(fh) -> tuple[np.ndarray, np.ndarray, int]:
    """Parse irregular whitespace (HJD, mag, err), filter finite, 0<err<=0.3, mag not 0/99."""
    ts: list[float] = []
    ms: list[float] = []
    n_raw = 0
    for raw in fh:
        toks = raw.split()
        if len(toks) < 3:
            continue
        try:
            t_val, m_val, e_val = float(toks[0]), float(toks[1]), float(toks[2])
        except ValueError:
            continue
        n_raw += 1
        if math.isfinite(t_val) and math.isfinite(m_val) and math.isfinite(e_val):
            if 0.0 < e_val <= 0.3 and 0.0 < m_val < 99.0:
                ts.append(t_val)
                ms.append(m_val)
    return np.asarray(ts, dtype=np.float64), np.asarray(ms, dtype=np.float64), n_raw


def analyze_star(
    field: str, star_id: str, meta: tuple[float, float, float, float, float],
    t_arr: np.ndarray, m_arr: np.ndarray, n_raw: int, ref_b1: float, ref_b2: float,
) -> dict[str, object]:
    """Analyze one OGLE star: full fit plus forward and reverse chronological half splits."""
    p_slow, p_fast, ratio, f1, f2 = meta
    row: dict[str, object] = {
        "field": field, "star_id": star_id, "status": "ok",
        "p_slow": p_slow, "p_fast": p_fast, "p_ratio": ratio, "f1": f1, "f2": f2,
        "n_raw": n_raw, "n_valid": int(t_arr.size),
    }
    if t_arr.size < 200:
        row["status"] = "rejected_lt_200"
        return row
    order = np.argsort(t_arr, kind="mergesort")
    t_c = t_arr[order] - np.median(t_arr)
    y = 10.0 ** (-0.4 * (m_arr[order] - np.median(m_arr))) - 1.0
    full = fit_full(t_c, y, f1, f2)
    row["full_rank0"], row["full_rank1"] = full["rank0"], full["rank1"]
    if not full["ok"]:
        row["status"] = "rejected_rank"
        return row
    d_val = (float(full["b1"]) * ref_b1 + float(full["b2"]) * ref_b2) / (ref_b1 ** 2 + ref_b2 ** 2)
    row.update({
        "a1": full["a1"], "b1": full["b1"], "a2": full["a2"], "b2": full["b2"],
        "D": d_val, "D_pos": bool(d_val > 0.0),
        "peak_phase": full["peak_phase"], "peak_ge_075": full["peak_ge_075"],
    })
    mid = t_c.size // 2
    fwd = eval_half_split(t_c[:mid], y[:mid], t_c[mid:], y[mid:], f1, f2, ref_b1, ref_b2)
    rev = eval_half_split(t_c[mid:], y[mid:], t_c[:mid], y[:mid], f1, f2, ref_b1, ref_b2)
    for pref, res in (("fwd", fwd), ("rev", rev)):
        row[f"{pref}_valid"] = res["valid"]
        row[f"{pref}_phase_rank"] = res["phase_rank"]
        row[f"{pref}_base_rank"] = res["base_rank"]
        row[f"{pref}_aug_rank"] = res["aug_rank"]
        if res["valid"]:
            row[f"{pref}_coef"] = res["coef"]
            row[f"{pref}_coef_pos"] = res["coef_pos"]
            row[f"{pref}_rss_gain"] = res["rss_gain"]
            row[f"{pref}_rss_gain_pos"] = res["rss_gain_pos"]
    if fwd["valid"] and rev["valid"]:
        row["both_half_coef_pos"] = bool(fwd["coef_pos"] and rev["coef_pos"])
        row["either_half_coef_pos"] = bool(fwd["coef_pos"] or rev["coef_pos"])
    return row


def summarize_half(ok_rows: list[dict[str, object]], pref: str) -> dict[str, object]:
    """Summarize one half-split direction across analyzed stars."""
    valid = [r for r in ok_rows if r.get(f"{pref}_valid")]
    n = len(valid)
    c_pos = sum(1 for r in valid if r[f"{pref}_coef_pos"])
    g_pos = sum(1 for r in valid if r[f"{pref}_rss_gain_pos"])
    coefs = [float(r[f"{pref}_coef"]) for r in valid]
    gains = [float(r[f"{pref}_rss_gain"]) for r in valid]
    return {
        "n_valid": n, "n_rejected_rank": len(ok_rows) - n,
        "coef_pos_count": c_pos, "coef_pos_frac": (c_pos / n) if n else None,
        "coef_pos_binom_p": binom_upper_tail(c_pos, n, 1, 2),
        "coef_median": float(np.median(coefs)) if n else None,
        "rss_gain_pos_count": g_pos, "rss_gain_pos_frac": (g_pos / n) if n else None,
        "rss_gain_median": float(np.median(gains)) if n else None,
        "rss_gain_total": float(math.fsum(gains)) if n else None,
    }


def process_field(field: str, data_dir: Path, ref_b1: float, ref_b2: float) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Stream phot/I/{ID}.dat regular files from {field}.tar.gz without extracting."""
    selected, counts = parse_catalog(data_dir / f"{field}.dat")
    results: dict[str, dict[str, object]] = {}
    with tarfile.open(data_dir / f"{field}.tar.gz", mode="r|gz") as tf:
        for member in tf:
            if not member.isfile():
                continue
            parts = [p for p in member.name.split("/") if p and p != "."]
            if len(parts) < 3 or parts[-3] != "phot" or parts[-2] != "I" or not parts[-1].endswith(".dat"):
                continue
            star_id = parts[-1][:-4]
            if star_id not in selected or star_id in results:
                continue
            fh = tf.extractfile(member)
            if fh is None:
                continue
            t_arr, m_arr, n_raw = parse_lc_stream(fh)
            results[star_id] = analyze_star(field, star_id, selected[star_id], t_arr, m_arr, n_raw, ref_b1, ref_b2)
    rows: list[dict[str, object]] = []
    for star_id, meta in selected.items():
        if star_id in results:
            rows.append(results[star_id])
        else:
            p_slow, p_fast, ratio, f1, f2 = meta
            rows.append({
                "field": field, "star_id": star_id, "status": "rejected_missing_lc",
                "p_slow": p_slow, "p_fast": p_fast, "p_ratio": ratio, "f1": f1, "f2": f2, "n_raw": 0, "n_valid": 0,
            })
    ok_rows = [r for r in rows if r["status"] == "ok"]
    n_ok = len(ok_rows)
    counts.update({
        "rejected_missing_lc": sum(1 for r in rows if r["status"] == "rejected_missing_lc"),
        "rejected_lt_200": sum(1 for r in rows if r["status"] == "rejected_lt_200"),
        "rejected_rank": sum(1 for r in rows if r["status"] == "rejected_rank"),
        "analyzed": n_ok,
    })
    d_pos = sum(1 for r in ok_rows if r["D_pos"])
    pk_ge = sum(1 for r in ok_rows if r["peak_ge_075"])
    both_valid = [r for r in ok_rows if r.get("fwd_valid") and r.get("rev_valid")]
    nb = len(both_valid)
    b_cpos = sum(1 for r in both_valid if r["both_half_coef_pos"])
    e_cpos = sum(1 for r in both_valid if r["either_half_coef_pos"])
    b_gpos = sum(1 for r in both_valid if r["fwd_rss_gain_pos"] and r["rev_rss_gain_pos"])
    e_gpos = sum(1 for r in both_valid if r["fwd_rss_gain_pos"] or r["rev_rss_gain_pos"])
    summary = {
        "counts": counts,
        "full": {
            "n": n_ok, "d_pos_count": d_pos, "d_pos_frac": (d_pos / n_ok) if n_ok else None,
            "d_pos_binom_p": binom_upper_tail(d_pos, n_ok, 1, 2),
            "d_median": float(np.median([float(r["D"]) for r in ok_rows])) if n_ok else None,
            "peak_ge_075_count": pk_ge, "peak_ge_075_frac": (pk_ge / n_ok) if n_ok else None,
        },
        "half_forward": summarize_half(ok_rows, "fwd"),
        "half_reverse": summarize_half(ok_rows, "rev"),
        "half_pair": {
            "n_valid_both": nb,
            "both_coef_pos_count": b_cpos, "both_coef_pos_frac": (b_cpos / nb) if nb else None,
            "either_coef_pos_count": e_cpos, "either_coef_pos_frac": (e_cpos / nb) if nb else None,
            "both_rss_gain_pos_count": b_gpos, "both_rss_gain_pos_frac": (b_gpos / nb) if nb else None,
            "either_rss_gain_pos_count": e_gpos, "either_rss_gain_pos_frac": (e_gpos / nb) if nb else None,
            "d_pos_and_both_coef_pos_count": sum(1 for r in both_valid if r["D_pos"] and r["both_half_coef_pos"]),
            "d_pos_and_either_coef_pos_count": sum(1 for r in both_valid if r["D_pos"] and r["either_half_coef_pos"]),
        },
    }
    return rows, summary


def run(data_dir: Path, out_dir: Path) -> dict[str, object]:
    """Run full Roman reference and OGLE LMC/SMC verification and write CSV + JSON outputs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    roman = fit_roman_reference(data_dir / "frozen.csv", data_dir / "train.csv")
    ref_b1, ref_b2 = float(roman["mean_AB"]["b1"]), float(roman["mean_AB"]["b2"])
    all_rows: list[dict[str, object]] = []
    field_summaries: dict[str, object] = {}
    for field in FIELDS:
        rows, summary = process_field(field, data_dir, ref_b1, ref_b2)
        all_rows.extend(rows)
        field_summaries[field] = summary
    with (out_dir / "per_star.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(all_rows)
    payload = {"roman_reference": roman, "fields": field_summaries}
    with (out_dir / "summary.json").open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, allow_nan=False)
        fh.write("\n")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify OGLE-IV LMC/SMC phase-locked modulation against Roman.")
    parser.add_argument("--data-dir", type=Path, default=Path("."), help="Directory containing input files.")
    parser.add_argument("--out-dir", type=Path, default=Path("results"), help="Directory for CSV and JSON outputs.")
    args = parser.parse_args()
    summary = run(args.data_dir, args.out_dir)
    rm = summary["roman_reference"]["mean_AB"]
    print(f"Roman mean_AB: a1={rm['a1']:.6f} b1={rm['b1']:.6f} a2={rm['a2']:.6f} b2={rm['b2']:.6f} peak={rm['peak_phase']:.3f}")
    for field in FIELDS:
        fs = summary["fields"][field]
        c, f, hf, hr, hp = fs["counts"], fs["full"], fs["half_forward"], fs["half_reverse"], fs["half_pair"]
        print(
            f"{field}: sel={c['ratio_selected']} ok={c['analyzed']} "
            f"rej(miss={c['rejected_missing_lc']},lt200={c['rejected_lt_200']},rank={c['rejected_rank']}) | "
            f"D>0={f['d_pos_count']}/{f['n']} (p={f['d_pos_binom_p']}) peak>=0.75={f['peak_ge_075_count']}/{f['n']} | "
            f"fwd={hf['coef_pos_count']}/{hf['n_valid']} rss_tot={hf['rss_gain_total']} | "
            f"rev={hr['coef_pos_count']}/{hr['n_valid']} rss_tot={hr['rss_gain_total']} | "
            f"both={hp['both_coef_pos_count']}/{hp['n_valid_both']} either={hp['either_coef_pos_count']}/{hp['n_valid_both']}"
        )


if __name__ == "__main__":
    main()
