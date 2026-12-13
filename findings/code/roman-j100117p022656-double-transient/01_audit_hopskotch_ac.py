#!/usr/bin/env python3
"""Channel A (SCiMMA Hopskotch AMPEL Rubin/LSST) & Channel C (Multi-Messenger
EP WXT / SVOM / IceCube / Fermi GBM / GCN Circulars) audit against all 53 Roman
commissioning programs.

Strictly isolated outputs under `agy/hop_rubin_roman/work/`.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from astropy.time import Time

PROJECT_ROOT = pathlib.Path(".")
WORK_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "work"
CODE_DIR = PROJECT_ROOT / "agy" / "hop_rubin_roman" / "code"
HOP_CACHE = PROJECT_ROOT / "agy" / "common" / "hop_cache"

sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(CODE_DIR))

import skydex_agy
from roman_wfi_lib import ang_sep_arcsec, find_roman_coverage, VISIT_INDEX_CSV


def _unit(ra, dec):
    ra = np.radians(np.asarray(ra, float))
    dec = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


def check_tns_mirror(ra: float, dec: float, rad: float = 5.0) -> str:
    proc = subprocess.run(
        [str(PROJECT_ROOT / ".venv/bin/python"), str(PROJECT_ROOT / "code/skydex/tns_mirror.py"), "cone", f"{ra:.6f}", f"{dec:.6f}", f"{rad:.1f}"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
    )
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    if len(lines) <= 1 or "0 match" in lines[0].lower():
        return "none"
    return " | ".join(lines[1:3])


def audit_channel_a() -> dict:
    print("=== CHANNEL A: SCiMMA Hopskotch AMPEL Rubin/LSST Audit ===", flush=True)
    # 1. Verify Fink TNS mirror positive control first (AT 2026amvp)
    ctrl_tns = check_tns_mirror(263.03981, 73.05540, 10.0)
    print(f"[TNS control AT 2026amvp]: {ctrl_tns}", flush=True)
    assert "2026amvp" in ctrl_tns, f"TNS mirror positive control failed: {ctrl_tns}"

    lcs = json.loads((HOP_CACHE / "ampel_roman_lightcurves.json").read_text(encoding="utf-8"))
    hop_rom = pd.read_csv(HOP_CACHE / "hop_in_roman_footprints.csv")
    amp_rows = hop_rom[hop_rom["topic"].str.startswith("ampel.")].copy()

    # Quantitatively test the 4 ampel.lsst.extragalactic-infants detections for linear asteroid motion!
    inf_rows = amp_rows[amp_rows["topic"] == "ampel.lsst.extragalactic-infants"].copy()
    inf_pts = []
    for _, r in inf_rows.iterrows():
        t_jd = float(r["event_utc"])
        inf_pts.append({
            "event_id": str(r["event_id"]),
            "jd": t_jd,
            "mjd": t_jd - 2400000.5,
            "ra": float(r["ra_deg"]),
            "dec": float(r["dec_deg"]),
            "err_arcsec": float(r["err_arcsec"]),
        })
    inf_df = pd.DataFrame(inf_pts).sort_values("jd").reset_index(drop=True)
    t_hr = (inf_df["jd"].values - inf_df["jd"].values[0]) * 24.0
    ra0, dec0 = inf_df["ra"].values[0], inf_df["dec"].values[0]
    cosd = math.cos(math.radians(dec0))
    dE_as = (inf_df["ra"].values - ra0) * cosd * 3600.0
    dN_as = (inf_df["dec"].values - dec0) * 3600.0
    # Linear fit dE = aE + vE * t_hr, dN = aN + vN * t_hr
    cE = np.polyfit(t_hr, dE_as, 1)
    cN = np.polyfit(t_hr, dN_as, 1)
    resE = dE_as - np.polyval(cE, t_hr)
    resN = dN_as - np.polyval(cN, t_hr)
    rms_as = float(np.sqrt(np.mean(resE**2 + resN**2)))
    vE, vN = float(cE[0]), float(cN[0])
    speed = math.hypot(vE, vN)
    pa_deg = (math.degrees(math.atan2(vE, vN)) + 360.0) % 360.0
    dt_min = float((inf_df["jd"].max() - inf_df["jd"].min()) * 1440.0)
    total_disp = math.hypot(dE_as[-1] - dE_as[0], dN_as[-1] - dN_as[0])
    infant_motion = {
        "n_alert_positions": len(inf_df),
        "unique_diaObjects": sorted(inf_df["event_id"].unique().tolist()),
        "jd_start": float(inf_df["jd"].min()),
        "jd_end": float(inf_df["jd"].max()),
        "mjd_mid": round(float(inf_df["mjd"].mean()), 6),
        "utc_mid": Time(float(inf_df["mjd"].mean()), format="mjd", scale="utc").isot,
        "span_min": round(dt_min, 2),
        "total_disp_arcsec": round(total_disp, 3),
        "vE_arcsec_hr": round(vE, 3),
        "vN_arcsec_hr": round(vN, 3),
        "speed_arcsec_hr": round(speed, 3),
        "pa_deg": round(pa_deg, 2),
        "linear_rms_arcsec": round(rms_as, 4),
        "verdict": "SOLAR_SYSTEM_MOVER_REJECTED_AS_INFANT_SN" if (speed > 1.0 and rms_as < 0.5) else "INCONCLUSIVE",
    }
    print(f"[Infant cluster motion test]: speed={speed:.2f}\"/hr (vE={vE:+.2f}, vN={vN:+.2f}), PA={pa_deg:.1f} deg, span={dt_min:.1f} min, disp={total_disp:.2f}\", linear RMS={rms_as:.3f}\" -> {infant_motion['verdict']}", flush=True)

    # Check JPL SB-ident / SkyBoT for the mover cluster at its mid-epoch!
    import requests
    mover_skybot = "unchecked"
    try:
        r_sb = requests.get(
            "https://ssp.imcce.fr/webservices/skybot/api/conesearch.php",
            params={
                "-ep": f"{float(inf_df['jd'].mean()):.5f}",
                "-ra": f"{float(inf_df['ra'].mean()):.6f}",
                "-dec": f"{float(inf_df['dec'].mean()):.6f}",
                "-rd": "0.05",
                "-mime": "text",
                "-output": "basic",
                "-loc": "X05",  # Rubin Observatory MPC code X05!
            },
            headers={"User-Agent": "roman-agy-research/1.0"},
            timeout=25,
        )
        hits = [ln.strip() for ln in r_sb.text.splitlines() if "|" in ln and not ln.strip().startswith("#")]
        mover_skybot = "; ".join(hits[:3]) if hits else "no_known_sso_within_3arcmin_from_X05"
    except Exception as exc:
        mover_skybot = f"error:{str(exc)[:60]}"
    infant_motion["skybot_X05"] = mover_skybot
    print(f"[Infant cluster SkyBoT@X05]: {mover_skybot}", flush=True)

    # Summarize all 10 AMPEL loci (and check Skydex + TNS)
    summary_rows = []
    stationary_cands = []
    for eid, lc in lcs.items():
        topic = lc["topic"]
        ra = float(lc["ra_deg"])
        dec = float(lc["dec_deg"])
        phot = lc.get("photometry") or []
        mags = [float(p["mag"]) for p in phot if isinstance(p, dict) and p.get("mag") is not None]
        fluxes = [float(p["flux"]) for p in phot if isinstance(p, dict) and p.get("flux") is not None]
        jds = [float(p["time"]) for p in phot if isinstance(p, dict) and p.get("time") is not None]
        bands = sorted(set(str(p.get("band") or p.get("filter") or "") for p in phot if isinstance(p, dict)))
        # Compute per-band brightest/latest mag (using flux->AB if mag missing: AMPEL LSST flux is usually nJy!)
        ab_vals = []
        for p in phot:
            if not isinstance(p, dict):
                continue
            if p.get("mag") is not None:
                ab_vals.append(float(p["mag"]))
            elif p.get("flux") is not None and float(p["flux"]) > 0:
                ab_vals.append(31.4 - 2.5 * math.log10(float(p["flux"])))
        skydex_df = skydex_agy.cone_match_many([(eid, ra, dec)], radius_arcsec=15.0)
        skydex_hit = "; ".join(sorted(set(f"{r.finding_id}@{r.sep_arcsec}\"" for r in skydex_df.itertuples()))) if len(skydex_df) else "none"
        tns_hit = check_tns_mirror(ra, dec, 5.0)
        is_mover = (topic == "ampel.lsst.extragalactic-infants")
        row = {
            "id": eid,
            "topic": topic,
            "ra": ra,
            "dec": dec,
            "n_phot": len(phot),
            "bands": ",".join(bands),
            "mjd_min": round(min(jds) - 2400000.5, 4) if jds else np.nan,
            "mjd_max": round(max(jds) - 2400000.5, 4) if jds else np.nan,
            "span_days": round(max(jds) - min(jds), 2) if len(jds) >= 2 else 0.0,
            "brightest_ab": round(min(ab_vals), 2) if ab_vals else np.nan,
            "faintest_ab": round(max(ab_vals), 2) if ab_vals else np.nan,
            "is_mover": is_mover,
            "skydex_15as": skydex_hit,
            "tns_5as": tns_hit,
        }
        summary_rows.append(row)
        if not is_mover:
            stationary_cands.append({"id": eid, "ra": ra, "dec": dec})

    df_a = pd.DataFrame(summary_rows)

    # Exact Roman WFI detector coverage for the 6 stationary AMPEL loci + the 2 PR544/PR551 positive controls!
    controls = [
        {"id": "CTRL_PR544_J095945", "ra": 149.940998, "dec": 2.395029},
        {"id": "CTRL_PR551_J100103", "ra": 150.264663, "dec": 2.394148},
    ]
    cov_input = pd.DataFrame(stationary_cands + controls)
    cov_df = find_roman_coverage(cov_input, edge=12.0, radius_deg=1.3, verbose=True)
    cov_df.to_csv(WORK_DIR / "channel_a_roman_coverage.csv", index=False)

    # Attach exact coverage stats to df_a
    cov_counts = cov_df.groupby("id").agg(
        roman_n_exp=("exp", "count"),
        roman_progs=("prog", lambda s: ",".join(sorted(set(s.astype(str))))),
        roman_filts=("filt", lambda s: ",".join(sorted(set(s.astype(str))))),
        roman_epochs=("epoch", lambda s: ",".join(sorted(set(s.astype(str))))),
        roman_dets=("det", lambda s: ",".join(str(x) for x in sorted(set(s)))),
    ).reset_index() if len(cov_df) else pd.DataFrame(columns=["id", "roman_n_exp", "roman_progs", "roman_filts", "roman_epochs", "roman_dets"])

    df_a = df_a.merge(cov_counts, on="id", how="left")
    df_a["roman_n_exp"] = df_a["roman_n_exp"].fillna(0).astype(int)
    df_a.to_csv(WORK_DIR / "channel_a_ampel_summary.csv", index=False)
    (WORK_DIR / "channel_a_infant_motion.json").write_text(json.dumps(infant_motion, indent=2), encoding="utf-8")

    print("\n--- Channel A Summary ---")
    print(df_a[["id", "topic", "ra", "dec", "n_phot", "span_days", "brightest_ab", "roman_n_exp", "roman_progs", "roman_epochs", "tns_5as", "skydex_15as"]].to_string(index=False), flush=True)
    if len(cov_df):
        print("\n--- Positive Controls Coverage ---")
        print(cov_counts[cov_counts["id"].str.startswith("CTRL_")].to_string(index=False), flush=True)
    return {"n_ampel_total": len(df_a), "infant_motion": infant_motion, "n_stationary_on_detector": int((df_a[~df_a["is_mover"]]["roman_n_exp"] > 0).sum())}


def _parse_utc_to_mjd(s: str) -> float:
    s = str(s or "").strip()
    if not s or s.lower() == "nan":
        return np.nan
    try:
        v = float(s)
        if v > 2400000.0:
            return v - 2400000.5
        if 50000.0 < v < 70000.0:
            return v
    except ValueError:
        pass
    try:
        s_clean = s.replace("Z", "")
        return float(Time(s_clean, scale="utc").mjd)
    except Exception:
        return np.nan


def audit_channel_c() -> dict:
    print("\n=== CHANNEL C: Multi-Messenger Hopskotch Error-Circle Audit ===", flush=True)
    ev = pd.read_csv(HOP_CACHE / "hop_events.csv", low_memory=False)
    mm_mask = ~ev["topic"].astype(str).str.startswith(("scimma-crossmatch.", "ampel."))
    mm = ev[mm_mask].copy()
    print(f"Total non-Rubin/AMPEL Hopskotch events: {len(mm)} across {mm['topic'].nunique()} topics", flush=True)
    print(mm["topic"].value_counts().to_string(), flush=True)

    mm_loc = mm.dropna(subset=["ra_deg", "dec_deg"]).copy().reset_index(drop=True)
    mm_loc["err_arcsec"] = pd.to_numeric(mm_loc["err_arcsec"], errors="coerce").fillna(0.0)
    mm_loc["event_mjd"] = mm_loc["event_utc"].map(_parse_utc_to_mjd)

    # Load ALL 53 Roman commissioning programs from roman_visit_index.csv
    V = pd.read_csv(VISIT_INDEX_CSV, dtype={"prog": str})
    V = V[V["error"].fillna("") == ""].copy()
    V["ra_ref"] = pd.to_numeric(V["ra_ref"], errors="coerce")
    V["dec_ref"] = pd.to_numeric(V["dec_ref"], errors="coerce")
    V["mjd_mid"] = pd.to_numeric(V["mjd_mid"], errors="coerce")
    V = V.dropna(subset=["ra_ref", "dec_ref", "mjd_mid"])
    pts = V.drop_duplicates(subset=["prog", "visit"]).reset_index(drop=True)
    print(f"Loaded {len(pts)} unique Roman visits across {pts['prog'].nunique()} programs", flush=True)

    tree = cKDTree(_unit(pts["ra_ref"].values, pts["dec_ref"].values))
    u_ev = _unit(mm_loc["ra_deg"].values, mm_loc["dec_deg"].values)

    overlaps = []
    for idx, r in mm_loc.iterrows():
        err_deg = max(float(r["err_arcsec"]) / 3600.0, 60.0 / 3600.0)
        # Cap search radius at 15 deg so huge GBM/IceCube cascade error circles don't blow up, while recording true err_deg
        search_deg = min(err_deg, 15.0) + 0.48
        chord = 2.0 * math.sin(math.radians(search_deg) / 2.0)
        hits = tree.query_ball_point(u_ev[idx], chord)
        if not hits:
            continue
        sub = pts.iloc[hits].copy()
        seps = np.array([ang_sep_arcsec(r["ra_deg"], r["dec_deg"], vr, vd) / 3600.0 for vr, vd in zip(sub["ra_ref"], sub["dec_ref"])])
        sub["sep_deg"] = seps
        # Group by program for clean reporting
        for prog, g in sub.groupby("prog"):
            min_sep = float(g["sep_deg"].min())
            mjd_min = float(g["mjd_mid"].min())
            mjd_max = float(g["mjd_mid"].max())
            ev_mjd = float(r["event_mjd"]) if pd.notna(r["event_mjd"]) else np.nan
            dt_min = round(mjd_min - ev_mjd, 2) if np.isfinite(ev_mjd) else np.nan
            dt_max = round(mjd_max - ev_mjd, 2) if np.isfinite(ev_mjd) else np.nan
            contemp = bool(np.isfinite(ev_mjd) and (mjd_max >= ev_mjd - 30.0) and (mjd_min <= ev_mjd + 60.0))
            overlaps.append({
                "topic": r["topic"],
                "event_id": r["event_id"],
                "ra_deg": r["ra_deg"],
                "dec_deg": r["dec_deg"],
                "err_arcsec": r["err_arcsec"],
                "err_deg": round(float(r["err_arcsec"]) / 3600.0, 4),
                "well_localized_le2deg": bool(float(r["err_arcsec"]) <= 7200.0),
                "event_utc": r["event_utc"],
                "event_mjd": round(ev_mjd, 3) if np.isfinite(ev_mjd) else np.nan,
                "classification": r["classification"],
                "roman_prog": prog,
                "n_visits": len(g),
                "min_sep_deg": round(min_sep, 4),
                "roman_mjd_min": round(mjd_min, 2),
                "roman_mjd_max": round(mjd_max, 2),
                "dt_min_days": dt_min,
                "dt_max_days": dt_max,
                "contemporaneous": contemp,
                "roman_filts": ",".join(sorted(set(g["filt"].astype(str)))),
                "note": str(r.get("note", ""))[:120],
            })

    df_ov = pd.DataFrame(overlaps)
    if len(df_ov):
        df_ov = df_ov.sort_values(["well_localized_le2deg", "min_sep_deg"], ascending=[False, True]).reset_index(drop=True)
    df_ov.to_csv(WORK_DIR / "channel_c_multimessenger_overlaps.csv", index=False)

    # Also check exact detector coverage for any well-localized (<= 2 deg) overlap!
    well_loc = df_ov[df_ov["well_localized_le2deg"]] if len(df_ov) else pd.DataFrame()
    print(f"\nChannel C overlaps: total={len(df_ov)}, well-localized (err<=2 deg)={len(well_loc)}", flush=True)
    if len(df_ov):
        print(df_ov[["topic", "event_id", "ra_deg", "dec_deg", "err_deg", "roman_prog", "min_sep_deg", "dt_min_days", "dt_max_days", "contemporaneous"]].head(30).to_string(index=False), flush=True)

    # Exact detector check for point-like (err < 120") Channel C overlaps
    if len(well_loc):
        uniq_c = well_loc.drop_duplicates(subset=["event_id", "ra_deg", "dec_deg"]).copy()
        uniq_c["id"] = uniq_c["event_id"].astype(str)
        uniq_c["ra"] = uniq_c["ra_deg"].astype(float)
        uniq_c["dec"] = uniq_c["dec_deg"].astype(float)
        cov_c = find_roman_coverage(uniq_c[["id", "ra", "dec"]], edge=12.0, radius_deg=1.3, verbose=True)
        cov_c.to_csv(WORK_DIR / "channel_c_exact_detector_hits.csv", index=False)
        print(f"Channel C exact detector hits at nominal center: {len(cov_c)}", flush=True)

    return {
        "n_mm_total": len(mm),
        "n_mm_localized": len(mm_loc),
        "n_overlaps_total": len(df_ov),
        "n_overlaps_well_localized": len(well_loc),
    }


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    res_a = audit_channel_a()
    res_c = audit_channel_c()
    out = {"channel_a": res_a, "channel_c": res_c}
    (WORK_DIR / "audit_ac_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("\nSaved audit_ac_summary.json", flush=True)


if __name__ == "__main__":
    main()
