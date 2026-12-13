#!/usr/bin/env python3
"""Post hoc early-series phase-refit transfer check (NumPy + stdlib only).

Context:
  Absolute early-phase transfer of the fast wave already FAILED in these data.
  This script checks whether refitting (phi1, phi2) inside the earlier series
  and transferring the two fixed signed amplitude templates from training
  epochs A and B improves fit. This is post hoc, never blind confirmation,
  and never overrides the earlier failure. No frequency or model search is run.
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
import numpy as np

import reproduce

F1_JOINT = 17.846816338448633
F2_JOINT = 23.110276071926211
BLOCK_SIZES = (6, 12, 24)
DEFAULT_RESAMPLES = 2048
DEFAULT_SEED = 20261214
SIDEBAND_MODES = ((1, 1), (1, -1), (2, 1), (2, -1))


def load_donors(data_dir: Path) -> tuple[str, float, float, dict[str, dict]]:
    frozen = reproduce.load_csv(data_dir / "frozen.csv")
    if len(frozen) != 1:
        raise ValueError(f"frozen.csv must contain exactly 1 row, got {len(frozen)}")
    target_id = frozen[0]["id"]
    f1 = float(frozen[0]["f1"])
    f2 = float(frozen[0]["f2"])
    if not (math.isfinite(f1) and math.isfinite(f2)):
        raise ValueError("Non-finite f1 or f2 in frozen.csv")

    train = reproduce.load_csv(data_dir / "train.csv")
    vids = [r["visit_id"] for r in train]
    if len(set(vids)) != len(vids):
        raise ValueError("Duplicate visit_id in train.csv")

    fits: dict[str, dict] = {}
    for ep in reproduce.EPOCHS:
        sub = [r for r in train if r["epoch"] == ep]
        if not sub:
            raise ValueError(f"Missing training epoch {ep} in train.csv")
        t = np.array([float(r["t_days"]) for r in sub], dtype=float)
        y = reproduce.med_norm(np.array([float(r["flux"]) for r in sub], dtype=float))
        fits[ep] = reproduce.fit_epoch(t, y, f1, f2)
    return target_id, f1, f2, fits


def load_early(data_dir: Path) -> dict:
    rows = reproduce.load_csv(data_dir / "early.csv")
    if not rows:
        raise ValueError("early.csv is empty")
    vids = [r["visit_id"] for r in rows]
    if len(set(vids)) != len(vids):
        raise ValueError("Duplicate visit_id in early.csv")

    rows = sorted(rows, key=lambda r: (float(r["t_days"]), r["visit_id"]))
    t = np.array([float(r["t_days"]) for r in rows], dtype=float)
    y = np.array([float(r["y_cal"]) for r in rows], dtype=float)
    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(y))):
        raise ValueError("Non-finite t_days or y_cal in early.csv")
    filts = [r["filt"] for r in rows]
    dets = [r["det"] for r in rows]
    if any(not f for f in filts) or any(not d for d in dets):
        raise ValueError("Empty filt or det value in early.csv")
    return {
        "t": t,
        "y": y,
        "filts": filts,
        "dets": dets,
        "uniq_filts": sorted(set(filts)),
        "uniq_dets": sorted(set(dets)),
    }


def indicator_matrix(labels: list[str], categories: list[str]) -> np.ndarray:
    idx = {cat: j for j, cat in enumerate(categories)}
    mat = np.zeros((len(labels), len(categories)), dtype=float)
    for i, lab in enumerate(labels):
        mat[i, idx[lab]] = 1.0
    return mat


def orthonormal_categorical_basis(filts: list[str], dets: list[str]) -> np.ndarray:
    """Orthonormal basis for filter + detector offsets orthogonal to constant."""
    f_ind = indicator_matrix(filts, sorted(set(filts)))
    d_ind = indicator_matrix(dets, sorted(set(dets)))
    raw = np.hstack((f_ind, d_ind))
    centered = raw - np.mean(raw, axis=0, keepdims=True)
    u, s, _ = np.linalg.svd(centered, full_matrices=False)
    if s.size == 0 or s[0] <= 0.0:
        return np.zeros((len(filts), 0), dtype=float)
    tol = max(centered.shape) * np.finfo(float).eps * s[0]
    keep = int(np.sum(s > tol))
    return u[:, :keep]


def sideband_matrix(t: np.ndarray, f1: float, f2: float) -> np.ndarray:
    w = 2.0 * np.pi * t
    cols = []
    for k, s in SIDEBAND_MODES:
        ang = (k * f1 + s * f2) * w
        cols.extend((np.cos(ang), np.sin(ang)))
    return np.column_stack(cols)


def donor_sideband_coeffs(c: dict[int, complex], phi1: np.ndarray, phi2: np.ndarray) -> np.ndarray:
    """Return sideband basis coefficients of shape (..., 8) matching sideband_matrix."""
    cols = []
    for k, s in SIDEBAND_MODES:
        z = c[k] * np.exp(1j * (k * phi1 + s * phi2))
        cols.extend((np.real(z), -np.imag(z)))
    return np.stack(cols, axis=-1)


def transfer_predictor(
    t: np.ndarray, f1: float, f2: float, phi1: float, phi2: float, c: dict[int, complex]
) -> np.ndarray:
    theta = 2.0 * np.pi * f1 * t + phi1
    psi = 2.0 * np.pi * f2 * t + phi2
    return 2.0 * np.real(c[1] * np.exp(1j * theta) + c[2] * np.exp(2j * theta)) * np.cos(psi)


def svd_basis_and_stats(x_mat: np.ndarray) -> tuple[np.ndarray, np.ndarray, int, float]:
    """Return thin orthonormal Q, pseudoinverse pinv(X), rank, and condition number."""
    u, s, vt = np.linalg.svd(x_mat, full_matrices=False)
    if s.size == 0 or s[0] <= 0.0:
        raise ValueError("Design matrix is identically zero")
    tol = max(x_mat.shape) * np.finfo(float).eps * s[0]
    rank = int(np.sum(s > tol))
    cond = float(s[0] / s[rank - 1]) if rank == x_mat.shape[1] else float("inf")
    u_r = u[:, :rank]
    s_inv = 1.0 / s[:rank]
    pinv = (vt[:rank, :].T * s_inv[None, :]) @ u_r.T
    return u_r, pinv, rank, cond


def build_shared_design(early: dict, f1: float, f2: float) -> dict:
    u_cat = orthonormal_categorical_basis(early["filts"], early["dets"])
    x18 = reproduce.baseline_matrix(early["t"], f1, f2)
    x_mat = np.hstack((u_cat, x18))
    q_mat, pinv, rank, cond = svd_basis_and_stats(x_mat)
    off = u_cat.shape[1]
    w1 = pinv[off + 2 : off + 4, :]
    w2 = pinv[off + 14 : off + 16, :]
    s_sb = sideband_matrix(early["t"], f1, f2)
    s_perp = s_sb - q_mat @ (q_mat.T @ s_sb)
    g_sb = s_perp.T @ s_perp
    return {
        "mode": "shared",
        "f1": f1,
        "f2": f2,
        "u_cat": u_cat,
        "x_mat": x_mat,
        "q_mat": q_mat,
        "pinv": pinv,
        "rank": rank,
        "cond": cond,
        "off": off,
        "w1": w1,
        "w2": w2,
        "s_sb": s_sb,
        "s_perp": s_perp,
        "g_sb": g_sb,
    }


def build_filter_amp_design(early: dict, f1: float, f2: float) -> dict:
    base = build_shared_design(early, f1, f2)
    f_ind = indicator_matrix(early["filts"], early["uniq_filts"])
    w1_ang = 2.0 * np.pi * f1 * early["t"]
    c1 = f_ind * np.cos(w1_ang)[:, None]
    s1 = f_ind * np.sin(w1_ang)[:, None]
    q_m = base["q_mat"]
    c1_perp = c1 - q_m @ (q_m.T @ c1)
    s1_perp = s1 - q_m @ (q_m.T @ s1)
    scale = max(float(np.linalg.norm(c1, ord=2)), float(np.linalg.norm(s1, ord=2)), 1.0)
    base.update(
        {
            "mode": "filter_amp_f1",
            "f_ind": f_ind,
            "c1": c1,
            "s1": s1,
            "c1_perp": c1_perp,
            "s1_perp": s1_perp,
            "g_cc": c1_perp.T @ c1_perp,
            "g_ss": s1_perp.T @ s1_perp,
            "g_cs": c1_perp.T @ s1_perp,
            "m_csb": c1_perp.T @ base["s_perp"],
            "m_ssb": s1_perp.T @ base["s_perp"],
            "w2_c1": base["w2"] @ c1,
            "w2_s1": base["w2"] @ s1,
            "e_scale": scale,
        }
    )
    return base


def build_filter_amp_matrix(design: dict, early: dict, phi1: float) -> tuple[np.ndarray, int, int]:
    """Explicit linear design matrix for sensitivity with filter-specific f1 amplitudes."""
    x18 = reproduce.baseline_matrix(early["t"], design["f1"], design["f2"])
    w1_ang = 2.0 * np.pi * design["f1"] * early["t"]
    e_phi = design["f_ind"] * np.cos(w1_ang + phi1)[:, None]
    sin_phi = np.sin(w1_ang + phi1)[:, None]
    x_mat = np.hstack((design["u_cat"], x18[:, :2], sin_phi, e_phi, x18[:, 4:]))
    e_start = design["u_cat"].shape[1] + 3
    f2_start = e_start + e_phi.shape[1] + 10
    return x_mat, e_start, f2_start


def safe_div(num: np.ndarray, den: np.ndarray) -> np.ndarray:
    return np.where(den > 0.0, num / np.where(den > 0.0, den, 1.0), np.nan)


def evaluate_observed(
    spec_name: str, design: dict, early: dict, fits: dict[str, dict], f1_donor: float, f2_donor: float
) -> dict:
    t, y = early["t"], early["y"]
    n = len(y)
    f1_e, f2_e = design["f1"], design["f2"]
    b1_glob = design["w1"] @ y
    z1 = complex(float(b1_glob[0]), -float(b1_glob[1]))
    phi1 = float(np.angle(z1))
    amp1 = float(abs(z1))

    filter_amps = None
    if design["mode"] == "shared":
        q_mat, rank, cond = design["q_mat"], design["rank"], design["cond"]
        b2 = design["w2"] @ y
        z2 = complex(float(b2[0]), -float(b2[1]))
        phi2, amp2 = float(np.angle(z2)), float(abs(z2))
    else:
        x_sens, e_start, f2_start = build_filter_amp_matrix(design, early, phi1)
        q_mat, pinv, rank, cond = svd_basis_and_stats(x_sens)
        beta = pinv @ y
        filter_amps = {f: float(beta[e_start + j]) for j, f in enumerate(early["uniq_filts"])}
        z2 = complex(float(beta[f2_start]), -float(beta[f2_start + 1]))
        phi2, amp2 = float(np.angle(z2)), float(abs(z2))

    y_hat = q_mat @ (q_mat.T @ y)
    y_perp = y - y_hat
    rss0 = float(np.dot(y_perp, y_perp))

    preds: dict[str, np.ndarray] = {}
    metrics: dict[str, dict[str, float]] = {}
    for ep in reproduce.EPOCHS:
        pred = transfer_predictor(t, f1_e, f2_e, phi1, phi2, fits[ep]["c"])
        p_perp = pred - q_mat @ (q_mat.T @ pred)
        dot_pp = float(np.dot(p_perp, p_perp))
        dot_py = float(np.dot(p_perp, y_perp))
        pred_norm2 = float(np.dot(pred, pred))
        rss1 = float(np.dot(y_perp - p_perp, y_perp - p_perp))
        metrics[ep] = {
            "rss1": rss1,
            "reduction": 1.0 - rss1 / rss0 if rss0 > 0.0 else float("nan"),
            "slope": dot_py / dot_pp if dot_pp > 0.0 else float("nan"),
            "retention": dot_pp / pred_norm2 if pred_norm2 > 0.0 else float("nan"),
        }
        preds[ep] = pred

    lesser = min(metrics["A"]["reduction"], metrics["B"]["reduction"])
    both_improve = bool(metrics["A"]["reduction"] > 0.0 and metrics["B"]["reduction"] > 0.0)
    return {
        "spec": spec_name,
        "f1_early": f1_e,
        "f2_early": f2_e,
        "f1_donor": f1_donor,
        "f2_donor": f2_donor,
        "n": n,
        "rank": rank,
        "dof": n - rank,
        "cond": cond,
        "phi1_rad": phi1,
        "phi2_rad": phi2,
        "phi1_deg": math.degrees(phi1),
        "phi2_deg": math.degrees(phi2),
        "amp1": amp1,
        "amp2": amp2,
        "rss0": rss0,
        "rss1_A": metrics["A"]["rss1"],
        "rss1_B": metrics["B"]["rss1"],
        "reduction_A": metrics["A"]["reduction"],
        "reduction_B": metrics["B"]["reduction"],
        "lesser_reduction": lesser,
        "both_improve": both_improve,
        "slope_A": metrics["A"]["slope"],
        "slope_B": metrics["B"]["slope"],
        "retention_A": metrics["A"]["retention"],
        "retention_B": metrics["B"]["retention"],
        "filter_amps": filter_amps,
        "y_hat": y_hat,
        "resid": y_perp,
        "pred_avg": 0.5 * (preds["A"] + preds["B"]),
    }


def evaluate_batch_shared(
    design: dict, y_mat: np.ndarray, fits: dict[str, dict]
) -> dict[str, np.ndarray]:
    """Vectorized phase refit and transfer evaluation on y_mat of shape (n, B)."""
    q_mat = design["q_mat"]
    b1 = design["w1"] @ y_mat
    b2 = design["w2"] @ y_mat
    phi1 = np.angle(b1[0] - 1j * b1[1])
    phi2 = np.angle(b2[0] - 1j * b2[1])

    y_perp = y_mat - q_mat @ (q_mat.T @ y_mat)
    rss0 = np.einsum("ij,ij->j", y_perp, y_perp)
    r_sb = (design["s_perp"].T @ y_perp).T  # (B, 8)
    g_sb = design["g_sb"]  # (8, 8)

    out: dict[str, np.ndarray] = {"phi1": phi1, "phi2": phi2}
    for ep in reproduce.EPOCHS:
        alpha = donor_sideband_coeffs(fits[ep]["c"], phi1, phi2)  # (B, 8)
        dot_py = np.einsum("bl,bl->b", alpha, r_sb)
        dot_pp = np.einsum("bl,lm,bm->b", alpha, g_sb, alpha)
        rss1 = rss0 - 2.0 * dot_py + dot_pp
        out[f"reduction_{ep}"] = 1.0 - safe_div(rss1, rss0)
        out[f"slope_{ep}"] = safe_div(dot_py, dot_pp)
    out["lesser"] = np.minimum(out["reduction_A"], out["reduction_B"])
    return out


def evaluate_batch_filter_amp(
    design: dict, y_mat: np.ndarray, fits: dict[str, dict]
) -> dict[str, np.ndarray]:
    """Vectorized FWL phase refit and transfer evaluation for filter-specific f1 amplitudes."""
    n = y_mat.shape[0]
    q_m = design["q_mat"]
    b1 = design["w1"] @ y_mat
    b2_m = (design["w2"] @ y_mat).T  # (B, 2)
    phi1 = np.angle(b1[0] - 1j * b1[1])
    cos_p = np.cos(phi1)
    sin_p = np.sin(phi1)

    y_perp_m = y_mat - q_m @ (q_m.T @ y_mat)
    rss0_m = np.einsum("ij,ij->j", y_perp_m, y_perp_m)
    r_sb_m = (design["s_perp"].T @ y_perp_m).T  # (B, 8)
    yc = (design["c1_perp"].T @ y_perp_m).T  # (B, Kf)
    ys = (design["s1_perp"].T @ y_perp_m).T  # (B, Kf)

    k_f = yc.shape[1]
    g_cs_sym = design["g_cs"] + design["g_cs"].T
    g_b = (
        (cos_p * cos_p)[:, None, None] * design["g_cc"][None, :, :]
        - (cos_p * sin_p)[:, None, None] * g_cs_sym[None, :, :]
        + (sin_p * sin_p)[:, None, None] * design["g_ss"][None, :, :]
    )
    v_b = cos_p[:, None] * yc - sin_p[:, None] * ys  # (B, Kf)
    m_b = cos_p[:, None, None] * design["m_csb"][None, :, :] - sin_p[:, None, None] * design["m_ssb"][None, :, :]

    evals, evecs = np.linalg.eigh(g_b)  # (B, Kf), (B, Kf, Kf)
    tol_g = max(n, k_f) * 1e-11 * (design["e_scale"] ** 2)
    keep = evals > tol_g
    inv_e = np.where(keep, 1.0 / np.where(keep, evals, 1.0), 0.0)

    ev_t_v = np.einsum("bki,bk->bi", evecs, v_b)
    gamma = np.einsum("bki,bi->bk", evecs, ev_t_v * inv_e)

    ev_t_m = np.einsum("bki,bkl->bil", evecs, m_b)
    g_pinv_m = np.einsum("bki,bil->bkl", evecs, ev_t_m * inv_e[:, :, None])

    w2_e = cos_p[:, None, None] * design["w2_c1"][None, :, :] - sin_p[:, None, None] * design["w2_s1"][None, :, :]
    b2 = b2_m - np.einsum("bik,bk->bi", w2_e, gamma)
    phi2 = np.angle(b2[:, 0] - 1j * b2[:, 1])

    rss0 = np.maximum(rss0_m - np.einsum("bk,bk->b", v_b, gamma), 0.0)
    r_sb = r_sb_m - np.einsum("bkl,bk->bl", m_b, gamma)  # (B, 8)
    g_sb = design["g_sb"][None, :, :] - np.einsum("bkl,bkm->blm", m_b, g_pinv_m)  # (B, 8, 8)

    out: dict[str, np.ndarray] = {"phi1": phi1, "phi2": phi2}
    for ep in reproduce.EPOCHS:
        alpha = donor_sideband_coeffs(fits[ep]["c"], phi1, phi2)  # (B, 8)
        dot_py = np.einsum("bl,bl->b", alpha, r_sb)
        dot_pp = np.maximum(np.einsum("bl,blm,bm->b", alpha, g_sb, alpha), 0.0)
        rss1 = rss0 - 2.0 * dot_py + dot_pp
        out[f"reduction_{ep}"] = 1.0 - safe_div(rss1, rss0)
        out[f"slope_{ep}"] = safe_div(dot_py, dot_pp)
    out["lesser"] = np.minimum(out["reduction_A"], out["reduction_B"])
    return out


def evaluate_batch(design: dict, y_mat: np.ndarray, fits: dict[str, dict]) -> dict[str, np.ndarray]:
    if design["mode"] == "shared":
        return evaluate_batch_shared(design, y_mat, fits)
    return evaluate_batch_filter_amp(design, y_mat, fits)


def run_resamples(
    spec_idx: int,
    design: dict,
    obs: dict,
    fits: dict[str, dict],
    block_sizes: tuple[int, ...] = BLOCK_SIZES,
    n_resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
) -> list[dict]:
    n = obs["n"]
    y_hat = obs["y_hat"]
    resid = obs["resid"]
    pred_avg = obs["pred_avg"]
    obs_lesser = obs["lesser_reduction"]

    rows = []
    for block_size in block_sizes:
        group_idx = np.arange(n) // block_size
        n_groups = int(group_idx[-1]) + 1
        rng = np.random.default_rng(np.random.SeedSequence([seed, spec_idx, block_size]))
        group_signs = (2 * rng.integers(0, 2, size=(n_groups, n_resamples)) - 1).astype(float)
        signs = group_signs[group_idx, :]

        y_null = y_hat[:, None] + resid[:, None] * signs
        y_pos = y_null + pred_avg[:, None]

        res_null = evaluate_batch(design, y_null, fits)
        res_pos = evaluate_batch(design, y_pos, fits)

        null_lesser = res_null["lesser"]
        pos_lesser = res_pos["lesser"]
        q95 = float(np.quantile(null_lesser, 0.95))

        rows.append(
            {
                "spec": obs["spec"],
                "block_size": block_size,
                "n_groups": n_groups,
                "n_resamples": n_resamples,
                "seed": seed,
                "obs_lesser": obs_lesser,
                "null_frac_ge_obs_lesser": float(np.mean(null_lesser >= obs_lesser)),
                "null_frac_both_pos": float(np.mean(null_lesser > 0.0)),
                "null_lesser_q95": q95,
                "null_lesser_median": float(np.median(null_lesser)),
                "pos_frac_ge_obs_lesser": float(np.mean(pos_lesser >= obs_lesser)),
                "pos_frac_both_pos": float(np.mean(pos_lesser > 0.0)),
                "pos_sensitivity_at_q95": float(np.mean(pos_lesser >= q95)),
                "pos_lesser_median": float(np.median(pos_lesser)),
            }
        )
    return rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in fieldnames})


def format_notes(
    target_id: str,
    f1_donor: float,
    f2_donor: float,
    fits: dict[str, dict],
    observed: list[dict],
    resamples: list[dict],
) -> str:
    lines = [
        f"Post hoc early-series phase-refit check ({target_id})",
        "=======================================================",
        "",
        "Framing and limits:",
        "- Absolute early-phase transfer of the fast wave already FAILED in these data.",
        "- This check asks whether refitting (phi1, phi2) inside the earlier series and",
        "  transferring two fixed signed amplitude templates (training epochs A and B)",
        "  improves fit. This is post hoc, never blind confirmation, and never overrides",
        "  the earlier failure. No frequency or model search was performed.",
        "- All specifications, donors, and resample outcomes are retained. Empirical",
        "  resample fractions are descriptive reference frequencies, not formal p-values.",
        "- Both-improve criterion: reduction_A > 0 and reduction_B > 0 (lesser > 0).",
        "- Retention is ||p_perp||^2 / ||pred||^2 after projection onto the same baseline.",
        "- Threshold comparisons use >= (including positive sensitivity at null q95).",
        "",
        f"Fixed donor templates from train.csv (f1={f1_donor:.15f}, f2={f2_donor:.15f} c/d):",
    ]
    for ep in reproduce.EPOCHS:
        fit = fits[ep]
        c1, c2 = fit["c"][1], fit["c"][2]
        lines.append(
            f"- Donor {ep} (n={fit['n']}): amp1={fit['amp1']:.6f}, amp2={fit['amp2']:.6f}, "
            f"|c1|={abs(c1):.6f} (arg={math.degrees(np.angle(c1)):+.2f} deg), "
            f"|c2|={abs(c2):.6f} (arg={math.degrees(np.angle(c2)):+.2f} deg)"
        )

    lines.append("")
    lines.append("Observed early-series results:")
    for obs in observed:
        lines.append(
            f"- {obs['spec']}: f1={obs['f1_early']:.15f}, f2={obs['f2_early']:.15f}, "
            f"n={obs['n']}, rank={obs['rank']}, dof={obs['dof']}, cond={obs['cond']:.2f}"
        )
        lines.append(
            f"  phases: phi1={obs['phi1_rad']:+.6f} rad ({obs['phi1_deg']:+.2f} deg), "
            f"phi2={obs['phi2_rad']:+.6f} rad ({obs['phi2_deg']:+.2f} deg); "
            f"amps: amp1={obs['amp1']:.6f}, amp2={obs['amp2']:.6f}"
        )
        lines.append(
            f"  donor A: red={obs['reduction_A']:+.6f}, slope={obs['slope_A']:+.6f}, "
            f"ret={obs['retention_A']:.4f} | "
            f"donor B: red={obs['reduction_B']:+.6f}, slope={obs['slope_B']:+.6f}, "
            f"ret={obs['retention_B']:.4f} | "
            f"lesser={obs['lesser_reduction']:+.6f}, both_improve={obs['both_improve']}"
        )
        if obs["filter_amps"] is not None:
            fa_str = ", ".join(f"{k}:{v:+.5f}" for k, v in obs["filter_amps"].items())
            lines.append(f"  filter-specific slow fundamental amplitudes (global phi1): {fa_str}")

    lines.append("")
    lines.append("Wild block resample summary (contiguous blocks, phases refitted per curve):")
    for row in resamples:
        lines.append(
            f"- {row['spec']} g={row['block_size']} (groups={row['n_groups']}, B={row['n_resamples']}): "
            f"obs_lesser={row['obs_lesser']:+.6f} | "
            f"null ge_obs={row['null_frac_ge_obs_lesser']:.4f}, both_pos={row['null_frac_both_pos']:.4f}, "
            f"q95={row['null_lesser_q95']:+.6f} | "
            f"pos ge_obs={row['pos_frac_ge_obs_lesser']:.4f}, both_pos={row['pos_frac_both_pos']:.4f}, "
            f"sens@q95={row['pos_sensitivity_at_q95']:.4f}"
        )
    lines.append("")
    return "\n".join(lines)


def run_pipeline(
    data_dir: Path,
    out_dir: Path,
    n_resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
    block_sizes: tuple[int, ...] = BLOCK_SIZES,
) -> tuple[list[dict], list[dict]]:
    target_id, f1_donor, f2_donor, fits = load_donors(data_dir)
    early = load_early(data_dir)

    specs = (
        ("main", build_shared_design(early, f1_donor, f2_donor)),
        ("joint_early_freq", build_shared_design(early, F1_JOINT, F2_JOINT)),
        ("filter_amp_f1", build_filter_amp_design(early, f1_donor, f2_donor)),
    )

    observed: list[dict] = []
    resamples: list[dict] = []
    for idx, (spec_name, design) in enumerate(specs):
        obs = evaluate_observed(spec_name, design, early, fits, f1_donor, f2_donor)
        observed.append(obs)
        resamples.extend(
            run_resamples(
                spec_idx=idx,
                design=design,
                obs=obs,
                fits=fits,
                block_sizes=block_sizes,
                n_resamples=n_resamples,
                seed=seed,
            )
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    obs_fields = [
        "spec", "f1_early", "f2_early", "f1_donor", "f2_donor",
        "n", "rank", "dof", "cond",
        "phi1_rad", "phi2_rad", "phi1_deg", "phi2_deg", "amp1", "amp2",
        "rss0", "rss1_A", "rss1_B", "reduction_A", "reduction_B",
        "lesser_reduction", "both_improve",
        "slope_A", "slope_B", "retention_A", "retention_B",
        "filter_amp_min", "filter_amp_max",
    ]
    obs_rows = []
    for obs in observed:
        row = dict(obs)
        if obs["filter_amps"] is not None:
            vals = list(obs["filter_amps"].values())
            row["filter_amp_min"] = min(vals)
            row["filter_amp_max"] = max(vals)
        else:
            row["filter_amp_min"] = ""
            row["filter_amp_max"] = ""
        obs_rows.append(row)

    res_fields = [
        "spec", "block_size", "n_groups", "n_resamples", "seed", "obs_lesser",
        "null_frac_ge_obs_lesser", "null_frac_both_pos", "null_lesser_q95", "null_lesser_median",
        "pos_frac_ge_obs_lesser", "pos_frac_both_pos", "pos_sensitivity_at_q95", "pos_lesser_median",
    ]
    write_csv(out_dir / "observed.csv", obs_fields, obs_rows)
    write_csv(out_dir / "resamples.csv", res_fields, resamples)
    (out_dir / "notes.txt").write_text(
        format_notes(target_id, f1_donor, f2_donor, fits, observed, resamples),
        encoding="utf-8",
    )
    return observed, resamples


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Post hoc early-series phase-refit transfer check."
    )
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for CSVs and notes.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Input directory containing frozen.csv, train.csv, and early.csv.",
    )
    parser.add_argument("--n-resamples", type=int, default=DEFAULT_RESAMPLES, help="Wild block resamples.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Deterministic RNG seed.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.n_resamples <= 0:
        raise ValueError("--n-resamples must be positive")
    run_pipeline(
        data_dir=args.data_dir,
        out_dir=args.out_dir,
        n_resamples=args.n_resamples,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
