#!/usr/bin/env python3
"""Step 02b: Supplement `known_<field_tag>.csv` with multi-table VizieR LSB/UDG/dwarf/ring catalogs,
SIMBAD TAP (including `rG` Ring Galaxies, `PoG` Polar-Ring Galaxies, `LSB`, `UDG`), and NED TAP.

Every external service is positive-control verified first (NGC 1316 / known catalog row re-find).
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import ang_sep_arcsec, wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
MASK_DIR = WORK_DIR / "masks"
HEADERS = {"User-Agent": "roman-agy-research/1.0"}
VIZ_BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

LSB_VIZ_CATS = {
    "SMUDGes_V_UDG": "J/ApJS/267/27",
    "SMUDGes_III_UDG": "J/ApJS/257/60",
    "SMUDGes_IV_UDG": "J/ApJS/261/11",
    "DES_Y3_LSBG": "J/ApJS/252/18",
    "Fornax_FDS_Dwarfs": "J/A+A/620/A165",
    "Fornax_FDS_LSB": "J/A+A/608/A142",
    "Fornax_FDS_LSB_Ext": "J/A+A/662/A43",
    "Fornax_FCC": "VII/180",
    "MGC_50Mpc": "J/AJ/167/31/tablea1",
    "UNGC_Karachentsev": "J/AJ/145/101/catalog",
    "ELVES_Satellites": "J/ApJ/933/47",
    "MATLAS_Dwarfs": "J/MNRAS/506/5494",
    "CSRG_Buta_Rings": "VII/190",
}


def viz_get(params: dict) -> tuple[int | str, str]:
    q = "&".join(f"{k}={str(v).replace('+', '%2B').replace(' ', '+')}" for k, v in params.items())
    try:
        r = requests.get(f"{VIZ_BASE}?{q}", headers=HEADERS, timeout=60)
        return r.status_code, r.text
    except Exception as exc:
        return f"ERR:{type(exc).__name__}", ""


def parse_asu_tables(txt: str) -> list[tuple[str, pd.DataFrame]]:
    out = []
    name = None
    blk = []
    for ln in txt.splitlines() + ["#END"]:
        if ln.startswith("#Name:") or ln == "#END":
            if blk and name:
                b = [x for x in blk if x and not x.startswith("#")]
                if len(b) > 3:
                    hdr = [c.strip() for c in b[0].split("\t")]
                    rows = [[c.strip() for c in x.split("\t")] for x in b[3:]]
                    rows = [x for x in rows if len(x) == len(hdr) and not all(set(c) <= set("-") for c in x)]
                    if rows:
                        out.append((name, pd.DataFrame(rows, columns=hdr)))
            name = ln[6:].strip()
            blk = []
        else:
            blk.append(ln)
    return out


def tap_csv(url: str, adql: str, timeout: int = 60) -> pd.DataFrame | None:
    try:
        r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, headers=HEADERS, timeout=timeout)
        if r.status_code != 200 or r.text.lstrip().startswith("<"):
            return None
        return pd.read_csv(io.StringIO(r.text))
    except Exception:
        return None


def main() -> None:
    wait_for_load_gate(25.5, label="02b_supplement")
    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")
    fsum = pd.read_csv(INV_DIR / "fields_summary.csv")

    # Verify VizieR catalogs with positive self-controls
    ctrl_ok = {}
    for label, cat in LSB_VIZ_CATS.items():
        st, tx = viz_get({"-source": cat, "-out.max": "3", "-out.add": "_RAJ,_DEJ"})
        ok = False
        for tname, df0 in parse_asu_tables(tx):
            if "_RAJ2000" in df0.columns:
                try:
                    ra_c, dec_c = float(df0["_RAJ2000"].iloc[0]), float(df0["_DEJ2000"].iloc[0])
                    _, tx2 = viz_get({"-source": tname, "-c": f"{ra_c:.6f} {dec_c:+.6f}", "-c.rs": "6", "-out.max": "3", "-out.add": "_RAJ,_DEJ"})
                    ok = any(len(d2) > 0 for _, d2 in parse_asu_tables(tx2))
                    if ok:
                        break
                except Exception:
                    continue
        ctrl_ok[label] = ok
        print(f"[02b] VizieR ctrl {label:20s} ({cat}): {'OK' if ok else 'NOT_CHECKED'}", flush=True)

    # Verify SIMBAD & NED on NGC 1316
    sim_url = None
    for u in ("https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"):
        sdf = tap_csv(u, "SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 50.6738, -37.2082, 0.01)) = 1")
        if sdf is not None and len(sdf) > 0:
            sim_url = u
            break
    ned_df_ctrl = tap_csv("https://ned.ipac.caltech.edu/tap/sync", "SELECT prefname, ra, dec FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 50.6738, -37.2082, 0.01)) = 1")
    ned_ok = ned_df_ctrl is not None and len(ned_df_ctrl) > 0
    print(f"[02b] SIMBAD ctrl: {'OK ('+sim_url+')' if sim_url else 'FAILED'} | NED ctrl: {'OK' if ned_ok else 'FAILED'}", flush=True)

    audit = []
    for r in fsum.itertuples():
        ftag = str(r.field_tag)
        sub = coadds[coadds["field_tag"] == ftag][["cell", "ra_center", "dec_center"]].drop_duplicates()
        ra0 = float(sub["ra_center"].median())
        dec0 = float(sub["dec_center"].median())
        seps_deg = [ang_sep_arcsec(ra0, dec0, float(x.ra_center), float(x.dec_center)) / 3600.0 for x in sub.itertuples()]
        rad_deg = min(max(seps_deg, default=0.3) + 0.20, 1.5)

        k_out = MASK_DIR / f"known_{ftag}.csv"
        base_df = pd.read_csv(k_out) if k_out.exists() else pd.DataFrame()
        # Keep HyperLEDA & 2MASS_XSC from base_df, replace supplemented sources cleanly
        if len(base_df):
            base_df = base_df[base_df["source_cat"].isin(["HyperLEDA_PGC", "2MASS_XSC"])].copy()

        new_rows = []
        counts = {}
        for label, cat in LSB_VIZ_CATS.items():
            if not ctrl_ok.get(label):
                counts[label] = "NOT_CHECKED"
                continue
            _, tx = viz_get({"-source": cat, "-c": f"{ra0:.5f} {dec0:+.5f}", "-c.rd": f"{rad_deg:.3f}", "-out.max": "5000", "-out.all": "", "-out.add": "_RAJ,_DEJ"})
            cnt = 0
            for tname, tdf in parse_asu_tables(tx):
                if "_RAJ2000" not in tdf.columns:
                    continue
                tdf = tdf.loc[:, ~tdf.columns.duplicated()]
                for rec in tdf.to_dict("records"):
                    try:
                        ra = float(rec["_RAJ2000"])
                        dec = float(rec["_DEJ2000"])
                    except Exception:
                        continue
                    oname = next((str(rec[k]).strip() for k in ("Name", "SMDG", "FDSDC", "ID", "Seq", "FCC", "Target", "Galaxy") if k in rec and str(rec[k]).strip()), "")
                    re_as = np.nan
                    for rk in ("Reff", "Re", "r_eff", "reff", "R50", "r50", "MajAxis"):
                        if rk in rec and rec[rk]:
                            try:
                                re_as = float(rec[rk])
                                break
                            except ValueError:
                                pass
                    mu_e = np.nan
                    for mk in ("mueff", "mu0g", "mu0r", "mue", "<mue>", "SB", "mu_g", "mu_r", "SuBr"):
                        if mk in rec and rec[mk]:
                            try:
                                mu_e = float(rec[mk])
                                break
                            except ValueError:
                                pass
                    d25 = np.nan
                    if "Diam25" in rec and rec["Diam25"]:
                        try:
                            d25 = float(rec["Diam25"])
                        except ValueError:
                            pass
                    new_rows.append({
                        "source_cat": label,
                        "vizier_id": tname,
                        "obj_name": oname,
                        "ra": round(ra, 6),
                        "dec": round(dec, 6),
                        "re_arcsec": round(re_as, 2) if np.isfinite(re_as) else np.nan,
                        "mu_mag_arcsec2": round(mu_e, 2) if np.isfinite(mu_e) else np.nan,
                        "d25_arcmin": round(d25, 3) if np.isfinite(d25) else np.nan,
                    })
                    cnt += 1
            counts[label] = cnt

        if sim_url:
            q_sim = (
                f"SELECT TOP 5000 main_id, ra, dec, otype, galdim_majaxis FROM basic "
                f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra0:.5f}, {dec0:.5f}, {rad_deg:.3f})) = 1 "
                f"AND (otype = 'G..' OR otype IN ('G','LSB','UDG','dG','rG','PoG','IG','GiG','GiC','GiP','BiC','PaG','SBG','EmG','bCG','AGN','Sy1','Sy2'))"
            )
            sdf = tap_csv(sim_url, q_sim)
            if sdf is not None:
                for sr in sdf.itertuples():
                    d25_s = float(sr.galdim_majaxis) if pd.notna(sr.galdim_majaxis) else np.nan
                    new_rows.append({
                        "source_cat": f"SIMBAD_{sr.otype}",
                        "vizier_id": "SIMBAD_basic",
                        "obj_name": str(sr.main_id).strip(),
                        "ra": round(float(sr.ra), 6),
                        "dec": round(float(sr.dec), 6),
                        "re_arcsec": np.nan,
                        "mu_mag_arcsec2": np.nan,
                        "d25_arcmin": round(d25_s, 3) if np.isfinite(d25_s) else np.nan,
                    })
                counts["SIMBAD_gal"] = len(sdf)

        if ned_ok:
            q_ned = (
                f"SELECT TOP 8000 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir "
                f"WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {ra0:.5f}, {dec0:.5f}, {rad_deg:.3f})) = 1 "
                f"AND prefphytype IN ('G','GPair','GTrpl','GGroup','GClstr')"
            )
            ndf = tap_csv("https://ned.ipac.caltech.edu/tap/sync", q_ned)
            if ndf is not None:
                for nr in ndf.itertuples():
                    new_rows.append({
                        "source_cat": "NED_G",
                        "vizier_id": "NED_objdir",
                        "obj_name": f"{str(nr.prefname).strip()}(z={nr.z})" if pd.notna(nr.z) else str(nr.prefname).strip(),
                        "ra": round(float(nr.ra), 6),
                        "dec": round(float(nr.dec), 6),
                        "re_arcsec": np.nan,
                        "mu_mag_arcsec2": np.nan,
                        "d25_arcmin": np.nan,
                    })
                counts["NED_G"] = len(ndf)

        merged = pd.concat([base_df, pd.DataFrame(new_rows)], ignore_index=True) if new_rows else base_df
        merged.to_csv(k_out, index=False)
        lg = merged[merged["d25_arcmin"] >= 1.0].sort_values("d25_arcmin", ascending=False).drop_duplicates(["ra", "dec"]).reset_index(drop=True) if len(merged) else merged
        lg.to_csv(MASK_DIR / f"large_galaxies_{ftag}.csv", index=False)

        lsb_tot = sum(v for k, v in counts.items() if isinstance(v, int) and ("SMUDGes" in k or "DES" in k or "FDS" in k or "FCC" in k or "ELVES" in k or "MATLAS" in k))
        print(f"[02b] {ftag:14s}: total_known={len(merged):5d}, LSB/UDG_rows={lsb_tot:4d}, D25>=1'={len(lg):2d} | {counts}", flush=True)
        audit.append({"field_tag": ftag, "total_known": len(merged), "lsb_udg_rows": lsb_tot, "large_d25": len(lg), "counts": counts})

    (MASK_DIR / "supplement_known_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
