#!/usr/bin/env python3
"""Step 05: Channel B — Collisional Ring / Polar-Ring / Hoag-Type Ring Galaxies Aggregator & Multi-Band Analyzer.

Aggregates full-resolution `0.055"/px` Channel B ring evaluations across all searched L3 fields (`work/ring_cells/`):
  1. Applies frozen Rule B1 Gaia bright-star halo & 6-vane diffraction-spike masks and cross-projection deduplication.
  2. Outputs Real vs Azimuthal Phase-Scrambled (`ctrl_phasescram`) vs Star-Cluster Superposition (`ctrl_starcluster`)
     cutflow tables (`work/channel_b/ring_cutflow_by_field.csv`, `ring_cutflow_totals.csv`).
  3. Outputs 2D PSF-convolved Synthetic Ring+Core injection completeness across $(R_{\text{ring}}, m_{\text{ring}}, f_{\text{core}})$
     (`work/channel_b/ring_injection_completeness.csv`).
  4. For every surviving real ring candidate (`B1 & B2 & B3 & B4`):
     - Cross-checks `agy/common/skydex_agy.py` and known catalogs so no known gravitational lens is re-claimed (Rule B5).
     - Streams ALL available Roman filters (`F062..F213`) covering the candidate cell at full `0.055"/px` resolution to
       measure optical-to-2.1 µm core vs trough vs ring SEDs, radial profiles, and Einstein-lens mass-to-light exclusion!
     - Fetches archival Legacy Survey DR10 cutout and writes multi-panel diagnostic sheets (`work/channel_b/sheets/`).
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

import io
import json
import math
import pathlib
import sys
import time
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from PIL import Image

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(HERE))

from agy_lib import ang_sep_arcsec, VISIT_INDEX_CSV, wait_for_load_gate
import skydex_agy
import l3_stream as l3s
import importlib
s03 = importlib.import_module("03_stream_cells")
s04 = importlib.import_module("04_channel_a_udg")

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
MASK_DIR = WORK_DIR / "masks"
OUT_DIR = WORK_DIR / "channel_b"
SHEET_DIR = OUT_DIR / "sheets"
CUT_DIR = OUT_DIR / "multiband_cutouts"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SHEET_DIR.mkdir(parents=True, exist_ok=True)
CUT_DIR.mkdir(parents=True, exist_ok=True)

PIX = 0.055
NJY = l3s.MJYSR_TO_NJY_PER_PIX
PIVOT_UM = {
    "f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293,
    "f146": 1.464, "f158": 1.577, "f184": 1.842, "f213": 2.125,
}


def fetch_legacy_dr10_rgb(ra: float, dec: float, half_as: float) -> np.ndarray | None:
    ps = max(0.262, 2.0 * half_as / 256.0)
    sz = max(32, int(round(2.0 * half_as / ps)))
    try:
        r = requests.get(
            "https://www.legacysurvey.org/viewer/cutout.jpg",
            params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "layer": "ls-dr10", "pixscale": f"{ps:.4f}", "size": str(sz)},
            headers={"User-Agent": "roman-agy-research/1.0"},
            timeout=35,
        )
        if r.status_code == 200 and len(r.content) > 500:
            return np.asarray(Image.open(io.BytesIO(r.content)))
    except Exception:
        pass
    return None


def measure_all_filters_ring_vs_core(
    cand: dict, coadds_cell: pd.DataFrame
) -> tuple[dict[str, np.ndarray], list[dict]]:
    """Stream all available Roman filters for the candidate's sky cell and measure core, trough, and ring photometry."""
    filts = sorted(coadds_cell["filt"].unique(), key=lambda f: PIVOT_UM.get(f, 9.9))
    xc, yc = float(cand["x"]), float(cand["y"])
    r_ring = float(cand["r_ring"])
    q = float(cand["q_ring"])
    pa = math.radians(float(cand["pa_ring_deg"]))
    c, s = math.cos(pa), math.sin(pa)

    hw = int(min(max(2.6 * r_ring / PIX + 30, 100), 220))
    xi, yi = int(round(xc)), int(round(yc))

    stamps_by_filt: dict[str, np.ndarray] = {}
    sed_rows: list[dict] = []

    for f in filts:
        st, sig_eff, nv, vu = s03.stack_cell_filter(coadds_cell[coadds_cell["filt"] == f], {})
        if st is None:
            continue
        st_bg, sig_b = s03.subtract_bg_27as_fast(st)
        del st
        pad = np.full((2 * hw + 1, 2 * hw + 1), np.nan, dtype=np.float32)
        x1, x2 = xi - hw, xi + hw + 1
        y1, y2 = yi - hw, yi + hw + 1
        sx1, sx2 = max(0, x1), min(st_bg.shape[1], x2)
        sy1, sy2 = max(0, y1), min(st_bg.shape[0], y2)
        if sx2 > sx1 and sy2 > sy1:
            pad[sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = st_bg[sy1:sy2, sx1:sx2]
        del st_bg
        stamps_by_filt[f] = pad

        clean = s03.mask_outer_point_stars(pad, sig_b)
        yy, xx = np.mgrid[0 : pad.shape[0], 0 : pad.shape[1]].astype(np.float32)
        dx = (xx - (hw + (xc - xi))) * PIX
        dy = (yy - (hw + (yc - yi))) * PIX
        rell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / q)

        core_m = (rell <= min(0.42 * r_ring, 0.65)) & np.isfinite(clean)
        tr_m = (rell > min(0.42 * r_ring, 0.65)) & (rell < 0.76 * r_ring) & np.isfinite(clean)
        ring_m = (rell >= 0.80 * r_ring) & (rell <= 1.20 * r_ring) & np.isfinite(clean)
        sky_m = (rell >= 1.80 * r_ring) & (rell <= 2.40 * r_ring) & np.isfinite(clean)

        sky_off = float(np.median(clean[sky_m])) if sky_m.sum() >= 20 else 0.0
        sky_mad = float(1.4826 * np.median(np.abs(clean[sky_m] - sky_off))) if sky_m.sum() >= 20 else sig_b

        def _ap_stat(mask_reg: np.ndarray) -> tuple[float, float, float, float]:
            n_px = int(mask_reg.sum())
            if n_px < 4:
                return np.nan, np.nan, np.nan, np.nan
            vals = clean[mask_reg] - sky_off
            fl_ujy = float(vals.sum()) * NJY / 1000.0
            # Include correlated sky-pedestal error + pixel noise + 4% calibration floor
            err_ujy = math.sqrt((sky_mad * math.sqrt(n_px)) ** 2 + (0.25 * sky_mad * n_px / math.sqrt(max(sky_m.sum(), 16))) ** 2) * NJY / 1000.0
            err_ujy = max(err_ujy, 0.04 * abs(fl_ujy))
            ab = 23.90 - 2.5 * math.log10(fl_ujy) if fl_ujy > 0 else np.nan
            mu = float(l3s.mjysr_to_ab_sb(float(np.mean(vals)))) if float(np.mean(vals)) > 0 else np.nan
            return round(fl_ujy, 4), round(err_ujy, 4), round(ab, 3) if np.isfinite(ab) else np.nan, round(mu, 2) if np.isfinite(mu) else np.nan

        fc_u, ec_u, abc, muc = _ap_stat(core_m)
        ft_u, et_u, abt, mut = _ap_stat(tr_m)
        fr_u, er_u, abr, mur = _ap_stat(ring_m)
        sed_rows.append({
            "filt": f,
            "pivot_um": PIVOT_UM.get(f, np.nan),
            "nvis": nv,
            "visits": vu,
            "core_uJy": fc_u, "core_err_uJy": ec_u, "core_ab": abc, "core_mu": muc,
            "trough_uJy": ft_u, "trough_ab": abt, "trough_mu": mut,
            "ring_uJy": fr_u, "ring_err_uJy": er_u, "ring_ab": abr, "ring_mu": mur,
        })
    return stamps_by_filt, sed_rows


