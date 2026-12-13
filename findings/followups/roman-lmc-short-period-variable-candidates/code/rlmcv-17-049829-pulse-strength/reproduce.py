#!/usr/bin/env python3
"""Standalone reproducibility check for RLMCV 17-049829 (NumPy + stdlib only)."""

import csv
import math
from pathlib import Path
import numpy as np

TARGET_ID = "RLMCV 17-049829"
F_EARLY = 17.846816338448633
GRID_N = 100000
EPOCHS = ("A", "B")


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def med_norm(values: np.ndarray) -> np.ndarray:
    med = float(np.median(values))
    if med == 0.0:
        raise ValueError("Zero median flux encountered")
    return values / med - 1.0


def baseline_matrix(t: np.ndarray, f1: float, f2: float) -> np.ndarray:
    w = 2.0 * np.pi * t
    cols = [np.ones_like(t), t - np.mean(t)]
    for m in range(1, 7):
        cols.extend((np.cos(m * f1 * w), np.sin(m * f1 * w)))
    for n in range(1, 3):
        cols.extend((np.cos(n * f2 * w), np.sin(n * f2 * w)))
    return np.column_stack(cols)


def train_matrix(t: np.ndarray, f1: float, f2: float) -> np.ndarray:
    w = 2.0 * np.pi * t
    cols = [baseline_matrix(t, f1, f2)]
    for k in (1, 2):
        for s in (1, -1):
            ang = (k * f1 + s * f2) * w
            cols.extend((np.cos(ang)[:, None], np.sin(ang)[:, None]))
    return np.hstack(cols)


def fit_epoch(t: np.ndarray, y: np.ndarray, f1: float, f2: float) -> dict:
    x_mat = train_matrix(t, f1, f2)
    beta, _, rank, _ = np.linalg.lstsq(x_mat, y, rcond=None)
    if rank < x_mat.shape[1]:
        raise ValueError(f"Rank-deficient training matrix: {rank}/{x_mat.shape[1]}")
    z1, z2 = complex(beta[2], -beta[3]), complex(beta[14], -beta[15])
    phi1, phi2 = float(np.angle(z1)), float(np.angle(z2))
    c = {}
    for idx, k in enumerate((1, 2)):
        off = 18 + 4 * idx
        zp, zm = complex(beta[off], -beta[off + 1]), complex(beta[off + 2], -beta[off + 3])
        c[k] = 0.5 * (zp * np.exp(-1j * (k * phi1 + phi2)) + zm * np.exp(-1j * (k * phi1 - phi2)))
    theta = np.linspace(0.0, 2.0 * np.pi, GRID_N, endpoint=False)
    env = abs(z2) + 2.0 * np.real(c[1] * np.exp(1j * theta) + c[2] * np.exp(2j * theta))
    i_max, i_min = int(np.argmax(env)), int(np.argmin(env))
    theta_max, theta_min = float(theta[i_max]), float(theta[i_min])
    theta_signed = ((theta_max + math.pi) % (2.0 * math.pi)) - math.pi
    lead_min = -theta_signed / (2.0 * math.pi * f1) * 1440.0
    return {
        "n": len(t), "amp1": abs(z1), "amp2": abs(z2), "phi1": phi1, "phi2": phi2,
        "c": c, "env_max": float(env[i_max]), "env_min": float(env[i_min]),
        "theta_max": theta_max, "theta_min": theta_min, "lead_min": lead_min,
    }


