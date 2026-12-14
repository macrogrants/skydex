#!/usr/bin/env python3
"""
Reproducible analysis & control verification for EUCL J040600.31-482034.9
(Euclid DR1 object_id -615012979483430387), a 10-epoch 4-band monotonically
fading extragalactic nuclear transient candidate in Euclid Deep Field South.

Usage:
  python3 analyze_transient.py --out results.json
"""
import argparse, csv, json, math, statistics
import requests

EUC_TAP = "https://eas.esac.esa.int/tap-server/tap/sync"
RA0, DEC0 = 61.50129795, -48.34303879
COSD = math.cos(math.radians(DEC0))
OBJ_ID = -615012979483430387


def tap_rows(q):
    r = requests.post(EUC_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=60)
    r.raise_for_status()
    return list(csv.DictReader(r.text.splitlines()))


def iso_to_mjd(iso_str):
    # Parse YYYY-MM-DDTHH:MM:SS -> MJD
    from datetime import datetime, timezone
    dt = datetime.fromisoformat(iso_str[:19]).replace(tzinfo=timezone.utc)
    # Unix epoch 1970-01-01T00:00:00Z = MJD 40587.0
    return 40587.0 + dt.timestamp() / 86400.0


def spearman(xs, ys):
    n = len(xs)
    rx = [sorted(xs).index(x) for x in xs]
    ry = [sorted(ys).index(y) for y in ys]
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den > 0 else 0.0


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return num / den if den > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    # 1. Exact per-patch observation timestamps
    q_t = """
    SELECT patch_id_list, MIN(first_observation_date_time) AS t_start, MAX(last_observation_date_time) AS t_end
    FROM dr1.mosaic_product
    WHERE ra BETWEEN 61.2 AND 61.8 AND dec BETWEEN -48.6 AND -48.1 AND filter_name = 'VIS'
    GROUP BY patch_id_list
    """
    pt = {}
    for r in tap_rows(q_t):
        pid = r["patch_id_list"].strip()
        if "," not in pid:
            mjd0 = iso_to_mjd(r["t_start"])
            mjd1 = iso_to_mjd(r["t_end"])
            pt[f"({pid})"] = {"t_start": r["t_start"][:19], "t_end": r["t_end"][:19], "mjd_mid": round(0.5 * (mjd0 + mjd1), 3)}

    # 2. All deep_visits measurements for the target (no flag cuts)
    q_vis = f"""
    SELECT object_id, right_ascension AS ra, declination AS dec, calblock_id_list, patch_id_list,
      flux_vis_2fwhm_aper AS fv2, fluxerr_vis_2fwhm_aper AS efv2,
      flux_vis_4fwhm_aper AS fv4, flux_vis_sersic AS fvs,
      flux_y_2fwhm_aper AS fy2, fluxerr_y_2fwhm_aper AS efy2,
      flux_j_2fwhm_aper AS fj2, fluxerr_j_2fwhm_aper AS efj2,
      flux_h_2fwhm_aper AS fh2, fluxerr_h_2fwhm_aper AS efh2,
      flux_h_4fwhm_aper AS fh4,
      ellipticity, flag_vis, flag_y, flag_j, flag_h, det_quality_flag, deblended_flag
    FROM dr1.mer_catalogue_deep_visits
    WHERE right_ascension BETWEEN {RA0 - 0.0008} AND {RA0 + 0.0008}
      AND declination BETWEEN {DEC0 - 0.0006} AND {DEC0 + 0.0006}
    """
    vrows = tap_rows(q_vis)
    vrows = [r for r in vrows if r["patch_id_list"] in pt]
    vrows.sort(key=lambda r: pt[r["patch_id_list"]]["mjd_mid"])

    epochs = []
    for r in vrows:
        p = r["patch_id_list"]
        fv2, efv2 = float(r["fv2"]), float(r["efv2"])
        fy2, efy2 = float(r["fy2"]), float(r["efy2"])
        fj2, efj2 = float(r["fj2"]), float(r["efj2"])
        fh2, efh2 = float(r["fh2"]), float(r["efh2"])
        fv4, fh4, fvs = float(r["fv4"]), float(r["fh4"]), float(r["fvs"])
        epochs.append({
            "patch": p,
            "utc_start": pt[p]["t_start"],
            "mjd": pt[p]["mjd_mid"],
            "dra_mas": round((float(r["ra"]) - RA0) * COSD * 3600000.0, 1),
            "ddec_mas": round((float(r["dec"]) - DEC0) * 3600000.0, 1),
            "vis_mag": round(23.9 - 2.5 * math.log10(fv2), 3),
            "vis_err": round(1.0857 * efv2 / fv2, 3),
            "vis_4f_mag": round(23.9 - 2.5 * math.log10(fv4), 3),
            "vis_sersic_mag": round(23.9 - 2.5 * math.log10(fvs), 3),
            "y_mag": round(23.9 - 2.5 * math.log10(fy2), 3),
            "y_err": round(1.0857 * efy2 / fy2, 3),
            "j_mag": round(23.9 - 2.5 * math.log10(fj2), 3),
            "j_err": round(1.0857 * efj2 / fj2, 3),
            "h_mag": round(23.9 - 2.5 * math.log10(fh2), 3),
            "h_err": round(1.0857 * efh2 / fh2, 3),
            "h_4f_mag": round(23.9 - 2.5 * math.log10(fh4), 3),
            "ellipticity": round(float(r["ellipticity"]), 3),
            "flags": [int(r["flag_vis"]), int(r["flag_y"]), int(r["flag_j"]), int(r["flag_h"]), int(r["det_quality_flag"])],
        })

    # 3. Host deep_survey + pre-2024 DECam/DES photometry + PHZ
    q_host = f"""
    SELECT m.object_id, m.right_ascension, m.declination, m.ellipticity, m.det_quality_flag,
      m.flux_g_ext_decam_templfit AS fg, m.fluxerr_g_ext_decam_templfit AS efg,
      m.flux_r_ext_decam_templfit AS fr, m.fluxerr_r_ext_decam_templfit AS efr,
      m.flux_i_ext_decam_templfit AS fi, m.fluxerr_i_ext_decam_templfit AS efi,
      m.flux_z_ext_decam_templfit AS fz, m.fluxerr_z_ext_decam_templfit AS efz,
      p.phz_median, p.phz_mode_1, p.phz_70_int, p.phz_90_int, p.phz_classification
    FROM dr1.mer_catalogue_deep_survey m
    LEFT JOIN dr1.phz_photo_z_deep_survey p ON m.object_id = p.object_id
    WHERE m.object_id = {OBJ_ID}
    """
    hrow = tap_rows(q_host)[0]
    host = {
        "object_id": OBJ_ID,
        "ra_deg": round(float(hrow["right_ascension"]), 8),
        "dec_deg": round(float(hrow["declination"]), 8),
        "ellipticity_deep": round(float(hrow["ellipticity"]), 3),
        "phz_median": round(float(hrow["phz_median"]), 3),
        "phz_mode_1": round(float(hrow["phz_mode_1"]), 3),
        "phz_90_int": hrow["phz_90_int"],
        "decam_g_mag": round(23.9 - 2.5 * math.log10(float(hrow["fg"])), 3),
        "decam_r_mag": round(23.9 - 2.5 * math.log10(float(hrow["fr"])), 3),
        "decam_i_mag": round(23.9 - 2.5 * math.log10(float(hrow["fi"])), 3),
        "decam_z_mag": round(23.9 - 2.5 * math.log10(float(hrow["fz"])), 3),
    }

    # 4. Local spatial null control: all 10-visit unflagged sources within 90" of target
    q_nbr = f"""
    SELECT right_ascension AS ra, declination AS dec, patch_id_list,
      flux_vis_2fwhm_aper AS fv2, flux_h_2fwhm_aper AS fh2
    FROM dr1.mer_catalogue_deep_visits
    WHERE right_ascension BETWEEN {RA0 - 0.04} AND {RA0 + 0.04}
      AND declination BETWEEN {DEC0 - 0.028} AND {DEC0 + 0.028}
      AND flag_vis = 0 AND flag_h = 0 AND det_quality_flag = 0
      AND flux_vis_2fwhm_aper > 1.5 AND flux_h_2fwhm_aper > 1.0
    """
    from collections import defaultdict
    by_obj = defaultdict(list)
    for r in tap_rows(q_nbr):
        try:
            ra, dec, fv2 = float(r["ra"]), float(r["dec"]), float(r["fv2"])
        except Exception:
            continue
        sp = math.hypot((ra - RA0) * COSD, dec - DEC0) * 3600.0
        if 1.0 < sp < 90.0 and r["patch_id_list"] in pt and fv2 > 0:
            by_obj[(round(ra * 7200), round(dec * 7200))].append((sp, r["patch_id_list"], fv2))
    order = [e["patch"] for e in epochs]
    nbr_p2p, nbr_net = [], []
    for lst in by_obj.values():
        bp = {p: fv for _, p, fv in lst}
        if len(bp) == len(order):
            fvs = [bp[p] for p in order]
            nbr_p2p.append(2.5 * math.log10(max(fvs) / min(fvs)))
            nbr_net.append(abs(2.5 * math.log10(fvs[0] / fvs[-1])))

    mjds = [e["mjd"] for e in epochs]
    vmags = [e["vis_mag"] for e in epochs]
    hmags = [e["h_mag"] for e in epochs]
    ymags = [e["y_mag"] for e in epochs]
    jmags = [e["j_mag"] for e in epochs]
    ells = [e["ellipticity"] for e in epochs]

    out = {
        "designation": "EUCL J040600.31-482034.9",
        "host": host,
        "summary": {
            "n_epochs": len(epochs),
            "span_days": round(mjds[-1] - mjds[0], 2),
            "delta_vis_mag": round(vmags[-1] - vmags[0], 3),
            "delta_vis_4f_mag": round(epochs[-1]["vis_4f_mag"] - epochs[0]["vis_4f_mag"], 3),
            "delta_y_mag": round(ymags[-1] - ymags[0], 3),
            "delta_j_mag": round(jmags[-1] - jmags[0], 3),
            "delta_h_mag": round(hmags[-1] - hmags[0], 3),
            "delta_h_4f_mag": round(epochs[-1]["h_4f_mag"] - epochs[0]["h_4f_mag"], 3),
            "spearman_vis_time": round(spearman(mjds, vmags), 4),
            "spearman_h_time": round(spearman(mjds, hmags), 4),
            "spearman_ell_time": round(spearman(mjds, ells), 4),
            "pearson_vis_h": round(pearson(vmags, hmags), 4),
            "max_dra_mas": max(abs(e["dra_mas"]) for e in epochs),
            "max_ddec_mas": max(abs(e["ddec_mas"]) for e in epochs),
            "color_vis_minus_h_start": round(vmags[0] - hmags[0], 3),
            "color_vis_minus_h_end": round(vmags[-1] - hmags[-1], 3),
        },
        "local_null_control_90as": {
            "n_10visit_neighbors": len(nbr_p2p),
            "median_p2p_dvis_mag": round(statistics.median(nbr_p2p), 3),
            "max_p2p_dvis_mag": round(max(nbr_p2p), 3),
            "max_abs_net_fade_mag": round(max(nbr_net), 3),
        },
        "epochs": epochs,
    }
    txt = json.dumps(out, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
