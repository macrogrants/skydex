#!/usr/bin/env python3
"""Null and injection sign-recovery controls for OGLE-IV LMC/SMC double-mode stars."""

from __future__ import annotations

import csv
import json
import math
import tarfile
from pathlib import Path

import numpy as np

import verify

N_TRIALS = 512
SEED = 3371
BASE_COLS = 18


def rotate_d(beta: np.ndarray, ref_b1: float, ref_b2: float, ref_norm_sq: float) -> np.ndarray:
    """Rotate unrotated interaction betas to phase-locked b1, b2 and project onto Roman odd vector."""
    ph1 = np.arctan2(beta[3], beta[2])
    ph2 = np.arctan2(beta[15], beta[14])
    c2, s2 = np.cos(ph2), np.sin(ph2)
    c1, s1 = np.cos(ph1), np.sin(ph1)
    c12, s12 = np.cos(2.0 * ph1), np.sin(2.0 * ph1)
    b1 = (-beta[18] * s1 + beta[19] * c1) * c2 + (-beta[20] * s1 + beta[21] * c1) * s2
    b2 = (-beta[22] * s12 + beta[23] * c12) * c2 + (-beta[24] * s12 + beta[25] * c12) * s2
    return (b1 * ref_b1 + b2 * ref_b2) / ref_norm_sq


def dist_stats(counts: np.ndarray) -> dict[str, int | float]:
    """Summarize trial count distribution."""
    return {
        "mean": float(np.mean(counts)),
        "min": int(np.min(counts)),
        "max": int(np.max(counts)),
        "p99": float(np.percentile(counts, 99)),
        "n_trials": int(counts.size),
    }


def load_expected_d(csv_path: Path) -> dict[str, dict[str, float]]:
    """Read per-star real-flux D values from verify.py per_star.csv."""
    expected: dict[str, dict[str, float]] = {field: {} for field in verify.FIELDS}
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("status") == "ok" and row.get("field") in expected:
                expected[row["field"]][row["star_id"]] = float(row["D"])
    return expected