def validate_inputs(frozen, train, test, photo, early) -> tuple[float, float, dict[str, str]]:
    if len(frozen) != 1 or frozen[0]["id"] != TARGET_ID:
        raise ValueError("frozen.csv must contain one row for target")
    f1, f2 = float(frozen[0]["f1"]), float(frozen[0]["f2"])
    for name, rows, id_col in (("train", train, "id"), ("test", test, "id"), ("photometry", photo, "target_id")):
        vids = [r["visit_id"] for r in rows]
        if len(set(vids)) != len(vids) or not all(v and v.isdigit() and v.startswith("0") for v in vids):
            raise ValueError(f"Unique leading-zero visit_id check failed in {name}")
        if not all(r[id_col] == TARGET_ID for r in rows):
            raise ValueError(f"Unexpected target id in {name}")
    if {r["visit_id"] for r in train} & {r["visit_id"] for r in test}:
        raise ValueError("train and test visit_ids overlap")
    counts = lambda rows: {ep: sum(r["epoch"] == ep for r in rows) for ep in EPOCHS}
    if len(train) != 558 or counts(train) != {"A": 150, "B": 408}:
        raise ValueError(f"Unexpected train counts: n={len(train)} {counts(train)}")
    if len(test) != 306 or len(photo) != 306 or counts(test) != {"A": 66, "B": 240} or counts(photo) != {"A": 66, "B": 240}:
        raise ValueError(f"Unexpected held counts: test={counts(test)}, photo={counts(photo)}")
    te_map = {r["visit_id"]: (r["epoch"], float(r["t_days"])) for r in test}
    ph_map = {r["visit_id"]: (r["epoch"], float(r["t_days"]), r["det"]) for r in photo}
    if set(te_map) != set(ph_map) or any(
        te_map[v][0] != ph_map[v][0] or abs(te_map[v][1] - ph_map[v][1]) > 1e-12 for v in te_map
    ):
        raise ValueError("test and photometry sets differ on visit_id, epoch, or t_days")
    det_by_ep = {}
    for ep in EPOCHS:
        dets = sorted({r["det"] for r in photo if r["epoch"] == ep})
        if len(dets) != 1 or not dets[0]:
            raise ValueError(f"Expected one detector in photometry epoch {ep}, got {dets}")
        det_by_ep[ep] = dets[0]
    if len(early) != 208 or len({r["visit_id"] for r in early}) != 208:
        raise ValueError("early.csv must contain 208 unique visit_id rows")
    return f1, f2, det_by_ep


def transfer_eval(rows, flux_col: str, fits: dict, f1: float, f2: float):
    per_ep, rss0_p, rss1_p = {}, 0.0, 0.0
    for ep in EPOCHS:
        other = "B" if ep == "A" else "A"
        sub = [r for r in rows if r["epoch"] == ep]
        t = np.array([float(r["t_days"]) for r in sub], dtype=float)
        y = med_norm(np.array([float(r[flux_col]) for r in sub], dtype=float))
        phi1, phi2, c = fits[ep]["phi1"], fits[ep]["phi2"], fits[other]["c"]
        theta, psi = 2.0 * np.pi * f1 * t + phi1, 2.0 * np.pi * f2 * t + phi2
        pred = 2.0 * np.real(c[1] * np.exp(1j * theta) + c[2] * np.exp(2j * theta)) * np.cos(psi)
        x18 = baseline_matrix(t, f1, f2)
        y_perp = y - x18 @ np.linalg.lstsq(x18, y, rcond=None)[0]
        p_perp = pred - x18 @ np.linalg.lstsq(x18, pred, rcond=None)[0]
        rss0 = float(np.dot(y_perp, y_perp))
        rss1 = float(np.dot(y_perp - p_perp, y_perp - p_perp))
        per_ep[ep] = (rss0, rss1, 1.0 - rss1 / rss0)
        rss0_p += rss0
        rss1_p += rss1
    return per_ep, (rss0_p, rss1_p, 1.0 - rss1_p / rss0_p)


