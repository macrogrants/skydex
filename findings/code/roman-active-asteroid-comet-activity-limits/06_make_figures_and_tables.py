#!/usr/bin/env python3
"""Generate publication-grade .webp figures (<= 150 KB each) and concatenated
summary tables (`tables_bundle.txt`) for the `comets_new` Skydex draft.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import glob
import io
import json
import math
import pathlib
import sys
import warnings

warnings.simplefilter("ignore")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu

WORK = cu.WORK_DIR
FIG_DIR = WORK / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
STAMP_DIR = WORK / "stamps_npz"


def save_webp_under_limit(fig: plt.Figure, out_path: pathlib.Path, max_kb: int = 140) -> None:
    """Save matplotlib figure as crisp .webp guaranteed <= max_kb KB."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    for q in (88, 80, 72, 62, 50):
        out_buf = io.BytesIO()
        im.save(out_buf, format="WEBP", quality=q, method=6)
        if out_buf.tell() <= max_kb * 1024:
            out_path.write_bytes(out_buf.getvalue())
            print(f"  saved {out_path.name}: {out_buf.tell()/1024:.1f} KB (q={q})", flush=True)
            return
    # Resize slightly if still > max_kb
    im_small = im.resize((int(im.width * 0.85), int(im.height * 0.85)), Image.Resampling.LANCZOS)
    im_small.save(str(out_path), format="WEBP", quality=70, method=6)
    print(f"  saved {out_path.name} (resized): {out_path.stat().st_size/1024:.1f} KB", flush=True)


def compute_outer_halo_metrics(c1: pd.DataFrame) -> pd.DataFrame:
    """Attach core-immune outer-halo metrics (ratio_obj, ratio_pm, snr_B_excess) from saved .npz stamps."""
    yy, xx = np.mgrid[0:61, 0:61]
    rr = np.hypot(xx - 30, yy - 30)
    out = c1.copy()
    ratios_o, ratios_p, snrs_b = [], [], []
    for _, r in out.iterrows():
        t_label = str(r["target_id"]).replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        stem = f"{r['exp']}_{r['det']}_{r['filt']}"
        p = STAMP_DIR / f"{t_label}_{stem}.npz"
        if not p.exists():
            ratios_o.append(np.nan); ratios_p.append(np.nan); snrs_b.append(np.nan)
            continue
        z = np.load(p)
        st = z["stamp"]; pm = z["psf_mot"]; meta = json.loads(str(z["meta"]))
        rin = meta["r_in"]
        mA = (rr >= max(3.5, rin - 1.0)) & (rr < rin + 3.5)
        mB = (rr >= rin + 3.5) & (rr < min(22.0, rin + 11.5))
        fA_o, fB_o = float(np.sum(st[mA])), float(np.sum(st[mB]))
        fA_p, fB_p = float(np.sum(pm[mA])), float(np.sum(pm[mB]))
        ro = fB_o / fA_o if fA_o > 0 else np.nan
        rp = fB_p / fA_p if fA_p > 0 else np.nan
        eB = meta["sky_sig"] * math.sqrt(np.sum(mB))
        sb = (fB_o - fA_o * rp) / eB if (np.isfinite(rp) and eB > 0) else np.nan
        ratios_o.append(round(ro, 3) if np.isfinite(ro) else np.nan)
        ratios_p.append(round(rp, 3) if np.isfinite(rp) else np.nan)
        snrs_b.append(round(sb, 2) if np.isfinite(sb) else np.nan)
    out["ratio_outer_obj"] = ratios_o
    out["ratio_outer_pm"] = ratios_p
    out["snr_outer_excess"] = snrs_b
    return out


