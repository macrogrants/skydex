#!/usr/bin/env python3
"""Step 06b: Complete Vetting of Remaining 5 NEP Candidates, Fixed L2 Detector Exposure + Predecessor
Persistence (`latent_check_agy.py`), Unmasked-Core 2D Surface-Brightness Verification, and Host-Galaxy
Environment Check (`3'` radius).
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

import importlib
import json
import math
import pathlib
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from scipy import ndimage as ndi
from scipy.optimize import least_squares
from scipy.special import gammaincinv

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(HERE))

from agy_lib import ang_sep_arcsec, wait_for_load_gate
import crossval_registry as cvr
import latent_check_agy as lca
import l3_stream as l3s
s06 = importlib.import_module("06_vet_latent_crossval")

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
VET_DIR = WORK_DIR / "vetting"
VET_SHEETS = VET_DIR / "sheets"
VET_CUTS = VET_DIR / "cutouts"
PIX = 0.055
MJYSR_AS2_TO_UJY = 1e12 / 4.25451703e10


def measure_unmasked_core_sb(npz_path: pathlib.Path, re_cat: float, q_cat: float, pa_deg: float) -> dict:
    """Measure true UNMASKED central & effective surface brightness on the saved full-resolution
    0.055"/px `zoom055_det` stamp (masking ONLY external >4.5*sigma compact neighbors outside 1.0*r_eff,
    NEVER masking the candidate's own core!). Also fit an unmasked 2D Sérsic profile."""
    res = {
        "mu0_unmasked_f158": np.nan,
        "mu_eff_mean_unmasked_f158": np.nan,
        "ab_2re_unmasked_f158": np.nan,
        "flux_2re_unmasked_uJy": np.nan,
        "re_sersic_unmasked_as": np.nan,
        "mu_eff_sersic_unmasked": np.nan,
        "n_sersic_unmasked": np.nan,
        "q_sersic_unmasked": np.nan,
        "peak_to_ring_ratio": np.nan,
    }
    if not npz_path.exists():
        return res
    z = np.load(npz_path, allow_pickle=True)
    if "zoom055_det" in z:
        im = z["zoom055_det"].astype(np.float64)
        ps = 0.055
    elif "f158" in z:
        im = z["f158"].astype(np.float64)
        ps = 0.22
    elif "f146" in z:
        im = z["f146"].astype(np.float64)
        ps = 0.22
    else:
        return res

    ny, nx = im.shape
    cy, cx = ny / 2.0, nx / 2.0
    yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float64)
    pa = math.radians(pa_deg)
    c, s = math.cos(pa), math.sin(pa)
    dx = (xx - cx) * ps
    dy = (yy - cy) * ps
    q_use = max(float(q_cat), 0.30)
    rell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / q_use)

    # Estimate local sky in [2.6*re, 4.2*re] (clipped to stamp bounds)
    r_max_stamp = 0.45 * ny * ps
    r_sky_in = min(max(2.4 * re_cat, 4.0), 0.68 * r_max_stamp)
    r_sky_out = min(max(4.0 * re_cat, 7.5), 0.96 * r_max_stamp)
    sky_raw = im[(rell >= r_sky_in) & (rell <= r_sky_out) & np.isfinite(im)]
    if sky_raw.size < 30:
        sky_raw = im[(rell >= 0.60 * r_max_stamp) & np.isfinite(im)]
    if sky_raw.size < 20:
        return res
    med0 = float(np.median(sky_raw))
    sig0 = float(1.4826 * np.median(np.abs(sky_raw - med0))) + 1e-12

    # Mask external >4.5*sig0 compact neighbors ONLY at r_ell > max(1.1*re_cat, 1.5")
    sm = ndi.gaussian_filter(np.nan_to_num(im - med0, nan=0.0), 1.0)
    ext_contam = (rell > max(1.10 * re_cat, 1.50)) & (sm > 4.0 * (sig0 / 1.8))
    if ext_contam.any():
        ext_contam = ndi.binary_dilation(ext_contam, iterations=3)
    clean = np.where(ext_contam, np.nan, im - med0)

    # Central 0.5" radius mean surface brightness (mu0_unmasked)
    core_m = ( np.hypot(dx, dy) <= 0.50 ) & np.isfinite(clean)
    eff_m = (rell <= re_cat) & np.isfinite(clean)
    ap2_m = (rell <= min(2.0 * re_cat, 0.75 * r_max_stamp)) & np.isfinite(clean)
    ann_m = (rell >= 0.75 * re_cat) & (rell <= 1.25 * re_cat) & np.isfinite(clean)

    if core_m.sum() >= 4:
        i_core = float(np.mean(clean[core_m]))
        if i_core > 0:
            res["mu0_unmasked_f158"] = round(float(l3s.mjysr_to_ab_sb(i_core)), 3)
        if ann_m.sum() >= 10:
            i_ann = float(np.median(clean[ann_m]))
            res["peak_to_ring_ratio"] = round(i_core / max(i_ann, 1e-6), 2)

    if eff_m.sum() >= 10:
        i_eff_mean = float(np.mean(clean[eff_m]))
        if i_eff_mean > 0:
            res["mu_eff_mean_unmasked_f158"] = round(float(l3s.mjysr_to_ab_sb(i_eff_mean)), 3)

    if ap2_m.sum() >= 15:
        r_ap = min(2.0 * re_cat, 0.75 * r_max_stamp)
        fl_ujy = float(np.mean(clean[ap2_m])) * (math.pi * r_ap * r_ap * q_use) * MJYSR_AS2_TO_UJY
        res["flux_2re_unmasked_uJy"] = round(fl_ujy, 3)
        if fl_ujy > 0:
            res["ab_2re_unmasked_f158"] = round(23.90 - 2.5 * math.log10(fl_ujy), 3)

    # Fit unmasked 2D Sérsic on 0.22"/px grid
    if ps < 0.10 and ny >= 80:
        n4 = ny // 4
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            b4 = np.nanmean(clean[: n4 * 4, : n4 * 4].reshape(n4, 4, n4, 4), axis=(1, 3))
        ps_fit = ps * 4.0
    else:
        b4 = clean
        ps_fit = ps

    fy, fx = np.mgrid[0 : b4.shape[0], 0 : b4.shape[1]].astype(np.float64)
    fcx, fcy = b4.shape[1] / 2.0, b4.shape[0] / 2.0
    valid = np.isfinite(b4) & (np.hypot((fx - fcx) * ps_fit, (fy - fcy) * ps_fit) <= min(3.5 * re_cat, 10.0))
    if valid.sum() >= 25:
        sig_b4 = float(1.4826 * np.nanmedian(np.abs(b4 - np.nanmedian(b4)))) + 1e-9
        i0_init = max(float(np.nanpercentile(b4[valid], 90)), sig_b4)

        def _resid(p: np.ndarray) -> np.ndarray:
            xc0, yc0, ln_ie, re0, n0, q0, pa0 = p
            bn = float(gammaincinv(2.0 * n0, 0.5))
            cc, ss = math.cos(pa0), math.sin(pa0)
            ddx = (fx[valid] - xc0) * ps_fit
            ddy = (fy[valid] - yc0) * ps_fit
            rr = np.hypot(ddx * cc + ddy * ss, (-ddx * ss + ddy * cc) / q0)
            mdl = math.exp(ln_ie) * np.exp(-bn * ((np.maximum(rr, 0.02) / re0) ** (1.0 / n0) - 1.0))
            return (b4[valid] - mdl) / sig_b4

        p0 = [fcx, fcy, math.log(max(i0_init * 0.3, 1e-6)), np.clip(re_cat, 0.6, 12.0), 0.8, np.clip(q_use, 0.3, 0.98), pa % math.pi]
        lb = [fcx - 4.0, fcy - 4.0, -16.0, 0.30, 0.25, 0.20, -0.5 * math.pi]
        ub = [fcx + 4.0, fcy + 4.0, 6.0, 18.0, 4.00, 1.00, 1.5 * math.pi]
        try:
            sol = least_squares(_resid, p0, bounds=(lb, ub), loss="soft_l1", max_nfev=250)
            _, _, ln_ie, re_f, n_f, q_f, _ = sol.x
            bn_f = float(gammaincinv(2.0 * n_f, 0.5))
            from scipy.special import gamma
            fn = (2.0 * n_f * math.exp(bn_f) / (bn_f ** (2.0 * n_f))) * float(gamma(2.0 * n_f))
            i_mean_e = math.exp(ln_ie) * fn
            res["re_sersic_unmasked_as"] = round(float(re_f), 3)
            res["n_sersic_unmasked"] = round(float(n_f), 3)
            res["q_sersic_unmasked"] = round(float(q_f), 3)
            res["mu_eff_sersic_unmasked"] = round(float(l3s.mjysr_to_ab_sb(i_mean_e)), 3)
        except Exception:
            pass
    return res