def early_phase_check(early) -> tuple[float, float, float]:
    y = np.array([float(r["y_cal"]) for r in early], dtype=float)
    t = np.array([float(r["t_days"]) for r in early], dtype=float)
    u2 = np.array([float(r["u2_pred"]) for r in early], dtype=float)
    filts = sorted({r["filt"] for r in early})
    dets = sorted({r["det"] for r in early})
    cols = [np.array([1.0 if r["filt"] == f else 0.0 for r in early]) for f in filts]
    cols.extend(np.array([1.0 if r["det"] == d else 0.0 for r in early]) for d in dets[1:])
    w = 2.0 * np.pi * t
    for m in (1, 2, 3):
        cols.extend((np.cos(m * F_EARLY * w), np.sin(m * F_EARLY * w)))
    cols.append(u2)
    x_mat = np.column_stack(cols)
    beta, _, rank, _ = np.linalg.lstsq(x_mat, y, rcond=None)
    resid = y - x_mat @ beta
    s2 = float(np.dot(resid, resid)) / (len(y) - rank)
    se = float(math.sqrt(max(s2 * np.linalg.pinv(x_mat.T @ x_mat)[-1, -1], 0.0)))
    coef = float(beta[-1])
    return coef, se, coef / se if se > 0.0 else float("nan")


def main() -> None:
    base = Path(__file__).resolve().parent
    frozen, train, test, photo, early = (
        load_csv(base / n) for n in ("frozen.csv", "train.csv", "test.csv", "photometry.csv", "early.csv")
    )
    f1, f2, det_by_ep = validate_inputs(frozen, train, test, photo, early)
    print(f"Target: {TARGET_ID} | f1={f1:.12f} c/d | f2={f2:.12f} c/d")
    print(
        f"Data checks PASSED: train A=150 B=408 (disjoint), "
        f"held test/photometry A=66 ({det_by_ep['A']}) B=240 ({det_by_ep['B']}), early=208"
    )
    fits = {}
    print("\nTraining 26-column fits and f2 envelope vs primary phase:")
    for ep in EPOCHS:
        sub = [r for r in train if r["epoch"] == ep]
        t = np.array([float(r["t_days"]) for r in sub], dtype=float)
        y = med_norm(np.array([float(r["flux"]) for r in sub], dtype=float))
        fit = fit_epoch(t, y, f1, f2)
        fits[ep] = fit
        print(
            f"  Epoch {ep} (n={fit['n']}): |z2|={fit['amp2']:.6f}, phi1={fit['phi1']:+.6f}, phi2={fit['phi2']:+.6f} rad | "
            f"env min={fit['env_min']:.6f} (@{fit['theta_min']:.4f} rad), "
            f"max={fit['env_max']:.6f} (@{fit['theta_max']:.4f} rad) | "
            f"lead={fit['lead_min']:+.3f} min (+ leads nearest crest)"
        )
    print("\nHeld cross-epoch fixed transfer (no rescaling, no fitted phase):")
    for label, rows, col in (("test.flux", test, "flux"), ("photometry.flux_simul_target", photo, "flux_simul_target")):
        per_ep, pooled = transfer_eval(rows, col, fits, f1, f2)
        print(f"  Series: {label}")
        for ep in EPOCHS:
            r0, r1, red = per_ep[ep]
            print(f"    Epoch {ep}: RSS0={r0:.6e}, RSS1={r1:.6e}, reduction={red:+.6f}")
        print(f"    Pooled:  RSS0={pooled[0]:.6e}, RSS1={pooled[1]:.6e}, reduction={pooled[2]:+.6f}")
    coef, se, t_stat = early_phase_check(early)
    verdict = "REFUTES extrapolation (negative)" if coef < 0.0 else "non-negative"
    print(
        f"\nEarly absolute-phase check (n=208, f_slow={F_EARLY:.15f} c/d):\n"
        f"  u2_pred coef={coef:+.6f} (SE={se:.6f}, t={t_stat:+.3f}) -> {verdict}"
    )
    print(
        "\nCaveats:\n"
        "  - Exploratory analysis of an existing known variable source (RLMCV 17-049829).\n"
        "  - Inputs are derived observational photometry tables, not raw detector reductions.\n"
        "  - Prospective follow-up observations are required to test physical persistence."
    )


if __name__ == "__main__":
    main()
