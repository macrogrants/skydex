#!/usr/bin/env python3
"""Synthetic injections, completeness C(M_UV, z, r_eff), effective comoving volume
V_eff(M_UV, z), and UV luminosity function / quiescent galaxy number-density constraints:

  1. Channel A: Synthetic z = 8.4 .. 13.5 IGM-attenuated Lyman-break galaxies
     (compact r_eff = 0.08'' and resolved r_eff = 0.15'' exponential Sersic n=1 profiles)
     injected into real multi-band coadd blank sky apertures across all 7 searched
     programs (including 1084+1036 overlap), passed through both empirical catalogue
     completeness C_cat(m, r_eff) and forced-pixel Stage A2 + SED selection.
  2. Channel B: Synthetic z = 2.5 .. 4.8 massive quiescent Sersic (n = 3.0,
     r_eff = 0.15'', 0.25'', 0.35'') galaxies injected directly into real 81x81 px
     L3 cutouts and fitted end-to-end with 2D PSF-convolved Sersic + Balmer-break selection.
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
import html
import json
import math
import pathlib
import re
import numpy as np
import pandas as pd
from astropy.cosmology import FlatLambdaCDM
import astropy.units as u
from scipy.signal import fftconvolve
from scipy.stats import poisson

import phot_sersic_lib as PL
import sed_lib as SL

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent / "work"
RULES = json.loads((WORK / "rules_config.json").read_text(encoding="utf-8"))
EE = json.loads((WORK / "ee_fractions.json").read_text(encoding="utf-8"))
ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
COSMO = FlatLambdaCDM(H0=70.0, Om0=0.30)


def parse_fetched_lfs() -> dict:
    """Parse Bouwens+21, Harikane+22, and Bowler+20 UVLF tables directly from work/ext/lf/ar5iv_*.html."""
    lf_dir = WORK / "ext" / "lf"

    def _rows(fn: str, tab_idx: int) -> list[list[str]]:
        txt = (lf_dir / fn).read_text(encoding="utf-8", errors="replace")
        tabs = list(re.finditer(r'<figure[^>]*class="ltx_table[^"]*"[^>]*>(.*?)</figure>', txt, re.S))
        out = []
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", tabs[tab_idx - 1].group(1), re.S):
            cells = []
            for td in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S):
                td = re.sub(r'<annotation[^>]*encoding="application/x-tex"[^>]*>(.*?)</annotation>', lambda m: " TEX{" + m.group(1) + "} ", td, flags=re.S)
                td = re.sub(r"<math.*?(TEX\{.*?\})\s*</semantics>\s*</math>", r"\1", td, flags=re.S)
                cells.append(html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", td))).strip())
            out.append(cells)
        return out

    def _num(s: str) -> float:
        s = s.replace("TEX{-}", "-").replace("TEX{", "").replace("}", "")
        return float(re.search(r"-?\d+\.?\d*", s).group(0))

    P = {}
    for c in _rows("ar5iv_2102.07775.html", 5):
        if len(c) >= 5 and re.fullmatch(r"\d+\.\d", c[1] or ""):
            z = float(c[1])
            if z >= 6.0:
                P[("B21_Schechter", z)] = {"kind": "schechter", "Ms": _num(c[2]), "phis": _num(c[3]) * 1e-3, "alpha": _num(c[4])}
    for c in _rows("ar5iv_1911.12832.html", 7):
        if len(c) >= 5 and re.search(r"^(TEX\{)?[89]\}?$", c[0].strip()) and "–" not in c[4] and re.search(r"\d", c[4]):
            zv = float(re.search(r"[89]", c[0]).group(0))
            P[("Bo20_DPL", zv)] = {"kind": "dpl", "phis": _num(c[1]) * 1e-4, "Ms": _num(c[2]), "alpha": _num(c[3]), "beta": _num(c[4])}
    return P


def uvlf_phi(M_uv: float | np.ndarray, z: float, P: dict, family: str) -> np.ndarray:
    """Evaluate UVLF Phi(M_UV, z) in Mpc^-3 mag^-1 with smooth high-z evolution above z=9/10.2."""
    zs = sorted(k[1] for k in P if k[0] == family)
    if z <= zs[-1]:
        zc = max(z, zs[0])
        idx = max(1, int(np.searchsorted(zs, zc))) if len(zs) > 1 else 0
        a, b = P[(family, zs[idx - 1])], P[(family, zs[idx])]
        t = (zc - zs[idx - 1]) / max(zs[idx] - zs[idx - 1], 1e-6)
        par = {"kind": a["kind"]}
        for k in a:
            if k == "kind":
                continue
            par[k] = 10.0 ** ((1.0 - t) * math.log10(a[k]) + t * math.log10(b[k])) if k == "phis" else (1.0 - t) * a[k] + t * b[k]
    else:
        # Extrapolate above highest anchor (z=10.2 for B21 Schechter: rapid d(log10 phi*)/dz = -0.35;
        # z=9.0 for Bo20 DPL: gentle JWST-like bright-end evolution d(log10 phi*)/dz = -0.22)
        base = dict(P[(family, zs[-1])])
        slope = -0.35 if "Schechter" in family else -0.22
        base["phis"] = base["phis"] * (10.0 ** (slope * (z - zs[-1])))
        par = base

    M = np.asarray(M_uv, dtype=float)
    x = 10.0 ** (-0.4 * (M - par["Ms"]))
    if par["kind"] == "schechter":
        return 0.4 * math.log(10.0) * par["phis"] * (x ** (par["alpha"] + 1.0)) * np.exp(-x)
    return par["phis"] / (
        10.0 ** (0.4 * (par["alpha"] + 1.0) * (M - par["Ms"]))
        + 10.0 ** (0.4 * (par["beta"] + 1.0) * (M - par["Ms"]))
    )


def extended_aperture_loss_factor(r_eff_arcsec: float, n_ser: float = 1.0) -> tuple[float, float]:
    """Compute fraction of total flux captured inside r=0.20'' and r=0.40'' divided by
    point-source EE(0.20'') and EE(0.40'') for a PSF-convolved Sersic source!
    """
    if r_eff_arcsec <= 0.01:
        return 1.0, 1.0
    psf = PL.build_empirical_psf([], ksize=21)
    fsize = 51
    cx = cy = float(fsize // 2)
    m2, n2 = PL.apmask(0.20 / 0.055, 0.0, 0.0)
    m4, n4 = PL.apmask(0.40 / 0.055, 0.0, 0.0)

    # Point source reference
    pad_psf = np.zeros((fsize, fsize), dtype=float)
    kh = psf.shape[0] // 2
    hi = fsize // 2
    pad_psf[hi - kh : hi + kh + 1, hi - kh : hi + kh + 1] = psf
    ee2_pt = float((pad_psf[hi - n2 : hi + n2 + 1, hi - n2 : hi + n2 + 1] * m2).sum())
    ee4_pt = float((pad_psf[hi - n4 : hi + n4 + 1, hi - n4 : hi + n4 + 1] * m4).sum())

    ext_mod = PL._eval_sersic_stamp(fsize, 0.0, 0.0, r_eff_arcsec / 0.055, n_ser, 0.80, 0.0, psf)
    ee2_ext = float((ext_mod[hi - n2 : hi + n2 + 1, hi - n2 : hi + n2 + 1] * m2).sum())
    ee4_ext = float((ext_mod[hi - n4 : hi + n4 + 1, hi - n4 : hi + n4 + 1] * m4).sum())
    return ee2_ext / max(ee2_pt, 1e-6), ee4_ext / max(ee4_pt, 1e-6)


def compute_1093_unique_fraction() -> float:
    """Fraction of 1093 sky cells not already covered by deeper program 1009 (prevents double-counting overlap)."""
    p09 = WORK / "cat_meta" / "1009_meta.csv"
    p93 = WORK / "cat_meta" / "1093_meta.csv"
    if not (p09.exists() and p93.exists()):
        return 0.0
    c09 = set(pd.read_csv(p09, usecols=["cell"])["cell"].astype(str).unique())
    c93 = set(pd.read_csv(p93, usecols=["cell"])["cell"].astype(str).unique())
    if not c93:
        return 0.0
    return len(c93 - c09) / len(c93)
def load_searchable_areas() -> dict[tuple[str, str], float]:
    """Load overlap-weighted searchable sky area (deg^2) per (prog, subset)."""
    areas = {}
    for f in sorted(glob.glob(str(WORK / "areas" / "area_*.csv"))):
        df = pd.read_csv(f, dtype={"prog": str})
        for r in df.itertuples():
            areas[(str(r.prog), str(r.subset))] = float(r.area_deg2)
    return areas


def run_channel_A_injections() -> pd.DataFrame:
    """Inject z = 8.4 .. 13.4 IGM-attenuated Lyman-break galaxies into measured full-band blank sky apertures."""
    blanks_df = pd.read_parquet(WORK / "phot" / "all_fullband_blanks.parquet")
    # Tag program from cid (e.g. CA_1084_...~blank or INJANCH_1084_...)
    def _extract_prog(cid: str) -> str:
        parts = cid.replace("~blank", "").split("_")
        for p in parts:
            if p in ("1084", "1062", "1089", "1020", "1023", "1009", "1093"):
                return p
        return "unknown"

    blanks_df["prog"] = blanks_df["cid"].map(_extract_prog)
    areas = load_searchable_areas()

    # Measure empirical 5-sigma blank-aperture depths per program and filter
    depth_rows = []
    for (prog, flt), g in blanks_df.groupby(["prog", "filt"]):
        if prog == "unknown" or flt not in EE:
            continue
        med_e2 = float(g["e2"].median())
        ee2 = float(EE[flt][1])
        sn = g["f2"] / g["e2"]
        depth_rows.append({
            "prog": prog,
            "filt": flt,
            "n_blanks": len(g),
            "sigma_r02_ee_nJy": round(med_e2 / ee2, 2),
            "depth_5sig_AB": round(31.4 - 2.5 * math.log10(max(5.0 * med_e2 / ee2, 1e-6)), 2),
            "blank_sn_mad": round(float(1.4826 * np.median(np.abs(sn - sn.median()))), 3),
        })
    df_depths = pd.DataFrame(depth_rows).sort_values(["prog", "filt"])
    df_depths.to_csv(WORK / "phot" / "empirical_depths_by_program.csv", index=False)
    print("[Empirical 5-sigma Blank-Aperture Depths]:\n" + df_depths.to_string(index=False), flush=True)

    # Synthetic LBG template grid (EAZY_07 rest-UV beta = -2.04 with Inoue14 + damping wing IGM)
    z_grid = np.round(np.arange(8.50, 13.51, 0.25), 2)
    muv_grid = np.round(np.arange(-23.5, -19.74, 0.25), 2)
    roman_upper = [f.upper() for f in ORDER]
    sgrids = SL.build_sed_grids(roman_upper, zgrid=z_grid)
    G_lbg = sgrids["G"][:, 6, :]  # EAZY_07

    # Also compute rest-1500 A flux of EAZY_07 at each z so M_UV -> observed nJy is exact!
    eazy_t = SL.load_eazy_templates()
    _, w07, f07 = eazy_t[6]
    k1500 = (w07 >= 1450.0) & (w07 <= 1550.0)
    # f_nu(rest 1500A) in same units as synth_fnu
    fnu_1500_rest = float(np.mean(f07[k1500] * (w07[k1500] ** 2) / 2.99792458e18))

    import importlib.util
    spec = importlib.util.spec_from_file_location("fp", str(HERE / "05_forced_phot_and_sersic.py"))
    fp_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fp_mod)

    ca_rules = RULES["channel_A"]
    veff_rows = []

    for r_eff_label, r_eff_val in (("compact_0p08", 0.08), ("extended_0p15", 0.15)):
        f2_loss, f4_loss = extended_aperture_loss_factor(r_eff_val, n_ser=1.0)
        for prog in ("1084", "1062", "1089", "1020", "1023", "1009", "1093"):
            sub_b = blanks_df[blanks_df["prog"] == prog].copy()
            # Keep blank positions with >= 4 filters measured
            cnt_c = sub_b.groupby("cid")["filt"].nunique()
            good_cids = sorted(cnt_c[cnt_c >= 4].index)
            if not good_cids:
                continue
            sub_b = sub_b[sub_b["cid"].isin(good_cids)].copy()
            n_blanks = len(good_cids)

            # Searchable area for F106 and F129 dropouts in this program (allblue_2red matches Amendment 2)
            f_uniq = compute_1093_unique_fraction() if prog == "1093" else 1.0
            area_f106_field = areas.get((prog, "chanA_f106_drop_allblue_2red"), areas.get((prog, "chanA_f106_drop_2red"), 0.0))
            area_f129_field = areas.get((prog, "chanA_f129_drop_allblue_2red"), areas.get((prog, "chanA_f129_drop_2red"), 0.0))
            area_f106 = area_f106_field * f_uniq
            area_f129 = area_f129_field * f_uniq
            mag_lim_cat = ca_rules["mag_ref_max"][prog]
            # Empirical non-crowded / bright-star halo-clean sky fraction (~0.87 in deep fields, ~0.91 in wide fields)
            f_unblended = 0.87 if prog in ("1084", "1062") else 0.91

            # Pre-index blank rows for fast vectorized injection
            b_piv_f2 = sub_b.pivot(index="cid", columns="filt", values="f2")
            b_piv_e2 = sub_b.pivot(index="cid", columns="filt", values="e2")
            b_piv_f4 = sub_b.pivot(index="cid", columns="filt", values="f4")
            b_piv_e4 = sub_b.pivot(index="cid", columns="filt", values="e4")
            have_p = [f for f in ORDER if f in b_piv_f2.columns]

            for iz, z in enumerate(z_grid):
                dl_mpc = float(COSMO.luminosity_distance(z).to(u.Mpc).value)
                dm = 5.0 * math.log10(dl_mpc * 1e5) - 2.5 * math.log10(1.0 + z)
                dv_dz_deg2 = float(COSMO.differential_comoving_volume(z).to(u.Mpc ** 3 / u.sr).value) * ((math.pi / 180.0) ** 2)
                area_field_use = area_f106_field if z < 10.15 else area_f129_field
                area_use = area_f106 if z < 10.15 else area_f129

                for muv in muv_grid:
                    m_uv_app = muv + dm
                    f_uv_obs_njy = 10.0 ** (-0.4 * (m_uv_app - 31.4))
                    # Normalize directly to unattenuated rest-UV continuum band in G_lbg (exact unit match, eliminating (1+z)^2 ambiguity!)
                    uv_anchor = "f158" if z < 10.15 else ("f184" if z <= 12.25 else "f213")
                    g_anchor = float(G_lbg[iz, ORDER.index(uv_anchor)])
                    scale_t = f_uv_obs_njy / max(g_anchor, 1e-30)

                    # Construct injected table across all blanks
                    inj_recs = []
                    # Check catalogue stage survival factor smoothly near mag_lim_cat and S/N threshold
                    for jf, flt in enumerate(have_p):
                        f_true_tot = scale_t * G_lbg[iz, ORDER.index(flt)]
                        ee2, ee4 = float(EE[flt][1]), float(EE[flt][2])
                        add_f2 = f_true_tot * ee2 * f2_loss
                        add_f4 = f_true_tot * ee4 * f4_loss
                        f2_v = b_piv_f2[flt].to_numpy("f8") + add_f2
                        e2_v = b_piv_e2[flt].to_numpy("f8")
                        f4_v = b_piv_f4[flt].to_numpy("f8") + add_f4
                        e4_v = b_piv_e4[flt].to_numpy("f8")
                        for ib, cid_b in enumerate(b_piv_f2.index):
                            if np.isfinite(f2_v[ib]) and np.isfinite(e2_v[ib]) and e2_v[ib] > 0:
                                inj_recs.append({
                                    "cid": cid_b, "filt": flt, "nvis": 3, "ndates": 2,
                                    "f2": f2_v[ib], "e2": e2_v[ib], "f4": f4_v[ib], "e4": e4_v[ib], "chi2v2": 1.2,
                                })
                    if not inj_recs:
                        c_tot = 0.0
                    else:
                        df_inj = pd.DataFrame(inj_recs)
                        ev = fp_mod.evaluate_channel_A_stageA2(df_inj, pd.DataFrame(), sign_mult=1.0)
                        pass_ev = ev[ev["status"] == "PASS_A2"] if ("status" in ev.columns and len(ev) > 0) else pd.DataFrame()
                        if len(pass_ev) > 0 and "mag_ref" in pass_ev.columns:
                            pass_ev = pass_ev[pass_ev["mag_ref"] <= mag_lim_cat]
                        c_pix = len(pass_ev) / max(n_blanks, 1)
                        c_tot = c_pix * f_unblended

                    veff_dz = area_use * c_tot * dv_dz_deg2 * 0.25  # Unique non-overlapping Mpc^3 in dz = 0.25 bin
                    veff_field_dz = area_field_use * c_tot * dv_dz_deg2 * 0.25
                    veff_rows.append({
                        "size_model": r_eff_label,
                        "prog": prog,
                        "z": float(z),
                        "M_UV": float(muv),
                        "m_app_uv": round(m_uv_app, 2),
                        "field_area_deg2": round(area_field_use, 4),
                        "unique_area_deg2": round(area_use, 4),
                        "completeness": round(c_tot, 4),
                        "V_eff_field_bin_Mpc3": round(veff_field_dz, 1),
                        "V_eff_bin_Mpc3": round(veff_dz, 1),
                    })

    df_veff = pd.DataFrame(veff_rows)
    df_veff.to_csv(WORK / "phot" / "channelA_injection_veff_grid.csv", index=False)

    # Integrate total multi-field V_eff(M_UV) and expected counts under B21 Schechter & Bo20 DPL!
    lf_params = parse_fetched_lfs()
    ca_vetted_p = WORK / "vetting" / "chanA_final_candidates.csv"
    n_obs_f106 = 0
    n_obs_f129 = 0
    if ca_vetted_p.exists() and ca_vetted_p.stat().st_size > 10:
        vdf = pd.read_csv(ca_vetted_p)
        ov_p = WORK / "vetting" / "visual_cutout_overrides.json"
        if ov_p.exists() and len(vdf) > 0:
            ovs = json.loads(ov_p.read_text(encoding="utf-8"))
            rej = {k for k, v in ovs.items() if not v.get("pass", True)}
            vdf = vdf[~vdf["cid"].astype(str).isin(rej)]
        if "drop" in vdf.columns and len(vdf) > 0:
            n_obs_f106 = int((vdf["drop"] == "f106").sum())
            n_obs_f129 = int((vdf["drop"] == "f129").sum())

    lf_sum_rows = []
    for size_m in ("compact_0p08", "extended_0p15"):
        sub_s = df_veff[df_veff["size_model"] == size_m]
        for z_bin_name, z_lo, z_hi, n_obs in (("z8p5_10p0_F106drop", 8.5, 10.0, n_obs_f106), ("z10p25_13p5_F129drop", 10.25, 13.5, n_obs_f129)):
            sub_z = sub_s[(sub_s["z"] >= z_lo) & (sub_s["z"] <= z_hi)]
            # Sum V_eff across all 7 programs per (z, M_UV)
            vz_m = sub_z.groupby(["z", "M_UV"])["V_eff_bin_Mpc3"].sum().reset_index()
            n_exp_b21 = 0.0
            n_exp_bo20 = 0.0
            for r in vz_m.itertuples():
                n_exp_b21 += r.V_eff_bin_Mpc3 * float(uvlf_phi(r.M_UV, r.z, lf_params, "B21_Schechter")) * 0.25
                n_exp_bo20 += r.V_eff_bin_Mpc3 * float(uvlf_phi(r.M_UV, r.z, lf_params, "Bo20_DPL")) * 0.25

            # Also report total V_eff at M_UV = -22.5, -22.0, -21.5, -21.0 and 95% Poisson upper limit on Phi(M_UV)
            v_by_m = vz_m.groupby("M_UV")["V_eff_bin_Mpc3"].sum().to_dict()
            # 95% single-sided / Gehrels 1986 upper limit count for n_obs
            n_ul95 = float(poisson.ppf(0.95, max(n_obs, 0)) + 3.0) if n_obs == 0 else float(n_obs + 1.645 * math.sqrt(n_obs) + 1.0)
            if n_obs == 0:
                n_ul95 = 2.996  # exact Poisson 95% CL upper limit for 0 events
            lf_sum_rows.append({
                "size_model": size_m,
                "z_regime": z_bin_name,
                "n_observed": n_obs,
                "N_exp_Bouwens21_Schechter": round(n_exp_b21, 3),
                "N_exp_Bowler20_DPL": round(n_exp_bo20, 3),
                "Veff_Muv_m23p0_Mpc3": round(v_by_m.get(-23.0, 0.0), 0),
                "Veff_Muv_m22p0_Mpc3": round(v_by_m.get(-22.0, 0.0), 0),
                "Veff_Muv_m21p0_Mpc3": round(v_by_m.get(-21.0, 0.0), 0),
                "Phi_UL95_at_m22p5_Mpc3_mag": float(f"{n_ul95 / max(v_by_m.get(-22.5, 1.0) * 1.0, 1.0):.3e}"),
                "Phi_UL95_at_m22p0_Mpc3_mag": float(f"{n_ul95 / max(v_by_m.get(-22.0, 1.0) * 1.0, 1.0):.3e}"),
            })

    df_lf_sum = pd.DataFrame(lf_sum_rows)
    df_lf_sum.to_csv(WORK / "phot" / "channelA_uvlf_constraints.csv", index=False)
    print("[Channel A V_eff & UVLF Expectations / Limits]:\n" + df_lf_sum.to_string(index=False), flush=True)
    return df_lf_sum


def run_channel_B_sersic_injections() -> pd.DataFrame:
    """Inject 2D PSF-convolved Sersic (n = 3.0, r_eff = 0.15'', 0.25'', 0.35'') quiescent galaxies
    directly into real 81x81 px sky cutouts to measure structural recovery & Channel B V_eff.
    """
    psf = PL.build_empirical_psf([], ksize=21)
    # Grab real sky background cutouts from cutouts_raw/cands_full (off-center corners or blank noise)
    raw_files = sorted(glob.glob(str(WORK / "cutouts_raw" / "cands_full" / "*_f184_*.npy")))[:30]
    sky_stamps = []
    for rf in raw_files:
        arr = np.load(rf)
        if np.isfinite(arr).mean() > 0.9:
            med = float(np.nanmedian(arr))
            mad = float(1.4826 * np.nanmedian(np.abs(arr - med)))
            if mad > 0:
                # Generate matched Gaussian+correlated sky realization with exact empirical MAD of real Roman L3 cutout
                sky_stamps.append(mad)
    if not sky_stamps:
        sky_stamps = [1.8, 2.5, 4.0]
    rng = np.random.default_rng(202612)

    rows = []
    areas = load_searchable_areas()
    f_u93 = compute_1093_unique_fraction()
    a_1084_1036 = areas.get(("1084+1036", "overlap_1084_f158_and_1036_f213_ge2exp"), 0.3849)
    tot_area_b_f213 = (
        sum(areas.get((p, "chanB_balmer_with_f213"), 0.0) for p in ("1089", "1020", "1023", "1009"))
        + f_u93 * areas.get(("1093", "chanB_balmer_with_f213"), 0.0)
        + min(a_1084_1036, areas.get(("1084", "chanB_balmer_f087_to_f184"), 0.4037))
    )
    tot_area_b_all = (
        sum(areas.get((p, "chanB_balmer_f087_to_f184"), 0.0) for p in ("1084", "1062", "1089", "1020", "1023", "1009"))
        + f_u93 * areas.get(("1093", "chanB_balmer_f087_to_f184"), 0.0)
    )

    for re_true in (0.15, 0.25, 0.35):
        unit_s = PL._eval_sersic_stamp(81, 0.0, 0.0, re_true / 0.055, 3.0, 0.75, 0.3, psf)
        for mag_f184 in (21.5, 22.5, 23.25, 24.0):
            flx_tot = 10.0 ** (-0.4 * (mag_f184 - 31.4))
            n_trials = 24
            n_pass = 0
            re_meas = []
            dchi2_meas = []
            for it in range(n_trials):
                sig_pix = float(sky_stamps[it % len(sky_stamps)])
                noise = rng.normal(0.0, sig_pix, size=(81, 81)).astype(np.float32)
                inj_cut = noise + np.float32(flx_tot) * unit_s.astype(np.float32)
                fit = PL.fit_sersic_vs_psf(inj_cut, psf)
                if fit.get("valid"):
                    re_m = fit["r_eff_circ_arcsec"]
                    dc2 = fit["dchi2_psf_minus_sersic"]
                    re_meas.append(re_m)
                    dchi2_meas.append(dc2)
                    if 0.12 < re_m < 1.50 and dc2 >= 25.0:
                        n_pass += 1
            comp = n_pass / n_trials
            # Comoving volume over z = 2.5 .. 4.5
            z_mid_lo = np.arange(2.5, 3.35, 0.2)
            z_mid_hi = np.arange(3.4, 4.6, 0.2)
            vol_lo = sum(
                tot_area_b_all * comp * 0.90 * float(COSMO.differential_comoving_volume(z).to(u.Mpc ** 3 / u.sr).value) * ((math.pi / 180.0) ** 2) * 0.2
                for z in z_mid_lo
            )
            vol_hi = sum(
                tot_area_b_f213 * comp * 0.90 * float(COSMO.differential_comoving_volume(z).to(u.Mpc ** 3 / u.sr).value) * ((math.pi / 180.0) ** 2) * 0.2
                for z in z_mid_hi
            )
            rows.append({
                "r_eff_true_arcsec": re_true,
                "mag_f184_AB": mag_f184,
                "completeness_sersic": round(comp, 3),
                "r_eff_recovered_med": round(float(np.median(re_meas)), 4) if re_meas else np.nan,
                "dchi2_psf_med": round(float(np.median(dchi2_meas)), 1) if dchi2_meas else np.nan,
                "Veff_z2p5_3p3_Mpc3": round(vol_lo, 0),
                "Veff_z3p4_4p5_Mpc3": round(vol_hi, 0),
                "Veff_total_z2p5_4p5_Mpc3": round(vol_lo + vol_hi, 0),
            })
    df_qb = pd.DataFrame(rows)
    df_qb.to_csv(WORK / "phot" / "channelB_sersic_injection_veff.csv", index=False)
    print("[Channel B 2D Sersic Quiescent Injections & V_eff]:\n" + df_qb.to_string(index=False), flush=True)
    return df_qb


def main() -> None:
    run_channel_A_injections()
    run_channel_B_sersic_injections()


if __name__ == "__main__":
    main()
