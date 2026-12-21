#!/usr/bin/env python3
"""
Reproducible analysis & control verification for EUCL J180107.92+662302.9
(Euclid DR1 object_id 2702829879663841334), an uncatalogued off-nuclear
supernova candidate caught across pre-explosion, rise, peak, and post-SN floor
in 9 clean ESA Euclid DR1 Deep Field North visits (2024-06-14 to 2025-03-22).

Usage:
  python3 analyze_sn.py --out results.json
"""
import argparse, csv, json, math, statistics
from collections import defaultdict
from datetime import datetime, timezone
import requests

EUC_TAP = "https://eas.esac.esa.int/tap-server/tap/sync"
RA0, DEC0 = 270.2829879, 66.3841334
COSD = math.cos(math.radians(DEC0))
OBJ_ID = 2702829879663841334
CLEAN9 = ["(39)", "(44)", "(49)", "(57)", "(64)", "(99)", "(114)", "(130)", "(151)"]


def tap_rows(q):
    r = requests.post(EUC_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=60)
    r.raise_for_status()
    return list(csv.DictReader(r.text.splitlines()))


def iso_to_mjd(s):
    dt = datetime.fromisoformat(s[:19]).replace(tzinfo=timezone.utc)
    return 40587.0 + dt.timestamp() / 86400.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    # 1. Exact patch timestamps
    q_pt = """
    SELECT patch_id_list, MIN(first_observation_date_time) AS t0, MAX(last_observation_date_time) AS t1
    FROM dr1.mosaic_product
    WHERE ra BETWEEN 269.5 AND 271.0 AND dec BETWEEN 65.8 AND 66.9 AND filter_name = 'VIS'
    GROUP BY patch_id_list
    """
    pt = {}
    for r in tap_rows(q_pt):
        pid = r["patch_id_list"].strip()
        if "," not in pid:
            m0, m1 = iso_to_mjd(r["t0"]), iso_to_mjd(r["t1"])
            pt[f"({pid})"] = {"utc": r["t0"][:19], "mjd": round(0.5 * (m0 + m1), 3)}

    # 2. Target & 1.42" NE companion visits (unfiltered to also inspect flagged p=171)
    q_v = f"""
    SELECT object_id, right_ascension AS ra, declination AS dec, patch_id_list,
      flux_vis_1fwhm_aper AS f1, fluxerr_vis_1fwhm_aper AS ef1,
      flux_vis_2fwhm_aper AS f2, fluxerr_vis_2fwhm_aper AS ef2,
      flux_vis_4fwhm_aper AS f4, flux_vis_sersic AS fser,
      flux_vis_psf AS fpsf, fluxerr_vis_psf AS efpsf,
      flux_y_2fwhm_aper AS fy, fluxerr_y_2fwhm_aper AS efy,
      flux_j_2fwhm_aper AS fj, fluxerr_j_2fwhm_aper AS efj,
      flux_h_2fwhm_aper AS fh, fluxerr_h_2fwhm_aper AS efh,
      ellipticity, flag_vis, flag_y, flag_j, flag_h, det_quality_flag
    FROM dr1.mer_catalogue_deep_visits
    WHERE right_ascension BETWEEN {RA0 - 0.0012} AND {RA0 + 0.0012}
      AND declination BETWEEN {DEC0 - 0.0005} AND {DEC0 + 0.0005}
    """
    vrows = tap_rows(q_v)
    main_ep, ne_ep = [], []
    for r in vrows:
        p = r["patch_id_list"].strip()
        if p not in pt:
            continue
        ra, dec = float(r["ra"]), float(r["dec"])
        sp = math.hypot((ra - RA0) * COSD, dec - DEC0) * 3600.0
        f2, ef2 = float(r["f2"]), float(r["ef2"])
        fpsf, efpsf = float(r["fpsf"]), float(r["efpsf"])
        fy, efy = float(r["fy"]), float(r["efy"])
        fj, efj = float(r["fj"]), float(r["efj"])
        fh, efh = float(r["fh"]), float(r["efh"])
        rec = {
            "patch": p,
            "utc": pt[p]["utc"],
            "mjd": pt[p]["mjd"],
            "dra_mas": round((ra - RA0) * COSD * 3600000.0, 1),
            "ddec_mas": round((dec - DEC0) * 3600000.0, 1),
            "vis_psf_mag": round(23.9 - 2.5 * math.log10(fpsf), 3),
            "vis_psf_err": round(1.0857 * efpsf / fpsf, 3),
            "vis_psf_ujy": round(fpsf, 3),
            "vis_2f_mag": round(23.9 - 2.5 * math.log10(f2), 3),
            "vis_2f_err": round(1.0857 * ef2 / f2, 3),
            "vis_2f_ujy": round(f2, 3),
            "vis_4f_mag": round(23.9 - 2.5 * math.log10(float(r["f4"])), 3),
            "vis_sersic_mag": round(23.9 - 2.5 * math.log10(float(r["fser"])), 3),
            "y_mag": round(23.9 - 2.5 * math.log10(fy), 3),
            "y_err": round(1.0857 * efy / fy, 3),
            "j_mag": round(23.9 - 2.5 * math.log10(fj), 3),
            "j_err": round(1.0857 * efj / fj, 3),
            "h_mag": round(23.9 - 2.5 * math.log10(fh), 3),
            "h_err": round(1.0857 * efh / fh, 3),
            "ellipticity": round(float(r["ellipticity"]), 3),
            "det_quality_flag": int(r["det_quality_flag"]),
            "flags": [int(r["flag_vis"]), int(r["flag_y"]), int(r["flag_j"]), int(r["flag_h"]), int(r["det_quality_flag"])],
        }
        if sp < 0.5:
            main_ep.append(rec)
        else:
            ne_ep.append(rec)

    main_ep.sort(key=lambda x: x["mjd"])
    ne_ep.sort(key=lambda x: x["mjd"])
    clean_main = [e for e in main_ep if e["det_quality_flag"] == 0]
    clean_ne = [e for e in ne_ep if e["det_quality_flag"] == 0 and e["patch"] in CLEAN9]

    # 3. Host deep_survey + HSC/PHZ metadata
    q_h = f"""
    SELECT m.object_id, m.right_ascension, m.declination, m.ellipticity,
      m.flux_g_ext_hsc_templfit AS fg, m.flux_z_ext_hsc_templfit AS fz,
      m.flux_vis_sersic AS fvs, m.flux_h_2fwhm_aper AS fh,
      p.phz_median, p.phz_mode_1, p.phz_90_int, p.phz_classification
    FROM dr1.mer_catalogue_deep_survey m
    LEFT JOIN dr1.phz_photo_z_deep_survey p ON m.object_id = p.object_id
    WHERE m.object_id = {OBJ_ID}
    """
    hr = tap_rows(q_h)[0]
    host = {
        "object_id": OBJ_ID,
        "ra_deg": round(float(hr["right_ascension"]), 8),
        "dec_deg": round(float(hr["declination"]), 8),
        "ellipticity_deep": round(float(hr["ellipticity"]), 3),
        "phz_median": round(float(hr["phz_median"]), 3),
        "phz_mode_1": round(float(hr["phz_mode_1"]), 3),
        "phz_90_int": hr["phz_90_int"],
        "hsc_g_mag": round(23.9 - 2.5 * math.log10(float(hr["fg"])), 3),
        "hsc_z_mag": round(23.9 - 2.5 * math.log10(float(hr["fz"])), 3),
    }

    # 4. Local spatial null control: all 9-clean-visit neighbors within 120" (excluding 1.42" NE neighbor)
    q_n = f"""
    SELECT right_ascension AS ra, declination AS dec, patch_id_list, flux_vis_2fwhm_aper AS fv2
    FROM dr1.mer_catalogue_deep_visits
    WHERE right_ascension BETWEEN {RA0 - 0.08} AND {RA0 + 0.08}
      AND declination BETWEEN {DEC0 - 0.035} AND {DEC0 + 0.035}
      AND flag_vis = 0 AND det_quality_flag = 0 AND flux_vis_2fwhm_aper > 1.0
    """
    by_obj = defaultdict(list)
    for r in tap_rows(q_n):
        try:
            ra, dec, fv = float(r["ra"]), float(r["dec"]), float(r["fv2"])
        except Exception:
            continue
        sp = math.hypot((ra - RA0) * COSD, dec - DEC0) * 3600.0
        if 2.0 < sp < 120.0 and r["patch_id_list"] in CLEAN9 and fv > 0:
            by_obj[(round(ra * 7200), round(dec * 7200))].append((r["patch_id_list"], fv))

    p2p_list, pk49_list = [], []
    for lst in by_obj.values():
        bp = {p: fv for p, fv in lst}
        if all(p in bp for p in CLEAN9):
            fvs = [bp[p] for p in CLEAN9]
            p2p_list.append(2.5 * math.log10(max(fvs) / min(fvs)))
            flr = statistics.median([bp[p] for p in ["(99)", "(114)", "(130)", "(151)"]])
            pk49_list.append(abs(2.5 * math.log10(bp["(49)"] / flr)))

    # Summary statistics on 9 clean visits
    floor_eps = [e for e in clean_main if e["patch"] in ("(99)", "(114)", "(130)", "(151)")]
    pk = min(clean_main, key=lambda e: e["vis_2f_mag"])
    flr_psf = statistics.median([e["vis_psf_mag"] for e in floor_eps])
    flr_2f = statistics.median([e["vis_2f_mag"] for e in floor_eps])
    flr_y = statistics.median([e["y_mag"] for e in floor_eps])
    flr_j = statistics.median([e["j_mag"] for e in floor_eps])
    flr_h = statistics.median([e["h_mag"] for e in floor_eps])
    flr_dra = statistics.mean([e["dra_mas"] for e in floor_eps])
    flr_ddec = statistics.mean([e["ddec_mas"] for e in floor_eps])
    wobble_mas = round(math.hypot(pk["dra_mas"] - flr_dra, pk["ddec_mas"] - flr_ddec), 1)
    ne_psf_ujy = [e["vis_psf_ujy"] for e in clean_ne]

    out = {
        "designation": "EUCL J180107.92+662302.9",
        "host": host,
        "summary": {
            "n_clean_epochs": len(clean_main),
            "n_dropped_flagged": len(main_ep) - len(clean_main),
            "span_clean_days": round(clean_main[-1]["mjd"] - clean_main[0]["mjd"], 2),
            "peak_utc": pk["utc"],
            "peak_mjd": pk["mjd"],
            "delta_vis_psf_mag": round(flr_psf - pk["vis_psf_mag"], 3),
            "delta_vis_2f_mag": round(flr_2f - pk["vis_2f_mag"], 3),
            "delta_vis_sersic_mag": round(statistics.median([e["vis_sersic_mag"] for e in floor_eps]) - pk["vis_sersic_mag"], 3),
            "delta_y_mag": round(flr_y - pk["y_mag"], 3),
            "delta_j_mag": round(flr_j - pk["j_mag"], 3),
            "delta_h_mag": round(flr_h - pk["h_mag"], 3),
            "floor_vis_2f_mag": round(flr_2f, 3),
            "floor_vis_psf_mag": round(flr_psf, 3),
            "peak_centroid_shift_mas": wobble_mas,
            "peak_dra_shift_mas": round(pk["dra_mas"] - flr_dra, 1),
            "peak_ddec_shift_mas": round(pk["ddec_mas"] - flr_ddec, 1),
            "ellipticity_pre_peak_post": [clean_main[0]["ellipticity"], pk["ellipticity"], round(statistics.median([e["ellipticity"] for e in floor_eps]), 3)],
            "ne_companion_psf_ujy_range": [min(ne_psf_ujy), max(ne_psf_ujy)],
        },
        "local_null_control_120as": {
            "n_9visit_neighbors": len(p2p_list),
            "median_p2p_dvis_mag": round(statistics.median(p2p_list), 3),
            "max_p2p_dvis_mag": round(max(p2p_list), 3),
            "median_abs_jul18_dev_mag": round(statistics.median(pk49_list), 3),
            "max_abs_jul18_dev_mag": round(max(pk49_list), 3),
        },
        "clean_epochs": clean_main,
        "flagged_epochs": [e for e in main_ep if e["det_quality_flag"] != 0],
    }
    txt = json.dumps(out, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