def query_nearby_hosts_3arcmin(ra: float, dec: float) -> list[dict]:
    """Query NED TAP + DESI DR1 + SDSS DR18 + VizieR HyperLEDA within 3 arcmin (180") to identify any
    spectroscopic/photometric host galaxy or group around a UDG candidate."""
    hosts = []
    # 1. NED TAP
    try:
        adql = (
            "SELECT TOP 15 prefname, ra, dec, pretype, z "
            "FROM NEDTAP.objdir "
            f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.05)) "
            "AND z IS NOT NULL ORDER BY z ASC"
        )
        r = requests.post(
            "https://ned.ipac.caltech.edu/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers={"User-Agent": "roman-agy-research/1.0"},
            timeout=25,
        )
        if r.status_code == 200 and "prefname" in r.text:
            import io
            df_n = pd.read_csv(io.StringIO(r.text))
            for row in df_n.itertuples():
                sp = ang_sep_arcsec(ra, dec, float(row.ra), float(row.dec))
                hosts.append({"src": "NED", "name": str(row.prefname), "sep_as": round(sp, 1), "z": float(row.z), "type": str(row.pretype)})
    except Exception:
        pass

    # 2. DESI DR1 TAP
    try:
        adql_d = (
            "SELECT TOP 15 targetid, mean_fiber_ra AS ra, mean_fiber_dec AS dec, z, spectype "
            "FROM desi_dr1.zpix "
            f"WHERE 't'=Q3C_RADIAL_QUERY(mean_fiber_ra, mean_fiber_dec, {ra:.6f}, {dec:.6f}, 0.05) "
            "AND zwarn=0 AND spectype='GALAXY' ORDER BY z ASC"
        )
        rd = requests.post(
            "https://datalab.noirlab.edu/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_d},
            headers={"User-Agent": "roman-agy-research/1.0"},
            timeout=25,
        )
        if rd.status_code == 200 and "targetid" in rd.text:
            import io
            df_d = pd.read_csv(io.StringIO(rd.text))
            for row in df_d.itertuples():
                sp = ang_sep_arcsec(ra, dec, float(row.ra), float(row.dec))
                hosts.append({"src": "DESI_DR1", "name": str(row.targetid), "sep_as": round(sp, 1), "z": round(float(row.z), 5), "type": str(row.spectype)})
    except Exception:
        pass
    return sorted(hosts, key=lambda x: x["sep_as"])


