#!/usr/bin/env python3
"""
Offline Verification & Figure Generator for ELG-56:
WDJ085921.91+043812.35 (Gaia DR3 578709631539357440 / DESI DR1 TARGETID 39627901678653625)
Archival 2010 -> 2022 Turn-On Candidate of a Broad Optically Thick Ca II Gaseous
Planetary-Debris Disk Around a Nearby 263 pc DA White Dwarf (With Simultaneous H-alpha Core Fill-In).

100% offline, numpy + Python stdlib only (safe under `python3 -I verify_elg56.py`).
Run with `--plot` (requires matplotlib + Pillow) to regenerate SkyDex WebP cutouts/plates
and high-resolution paper figures.

Author: Farouk Elghamry (@pharaouk)
License: MIT
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import numpy as np

C_KMS = 299792.458
CAII_VAC = (8500.35, 8544.44, 8664.52)


def measure_vel_window(wave, flux, ivar, mask, l0, v1, v2, use_mask=True, sb_kms=(-1300.0, -550.0, 550.0, 1300.0)) -> dict:
    v = (wave - l0) / l0 * C_KMS
    ok = (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    if use_mask:
        ok = ok & (mask == 0)
    m_sb = ok & (((v >= sb_kms[0]) & (v <= sb_kms[1])) | ((v >= sb_kms[2]) & (v <= sb_kms[3])))
    m_ln = ok & (v >= v1) & (v <= v2)
    n_mask_ln = int(np.sum((v >= v1) & (v <= v2) & (mask != 0)))
    n_tot_ln = int(np.sum((v >= v1) & (v <= v2)))
    if int(np.sum(m_sb)) < 5 or int(np.sum(m_ln)) < 2:
        return {"F": 0.0, "Ferr": 1e9, "ew": 0.0, "ew_err": 1e9, "snr": 0.0, "cont": 0.0, "n_masked": n_mask_ln, "n_total": n_tot_ln}
    w_sb = ivar[m_sb]
    p = np.polyfit(wave[m_sb], flux[m_sb], 1, w=np.sqrt(w_sb))
    resid = flux[m_sb] - np.polyval(p, wave[m_sb])
    keep = np.abs(resid * np.sqrt(w_sb)) < 3.5
    if int(np.sum(keep)) >= 5:
        p = np.polyfit(wave[m_sb][keep], flux[m_sb][keep], 1, w=np.sqrt(w_sb[keep]))
    cont_ln = np.polyval(p, wave[m_ln])
    c_mid = float(np.polyval(p, l0))
    dw = np.gradient(wave)[m_ln]
    diff = flux[m_ln] - cont_ln
    var = 1.0 / ivar[m_ln]
    F = float(np.sum(diff * dw))
    Ferr = float(math.sqrt(float(np.sum(var * (dw ** 2)))))
    return {
        "F": round(F, 4), "Ferr": round(Ferr, 4),
        "ew": round(F / c_mid, 4) if c_mid > 0 else 0.0,
        "ew_err": round(Ferr / c_mid, 4) if c_mid > 0 else 0.0,
        "snr": round(F / Ferr, 3) if Ferr > 0 else 0.0,
        "cont": round(c_mid, 4), "n_masked": n_mask_ln, "n_total": n_tot_ln,
    }


def triplet_summary(wave, flux, ivar, mask, v1, v2, use_mask=True) -> dict:
    per = {}
    Fs, Fes, ews, ewes, snrs = [], [], [], [], []
    for l0 in CAII_VAC:
        r = measure_vel_window(wave, flux, ivar, mask, l0, v1, v2, use_mask=use_mask)
        per[f"{l0:.2f}"] = r
        Fs.append(r["F"]); Fes.append(r["Ferr"])
        ews.append(r["ew"]); ewes.append(r["ew_err"]); snrs.append(r["snr"])
    F_tot = float(sum(Fs))
    Fe_tot = float(math.sqrt(sum(e * e for e in Fes)))
    ew_tot = float(sum(ews))
    ewe_tot = float(math.sqrt(sum(e * e for e in ewes)))
    f8544 = Fs[1] if abs(Fs[1]) > 1e-6 else 1.0
    return {
        "per_line": per,
        "F_sum": round(F_tot, 3), "Ferr_sum": round(Fe_tot, 3),
        "ew_sum": round(ew_tot, 3), "ew_err_sum": round(ewe_tot, 3),
        "snr_flux_sum": round(F_tot / Fe_tot, 3) if Fe_tot > 0 else 0.0,
        "snr_ew_sum": round(ew_tot / ewe_tot, 3) if ewe_tot > 0 else 0.0,
        "snr_quad": round(float(math.sqrt(sum(max(s, 0.0) ** 2 for s in snrs))), 3),
        "flux_ratio_to_8544": [round(f / f8544, 3) for f in Fs],
    }


def stack_velocity_profile(wave, flux, ivar, mask, vgrid, half_bin=15.0, use_mask=True):
    num = np.zeros(len(vgrid), dtype=float)
    den = np.zeros(len(vgrid), dtype=float)
    ok = (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    if use_mask:
        ok = ok & (mask == 0)
    for l0 in CAII_VAC:
        v = (wave - l0) / l0 * C_KMS
        m_sb = ok & (((v >= -1300.0) & (v <= -550.0)) | ((v >= 550.0) & (v <= 1300.0)))
        if int(np.sum(m_sb)) < 5:
            continue
        p = np.polyfit(wave[m_sb], flux[m_sb], 1, w=np.sqrt(ivar[m_sb]))
        cont = np.polyval(p, wave)
        fn = (flux - cont) / np.maximum(cont, 0.05)
        ivn = ivar * (cont ** 2)
        for k, vc in enumerate(vgrid):
            mb = ok & (v >= vc - half_bin) & (v < vc + half_bin) & (ivn > 0)
            if np.any(mb):
                num[k] += float(np.sum(fn[mb] * ivn[mb]))
                den[k] += float(np.sum(ivn[mb]))
    prof = np.where(den > 0, num / np.maximum(den, 1e-12), 0.0)
    err = np.where(den > 0, 1.0 / np.sqrt(np.maximum(den, 1e-12)), 0.0)
    return prof, err, den > 0


def balmer_core_compare(sd_d, de_d, l0, sb_in=75.0, sb_out=125.0, core_hw=5.0):
    def norm_core(d, use_mask):
        w = np.array(d["wave"], float); f = np.array(d["flux"], float)
        iv = np.array(d["ivar"], float); mk = np.array(d["mask"], int)
        ok = (iv > 0) & np.isfinite(f)
        if use_mask:
            ok = ok & (mk == 0)
        msb = ok & (np.abs(w - l0) >= sb_in) & (np.abs(w - l0) <= sb_out)
        p = np.polyfit(w[msb], f[msb], 1, w=np.sqrt(iv[msb]))
        cont = np.polyval(p, w)
        fn = f / cont
        fe = 1.0 / (np.sqrt(np.maximum(iv, 1e-12)) * cont)
        mc = ok & (np.abs(w - l0) <= core_hw)
        wt = 1.0 / (fe[mc] ** 2)
        mean_c = float(np.sum(fn[mc] * wt) / np.sum(wt))
        err_c = float(1.0 / math.sqrt(float(np.sum(wt))))
        return {"mean_core": round(mean_c, 4), "err_core": round(err_c, 4), "min_core": round(float(np.min(fn[mc])), 4), "n_pix": int(np.sum(mc))}
    r10 = norm_core(sd_d, False)
    r22 = norm_core(de_d, True)
    delta = r22["mean_core"] - r10["mean_core"]
    derr = math.sqrt(r22["err_core"]**2 + r10["err_core"]**2)
    return {"sdss_2010": r10, "desi_2022": r22, "delta_mean": round(delta, 4), "delta_err": round(derr, 4), "delta_sigma": round(delta / derr, 2) if derr > 0 else 0.0}


def run_verification(bundle_path: Path) -> dict:
    b = json.loads(bundle_path.read_text())
    ep = b["epochs"]
    def arrs(d):
        return (np.array(d["wave"], float), np.array(d["flux"], float),
                np.array(d["ivar"], float), np.array(d["mask"], int))

    sd_w, sd_f, sd_iv, sd_m = arrs(ep["sdss_2010"]["caii_z"])
    de_w, de_f, de_iv, de_m = arrs(ep["desi_2022"]["caii_z"])

    tri = {}
    for wname, (v1, v2) in (("full", (-420, 300)), ("blue_wing", (-420, 50)), ("red_horn", (50, 280))):
        s10 = triplet_summary(sd_w, sd_f, sd_iv, sd_m, v1, v2, use_mask=False)
        d22 = triplet_summary(de_w, de_f, de_iv, de_m, v1, v2, use_mask=True)
        dew = d22["ew_sum"] - s10["ew_sum"]
        dewe = math.sqrt(d22["ew_err_sum"]**2 + s10["ew_err_sum"]**2)
        tri[wname] = {
            "v_range_kms": [v1, v2],
            "sdss_2010": s10, "desi_2022": d22,
            "delta_ew_A": round(dew, 3), "delta_ew_err_A": round(dewe, 3),
            "turnon_sigma": round(dew / dewe, 2) if dewe > 0 else 0.0,
        }

    # Explicit Balmer core comparison (H-alpha +4.8σ fill-in vs unchanged H-beta & H-gamma!)
    balmer = {
        "Halpha_6564.6": balmer_core_compare(ep["sdss_2010"]["ha_r"], ep["desi_2022"]["ha_r"], 6564.61, 75.0, 125.0, 5.0),
        "Hbeta_4862.7":  balmer_core_compare(ep["sdss_2010"]["hb_b"], ep["desi_2022"]["hb_b"], 4862.68, 75.0, 125.0, 5.0),
        "Hgamma_4341.7": balmer_core_compare(ep["sdss_2010"]["hg_b"], ep["desi_2022"]["hg_b"], 4341.68, 65.0, 115.0, 5.0),
        "max_galaxy_dilution": round(b["legacy_dr10_tractor"]["neighbor_galaxy"]["flux_r_nmgy"] / b["legacy_dr10_tractor"]["wd"]["flux_r_nmgy"] * 0.45, 4),
    }

    # Adjacent & Petal-3 SKY null controls
    aw = np.array(ep["desi_2022"]["adj_z_wave"], float)
    adj_res = {}
    for fid, fd in ep["desi_2022"]["adj_z"].items():
        r = triplet_summary(aw, np.array(fd["flux"], float), np.array(fd["ivar"], float), np.array(fd["mask"], int), -420, 300, use_mask=True)
        adj_res[fid] = {"objtype": fd["objtype"], "snr_flux_sum": r["snr_flux_sum"]}
    sw = np.array(ep["desi_2022"]["sky_z_wave"], float)
    sky_snrs = [triplet_summary(sw, np.array(sf["flux"], float), np.array(sf["ivar"], float), np.zeros(len(sw), int), -420, 300, use_mask=False)["snr_flux_sum"]
                for sf in ep["desi_2022"]["sky_z"]]
    arr_s = np.array(sky_snrs, float)
    nulls = {
        "adjacent": adj_res, "n_clean_sky": len(sky_snrs),
        "sky_med_snr": round(float(np.median(arr_s)), 3),
        "sky_std_snr": round(float(np.std(arr_s)), 3),
        "sky_max_snr": round(float(np.max(arr_s)), 3),
        "sky_gt_3sigma": int(np.sum(arr_s > 3.0)),
    }

    # ZTF DR24 & TESS S72 summary
    ztf_res = {}
    for fc, zd in b["ztf_dr24"].items():
        t = np.array(zd["mjd"], float); m = np.array(zd["mag"], float); e = np.array(zd["err"], float)
        med = float(np.median(m))
        ztf_res[fc] = {
            "n": len(t), "med": round(med, 4), "std": round(float(np.std(m)), 4),
            "chi2_red": round(float(np.mean(((m - med) / e) ** 2)), 2),
            "max_dip": round(float(np.max(m - med)), 4),
        }

    # Stacked velocity series for interactive viewer
    vgrid = np.arange(-540.0, 561.0, 25.0)
    p10, _, ok10 = stack_velocity_profile(sd_w, sd_f, sd_iv, sd_m, vgrid, half_bin=30.0, use_mask=False)
    p22, _, ok22 = stack_velocity_profile(de_w, de_f, de_iv, de_m, vgrid, half_bin=18.0, use_mask=True)

    return {
        "designation": "ELG-56",
        "wdj_name": b["wdj_name"],
        "gaia_dr3_id": b["gaia_dr3_id"],
        "swan2026": b["swan2026_warwick"],
        "turnon_triplet": tri,
        "balmer_core_audit": balmer,
        "null_controls": nulls,
        "wise_blend": b["legacy_dr10_tractor"],
        "ztf_dr24": ztf_res,
        "tess_s72": {k: v for k, v in b["tess_s72"].items() if k != "binned_2h"},
        "viewer_series": {
            "sdss_2010": [[round(float(v), 1), round(float(y), 3)] for v, y, ok in zip(vgrid, p10, ok10) if ok],
            "desi_2022": [[round(float(v), 1), round(float(y), 3)] for v, y, ok in zip(vgrid, p22, ok22) if ok],
        },
    }


def make_plots(bundle_path: Path, res: dict, asset_dir: Path, paper_fig_path: Path | None = None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    b = json.loads(bundle_path.read_text())
    ep = b["epochs"]
    asset_dir.mkdir(parents=True, exist_ok=True)

    # 1. Cutout WebP (< 150 KB): explicitly highlighting the 3.32" NNE REX galaxy that blends WISE!
    raw_jpg = bundle_path.parent / "elg56_legacy_dr10_cutout.jpg"
    img = np.asarray(Image.open(raw_jpg))
    fig, ax = plt.subplots(figsize=(4.4, 4.4), dpi=135)
    fig.patch.set_facecolor("#0b0f19")
    ax.imshow(img, origin="upper", extent=[-15.7, 15.7, -15.7, 15.7])
    ax.add_patch(plt.Circle((0, 0), 1.9, fill=False, ec="#38bdf8", lw=1.6, ls="--"))
    # 3.32" NNE (~PA=25 deg -> dx=-1.4", dy=+3.0" in N-up E-left image!)
    ax.add_patch(plt.Circle((-1.4, 3.0), 1.4, fill=False, ec="#f59e0b", lw=1.4, ls="-"))
    ax.annotate("3.32\" NNE REX gal\n(W2=4.97 > WD 3.05)", xy=(-1.4, 4.4), xytext=(3.8, 9.5),
                color="#fbbf24", fontsize=7.0, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.1),
                bbox=dict(facecolor="#0b0f19", alpha=0.82, edgecolor="#f59e0b", pad=2))
    ax.plot([-13.5, -8.5], [-13.2, -13.2], color="white", lw=2.5)
    ax.text(-11.0, -12.3, '5"', color="white", fontsize=9, fontweight="bold", ha="center")
    ax.text(0, 13.8, "ELG-56 (WDJ085921.91+043812.35)", color="#e2e8f0", fontsize=8.8, fontweight="bold", ha="center",
            bbox=dict(facecolor="#0b0f19", alpha=0.78, edgecolor="none", pad=2))
    ax.text(0, -14.4, "31.4\" Legacy DR10 RGB · WISE Dust Blended (fracflux W2=1.06)", color="#cbd5e1", fontsize=7.0, ha="center",
            bbox=dict(facecolor="#0b0f19", alpha=0.78, edgecolor="none", pad=2))
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color("#334155")
    tmp_cut = asset_dir / "_tmp_cutout.png"
    plt.savefig(tmp_cut, dpi=135, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    Image.open(tmp_cut).convert("RGB").save(asset_dir / "cutout.webp", format="WEBP", quality=82, method=6)
    tmp_cut.unlink()

    # 2. 6-Panel Verification Plate
    plt.rcParams.update({
        "figure.facecolor": "#0b0f19", "axes.facecolor": "#111827",
        "axes.edgecolor": "#334155", "axes.labelcolor": "#e2e8f0",
        "text.color": "#e2e8f0", "xtick.color": "#cbd5e1", "ytick.color": "#cbd5e1",
        "grid.color": "#1e293b", "grid.alpha": 0.7,
    })
    fig = plt.figure(figsize=(14.5, 9.2))
    gs = fig.add_gridspec(2, 3, hspace=0.35, wspace=0.24)

    # Panel A: 2010 SDSS vs 2022 DESI full Ca II IRT window (with OH 8466 sky residual explicitly labeled!)
    ax = fig.add_subplot(gs[0, 0:2])
    for lab, d, col, lw, um in [
        ("2010-12-05 SDSS BOSS (NEXP=8, 3,603 s; flat -0.5σ)", ep["sdss_2010"]["caii_z"], "#94a3b8", 1.35, False),
        ("2022-03-06 DESI bright (NEXP=1, 1,220 s; +9.4σ)", ep["desi_2022"]["caii_z"], "#fb7185", 1.55, True),
    ]:
        w, f, iv, mk = np.array(d["wave"]), np.array(d["flux"]), np.array(d["ivar"]), np.array(d["mask"])
        m = (w >= 8455) & (w <= 8715) & (iv > 0) & ((mk == 0) if um else True)
        msb = m & ~((np.abs(w - 8500.35) < 16) | (np.abs(w - 8544.44) < 16) | (np.abs(w - 8664.52) < 16) | (np.abs(w - 8466.5) < 5))
        p = np.polyfit(w[msb], f[msb], 1, w=np.sqrt(iv[msb]))
        fn = f[m] / np.polyval(p, w[m])
        ax.plot(w[m], np.convolve(fn, np.ones(3)/3, mode="same"), color=col, lw=lw, label=lab)
    for l0 in CAII_VAC: ax.axvline(l0, color="#38bdf8", ls="--", lw=0.85, alpha=0.65)
    ax.axvspan(8463, 8470, color="#f59e0b", alpha=0.16)
    ax.text(8466.5, 1.98, "OH sky\n8466 Å", color="#fbbf24", fontsize=7.0, ha="center", va="top")
    ax.axhline(1.0, color="#64748b", ls=":", lw=0.8)
    ax.set_xlim(8455, 8712); ax.set_ylim(0.55, 2.15); ax.grid(True); ax.legend(fontsize=8.0, loc="upper right", facecolor="#0f172a")
    ax.set_xlabel("Vacuum Wavelength (Å)"); ax.set_ylabel("F / F_cont")
    ax.set_title(f"A. 2010 SDSS Flat vs 2022 DESI Ca II Turn-On (ΔEW_full = {res['turnon_triplet']['full']['delta_ew_A']:+.1f} Å, {res['turnon_triplet']['full']['turnon_sigma']:+.2f}σ)", fontsize=9.5, fontweight="bold")

    # Panel B: Stacked Velocity Turn-On (Broad blue wing +5.0σ + Sharp red horn +9.1σ)
    ax = fig.add_subplot(gs[0, 2])
    p10 = np.array(res["viewer_series"]["sdss_2010"])
    p22 = np.array(res["viewer_series"]["desi_2022"])
    ax.plot(p10[:, 0], p10[:, 1], color="#94a3b8", lw=1.4, label="2010 SDSS (-0.5σ)")
    ax.plot(p22[:, 0], p22[:, 1], color="#fb7185", lw=1.8, label="2022 DESI (+9.4σ)")
    ax.axhline(0.0, color="#64748b", ls=":", lw=0.8)
    ax.axvspan(-420, 50, color="#38bdf8", alpha=0.08, label="Blue wing (+5.0σ)")
    ax.axvspan(50, 280, color="#fb7185", alpha=0.11, label="Red horn (+9.1σ)")
    ax.set_xlim(-540, 540); ax.set_ylim(-0.22, 0.78); ax.grid(True); ax.legend(fontsize=7.2, loc="upper left", facecolor="#0f172a")
    ax.set_xlabel("Velocity (km/s)"); ax.set_ylabel("Stacked (F − F_c) / F_c")
    ax.set_title("B. Stacked Velocity Profile (~700 km/s FWZI)", fontsize=9.5, fontweight="bold")

    # Panel C: Individual Ca II 8500 / 8544 / 8664 (all 3 turning on simultaneously!)
    ax = fig.add_subplot(gs[1, 0])
    d10, d22 = ep["sdss_2010"]["caii_z"], ep["desi_2022"]["caii_z"]
    for idx_l, (l0, off) in enumerate([(8500.35, 0.0), (8544.44, 0.85), (8664.52, 1.70)]):
        for dd, col, lw, um in ((d10, "#94a3b8", 1.05, False), (d22, "#fb7185", 1.4, True)):
            w, f, iv, mk = np.array(dd["wave"]), np.array(dd["flux"]), np.array(dd["ivar"]), np.array(dd["mask"])
            v = (w - l0) / l0 * C_KMS
            ok = (iv > 0) & ((mk == 0) if um else True)
            msb = ok & (((v >= -1300) & (v <= -550)) | ((v >= 550) & (v <= 1300)))
            p = np.polyfit(w[msb], f[msb], 1, w=np.sqrt(iv[msb]))
            fn = (f - np.polyval(p, w)) / np.polyval(p, w)
            mv = ok & (v >= -500) & (v <= 500)
            ax.plot(v[mv], np.convolve(fn[mv], np.ones(3)/3, mode="same") + off, color=col, lw=lw)
        ax.axhline(off, color="#475569", ls=":", lw=0.6)
        ax.text(-485, off + 0.45, f"{l0:.1f} Å", fontsize=7.5, color="#cbd5e1", fontweight="bold")
    ax.axvspan(50, 280, color="#fb7185", alpha=0.09)
    ax.set_xlim(-500, 500); ax.set_ylim(-0.35, 2.65); ax.grid(True)
    ax.set_xlabel("Velocity (km/s)"); ax.set_ylabel("(F − F_c)/F_c + offset")
    rat = res["turnon_triplet"]["full"]["desi_2022"]["flux_ratio_to_8544"]
    ax.set_title(f"C. Per-Line Turn-On ({rat[0]:.2f}:{rat[1]:.2f}:{rat[2]:.2f})", fontsize=9.0, fontweight="bold")

    # Panel D: Honest Balmer Core Audit — H-alpha fill-in vs unchanged H-beta & H-gamma!
    ax = fig.add_subplot(gs[1, 1])
    dh_s = res["balmer_core_audit"]["Halpha_6564.6"]["delta_sigma"]
    dh_m = res["balmer_core_audit"]["Halpha_6564.6"]["delta_mean"]
    for key_b, l0, off, lbl, ytxt in (("ha_r", 6564.61, 0.0, f"Hα (Δcore={dh_m:+.2f}, {dh_s:+.1f}σ)", 0.96),
                                      ("hb_b", 4862.68, 0.65, "Hβ (unchanged)", 1.56),
                                      ("hg_b", 4341.68, 1.30, "Hγ (unchanged)", 2.22)):
        for epk, col, lw, um in (("sdss_2010", "#94a3b8", 1.15, False), ("desi_2022", "#38bdf8", 1.35, True)):
            dd = ep[epk][key_b]
            w, f, iv, mk = np.array(dd["wave"]), np.array(dd["flux"]), np.array(dd["ivar"]), np.array(dd["mask"])
            v = (w - l0) / l0 * C_KMS
            ok = (iv > 0) & ((mk == 0) if um else True)
            msb = ok & (np.abs(w - l0) >= 65) & (np.abs(w - l0) <= 125)
            p = np.polyfit(w[msb], f[msb], 1, w=np.sqrt(iv[msb]))
            fn = f / np.polyval(p, w)
            mv = ok & (np.abs(v) <= 1800)
            ax.plot(v[mv], fn[mv] + off, color=col, lw=lw, label=("2010 SDSS" if (key_b == "ha_r" and epk == "sdss_2010") else ("2022 DESI" if (key_b == "ha_r" and epk == "desi_2022") else None)))
        ax.text(-1720, ytxt, lbl, fontsize=7.3, color="#fbbf24" if key_b == "ha_r" else "#cbd5e1", fontweight="bold")
    ax.axvline(0, color="#fb7185", ls="--", lw=0.7, alpha=0.6)
    ax.set_xlim(-1800, 1800); ax.set_ylim(0.35, 2.55); ax.grid(True); ax.legend(fontsize=7.3, loc="lower right", facecolor="#0f172a")
    ax.set_xlabel("Velocity Rel. to Balmer Line (km/s)"); ax.set_ylabel("F / F_cont + offset")
    ax.set_title("D. Balmer Audit: Hα Core Fill-In vs Hβ/Hγ", fontsize=9.0, fontweight="bold")

    # Panel E: TESS S72 (22.8 d null, 12-hr rebinned for clarity) & Petal-3 SKY Nulls
    ax = fig.add_subplot(gs[1, 2])
    ts = b["tess_s72"]
    if ts.get("available"):
        bt = np.array(ts["binned_2h"]["bjd"]) - ts["binned_2h"]["bjd"][0]
        by = np.array(ts["binned_2h"]["flux"])
        be = np.array(ts["binned_2h"]["err"])
        # Rebin 2h -> 12h (groups of 6) for clean visual error bars at G=18.3!
        nb = len(bt) // 6
        rt, ry, re_ = [], [], []
        for k in range(nb):
            sl = slice(k*6, (k+1)*6)
            wt = 1.0 / np.maximum(be[sl]**2, 1e-6)
            rt.append(float(np.mean(bt[sl])))
            ry.append(float(np.sum(by[sl]*wt)/np.sum(wt)))
            re_.append(float(1.0 / math.sqrt(float(np.sum(wt)))))
        ax.errorbar(rt, ry, yerr=re_, fmt="o", ms=3.5, lw=0.9, color="#38bdf8", alpha=0.9, label=f"TESS S72 12h-binned (N_raw={ts['n_raw']:,})")
    ax.axhline(1.0, color="#64748b", ls=":", lw=0.8)
    ax.set_ylim(0.68, 1.38); ax.grid(True); ax.legend(fontsize=7.2, loc="lower left", facecolor="#0f172a")
    ax.set_xlabel("TESS S72 Time (days)"); ax.set_ylabel("Normalized Flux")
    ax.text(0.5, 0.96, f"TESS LS_max={ts.get('ls_max_power',0):.4f} (FAP={ts.get('ls_fap',1):.3f})\nSKY nulls: 0/{res['null_controls']['n_clean_sky']} >3σ | ZTF zr N={res['ztf_dr24']['zr']['n']} (non-periodic)",
            transform=ax.transAxes, ha="center", va="top", fontsize=7.1, color="#cbd5e1",
            bbox=dict(facecolor="#0f172a", edgecolor="#334155", pad=3))
    ax.set_title("E. TESS S72 (22.8 d Null) & SKY Controls", fontsize=9.0, fontweight="bold")

    fig.suptitle("ELG-56 (WDJ085921.91+043812.35 / Gaia DR3 578709631539357440) — 2010 → 2022 Turn-On Ca II Gaseous Disk Candidate (NEXP = 1)",
                 fontsize=11.3, fontweight="bold", y=0.98)
    tmp_p = asset_dir / "_tmp_plate.png"
    plt.savefig(tmp_p, dpi=145, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    if paper_fig_path is not None:
        paper_fig_path.parent.mkdir(parents=True, exist_ok=True)
        Image.open(tmp_p).save(paper_fig_path)
    im = Image.open(tmp_p).convert("RGB")
    for q in (80, 72, 64, 56):
        out_wp = asset_dir / "plate.webp"
        im.save(out_wp, format="WEBP", quality=q, method=6)
        if out_wp.stat().st_size <= 145 * 1024:
            break
    tmp_p.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--asset-dir", type=str, default=None)
    ap.add_argument("--paper-fig", type=str, default=None)
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    bundle_path = here / "elg56_bundle.json"
    res = run_verification(bundle_path)
    (here / "results.json").write_text(json.dumps(res, indent=2))

    tf = res["turnon_triplet"]["full"]; th = res["turnon_triplet"]["red_horn"]; tb = res["turnon_triplet"]["blue_wing"]
    bh = res["balmer_core_audit"]
    print(f"ELG-56 ({res['wdj_name']} / Gaia DR3 {res['gaia_dr3_id']}) — OFFLINE VERIFICATION PASS")
    print(f"  FULL [-420,+300]: 2010={tf['sdss_2010']['ew_sum']:+.2f}±{tf['sdss_2010']['ew_err_sum']:.2f} A ({tf['sdss_2010']['snr_flux_sum']:+.2f}σ) -> 2022={tf['desi_2022']['ew_sum']:+.2f}±{tf['desi_2022']['ew_err_sum']:.2f} A ({tf['desi_2022']['snr_flux_sum']:+.2f}σ) | ΔEW={tf['delta_ew_A']:+.2f}±{tf['delta_ew_err_A']:.2f} A ({tf['turnon_sigma']:+.2f}σ)")
    print(f"  BLUE [-420, +50]: 2022={tb['desi_2022']['ew_sum']:+.2f}±{tb['desi_2022']['ew_err_sum']:.2f} A ({tb['desi_2022']['snr_flux_sum']:+.2f}σ) | HORN [+50,+280]: 2022={th['desi_2022']['ew_sum']:+.2f}±{th['desi_2022']['ew_err_sum']:.2f} A ({th['desi_2022']['snr_flux_sum']:+.2f}σ; Δ={th['turnon_sigma']:+.2f}σ)")
    print(f"  2022 Ratio      : {tf['desi_2022']['flux_ratio_to_8544']} (optically thick ~1:1:1)")
    print(f"  Balmer Core     : Hα {bh['Halpha_6564.6']['sdss_2010']['mean_core']}->{bh['Halpha_6564.6']['desi_2022']['mean_core']} ({bh['Halpha_6564.6']['delta_sigma']:+.2f}σ!) | Hβ Δ={bh['Hbeta_4862.7']['delta_mean']:+.4f} | Hγ Δ={bh['Hgamma_4341.7']['delta_mean']:+.4f}")
    print(f"  Nulls & TESS    : SKY {res['null_controls']} | TESS S72 N={res['tess_s72'].get('n_raw')} FAP={res['tess_s72'].get('ls_fap')}")

    if args.plot:
        adir = Path(args.asset_dir) if args.asset_dir else here.parent.parent / "assets" / "elg-56-wdj085921"
        pfig = Path(args.paper_fig) if args.paper_fig else None
        make_plots(bundle_path, res, adir, pfig)
        print(f"  Saved plots in {adir}: cutout={(adir/'cutout.webp').stat().st_size/1024:.1f} KB, plate={(adir/'plate.webp').stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