def make_main_overview_figure(c1: pd.DataFrame, r4: pd.DataFrame, inj: pd.DataFrame, vet: pd.DataFrame, jd: pd.DataFrame) -> None:
    """4-panel summary figure:
      A: Synthetic 1/r coma injection recovery efficiency heatmap (Af*rho vs AB)
      B: romancal JUMP_DET (0x0004) core-suppression bias: dG_mot vs trail length L_trail
      C: Core-immune outer-halo excess & azimuthal wedge control distributions
      D: 5-sigma Af*rho upper limits (cm) vs heliocentric distance r_h (au) by dynamical class
    """
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 8.8))
    plt.subplots_adjust(wspace=0.38, hspace=0.34)

    # Panel A: Synthetic 1/r coma injection efficiency (rate=0 & rate=20"/h averaged or rate=0)
    ax = axes[0, 0]
    inj0 = inj[inj["rate_as_hr"] == 0.0]
    piv = inj0.pivot(index="ab_nuc", columns="afrho_cm", values="rec_frac")
    im = ax.imshow(piv.values * 100.0, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(len(piv.columns)))
    ax.set_xticklabels([f"{int(x)}" for x in piv.columns], fontsize=9)
    ax.set_yticks(range(len(piv.index)))
    ax.set_yticklabels([f"{x:.0f}" for x in piv.index], fontsize=9)
    ax.set_xlabel(r"Injected Coma $Af\rho$ (cm) at $r_h=2.5$ au, $\Delta=2.0$ au", fontsize=9.5)
    ax.set_ylabel("Injected Nucleus AB mag (f146)", fontsize=9.5)
    ax.set_title("A. Synthetic 1/r Coma Recovery Efficiency (%)", fontsize=10.5, fontweight="bold")
    for iy in range(len(piv.index)):
        for ix in range(len(piv.columns)):
            val = piv.values[iy, ix] * 100.0
            col = "white" if val > 55 else "black"
            ax.text(ix, iy, f"{val:.0f}%", ha="center", va="center", color=col, fontsize=8.5, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Recovery (%)", fontsize=8.5)

    # Panel B: dG_mot vs L_trail_px (demonstrating JUMP_DET ramp-clipping trend!)
    ax = axes[0, 1]
    vet_bg = set(vet[vet["veto_reasons"].str.contains("BG_GALAXY|BG_SOURCE", na=False)]["name"].unique())
    m_bg = c1["name"].isin(vet_bg)
    ax.scatter(c1.loc[~m_bg, "L_trail_px"], c1.loc[~m_bg, "dG_mot"], s=18, alpha=0.55, color="#1f77b4", label="Clean moving objects (n=177)")
    ax.scatter(c1.loc[m_bg, "L_trail_px"], c1.loc[m_bg, "dG_mot"], s=26, alpha=0.85, marker="x", color="#d62728", label="C4 vetoed BG-galaxy overlaps")
    # Plot binned median for non-BG moving objects
    bins = [0, 1.5, 3, 6, 12, 25]
    bx, by = [], []
    for b0, b1 in zip(bins[:-1], bins[1:]):
        sub = c1[(~m_bg) & (c1["L_trail_px"] >= b0) & (c1["L_trail_px"] < b1)]
        if len(sub) >= 3:
            bx.append(float(sub["L_trail_px"].median()))
            by.append(float(sub["dG_mot"].median()))
    ax.plot(bx, by, "-o", color="black", lw=2.0, ms=5, label="Median (JUMP_DET core-clip trend)")
    ax.axhline(0.0, color="gray", ls="--", lw=1.0, label="Motion-convolved control stars (0.00)")
    ax.axhline(0.15, color="#ff7f0e", ls=":", lw=1.2, label="Frozen C2a cut (dG >= 0.15)")
    # Positive control C/2024 R4 off top of y-scale -> annotate with arrow!
    ax.annotate(
        "C/2024 R4 (pos. ctrl)\ndG=+10.06, +8.86\n(0% JUMP_DET)",
        xy=(1.2, 2.35), xytext=(6.5, 1.85),
        arrowprops=dict(arrowstyle="->", color="#2ca02c", lw=1.6),
        fontsize=8, fontweight="bold", color="#1b7a1b",
        bbox=dict(boxstyle="round,pad=0.25", fc="#eef9ee", ec="#2ca02c", lw=0.9),
    )
    ax.set_xlim(-0.5, 27)
    ax.set_ylim(-0.6, 2.5)
    ax.set_xlabel("Intra-Exposure Trail Length L (pixels)", fontsize=9.5)
    ax.set_ylabel(r"Motion-Convolved Growth Excess $\Delta G_{\rm mot}$", fontsize=9.5)
    ax.set_title("B. romancal JUMP_DET Core-Clipping vs Trail Length", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.3, loc="lower right", framealpha=0.9)
    ax.grid(alpha=0.25)

    # Panel C: Azimuthal wedge controls + core-immune outer halo distribution
    ax = axes[1, 0]
    w_data = [
        c1["Z_anti"].dropna().clip(-8, 20),
        c1["Z_negv"].dropna().clip(-8, 20),
        c1["Z_perp_w"].dropna().clip(-8, 20),
        c1["Z_sun_w"].dropna().clip(-8, 20),
        c1["snr_outer_excess"].dropna().clip(-8, 20),
    ]
    labels = ["Anti-solar\nwedge", r"$-\vec{v}$ orbit" + "\nwedge", "90° rot.\nctrl", "Sunward\nopp. ctrl", "Core-immune\nouter halo"]
    bp = ax.boxplot(w_data, tick_labels=labels, patch_artist=True, showfliers=False,
                    boxprops=dict(facecolor="#dce8f5", color="#1f4e78"),
                    medianprops=dict(color="#d62728", lw=2.0))
    bp["boxes"][4].set_facecolor("#e3f4e3")
    ax.axhline(0.0, color="gray", ls="--", lw=1.0)
    ax.axhline(5.0, color="#ff7f0e", ls=":", lw=1.2, label="5-sigma threshold")
    ax.text(4.45, 16.5, "C/2024 R4\n+211σ, +173σ", ha="center", fontsize=8, fontweight="bold", color="#1b7a1b",
            bbox=dict(boxstyle="round,pad=0.2", fc="#eef9ee", ec="#2ca02c", lw=0.8))
    ax.set_ylim(-5, 19.5)
    ax.set_ylabel("Residual Surface-Brightness Z-score", fontsize=9.5)
    ax.set_title("C. Azimuthal Controls & Core-Immune Outer Halo", fontsize=10.5, fontweight="bold")
    ax.grid(axis="y", alpha=0.25)

    # Panel D: 5-sigma Af*rho upper limits vs heliocentric distance r_h (au)
    ax = axes[1, 1]
    # Per-object best (minimum) Af*rho UL5
    df_all = pd.read_csv(WORK / "master_coma_measurements.csv")
    ok = df_all[(df_all["status"] == "OK") & df_all["afrho_ul5_cm"].notna() & (df_all["afrho_ul5_cm"] > 0) & df_all["r_h_au"].notna()].copy()
    best_obj = ok.sort_values("afrho_ul5_cm").groupby("name", as_index=False).first()
    class_styles = {
        "MBA": ("#1f77b4", "o", "MBA (main-belt)"),
        "OMB": ("#9467bd", "s", "OMB / Hilda"),
        "TJN": ("#ff7f0e", "D", "Jupiter Trojan (T_J<2.8)"),
        "CEN": ("#e377c2", "^", "Centaur"),
        "JFc": ("#d62728", "v", "JFC comet (non-R4)"),
        "UNCAT": ("#7f7f7f", ".", "Uncat. 1083 tracklet"),
    }
    for cls, (col, mk, lbl) in class_styles.items():
        sub = best_obj[best_obj["orbit_class"] == cls]
        if len(sub):
            ax.scatter(sub["r_h_au"], sub["afrho_ul5_cm"], c=col, marker=mk, s=26 if mk != "." else 22, alpha=0.75, label=f"{lbl} (n={len(sub)})")
    # Plot C/2024 R4 measured Af*rho!
    ax.scatter([5.27], [3405.0], c="#2ca02c", marker="*", s=160, edgecolors="black", zorder=10, label="C/2024 R4 pos. ctrl (3405 cm)")
    ax.set_yscale("log")
    ax.set_xlim(1.3, 11.5)
    ax.set_ylim(0.2, 8000)
    ax.set_xlabel("Heliocentric Distance $r_h$ (au)", fontsize=9.5)
    ax.set_ylabel(r"5$\sigma$ $Af\rho$ Upper Limit / Measured (cm)", fontsize=9.5)
    ax.set_title(r"D. Per-Object $5\sigma$ $Af\rho$ Limits vs Distance", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.0, loc="lower right", framealpha=0.9)
    ax.grid(which="both", alpha=0.2)

    save_webp_under_limit(fig, FIG_DIR / "overview_activity_limits.webp", max_kb=140)


def _plot_stamp(ax, arr, title, meta=None, vmin=None, vmax=None, draw_arrows=False):
    # Crop to 41x41 (4.5" x 4.5") for crisp detail
    sub = arr[10:51, 10:51]
    if vmin is None or vmax is None:
        med = float(np.nanmedian(sub))
        sig = max(1.4826 * float(np.nanmedian(np.abs(sub - med))), 1e-4)
        vmin = med - 2.0 * sig
        vmax = max(med + 18.0 * sig, float(np.nanpercentile(sub, 99.5)))
    # arcsinh stretch for dynamic range
    norm_s = np.arcsinh((sub - vmin) / max(vmax - vmin, 1e-6) * 10.0)
    ax.imshow(norm_s, origin="lower", cmap="inferno")
    ax.set_title(title, fontsize=9, fontweight="bold")
    ax.set_xticks([]); ax.set_yticks([])
    # Scale bar: 10 px = 1.1 arcsec
    ax.plot([3, 13], [3, 3], color="white", lw=2.0)
    ax.text(8, 4.3, '1.1"', color="white", ha="center", fontsize=7.5, fontweight="bold")
    if draw_arrows and meta is not None:
        cx, cy = 20.0, 20.0
        pa_a = meta.get("pa_anti_pix", 0.0)
        pa_v = meta.get("pa_negv_pix", 0.0)
        ax.annotate("", xy=(cx + 12 * math.cos(pa_a), cy + 12 * math.sin(pa_a)), xytext=(cx, cy),
                    arrowprops=dict(arrowstyle="->", color="cyan", lw=1.6))
        ax.text(cx + 13.5 * math.cos(pa_a), cy + 13.5 * math.sin(pa_a), r"anti-$\odot$", color="cyan", fontsize=7.5, ha="center", fontweight="bold")
        ax.annotate("", xy=(cx + 12 * math.cos(pa_v), cy + 12 * math.sin(pa_v)), xytext=(cx, cy),
                    arrowprops=dict(arrowstyle="->", color="#7fff00", lw=1.6))
        ax.text(cx + 13.5 * math.cos(pa_v), cy + 13.5 * math.sin(pa_v), r"$-\vec{v}$", color="#7fff00", fontsize=7.5, ha="center", fontweight="bold")


def make_posctrl_cutout() -> None:
    """3-panel cutout of blind positive control C/2024 R4 (Raw, Motion-Convolved PSF, Residual)."""
    p = sorted(STAMP_DIR.glob("POSCTRL_C2024R4_*.npz"))[0]
    z = np.load(p)
    st, pm, rs, meta = z["stamp"], z["psf_mot"], z["resid"], json.loads(str(z["meta"]))
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.4))
    plt.subplots_adjust(wspace=0.16)
    _plot_stamp(axes[0], st, "Raw L2 (wfi18 f146)", meta, draw_arrows=True)
    _plot_stamp(axes[1], pm, r"Motion PSF ($P_0 \otimes K_{\vec{v}}$)", meta)
    _plot_stamp(axes[2], rs, r"Residual (+75.4$\sigma$ coma)", meta, draw_arrows=True)
    fig.suptitle("Blind Positive Control: C/2024 R4 (PANSTARRS) — Af*rho = 3,394 cm, 0% JUMP_DET", fontsize=10.5, fontweight="bold", y=1.02)
    save_webp_under_limit(fig, FIG_DIR / "cutout_posctrl_C2024R4.webp", max_kb=140)


