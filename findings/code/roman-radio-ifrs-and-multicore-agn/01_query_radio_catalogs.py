#!/usr/bin/env python3
"""Query VLASS (3 GHz), RACS-mid (1368 MHz), RACS-low (888 MHz), and LOFAR LoTSS DR2 (144 MHz)
across all extragalactic Roman WFI multi-band (has_red=True) fields, and merge into a
multi-frequency radio master catalog.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import math
import pathlib
import time
import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

WORK_DIR = pathlib.Path(".")
FIELDS_CSV = WORK_DIR / "roman_extragal_fields.csv"
UA = {"User-Agent": "roman-agy-radio-ifrs/1.0"}

VIZIER_MIRRORS = [
    "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
    "https://vizier.cds.unistra.fr/viz-bin/asu-tsv",
    "https://vizier.nao.ac.jp/viz-bin/asu-tsv",
]
ASTRON_TAP = "https://vo.astron.nl/tap/sync"
CASDA_TAP = "https://casda.csiro.au/casda_vo_tools/tap/sync"


def query_vlass(ra: float, dec: float, rad_deg: float) -> pd.DataFrame:
    if dec < -42.0:
        return pd.DataFrame()
    params = {
        "-source": "J/ApJS/255/30/comp",
        "-c": f"{ra:.5f} {dec:+.5f}",
        "-c.rd": f"{rad_deg:.4f}",
        "-out.max": "20000",
        "-out": "CompName,CompId,RAJ2000,DEJ2000,Ftot,e_Ftot,Fpeak,e_Fpeak,Islrms,SCode,DCMaj,DCMin",
        "Ftot": ">=2.0",
    }
    for attempt in range(3):
        url = VIZIER_MIRRORS[attempt % len(VIZIER_MIRRORS)]
        try:
            r = requests.get(url, params=params, headers=UA, timeout=60)
            r.raise_for_status()
            lines = [l for l in r.text.splitlines() if l.strip() and not l.startswith("#")]
            if len(lines) < 4:
                return pd.DataFrame()
            data_lines = lines[3:]
            df = pd.read_csv(io.StringIO("\n".join([lines[0]] + data_lines)), sep="\t", low_memory=False)
            for col in ("CompId", "RAJ2000", "DEJ2000", "Ftot", "e_Ftot", "Fpeak", "e_Fpeak", "Islrms", "DCMaj", "DCMin"):
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce")
            df = df.dropna(subset=["RAJ2000", "DEJ2000", "Ftot"])
            if "CompId" in df.columns:
                df = df[df["CompId"].fillna(0) >= 0]
            # S/N >= 5 cut on peak flux / islrms
            if "Islrms" in df.columns:
                df = df[(df["Islrms"].isna()) | (df["Islrms"] <= 0) | (df["Fpeak"] / df["Islrms"] >= 5.0)]
            return df
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] VLASS failed ({ra:.2f},{dec:.2f}): {e}", flush=True)
            time.sleep(2 * (attempt + 1))
    return pd.DataFrame()


def query_lotss(ra: float, dec: float, rad_deg: float) -> pd.DataFrame:
    if dec < -2.0:
        return pd.DataFrame()
    q = (
        "SELECT source_name, ra, dec, e_ra, e_dec, total_flux, e_total_flux, peak_flux, majax, minax, dc_maj, s_code "
        "FROM lotss_dr2.main_sources "
        f"WHERE total_flux >= 5.0 AND 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra:.5f},{dec:.5f},{rad_deg:.4f}))"
    )
    for attempt in range(3):
        try:
            r = requests.get(ASTRON_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=35)
            r.raise_for_status()
            if len(r.text.strip().splitlines()) < 2:
                return pd.DataFrame()
            df = pd.read_csv(io.StringIO(r.text), low_memory=False)
            return df.dropna(subset=["ra", "dec", "total_flux"])
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] LoTSS failed ({ra:.2f},{dec:.2f}): {e}", flush=True)
            time.sleep(2 * (attempt + 1))
    return pd.DataFrame()


def query_racs_mid(ra: float, dec: float, rad_deg: float) -> pd.DataFrame:
    if dec > 50.0:
        return pd.DataFrame()
    q = (
        "SELECT name, ra, dec, e_ra, e_dec, total_flux, e_total_flux, peak_flux, maj_axis, min_axis, dc_maj_axis, s_code, flag "
        "FROM AS110.racs_mid_sources_v01 "
        f"WHERE total_flux >= 5.0 AND 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra:.5f},{dec:.5f},{rad_deg:.4f}))"
    )
    for attempt in range(3):
        try:
            r = requests.get(CASDA_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=35)
            r.raise_for_status()
            if len(r.text.strip().splitlines()) < 2:
                return pd.DataFrame()
            df = pd.read_csv(io.StringIO(r.text), low_memory=False)
            return df.dropna(subset=["ra", "dec", "total_flux"])
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] RACS-mid failed ({ra:.2f},{dec:.2f}): {e}", flush=True)
            time.sleep(2 * (attempt + 1))
    return pd.DataFrame()


def query_racs_low(ra: float, dec: float, rad_deg: float) -> pd.DataFrame:
    if dec > 42.0:
        return pd.DataFrame()
    q = (
        "SELECT source_name, ra, dec, e_ra, e_dec, total_flux_source, e_total_flux_source, peak_flux, maj_axis, min_axis, dc_maj, s_code "
        "FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 "
        f"WHERE total_flux_source >= 5.0 AND 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra:.5f},{dec:.5f},{rad_deg:.4f}))"
    )
    for attempt in range(3):
        try:
            r = requests.get(CASDA_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=UA, timeout=35)
            r.raise_for_status()
            if len(r.text.strip().splitlines()) < 2:
                return pd.DataFrame()
            df = pd.read_csv(io.StringIO(r.text), low_memory=False)
            return df.dropna(subset=["ra", "dec", "total_flux_source"])
        except Exception as e:
            if attempt == 2:
                print(f"  [WARN] RACS-low failed ({ra:.2f},{dec:.2f}): {e}", flush=True)
            time.sleep(2 * (attempt + 1))
    return pd.DataFrame()


def unit_xyz(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    ra = np.radians(ra_deg)
    dec = np.radians(dec_deg)
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def main():
    fdf = pd.read_csv(FIELDS_CSV)
    # Query all fields with red NIR coverage (43 fields covering all multi-band extragalactic programs)
    target_fields = fdf[fdf["has_red"] == True].copy().reset_index(drop=True)
    print(f"Querying 4 radio surveys across {len(target_fields)} red-band extragalactic Roman fields...", flush=True)

    import concurrent.futures
    vlass_all, lotss_all, rmid_all, rlow_all = [], [], [], []

    def fetch_one(r):
        fid, ra, dec, rad, progs = r.field_id, float(r.ra), float(r.dec), float(r.radius_deg), r.progs
        dv = query_vlass(ra, dec, rad)
        dl = query_lotss(ra, dec, rad)
        dm = query_racs_mid(ra, dec, rad)
        dr = query_racs_low(ra, dec, rad)
        print(f"  {fid} ({ra:6.2f},{dec:+6.2f} r={rad:.2f}d progs={progs}): VLASS={len(dv):4d} LoTSS={len(dl):4d} RACS-mid={len(dm):4d} RACS-low={len(dr):4d}", flush=True)
        return fid, progs, dv, dl, dm, dr

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for fid, progs, dv, dl, dm, dr in ex.map(fetch_one, target_fields.itertuples()):
            for d, lst in ((dv, vlass_all), (dl, lotss_all), (dm, rmid_all), (dr, rlow_all)):
                if len(d):
                    d = d.copy()
                    d["field_id"] = fid
                    d["progs"] = progs
                    lst.append(d)

    df_v = pd.concat(vlass_all, ignore_index=True).drop_duplicates(subset=["CompName"]) if vlass_all else pd.DataFrame()
    df_l = pd.concat(lotss_all, ignore_index=True).drop_duplicates(subset=["source_name"]) if lotss_all else pd.DataFrame()
    df_m = pd.concat(rmid_all, ignore_index=True).drop_duplicates(subset=["name"]) if rmid_all else pd.DataFrame()
    df_r = pd.concat(rlow_all, ignore_index=True).drop_duplicates(subset=["source_name"]) if rlow_all else pd.DataFrame()

    df_v.to_csv(WORK_DIR / "radio_vlass_raw.csv", index=False)
    df_l.to_csv(WORK_DIR / "radio_lotss_raw.csv", index=False)
    df_m.to_csv(WORK_DIR / "radio_racsmid_raw.csv", index=False)
    df_r.to_csv(WORK_DIR / "radio_racslow_raw.csv", index=False)
    print(f"\nRaw unique totals: VLASS={len(df_v)}, LoTSS={len(df_l)}, RACS-mid={len(df_m)}, RACS-low={len(df_r)}", flush=True)

    # Apply compactness & flux cuts from RULES.md and build unified master table anchored VLASS > LoTSS > RACS-mid > RACS-low
    rows = []

    def add_survey(df, survey, id_col, ra_col, dec_col, ftot_col, fpeak_col, maj_col, compact_fn):
        if len(df) == 0:
            return
        for row in df.itertuples():
            ftot = float(getattr(row, ftot_col))
            fpeak = float(getattr(row, fpeak_col))
            maj = float(getattr(row, maj_col)) if pd.notna(getattr(row, maj_col)) else 0.0
            if not compact_fn(ftot, fpeak, maj, row):
                continue
            rows.append({
                "survey": survey,
                "src_id": str(getattr(row, id_col)),
                "ra": float(getattr(row, ra_col)),
                "dec": float(getattr(row, dec_col)),
                "flux_mJy": ftot,
                "peak_mJy": fpeak,
                "maj_arcsec": maj,
                "field_id": str(row.field_id),
                "progs": str(row.progs),
            })

    add_survey(df_v, "VLASS", "CompName", "RAJ2000", "DEJ2000", "Ftot", "Fpeak", "DCMaj",
               lambda ft, fp, mj, r: (ft >= 2.0 or fp >= 1.5) and (mj < 3.0 or (fp > 0 and ft / fp < 2.0)))
    add_survey(df_l, "LoTSS", "source_name", "ra", "dec", "total_flux", "peak_flux", "majax",
               lambda ft, fp, mj, r: ft >= 5.0 and mj < 10.0 and fp > 0 and (ft / fp < 2.0) and str(r.s_code) == "S")
    add_survey(df_m, "RACS-mid", "name", "ra", "dec", "total_flux", "peak_flux", "maj_axis",
               lambda ft, fp, mj, r: ft >= 5.0 and mj < 18.0 and fp > 0 and (ft / fp < 2.0))
    add_survey(df_r, "RACS-low", "source_name", "ra", "dec", "total_flux_source", "peak_flux", "maj_axis",
               lambda ft, fp, mj, r: ft >= 5.0 and mj < 18.0 and fp > 0 and (ft / fp < 2.0))

    comp_df = pd.DataFrame(rows)
    print(f"Compact radio detections passing RULES.md cuts: {len(comp_df)}", flush=True)
    print(comp_df["survey"].value_counts().to_string(), flush=True)

    # Merge cross-survey detections within 3.0 arcsec (priority order: VLASS, LoTSS, RACS-mid, RACS-low)
    prio = {"VLASS": 0, "LoTSS": 1, "RACS-mid": 2, "RACS-low": 3}
    comp_df["prio"] = comp_df["survey"].map(prio)
    comp_df = comp_df.sort_values(["prio", "flux_mJy"], ascending=[True, False]).reset_index(drop=True)

    xyz = unit_xyz(comp_df["ra"].values, comp_df["dec"].values)
    tree = cKDTree(xyz)
    chord_3as = 2.0 * math.sin(math.radians(3.0 / 3600.0) / 2.0)

    assigned = np.full(len(comp_df), -1, dtype=int)
    master = []
    for i in range(len(comp_df)):
        if assigned[i] >= 0:
            continue
        nbrs = tree.query_ball_point(xyz[i], chord_3as)
        cid = len(master)
        rec = {
            "radio_id": f"RAD_{cid+1:05d}",
            "anchor_survey": comp_df.loc[i, "survey"],
            "anchor_name": comp_df.loc[i, "src_id"],
            "ra": comp_df.loc[i, "ra"],
            "dec": comp_df.loc[i, "dec"],
            "field_id": comp_df.loc[i, "field_id"],
            "progs": comp_df.loc[i, "progs"],
            "S_3GHz_mJy": np.nan,
            "S_1368MHz_mJy": np.nan,
            "S_888MHz_mJy": np.nan,
            "S_144MHz_mJy": np.nan,
            "n_surveys": 0,
        }
        seen_s = set()
        for j in nbrs:
            if assigned[j] >= 0:
                continue
            assigned[j] = cid
            s = comp_df.loc[j, "survey"]
            if s in seen_s:
                continue
            seen_s.add(s)
            fl = comp_df.loc[j, "flux_mJy"]
            if s == "VLASS":
                rec["S_3GHz_mJy"] = fl
            elif s == "RACS-mid":
                rec["S_1368MHz_mJy"] = fl
            elif s == "RACS-low":
                rec["S_888MHz_mJy"] = fl
            elif s == "LoTSS":
                rec["S_144MHz_mJy"] = fl
        rec["n_surveys"] = len(seen_s)
        # Compute spectral index alpha (S ~ nu^alpha) using widest frequency lever arm available
        pts = []
        for nu, col in ((0.144, "S_144MHz_mJy"), (0.888, "S_888MHz_mJy"), (1.368, "S_1368MHz_mJy"), (3.0, "S_3GHz_mJy")):
            if pd.notna(rec[col]) and rec[col] > 0:
                pts.append((nu, rec[col]))
        if len(pts) >= 2:
            nu1, s1 = pts[0]
            nu2, s2 = pts[-1]
            rec["alpha_radio"] = round(math.log(s2 / s1) / math.log(nu2 / nu1), 3)
            rec["alpha_pair"] = f"{nu1:.3g}-{nu2:.3g}GHz"
        else:
            rec["alpha_radio"] = np.nan
            rec["alpha_pair"] = ""
        # Representative reference flux at highest frequency (for S_radio/S_NIR)
        rec["S_ref_mJy"] = pts[-1][1]
        rec["nu_ref_GHz"] = pts[-1][0]
        master.append(rec)

    mdf = pd.DataFrame(master)
    mdf.to_csv(WORK_DIR / "radio_master_catalog.csv", index=False)
    print(f"\nMerged unique compact radio sources: {len(mdf)}", flush=True)
    print(f"Multi-frequency (n_surveys >= 2): {(mdf['n_surveys'] >= 2).sum()}", flush=True)
    print(f"Ultra-steep spectrum (alpha < -1.0): {(mdf['alpha_radio'] < -1.0).sum()}", flush=True)


if __name__ == "__main__":
    main()