def run(folder: Path | str, out_dir: Path | str, summary: dict[str, object]) -> dict[str, object]:
    """Run flux/log-flux baseline null and odd-injection controls and write controls.json."""
    data_dir, out_path = Path(folder), Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    rm = summary["roman_reference"]["mean_AB"]
    ref_b1, ref_b2 = float(rm["b1"]), float(rm["b2"])
    ref_norm_sq = ref_b1 ** 2 + ref_b2 ** 2
    expected_d = load_expected_d(out_path / "per_star.csv")
    rng = np.random.default_rng(SEED)
    fields_out: dict[str, dict[str, object]] = {}

    for field in verify.FIELDS:
        selected, _ = verify.parse_catalog(data_dir / f"{field}.dat")
        seen: set[str] = set()
        eligible = flux_pos = log_pos = 0
        nf_pos = np.zeros(N_TRIALS, dtype=np.int64)
        nl_pos = np.zeros(N_TRIALS, dtype=np.int64)
        inj_pos = np.zeros(N_TRIALS, dtype=np.int64)
        rev_neg = np.zeros(N_TRIALS, dtype=np.int64)

        with tarfile.open(data_dir / f"{field}.tar.gz", mode="r|gz") as tf:
            for member in tf:
                if not member.isfile():
                    continue
                parts = [p for p in member.name.split("/") if p and p != "."]
                if len(parts) < 3 or parts[-3] != "phot" or parts[-2] != "I" or not parts[-1].endswith(".dat"):
                    continue
                star_id = parts[-1][:-4]
                if star_id not in selected or star_id in seen:
                    continue
                seen.add(star_id)
                fh = tf.extractfile(member)
                if fh is None:
                    continue
                t_arr, m_arr, _ = verify.parse_lc_stream(fh)
                if t_arr.size < 200:
                    continue
                order = np.argsort(t_arr, kind="mergesort")
                t_ord = t_arr[order]
                t_c = t_ord - np.median(t_arr)
                y = 10.0 ** (-0.4 * (m_arr[order] - np.median(m_arr))) - 1.0
                z = np.log1p(y)
                _, _, _, f1, f2 = selected[star_id]
                p1, p2 = 2.0 * np.pi * f1 * t_c, 2.0 * np.pi * f2 * t_c
                x = verify.build_design(t_c, p1, p2)
                if int(np.linalg.matrix_rank(x)) < verify.FULL_COLS:
                    continue
                pinv = np.linalg.pinv(x)
                beta_flux = pinv @ y
                d_flux = float(rotate_d(beta_flux, ref_b1, ref_b2, ref_norm_sq))
                if star_id not in expected_d[field] or abs(d_flux - expected_d[field][star_id]) > 1e-6:
                    raise AssertionError(f"{field}/{star_id} D mismatch against per_star.csv")

                eligible += 1
                flux_pos += int(d_flux > 0.0)
                log_pos += int(float(rotate_d(pinv @ z, ref_b1, ref_b2, ref_norm_sq)) > 0.0)

                x18 = x[:, :BASE_COLS]
                b18 = np.linalg.lstsq(x18, np.column_stack((y, z)), rcond=None)[0]
                y_nf = x18 @ b18[:, 0]
                y_nl = np.expm1(x18 @ b18[:, 1])
                ph1 = math.atan2(float(beta_flux[3]), float(beta_flux[2]))
                ph2 = math.atan2(float(beta_flux[15]), float(beta_flux[14]))
                odd = (ref_b1 * np.sin(p1 - ph1) + ref_b2 * np.sin(2.0 * (p1 - ph1))) * np.cos(p2 - ph2)
                b_proj = pinv @ np.column_stack((y_nf, y_nl, odd))
                b_nf, b_nl, b_odd = b_proj[:, 0:1], b_proj[:, 1:2], b_proj[:, 2:3]

                resid = y - x @ beta_flux
                _, inv = np.unique(np.floor(t_ord).astype(np.int64), return_inverse=True)
                signs = np.where(rng.integers(0, 2, size=(int(inv.max()) + 1, N_TRIALS)), 1.0, -1.0)
                r_mat = signs[inv]
                r_mat *= resid[:, None]
                d_beta = pinv @ r_mat

                nf_pos += rotate_d(b_nf + d_beta, ref_b1, ref_b2, ref_norm_sq) > 0.0
                nl_pos += rotate_d(b_nl + d_beta, ref_b1, ref_b2, ref_norm_sq) > 0.0
                inj_pos += rotate_d(b_nf + b_odd + d_beta, ref_b1, ref_b2, ref_norm_sq) > 0.0
                rev_neg += rotate_d(b_nf - b_odd + d_beta, ref_b1, ref_b2, ref_norm_sq) < 0.0

        if eligible != len(expected_d[field]):
            raise AssertionError(f"{field} eligible mismatch: {eligible} vs {len(expected_d[field])}")

        nf_s, nl_s = dist_stats(nf_pos), dist_stats(nl_pos)
        ip_s, rn_s = dist_stats(inj_pos), dist_stats(rev_neg)
        fields_out[field] = {
            "eligible": eligible,
            "flux_positive": flux_pos,
            "log_positive": log_pos,
            "null_flux_positive": nf_s,
            "null_log_positive": nl_s,
            "injected_positive": ip_s,
            "reversed_negative": rn_s,
        }
        print(
            f"Controls {field}: eligible={eligible} flux_pos={flux_pos} log_pos={log_pos} | "
            f"null_flux={nf_s['mean']:.1f}[{nf_s['min']},{nf_s['max']}] "
            f"null_log={nl_s['mean']:.1f}[{nl_s['min']},{nl_s['max']}] "
            f"inj_pos={ip_s['mean']:.1f}[{ip_s['min']},{ip_s['max']}] "
            f"rev_neg={rn_s['mean']:.1f}[{rn_s['min']},{rn_s['max']}]"
        )

    payload = {"seed": SEED, "n_trials": N_TRIALS, "fields": fields_out}
    with (out_path / "controls.json").open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, allow_nan=False)
        fh.write("\n")
    return payload