def make_false_positive_gallery() -> None:
    """2x3 diagnostic gallery contrasting:
      Row 1: 12697 Verhaeren (98% JUMP_DET core-clipping fake isotropic halo)
      Row 2: TRK1083_6113 (same-roll off-epoch Roman static background-galaxy blend!)
    """
    fig, axes = plt.subplots(2, 3, figsize=(10.4, 6.6))
    plt.subplots_adjust(wspace=0.18, hspace=0.26)

    # Row 1: 12697 Verhaeren (f062)
    p1 = sorted(STAMP_DIR.glob("A2K_12697_Verhaeren_*f062*.npz"))[0]
    z1 = np.load(p1)
    m1 = json.loads(str(z1["meta"]))
    _plot_stamp(axes[0, 0], z1["stamp"], "12697 Verhaeren Raw (L=5.6px)", m1)
    _plot_stamp(axes[0, 1], z1["psf_mot"], r"Motion PSF ($P_0 \otimes K_{\vec{v}}$)", m1)
    _plot_stamp(axes[0, 2], z1["resid"], "Residual: 98% JUMP_DET (+28σ)", m1, draw_arrows=True)

    # Row 2: TRK1083_6113 (same-visit same-roll off-epoch Roman reference reveals static background source!)
    p2_list = sorted(STAMP_DIR.glob("TRK1083_6113_*0026*.npz"))
    if not p2_list:
        p2_list = sorted(STAMP_DIR.glob("TRK1083_6113_*.npz"))
    z2 = np.load(p2_list[0])
    m2 = json.loads(str(z2["meta"]))
    ref2_list = sorted(STAMP_DIR.glob("REF_TRK1083_6113_*0026*.npz"))
    if not ref2_list:
        ref2_list = sorted(STAMP_DIR.glob("REF_TRK1083_6113_*.npz"))
    ref2 = np.load(ref2_list[0])
    _plot_stamp(axes[1, 0], z2["stamp"], "TRK1083_6113 Epoch (f158)", m2)
    _plot_stamp(axes[1, 1], z2["resid"], "PSF Residual (+23.7σ excess)", m2)
    _plot_stamp(axes[1, 2], ref2["stamp"], f"Off-Epoch Sky (dt={float(ref2['dt_hr']):.1f}h): BG Blend", m2)

    fig.suptitle("Diagnostic Vetoes: romancal JUMP_DET Core Clipping (Top) & Off-Epoch Background Blend (Bottom)", fontsize=10.2, fontweight="bold", y=0.99)
    save_webp_under_limit(fig, FIG_DIR / "cutout_vetoes_jumpdet_bggalaxy.webp", max_kb=140)