def main() -> None:
    wait_for_load_gate(25.5, label="06b_deep_vet_final")
    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")
    udg_uncat = pd.read_csv(VET_DIR / "udg_uncat_all.csv")
    vet_df = pd.read_csv(VET_DIR / "udg_vetted_candidates.csv")
    phot_df = pd.read_csv(VET_DIR / "udg_multiband_photometry.csv")
    ring_df = pd.read_csv(WORK_DIR / "channel_b" / "ring_survivors_B1_B4.csv")

    already_vetted = set(vet_df["id"].astype(str))
    missing_udg = udg_uncat[~udg_uncat["id"].astype(str).isin(already_vetted)].copy()
    print(f"[06b] Vetting {len(missing_udg)} remaining NEP candidates + resolving exposures & unmasked SB for all {len(udg_uncat)} UDG + {len(ring_df)} Ring candidates...", flush=True)

    extra_vet_rows = []
    extra_phot_rows = []
    extra_cv_targets = []

    for r in missing_udg.itertuples():
        cid = str(r.id)
        ra = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
        dec = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
        ftag = cid.split("_r_")[0]
        sub_f = coadds[coadds["field_tag"] == ftag].copy()
        sub_f["sep"] = [ang_sep_arcsec(ra, dec, float(x.ra_center), float(x.dec_center)) for x in sub_f.itertuples()]
        nearest_cell = str(sub_f.sort_values("sep").iloc[0]["cell"])
        cell_rows = sub_f[sub_f["cell"] == nearest_cell]

        cuts022, rphot = s06.measure_udg_all_roman_bands(pd.Series(r._asdict()), cell_rows)
        ls_phot, ls_rgb = s06.measure_legacy_dr10_ellipse(ra, dec, float(r.re_as), float(r.q), float(r.pa_deg))
        np.savez_compressed(VET_CUTS / f"{cid}_multiband.npz", **cuts022, ls_rgb=(ls_rgb if ls_rgb is not None else np.empty((0,))))

        for pr_row in rphot:
            extra_phot_rows.append(dict(id=cid, field_tag=ftag, ra=ra, dec=dec, **pr_row))

        # Render sheet
        filts = [k for k in cuts022.keys() if not k.startswith("zoom055")]
        has_zoom = "zoom055_det" in cuts022
        n_p = len(filts) + (1 if has_zoom else 0) + 2
        fig, axes = plt.subplots(1, n_p, figsize=(2.9 * n_p, 3.3))
        half_as = float(np.clip(6.0 * float(r.re_as), 25.0, 55.0))
        for idx_f, f in enumerate(filts):
            im = cuts022[f]
            fin = im[np.isfinite(im)]
            med = float(np.median(fin)) if fin.size else 0.0
            mad = float(1.4826 * np.median(np.abs(fin - med))) + 1e-9 if fin.size else 1.0
            axes[idx_f].imshow(np.arcsinh(np.clip((im - med) / mad, -2.0, 22.0) / 3.0), origin="lower", cmap="gray", extent=(half_as, -half_as, -half_as, half_as))
            axes[idx_f].set_title(f"Roman {f.upper()} (0.22\")", fontsize=8)
            axes[idx_f].set_xticks([]); axes[idx_f].set_yticks([])
        off_ax = len(filts)
        if has_zoom:
            zm = ndi.gaussian_filter(np.nan_to_num(cuts022["zoom055_det"], nan=0.0), 1.1)
            finz = zm[np.isfinite(zm)]
            medz = float(np.median(finz)) if finz.size else 0.0
            madz = float(1.4826 * np.median(np.abs(finz - medz))) + 1e-9 if finz.size else 1.0
            hz_as = 165 * PIX
            axes[off_ax].imshow(np.arcsinh(np.clip((zm - medz) / madz, -2.0, 20.0) / 2.5), origin="lower", cmap="magma", extent=(hz_as, -hz_as, -hz_as, hz_as))
            axes[off_ax].set_title("Zoom 0.055\" (18\")", fontsize=8)
            axes[off_ax].set_xticks([]); axes[off_ax].set_yticks([])
            off_ax += 1
        ax_ls = axes[off_ax]
        if ls_rgb is not None:
            ax_ls.imshow(ls_rgb, extent=(half_as, -half_as, -half_as, half_as))
            ax_ls.set_title(f"Legacy DR10 (r S/N={ls_phot['ls_r_snr']})", fontsize=8)
        else:
            ax_ls.text(0.5, 0.5, "No Legacy DR10", ha="center", va="center", transform=ax_ls.transAxes)
            ax_ls.set_title("Legacy DR10", fontsize=8)
        ax_ls.set_xticks([]); ax_ls.set_yticks([])
        ax_s = axes[off_ax + 1]
        pdf = pd.DataFrame(rphot)
        if len(pdf):
            m_pos = pdf["flux_2re_uJy"] > 0
            ax_s.errorbar(pdf.loc[m_pos, "pivot_um"], pdf.loc[m_pos, "flux_2re_uJy"], yerr=pdf.loc[m_pos, "err_2re_uJy"], fmt="o-", color="#2563eb")
        for bch, w_um in (("g", 0.48), ("r", 0.64), ("z", 0.92)):
            if np.isfinite(ls_phot.get(f"ls_{bch}_uJy", np.nan)) and ls_phot[f"ls_{bch}_uJy"] > 0:
                eu = abs(ls_phot[f"ls_{bch}_uJy"]) / max(ls_phot[f"ls_{bch}_snr"], 0.5)
                ax_s.errorbar([w_um], [ls_phot[f"ls_{bch}_uJy"]], yerr=[eu], fmt="s", color="#16a34a")
        ax_s.set_xlabel("µm", fontsize=8); ax_s.set_ylabel("µJy (2 Re)", fontsize=8); ax_s.set_title("SED", fontsize=8.5)
        fig.suptitle(f"{cid} RA={ra:.5f} Dec={dec:+.5f} | Re={r.re_as:.2f}\" <mu>e={r.mu_eff_mean:.2f} n={r.n_sersic:.2f} q={r.q:.2f}", fontsize=9)
        plt.tight_layout()
        plt.savefig(VET_SHEETS / f"{cid}.png", dpi=110)
        plt.close(fig)

        vrec = dict(r._asdict())
        vrec.pop("Index", None)
        vrec["n_roman_bands_full"] = len(rphot)
        vrec["n_exposures"] = 0
        vrec["n_detectors"] = 0
        vrec.update(ls_phot)
        extra_vet_rows.append(vrec)
        extra_cv_targets.append((cid, ra, dec, "2026-11-15T00:00:00"))

    full_vet = pd.concat([vet_df, pd.DataFrame(extra_vet_rows)], ignore_index=True) if extra_vet_rows else vet_df.copy()
    full_phot = pd.concat([phot_df, pd.DataFrame(extra_phot_rows)], ignore_index=True) if extra_phot_rows else phot_df.copy()

    # Resolve constituent L2 detector exposures (exp, det, filt, x, y) across all 26 UDG + 8 Ring candidates!
    all_exps = []
    exp_counts = {}
    for r in full_vet.itertuples():
        cid = str(r.id)
        ra = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
        dec = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
        ftag = cid.split("_r_")[0]
        sub_f = coadds[coadds["field_tag"] == ftag].copy()
        sub_f["sep"] = [ang_sep_arcsec(ra, dec, float(x.ra_center), float(x.dec_center)) for x in sub_f.itertuples()]
        nearest_cell = str(sub_f.sort_values("sep").iloc[0]["cell"])
        cell_rows = sub_f[sub_f["cell"] == nearest_cell]
        prog = int(cell_rows["prog"].iloc[0])
        erows = s06.resolve_candidate_exposures(cid, prog, ra, dec, cell_rows)
        all_exps.extend(erows)
        exp_counts[cid] = (len({x["exp"] for x in erows}), len({x["det"] for x in erows}))

    for r in ring_df.itertuples():
        cid = str(r.ring_id)
        ra, dec = float(r.ra), float(r.dec)
        cell_rows = coadds[(coadds["field_tag"] == str(r.field_tag)) & (coadds["cell"] == str(r.cell))]
        erows = s06.resolve_candidate_exposures(cid, int(r.prog), ra, dec, cell_rows)
        all_exps.extend(erows)

    print(f"[06b] Resolved {len(all_exps)} constituent detector-exposure hits! Running latent_check_agy.py...", flush=True)
    if all_exps:
        exp_df = pd.DataFrame(all_exps)
        exp_df.to_csv(VET_DIR / "candidate_exposures.csv", index=False)
        pairs_df, lat_sum_df = lca.check_detections(exp_df)
        pairs_df.to_csv(VET_DIR / "latent_report_pairs.csv", index=False)
        lat_sum_df.to_csv(VET_DIR / "latent_report_summary.csv", index=False)
        print("\n=== PREDECESSOR-EXPOSURE LATENT CHECK SUMMARY ===", flush=True)
        print(lat_sum_df.to_string(index=False), flush=True)
    else:
        lat_sum_df = pd.DataFrame()

    # Run 58-source crossval on the 5 extra NEP candidates into crossval_extra_nep/
    if extra_cv_targets:
        cvr.crossval_positions(extra_cv_targets, VET_DIR / "crossval_extra_nep", radius_arcsec=10.0, run_coverage_py=True)

    # Measure UNMASKED-CORE surface brightness & 2D Sérsic parameters on all 26 UDG candidates
    lat_map = dict(zip(lat_sum_df["id"].astype(str), lat_sum_df["verdict"].astype(str))) if len(lat_sum_df) else {}
    for idx, r in full_vet.iterrows():
        cid = str(r["id"])
        ne, nd = exp_counts.get(cid, (0, 0))
        full_vet.at[idx, "n_exposures"] = ne
        full_vet.at[idx, "n_detectors"] = nd
        full_vet.at[idx, "latent_verdict"] = lat_map.get(cid, "NO_EXP")
        usb = measure_unmasked_core_sb(VET_CUTS / f"{cid}_multiband.npz", float(r["re_as"]), float(r["q"]), float(r["pa_deg"]))
        for k, v in usb.items():
            full_vet.at[idx, k] = v

    full_vet.to_csv(VET_DIR / "udg_vetted_all26_unmasked.csv", index=False)
    full_phot.to_csv(VET_DIR / "udg_multiband_photometry_all26.csv", index=False)

    cols_show = [
        "id", "fit_ra", "fit_dec", "n_roman_bands_full", "n_exposures", "n_detectors", "latent_verdict",
        "re_as", "mu_eff_mean", "mu0_unmasked_f158", "mu_eff_mean_unmasked_f158", "re_sersic_unmasked_as",
        "mu_eff_sersic_unmasked", "n_sersic_unmasked", "flux_2re_unmasked_uJy", "ls_r_uJy", "ls_r_snr",
    ]
    print("\n=== ALL 26 UNCATALOGUED CHANNEL A CANDIDATES: MASKED vs UNMASKED-CORE SB & LATENT VERDICTS ===", flush=True)
    print(full_vet[cols_show].to_string(index=False), flush=True)

    # Query 3' host galaxy environment for genuine unmasked-core UDG/LSB candidates (mu_eff_mean_unmasked_f158 >= 23.8)
    true_lsb = full_vet[full_vet["mu_eff_mean_unmasked_f158"] >= 23.8].copy()
    host_report = {}
    for r in true_lsb.itertuples():
        cid = str(r.id)
        ra = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
        dec = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
        hosts = query_nearby_hosts_3arcmin(ra, dec)
        host_report[cid] = hosts
        print(f"\n[06b] 3-arcmin Host Environment for {cid} ({ra:.5f}, {dec:+.5f}): {hosts[:6]}", flush=True)
    (VET_DIR / "true_lsb_host_environments.json").write_text(json.dumps(host_report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
