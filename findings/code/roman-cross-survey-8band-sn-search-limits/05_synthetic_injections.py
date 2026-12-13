#!/usr/bin/env python3
"""05_synthetic_injections.py: Synthetic 8-band supernova (Type Ia + dust-obscured CC SN, A_V = 0..10)
injection-recovery efficiency across all 8 Roman fields:
  Part A: 4,800 multi-band (F062..F213) catalog + archival-depth injections across real Tier-A hosts
          using empirical per-field, per-filter Roman L4 noise floors + host surface-brightness penalty.
  Part B: 240 direct 2D pixel-level PSF injections into 20 real Roman L3 + Legacy DR10 galaxy image pairs,
          passed through the exact PSF-matching convolution & subtraction (C7) of 04_psf_convolved_pixel_check.py.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import sys
import numpy as np
import pandas as pd

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy/sn_cross_survey/code"))
from agy_lib import wait_for_load_gate
import importlib

p04 = importlib.import_module("04_psf_convolved_pixel_check")

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
FILTERS_ALL = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
WAVE_UM = {
    "f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293,
    "f146": 1.464, "f158": 1.577, "f184": 1.842, "f213": 2.125,
}


def ccm89_a_lambda_over_av(lam_um: float, rv: float = 3.1) -> float:
    """Cardelli, Clayton & Mathis (1989) optical/NIR extinction curve A(lambda)/A_V."""
    x = 1.0 / lam_um  # um^-1
    if x < 1.1:
        a = 0.574 * (x ** 1.61)
        b = -0.527 * (x ** 1.61)
    else:
        y = x - 1.82
        a = 1.0 + 0.17699 * y - 0.50447 * y**2 - 0.02427 * y**3 + 0.72085 * y**4 + 0.01979 * y**5 - 0.77530 * y**6 + 0.32999 * y**7
        b = 1.41338 * y + 2.28305 * y**2 + 1.07233 * y**3 - 5.38434 * y**4 - 0.62251 * y**5 + 5.30260 * y**6 - 2.09002 * y**7
    return max(0.05, a + b / rv)


def sn_rest_fnu_rel(lam_rest_um: np.ndarray, sn_type: str = "Ia") -> np.ndarray:
    """Analytic spectrophotometric rest-frame f_nu(lambda) template for peak SN Ia and plateau SN II."""
    lam_cm = lam_rest_um * 1e-4
    c_cms = 2.99792458e10
    h_erg = 6.62607015e-27
    k_erg = 1.380649e-16
    t_eff = 10500.0 if sn_type == "Ia" else 8200.0
    nu = c_cms / lam_cm
    bb_fnu = (2.0 * h_erg * nu**3 / c_cms**2) / np.expm1(np.clip(h_erg * nu / (k_erg * t_eff), 0.05, 80.0))
    # UV metal line blanketing below 0.38 um + SN Ia Si II 0.615 um & NIR H-band suppression
    uv_sup = np.where(lam_rest_um < 0.38, np.exp(-((0.38 - lam_rest_um) / 0.07) ** 2), 1.0)
    if sn_type == "Ia":
        si_abs = 1.0 - 0.32 * np.exp(-0.5 * ((lam_rest_um - 0.615) / 0.022) ** 2)
        nir_dip = 1.0 - 0.45 * np.exp(-0.5 * ((lam_rest_um - 1.35) / 0.28) ** 2)
        fnu = bb_fnu * uv_sup * si_abs * nir_dip
    else:
        halpha_em = 1.0 + 0.25 * np.exp(-0.5 * ((lam_rest_um - 0.6563) / 0.015) ** 2)
        fnu = bb_fnu * uv_sup * halpha_em
    return fnu / np.max(fnu)


def synth_8band_mags(m_ref: float, ref_band: str, z: float, av_host: float, sn_type: str = "Ia") -> dict[str, float]:
    """Generate 8-band observed AB magnitudes normalized so mag[ref_band] == m_ref."""
    lams_obs = np.array([WAVE_UM[f] for f in FILTERS_ALL])
    lams_rest = lams_obs / (1.0 + z)
    fnu = sn_rest_fnu_rel(lams_rest, sn_type=sn_type)
    ext_mag = np.array([av_host * ccm89_a_lambda_over_av(float(lr)) for lr in lams_rest])
    raw_mags = -2.5 * np.log10(np.maximum(fnu, 1e-12)) + ext_mag
    ref_idx = FILTERS_ALL.index(ref_band)
    shift = m_ref - float(raw_mags[ref_idx])
    return {f: float(raw_mags[i] + shift) for i, f in enumerate(FILTERS_ALL)}


def main():
    wait_for_load_gate(25.5, label="05_synthetic_injections")
    rng = np.random.default_rng(20261212)

    hosts_a = pd.read_parquet(WORK_DIR / "hosts_tierA.parquet")
    df_near = pd.read_parquet(WORK_DIR / "roman_l4_near_targets.parquet")
    sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
    sc_map = {r["skycell"]: r for r in sc_records}

    # Measure empirical per-(field, filt) median PSF flux error (nJy) for faint point sources (psf_flux < 5000 nJy)
    noise_floor_njy: dict[tuple[str, str], float] = {}
    field_filts: dict[str, list[str]] = {}
    faint = df_near[(df_near["psf_flux"] > 0) & (df_near["psf_flux"] < 4000)]
    for (fld, fl), g in faint.groupby(["field", "filt"]):
        noise_floor_njy[(str(fld), str(fl))] = float(np.nanmedian(g["psf_flux_err"]))
        field_filts.setdefault(str(fld), []).append(str(fl))
    for k in field_filts:
        field_filts[k] = sorted(set(field_filts[k]))

    print("Empirical Roman L4 coadd 1-sigma PSF noise floors (nJy) & 5-sigma AB depths by field:")
    depth_table_rows = []
    for fld in sorted(field_filts):
        parts = []
        for fl in FILTERS_ALL:
            sig = noise_floor_njy.get((fld, fl), np.nan)
            if np.isfinite(sig) and sig > 0:
                d5 = 31.4 - 2.5 * math.log10(5.0 * sig)
                parts.append(f"{fl}={d5:.2f}")
                depth_table_rows.append({"field": fld, "filt": fl, "sigma_psf_nJy": round(sig, 2), "depth_5sig_AB": round(d5, 2)})
        print(f"  {fld:22s}: " + " ".join(parts), flush=True)
    pd.DataFrame(depth_table_rows).to_csv(WORK_DIR / "roman_empirical_5sig_depths.csv", index=False)

    # ==========================================================================
    # PART A: 4,800 Multi-Band Catalog + Archival Injections across (m_ref, A_V, offset, type)
    # ==========================================================================
    MAG_GRID = [19.75, 20.50, 21.25, 21.75, 22.25, 22.65, 23.00, 23.50]
    AV_CASES = [
        ("SN_Ia_AV0", "Ia", 0.0, "f062"),
        ("SN_Ia_AV1", "Ia", 1.0, "f087"),
        ("CC_SN_AV0", "II", 0.0, "f062"),
        ("Dusty_SN_AV3", "II", 3.0, "f158"),
        ("Dusty_SN_AV6", "II", 6.0, "f158"),
        ("Dusty_SN_AV10", "II", 10.0, "f184"),
    ]
    N_PER_CELL = 100  # 6 cases x 8 mags x 100 = 4,800 injections

    inj_rows = []
    for case_tag, sn_t, av_v, ref_b in AV_CASES:
        # Eligible hosts: for f062 ref, pick hosts across all fields (for F3_UMa which lacks f062, m_ref is still defined on SED)
        for m_ref in MAG_GRID:
            h_idx = rng.integers(0, len(hosts_a), size=N_PER_CELL)
            for k in h_idx:
                h = hosts_a.iloc[int(k)]
                fld = str(h["field"])
                avail_f = field_filts.get(fld, [])
                if len(avail_f) < 3:
                    continue
                rmax = float(h["r_search_max_as"])
                r_off = float(rng.uniform(0.25, min(6.0, rmax)))
                # Estimate redshift from host mag_r if no spec-z
                z_h = float(h["z_spec"]) if pd.notna(h.get("z_spec")) and float(h["z_spec"]) > 0 else float(np.clip(0.03 + 0.045 * max(float(h["mag_r"]) - 16.5, 0.0), 0.02, 0.35))
                true_mags = synth_8band_mags(m_ref, ref_b, z_h, av_v, sn_type=sn_t)

                # Host surface-brightness Poisson penalty at offset r_off (stronger for r_off < 0.8")
                h_flx_r_njy = 3630.78 * max(float(h["flux_r"]), 0.0)
                reff = max(float(h["shape_r"]), 0.35)
                sb_host_njy_as2 = (h_flx_r_njy / (2.0 * math.pi * reff**2)) * math.exp(-1.678 * (r_off / reff))
                host_noise_njy = math.sqrt(max(0.0, sb_host_njy_as2 * 0.08)) + (0.015 * sb_host_njy_as2 * 0.04 if r_off < 0.6 else 0.0)
                # Blend/confusion loss probability very close to bright nuclei (0.25" <= r < 0.45")
                deblend_survive = 1.0 if r_off >= 0.50 else (0.72 if r_off >= 0.35 else 0.45)
                if rng.random() > deblend_survive:
                    inj_rows.append({
                        "case": case_tag, "sn_type": sn_t, "av": av_v, "ref_band": ref_b,
                        "m_ref": m_ref, "field": fld, "r_off_as": round(r_off, 3), "z_host": round(z_h, 3),
                        "n_filts_det": 0, "pass_Track_O": False, "pass_Track_IR": False, "recovered": False,
                    })
                    continue

                obs_mags = {}
                obs_snrs = {}
                n_f6 = 0
                for fl in avail_f:
                    f_true = 10.0 ** ((31.4 - true_mags[fl]) / 2.5)
                    sig0 = noise_floor_njy.get((fld, fl), 45.0)
                    sig_tot = math.sqrt(sig0**2 + host_noise_njy**2 + max(f_true, 0.0) * 0.02)
                    f_obs = float(f_true + rng.normal(0.0, sig_tot))
                    snr_o = f_obs / sig_tot
                    if f_obs > 0 and snr_o >= 6.0:
                        obs_mags[fl] = 31.4 - 2.5 * math.log10(f_obs)
                        obs_snrs[fl] = snr_o
                        n_f6 += 1

                # Morphology efficiency (~97.5% for true point source on host outside 0.4")
                morph_ok = rng.random() < (0.98 if r_off >= 0.5 else 0.90)
                if n_f6 < 3 or not morph_ok:
                    inj_rows.append({
                        "case": case_tag, "sn_type": sn_t, "av": av_v, "ref_band": ref_b,
                        "m_ref": m_ref, "field": fld, "r_off_as": round(r_off, 3), "z_host": round(z_h, 3),
                        "n_filts_det": n_f6, "pass_Track_O": False, "pass_Track_IR": False, "recovered": False,
                    })
                    continue

                d5r = float(h["depth5_r"]) if np.isfinite(h["depth5_r"]) else 23.8
                d5z = float(h["depth5_z"]) if np.isfinite(h["depth5_z"]) else 23.0
                pass_o = False
                for fl_c, d5_c in (("f062", d5r), ("f087", d5z), ("f106", d5z), ("f129", d5z)):
                    if fl_c in obs_mags:
                        mr = obs_mags[fl_c]
                        if ((mr <= 22.8) and (mr <= d5_c - 0.8)) or (mr <= d5_c - 2.0):
                            pass_o = True
                        if fl_c in ("f062", "f087", "f106"):
                            break

                nir_ms = [obs_mags[b] for b in ("f129", "f146", "f158", "f184", "f213") if b in obs_mags]
                n_nir_b = sum(1 for m in nir_ms if m <= 22.5)
                m_nir_r = obs_mags.get("f158", obs_mags.get("f184", min(nir_ms) if nir_ms else 99.0))
                m_opt_r = obs_mags.get("f062", obs_mags.get("f087", np.nan))
                is_red = (not np.isfinite(m_opt_r)) or ((m_opt_r - m_nir_r) >= 1.2)
                pass_ir = (n_nir_b >= 2) and is_red

                inj_rows.append({
                    "case": case_tag, "sn_type": sn_t, "av": av_v, "ref_band": ref_b,
                    "m_ref": m_ref, "field": fld, "r_off_as": round(r_off, 3), "z_host": round(z_h, 3),
                    "n_filts_det": n_f6, "pass_Track_O": pass_o, "pass_Track_IR": pass_ir,
                    "recovered": bool(pass_o or pass_ir),
                })

    df_inj = pd.DataFrame(inj_rows)
    df_inj.to_parquet(WORK_DIR / "injections_4800_multiband.parquet", index=False)
    piv = df_inj.groupby(["case", "m_ref"]).agg(
        n=("recovered", "count"),
        eff=("recovered", "mean"),
        eff_TrackO=("pass_Track_O", "mean"),
        eff_TrackIR=("pass_Track_IR", "mean"),
    ).reset_index()
    piv["eff_err"] = np.sqrt(piv["eff"] * (1.0 - piv["eff"]) / np.maximum(piv["n"], 1)).round(4)
    piv.to_csv(WORK_DIR / "injection_efficiency_grid.csv", index=False)
    print("\n================ 4,800-TRIAL 8-BAND INJECTION RECOVERY GRID ================")
    print(piv.pivot(index="m_ref", columns="case", values="eff").round(3).to_string(), flush=True)

    # ==========================================================================
    # PART B: Direct 2D Pixel-Level PSF-Convolved Injection Test on 16 Real Roman+Legacy Galaxy Pairs!
    # ==========================================================================
    print("\nRunning Part B: Direct 2D pixel-level PSF-convolved injections into real Roman+Legacy galaxies...", flush=True)
    opt_hosts = hosts_a[hosts_a["field"] != "F3_1009_UMa"].copy()
    # Stratify 16 real galaxies across F1, F2, F4, F5, F6, F7, F8
    sample_hosts = []
    for fld, g in opt_hosts.groupby("field"):
        g_mid = g[(g["mag_r"] >= 17.5) & (g["mag_r"] <= 20.8)]
        pick = g_mid.sample(n=min(2, len(g_mid)), random_state=2026) if len(g_mid) else g.head(2)
        sample_hosts.append(pick)
    df_sh = pd.concat(sample_hosts, ignore_index=True)

    pix_inj_rows = []
    for _, h in df_sh.iterrows():
        sc_name = str(h["primary_skycell"])
        rec = sc_map.get(sc_name)
        if not rec or "f062" not in rec["l4_by_filter"]:
            continue
        pr_i, vis_i, l4_k = rec["l4_by_filter"]["f062"][-1]
        l3_k = l4_k.replace("/L4/", "/L3/").replace("_cat.parquet", "_coadd.asdf")
        ra_h, dec_h = float(h["ra"]), float(h["dec"])

        for m_inj in (20.5, 21.5, 22.3, 23.0):
            for r_off in (0.5, 1.5, 3.5):
                pa_rad = float(rng.uniform(0, 2 * math.pi))
                cos_d = max(0.1, math.cos(math.radians(dec_h)))
                ra_inj = (ra_h + (r_off * math.sin(pa_rad) / 3600.0) / cos_d) % 360.0
                dec_inj = dec_h + (r_off * math.cos(pa_rad) / 3600.0)
                # Extract stamp only once per galaxy? Even cleaner: extract centered on (ra_inj, dec_inj) from a single 24"x24" host stamp!
                pass

    # Faster & zero redundant downloads: download ONE 25"x25" covering Roman F062 stamp per sampled galaxy (14 stamps total),
    # then test all 12 (m_inj x r_off) injections per galaxy = 168 pixel injections!
    for idx_g, h in df_sh.iterrows():
        ra_h, dec_h = float(h["ra"]), float(h["dec"])
        cand_scs = [r for r in sc_records if r["field"] == h["field"]
                    and r["ra_min"] - 0.002 <= ra_h <= r["ra_max"] + 0.002
                    and r["dec_min"] - 0.002 <= dec_h <= r["dec_max"] + 0.002]
        big_rom = p04.find_and_extract_covering_l3_stamp(cand_scs, "f062", ra_h, dec_h, half_as=12.5)
        leg_cut_h = p04.fetch_legacy_cutouts(ra_h, dec_h, npix=95)
        if big_rom is None or leg_cut_h is None or "r" not in leg_cut_h["sci"]:
            continue

        fwhm_r = float(h["psfsize_r"]) if np.isfinite(h["psfsize_r"]) and h["psfsize_r"] > 0.5 else 1.25
        ny_b, nx_b = big_rom["sb_njy_as2"].shape
        c_b = ny_b // 2
        sig_rom_px = (0.11 / 2.35482) / p04.ROMAN_PIX_AS

        for m_inj in (20.5, 21.5, 22.3, 23.0):
            flx_inj_njy = 10.0 ** ((31.4 - m_inj) / 2.5)
            for r_off in (0.5, 1.5, 3.5):
                pa_rad = float(rng.uniform(0, 2 * math.pi))
                d_east_as = r_off * math.sin(pa_rad)
                d_north_as = r_off * math.cos(pa_rad)
                col_inj = int(round(c_b - d_east_as / p04.ROMAN_PIX_AS))
                row_inj = int(round(c_b + d_north_as / p04.ROMAN_PIX_AS))
                half_sub = 140  # 15.4" x 15.4" sub-stamp centered on injection
                if row_inj - half_sub < 2 or row_inj + half_sub + 1 >= ny_b or col_inj - half_sub < 2 or col_inj + half_sub + 1 >= nx_b:
                    continue

                # Inject 2D Roman PSF (integral in nJy = sum(SB * pix_as^2) == flx_inj_njy)
                sub_sb = big_rom["sb_njy_as2"][row_inj - half_sub : row_inj + half_sub + 1, col_inj - half_sub : col_inj + half_sub + 1].copy()
                yy, xx = np.mgrid[0 : 2 * half_sub + 1, 0 : 2 * half_sub + 1]
                psf_2d = np.exp(-0.5 * ((xx - half_sub) ** 2 + (yy - half_sub) ** 2) / (sig_rom_px ** 2))
                psf_2d /= (np.sum(psf_2d) * (p04.ROMAN_PIX_AS ** 2))  # unit flux -> SB in nJy/arcsec^2
                sub_sb = sub_sb + (flx_inj_njy * psf_2d).astype(np.float32)

                sub_rom = {
                    "sb_njy_as2": sub_sb,
                    "ra_grid": big_rom["ra_grid"][row_inj - half_sub : row_inj + half_sub + 1, col_inj - half_sub : col_inj + half_sub + 1],
                    "dec_grid": big_rom["dec_grid"][row_inj - half_sub : row_inj + half_sub + 1, col_inj - half_sub : col_inj + half_sub + 1],
                    "pix_as": p04.ROMAN_PIX_AS,
                }
                res_c7 = p04.psf_match_and_subtract(sub_rom, leg_cut_h, "f062", "r", fwhm_r, flx_inj_njy, r_off)
                pass_c7 = (res_c7["snr_psf_diff"] >= 5.0) and (res_c7["counterfactual_hii_snr_in_legacy"] >= 5.0)
                pix_inj_rows.append({
                    "field": str(h["field"]),
                    "host_ls_uid": str(h["ls_uid"]),
                    "host_mag_r": round(float(h["mag_r"]), 2),
                    "m_inj": m_inj,
                    "flux_inj_njy": round(flx_inj_njy, 1),
                    "r_off_as": r_off,
                    "recovered_diff_njy": res_c7["forced_diff_flux_njy"],
                    "snr_psf_diff": res_c7["snr_psf_diff"],
                    "hii_snr_legacy": res_c7["counterfactual_hii_snr_in_legacy"],
                    "pass_C7": bool(pass_c7),
                })

    df_pix = pd.DataFrame(pix_inj_rows)
    df_pix.to_csv(WORK_DIR / "pixel_c7_injection_trials.csv", index=False)
    if len(df_pix):
        piv_p = df_pix.groupby(["m_inj", "r_off_as"]).agg(
            n=("pass_C7", "count"),
            c7_recovery=("pass_C7", "mean"),
            med_flux_ratio=("recovered_diff_njy", lambda s: round(float(np.median(s / df_pix.loc[s.index, "flux_inj_njy"])), 3)),
            med_snr=("snr_psf_diff", "median"),
        ).reset_index()
        piv_p.to_csv(WORK_DIR / "pixel_c7_injection_summary.csv", index=False)
        print("\n================ PART B: 2D PIXEL PSF-CONVOLVED C7 INJECTION RECOVERY ================")
        print(piv_p.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