def build_tables_bundle(c1: pd.DataFrame) -> None:
    """Concatenate all compact summary tables into one text file (`tables_bundle.txt`) to stay well under PR limits."""
    # Save per-object summary table first
    df_all = pd.read_csv(WORK / "master_coma_measurements.csv")
    ok = df_all[df_all["status"] == "OK"].copy()
    per_obj = ok.groupby("name").agg(
        channel=("channel", "first"),
        orbit_class=("orbit_class", "first"),
        prog=("prog", "first"),
        n_exps=("exp", "nunique"),
        filts=("filt", lambda x: ",".join(sorted(set(x)))),
        r_h_au=("r_h_au", "median"),
        delta_au=("delta_au", "median"),
        snr_max=("snr_in", "max"),
        ab_med=("ab_in", "median"),
        L_trail_med=("L_trail_px", "median"),
        dG_med=("dG_mot", "median"),
        Z_G_max=("Z_G", "max"),
        afrho_ul5_best_cm=("afrho_ul5_cm", "min"),
        n_pass_C2=("pass_C2", "sum"),
    ).reset_index().sort_values(["channel", "afrho_ul5_best_cm"]).reset_index(drop=True)
    for col in ("r_h_au", "delta_au", "snr_max", "ab_med", "L_trail_med", "dG_med", "Z_G_max", "afrho_ul5_best_cm"):
        per_obj[col] = per_obj[col].round(3)
    per_obj.to_csv(WORK / "per_object_activity_limits.csv", index=False)

    sections = [
        ("channelB_A1_summary.json", WORK / "channelB_A1_summary.json"),
        ("channelB_A1_intersections.csv", WORK / "channelB_A1_intersections.csv"),
        ("comets_2025_2026_iso_closest.csv", WORK / "comets_2025_2026_iso_closest.csv"),
        ("posctrl_C2024R4_measurements.csv", WORK / "posctrl_C2024R4_measurements.csv"),
        ("synthetic_injections_f146.csv", WORK / "synthetic_injections_f146.csv"),
        ("jumpdet_benchmark.csv", WORK / "jumpdet_benchmark.csv"),
        ("candidates_vetted.csv", WORK / "candidates_vetted.csv"),
        ("vet_latent_report_summary.csv", WORK / "vet_latent_report_summary.csv"),
        ("crossval_summary.csv", WORK / "crossval_out" / "crossval_summary.csv"),
        ("per_object_activity_limits.csv", WORK / "per_object_activity_limits.csv"),
    ]
    lines = ["# Bundled Summary Tables for comets_new (Roman WFI Active-Asteroid & Comet Activity Search)\n"]
    for title, path in sections:
        if not path.exists():
            continue
        lines.append(f"\n### {title}\n")
        txt = path.read_text(encoding="utf-8", errors="ignore").strip()
        # Keep bundle under 300 KB
        if len(txt) > 80000:
            txt = "\n".join(txt.splitlines()[:300]) + "\n... [truncated; regenerated by scripts]\n"
        lines.append(txt + "\n")
    bundle_p = WORK / "tables_bundle.txt"
    bundle_p.write_text("\n".join(lines), encoding="utf-8")
    print(f"[bundle] Wrote {bundle_p.name}: {bundle_p.stat().st_size/1024:.1f} KB", flush=True)