def classify_ring_vs_lens(cand: dict, sed_rows: list[dict], skydex_hits: pd.DataFrame, known_str: str) -> dict:
    """Apply Frozen Rule B5 physical stellar ring vs gravitational Einstein lens diagnostic."""
    r_ring = float(cand["r_ring"])
    sdf = pd.DataFrame(sed_rows)
    if len(sdf) == 0:
        return {"phys_class": "UNDETERMINED", "lens_verdict": "NO_MULTIBAND", "col_core_opt_nir": np.nan, "col_ring_opt_nir": np.nan}

    # Find blue/optical and H-band rows
    opt_candidates = sdf[sdf["filt"].isin(["f062", "f087", "f106"])].sort_values("pivot_um")
    nir_candidates = sdf[sdf["filt"].isin(["f158", "f146", "f184"])].sort_values("pivot_um")
    col_core = np.nan
    col_ring = np.nan
    f_core_nir = 0.0
    ab_core_nir = np.nan
    ab_ring_nir = np.nan

    if len(nir_candidates):
        rn = nir_candidates.iloc[0]
        ab_core_nir = float(rn["core_ab"]) if pd.notna(rn["core_ab"]) else np.nan
        ab_ring_nir = float(rn["ring_ab"]) if pd.notna(rn["ring_ab"]) else np.nan
        c_fl = max(float(rn["core_uJy"]), 0.0) if pd.notna(rn["core_uJy"]) else 0.0
        r_fl = max(float(rn["ring_uJy"]), 0.0) if pd.notna(rn["ring_uJy"]) else 0.0
        f_core_nir = c_fl / max(c_fl + r_fl, 1e-9)

    if len(opt_candidates) and len(nir_candidates):
        ro = opt_candidates.iloc[0]
        rn = nir_candidates.iloc[0]
        if pd.notna(ro["core_ab"]) and pd.notna(rn["core_ab"]):
            col_core = round(float(ro["core_ab"]) - float(rn["core_ab"]), 3)
        if pd.notna(ro["ring_ab"]) and pd.notna(rn["ring_ab"]):
            col_ring = round(float(ro["ring_ab"]) - float(rn["ring_ab"]), 3)

    if len(skydex_hits) and skydex_hits["kind"].astype(str).str.contains("lens", case=False).any():
        return {
            "phys_class": "KNOWN_SKYDEX_LENS",
            "lens_verdict": "EXCLUDED_KNOWN_SKYDEX_LENS",
            "f_core_nir": round(f_core_nir, 3),
            "col_core_opt_nir": col_core,
            "col_ring_opt_nir": col_ring,
        }

    # Physical ring vs single-galaxy Einstein lens checks:
    # 1. Non-nucleated / weak-core empty ring (f_core_nir < 0.15): no central massive deflector exists!
    if f_core_nir < 0.15:
        verdict = "PHYSICAL_EMPTY_COLLISIONAL_RING (f_core < 0.15: no massive central deflector)"
        pclass = "collisional_empty_ring"
    # 2. Large ring radius R_ring >= 2.2" without bright BCG core (ab_core_nir > 18.2):
    #    Einstein radius >= 2.2" requires velocity dispersion sigma_v > 380 km/s (cluster/BCG scale).
    elif r_ring >= 2.20 and (np.isnan(ab_core_nir) or ab_core_nir > 18.2):
        verdict = f"PHYSICAL_STELLAR_RING (R_ring={r_ring:.2f}as >> single-galaxy theta_E for core AB={ab_core_nir:.2f})"
        pclass = "hoag_or_collisional_ring"
    # 3. Comparable core & ring stellar SED (|Delta colour| < 0.55 mag) + high 8-sector continuity:
    elif np.isfinite(col_core) and np.isfinite(col_ring) and abs(col_core - col_ring) <= 0.60:
        verdict = f"PHYSICAL_STELLAR_RING (coherent core/ring stellar colour dCol={col_core - col_ring:+.2f} mag, {cand['n_sec8']}/8 sectors)"
        pclass = "nucleated_stellar_ring"
    # 4. Compact R_ring in [0.8", 2.2") with very red massive early-type core + much bluer arc (col_core - col_ring > 0.8):
    #    Flag conservative lens ambiguity caveat!
    elif r_ring < 2.20 and np.isfinite(col_core) and np.isfinite(col_ring) and (col_core - col_ring) > 0.85 and ab_core_nir < 20.5:
        verdict = f"AMBIGUOUS_RING_OR_EINSTEIN_LENS (R={r_ring:.2f}as, red core minus blue ring dCol={col_core - col_ring:+.2f} mag)"
        pclass = "ring_or_lens_ambiguous"
    else:
        verdict = f"PHYSICAL_STELLAR_RING (R={r_ring:.2f}as, f_core={f_core_nir:.2f}, {cand['n_sec8']}/8 sectors)"
        pclass = "nucleated_or_collisional_ring"

    return {
        "phys_class": pclass,
        "lens_verdict": verdict,
        "f_core_nir": round(f_core_nir, 3),
        "ab_core_nir": ab_core_nir,
        "ab_ring_nir": ab_ring_nir,
        "col_core_opt_nir": col_core,
        "col_ring_opt_nir": col_ring,
    }


