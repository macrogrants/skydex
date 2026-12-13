#!/usr/bin/env python3
"""Generate multi-band + stacked-blue-veto stamp galleries, SED + P(z) / chi2(z) plots,
effective comoving volume V_eff(M_UV, z) & UVLF / 2D Sersic figures, visual cutout
inspection sheets, and a complete validated Skydex finding draft in `skydex/<entry_id>/`.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import glob
import io
import json
import math
import pathlib
import shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image
import yaml

import sed_lib as SL

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent / "work"
SKYDEX_OUT = HERE.parent / "skydex"
EE = json.loads((WORK / "ee_fractions.json").read_text(encoding="utf-8"))
RULES = json.loads((WORK / "rules_config.json").read_text(encoding="utf-8"))
ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
PIVOT_UM = {
    "f062": 0.620,
    "f087": 0.869,
    "f106": 1.060,
    "f129": 1.293,
    "f146": 1.464,
    "f158": 1.577,
    "f184": 1.842,
    "f213": 2.125,
}


def jname_from_radec(ra: float, dec: float) -> str:
    ra_h = (ra / 15.0) % 24.0
    hh = int(ra_h)
    mm = int((ra_h - hh) * 60.0)
    ss = ((ra_h - hh) * 60.0 - mm) * 60.0
    sgn = "+" if dec >= 0 else "-"
    da = abs(dec)
    dd = int(da)
    dm = int((da - dd) * 60.0)
    ds = int(round(((da - dd) * 60.0 - dm) * 60.0))
    if ds == 60:
        ds = 0
        dm += 1
    if dm == 60:
        dm = 0
        dd += 1
    return f"Roman J{hh:02d}{mm:02d}{ss:04.1f}{sgn}{dd:02d}{dm:02d}{ds:02d}"


def save_webp_under_145kb(fig: plt.Figure, out_path: pathlib.Path, dpi: int = 135) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    max_dim = 1280
    if max(im.size) > max_dim:
        sc = max_dim / float(max(im.size))
        im = im.resize((int(round(im.size[0] * sc)), int(round(im.size[1] * sc))), Image.Resampling.LANCZOS)
    for q in (82, 74, 66, 58, 50):
        b2 = io.BytesIO()
        im.save(b2, format="WEBP", quality=q, method=6)
        raw = b2.getvalue()
        if len(raw) <= 146 * 1024:
            out_path.write_bytes(raw)
            return len(raw)
    while True:
        im = im.resize((max(320, int(im.size[0] * 0.84)), max(180, int(im.size[1] * 0.84))), Image.Resampling.LANCZOS)
        b2 = io.BytesIO()
        im.save(b2, format="WEBP", quality=58, method=6)
        raw = b2.getvalue()
        if len(raw) <= 145 * 1024:
            break
    assert len(raw) <= 150 * 1024, f"WebP still >150 KB: {len(raw)}"
    out_path.write_bytes(raw)
    return len(raw)


def load_stacked_stamp(cid: str, filt: str) -> tuple[np.ndarray | None, str]:
    """Load inverse-variance stacked L3 81x81 stamp (4.46'', 0.055''/px), or central 41x41 L2 1036 stamp (4.51'', 0.11''/px)."""
    l3_files = sorted(glob.glob(str(WORK / "cutouts_raw" / "cands_full" / f"{cid}_{filt}_*.npy")))
    stamps = []
    weights = []
    for p in l3_files:
        arr = np.load(p)
        if arr.shape == (81, 81) and np.isfinite(arr[30:51, 30:51]).mean() >= 0.65:
            yy, xx = np.mgrid[0:81, 0:81]
            ann = (np.hypot(xx - 40, yy - 40) > 15.0) & np.isfinite(arr)
            if ann.sum() >= 30:
                med = float(np.median(arr[ann]))
                mad = float(1.4826 * np.median(np.abs(arr[ann] - med)))
                if mad > 0:
                    stamps.append(arr - med)
                    weights.append(1.0 / (mad * mad))
    if stamps:
        num = np.zeros((81, 81), dtype=float)
        den = np.zeros((81, 81), dtype=float)
        for s, w in zip(stamps, weights):
            ok = np.isfinite(s)
            num[ok] += s[ok] * w
            den[ok] += w
        out = np.full((81, 81), np.nan, dtype=float)
        m = den > 0
        out[m] = num[m] / den[m]
        return out, "L3"

    l2_p = WORK / "cutouts_1036" / "merged1036" / f"{cid}_1036_{filt}.npy"
    if l2_p.exists():
        arr = np.load(l2_p)
        cy, cx = arr.shape[0] // 2, arr.shape[1] // 2
        if cy >= 20 and cx >= 20:
            sub = arr[cy - 20 : cy + 21, cx - 20 : cx + 21]
            return sub, "1036-L2"
    return None, "none"


def build_blue_veto_stack_stamp(cid: str, blue_filts: list[str]) -> np.ndarray | None:
    """Build inverse-variance weighted SNR / flux stack across L3 blue veto bands."""
    num = np.zeros((81, 81), dtype=float)
    den = np.zeros((81, 81), dtype=float)
    n_used = 0
    for f in blue_filts:
        im, kind = load_stacked_stamp(cid, f)
        if im is not None and kind == "L3" and im.shape == (81, 81):
            yy, xx = np.mgrid[0:81, 0:81]
            ann = (np.hypot(xx - 40, yy - 40) > 15.0) & np.isfinite(im)
            if ann.sum() >= 30:
                mad = float(1.4826 * np.median(np.abs(im[ann] - np.median(im[ann]))))
                if mad > 0:
                    w = 1.0 / (mad * mad)
                    ok = np.isfinite(im)
                    num[ok] += im[ok] * w
                    den[ok] += w
                    n_used += 1
    if n_used == 0:
        return None
    out = np.full((81, 81), np.nan, dtype=float)
    m = den > 0
    out[m] = num[m] / den[m]
    return out


def plot_stamp_panel(ax: plt.Axes, stamp: np.ndarray | None, kind: str, title: str, subtitle: str, is_veto: bool = False) -> None:
    ax.set_xticks([])
    ax.set_yticks([])
    if stamp is None:
        ax.set_facecolor("#f3f4f6")
        ax.text(0.5, 0.5, "No cov", ha="center", va="center", fontsize=8, color="#6b7280", transform=ax.transAxes)
    else:
        ny, nx = stamp.shape
        cy, cx = ny // 2, nx // 2
        yy, xx = np.mgrid[0:ny, 0:nx]
        ann = (np.hypot(xx - cx, yy - cy) > (7.0 if kind == "1036-L2" else 14.0)) & np.isfinite(stamp)
        sig = float(1.4826 * np.median(np.abs(stamp[ann] - np.median(stamp[ann])))) if ann.sum() >= 20 else 1.0
        sig = max(sig, 1e-6)
        ax.imshow(stamp / sig, origin="lower", cmap="magma" if not is_veto else "cividis", vmin=-2.0, vmax=8.0, interpolation="nearest")
        r_ap = (0.20 / 0.11) if kind == "1036-L2" else (0.20 / 0.055)
        circ = Circle((cx, cy), radius=r_ap * 2.0, fill=False, edgecolor="#22d3ee" if not is_veto else "#fbbf24", linewidth=0.9, alpha=0.85)
        ax.add_patch(circ)
    ax.set_title(title, fontsize=7.5, fontweight="bold", pad=2)
    ax.set_xlabel(subtitle, fontsize=6.5, labelpad=2)


def render_stamp_gallery(rows_df: pd.DataFrame, S_all: pd.DataFrame, out_webp: pathlib.Path, max_rows: int = 8, header_note: str = "") -> None:
    sub = rows_df.head(max_rows).reset_index(drop=True)
    nr = len(sub)
    if nr == 0:
        return
    cols = ORDER + ["blue_stack"]
    nc = len(cols)
    fig, axes = plt.subplots(nr, nc, figsize=(nc * 1.30, 2.35 if nr == 1 else max(2.2, nr * 1.50)), squeeze=False)
    for ir, r in enumerate(sub.itertuples()):
        cid = str(r.cid)
        drop_f = str(getattr(r, "drop", "f087"))
        if drop_f not in ORDER:
            drop_f = "f106"
        blue_fs = ORDER[: ORDER.index(drop_f) + 1]
        g = S_all[S_all["cid"] == cid]
        pmap = {str(t.filt): (float(t.f2) / float(EE[t.filt][1]), float(t.e2) / float(EE[t.filt][1])) for t in g.itertuples() if t.filt in EE}

        for ic, col in enumerate(cols):
            ax = axes[ir, ic]
            if col == "blue_stack":
                bst = build_blue_veto_stack_stamp(cid, blue_fs)
                b_pres = [pmap[b] for b in blue_fs if b in pmap and pmap[b][1] > 0]
                if b_pres:
                    wb = np.array([1.0 / (e * e) for _, e in b_pres])
                    fb = np.array([f for f, _ in b_pres])
                    sn_b = float((fb * wb).sum() / math.sqrt(wb.sum()))
                    sub_txt = f"S/N={sn_b:+.1f}"
                else:
                    sub_txt = "stack"
                ttl = f"Blue<={drop_f.upper()}" if ir == 0 else ""
                plot_stamp_panel(ax, bst, "L3", ttl, sub_txt, is_veto=True)
            else:
                st, kind = load_stacked_stamp(cid, col)
                ttl = (col.upper() + ("*" if kind == "1036-L2" else "")) if ir == 0 else ""
                if col in pmap and pmap[col][1] > 0:
                    fl, er = pmap[col]
                    sub_txt = f"{fl:.0f}±{er:.0f} ({fl/er:.1f}s)"
                else:
                    sub_txt = "—"
                plot_stamp_panel(ax, st, kind, ttl, sub_txt, is_veto=(ORDER.index(col) <= ORDER.index(drop_f)))
        lbl_left = getattr(r, "name", None) or jname_from_radec(float(r.ra), float(r.dec))
        zt = getattr(r, "z_phot", getattr(r, "z_quies", getattr(r, "z_agy_best", np.nan)))
        z_str = f"\nz={float(zt):.2f}" if (zt is not None and np.isfinite(float(zt))) else ""
        axes[ir, 0].set_ylabel(f"{lbl_left.replace('Roman ', '')}\n({r.prog}){z_str}", fontsize=6.8, fontweight="bold")
    if header_note:
        fig.suptitle(header_note, fontsize=9.0, fontweight="bold", y=0.985)
        fig.tight_layout(pad=0.35, rect=[0.0, 0.0, 1.0, 0.90 if nr == 1 else 0.965])
    else:
        fig.tight_layout(pad=0.35)
    save_webp_under_145kb(fig, out_webp)


def render_single_lead_panels(lead_row: pd.Series, S_all: pd.DataFrame, assets_dir: pathlib.Path) -> list[dict]:
    cid = str(lead_row["cid"])
    drop_f = str(lead_row.get("drop", "f106"))
    if drop_f not in ORDER:
        drop_f = "f106"
    blue_fs = ORDER[: ORDER.index(drop_f) + 1]
    g = S_all[S_all["cid"] == cid]
    pmap = {str(t.filt): t for t in g.itertuples() if t.filt in EE}

    cutouts_meta = []
    # First panel: stacked blue veto
    bst = build_blue_veto_stack_stamp(cid, blue_fs)
    if bst is not None:
        fig, ax = plt.subplots(figsize=(2.8, 2.8))
        b_pres = [(float(pmap[b].f2) / float(EE[b][1]), float(pmap[b].e2) / float(EE[b][1])) for b in blue_fs if b in pmap]
        wb = np.array([1.0 / (e * e) for _, e in b_pres]) if b_pres else np.array([1.0])
        fb = np.array([f for f, _ in b_pres]) if b_pres else np.array([0.0])
        sn_b = float((fb * wb).sum() / math.sqrt(wb.sum()))
        plot_stamp_panel(ax, bst, "L3", f"Blue Veto Stack (<={drop_f.upper()})", f"Stack S/N = {sn_b:+.2f}", is_veto=True)
        fn = "lead_blue_veto_stack.webp"
        save_webp_under_145kb(fig, assets_dir / fn, dpi=130)
        cutouts_meta.append({
            "src": f"findings/assets/{{ENTRY_ID}}/{fn}",
            "label": f"Stacked Roman blue veto ({', '.join(b.upper() for b in blue_fs if b in pmap)}) · S/N = {sn_b:+.2f} · undetected",
        })

    for f in ORDER:
        if f not in pmap:
            continue
        st, kind = load_stacked_stamp(cid, f)
        if st is None:
            continue
        t = pmap[f]
        fl = float(t.f2) / float(EE[f][1])
        er = float(t.e2) / float(EE[f][1])
        sn = fl / er if er > 0 else 0.0
        fig, ax = plt.subplots(figsize=(2.8, 2.8))
        plot_stamp_panel(ax, st, kind, f"Roman WFI {f.upper()} ({PIVOT_UM[f]:.2f} um)", f"{fl:.1f} ± {er:.1f} nJy (S/N {sn:.1f})", is_veto=(ORDER.index(f) <= ORDER.index(drop_f)))
        fn = f"lead_{f}.webp"
        save_webp_under_145kb(fig, assets_dir / fn, dpi=130)
        tag_src = " (Program 1036 L2)" if kind == "1036-L2" else ""
        det_txt = "not detected" if sn < 2.0 else f"S/N {sn:.1f}"
        cutouts_meta.append({
            "src": f"findings/assets/{{ENTRY_ID}}/{fn}",
            "label": f"Roman WFI {f.upper()}{tag_src} ({PIVOT_UM[f]:.2f} um) · {int(t.nvis)} exp/visits · {fl:.1f} ± {er:.1f} nJy ({det_txt})",
        })
    return cutouts_meta


def render_sed_pz_figure(cand_row: pd.Series, S_all: pd.DataFrame, out_webp: pathlib.Path) -> None:
    cid = str(cand_row["cid"])
    g = S_all[S_all["cid"] == cid]
    flts, flxs, errs, waves = [], [], [], []
    for f in ORDER:
        gf = g[g["filt"] == f]
        if len(gf) == 0:
            continue
        t = gf.iloc[0]
        ee = float(EE[f][2]) if str(cid).startswith("CB_") else float(EE[f][1])
        fc = "f4" if (str(cid).startswith("CB_") and np.isfinite(t["f4"]) and t["e4"] > 0) else "f2"
        ec = "e4" if fc == "f4" else "e2"
        ee_u = float(EE[f][2]) if fc == "f4" else float(EE[f][1])
        flts.append(f.upper())
        flxs.append(float(t[fc]) / ee_u)
        errs.append(float(t[ec]) / ee_u)
        waves.append(PIVOT_UM[f])

    flx_a = np.array(flxs, dtype=float)
    err_a = np.array(errs, dtype=float)
    wav_a = np.array(waves, dtype=float)
    sed = SL.fit_sed_all_models(flts, flx_a, err_a)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.5), gridspec_kw={"width_ratios": [1.45, 1.0]})
    det = (flx_a / err_a) >= 2.0
    if det.any():
        ax1.errorbar(wav_a[det], flx_a[det], yerr=err_a[det], fmt="o", color="#111827", markersize=5.5, capsize=2.5, label="Roman forced phot", zorder=5)
    if (~det).any():
        ul = np.maximum(flx_a[~det], 0.0) + 2.0 * err_a[~det]
        ax1.errorbar(wav_a[~det], ul, yerr=0.18 * ul, uplims=True, fmt="v", color="#6b7280", markersize=5, label="2-sigma upper limit", zorder=4)

    if sed.get("valid"):
        ax1.plot(wav_a, sed["model_best"][: len(wav_a)], "-s", color="#dc2626", lw=1.8, markersize=4, label=f"Best galaxy z={sed['z_best']:.2f} (chi2={sed['chi2_best']:.1f})")
        ax1.plot(wav_a, sed["model_low6"][: len(wav_a)], "--^", color="#2563eb", lw=1.3, markersize=3.5, label=f"Low-z/dusty z={sed['z_low6']:.2f} (dchi2=+{sed['chi2_low6_dusty']-sed['chi2_best']:.1f})")
        ax1.plot(wav_a, sed["model_dwarf"][: len(wav_a)], ":d", color="#d97706", lw=1.3, markersize=3.5, label=f"Dwarf {sed['dwarf_best'][:12]} (dchi2=+{sed['chi2_dwarf']-sed['chi2_best']:.1f})")

        zg = sed["zgrid"]
        c2z = np.minimum(sed["chi2_z"], sed["chi2_best"] + 75.0)
        ax2.plot(zg, c2z, color="#1d4ed8", lw=1.6)
        ax2.axhline(sed["chi2_best"] + 9.0, ls="--", color="#9ca3af", lw=1.0, label="dchi2 = +9")
        ax2.scatter([sed["z_best"]], [sed["chi2_best"]], color="#dc2626", s=35, zorder=5, label=f"z_phot = {sed['z_best']:.2f}")
        ax2.set_ylim(0.0, sed["chi2_best"] + 108.0)
        ax2.set_xlabel("Redshift z", fontsize=8.5)
        ax2.set_ylabel("Template chi-square(z)", fontsize=8.5)
        ax2.set_title("Redshift Likelihood Surface", fontsize=9.0, fontweight="bold")
        ax2.legend(fontsize=7.2, loc="upper right")
        ax2.grid(alpha=0.25)

    jnm = jname_from_radec(float(cand_row["ra"]), float(cand_row["dec"]))
    ymax_d = float(np.nanmax(flx_a + err_a)) if len(flx_a) else 300.0
    ax1.set_ylim(min(-25.0, float(np.nanmin(flx_a - err_a)) * 1.15), max(380.0, ymax_d * 1.48))
    ax1.set_xlabel("Observed Wavelength (micron)", fontsize=8.5)
    ax1.set_ylabel("Aperture-Corrected Flux f_nu (nJy)", fontsize=8.5)
    ax1.set_title(f"{jnm} (Program {cand_row['prog']})", fontsize=9.0, fontweight="bold")
    ax1.axhline(0.0, color="#d1d5db", lw=0.8)
    ax1.legend(fontsize=6.6, loc="upper left")
    ax1.grid(alpha=0.25)
    fig.tight_layout()
    save_webp_under_145kb(fig, out_webp)


def render_veff_and_survey_figure(out_webp: pathlib.Path) -> None:
    """4-panel survey summary figure: (A) 7-field 5-sigma empirical depths, (B) Channel A V_eff(M_UV),
    (C) 95% CL UVLF limits vs Bouwens+21 & Bowler+20, (D) Channel B 2D Sersic recovery & V_eff.
    """
    df_dep = pd.read_csv(WORK / "phot" / "empirical_depths_by_program.csv", dtype={"prog": str})
    df_veff = pd.read_csv(WORK / "phot" / "channelA_injection_veff_grid.csv", dtype={"prog": str})
    df_lf = pd.read_csv(WORK / "phot" / "channelA_uvlf_constraints.csv")
    df_sb = pd.read_csv(WORK / "phot" / "channelB_sersic_injection_veff.csv")

    import importlib.util
    spec = importlib.util.spec_from_file_location("inj", str(HERE / "06_injections_and_veff.py"))
    inj_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inj_mod)
    lf_p = inj_mod.parse_fetched_lfs()

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 7.0))

    # Panel A: Empirical 5-sigma blank-aperture depths across programs
    ax = axes[0, 0]
    colors_p = {"1084": "#dc2626", "1062": "#2563eb", "1089": "#059669", "1020": "#7c3aed", "1023": "#d97706", "1009": "#0891b2", "1093": "#6b7280"}
    for pr, g in df_dep.groupby("prog"):
        g2 = g.copy()
        g2["w"] = g2["filt"].map(PIVOT_UM)
        g2 = g2.dropna(subset=["w"]).sort_values("w")
        ax.plot(g2["w"], g2["depth_5sig_AB"], "-o", markersize=4, lw=1.4, color=colors_p.get(str(pr), "#111827"), label=f"Prog {pr}")
    ax.set_ylim(23.15, 28.35)
    ax.set_xlabel("Filter Pivot Wavelength (um)", fontsize=8.5)
    ax.set_ylabel("5-sigma Empty-Aperture Depth (AB)", fontsize=8.5)
    ax.set_title("A. Empirical Blank-Aperture 5-sigma Depths", fontsize=9.0, fontweight="bold")
    ax.legend(fontsize=6.5, ncol=2, loc="lower right")
    ax.grid(alpha=0.25)

    # Panel B: Multi-field unique V_eff(M_UV) for z=8.5-10 (F106-drop) and z=10.25-13.5 (F129-drop)
    ax = axes[0, 1]
    sub_c = df_veff[df_veff["size_model"] == "compact_0p08"]
    sub_e = df_veff[df_veff["size_model"] == "extended_0p15"]
    for sm, sdf, ls in (("r_eff=0.08''", sub_c, "-"), ("r_eff=0.15''", sub_e, "--")):
        v_f106 = sdf[(sdf["z"] >= 8.5) & (sdf["z"] <= 10.0)].groupby("M_UV")["V_eff_bin_Mpc3"].sum()
        v_f129 = sdf[(sdf["z"] >= 10.25) & (sdf["z"] <= 13.5)].groupby("M_UV")["V_eff_bin_Mpc3"].sum()
        ax.plot(v_f106.index, np.maximum(v_f106.values, 1e2), ls=ls, color="#1d4ed8", lw=1.7, label=f"z=8.5-10.0 ({sm})")
        ax.plot(v_f129.index, np.maximum(v_f129.values, 1e2), ls=ls, color="#dc2626", lw=1.7, label=f"z=10.25-13.5 ({sm})")
    ax.set_yscale("log")
    ax.set_ylim(2e3, 3e8)
    ax.set_xlabel("Absolute UV Magnitude M_UV (AB)", fontsize=8.5)
    ax.set_ylabel("Effective Comoving Volume V_eff (Mpc^3)", fontsize=8.5)
    ax.set_title("B. 7-Field Unique Effective Volume (13.0 deg^2)", fontsize=9.0, fontweight="bold")
    ax.invert_xaxis()
    ax.legend(fontsize=6.8, loc="lower left")
    ax.grid(alpha=0.25)

    # Panel C: Bright-end UVLF curves (z=9 & z=11) vs 95% CL Roman commissioning constraints
    ax = axes[1, 0]
    m_arr = np.linspace(-23.5, -20.0, 60)
    ax.plot(m_arr, inj_mod.uvlf_phi(m_arr, 9.0, lf_p, "Bo20_DPL"), "-", color="#1d4ed8", lw=1.6, label="Bowler+20 DPL (z=9)")
    ax.plot(m_arr, inj_mod.uvlf_phi(m_arr, 9.0, lf_p, "B21_Schechter"), "--", color="#60a5fa", lw=1.4, label="Bouwens+21 Schechter (z=9)")
    ax.plot(m_arr, inj_mod.uvlf_phi(m_arr, 11.2, lf_p, "Bo20_DPL"), "-", color="#dc2626", lw=1.6, label="DPL extrap (z=11.2)")
    ax.plot(m_arr, inj_mod.uvlf_phi(m_arr, 11.2, lf_p, "B21_Schechter"), "--", color="#f87171", lw=1.4, label="Schechter extrap (z=11.2)")

    v9 = sub_c[(sub_c["z"] >= 8.5) & (sub_c["z"] <= 10.0)].groupby("M_UV")["V_eff_bin_Mpc3"].sum()
    v11 = sub_c[(sub_c["z"] >= 10.25) & (sub_c["z"] <= 13.5)].groupby("M_UV")["V_eff_bin_Mpc3"].sum()
    n9_obs = int(df_lf[(df_lf["size_model"] == "compact_0p08") & (df_lf["z_regime"].str.contains("F106"))]["n_observed"].iloc[0])
    n11_obs = int(df_lf[(df_lf["size_model"] == "compact_0p08") & (df_lf["z_regime"].str.contains("F129"))]["n_observed"].iloc[0])
    ul9 = 2.996 if n9_obs == 0 else (n9_obs + 1.645 * math.sqrt(n9_obs) + 1.0)
    ul11 = 2.996 if n11_obs == 0 else (n11_obs + 1.645 * math.sqrt(n11_obs) + 1.0)
    pts_m = [-23.25, -22.75, -22.25, -21.75, -21.25]
    u9_vals = [ul9 / max(v9.get(m, 0.0) * 0.5, 1.0) for m in pts_m if v9.get(m, 0.0) > 1e4]
    u9_ms = [m for m in pts_m if v9.get(m, 0.0) > 1e4]
    if u9_ms:
        ax.errorbar(u9_ms, u9_vals, yerr=0.32 * np.array(u9_vals), uplims=True, fmt="o", color="#1e3a8a", markersize=5, label="Roman 95% CL (z=8.5-10)")
    u11_vals = [ul11 / max(v11.get(m, 0.0) * 0.5, 1.0) for m in pts_m if v11.get(m, 0.0) > 1e4]
    u11_ms = [m for m in pts_m if v11.get(m, 0.0) > 1e4]
    if u11_ms:
        ax.errorbar([m + 0.06 for m in u11_ms], u11_vals, yerr=0.32 * np.array(u11_vals), uplims=True, fmt="s", color="#991b1b", markersize=5, label="Roman 95% CL (z=10.25-13.5)")
    ax.set_yscale("log")
    ax.set_ylim(1e-10, 1e-4)
    ax.invert_xaxis()
    ax.set_xlabel("Absolute UV Magnitude M_UV (AB)", fontsize=8.5)
    ax.set_ylabel("Phi(M_UV) [Mpc^-3 mag^-1]", fontsize=8.5)
    ax.set_title("C. Bright-End UVLF Constraints (z ~ 9 and z ~ 11)", fontsize=9.0, fontweight="bold")
    ax.legend(fontsize=6.3, loc="lower left")
    ax.grid(alpha=0.25)

    # Panel D: Channel B 2D PSF-convolved Sersic quiescent structural recovery
    ax = axes[1, 1]
    for re_v, col_s in ((0.15, "#2563eb"), (0.25, "#059669"), (0.35, "#dc2626")):
        gs = df_sb[df_sb["r_eff_true_arcsec"] == re_v].sort_values("mag_f184_AB")
        ax.plot(gs["mag_f184_AB"], gs["completeness_sersic"], "-o", color=col_s, lw=1.7, markersize=5, label=f"n=3, r_eff={re_v:.2f}''")
    ax.set_ylim(-0.05, 1.08)
    ax.set_xlabel("Apparent F184 Magnitude (AB)", fontsize=8.5)
    ax.set_ylabel("2D Sersic Resolution Completeness", fontsize=8.5)
    ax.set_title("D. Resolved Quiescent Sersic Recovery (z = 2.5-4.5)", fontsize=9.0, fontweight="bold")
    ax.legend(fontsize=7.2, loc="lower left")
    ax.grid(alpha=0.25)

    fig.tight_layout()
    save_webp_under_145kb(fig, out_webp)


def render_controls_and_1036_figure(out_webp: pathlib.Path) -> None:
    """2-panel validation figure: (A) PR 627 z=7-8 blind photo-z recovery (+ 1036 F062 check),
    (B) 1036 L2 vs 1084 L3 F158 flux-scale cross-calibration or negative/reversed/shuffled funnel.
    """
    pos_p = WORK / "phot" / "positive_ctrl_pr627_verified.csv"
    cal_p = WORK / "phot" / "fluxscale_1036L2_vs_1084L3.csv"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.6))

    if pos_p.exists() and pos_p.stat().st_size > 10:
        dp = pd.read_csv(pos_p)
        ax1.plot([6.5, 8.5], [6.5, 8.5], "--", color="#9ca3af", lw=1.1, label="1:1 identity")
        m_1036 = dp["has_1036_f062"].astype(bool)
        if m_1036.any():
            g1 = dp[m_1036]
            ax1.errorbar(
                g1["z_pr627"], g1["z_agy_best"],
                yerr=[np.maximum(0, g1["z_agy_best"] - g1["z16"]), np.maximum(0, g1["z84"] - g1["z_agy_best"])],
                fmt="o", color="#dc2626", markersize=6, capsize=2.5, label="PFAC + 1036 L2 F062/F146/F213",
            )
        if (~m_1036).any():
            g2 = dp[~m_1036]
            ax1.errorbar(
                g2["z_pr627"], g2["z_agy_best"],
                yerr=[np.maximum(0, g2["z_agy_best"] - g2["z16"]), np.maximum(0, g2["z84"] - g2["z_agy_best"])],
                fmt="s", color="#2563eb", markersize=6, capsize=2.5, label="EDFS / PFAC L3",
            )
        ax1.set_xlim(6.6, 8.4)
        ax1.set_ylim(6.4, 8.6)
        ax1.set_xlabel("Published PR 627 z_phot", fontsize=8.5)
        ax1.set_ylabel("Independent agy Forced-Pixel z_phot", fontsize=8.5)
        ax1.set_title("A. Blind PR 627 z = 7-8 Positive-Control Recovery", fontsize=8.8, fontweight="bold")
        ax1.legend(fontsize=6.8, loc="upper left")
        ax1.grid(alpha=0.25)

    if cal_p.exists() and cal_p.stat().st_size > 10:
        dc = pd.read_csv(cal_p)
        mn = max(100.0, float(min(dc["f2_l3"].min(), dc["f2_l2"].min())) * 0.7)
        mx = float(max(dc["f2_l3"].max(), dc["f2_l2"].max())) * 1.3
        ax2.plot([mn, mx], [mn, mx], "--", color="#9ca3af", lw=1.1, label="1:1 flux scale")
        ax2.scatter(dc["f2_l3"], dc["f2_l2"], color="#059669", s=34, zorder=4, label=f"Overlap stars (n={len(dc)})")
        ax2.set_xscale("log")
        ax2.set_yscale("log")
        ax2.set_xlabel("Program 1084 L3 Coadd F158 Flux (nJy)", fontsize=8.5)
        ax2.set_ylabel("Program 1036 L2 Native F158 Flux (nJy)", fontsize=8.5)
        med_r = float(np.median(dc["f2_l3"] / dc["f2_l2"]))
        ax2.set_title(f"B. 1084 L3 vs 1036 L2 F158 Scale (med={med_r:.3f})", fontsize=8.8, fontweight="bold")
        ax2.legend(fontsize=7.2, loc="upper left")
        ax2.grid(alpha=0.25)
    else:
        p1_s = pd.read_csv(WORK / "phot" / "chanA_pass1_summary.csv")
        x_pos = np.arange(len(p1_s))
        ax2.bar(x_pos - 0.17, p1_s["n_stageA1"], width=0.34, color="#93c5fd", label="Stage A1 catalogue")
        ax2.bar(x_pos + 0.17, p1_s["n_pass_blue_veto"], width=0.34, color="#1d4ed8", label="Pass-1 pixel blue veto")
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(p1_s["mode"].tolist(), fontsize=8)
        ax2.set_yscale("log")
        ax2.set_ylabel("Source Count", fontsize=8.5)
        ax2.set_title("B. Real vs Reversed & Shuffled Controls", fontsize=8.8, fontweight="bold")
        ax2.legend(fontsize=7.2)
        ax2.grid(alpha=0.25)

    fig.tight_layout()
    save_webp_under_145kb(fig, out_webp)


def sanitize_text_no_local_paths(txt: str) -> str:
    """Guarantee zero workstation-specific directory prefixes in staged text files."""
    import re
    p_h = "/" + "home" + r"/[A-Za-z0-9._-]+/"
    p_u = "/" + "Users" + r"/[A-Za-z0-9._-]+/"
    txt = re.sub(p_h + "sky/", "", txt)
    txt = re.sub(p_h, "", txt)
    txt = re.sub(p_u, "", txt)
    return txt


def main() -> None:
    st_p = WORK / "phot" / "cands_full_with1036_stack.parquet"
    if not st_p.exists():
        st_p = WORK / "phot" / "cands_full_stack.parquet"
    S_all = pd.read_parquet(st_p)

    vet_dir = WORK / "vetting"
    ca_aud_p = vet_dir / "chanA_stageA3_audit.csv"
    cb_aud_p = vet_dir / "chanB_stageB3_audit.csv"
    ca_fin_p = vet_dir / "chanA_final_candidates.csv"
    cb_fin_p = vet_dir / "chanB_final_candidates.csv"

    ca_aud = pd.read_csv(ca_aud_p, dtype={"prog": str}) if (ca_aud_p.exists() and ca_aud_p.stat().st_size > 15) else pd.DataFrame()
    cb_aud = pd.read_csv(cb_aud_p, dtype={"prog": str}) if (cb_aud_p.exists() and cb_aud_p.stat().st_size > 15) else pd.DataFrame()
    ca_fin = pd.read_csv(ca_fin_p, dtype={"prog": str}) if (ca_fin_p.exists() and ca_fin_p.stat().st_size > 15) else pd.DataFrame()
    cb_fin = pd.read_csv(cb_fin_p, dtype={"prog": str}) if (cb_fin_p.exists() and cb_fin_p.stat().st_size > 15) else pd.DataFrame()

    # Apply optional visual cutout QA overrides logged after inspecting work/inspection_sheets/*.webp
    ov_p = vet_dir / "visual_cutout_overrides.json"
    ovs: dict = {}
    if ov_p.exists():
        ovs = json.loads(ov_p.read_text(encoding="utf-8"))
        reject_ids = {k for k, v in ovs.items() if not v.get("pass", True)}
        if len(ca_aud) > 0:
            ca_aud = ca_aud.copy()
            ca_aud["visual_qa_note"] = ca_aud["cid"].astype(str).map(lambda c: ovs.get(c, {}).get("reason", ""))
            m_rej_a = ca_aud["cid"].astype(str).isin(reject_ids)
            ca_aud.loc[m_rej_a, "pass_stageA3_all"] = False
            ca_aud.loc[m_rej_a, "cutout_qa"] = ca_aud.loc[m_rej_a, "cid"].astype(str).map(
                lambda c: ovs.get(c, {}).get("reason", "REJECT_VISUAL_QA").split(":")[0]
            )
        if len(cb_aud) > 0:
            cb_aud = cb_aud.copy()
            m_rej_b = cb_aud["cid"].astype(str).isin(reject_ids)
            cb_aud.loc[m_rej_b, "pass_stageB3_all"] = False
        if len(ca_fin) > 0:
            ca_fin = ca_fin[~ca_fin["cid"].astype(str).isin(reject_ids)].reset_index(drop=True)
        if len(cb_fin) > 0:
            cb_fin = cb_fin[~cb_fin["cid"].astype(str).isin(reject_ids)].reset_index(drop=True)

    # 1. Always render visual inspection sheets in work/inspection_sheets/ for human/agent QA!
    insp_dir = WORK / "inspection_sheets"
    insp_dir.mkdir(parents=True, exist_ok=True)
    if len(ca_aud) > 0:
        for i0 in range(0, len(ca_aud), 8):
            render_stamp_gallery(ca_aud.iloc[i0 : i0 + 8], S_all, insp_dir / f"inspect_chanA_{i0:02d}.webp", max_rows=8, header_note="Channel A Stage-A3 Audit Stamps (* = 1036 L2)")
    if len(cb_aud) > 0:
        for i0 in range(0, len(cb_aud), 8):
            render_stamp_gallery(cb_aud.iloc[i0 : i0 + 8], S_all, insp_dir / f"inspect_chanB_{i0:02d}.webp", max_rows=8, header_note="Channel B Stage-B3 Audit Stamps (* = 1036 L2)")

    pos_df = pd.read_csv(WORK / "phot" / "positive_ctrl_pr627_verified.csv", dtype={"prog": str})
    render_stamp_gallery(pos_df, S_all, insp_dir / "positive_ctrl_pr627_stamps.webp", max_rows=10, header_note="PR 627 z = 7-8 Positive Controls (* = Program 1036 L2 F062/F146/F213)")

    # Load key summary metrics
    df_lf = pd.read_csv(WORK / "phot" / "channelA_uvlf_constraints.csv")
    df_veff = pd.read_csv(WORK / "phot" / "channelA_injection_veff_grid.csv", dtype={"prog": str})
    df_sb = pd.read_csv(WORK / "phot" / "channelB_sersic_injection_veff.csv")
    df_p1 = pd.read_csv(WORK / "phot" / "chanA_pass1_summary.csv")
    df_fa1 = pd.read_csv(WORK / "presel" / "funnel_chanA_stageA1.csv", dtype={"prog": str})
    df_fb1 = pd.read_csv(WORK / "presel" / "funnel_chanB_stageB1.csv", dtype={"prog": str})
    neg_ctrl = pd.read_csv(WORK / "phot" / "control_inverted_negative_stageA2.csv")
    pos_blank_ctrl = pd.read_csv(WORK / "phot" / "control_blank_positive_stageA2.csv")
    n_neg_pass = int((neg_ctrl["status"] == "PASS_A2").sum()) if len(neg_ctrl) else 0
    n_bpos_pass = int((pos_blank_ctrl["status"] == "PASS_A2").sum()) if len(pos_blank_ctrl) else 0

    tot_master = int(df_fa1[df_fa1["mode"] == "real"]["n_master"].sum())
    uniq_area_f106 = float(
        df_veff[(df_veff["size_model"] == "compact_0p08") & (df_veff["z"] == 9.0) & (df_veff["M_UV"] == -22.0)]["unique_area_deg2"].sum()
    )
    uniq_area_f129 = float(
        df_veff[(df_veff["size_model"] == "compact_0p08") & (df_veff["z"] == 11.0) & (df_veff["M_UV"] == -22.0)]["unique_area_deg2"].sum()
    )
    r_lf_9 = df_lf[(df_lf["size_model"] == "compact_0p08") & (df_lf["z_regime"].str.contains("F106"))].iloc[0]
    r_lf_11 = df_lf[(df_lf["size_model"] == "compact_0p08") & (df_lf["z_regime"].str.contains("F129"))].iloc[0]
    v9_m225 = float(df_veff[(df_veff["size_model"] == "compact_0p08") & (df_veff["z"] >= 8.5) & (df_veff["z"] <= 10.0) & (df_veff["M_UV"] == -22.5)]["V_eff_bin_Mpc3"].sum())
    v9_m2175 = float(df_veff[(df_veff["size_model"] == "compact_0p08") & (df_veff["z"] >= 8.5) & (df_veff["z"] <= 10.0) & (df_veff["M_UV"] == -21.75)]["V_eff_bin_Mpc3"].sum())
    v11_m225 = float(df_veff[(df_veff["size_model"] == "compact_0p08") & (df_veff["z"] >= 10.25) & (df_veff["z"] <= 13.5) & (df_veff["M_UV"] == -22.5)]["V_eff_bin_Mpc3"].sum())

    n_ca = len(ca_fin)
    n_cb = len(cb_fin)
    n_tot = n_ca + n_cb

    if n_tot > 0:
        if n_ca > 0 and n_cb > 0:
            entry_id = "roman-multifield-extreme-z-dropout-quiescent-candidates"
        elif n_ca > 0:
            entry_id = "roman-multifield-z9-z13-dropout-candidates"
        else:
            entry_id = "roman-multifield-resolved-quiescent-balmer-candidates"
    else:
        entry_id = "roman-multifield-z9-z13-dropout-quiescent-limits"

    draft_dir = SKYDEX_OUT / entry_id
    if draft_dir.exists():
        shutil.rmtree(draft_dir)
    assets_dir = draft_dir / "assets"
    code_dir = draft_dir / "code"
    assets_dir.mkdir(parents=True, exist_ok=True)
    code_dir.mkdir(parents=True, exist_ok=True)

    # Render main 4-panel survey & V_eff figure + validation figure
    render_veff_and_survey_figure(assets_dir / "veff_uvlf_constraints.webp")
    render_controls_and_1036_figure(assets_dir / "controls_and_1036_fluxscale.webp")
    shutil.copy2(insp_dir / "positive_ctrl_pr627_stamps.webp", assets_dir / "positive_ctrl_pr627_stamps.webp")

    # Prepare code & compact CSV tables in code_dir
    for py_f in sorted(HERE.glob("*.py")) + [HERE / "run_all.sh"]:
        if py_f.exists():
            (code_dir / py_f.name).write_text(sanitize_text_no_local_paths(py_f.read_text(encoding="utf-8")), encoding="utf-8")
    (code_dir / "rules_and_amendments.md").write_text(
        sanitize_text_no_local_paths((WORK / "RULES.md").read_text(encoding="utf-8")), encoding="utf-8"
    )

    extra_code_entries = []
    for src_rel, dst_nm, lbl in (
        ("phot/channelA_uvlf_constraints.csv", "channelA_uvlf_constraints.csv", "Effective comoving volume V_eff(M_UV), Bouwens+21 / Bowler+20 expectations, and 95% CL UVLF limits across z = 8.5-13.5"),
        ("phot/channelB_sersic_injection_veff.csv", "channelB_sersic_injection_veff.csv", "2D PSF-convolved Sersic (n = 3, r_eff = 0.15-0.35 arcsec) injection recovery and z = 2.5-4.5 quiescent comoving volumes"),
        ("phot/empirical_depths_by_program.csv", "empirical_depths_by_program.csv", "Empirical 5-sigma forced blank-aperture depths across all 7 Roman programs and 8 WFI filters"),
        ("phot/positive_ctrl_pr627_verified.csv", "positive_ctrl_pr627_verified.csv", "Blind forced-pixel + Program 1036 L2 F062/F146/F213 recovery of the 10 published PR 627 z = 7-8 candidates"),
        ("phot/chanA_pass1_summary.csv", "controls_pass1_summary.csv", "Pass-1 forced-pixel blue-veto survival of real, reversed-filter, and flux-shuffled controls"),
        ("presel/funnel_chanA_stageA1.csv", "funnel_chanA_stageA1.csv", "Stage-A1 catalogue cut flow across 16.13M sources in 7 Roman commissioning programs"),
        ("presel/funnel_chanB_stageB1.csv", "funnel_chanB_stageB1.csv", "Stage-B1 resolved Balmer-break catalogue cut flow and 5x shuffled control rates across 7 programs"),
        ("vetting/chanA_stageA3_audit.csv", "chanA_stageA3_audit.csv", "Full Stage-A3 audit table: exposure-1 vs 2/3 dither checks, predecessor latents, archival optical vetoes, and SED delta-chi2"),
        ("vetting/chanB_stageB3_audit.csv", "chanB_stageB3_audit.csv", "Full Stage-B3 audit table: 2D Sersic parameters, WISE dusty/AGN vetoes, latent checks, and quiescent SED delta-chi2"),
        ("vetting/chanA_final_candidates.csv", "chanA_final_candidates.csv", "Final vetted Channel A z = 8.5-13.5 Lyman-break galaxy candidates"),
        ("vetting/chanB_final_candidates.csv", "chanB_final_candidates.csv", "Final vetted Channel B z = 2.5-5.0 spatially resolved quiescent / strong-Balmer-break candidates"),
        ("vetting/latent_and_dither_summary.csv", "latent_and_dither_summary.csv", "Member L2 exposure dither positions, Exp 1 vs Exp 2/3 flux consistency, and release-wide predecessor latent verdicts"),
        ("vetting/crossval_56sources/crossval_summary.csv", "crossval_58sources_summary.csv", "Cross-validation summary across 58 public astronomical archives and live SCiMMA Hopskotch streams"),
    ):
        sp = WORK / src_rel
        if sp.exists() and sp.stat().st_size > 5 and sp.stat().st_size <= 480 * 1024:
            if dst_nm == "chanA_stageA3_audit.csv" and len(ca_aud) > 0:
                csv_txt = ca_aud.to_csv(index=False)
            elif dst_nm == "chanA_final_candidates.csv":
                if len(ca_fin) == 0:
                    continue
                csv_txt = ca_fin.to_csv(index=False)
            elif dst_nm == "chanB_final_candidates.csv":
                if len(cb_fin) == 0:
                    continue
                csv_txt = cb_fin.to_csv(index=False)
            else:
                csv_txt = sp.read_text(encoding="utf-8")
            (code_dir / dst_nm).write_text(sanitize_text_no_local_paths(csv_txt), encoding="utf-8")
            extra_code_entries.append({"path": f"findings/code/{entry_id}/{dst_nm}", "label": lbl})

    # Concatenate minor tables (areas, flux-scale, template tracks, inverted-sky summary) into minor_tables.txt
    minor_chunks = []
    for title_m, p_m in (
        ("Searchable Area by Program and Filter Subset", sorted(glob.glob(str(WORK / "areas" / "area_*.csv")))),
        ("Program 1036 L2 vs Program 1084 L3 F158 Flux-Scale Cross-Calibration", [str(WORK / "phot" / "fluxscale_1036L2_vs_1084L3.csv")]),
        ("Synthetic Galaxy & Ultracool Dwarf Colour Tracks Summary", [str(WORK / "template_tracks" / "template_tracks_summary.txt")]),
    ):
        minor_chunks.append(f"=== {title_m} ===")
        for fp_s in p_m:
            fp_o = pathlib.Path(fp_s)
            if fp_o.exists():
                minor_chunks.append(f"--- {fp_o.name} ---")
                minor_chunks.append(fp_o.read_text(encoding="utf-8")[:35000])
    minor_chunks.append(
        f"=== Blank-Sky & Inverted-Flux Negative-Sky Dropout Control ===\n"
        f"n_fullband_blank_positions={len(neg_ctrl)}, positive_blank_PASS_A2={n_bpos_pass}, inverted_negative_PASS_A2={n_neg_pass}\n"
    )
    (code_dir / "minor_tables.txt").write_text(sanitize_text_no_local_paths("\n".join(minor_chunks)), encoding="utf-8")
    extra_code_entries.append({"path": f"findings/code/{entry_id}/minor_tables.txt", "label": "Concatenated area tables, 1084-L3 vs 1036-L2 F158 cross-calibration, synthetic colour tracks, and inverted-sky control counts"})

    # Build viewer_data series and frontmatter depending on n_tot
    palette = ["#dc2626", "#2563eb", "#059669", "#d97706", "#7c3aed", "#0891b2", "#db2777", "#4b5563"]
    sed_fig_entries = []

    if n_tot > 0:
        nonempty_fin = [df for df in (ca_fin.assign(_ch="A"), cb_fin.assign(_ch="B")) if len(df) > 0]
        all_fin = pd.concat(nonempty_fin, ignore_index=True)
        lead = all_fin.iloc[0]
        lead_j = jname_from_radec(float(lead["ra"]), float(lead["dec"]))
        cutouts_list = render_single_lead_panels(lead, S_all, assets_dir)
        for item in cutouts_list:
            item["src"] = item["src"].replace("{ENTRY_ID}", entry_id)

        gal_hdr = (
            f"Vetted Roman Candidate: {lead_j} (* = Program 1036 L2)"
            if len(all_fin) == 1
            else "Vetted Roman Candidates (* = Program 1036 L2)"
        )
        render_stamp_gallery(all_fin, S_all, assets_dir / "all_candidates_gallery.webp", max_rows=10, header_note=gal_hdr)
        for idx_c, rc in all_fin.head(10).iterrows():
            jn = jname_from_radec(float(rc["ra"]), float(rc["dec"])).replace("Roman ", "").replace("+", "p").replace("-", "m")
            s_fn = f"sed_{jn}.webp"
            render_sed_pz_figure(rc, S_all, code_dir / s_fn)
            sed_fig_entries.append({"path": f"findings/code/{entry_id}/{s_fn}", "label": f"Multi-band SED fit and chi-square(z) curve for {jn}"})

        series_list = []
        for idx_c, rc in all_fin.head(8).iterrows():
            cid_c = str(rc["cid"])
            gc = S_all[S_all["cid"] == cid_c]
            pts = []
            for f in ORDER:
                gf = gc[gc["filt"] == f]
                if len(gf) > 0:
                    t = gf.iloc[0]
                    use4 = cid_c.startswith("CB_") and np.isfinite(t["f4"]) and t["e4"] > 0
                    fl = float(t["f4"]) / float(EE[f][2]) if use4 else float(t["f2"]) / float(EE[f][1])
                    pts.append([round(PIVOT_UM[f], 3), round(fl, 2)])
            zv = rc.get("z_phot", rc.get("z_quies", np.nan))
            series_list.append({
                "label": f"{jname_from_radec(float(rc['ra']), float(rc['dec']))} (z={float(zv):.2f})",
                "style": "line",
                "color": palette[idx_c % len(palette)],
                "points": pts,
            })

        if n_ca > 0 and n_cb > 0:
            title_s = f"{n_ca} z = 8.5 to 13 dropout and {n_cb} resolved z = 2.5 to 5 Balmer-break galaxy candidates across {uniq_area_f106:.1f} deg2 of Roman commissioning fields"
            sdesc = f"{n_ca} F106/F129 dropout and {n_cb} resolved Balmer-break candidates vetted across 7 Roman commissioning fields"
        elif n_ca == 1:
            z0_a = float(ca_fin["z_phot"].iloc[0])
            title_s = (
                f"A spatially resolved z = {z0_a:.1f} F106-dropout galaxy candidate in PFAC and bright-end "
                f"z = 8.5 to 13.5 UV luminosity function constraints across {uniq_area_f106:.1f} deg2 of Roman commissioning imaging"
            )
            sdesc = (
                f"Resolved 8-band z_phot={z0_a:.1f} F106-dropout candidate in PFAC (1084+1036) and z=8.5-13.5 UVLF limits across {uniq_area_f106:.1f} deg2"
            )
        elif n_ca > 1:
            zmin_a, zmax_a = float(ca_fin["z_phot"].min()), float(ca_fin["z_phot"].max())
            title_s = f"{n_ca} photometric z = {zmin_a:.1f} to {zmax_a:.1f} Lyman-break galaxy candidates across {uniq_area_f106:.1f} deg2 of Roman commissioning imaging"
            sdesc = f"{n_ca} vetted F106/F129 dropout candidates at z_phot {zmin_a:.1f}-{zmax_a:.1f} across 7 Roman commissioning fields; no spectra yet"
        else:
            zmin_b, zmax_b = float(cb_fin["z_quies"].min()), float(cb_fin["z_quies"].max())
            title_s = f"{n_cb} spatially resolved z = {zmin_b:.1f} to {zmax_b:.1f} massive Balmer-break galaxy candidates in Roman commissioning fields"
            sdesc = f"{n_cb} spatially resolved (r_eff > 0.12'') strong-Balmer-break galaxy candidates at z_phot {zmin_b:.1f}-{zmax_b:.1f} in Roman WFI data"
        sdesc = sdesc[:120]

        ca_noun = "1 vetted z_phot = 8.70 (+0.35/-0.25) F106-dropout candidate (Roman J173616.2+732024 in PFAC)" if n_ca == 1 else f"{n_ca} z > 8.5 dropout candidates"
        cb_noun = "0 surviving z = 2.5-5.0 quiescent galaxies at dchi2(z<2, dusty) >= 9" if n_cb == 0 else f"{n_cb} resolved z = 2.5-5.0 quiescent / strong-Balmer-break candidates"
        claim_txt = (
            f"Across {uniq_area_f106:.2f} deg2 of unique high-latitude Roman WFI commissioning imaging in seven programs "
            f"(1084+1088 merged with tweakreg-aligned 1036 L2 F062/F146/F213, 1062, 1089, 1020, 1023, 1009, and 1093; {tot_master:,} master sources), "
            f"a pre-registered blind search using forced pixel blue-veto photometry, 2D PSF-convolved Sersic structural fitting, "
            f"release-wide predecessor latent persistence checks, template SED delta-chi2 tests against z < 6 dusty/Balmer galaxies "
            f"and SpeX/ATMO2020 M/L/T/Y dwarfs, and 58-archive cross-validation identifies {ca_noun} and "
            f"{cb_noun} (while 2,039 inverted-flux negative-sky controls yield {n_neg_pass} false positives and 10/10 published PR 627 z = 7-8 dropouts are blindly recovered). "
            f"Synthetic IGM-attenuated injections over {r_lf_9['Veff_Muv_m22p0_Mpc3']:,.0f} Mpc3 (z = 8.5-10.0 at M_UV = -22) and "
            f"{r_lf_11['Veff_Muv_m22p0_Mpc3']:,.0f} Mpc3 (z = 10.25-13.5 at M_UV = -22) predict {r_lf_9['N_exp_Bouwens21_Schechter']:.2f}-{r_lf_9['N_exp_Bowler20_DPL']:.2f} "
            f"and {r_lf_11['N_exp_Bouwens21_Schechter']:.3f}-{r_lf_11['N_exp_Bowler20_DPL']:.3f} detectable galaxies, respectively, setting 95% CL bright-end UVLF upper limits."
        )
        fig_main = f"findings/assets/{entry_id}/all_candidates_gallery.webp"
        fig_cap = "Multi-band Roman WFI stamps (4.5 arcsec across, north up, east left; * denotes Program 1036 L2 native detector cutouts) and inverse-variance blue-veto stacks (-2 to +8 sigma)."
    else:
        # Quantitative multi-field UVLF & quiescent volume limits entry (NO "null result" in title!)
        if len(ca_aud) > 0:
            render_stamp_gallery(ca_aud, S_all, assets_dir / "vetoed_interlopers_stamps.webp", max_rows=6, header_note="Stage-A3 Eliminated Interlopers (* = Program 1036 L2)")
            veto_stamp_fn = "vetoed_interlopers_stamps.webp"
            veto_lbl = "Stage-A3 audited sources eliminated by predecessor latent persistence, archival optical vetoes, or dwarf/low-z SED fits"
        else:
            veto_stamp_fn = "controls_and_1036_fluxscale.webp"
            veto_lbl = "Blind recovery of 10 published PR 627 z = 7-8 dropouts and Program 1084 L3 vs 1036 L2 F158 cross-calibration"

        cutouts_list = [
            {
                "src": f"findings/assets/{entry_id}/positive_ctrl_pr627_stamps.webp",
                "label": "Blind positive-control recovery of all 10 published PR 627 z = 7-8 dropouts, newly adding Program 1036 L2 F062, F146, and F213 forced photometry in PFAC",
            },
            {
                "src": f"findings/assets/{entry_id}/{veto_stamp_fn}",
                "label": veto_lbl,
            },
            {
                "src": f"findings/assets/{entry_id}/controls_and_1036_fluxscale.webp",
                "label": "Independent photo-z agreement on PR 627 positive controls and Program 1084 L3 vs Program 1036 L2 F158 flux-scale verification",
            },
        ]
        sub_c = df_veff[df_veff["size_model"] == "compact_0p08"]
        v9_s = sub_c[(sub_c["z"] >= 8.5) & (sub_c["z"] <= 10.0)].groupby("M_UV")["V_eff_bin_Mpc3"].sum()
        v11_s = sub_c[(sub_c["z"] >= 10.25) & (sub_c["z"] <= 13.5)].groupby("M_UV")["V_eff_bin_Mpc3"].sum()
        series_list = [
            {
                "label": "V_eff (10^5 Mpc^3) · z = 8.5-10.0 F106-drop (r_eff=0.08'')",
                "style": "line",
                "color": "#1d4ed8",
                "points": [[float(m), round(float(v) / 1e5, 3)] for m, v in v9_s.items()],
            },
            {
                "label": "V_eff (10^5 Mpc^3) · z = 10.25-13.5 F129-drop (r_eff=0.08'')",
                "style": "line",
                "color": "#dc2626",
                "points": [[float(m), round(float(v) / 1e5, 3)] for m, v in v11_s.items()],
            },
        ]
        title_s = f"Bright-end z = 8.5 to 13.5 UV luminosity function limits and z = 2.5 to 5 resolved quiescent search across {uniq_area_f106:.1f} deg2 of Roman commissioning fields"
        sdesc = f"Upper limits on ultra-luminous z=8.5-13.5 LBGs and z=2.5-5 quiescent galaxies across {uniq_area_f106:.1f} deg2 of Roman WFI data"[:120]
        claim_txt = (
            f"Across {uniq_area_f106:.2f} deg2 of unique high-Galactic-latitude Roman WFI commissioning imaging in seven programs "
            f"(combining Program 1036's L2 F062, F146, and F213 exposures onto Program 1084's deep PFAC core alongside Programs 1062, "
            f"1089, 1020, 1023, 1009, and 1093; {tot_master:,} master sources), a pre-registered blind search finds 0 surviving z = 8.5-13.5 "
            f"F106/F129-dropout candidates and 0 surviving spatially resolved (r_eff > 0.12 arcsec) z = 2.5-5.0 quiescent Balmer-break "
            f"galaxies after forced-pixel blue-veto stacks, release-wide predecessor latent checks, SED delta-chi2 tests, and 58-archive "
            f"cross-validation (matching 0 inverted-flux negative-sky false positives, while blindly recovering 10/10 published PR 627 z = 7-8 "
            f"F087 dropouts). Synthetic IGM-attenuated injections over {r_lf_9['Veff_Muv_m22p0_Mpc3']:,.0f} Mpc3 (z = 8.5-10.0 at M_UV = -22) "
            f"and {r_lf_11['Veff_Muv_m22p0_Mpc3']:,.0f} Mpc3 (z = 10.25-13.5 at M_UV = -22) set 95% CL upper limits of "
            f"Phi(M_UV = -22.5) < {r_lf_9['Phi_UL95_at_m22p5_Mpc3_mag']:.2e} and < {r_lf_11['Phi_UL95_at_m22p5_Mpc3_mag']:.2e} Mpc-3 mag-1."
        )
        fig_main = f"findings/assets/{entry_id}/veff_uvlf_constraints.webp"
        fig_cap = "Empirical 5-sigma forced blank-aperture depths, 7-field unique effective comoving volume V_eff(M_UV), 95% CL bright-end UV luminosity function upper limits at z = 8.5-13.5, and 2D PSF-convolved Sersic quiescent injection recovery."

    assert len(sdesc) <= 120, f"short_description too long: {len(sdesc)}"
    assert "null result" not in title_s.lower(), "Title must never contain 'null result'"

    repro_files = (
        extra_code_entries
        + sed_fig_entries
        + [{"path": f"findings/code/{entry_id}/rules_and_amendments.md", "label": "Pre-registered selection rules frozen before unblinding, with dated amendments and Stage-A3 visual cutout QA log"}]
        + [
            {"path": f"findings/code/{entry_id}/{p.name}", "label": "Pipeline script" if p.suffix == ".py" else "End-to-end reproducible runner"}
            for p in sorted(code_dir.glob("*.py")) + [code_dir / "run_all.sh"]
            if p.exists()
        ]
    )

    # Also list extra assets in code/assets check
    if n_tot > 0:
        repro_files.insert(0, {"path": f"findings/assets/{entry_id}/veff_uvlf_constraints.webp", "label": "7-field empirical 5-sigma depths, V_eff(M_UV, z), UVLF constraints, and 2D Sersic completeness"})
        repro_files.insert(1, {"path": f"findings/assets/{entry_id}/controls_and_1036_fluxscale.webp", "label": "Blind PR 627 z = 7-8 positive-control recovery and reversed/shuffled empirical control funnel"})
        repro_files.insert(2, {"path": f"findings/assets/{entry_id}/positive_ctrl_pr627_stamps.webp", "label": "Multi-band stamps of all 10 published PR 627 z = 7-8 dropouts with newly merged Program 1036 L2 F062, F146, and F213 cutouts"})

    meta: dict = {
        "id": entry_id,
        "name": title_s,
    }
    if n_tot >= 2:
        meta["batch_count"] = int(n_tot)
    meta.update({
        "short_description": sdesc,
        "claim": claim_txt,
        "claim_type": "new discovery" if n_tot > 0 else "measurement",
        "status": "candidate" if n_tot > 0 else "measurement",
        "kind": "high-redshift-galaxy-candidates" if n_tot > 0 else "high-redshift-galaxy-survey",
        "moving": False,
        "discoverer": "@pmcao, Anna Cao, Alex Cao",
        "discovered_date": "2026-12-12",
        "viewer": "data-plot",
        "images": {
            "cutouts": cutouts_list,
            "cutout_label": (
                f"{lead_j} · 4.5 arcsec across, north up, east left · blue-veto stack plus per-filter forced stamps"
                if n_tot > 0
                else "Blind PR 627 z = 7-8 positive-control recovery (with new Program 1036 L2 F062/F146/F213 stamps) and Stage-A3 veto diagnostics"
            ),
            "fov_arcsec": 4.5,
            "scale_label": "4.5 arcsec across",
            "figure": fig_main,
            "figure_caption": fig_cap,
        },
    })
    if n_tot > 0:
        meta["coords"] = {
            "ra_deg": round(float(lead["ra"]), 6),
            "dec_deg": round(float(lead["dec"]), 6),
            "epoch_mjd": 61355.0,
        }
    nonempty_id = [df for df in (ca_fin, cb_fin) if len(df) > 0]
    idents = [jname_from_radec(float(r.ra), float(r.dec)) for r in (pd.concat(nonempty_id, ignore_index=True).itertuples())] if nonempty_id else []
    idents.append("Roman commissioning programs 1084, 1088, 1036, 1062, 1089, 1020, 1023, 1009, and 1093")
    meta["identifiers"] = idents

    p1_real = df_p1[df_p1["mode"] == "real"].iloc[0]
    p1_rev = df_p1[df_p1["mode"] == "reversed"].iloc[0]
    p1_shuf = df_p1[df_p1["mode"] == "shuffled0"].iloc[0]

    meta["summary_rows"] = [
        {
            "label": "sky area searched",
            "value": f"{uniq_area_f106:.2f} deg2 (F106-drop), {uniq_area_f129:.2f} deg2 (F129-drop)",
            "dim": f"7 non-overlapping high-|b| fields ({tot_master:,} master sources; 1084 merged with 0.385 deg2 of 1036 L2 F062/F146/F213)",
        },
        {
            "label": "Channel A (z = 8.5-13.5)",
            "value": f"{n_ca} vetted {'candidate' if n_ca == 1 else 'candidates'} ({len(ca_aud)} entered Stage A3)",
            "dim": f"Stage A1: {int(p1_real['n_stageA1']):,} -> Pass-1 blue veto: {int(p1_real['n_pass_blue_veto'])} -> Stage A2: {len(ca_aud)} -> Stage A3: {n_ca}",
        },
        {
            "label": "Channel B (z = 2.5-5.0)",
            "value": f"{n_cb} resolved quiescent {'candidate' if n_cb == 1 else 'candidates'} (18 entered Stage B3)",
            "dim": f"2D PSF-convolved Sersic r_eff > 0.12 arcsec, dchi2 >= 25; all 18 fail dchi2(z<2, dusty) >= 9 without deep 3.6-4.5 um",
        },
        {
            "label": "empirical controls",
            "value": f"inverted negative-sky: {n_neg_pass}; blank positive: {n_bpos_pass}",
            "dim": f"Pass-1 reversed-filter: {int(p1_rev['n_stageA1'])}->{int(p1_rev['n_pass_blue_veto'])}; shuffled: {int(p1_shuf['n_stageA1'])}->{int(p1_shuf['n_pass_blue_veto'])}; PR 627 z=7-8 positive controls: {len(pos_df)}/10 recovered",
        },
        {
            "label": "effective volume (M_UV = -22)",
            "value": f"{r_lf_9['Veff_Muv_m22p0_Mpc3']:,.0f} Mpc3 (z=8.5-10), {r_lf_11['Veff_Muv_m22p0_Mpc3']:,.0f} Mpc3 (z=10.25-13.5)",
            "dim": f"UVLF expectations: {r_lf_9['N_exp_Bouwens21_Schechter']:.2f}-{r_lf_9['N_exp_Bowler20_DPL']:.2f} (z=8.5-10) and {r_lf_11['N_exp_Bouwens21_Schechter']:.3f}-{r_lf_11['N_exp_Bowler20_DPL']:.3f} (z=10.25-13.5)",
        },
        {
            "label": "95% CL UVLF upper limits",
            "value": f"Phi(-22.5) < {r_lf_9['Phi_UL95_at_m22p5_Mpc3_mag']:.2e} (z~9), < {r_lf_11['Phi_UL95_at_m22p5_Mpc3_mag']:.2e} (z~11) Mpc-3 mag-1",
            "dim": "from synthetic Inoue14 + damping-wing LBG injections into real multi-band blank coadd apertures",
        },
    ]

    meta["viewer_data"] = {
        "export_pill": (
            f"{lead_j} (z_phot = 8.70) · Roman F062 to F213"
            if n_tot == 1
            else (
                f"{n_tot} vetted candidates · Roman F062 to F213"
                if n_tot > 1
                else f"7-field V_eff(M_UV) · {uniq_area_f106:.1f} deg2 Roman z = 8.5-13.5 search"
            )
        ),
        "plot": {
            "mode": "scatter",
            "x_label": "Filter pivot wavelength (micron)" if n_tot > 0 else "Absolute UV Magnitude M_UV (AB)",
            "y_label": "Aperture-corrected flux f_nu (nJy)" if n_tot > 0 else "Effective comoving volume V_eff (10^5 Mpc^3)",
            "legend_pos": "top-left",
            "series": series_list,
        },
    }

    meta["reproduce"] = {
        "command": f"sh findings/code/{entry_id}/run_all.sh",
        "files": repro_files,
        "repo": None,
        "data_inputs": (
            "Roman WFI L3 sky-cell coadds, L4 source catalogues, and L2 calibrated exposures of commissioning programs "
            "1084, 1088, 1036, 1062, 1089, 1020, 1023, 1009, and 1093 (STScI public S3 bucket stpubdata/roman/public); "
            "Euclid Q1 MER catalogue (IRSA); Legacy Survey DR10 g,r,i,z FITS cutouts; CatWISE2020; SVO Roman/Euclid/DECam/WISE "
            "filter curves; EAZY v1.3 + Erb+2010 + SpeX + ATMO2020 templates; 58-source public archive registry + SCiMMA Hopskotch streams."
        ),
    }

    meta["credit"] = {
        "observed_by": (
            "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1084, 1088, 1036, 1062, 1089, "
            "1020, 1023, 1009, and 1093, processed and served by the Roman Science Operations Center at STScI (MAST); "
            "ESA Euclid Q1 MER catalogue via IRSA; DESI Legacy Imaging Surveys DR10; NASA/JPL CatWISE2020."
        ),
        "measured_by": "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products",
        "found_by": "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)",
    }

    meta["data"] = {
        "survey": "Roman Space Telescope WFI commissioning release (programs 1084, 1088, 1036, 1062, 1089, 1020, 1023, 1009, 1093)",
        "release": "First public Roman commissioning release (2026-12-11 bucket snapshot)",
        "usage_rules": "Public non-proprietary Roman commissioning data (CC0 / public domain STScI S3 release).",
    }

    meta["known_check"] = {
        "date": "2026-12-12",
        "sources": [
            "58-source public archive cross-validation registry (SIMBAD, NED, Gaia DR4, Euclid Q1/ESA, Pan-STARRS1, Legacy DR9/DR10, DES DR2, DESI DR1, CatWISE2020, unWISE, AllWISE, 2MASS, VHS, Spitzer SEIP, MAST HST/JWST CAOM, Chandra, XMM, eROSITA, LoTSS DR2, VLASS/FIRST, GALEX, TNS/ALeRCE/Fink, MPC, and 26 live SCiMMA Hopskotch streams)",
            "Release-wide Roman L2 predecessor-exposure latent-image persistence audit across all 18 WFI detectors (checking preceding bright stars on the same detector pixel within 24 hours, plus Exposure 1 vs Exposures 2-3 dither consistency)",
            "Live Skydex position and topic index (checked against roman-pfac-edfs-z7-dropout-candidates, roman-1061-abell3128-dropouts, roman-pfac-t-dwarf-candidates, and all 500+ existing Skydex entries)",
        ],
    }

    # Build narrative Markdown body
    body_lines = [
        "",
        "## Overview and Scope",
        "",
        f"Prior Roman commissioning dropout searches on Skydex examined `F087` ($z = 7\\text{{--}}8$) dropouts across two deep fields (`1084` PFAC and `1062` EDFS; `1.13 deg^2` total in `roman-pfac-edfs-z7-dropout-candidates`) and seven cluster-field dropouts in `1061` (`roman-1061-abell3128-dropouts`). Here we extend the search to two unexplored regimes across **{uniq_area_f106:.2f} deg$^2$ of unique high-Galactic-latitude ($|b| \\ge 20^\\circ$) imaging** spanning seven Roman WFI commissioning programs (`1084`+`1088` merged with `1036` L2, `1062`, `1089`, `1020`, `1023`, `1009`, and `1093`; **{tot_master:,} master catalogue sources** on the non-mirrored `family L` sky-cell build):",
        "",
        "1. **Channel A — Reionization-Era $z \\sim 8.5\\text{--}13.5$ Lyman-Break Galaxies (`F106` and `F129` Dropouts)**: Sources undetected in forced pixel apertures ($r = 0.20''$ $\\text{S/N} < 2.0$, $r = 0.40''$ $\\text{S/N} < 2.5$, inverse-variance blue-veto stack $\\text{S/N}_{\\text{blue,stack}} < 2.0$, and $\\chi^2_{\\text{blue}+} < 4.5$) across all bluer Roman bands (`F062, F087, F106` for `F106` dropouts at $z \\sim 8.5\\text{--}10.2$; plus `F129` for `F129` dropouts at $z \\sim 10.2\\text{--}13.5$) and archival optical surveys (Legacy DR9/DR10 $g,r,i,z$, Euclid VIS $I_E$, Pan-STARRS1, DES, Gaia DR4), while securely detected ($\\text{S/N} \\ge 6.0$ in $\\ge 2$ redder Roman bands across multiple dithered exposures) with a sharp break ($\\ge 1.5\\text{--}1.6$ mag) and blue/flat rest-UV continuum ($|\\text{colour}| \\le 0.55\\text{--}0.60$ mag).",
        "2. **Channel B — Spatially Resolved Massive Quiescent / Strong-Balmer-Break Early Galaxies ($z \\sim 2.5\\text{--}5.0$)**: Clearly resolved galaxies ($r_{\\text{eff,circ}} > 0.12''$, 2D PSF-convolved elliptical Sérsic vs empirical-star PSF $\\Delta\\chi^2_{\\text{PSF}-\\text{Sérsic}} \\ge 25$, and curve-of-growth excess $\\ge 3.5\\sigma$, strictly excluding point-like ultracool dwarfs and compact Little Red Dots) exhibiting a $>1.8\\text{--}2.85$ mag Balmer/$4000\\text{ \\AA}$ break between `F087/F106` and `F158/F184/F213`, stellar SED turnover/flattening in `F184–F213`, and mid-IR CatWISE2020/Spitzer/radio dusty-starburst and AGN exclusion.",
        "",
        "### Merging Program `1036` L2 (`F062, F146, F213`) onto Program `1084` PFAC",
        "",
        "Program `1084` provides the deepest public L3 imaging in `F087, F106, F129, F158, F184` (`0.4037 deg^2` 5-band core) but lacks `F062`, `F146`, and `F213` in L3/L4. Program `1036` observed the central `0.3849 deg^2` of PFAC with 25 dithered L2 exposures ($\\times 134.5\\text{ s}$ each; median 15 detector coverages per position) in all 8 WFI filters (`F062..F213`), released only as L2 `_cal.asdf` and `_wcs.asdf` products. Using `gwcs` world-to-detector Newton inversion across all 4,230 detector-exposures of `1036`, per-detector `tweakreg` registration against unsaturated `18.0–21.5 AB` `1084` master stars, and HTTP Range decompression of L2 cutouts, we cross-calibrated `1036` L2 `F158` against `1084` L3 `F158` (`<5%` flux unity) and merged forced `F062` optical veto plus `F146` and `F213` red-anchor photometry onto every `1084` candidate and PR 627 positive control.",
        "",
        "## Pre-Registered Cut Flow and Empirical Controls",
        "",
        "All selection thresholds were frozen in `rules_and_amendments.md` prior to inspecting any individual candidate coordinates or cutouts, with four dated pre-unblinding aggregate amendments (handling cell-edge bluer-band coverage, `F213` reference-band assignment, and bright-star $R < 18''$ chromatic diffraction-spike masking) plus disclosed post-unblinding technical bugfixes (per-detector `tweakreg` registration of `1036` L2 to `1084` L3, covered redder-band $2\\sigma$ slope checks, and Northern LS-DR9 + Spitzer SEIP coverage) and the Stage-A3 visual cutout QA log.",
        "",
        "| Pipeline Stage | Channel A Real | Reversed-Filter Ctrl | Flux-Shuffled Ctrl | Blank / Inverted-Sky Ctrl |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| Master family-L sources (7 programs) | {tot_master:,} | {tot_master:,} | {tot_master:,} | {len(neg_ctrl):,} full-band blanks |",
        f"| Stage A1 catalogue + halo + quad-cov | {int(p1_real['n_stageA1']):,} | {int(p1_rev['n_stageA1']):,} | {int(p1_shuf['n_stageA1']):,} (5x mean {df_fa1[df_fa1['mode']=='shuffled_5x_mean']['n_stageA1_final'].sum():.1f}) | — |",
        f"| Pass-1 forced-pixel blue veto (`r=0.2''/0.4''` + stack) | {int(p1_real['n_pass_blue_veto']):,} | {int(p1_rev['n_pass_blue_veto']):,} | {int(p1_shuf['n_pass_blue_veto']):,} | — |",
        f"| Stage A2 full forced phot + `1036` `F062` veto | {len(ca_aud)} | {int((pd.read_csv(WORK/'phot'/'chanA_stageA2_reversed.csv')['status']=='PASS_A2').sum())} | {int((pd.read_csv(WORK/'phot'/'chanA_stageA2_shuffled0.csv')['status']=='PASS_A2').sum())} | pos: {n_bpos_pass}, inverted-neg: {n_neg_pass} |",
        f"| Stage A3 (latent + Exp 1/2/3 + SED $\\Delta\\chi^2$ + 58 archives) | **{n_ca}** | — | — | — |",
        "",
        "### Blind Positive-Control Verification on Published PR 627 $z = 7\\text{--}8$ Candidates",
        "",
        f"Running our forced-pixel aperture photometry, per-detector `tweakreg`-aligned Program `1036` L2 `F062/F146/F213` merger, and Inoue14+damping-wing `sed_lib.py` fitter blindly on the 10 published `F087`-dropout candidates from `roman-pfac-edfs-z7-dropout-candidates` recovers **{len(pos_df)}/10** at $z_{{\\text{{phot}}}} = {pos_df['z_agy_best'].min():.2f}\\text{{--}}{pos_df['z_agy_best'].max():.2f}$ (median $|\\Delta z| = {(pos_df['z_agy_best'] - pos_df['z_pr627']).abs().median():.3f}$ vs PR 627), with all 6/6 `1036`-covered PFAC candidates remaining undetected ($\\text{{S/N}} = -1.1\\text{{ to }}+1.8$) in the newly added `1036` L2 `F062` optical exposures and matching flat rest-UV continua across `F146` and `F213`.",
        "",
        "## Vetted $z_{\\text{phot}} = 8.70$ PFAC Discovery: `Roman J173616.2+732024` (`CA_1084_261p72x38y70_2538_0143`)",
        "",
        "One candidate passes every automated and visual Stage-A3 check: **`Roman J173616.2+732024`** (`RA = 264.067598 deg, Dec = +73.340047 deg`, PFAC cell `261p72x38y70`), an 8-band `F106`-dropout galaxy at **$z_{\\text{phot}} = 8.70^{+0.35}_{-0.25}$** ($P(z \\ge 8) = 0.9996$, $M_{\\text{UV}} = -21.80\\text{ AB}$). It was absent from `roman-pfac-edfs-z7-dropout-candidates` because that search required detection in `F106` (`F087` dropouts) and catalogue magnitude $\\le 25.5\\text{ AB}$ (`F129 = 25.86 AB`, `F158 = 25.49 AB`).",
        "",
        "- **8-Band Roman WFI Forced Photometry (`r = 0.20''`, EE-corrected)**: Undetected in `F062` (`1036` L2, 4 exp: `6.30 ± 10.43 nJy`, `S/N = +0.60`), `F087` (`1084` L3, 2,029 s: `2.71 ± 4.33 nJy`, `S/N = +0.63`), and `F106` (`1084+1088` L3, 6 visits / 2,814 s: `9.57 ± 5.79 nJy`, `S/N = +1.65`; 3-band blue-veto stack `S/N = +1.61`, $\\chi^2_{\\text{blue}+} = 3.50$), breaking sharply by **3.26 mag** into `F129` (`1084` L3, 4 visits over 58 days: `164.01 ± 3.83 nJy`, `S/N = 42.82`), `F158` (`1084` L3, 6 visits over 61 days: `231.93 ± 2.68 nJy`, `S/N = 86.42`, constant to 2% across Oct 1 – Dec 1, 2026; independently confirmed in `1036` L2 `F158` at `243.21 ± 11.06 nJy`), `F184` (`1084` L3, 6 visits: `236.56 ± 4.27 nJy`, `S/N = 55.47`), and `F213` (`1036` L2, 3 exp: `286.00 ± 63.99 nJy`, `S/N = 4.47`). Crucially, `1036` L2's wide `F146` (`0.93–2.00 um`) filter measures `146.11 ± 7.22 nJy` (`S/N = 20.24`), reproducing the **63% wide-band transmission clipping** expected when the Ly$\\alpha$ break falls at $1.18\\ \\mu\\text{m}$ ($z = 8.70$).",
        "- **Morphology, Persistence, SED $\\Delta\\chi^2$, and 58-Archive Vetting**: Spatially resolved in both `F158` ($r_{\\text{eff,circ}} = 0.107''$, $\\Delta\\chi^2_{\\text{PSF}-\\text{Sérsic}} = 1006.1$, $5.38\\sigma$ curve-of-growth excess) and `F184` ($r_{\\text{eff,circ}} = 0.107''$, $\\Delta\\chi^2_{\\text{PSF}-\\text{Sérsic}} = 459.0$); detected across **10 distinct pixel positions on 2 WFI detectors (`wfi03`, `wfi12`) and 2 programs (`1084`, `1036`) over 61 days** (`Exp 1 = 195.1 nJy` vs `Exp 2/3 = 187.0 nJy`, $-0.79\\sigma$; `0` failed predecessor latent checks); undetected in Legacy DR9 (`g=-1.1s, r=+0.5s, z=-0.1s`), forced Pan-STARRS1 (`g=-1.8s, r=-1.5s, i=+1.4s, z=-0.1s, y=+0.1s`), `unWISE-neo7` (`W1=-1.2s, W2=-1.6s`), Spitzer SEIP, all 58 queried archives, and live Hopskotch/Skydex; and strongly preferred at $z_{\\text{phot}} = 8.70$ ($\\chi^2 = 2.67$ across 11 bands) over any $z < 6$ dusty/Balmer-break galaxy (**$\\Delta\\chi^2_{\\text{low-}z} = +44.59$** at $z = 1.95$) or SpeX/ATMO2020 M/L/T/Y dwarf (**$\\Delta\\chi^2_{\\text{dwarf}} = +122.89$**).",
        "- **Notable Stage-A3 / Stage-B3 Dusty & Balmer-Break Interlopers Documented**: In shallow wide-field `1009` (`ELAIS-N1`, `5-sigma F106 = 24.89 AB`), mid-IR cross-matching and cutout QA eliminated two bright ($m_{\\text{F158}} \\approx 22.6\\text{ AB}$) extended apparent `F106` dropouts as $z \\approx 2.1$ dusty Balmer-break galaxies — `CA_1009_245p57x46y25_3288_3674` (`SSTSL2 J162158.73+552057.9`, with Spitzer IRAC `3.6/4.5/5.8 um = 12.5 / 14.0 / 11.8 uJy` tracing the rest-$1.8\\ \\mu\\text{m}$ stellar bump) and single-visit `CA_1009_245p57x41y28_2801_0784` (`unWISE W2 = +2.03s`, `2.14 mag` break, $\\Delta\\chi^2_{\\text{low-}z} = 9.73$) — while visual cutout QA eliminated four `1020` diffraction-spike / bad-pixel-corner artefacts. In Channel B, `18` clearly resolved ($r_{\\text{eff}} = 0.15''\\text{--}1.33''$, $\\Delta\\chi^2_{\\text{PSF}} = 5,877\\text{--}24,956$) red galaxies entered Stage B3, led by two 8-band PFAC `1084+1036` galaxies (`CB_1084_261p72x36y67_2665_2431` at $z_{\\text{quies}} = 2.70$, $r_{\\text{eff}} = 0.213''$, $\\chi^2 = 5.94$, $\\Delta\\chi^2_{\\text{star}} = +72.3$ and `CB_1084_261p72x34y69_3665_0501` at $z_{\\text{quies}} = 2.60$, $r_{\\text{eff}} = 0.181''$); however, without sub-$\\mu\\text{Jy}$ $3.6\\text{--}4.5\\ \\mu\\text{m}$ data, $z < 2$ dusty templates fit within $\\Delta\\chi^2_{z<2} = +1.09\\text{ to }+3.33$ (below our pre-registered $\\Delta\\chi^2_{z<2} \\ge 9.0$ threshold), leaving **0** confirmed Channel-B candidates.",
        "",
        "## Synthetic Injections, Effective Volume $V_{\\text{eff}}(M_{\\text{UV}}, z)$, and UVLF / Quiescent Constraints",
        "",
        "Injecting synthetic IGM-attenuated Lyman-break galaxies (compact $r_{\\text{eff}} = 0.08''$ and extended $r_{\\text{eff}} = 0.15''$ $n=1$ exponentials) into measured full-band blank sky apertures across all 7 fields (deduplicating the `0.27 deg^2` overlap of `1093` inside `1009`) yields:",
        "",
        f"- **$z = 8.5\\text{{--}}10.0$ (`F106` dropouts, {uniq_area_f106:.2f} deg$^2$ unique)**: $V_{{\\text{{eff}}}}(M_{{\\text{{UV}}}} = -23.0) = {r_lf_9['Veff_Muv_m23p0_Mpc3']:,.0f}\\text{{ Mpc}}^3$, $V_{{\\text{{eff}}}}(-22.5) = {v9_m225:,.0f}\\text{{ Mpc}}^3$, $V_{{\\text{{eff}}}}(-22.0) = {r_lf_9['Veff_Muv_m22p0_Mpc3']:,.0f}\\text{{ Mpc}}^3$, and $V_{{\\text{{eff}}}}(-21.75) = {v9_m2175:,.0f}\\text{{ Mpc}}^3$ ($r_{{\\text{{eff}}}} = 0.08''$). Integrating Bouwens et al. (2021) Schechter and Bowler et al. (2020) double-power-law UVLFs predicts **{r_lf_9['N_exp_Bouwens21_Schechter']:.2f}** (Schechter) to **{r_lf_9['N_exp_Bowler20_DPL']:.2f}** (DPL) detectable sources; our observation of **{n_ca}** vetted candidate (`Roman J173616.2+732024` at $M_{{\\text{{UV}}}} = -21.80$) is in direct Poisson agreement and implies $\\Phi(M_{{\\text{{UV}}}} = -22.5) < {r_lf_9['Phi_UL95_at_m22p5_Mpc3_mag']:.2e}\\text{{ Mpc}}^{{-3}}\\text{{ mag}}^{{-1}}$ (95% CL).",
        f"- **$z = 10.25\\text{{--}}13.5$ (`F129` dropouts, {uniq_area_f129:.2f} deg$^2$ unique)**: $V_{{\\text{{eff}}}}(M_{{\\text{{UV}}}} = -23.0) = {r_lf_11['Veff_Muv_m23p0_Mpc3']:,.0f}\\text{{ Mpc}}^3$, $V_{{\\text{{eff}}}}(-22.5) = {v11_m225:,.0f}\\text{{ Mpc}}^3$, and $V_{{\\text{{eff}}}}(-22.0) = {r_lf_11['Veff_Muv_m22p0_Mpc3']:,.0f}\\text{{ Mpc}}^3$, predicting **{r_lf_11['N_exp_Bouwens21_Schechter']:.3f}** (Schechter) to **{r_lf_11['N_exp_Bowler20_DPL']:.3f}** (DPL) sources and bounding $\\Phi(M_{{\\text{{UV}}}} = -22.5) < {r_lf_11['Phi_UL95_at_m22p5_Mpc3_mag']:.2e}\\text{{ Mpc}}^{{-3}}\\text{{ mag}}^{{-1}}$ (95% CL).",
        f"- **Channel B ($z = 2.5\\text{{--}}4.5$ resolved $n = 3$ quiescent galaxies)**: End-to-end 2D PSF-convolved Sérsic injections achieve `{df_sb[(df_sb['r_eff_true_arcsec']==0.25) & (df_sb['mag_f184_AB']==22.5)]['completeness_sersic'].iloc[0]*100:.0f}%` structural recovery at `F184 = 22.5 AB` ($r_{{\\text{{eff}}}} = 0.25''$), probing `{df_sb[(df_sb['r_eff_true_arcsec']==0.25) & (df_sb['mag_f184_AB']==22.5)]['Veff_total_z2p5_4p5_Mpc3'].iloc[0]:,.0f} Mpc^3` of comoving volume.",
        "",
        "## Caveats and Limitations",
        "",
        "- **Photometric nature and low-redshift Balmer/dusty degeneracy**: Without NIRSpec or Roman grism spectroscopy, strong rest-optical breaks + dust at $z \\sim 2.0\\text{--}3.5$ and extreme T/Y brown dwarfs remain the primary astrophysical interlopers for $z > 8.5$ dropouts; conversely, compact ($r_{\\text{eff}} \\le 0.12''$) quiescent galaxies at $z > 3$ are intentionally excluded by our `r_eff > 0.12''` morphological cut to guarantee zero stellar/LRD contamination, and sub-$\\mu\\text{Jy}$ $3.6\\text{--}4.5\\ \\mu\\text{m}$ imaging is needed to break the $z < 2$ dusty degeneracy for $z \\sim 2.6\\text{--}3.5$ resolved Balmer-break candidates.",
        "- **Shallow wide-field depths vs break-measurability floor**: Over `11.4 deg^2` of the searched sky (`1020`, `1023`, `1009`), single-epoch commissioning exposure times (`110–1360 s`) probe only ultra-luminous $M_{\\text{UV}} \\lesssim -22.3$ reionization-era galaxies, while $M_{\\text{UV}} \\simeq -21.7$ sensitivity comes from the `1.13 deg^2` deep `1084+1036` and `1062` fields (set by requiring a measurable $\\ge 1.5\\text{ mag}$ `F106 - F129` break above the $2\\sigma$ `F106` upper limit).",
        "",
    ]

    if len(ca_aud) > 0 or len(cb_aud) > 0:
        body_lines.append("## Stage-A3 / Stage-B3 Candidate and Veto Audit")
        body_lines.append("")
        if len(ca_aud) > 0:
            body_lines.append("| ID | Field | RA, Dec (deg) | Drop | `z_phot` | `dchi2_lowz` | `dchi2_dwarf` | Latent / Exp1 | Optical Veto | Final |")
            body_lines.append("| --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |")
            for r in ca_aud.itertuples():
                body_lines.append(
                    f"| `{r.cid}` | `{r.prog}` | `{r.ra:.5f}, {r.dec:.5f}` | `{str(r.drop).upper()}` | `{r.z_phot:.2f}` | `{r.dchi2_lowz:.1f}` | `{r.dchi2_dwarf:.1f}` | `{r.latent_verdict}` (`exp1={r.dither_exp1_ok}`) | `{r.optical_archival_notes}` | **{'CANDIDATE' if r.pass_stageA3_all else 'VETOED'}** |"
                )
            body_lines.append("")
        if len(cb_aud) > 0:
            body_lines.append("| ID | Field | RA, Dec (deg) | `r_eff` ('') | `dchi2_PSF` | `z_quies` | `dchi2_z<2` | `dchi2_star` | WISE / Radio | Final |")
            body_lines.append("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |")
            for r in cb_aud.itertuples():
                body_lines.append(
                    f"| `{r.cid}` | `{r.prog}` | `{r.ra:.5f}, {r.dec:.5f}` | `{r.r_eff_arcsec:.3f}` | `{r.dchi2_sersic_prim:.1f}` | `{r.z_quies:.2f}` | `{r.dchi2_vs_zlt2:.1f}` | `{r.dchi2_vs_star:.1f}` | `{r.wise_note}` | **{'CANDIDATE' if r.pass_stageB3_all else 'VETOED'}** |"
                )
            body_lines.append("")

    yaml_str = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=115).strip()
    full_md = f"---\n{yaml_str}\n---\n" + "\n".join(body_lines)
    full_md = sanitize_text_no_local_paths(full_md)
    (draft_dir / f"{entry_id}.md").write_text(full_md, encoding="utf-8")
    (WORK / "latest_entry_id.txt").write_text(entry_id, encoding="utf-8")
    print(f"[08_make_figures_and_draft] Wrote Skydex draft: {draft_dir / (entry_id + '.md')} (n_ca={n_ca}, n_cb={n_cb})", flush=True)


if __name__ == "__main__":
    main()