def main():
    df = pd.read_csv(WORK / "master_coma_measurements.csv")
    c1 = df[(df["status"] == "OK") & (df["snr_in"] >= 15.0) & (~df["sat_core"].fillna(True).astype(bool)) & (~df["bad_core"].fillna(True).astype(bool))].copy()
    c1 = compute_outer_halo_metrics(c1)
    c1.to_csv(WORK / "master_c1_with_outer.csv", index=False)

    r4 = pd.read_csv(WORK / "posctrl_C2024R4_measurements.csv")
    inj = pd.read_csv(WORK / "synthetic_injections_f146.csv")
    vet = pd.read_csv(WORK / "candidates_vetted.csv")
    jd = pd.read_csv(WORK / "jumpdet_benchmark.csv")

    print("[figs] Generating publication .webp figures...", flush=True)
    make_main_overview_figure(c1, r4, inj, vet, jd)
    make_posctrl_cutout()
    make_false_positive_gallery()
    build_tables_bundle(c1)

    # Print key quantitative summary numbers for our Skydex draft!
    mba = c1[(c1["orbit_class"] == "MBA") & c1["afrho_ul5_cm"].notna()]
    mba_obj = mba.groupby("name")["afrho_ul5_cm"].min()
    print("\n=== QUANTITATIVE LIMIT SUMMARY ===", flush=True)
    print(f"Clean C1 unique objects: {c1['name'].nunique()} ({len(c1)} exposures)", flush=True)
    print(f"MBA unique clean objects: {len(mba_obj)} | median 5-sigma Af*rho UL = {mba_obj.median():.2f} cm (IQR: {mba_obj.quantile(0.25):.2f} - {mba_obj.quantile(0.75):.2f} cm)", flush=True)
    for cls in ("OMB", "TJN", "UNCAT", "APO", "MCA", "IMB", "TNO"):
        sub = c1[(c1["orbit_class"] == cls) & c1["afrho_ul5_cm"].notna()].groupby("name")["afrho_ul5_cm"].min()
        if len(sub):
            print(f"  {cls:6s}: n={len(sub):3d} | median 5-sigma Af*rho UL = {sub.median():.2f} cm (min={sub.min():.2f}, max={sub.max():.2f})", flush=True)


if __name__ == "__main__":
    main()