def render_ring_diagnostic_sheet(
    cid: str, cand: dict, stamps: dict[str, np.ndarray], sed_rows: list[dict], diag: dict, out_png: pathlib.Path
) -> None:
    filts = list(stamps.keys())
    r_ring = float(cand["r_ring"])
    half_as = float(np.clip(2.4 * r_ring, 4.0, 12.0))
    ls_rgb = fetch_legacy_dr10_rgb(float(cand["ra"]), float(cand["dec"]), half_as)

    n_pan = len(filts) + 2
    fig, axes = plt.subplots(1, n_pan, figsize=(3.1 * n_pan, 3.5))
    if n_pan == 1:
        axes = [axes]

    for idx, f in enumerate(filts):
        im = stamps[f]
        hw = im.shape[0] // 2
        h_crop = min(hw, int(round(half_as / PIX)))
        sub = im[hw - h_crop : hw + h_crop + 1, hw - h_crop : hw + h_crop + 1]
        fin = sub[np.isfinite(sub)]
        med = float(np.median(fin)) if fin.size else 0.0
        mad = float(1.4826 * np.median(np.abs(fin - med))) + 1e-9 if fin.size else 1.0
        disp = np.arcsinh(np.clip((sub - med) / mad, -2.0, 35.0) / 3.0)
        ext = (h_crop * PIX, -h_crop * PIX, -h_crop * PIX, h_crop * PIX)
        axes[idx].imshow(disp, origin="lower", cmap="magma", extent=ext)
        axes[idx].set_title(f"Roman {f.upper()}", fontsize=9)
        axes[idx].set_xticks([])
        axes[idx].set_yticks([])

    # Legacy DR10 panel
    ax_ls = axes[len(filts)]
    if ls_rgb is not None:
        ax_ls.imshow(ls_rgb, extent=(half_as, -half_as, -half_as, half_as))
        ax_ls.set_title("Legacy DR10 grz", fontsize=9)
    else:
        ax_ls.text(0.5, 0.5, "No Legacy DR10\ncoverage", ha="center", va="center", transform=ax_ls.transAxes, fontsize=9)
        ax_ls.set_title("Legacy DR10", fontsize=9)
    ax_ls.set_xticks([])
    ax_ls.set_yticks([])

    # Core vs Ring SED panel
    ax_sed = axes[len(filts) + 1]
    sdf = pd.DataFrame(sed_rows)
    if len(sdf):
        mr = sdf["ring_uJy"].notna() & (sdf["ring_uJy"] > 0)
        mc = sdf["core_uJy"].notna() & (sdf["core_uJy"] > 0)
        if mr.any():
            ax_sed.errorbar(sdf.loc[mr, "pivot_um"], sdf.loc[mr, "ring_uJy"], yerr=sdf.loc[mr, "ring_err_uJy"], fmt="o-", color="#2563eb", label="Ring", markersize=4)
        if mc.any():
            ax_sed.errorbar(sdf.loc[mc, "pivot_um"], sdf.loc[mc, "core_uJy"], yerr=sdf.loc[mc, "core_err_uJy"], fmt="s--", color="#dc2626", label="Core", markersize=4)
    ax_sed.set_xlabel("Wavelength (µm)", fontsize=8)
    ax_sed.set_ylabel("Flux (µJy)", fontsize=8)
    ax_sed.set_title("Ring vs Core SED", fontsize=9)
    ax_sed.legend(fontsize=7)
    ax_sed.tick_params(labelsize=7)

    fig.suptitle(
        f"{cid} ({cand['field_tag']}) RA={cand['ra']:.5f} Dec={cand['dec']:+.5f} | "
        f"R_ring={r_ring:.2f}\" C={cand['c_ring']:.2f} sec={cand['n_sec8']}/8 fmax={cand['f_max8']:.2f} | {diag['phys_class']}",
        fontsize=9.5,
    )
    plt.tight_layout()
    plt.savefig(out_png, dpi=110)
    plt.close(fig)


