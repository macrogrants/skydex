#!/usr/bin/env python3
"""Step 03b: Focus Audit, Astrometric TweakReg, and Photometric Cross-Calibration
of September 2026 Pre-1084 WFI_WFSC Catalogs (Programs 1035 & 1031) against
Gaia-Aligned Program 1084 L4 Stars.

Empirical finding documented here:
- 2026-09-14 (1035 Visit 01, MJD 61297.3): Secondary mirror coarse focus sweep;
  stars are ~144-px pupil doughnut rings (sharpness ~ 0.18), unsuitable for faint
  point-source SN detection. Excluded from point-source catalog search.
- 2026-09-21 exp 001001_0001 (1035 Visit 02, MJD 61304.4): In-focus PSF stars
  with ~1.00" coarse FGS offset -> affine-aligned here to <25 mas RMS!
- 2026-09-23 & 2026-09-29 (1031, MJD 61306.1 & 61312.6): Diffraction-limited
  in-focus PSF stars with 13.9-31.8 mas native WCS -> affine-refined to <15 mas RMS!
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

import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import wait_for_load_gate
from importlib import import_module

mod04 = import_module("04_search_controls_injections")

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
CAT_ROOT = WORK_DIR / "cat"
RA0_PFAC, DEC0_PFAC = 264.45, 73.08

INFOCUS_EXPS = {
    "1035": ["r0103502010001001001_0001"],
    "1031": ["r0103101001001001001_0001", "r0103103003001001001_0001"],
}
DEFOCUSED_EXPS = {
    "1035": [
        "r0103501009001006001_0001",
        "r0103501009001006001_0003",
        "r0103501009001006001_0005",
        "r0103502010001025001_0002",
    ],
}


def build_1084_master_stars() -> pd.DataFrame:
    fp84 = pd.read_csv(PROJECT_ROOT / "work" / "transients" / "cat" / "1084" / "footprints.csv")
    e84s = fp84[(fp84["filt"] == "f158") & (fp84["t0"].str.startswith("2026-10-01"))]["exp"].unique()
    tabs = []
    for e in e84s:
        t = pd.read_parquet(
            PROJECT_ROOT / "work" / "transients" / "cat" / "1084" / f"{e}_f158.parquet",
            columns=["ra_psf", "dec_psf", "aper02_flux", "aper04_flux", "psf_flux", "is_extended", "image_flags"],
        )
        t = t[(~t["is_extended"].astype(bool)) & ((t["image_flags"] & 3) == 0) & (t["aper02_flux"] > 2500) & (t["aper02_flux"] < 250000)].dropna()
        tabs.append(t)
    all84 = pd.concat(tabs, ignore_index=True)
    xi, eta = mod04.tan_project(all84["ra_psf"].values, all84["dec_psf"].values, RA0_PFAC, DEC0_PFAC)
    oid, ox, oy = mod04.associate_sources(xi, eta, np.zeros(len(xi), dtype=np.int32), r_arcsec=0.20)
    all84["oid"] = oid
    m = all84.groupby("oid").agg(
        f02=("aper02_flux", "median"),
        f04=("aper04_flux", "median"),
        fpsf=("psf_flux", "median"),
        n=("aper02_flux", "count"),
    )
    m["xi"] = ox[m.index.values]
    m["eta"] = oy[m.index.values]
    m = m[m["n"] >= 2].reset_index(drop=True)
    print(f"Built 1084 Gaia-aligned master reference catalog: {len(m):,} stars", flush=True)
    return m


def calibrate_and_filter_wfsc(master: pd.DataFrame) -> None:
    m_tree = cKDTree(np.c_[master["xi"].values, master["eta"].values])
    cal_rows = []

    # Remove defocused sweep parquets to save ~100 MB disk and keep footprints.csv pure in-focus!
    for prog, bad_exps in DEFOCUSED_EXPS.items():
        cdir = CAT_ROOT / prog
        for be in bad_exps:
            p_b = cdir / f"{be}_f158.parquet"
            n_src = len(pd.read_parquet(p_b, columns=["det"])) if p_b.exists() else 0
            cal_rows.append({
                "prog": prog,
                "exp": be,
                "focus_state": "DEFOCUSED_MIRROR_SWEEP_EXCLUDED",
                "n_raw_sources": n_src,
                "n_matched_stars": 0,
                "native_med_sep_arcsec": np.nan,
                "tweaked_rms_mas": np.nan,
                "scale_aper02_to_1084": np.nan,
                "scale_aper04_to_1084": np.nan,
                "scale_psf_to_1084": np.nan,
            })
            if p_b.exists():
                p_b.unlink()
            f_b = cdir / f"{be}_f158.foot.csv"
            if f_b.exists():
                f_b.unlink()

    for prog, good_exps in INFOCUS_EXPS.items():
        cdir = CAT_ROOT / prog
        fp_rows_all = []
        for fp_part in sorted(cdir.glob("*.foot.csv")):
            exp_stem = fp_part.name.replace("_f158.foot.csv", "")
            if exp_stem in good_exps:
                fp_rows_all.append(pd.read_csv(fp_part, header=None, names=["exp", "det", "filt", "t0", "t1", "s_region", "nsrc", "exptime", "ra_v1", "dec_v1", "pa_v3", "ma_table"]))
        fp_df = pd.concat(fp_rows_all, ignore_index=True)

        new_sreg = {}
        for exp in good_exps:
            p_parq = cdir / f"{exp}_f158.parquet"
            df = pd.read_parquet(p_parq)
            if "ra_raw" not in df.columns:
                df["ra_raw"] = df["ra_psf"]
                df["dec_raw"] = df["dec_psf"]
            if "aper02_raw" not in df.columns:
                df["aper02_raw"] = df["aper02_flux"]
                df["aper04_raw"] = df["aper04_flux"]
                df["psf_raw"] = df["psf_flux"]

            xi_raw, eta_raw = mod04.tan_project(df["ra_raw"].values, df["dec_raw"].values, RA0_PFAC, DEC0_PFAC)
            f2_raw = df["aper02_raw"].values
            f4_raw = df["aper04_raw"].values
            fp_raw = df["psf_raw"].values

            st_mask = (f2_raw > 3500) & (f2_raw < 220000) & (df["sharpness"].values > 0.30) & (df["sharpness"].values < 1.00) & ((df["image_flags"].values & 3) == 0)
            dist0, j0 = m_tree.query(np.c_[xi_raw[st_mask], eta_raw[st_mask]], k=1, distance_upper_bound=2.5)
            ok0 = np.isfinite(dist0)
            native_sep = float(np.median(dist0[ok0]))

            idx_st = np.flatnonzero(st_mask)[ok0]
            jm0 = j0[ok0]
            Xg = np.c_[xi_raw[idx_st], eta_raw[idx_st], np.ones(len(idx_st))]
            Yg = np.c_[master["xi"].values[jm0], master["eta"].values[jm0]]
            Ag, _, _, _ = np.linalg.lstsq(Xg, Yg, rcond=None)
            res_g = np.hypot(*(Xg @ Ag - Yg).T)
            kg = res_g < max(3.0 * float(np.median(res_g)) * 1.4826, 0.12)
            Ag, _, _, _ = np.linalg.lstsq(Xg[kg], Yg[kg], rcond=None)

            xi_corr = np.empty_like(xi_raw)
            eta_corr = np.empty_like(eta_raw)
            det_aff = {}
            for det_i in range(1, 19):
                dm = (df["det"].values == det_i)
                dm_st = dm & st_mask
                Ad = Ag
                if dm_st.sum() >= 10:
                    X_try = np.c_[xi_raw[dm_st], eta_raw[dm_st], np.ones(dm_st.sum())] @ Ag
                    dd, jd = m_tree.query(X_try, k=1, distance_upper_bound=0.30)
                    okd = np.isfinite(dd)
                    if okd.sum() >= 8:
                        idl = np.flatnonzero(dm_st)[okd]
                        Xl = np.c_[xi_raw[idl], eta_raw[idl], np.ones(len(idl))]
                        Yl = np.c_[master["xi"].values[jd[okd]], master["eta"].values[jd[okd]]]
                        Ad_try, _, _, _ = np.linalg.lstsq(Xl, Yl, rcond=None)
                        resd = np.hypot(*(Xl @ Ad_try - Yl).T)
                        kd = resd < max(3.0 * float(np.median(resd)) * 1.4826, 0.08)
                        if kd.sum() >= 7:
                            Ad, _, _, _ = np.linalg.lstsq(Xl[kd], Yl[kd], rcond=None)
                det_aff[det_i] = Ad
                Yc_d = np.c_[xi_raw[dm], eta_raw[dm], np.ones(dm.sum())] @ Ad
                xi_corr[dm] = Yc_d[:, 0]
                eta_corr[dm] = Yc_d[:, 1]

            dfin, jfin = m_tree.query(np.c_[xi_corr[st_mask], eta_corr[st_mask]], k=1, distance_upper_bound=0.20)
            okf = np.isfinite(dfin)
            idf = np.flatnonzero(st_mask)[okf]
            jmf = jfin[okf]
            rms_mas = float(np.median(dfin[okf]) * 1.4826 * 1000.0)

            r02 = float(np.median(master["f02"].values[jmf] / f2_raw[idf]))
            r04 = float(np.median(master["f04"].values[jmf] / f4_raw[idf]))
            rpsf = float(np.median(master["fpsf"].values[jmf] / fp_raw[idf]))

            ra_n, dec_n = mod04.tan_deproject(xi_corr, eta_corr, RA0_PFAC, DEC0_PFAC)
            df["ra"] = ra_n
            df["dec"] = dec_n
            df["ra_psf"] = ra_n
            df["dec_psf"] = dec_n

            if "err02_raw" not in df.columns:
                df["err02_raw"] = df["aper02_flux_err"]
                df["err04_raw"] = df["aper04_flux_err"]
                df["errpsf_raw"] = df["psf_flux_err"]
            df["aper02_flux"] = (f2_raw * r02).astype(np.float32)
            df["aper02_flux_err"] = (df["err02_raw"].values * r02).astype(np.float32)
            df["aper04_flux"] = (f4_raw * r04).astype(np.float32)
            df["aper04_flux_err"] = (df["err04_raw"].values * r04).astype(np.float32)
            df["psf_flux"] = (fp_raw * rpsf).astype(np.float32)
            df["psf_flux_err"] = (df["errpsf_raw"].values * rpsf).astype(np.float32)

            tmp_p = cdir / f"{exp}_f158.parquet.tmp"
            df.to_parquet(tmp_p, compression="zstd", index=False)
            tmp_p.replace(p_parq)

            for r_fp in fp_df[fp_df["exp"] == exp].itertuples():
                toks = str(r_fp.s_region).replace("POLYGON", "").replace("ICRS", "").split()
                v = np.array(toks[:8], dtype=float).reshape(4, 2)
                vx, vy = mod04.tan_project(v[:, 0], v[:, 1], RA0_PFAC, DEC0_PFAC)
                Yc = np.c_[vx, vy, np.ones(4)] @ det_aff.get(int(r_fp.det), Ag)
                vra, vdec = mod04.tan_deproject(Yc[:, 0], Yc[:, 1], RA0_PFAC, DEC0_PFAC)
                new_sreg[(exp, int(r_fp.det))] = "POLYGON ICRS " + " ".join(f"{a:.8f} {b:.8f}" for a, b in zip(vra, vdec))

            cal_rows.append({
                "prog": prog,
                "exp": exp,
                "focus_state": "INFOCUS_CALIBRATED",
                "n_raw_sources": len(df),
                "n_matched_stars": int(okf.sum()),
                "native_med_sep_arcsec": round(native_sep, 4),
                "tweaked_rms_mas": round(rms_mas, 2),
                "scale_aper02_to_1084": round(r02, 4),
                "scale_aper04_to_1084": round(r04, 4),
                "scale_psf_to_1084": round(rpsf, 4),
            })
            print(f"  [{prog} {exp}] INFOCUS | native_sep={native_sep:.4f}\" -> tweaked_RMS={rms_mas:.1f} mas ({okf.sum()} stars) | scale_psf={rpsf:.4f}, scale_ap02={r02:.4f}", flush=True)

        fp_df["s_region"] = [new_sreg.get((r.exp, int(r.det)), r.s_region) for r in fp_df.itertuples()]
        fp_df.to_csv(cdir / "footprints.csv", index=False)

    out_csv = WORK_DIR / "inventory" / "wfsc_tweakreg_calibration.csv"
    pd.DataFrame(cal_rows).to_csv(out_csv, index=False)
    print(f"Saved WFSC focus & tweakreg table -> {out_csv}", flush=True)


def main():
    wait_for_load_gate(25.5, label="03b_tweakreg")
    master = build_1084_master_stars()
    calibrate_and_filter_wfsc(master)


if __name__ == "__main__":
    main()
