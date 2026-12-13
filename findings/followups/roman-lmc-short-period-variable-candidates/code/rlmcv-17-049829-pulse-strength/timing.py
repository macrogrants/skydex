#!/usr/bin/env python3
"""Independent exploratory timing check for RLMCV 17-049829.

Fits fixed-phase-bin and free continuous fast-amplitude models per series/epoch
using only fixed frequencies f1, f2. Controls are studied elsewhere.
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import numpy as np
from scipy import linalg, stats

SERIES = (("train", "train.csv", "flux"), ("test", "test.csv", "flux"), ("photometry", "photometry.csv", "flux_simul_target"))
EPOCHS, BINS, ORDERS, N_GRID = ("A", "B"), ((-0.5, -0.25), (-0.25, 0.0), (0.0, 0.25), (0.25, 0.5)), (1, 2, 3, 4), 16384

def wrap_phase(x):
    w = (np.asarray(x, dtype=float) + 0.5) % 1.0 - 0.5
    return np.where(w >= 0.5, w - 1.0, w)

def harmonics(angle: np.ndarray, order: int) -> list[np.ndarray]:
    return [fn(k * angle) for k in range(1, order + 1) for fn in (np.cos, np.sin)]

def load_frozen(path: Path) -> tuple[str, float, float]:
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("frozen.csv is empty")
    row = next((r for r in rows if "17-049829" in r.get("id", "")), rows[0])
    return row.get("id", "").strip(), float(row["f1"]), float(row["f2"])

def load_series(path: Path, flux_col: str, epoch: str, target_id: str = "") -> tuple[np.ndarray, np.ndarray]:
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if target_id and rows:
        id_col = "id" if "id" in rows[0] else "target_id"
        rows = [r for r in rows if r.get(id_col, "").strip() == target_id] or rows
    pairs = []
    for r in rows:
        if r.get("epoch", "").strip().upper() != epoch:
            continue
        try:
            tv, fv = float(r["t_days"]), float(r[flux_col])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(tv) and math.isfinite(fv):
            pairs.append((tv, fv))
    if not pairs:
        raise ValueError(f"No valid rows for epoch {epoch} in {path.name}")
    arr = np.asarray(pairs, dtype=float)
    arr = arr[np.argsort(arr[:, 0], kind="mergesort")]
    med = float(np.median(arr[:, 1]))
    if med == 0.0:
        raise ValueError(f"Zero median flux for epoch {epoch} in {path.name}")
    return arr[:, 0], arr[:, 1] / med - 1.0

def common_basis(t: np.ndarray, f1: float, f2: float) -> np.ndarray:
    span = float(np.ptp(t))
    slope = 2.0 * (t - 0.5 * (t.min() + t.max())) / span if span > 0.0 else np.zeros_like(t)
    wf2 = 4.0 * np.pi * f2 * t
    return np.column_stack([np.ones_like(t), slope, *harmonics(2.0 * np.pi * f1 * t, 6), np.cos(wf2), np.sin(wf2)])

def ols_svd(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    U, s, Vt = linalg.svd(X, full_matrices=False)
    tol = max(X.shape) * np.finfo(float).eps * s[0] if (s.size and s[0] > 0.0) else 0.0
    P = (Vt.T * np.where(s > tol, 1.0 / s, 0.0)) @ U.T
    beta = P @ y
    cond = float(s[0] / s[-1]) if (s.size and s[-1] > 0.0) else float("inf")
    return beta, y - X @ beta, P, cond

def fit_baseline_phase(t: np.ndarray, y: np.ndarray, f1: float, f2: float) -> tuple[float, np.ndarray]:
    wf = 2.0 * np.pi * f2 * t
    beta, _, _, _ = ols_svd(np.column_stack([common_basis(t, f1, f2), np.cos(wf), np.sin(wf)]), y)
    alpha = float(np.arctan2(-beta[3], beta[2]))
    return alpha, wrap_phase(f1 * t + alpha / (2.0 * np.pi))

def build_binned_design(t: np.ndarray, f1: float, f2: float, phi: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    bidx = np.clip(np.floor((phi + 0.5) / 0.25).astype(int), 0, 3)
    cf, sf = np.cos(2.0 * np.pi * f2 * t), np.sin(2.0 * np.pi * f2 * t)
    bcols = [v for b in range(4) for m in ((bidx == b).astype(float),) for v in (m * cf, m * sf)]
    return np.column_stack([common_basis(t, f1, f2), *bcols]), bidx

def build_continuous_design(t: np.ndarray, f1: float, f2: float, order: int) -> np.ndarray:
    ws, wf = 2.0 * np.pi * f1 * t, 2.0 * np.pi * f2 * t
    M = np.column_stack([np.ones_like(t), *harmonics(ws, order)])
    return np.column_stack([common_basis(t, f1, f2), M * np.cos(wf)[:, None], M * np.sin(wf)[:, None]])

def mod_grid_basis(order: int, n_grid: int = N_GRID) -> tuple[np.ndarray, np.ndarray]:
    psi = 2.0 * np.pi * np.arange(n_grid, dtype=float) / n_grid
    return psi, np.vstack([np.ones(n_grid), *harmonics(psi, order)])

def eval_continuous(beta: np.ndarray, order: int, f1: float, psi: np.ndarray, E: np.ndarray):
    m = 1 + 2 * order
    alpha = np.arctan2(-beta[3], beta[2])
    ac, as_ = beta[16 : 16 + m].T @ E, beta[16 + m : 16 + 2 * m].T @ E
    amp_sq = ac * ac + as_ * as_
    phi_peak = wrap_phase((psi[np.argmax(amp_sq, axis=-1)] + alpha) / (2.0 * np.pi))
    return np.sqrt(np.max(amp_sq, axis=-1)), np.sqrt(np.min(amp_sq, axis=-1)), phi_peak, -phi_peak * (1440.0 / f1), alpha

def group_proj(P: np.ndarray, resid: np.ndarray, block_size: int) -> np.ndarray:
    pr = P * resid[None, :]
    return np.column_stack([pr[:, i : i + block_size].sum(axis=1) for i in range(0, resid.size, block_size)])

def wild_bootstrap(beta_bin, r_bin, P_bin, beta_c2, r_c2, P_c2, lead0, psi, E2, f1, draws, block_size, chunk_size, rng):
    G_bin, G_c2 = group_proj(P_bin, r_bin, block_size), group_proj(P_c2, r_c2, block_size)
    n_groups, p1_min = G_bin.shape[1], 1440.0 / f1
    contrasts, leads = np.empty(draws), np.empty(draws)
    for start in range(0, draws, chunk_size):
        sz = min(chunk_size, draws - start)
        W = 2.0 * rng.integers(0, 2, size=(n_groups, sz)) - 1.0
        b_bin = beta_bin[:, None] + G_bin @ W
        amps = np.hypot(b_bin[16::2], b_bin[17::2])
        contrasts[start : start + sz] = amps[1] - (amps[0] + amps[2] + amps[3]) / 3.0
        _, _, _, lead_raw, _ = eval_continuous(beta_c2[:, None] + G_c2 @ W, 2, f1, psi, E2)
        leads[start : start + sz] = lead0 + wrap_phase((lead_raw - lead0) / p1_min) * p1_min
    return np.quantile(contrasts, [0.025, 0.975]), np.quantile(leads, [0.025, 0.975]), n_groups

def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.8g}" if isinstance(v, float) else v) for k, v in r.items()})

def analyze(data_dir: Path, out_dir: Path, draws: int = 2048, block_size: int = 12, seed: int = 20261213, chunk_size: int = 128):
    target_id, f1, f2 = load_frozen(data_dir / "frozen.csv")
    grids = {k: mod_grid_basis(k) for k in ORDERS}
    bin_rows, cont_rows, boot_rows = [], [], []
    for ci, (series, fname, fcol) in enumerate(SERIES):
        for ei, epoch in enumerate(EPOCHS):
            t, y = load_series(data_dir / fname, fcol, epoch, target_id)
            alpha0, phi = fit_baseline_phase(t, y, f1, f2)
            X_bin, bidx = build_binned_design(t, f1, f2, phi)
            b_bin, r_bin, P_bin, cond_bin = ols_svd(X_bin, y)
            amps, fphases = np.hypot(b_bin[16::2], b_bin[17::2]), np.arctan2(-b_bin[17::2], b_bin[16::2])
            ranks = stats.rankdata(-amps, method="min").astype(int)
            for b, (lo, hi) in enumerate(BINS):
                bin_rows.append(dict(
                    series=series, epoch=epoch, n_total=t.size, cond=cond_bin, slow_phase_rad=alpha0,
                    bin_idx=b, bin_lo=lo, bin_hi=hi, n_bin=int(np.sum(bidx == b)),
                    amp=float(amps[b]), amp_rank=int(ranks[b]), fast_phase_rad=float(fphases[b]),
                ))
            c2 = None
            for k in ORDERS:
                b_c, r_c, P_c, cond_c = ols_svd(build_continuous_design(t, f1, f2, k), y)
                psi, E = grids[k]
                amax, amin, ppeak, lmin, ac = eval_continuous(b_c, k, f1, psi, E)
                cont_rows.append(dict(
                    series=series, epoch=epoch, order=k, n_total=t.size, cond=cond_c, slow_phase_rad=float(ac),
                    amp_max=float(amax), amp_min=float(amin), peak_phase_cycles=float(ppeak), lead_min=float(lmin),
                ))
                if k == 2:
                    c2 = (b_c, r_c, P_c, float(lmin), psi, E)
            rng = np.random.default_rng(seed + ci * 10 + ei)
            c_ci, l_ci, n_grp = wild_bootstrap(b_bin, r_bin, P_bin, *c2, f1, draws, block_size, chunk_size, rng)
            boot_rows.append(dict(
                series=series, epoch=epoch, n_total=t.size, n_groups=n_grp, draws=draws,
                primary_contrast=float(amps[1] - (amps[0] + amps[2] + amps[3]) / 3.0),
                contrast_q025=float(c_ci[0]), contrast_q975=float(c_ci[1]),
                order2_lead_min=c2[3], lead_q025_min=float(l_ci[0]), lead_q975_min=float(l_ci[1]),
            ))
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in (("bins.csv", bin_rows), ("continuous.csv", cont_rows), ("bootstrap.csv", boot_rows)):
        write_csv(out_dir / name, rows)
    return bin_rows, cont_rows, boot_rows

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Exploratory timing check for RLMCV 17-049829.")
    ap.add_argument("--data-dir", type=Path, default=Path(__file__).parent)
    ap.add_argument("--out-dir", type=Path, default=Path("results"))
    ap.add_argument("--draws", type=int, default=2048)
    ap.add_argument("--block-size", type=int, default=12)
    ap.add_argument("--seed", type=int, default=20261213)
    ap.add_argument("--chunk-size", type=int, default=128)
    args = ap.parse_args(argv)
    bin_rows, cont_rows, boot_rows = analyze(args.data_dir, args.out_dir, args.draws, args.block_size, args.seed, args.chunk_size)
    print("Caveat: exploratory fixed-frequency timing check; controls are studied elsewhere.")
    print("Outputs: bins.csv, continuous.csv, bootstrap.csv")
    for br in boot_rows:
        s, e = br["series"], br["epoch"]
        b_amps = ",".join(f"{r['amp']:.4g}" for r in bin_rows if r["series"] == s and r["epoch"] == e)
        c_leads = " ".join(f"k{r['order']}:{r['lead_min']:+.1f}m" for r in cont_rows if r["series"] == s and r["epoch"] == e)
        print(f"{s:10s} {e} n={br['n_total']:4d} bins=[{b_amps}] contrast={br['primary_contrast']:+.4g}[{br['contrast_q025']:+.4g},{br['contrast_q975']:+.4g}] lead2={br['order2_lead_min']:+.1f}m[{br['lead_q025_min']:+.1f},{br['lead_q975_min']:+.1f}] orders=({c_leads})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