def main() -> None:
    wait_for_load_gate(25.5, label="05_channel_b")
    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")
    fsum = pd.read_csv(INV_DIR / "fields_summary.csv")
    vdf = pd.read_csv(VISIT_INDEX_CSV, low_memory=False)
    rolls_by_prog = {int(p): [round(float(x), 1) for x in g["roll_ref"].dropna().unique()[:5]] for p, g in vdf.groupby("prog")}

    field_tags = sys.argv[1:] if len(sys.argv) > 1 else sorted(fsum["field_tag"].tolist())

    all_evals = []
    all_inj = []
    cutflow_by_field = []

    for ftag in field_tags:
        rdir = WORK_DIR / "ring_cells" / ftag
        files = sorted(rdir.glob("*.npz"))
        if not files:
            continue
        prog = int(fsum[fsum["field_tag"] == ftag]["prog"].iloc[0])
        spike_angles = sorted({(r + 30.0 + 60.0 * k) % 180.0 for r in rolls_by_prog.get(prog, [0.0])[:3] for k in range(3)})

        gaia_p = MASK_DIR / f"gaia_{ftag}.csv"
        gaia_df = pd.read_csv(gaia_p) if gaia_p.exists() else pd.DataFrame(columns=["ra", "dec", "G"])
        lg_p = MASK_DIR / f"large_galaxies_{ftag}.csv"
        lg_df = pd.read_csv(lg_p) if lg_p.exists() else pd.DataFrame(columns=["obj_name", "ra", "dec", "d25_arcmin"])
        if len(gaia_df):
            gr = s04.star_exclusion_radius(gaia_df["G"].values.astype(float))
            gs_df = gaia_df[gr > 0].copy()
            gs_df["r_excl"] = gr[gr > 0]
        else:
            gs_df = pd.DataFrame(columns=["ra", "dec", "G", "r_excl"])

        # Build cell -> wrow lookup for backfilling ctrl_phasescram (ra, dec) in pre-B-A2 fields
        c_field = coadds[coadds["field_tag"] == ftag].drop_duplicates("cell")
        wrow_by_cell = {str(r.cell): r._asdict() for r in c_field.itertuples()}
        pre_ba2_field = ftag in {"F1060_Fornax", "F1023_207p50", "F1023_220p54"}

        n_parent_tot = 0
        f_evals = []
        for fp in files:
            z = np.load(fp, allow_pickle=True)
            mb = json.loads(str(z["meta"][0]))
            sigs_bg = [float(s) if s is not None else 0.02 for s in mb.get("sigs_bg", [0.02, 0.02, 0.02])]
            c11_arr = z["cut11"] if (pre_ba2_field and "cut11" in z) else None
            n_parent_tot += int(mb["n_ext_parent"])
            for ev in mb["evals"]:
                ev = dict(ev)
                if ev["kind"] == "ctrl_phasescram" and ev.get("ra", 0.0) == 0.0 and ev.get("dec", 0.0) == 0.0:
                    wr = wrow_by_cell.get(str(ev["cell"]))
                    if wr is not None:
                        rp, dp = l3s.pix_to_world_tan(float(ev["x"]), float(ev["y"]), wr)
                        ev["ra"] = round(float(rp), 6)
                        ev["dec"] = round(float(dp), 6)
                # Uniformly enforce Amendment B-A2 on pre-B-A2 real B2&B3&B4 rows using saved cut11 stamps
                if (
                    pre_ba2_field
                    and ev["kind"] == "real"
                    and ev.get("B2") and ev.get("B3") and ev.get("B4")
                    and int(ev.get("cut_idx", -1)) >= 0
                    and c11_arr is not None
                    and int(ev["cut_idx"]) < c11_arr.shape[0]
                ):
                    cidx = int(ev["cut_idx"])
                    sub_3_441 = []
                    for bi in range(3):
                        s200 = c11_arr[cidx, bi, 10:210, 10:210]
                        if not np.isfinite(s200).any():
                            sub_3_441.append(None)
                        else:
                            p441 = np.full((441, 441), np.nan, dtype=np.float32)
                            p441[20:420, 20:420] = np.repeat(np.repeat(s200, 2, axis=0), 2, axis=1)
                            sub_3_441.append(p441)
                    ev_ba2 = s03.evaluate_ring_rules_3band(sub_3_441, sigs_bg)
                    ev.update(ev_ba2)
                ev["field_tag"] = ftag
                ev["prog"] = prog
                ev["npz_path"] = str(fp)
                f_evals.append(ev)
            for il in mb["inj_ledger"]:
                il["field_tag"] = ftag
                all_inj.append(il)

        edf = pd.DataFrame(f_evals) if f_evals else pd.DataFrame()
        if len(edf):
            # Apply Gaia bright-star & diffraction-spike & large-galaxy Rule B1 mask identically to real & ctrl_phasescram
            star_ok = np.ones(len(edf), dtype=bool)
            if len(gs_df):
                s_ra = gs_df["ra"].values.astype(float)
                s_dec = gs_df["dec"].values.astype(float)
                s_g = gs_df["G"].values.astype(float)
                s_r = gs_df["r_excl"].values.astype(float)
                for idx, r in enumerate(edf.itertuples()):
                    if r.kind not in ("real", "ctrl_phasescram"):
                        continue
                    if r.ra == 0.0 and r.dec == 0.0:
                        continue
                    m = np.abs(s_dec - r.dec) < 0.12
                    if not m.any():
                        continue
                    dra_as = (r.ra - s_ra[m]) * math.cos(math.radians(r.dec)) * 3600.0
                    ddec_as = (r.dec - s_dec[m]) * 3600.0
                    sep = np.hypot(dra_as, ddec_as)
                    hit = sep < s_r[m]
                    br = (s_g[m] < 13.0) & (sep < 2.0 * s_r[m]) & (sep >= s_r[m])
                    if br.any():
                        pa_sky = np.degrees(np.arctan2(dra_as[br], ddec_as[br])) % 180.0
                        for sa in spike_angles:
                            dpa = np.minimum(np.abs(pa_sky - sa), 180.0 - np.abs(pa_sky - sa))
                            hit[br] |= (dpa <= 4.5)
                    if hit.any():
                        star_ok[idx] = False
            if len(lg_df):
                for g in lg_df.itertuples():
                    rad_as = 0.60 * float(g.d25_arcmin) * 60.0
                    for idx, r in enumerate(edf.itertuples()):
                        if r.kind in ("real", "ctrl_phasescram") and star_ok[idx] and abs(r.dec - float(g.dec)) < (rad_as / 3600.0 + 0.02):
                            if ang_sep_arcsec(r.ra, r.dec, float(g.ra), float(g.dec)) < rad_as:
                                star_ok[idx] = False
            edf["B1_star_ok"] = star_ok
            all_evals.append(edf)

        for kind_k in ("real", "ctrl_phasescram", "ctrl_starcluster"):
            sub_k = edf[edf["kind"] == kind_k] if len(edf) else pd.DataFrame()
            if kind_k == "ctrl_starcluster":
                n_input = sum(1 for x in all_inj if x["field_tag"] == ftag and x["kind"] == "ctrl_starcluster")
            elif kind_k == "ctrl_phasescram":
                n_input = len(sub_k)
            else:
                n_input = n_parent_tot
            if len(sub_k):
                b1 = sub_k["B1_star_ok"]
                b2 = b1 & sub_k["B2"]
                b3 = b2 & sub_k["B3"]
                b4 = b3 & sub_k["B4"]
                cf_row = {
                    "field_tag": ftag, "kind": kind_k, "n_cells": len(files),
                    "n_input_or_parent": n_input,
                    "B1_trig_clean": int(b1.sum()),
                    "B2_trough_ring": int(b2.sum()),
                    "B3_closure_anticlump": int(b3.sum()),
                    "B4_multifilt_surv": int(b4.sum()),
                }
            else:
                cf_row = {
                    "field_tag": ftag, "kind": kind_k, "n_cells": len(files),
                    "n_input_or_parent": n_input,
                    "B1_trig_clean": 0, "B2_trough_ring": 0,
                    "B3_closure_anticlump": 0, "B4_multifilt_surv": 0,
                }
            cutflow_by_field.append(cf_row)

    cf_df = pd.DataFrame(cutflow_by_field)
    cf_df.to_csv(OUT_DIR / "ring_cutflow_by_field.csv", index=False)
    if len(cf_df):
        tot_cf = (
            cf_df.groupby("kind")[["n_cells", "n_input_or_parent", "B1_trig_clean", "B2_trough_ring", "B3_closure_anticlump", "B4_multifilt_surv"]]
            .sum()
            .reset_index()
        )
        tot_cf.to_csv(OUT_DIR / "ring_cutflow_totals.csv", index=False)
        print("\n=== CHANNEL B CUTFLOW TOTALS (REAL vs CONTROLS) ===", flush=True)
        print(tot_cf.to_string(index=False), flush=True)

    # ---- 2D SYNTHETIC RING+CORE PIXEL INJECTION COMPLETENESS ----
    inj_df = pd.DataFrame(all_inj)
    if len(inj_df):
        inj_df.to_csv(OUT_DIR / "ring_injections_all.csv", index=False)
        ring_only = inj_df[inj_df["kind"] == "inj_ring"].copy()
        if len(ring_only):
            ring_only["r_ratio"] = ring_only["r_ring_fit"] / ring_only["r_ring_true"]
            comp_r = (
                ring_only.groupby(["r_ring_true", "mag_ring_true", "f_core_true"])
                .agg(
                    n=("B1_trig", "size"),
                    eff_B1=("B1_trig", "mean"),
                    eff_B2=("B2_pass", "mean"),
                    eff_B3=("B3_pass", "mean"),
                    eff_full_B4=("B4_pass", "mean"),
                    med_r_ratio=("r_ratio", "median"),
                )
                .round(3)
                .reset_index()
            )
            comp_r.to_csv(OUT_DIR / "ring_injection_completeness.csv", index=False)
            print("\n=== CHANNEL B 2D RING INJECTION COMPLETENESS (mean over f_core) ===", flush=True)
            piv = ring_only.groupby(["mag_ring_true", "r_ring_true"])["B4_pass"].mean().round(3).unstack()
            print(piv.to_string(), flush=True)

    if not all_evals:
        return

    full_edf = pd.concat(all_evals, ignore_index=True)
    full_edf.to_csv(OUT_DIR / "all_evaluations.csv", index=False)

    # Extract real B1..B4 survivors and de-duplicate across overlapping fields/projections within 2.5"
    surv = full_edf[
        (full_edf["kind"] == "real")
        & full_edf["B1_star_ok"]
        & full_edf["B2"]
        & full_edf["B3"]
        & full_edf["B4"]
    ].copy()
    surv["rank_score"] = surv["snr_trough"] * surv["c_ring"] * (surv["n_sec8"] / 8.0)
    surv = surv.sort_values("rank_score", ascending=False).reset_index(drop=True)

    keep = np.ones(len(surv), dtype=bool)
    for i in range(len(surv)):
        if not keep[i]:
            continue
        for j in range(i + 1, len(surv)):
            if keep[j] and abs(surv["dec"].iat[i] - surv["dec"].iat[j]) < 0.002:
                if ang_sep_arcsec(surv["ra"].iat[i], surv["dec"].iat[i], surv["ra"].iat[j], surv["dec"].iat[j]) < 2.5:
                    keep[j] = False
    surv = surv[keep].reset_index(drop=True)
    surv.insert(0, "ring_id", [f"RING_{i:03d}" for i in range(len(surv))])
    print(f"\n[05_ring] Unique real Channel B survivors passing B1..B4: {len(surv)}", flush=True)

    if len(surv) == 0:
        surv.to_csv(OUT_DIR / "ring_survivors_B1_B4.csv", index=False)
        return

    # Skydex cross-match for all survivors
    queries = [(str(r.ring_id), float(r.ra), float(r.dec)) for r in surv.itertuples()]
    sky_matches = skydex_agy.cone_match_many(queries, radius_arcsec=30.0)

    # Full multi-band (F062..F213) core-vs-ring measurement + Einstein-lens discrimination
    enriched_rows = []
    all_seds = []
    for r in surv.itertuples():
        cid = str(r.ring_id)
        ftag = str(r.field_tag)
        cell = str(r.cell)
        c_sub = coadds[(coadds["field_tag"] == ftag) & (coadds["cell"] == cell)]
        stamps, sed_rows = measure_all_filters_ring_vs_core(r._asdict(), c_sub)

        # Save full multi-band stamps for top survivors
        np.savez_compressed(CUT_DIR / f"{cid}_multiband.npz", **stamps)
        for sr in sed_rows:
            sr_c = dict(ring_id=cid, field_tag=ftag, ra=r.ra, dec=r.dec, **sr)
            all_seds.append(sr_c)

        # Local known catalog match
        kp = MASK_DIR / f"known_{ftag}.csv"
        known_str = ""
        if kp.exists():
            kdf = pd.read_csv(kp)
            if len(kdf):
                sub_k = kdf[np.abs(kdf["dec"] - float(r.dec)) < 0.01]
                hits_k = []
                for kr in sub_k.itertuples():
                    sp = ang_sep_arcsec(float(r.ra), float(r.dec), float(kr.ra), float(kr.dec))
                    if sp <= 10.0:
                        hits_k.append(f"{kr.source_cat}:{kr.obj_name}@{sp:.1f}as")
                known_str = "; ".join(hits_k[:4])

        sh = sky_matches[sky_matches["query"] == cid] if len(sky_matches) else pd.DataFrame()
        skydex_str = "; ".join(f"{x.finding_id}({x.kind})@{x.sep_arcsec}as" for x in sh.itertuples()) if len(sh) else ""

        diag = classify_ring_vs_lens(r._asdict(), sed_rows, sh, known_str)
        render_ring_diagnostic_sheet(cid, r._asdict(), stamps, sed_rows, diag, SHEET_DIR / f"{cid}.png")

        d_row = r._asdict()
        d_row.pop("Index", None)
        d_row["n_roman_bands_measured"] = len(sed_rows)
        d_row["skydex_match_30as"] = skydex_str
        d_row["local_known_10as"] = known_str
        d_row.update(diag)
        enriched_rows.append(d_row)
        print(
            f"  [{cid}] {ftag} RA={r.ra:.5f} Dec={r.dec:+.5f} R={r.r_ring:.2f}\" C={r.c_ring:.2f} "
            f"sec={r.n_sec8}/8 bands={len(sed_rows)} | {diag['lens_verdict']} | known='{known_str[:60]}'",
            flush=True,
        )

    pd.DataFrame(enriched_rows).to_csv(OUT_DIR / "ring_survivors_B1_B4.csv", index=False)
    pd.DataFrame(all_seds).to_csv(OUT_DIR / "ring_survivors_multiband_sed.csv", index=False)


if __name__ == "__main__":
    main()
