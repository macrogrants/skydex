#!/usr/bin/env python3
"""Audit signed fast-amplitude modulation under pointing/dither and absent-catalog controls.

Standalone script (NumPy + SciPy + stdlib) reusing design-matrix and transfer
conventions from ``reproduce.py``. All nuisance models are demeaned, reduced by
SVD (keeping the intercept inside the baseline/training matrix), and fitted
independently per split with no shared coefficients across train/test/image sets.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist

from reproduce import (
    EPOCHS,
    GRID_N,
    TARGET_ID,
    baseline_matrix,
    load_csv,
    med_norm,
    train_matrix,
)

CLUSTER_DIAMETER_PX = 0.30
DF_WARN_THRESHOLD = 20
ENERGY_WARN_FRACTION = 0.25

B_VARIANTS = (
    ("cluster", "B(i): complete-linkage <=0.30px clusters + global centroid-residual x,y slopes"),
    ("mod36_block", "B(ii): (last3-1)%36 index offsets + middle/final block offsets"),
    ("block_mod36", "B(iii): (block, (last3-1)%36) pair offsets"),
)

HELD_SERIES = (
    ("catalog", "test.flux", "flux"),
    ("image", "photometry.flux_simul_target", "flux_simul_target"),
)


@dataclass(frozen=True)
class SeriesRecord:
    visit_id: str
    epoch: str
    t_days: float
    flux: float
    x: float
    y: float


@dataclass(frozen=True)
class NuisanceBasis:
    model: str
    q: np.ndarray
    raw_cols: int
    expected_rank: int
    rank: int
    n_groups: int


def parse_visit_id(visit_id: str) -> tuple[int, int]:
    """Return (block_digit, index_mod_36) from a leading-zero string visit_id."""
    if len(visit_id) < 4 or not visit_id.isdigit():
        raise ValueError(f"Expected digit string of length >= 4 for visit_id, got {visit_id!r}")
    block = int(visit_id[-4])
    idx36 = (int(visit_id[-3:]) - 1) % 36
    return block, idx36


def load_absent_ids(path: Path) -> set[str]:
    if not path.exists():
        raise FileNotFoundError(f"Missing absent visit_id file: {path.name}")
    ids: set[str] = set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        item = raw.strip()
        if not item or item.startswith("#"):
            continue
        if not item.isdigit():
            raise ValueError(f"Non-numeric visit_id in {path.name}: {item!r}")
        ids.add(item)
    return ids


def _check_unique_visits(name: str, rows: list[dict[str, str]], id_col: str) -> None:
    vids = [r["visit_id"] for r in rows]
    if len(set(vids)) != len(vids):
        raise ValueError(f"Duplicate visit_id in {name}")
    if not all(v and len(v) >= 4 and v.isdigit() and v.startswith("0") for v in vids):
        raise ValueError(f"Invalid leading-zero visit_id in {name}")
    if not all(r[id_col] == TARGET_ID for r in rows):
        raise ValueError(f"Unexpected target id in {name}")


def load_dataset(
    data_dir: Path,
) -> tuple[float, float, list[SeriesRecord], list[SeriesRecord], list[SeriesRecord], set[str]]:
    """Load frozen frequencies, train/test/photometry series (joined on visit_id), and absent IDs."""
    frozen = load_csv(data_dir / "frozen.csv")
    if len(frozen) != 1 or frozen[0]["id"] != TARGET_ID:
        raise ValueError("frozen.csv must contain one row for the target")
    f1, f2 = float(frozen[0]["f1"]), float(frozen[0]["f2"])

    train_rows = load_csv(data_dir / "train.csv")
    test_rows = load_csv(data_dir / "test.csv")
    photo_rows = load_csv(data_dir / "photometry.csv")

    _check_unique_visits("train.csv", train_rows, "id")
    _check_unique_visits("test.csv", test_rows, "id")
    _check_unique_visits("photometry.csv", photo_rows, "target_id")

    train_vids = {r["visit_id"] for r in train_rows}
    test_vids = {r["visit_id"] for r in test_rows}
    if train_vids & test_vids:
        raise ValueError("train.csv and test.csv visit_ids overlap")

    test_by_vid = {r["visit_id"]: r for r in test_rows}
    photo_by_vid = {r["visit_id"]: r for r in photo_rows}
    if set(test_by_vid) != set(photo_by_vid):
        raise ValueError("test.csv and photometry.csv visit_id sets differ")

    train_records = [
        SeriesRecord(
            visit_id=r["visit_id"],
            epoch=r["epoch"],
            t_days=float(r["t_days"]),
            flux=float(r["flux"]),
            x=float(r["x"]),
            y=float(r["y"]),
        )
        for r in train_rows
    ]
    test_records = [
        SeriesRecord(
            visit_id=r["visit_id"],
            epoch=r["epoch"],
            t_days=float(r["t_days"]),
            flux=float(r["flux"]),
            x=float(r["x"]),
            y=float(r["y"]),
        )
        for r in test_rows
    ]

    photo_records: list[SeriesRecord] = []
    for r in photo_rows:
        vid = r["visit_id"]
        tr = test_by_vid[vid]
        if r["epoch"] != tr["epoch"] or abs(float(r["t_days"]) - float(tr["t_days"])) > 1e-12:
            raise ValueError(f"test.csv and photometry.csv mismatch on visit_id {vid}")
        photo_records.append(
            SeriesRecord(
                visit_id=vid,
                epoch=r["epoch"],
                t_days=float(r["t_days"]),
                flux=float(r["flux_simul_target"]),
                x=float(tr["x"]),
                y=float(tr["y"]),
            )
        )

    absent_ids = load_absent_ids(data_dir / "absent.txt")
    return f1, f2, train_records, test_records, photo_records, absent_ids


def orthonormalize_nuisance(raw: np.ndarray, model: str, expected_rank: int, n_groups: int) -> NuisanceBasis:
    """Demean nuisance columns and extract an orthonormal column basis via SVD.

    Demeaning guarantees every retained nuisance basis vector is orthogonal to
    the constant vector, keeping the intercept inside the baseline/training matrix.
    """
    n = raw.shape[0]
    raw_cols = raw.shape[1]
    if raw_cols == 0:
        return NuisanceBasis(
            model=model,
            q=np.zeros((n, 0), dtype=float),
            raw_cols=0,
            expected_rank=0,
            rank=0,
            n_groups=n_groups,
        )
    centered = raw - np.mean(raw, axis=0, keepdims=True)
    u, s, _ = np.linalg.svd(centered, full_matrices=False)
    if s.size == 0 or s[0] == 0.0:
        return NuisanceBasis(
            model=model,
            q=np.zeros((n, 0), dtype=float),
            raw_cols=raw_cols,
            expected_rank=expected_rank,
            rank=0,
            n_groups=n_groups,
        )
    tol = max(centered.shape) * np.finfo(float).eps * s[0]
    rank = int(np.sum(s > tol))
    return NuisanceBasis(
        model=model,
        q=u[:, :rank],
        raw_cols=raw_cols,
        expected_rank=expected_rank,
        rank=rank,
        n_groups=n_groups,
    )


def build_nuisance_basis(
    records: list[SeriesRecord],
    epoch: str,
    b_variant: str | None,
    cluster_diameter_px: float = CLUSTER_DIAMETER_PX,
) -> NuisanceBasis:
    """Construct the split-local demeaned, SVD-reduced nuisance basis."""
    n = len(records)
    if n == 0:
        raise ValueError(f"Empty record list for epoch {epoch}")
    if b_variant is None:
        return NuisanceBasis(
            model="none",
            q=np.zeros((n, 0), dtype=float),
            raw_cols=0,
            expected_rank=0,
            rank=0,
            n_groups=0,
        )

    x = np.array([r.x for r in records], dtype=float)
    y = np.array([r.y for r in records], dtype=float)

    if epoch == "A":
        # Intrapixel harmonics in raw pixels (fractional phase preserves float precision) + centered x, y
        fx = x - np.floor(x)
        fy = y - np.floor(y)
        two_pi = 2.0 * np.pi
        raw = np.column_stack(
            [
                np.cos(two_pi * fx),
                np.sin(two_pi * fx),
                np.cos(two_pi * fy),
                np.sin(two_pi * fy),
                np.cos(two_pi * (fx + fy)),
                np.sin(two_pi * (fx + fy)),
                np.cos(two_pi * (fx - fy)),
                np.sin(two_pi * (fx - fy)),
                x - np.mean(x),
                y - np.mean(y),
            ]
        )
        return orthonormalize_nuisance(raw, model="A_intrapixel_xy", expected_rank=10, n_groups=0)

    if epoch != "B":
        raise ValueError(f"Unsupported epoch: {epoch!r}")

    if b_variant == "cluster":
        coords = np.column_stack([x, y])
        if n == 1:
            labels = np.array([1], dtype=int)
        else:
            dists = pdist(coords, metric="euclidean")
            link = linkage(dists, method="complete")
            labels = fcluster(link, t=cluster_diameter_px, criterion="distance")
        uniq = np.unique(labels)
        dx = np.empty_like(x)
        dy = np.empty_like(y)
        ind_cols = []
        for cid in uniq:
            mask = labels == cid
            ind_cols.append(mask.astype(float))
            dx[mask] = x[mask] - np.mean(x[mask])
            dy[mask] = y[mask] - np.mean(y[mask])
        raw = np.column_stack(ind_cols + [dx, dy])
        expected_rank = (len(uniq) - 1) + 2
        return orthonormalize_nuisance(
            raw,
            model=f"B_cluster_{cluster_diameter_px:.2f}px_xy",
            expected_rank=expected_rank,
            n_groups=int(len(uniq)),
        )

    parsed = [parse_visit_id(r.visit_id) for r in records]
    blocks = np.array([p[0] for p in parsed], dtype=int)
    idx36 = np.array([p[1] for p in parsed], dtype=int)

    if b_variant == "mod36_block":
        uniq_idx = np.unique(idx36)
        cols = [(idx36 == idx).astype(float) for idx in uniq_idx]
        uniq_blocks = sorted(set(blocks.tolist()))
        if set(uniq_blocks).issubset({1, 2, 3}):
            # Program 1018 Epoch B blocks: 1 (first/reference), 2 (middle), 3 (final)
            block_targets = (2, 3)
        elif len(uniq_blocks) >= 3:
            block_targets = (uniq_blocks[1], uniq_blocks[-1])
        else:
            block_targets = tuple(uniq_blocks[1:])
        for blk in block_targets:
            cols.append((blocks == blk).astype(float))
        raw = np.column_stack(cols)
        expected_rank = (len(uniq_idx) - 1) + len(block_targets)
        return orthonormalize_nuisance(
            raw,
            model="B_mod36_plus_2blocks",
            expected_rank=expected_rank,
            n_groups=int(len(uniq_idx)),
        )

    if b_variant == "block_mod36":
        uniq_pairs = sorted(set(parsed))
        cols = [np.array([1.0 if p == pair else 0.0 for p in parsed], dtype=float) for pair in uniq_pairs]
        raw = np.column_stack(cols)
        expected_rank = max(len(uniq_pairs) - 1, 0)
        return orthonormalize_nuisance(
            raw,
            model="B_block_mod36_pairs",
            expected_rank=expected_rank,
            n_groups=int(len(uniq_pairs)),
        )

    raise ValueError(f"Unknown B nuisance variant: {b_variant!r}")


def residualize_against(q: np.ndarray, arr: np.ndarray) -> np.ndarray:
    """Project columns (or 1-D vector) off orthonormal basis q."""
    if q.shape[1] == 0:
        return arr.copy()
    return arr - q @ (q.T @ arr)


def _format_flags(rank_loss: bool, low_df: bool, low_energy: bool = False) -> str:
    tags = []
    if rank_loss:
        tags.append("RANK_LOSS")
    if low_df:
        tags.append(f"LOW_DF<{DF_WARN_THRESHOLD}")
    if low_energy:
        tags.append(f"LOW_ENERGY<{int(ENERGY_WARN_FRACTION * 100)}%")
    return ";".join(tags) if tags else "OK"


def fit_epoch_split(
    records: list[SeriesRecord],
    f1: float,
    f2: float,
    nuisance: NuisanceBasis,
) -> dict[str, Any]:
    """Fit 26-column training model after split-local FWL residualization against nuisance."""
    t = np.array([r.t_days for r in records], dtype=float)
    y = med_norm(np.array([r.flux for r in records], dtype=float))
    x26 = train_matrix(t, f1, f2)
    x26_res = residualize_against(nuisance.q, x26)
    y_res = residualize_against(nuisance.q, y)

    beta, _, signal_rank, _ = np.linalg.lstsq(x26_res, y_res, rcond=None)
    signal_rank = int(signal_rank)
    total_rank = nuisance.rank + signal_rank
    df = len(t) - total_rank

    z1, z2 = complex(beta[2], -beta[3]), complex(beta[14], -beta[15])
    phi1, phi2 = float(np.angle(z1)), float(np.angle(z2))
    c: dict[int, complex] = {}
    for idx, k in enumerate((1, 2)):
        off = 18 + 4 * idx
        zp = complex(beta[off], -beta[off + 1])
        zm = complex(beta[off + 2], -beta[off + 3])
        c[k] = 0.5 * (zp * np.exp(-1j * (k * phi1 + phi2)) + zm * np.exp(-1j * (k * phi1 - phi2)))

    theta = np.linspace(0.0, 2.0 * np.pi, GRID_N, endpoint=False)
    env = abs(z2) + 2.0 * np.real(c[1] * np.exp(1j * theta) + c[2] * np.exp(2j * theta))
    i_max, i_min = int(np.argmax(env)), int(np.argmin(env))
    theta_max, theta_min = float(theta[i_max]), float(theta[i_min])
    theta_signed = ((theta_max + math.pi) % (2.0 * math.pi)) - math.pi
    lead_min = -theta_signed / (2.0 * math.pi * f1) * 1440.0

    flag_rank_loss = (signal_rank < x26.shape[1]) or (nuisance.rank < nuisance.expected_rank)
    flag_low_df = df < DF_WARN_THRESHOLD

    return {
        "n": len(t),
        "nuisance_model": nuisance.model,
        "nuisance_groups": nuisance.n_groups,
        "nuisance_raw_cols": nuisance.raw_cols,
        "nuisance_expected_rank": nuisance.expected_rank,
        "nuisance_rank": nuisance.rank,
        "signal_rank": signal_rank,
        "total_rank": total_rank,
        "df": df,
        "amp1": float(abs(z1)),
        "amp2": float(abs(z2)),
        "phi1": phi1,
        "phi2": phi2,
        "c": c,
        "env_min": float(env[i_min]),
        "env_max": float(env[i_max]),
        "theta_min": theta_min,
        "theta_max": theta_max,
        "lead_min": float(lead_min),
        "flag_rank_loss": flag_rank_loss,
        "flag_low_df": flag_low_df,
        "flags": _format_flags(flag_rank_loss, flag_low_df),
    }


def eval_held_split(
    records: list[SeriesRecord],
    f1: float,
    f2: float,
    phi1: float,
    phi2: float,
    c_other: dict[int, complex],
    nuisance: NuisanceBasis,
) -> dict[str, Any]:
    """Evaluate fixed cross-epoch transfer on a held split with split-local nuisance projection."""
    t = np.array([r.t_days for r in records], dtype=float)
    y = med_norm(np.array([r.flux for r in records], dtype=float))

    theta = 2.0 * np.pi * f1 * t + phi1
    psi = 2.0 * np.pi * f2 * t + phi2
    pred = 2.0 * np.real(c_other[1] * np.exp(1j * theta) + c_other[2] * np.exp(2j * theta)) * np.cos(psi)

    x18 = baseline_matrix(t, f1, f2)
    # Baseline-only predictor energy (without nuisance) on the same split rows
    p_perp_base = pred - x18 @ np.linalg.lstsq(x18, pred, rcond=None)[0]
    pred_energy_base = float(np.dot(p_perp_base, p_perp_base))

    # Residualize 18-col baseline, light curve, and predictor against split-local nuisance
    x18_res = residualize_against(nuisance.q, x18)
    y_res = residualize_against(nuisance.q, y)
    p_res = residualize_against(nuisance.q, pred)

    # Project off residualized baseline (exact combined projection off [baseline, nuisance])
    alpha_y, _, base_rank, _ = np.linalg.lstsq(x18_res, y_res, rcond=None)
    alpha_p, _, _, _ = np.linalg.lstsq(x18_res, p_res, rcond=None)
    y_perp = y_res - x18_res @ alpha_y
    p_perp = p_res - x18_res @ alpha_p

    base_rank = int(base_rank)
    total_rank = nuisance.rank + base_rank
    df = len(t) - total_rank

    rss0 = float(np.dot(y_perp, y_perp))
    rss1 = float(np.dot(y_perp - p_perp, y_perp - p_perp))
    rss_improvement = rss0 - rss1
    y_scale = max(1.0, float(np.dot(y, y)))
    if df <= 0 or rss0 <= 1e-30 * y_scale:
        rss_reduction = float("nan")
    else:
        rss_reduction = 1.0 - rss1 / rss0

    pred_energy = float(np.dot(p_perp, p_perp))
    if pred_energy_base > 0.0:
        pred_energy_frac = pred_energy / pred_energy_base
    else:
        pred_energy_frac = float("nan")

    flag_rank_loss = (base_rank < x18.shape[1]) or (nuisance.rank < nuisance.expected_rank)
    flag_low_df = df < DF_WARN_THRESHOLD
    flag_low_energy = (not math.isnan(pred_energy_frac)) and (pred_energy_frac < ENERGY_WARN_FRACTION)

    return {
        "n": len(t),
        "nuisance_model": nuisance.model,
        "nuisance_groups": nuisance.n_groups,
        "nuisance_raw_cols": nuisance.raw_cols,
        "nuisance_expected_rank": nuisance.expected_rank,
        "nuisance_rank": nuisance.rank,
        "baseline_rank": base_rank,
        "total_rank": total_rank,
        "df": df,
        "rss0": rss0,
        "rss1": rss1,
        "rss_improvement": rss_improvement,
        "rss_reduction": rss_reduction,
        "pred_energy": pred_energy,
        "pred_energy_base": pred_energy_base,
        "pred_energy_retained_pct": 100.0 * pred_energy_frac if not math.isnan(pred_energy_frac) else float("nan"),
        "flag_rank_loss": flag_rank_loss,
        "flag_low_df": flag_low_df,
        "flag_low_energy": flag_low_energy,
        "flags": _format_flags(flag_rank_loss, flag_low_df, flag_low_energy),
    }


def _filter_epoch(
    records: list[SeriesRecord],
    epoch: str,
    absent_ids: set[str],
    drop_absent: bool,
) -> tuple[list[SeriesRecord], int]:
    ep_recs = [r for r in records if r.epoch == epoch]
    if not drop_absent:
        return ep_recs, 0
    kept = [r for r in ep_recs if r.visit_id not in absent_ids]
    return kept, len(ep_recs) - len(kept)


def run_audit(
    data_dir: Path,
    cluster_diameter_px: float = CLUSTER_DIAMETER_PX,
) -> dict[str, Any]:
    """Run all four audit stages across all three Epoch B nuisance variants."""
    f1, f2, train_recs, test_recs, photo_recs, absent_ids = load_dataset(data_dir)

    configs: list[tuple[str, str, bool, str | None]] = [
        ("nominal", "1_nominal", False, None),
        ("drop_absent", "2_drop_absent", True, None),
    ]
    for b_key, _ in B_VARIANTS:
        configs.append((f"nuisance__{b_key}", "3_nuisance", False, b_key))
    for b_key, _ in B_VARIANTS:
        configs.append((f"drop_absent_nuisance__{b_key}", "4_drop_absent_nuisance", True, b_key))

    train_table: list[dict[str, Any]] = []
    held_table: list[dict[str, Any]] = []

    series_map = {"catalog": test_recs, "image": photo_recs}

    for config_name, scenario, drop_absent, b_variant in configs:
        fits: dict[str, dict[str, Any]] = {}
        for ep in EPOCHS:
            sub, n_dropped = _filter_epoch(train_recs, ep, absent_ids, drop_absent)
            nuis = build_nuisance_basis(sub, ep, b_variant, cluster_diameter_px=cluster_diameter_px)
            fit = fit_epoch_split(sub, f1, f2, nuis)
            fits[ep] = fit
            train_table.append(
                {
                    "config": config_name,
                    "scenario": scenario,
                    "drop_absent": drop_absent,
                    "b_variant": b_variant or "none",
                    "epoch": ep,
                    "nuisance_model": fit["nuisance_model"],
                    "n": fit["n"],
                    "n_dropped": n_dropped,
                    "nuisance_groups": fit["nuisance_groups"],
                    "nuisance_raw_cols": fit["nuisance_raw_cols"],
                    "nuisance_expected_rank": fit["nuisance_expected_rank"],
                    "nuisance_rank": fit["nuisance_rank"],
                    "signal_rank": fit["signal_rank"],
                    "total_rank": fit["total_rank"],
                    "df": fit["df"],
                    "amp1": fit["amp1"],
                    "amp2": fit["amp2"],
                    "phi1_rad": fit["phi1"],
                    "phi2_rad": fit["phi2"],
                    "c1_re": float(fit["c"][1].real),
                    "c1_im": float(fit["c"][1].imag),
                    "c2_re": float(fit["c"][2].real),
                    "c2_im": float(fit["c"][2].imag),
                    "env_min": fit["env_min"],
                    "env_max": fit["env_max"],
                    "theta_min_rad": fit["theta_min"],
                    "theta_max_rad": fit["theta_max"],
                    "lead_min": fit["lead_min"],
                    "flag_rank_loss": fit["flag_rank_loss"],
                    "flag_low_df": fit["flag_low_df"],
                    "flags": fit["flags"],
                }
            )

        for series_key, series_label, flux_col in HELD_SERIES:
            recs = series_map[series_key]
            for ep in EPOCHS:
                other = "B" if ep == "A" else "A"
                sub, n_dropped = _filter_epoch(recs, ep, absent_ids, drop_absent)
                nuis = build_nuisance_basis(sub, ep, b_variant, cluster_diameter_px=cluster_diameter_px)
                ev = eval_held_split(
                    sub,
                    f1,
                    f2,
                    phi1=fits[ep]["phi1"],
                    phi2=fits[ep]["phi2"],
                    c_other=fits[other]["c"],
                    nuisance=nuis,
                )
                held_table.append(
                    {
                        "config": config_name,
                        "scenario": scenario,
                        "drop_absent": drop_absent,
                        "b_variant": b_variant or "none",
                        "series": series_key,
                        "series_label": series_label,
                        "flux_col": flux_col,
                        "epoch": ep,
                        "direction": f"{other}->{ep}",
                        "nuisance_model": ev["nuisance_model"],
                        "n": ev["n"],
                        "n_dropped": n_dropped,
                        "nuisance_groups": ev["nuisance_groups"],
                        "nuisance_raw_cols": ev["nuisance_raw_cols"],
                        "nuisance_expected_rank": ev["nuisance_expected_rank"],
                        "nuisance_rank": ev["nuisance_rank"],
                        "baseline_rank": ev["baseline_rank"],
                        "total_rank": ev["total_rank"],
                        "df": ev["df"],
                        "rss0": ev["rss0"],
                        "rss1": ev["rss1"],
                        "rss_improvement": ev["rss_improvement"],
                        "rss_reduction": ev["rss_reduction"],
                        "pred_energy": ev["pred_energy"],
                        "pred_energy_base": ev["pred_energy_base"],
                        "pred_energy_retained_pct": ev["pred_energy_retained_pct"],
                        "flag_rank_loss": ev["flag_rank_loss"],
                        "flag_low_df": ev["flag_low_df"],
                        "flag_low_energy": ev["flag_low_energy"],
                        "flags": ev["flags"],
                    }
                )

    absent_counts = {
        "absent_file_count": len(absent_ids),
        "train_A": sum(1 for r in train_recs if r.epoch == "A" and r.visit_id in absent_ids),
        "train_B": sum(1 for r in train_recs if r.epoch == "B" and r.visit_id in absent_ids),
        "test_A": sum(1 for r in test_recs if r.epoch == "A" and r.visit_id in absent_ids),
        "test_B": sum(1 for r in test_recs if r.epoch == "B" and r.visit_id in absent_ids),
        "photometry_A": sum(1 for r in photo_recs if r.epoch == "A" and r.visit_id in absent_ids),
        "photometry_B": sum(1 for r in photo_recs if r.epoch == "B" and r.visit_id in absent_ids),
    }

    return {
        "target_id": TARGET_ID,
        "f1": f1,
        "f2": f2,
        "cluster_diameter_px": cluster_diameter_px,
        "df_warn_threshold": DF_WARN_THRESHOLD,
        "energy_warn_fraction": ENERGY_WARN_FRACTION,
        "absent_counts": absent_counts,
        "absent_note": (
            "Visit IDs in absent.txt were missed by the program 1018 L2 footprint query; "
            "dropping them is an archive-completeness sensitivity check, not a claim that exposures are bad."
        ),
        "b_variants": dict(B_VARIANTS),
        "train_rows": train_table,
        "held_rows": held_table,
    }


def _fmt_float(val: float, fmt: str) -> str:
    return "nan" if math.isnan(val) else format(val, fmt)


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def render_markdown(results: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# Pointing and Dither Audit: {results['target_id']}",
        "",
        f"- Fixed frequencies: `f1 = {results['f1']:.12f} c/d`, `f2 = {results['f2']:.12f} c/d`",
        f"- Complete-linkage cluster diameter (B variant i): `{results['cluster_diameter_px']:.2f} px`",
        f"- Flag thresholds: rank loss, residual `df < {results['df_warn_threshold']}`, "
        f"or projected predictor energy retained `< {int(results['energy_warn_fraction'] * 100)}%` of no-nuisance baseline",
        f"- Absent visit IDs listed: `{results['absent_counts']['absent_file_count']}` "
        f"(train A={results['absent_counts']['train_A']}, train B={results['absent_counts']['train_B']}, "
        f"test/photo A={results['absent_counts']['test_A']}, test/photo B={results['absent_counts']['test_B']})",
        f"- Caveat: {results['absent_note']}",
        "- All three Epoch B nuisance variants are reported without selecting a best variant.",
        "",
        "## Training 26-Column Fits (Split-Local Residualization)",
        "",
        "| Config | Epoch | Nuisance | n | Drop | Rank (nuis+sig) | df | |z2| | Lead (min) | Flags |",
        "| --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: | --- |",
    ]
    for r in results["train_rows"]:
        rank_str = f"{r['total_rank']} ({r['nuisance_rank']}+{r['signal_rank']})"
        lines.append(
            f"| {r['config']} | {r['epoch']} | {r['nuisance_model']} | {r['n']} | {r['n_dropped']} | "
            f"{rank_str} | {r['df']} | {_fmt_float(r['amp2'], '.6f')} | {_fmt_float(r['lead_min'], '+.3f')} | {r['flags']} |"
        )

    for series_key, series_label, _ in HELD_SERIES:
        title = "Held Catalog (`test.flux`)" if series_key == "catalog" else "Held Image (`photometry.flux_simul_target`)"
        lines.extend(
            [
                "",
                f"## {title}",
                "",
                "| Config | Epoch (Dir) | Nuisance | n | Drop | Rank (nuis+base) | df | RSS0 | RSS1 | RSS Reduction | Pred Energy Retained | Flags |",
                "| --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |",
            ]
        )
        for r in results["held_rows"]:
            if r["series"] != series_key:
                continue
            rank_str = f"{r['total_rank']} ({r['nuisance_rank']}+{r['baseline_rank']})"
            red_str = (
                "nan"
                if math.isnan(r["rss_reduction"])
                else f"{r['rss_reduction']:+.6f} ({100.0 * r['rss_reduction']:+.2f}%)"
            )
            en_str = (
                "nan"
                if math.isnan(r["pred_energy_retained_pct"])
                else f"{r['pred_energy_retained_pct']:.2f}%"
            )
            lines.append(
                f"| {r['config']} | {r['epoch']} ({r['direction']}) | {r['nuisance_model']} | "
                f"{r['n']} | {r['n_dropped']} | {rank_str} | {r['df']} | "
                f"{_fmt_float(r['rss0'], '.6e')} | {_fmt_float(r['rss1'], '.6e')} | "
                f"{red_str} | {en_str} | {r['flags']} |"
            )

    flagged = [
        ("train", r["config"], r["epoch"], r["flags"])
        for r in results["train_rows"]
        if r["flags"] != "OK"
    ] + [
        (r["series"], r["config"], r["epoch"], r["flags"])
        for r in results["held_rows"]
        if r["flags"] != "OK"
    ]
    lines.extend(["", "## Diagnostic Flags", ""])
    if not flagged:
        lines.append("- None triggered.")
    else:
        for split, cfg, ep, flg in flagged:
            lines.append(f"- `{split}` | `{cfg}` | Epoch `{ep}`: `{flg}`")
    lines.append("")
    return "\n".join(lines)


def _json_sanitize(obj: Any) -> Any:
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {k: _json_sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_sanitize(v) for v in obj]
    return obj


def write_outputs(results: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    train_csv = out_dir / "training_summary.csv"
    held_csv = out_dir / "held_summary.csv"
    summary_md = out_dir / "summary.md"
    summary_json = out_dir / "summary.json"

    _write_csv(train_csv, results["train_rows"])
    _write_csv(held_csv, results["held_rows"])
    summary_md.write_text(render_markdown(results), encoding="utf-8")
    summary_json.write_text(
        json.dumps(_json_sanitize(results), indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return {
        "training_summary": train_csv,
        "held_summary": held_csv,
        "summary_md": summary_md,
        "summary_json": summary_json,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit signed fast-amplitude modulation under pointing/dither and absent-catalog controls."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory containing frozen.csv, train.csv, test.csv, photometry.csv, and absent.txt.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("results"),
        help="Output directory for concise CSV/Markdown/JSON summary tables.",
    )
    parser.add_argument(
        "--cluster-diameter",
        type=float,
        default=CLUSTER_DIAMETER_PX,
        help="Complete-linkage position cluster diameter in pixels for Epoch B variant (i) (default: 0.30).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    results = run_audit(args.data_dir, cluster_diameter_px=args.cluster_diameter)
    paths = write_outputs(results, args.out_dir)
    print(render_markdown(results))
    written = ", ".join(p.name for p in paths.values())
    print(f"Wrote tables to {args.out_dir}: {written}")


if __name__ == "__main__":
    main()
