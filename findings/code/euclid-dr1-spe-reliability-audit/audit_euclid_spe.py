#!/usr/bin/env python3
"""
Reproducible audit of ESA Euclid DR1 slitless spectroscopy (SPE) redshift
calibration, visit-to-visit repeatability, and low-z NIR-line aliasing
against SDSS DR18 ground-based slit spectra.

Usage:
  # Fetch public data from ESA Euclid DR1 TAP + SDSS DR18 SkyServer and run:
  python3 audit_euclid_spe.py --fetch --data-dir ./euclid_audit_cache

  # Or re-run on already downloaded CSVs:
  python3 audit_euclid_spe.py --data-dir ./euclid_audit_cache --out results.json
"""
import argparse, csv, json, math, os, random
from collections import defaultdict

EUC_URL = "https://eas.esac.esa.int/tap-server/tap/sync"
SDSS_URL = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"


def ffloat(x, default=None):
    try:
        return float(x) if x not in ("", "null", "NaN", "nan", None) else default
    except Exception:
        return default


def fint(x, default=None):
    try:
        return int(float(x)) if x not in ("", "null", None) else default
    except Exception:
        return default


def fetch_data(data_dir):
    import requests
    os.makedirs(data_dir, exist_ok=True)

    def tap_csv(query, out_path):
        r = requests.post(EUC_URL, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}, timeout=120)
        r.raise_for_status()
        with open(out_path, "w", encoding="utf-8", newline="") as f:
            f.write(r.text)

    # 1. EDF-N Deep Stack (RA 269.2-269.7, Dec 65.7-66.2)
    q_deep = """
    SELECT m.object_id, m.right_ascension AS ra, m.declination AS dec,
      m.flux_h_templfit AS fh, m.extended_prob, m.deblended_flag,
      c.spe_class, c.spe_gal_prob, d.spe_z, d.spe_z_err, d.spe_z_prob, d.spe_z_rel,
      q.spe_gal_error_flag, q.spe_n_dith_med, p.phz_median, p.phz_classification
    FROM dr1.mer_catalogue_deep_survey m
    JOIN dr1.spectro_z_spe_classification_deep c ON m.object_id = c.object_id
    JOIN dr1.spectro_z_spe_galaxy_candidates_deep d ON m.object_id = d.object_id AND d.spe_rank = 0
    JOIN dr1.spectro_z_spe_quality_deep q ON m.object_id = q.object_id
    LEFT JOIN dr1.phz_photo_z_deep_survey p ON m.object_id = p.object_id
    WHERE m.right_ascension BETWEEN 269.2 AND 269.7 AND m.declination BETWEEN 65.7 AND 66.2
    """
    tap_csv(q_deep, os.path.join(data_dir, "edfn_deep.csv"))

    # 2. EDF-N Single Visits (same box)
    q_visits = """
    SELECT m.object_id, m.right_ascension AS ra, m.declination AS dec,
      m.flux_h_templfit AS fh, c.spe_class,
      v.spe_z, v.spe_z_prob, v.spe_z_rel, q.spe_gal_error_flag, q.spe_n_dith_med
    FROM dr1.mer_catalogue_deep_visits m
    JOIN dr1.spectro_z_spe_classification_deep_visits c ON m.object_id = c.object_id
    JOIN dr1.spectro_z_spe_galaxy_candidates_deep_visits v ON m.object_id = v.object_id AND v.spe_rank = 0
    JOIN dr1.spectro_z_spe_quality_deep_visits q ON m.object_id = q.object_id
    WHERE m.right_ascension BETWEEN 269.2 AND 269.7 AND m.declination BETWEEN 65.7 AND 66.2
    """
    tap_csv(q_visits, os.path.join(data_dir, "edfn_visits.csv"))

    # 3. SDSS DR18 SpecObj (RA 254-264, Dec 55-62, zWarning=0, sciencePrimary=1)
    q_sdss = """
    SELECT ra, dec, z, zErr, class, subClass, snMedian
    FROM SpecObj
    WHERE ra BETWEEN 254.0 AND 264.0 AND dec BETWEEN 55.0 AND 62.0
      AND zWarning = 0 AND sciencePrimary = 1
    """
    rs = requests.get(SDSS_URL, params={"cmd": q_sdss, "format": "csv"}, timeout=60)
    rs.raise_for_status()
    lines = [l for l in rs.text.splitlines() if not l.startswith("#")]
    with open(os.path.join(data_dir, "sdss_n3.csv"), "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines) + "\n")

    # 4. Euclid DR1 Wide Survey (4 Dec strips, fh > 15 uJy)
    out_w = os.path.join(data_dir, "euclid_wide_n3_full.csv")
    wrote = False
    for d1, d2 in [(55.0, 57.0), (57.0, 59.0), (59.0, 60.5), (60.5, 62.0)]:
        qw = f"""
        SELECT m.object_id, m.right_ascension AS ra, m.declination AS dec,
          m.flux_h_templfit AS fh, m.extended_prob,
          c.spe_class, g.spe_z, g.spe_z_prob, g.spe_z_rel, q.spe_gal_error_flag,
          p.phz_median, p.phz_classification
        FROM dr1.mer_catalogue_wide_survey m
        JOIN dr1.spectro_z_spe_classification_wide_survey c ON m.object_id = c.object_id
        JOIN dr1.spectro_z_spe_galaxy_candidates_wide_survey g ON m.object_id = g.object_id AND g.spe_rank = 0
        JOIN dr1.spectro_z_spe_quality_wide_survey q ON m.object_id = q.object_id
        LEFT JOIN dr1.phz_photo_z_wide p ON m.object_id = p.object_id
        WHERE m.right_ascension BETWEEN 254.0 AND 264.0
          AND m.declination BETWEEN {d1} AND {d2} AND m.flux_h_templfit > 15.0
        """
        rw = requests.post(EUC_URL, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": qw}, timeout=120)
        rw.raise_for_status()
        wlines = rw.text.strip().splitlines()
        with open(out_w, "a" if wrote else "w", encoding="utf-8", newline="") as f:
            if not wrote and wlines:
                f.write(wlines[0] + "\n")
                wrote = True
            for wl in wlines[1:]:
                f.write(wl + "\n")


def run_audit(data_dir):
    res = {}

    # --- PART 1: EDF-N Deep vs Single-Visit Repeatability ---
    deep, dgrid = [], defaultdict(list)
    cos_edfn = math.cos(math.radians(65.95))
    cell_e = 0.005

    def sep_e(ra1, dec1, ra2, dec2):
        return math.hypot((ra1 - ra2) * cos_edfn, dec1 - dec2) * 3600.0

    with open(os.path.join(data_dir, "edfn_deep.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ra, dec, z = ffloat(r["ra"]), ffloat(r["dec"]), ffloat(r["spe_z"])
            if ra is None or dec is None or z is None:
                continue
            idx = len(deep)
            deep.append({
                "ra": ra, "dec": dec, "z": z, "fh": ffloat(r["fh"], 0.0),
                "cls": r["spe_class"].strip(), "err": fint(r["spe_gal_error_flag"], 0),
                "z_prob": ffloat(r["spe_z_prob"], 0.0), "z_rel": ffloat(r["spe_z_rel"], 0.0),
                "phz": ffloat(r["phz_median"]),
            })
            dgrid[(int(ra / cell_e), int(dec / cell_e))].append(idx)

    gold_ids = {
        i for i, d in enumerate(deep)
        if d["cls"] == "galaxy" and d["err"] == 0 and d["z_prob"] >= 0.99 and d["z_rel"] >= 0.5
        and d["phz"] is not None and abs(d["z"] - d["phz"]) / (1.0 + d["z"]) < 0.15
    }

    visits_matched, v_by_d = [], defaultdict(list)
    with open(os.path.join(data_dir, "edfn_visits.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ra, dec, vz = ffloat(r["ra"]), ffloat(r["dec"]), ffloat(r["spe_z"])
            if ra is None or dec is None or vz is None:
                continue
            cx, cy = int(ra / cell_e), int(dec / cell_e)
            bi, bs = None, 0.35
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for di in dgrid.get((cx + dx, cy + dy), ()):
                        s = sep_e(ra, dec, deep[di]["ra"], deep[di]["dec"])
                        if s < bs:
                            bs, bi = s, di
            if bi is not None:
                rec = {
                    "di": bi, "vz": vz, "vprob": ffloat(r["spe_z_prob"], 0.0),
                    "vrel": ffloat(r["spe_z_rel"], 0.0), "vcls": r["spe_class"].strip(),
                    "verr": fint(r["spe_gal_error_flag"], 0),
                }
                visits_matched.append(rec)
                v_by_d[bi].append(rec)

    v2v_curve = []
    for rcut in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]:
        n, ok, cat = 0, 0, 0
        for di, vl in v_by_d.items():
            good = [v for v in vl if v["vcls"] == "galaxy" and v["verr"] == 0 and v["vprob"] >= 0.99 and v["vrel"] >= rcut]
            if len(good) >= 2:
                dz = abs(good[0]["vz"] - good[1]["vz"]) / (1.0 + 0.5 * (good[0]["vz"] + good[1]["vz"]))
                n += 1
                if dz < 0.01:
                    ok += 1
                if dz > 0.05:
                    cat += 1
        if n:
            v2v_curve.append({"min_z_rel": rcut, "n_gal": n, "agree_pct": round(100.0 * ok / n, 2), "cat_pct": round(100.0 * cat / n, 2)})

    # Mitigation on EDF-N visit-to-visit
    v2v_phz = []
    for rcut in [0.0, 0.3, 0.5]:
        n, ok, cat = 0, 0, 0
        for di, vl in v_by_d.items():
            d = deep[di]
            if d["phz"] is None:
                continue
            good = [
                v for v in vl
                if v["vcls"] == "galaxy" and v["verr"] == 0 and v["vprob"] >= 0.99
                and v["vrel"] >= rcut and abs(v["vz"] - d["phz"]) / (1.0 + d["phz"]) < 0.15
            ]
            if len(good) >= 2:
                dz = abs(good[0]["vz"] - good[1]["vz"]) / (1.0 + 0.5 * (good[0]["vz"] + good[1]["vz"]))
                n += 1
                if dz < 0.01:
                    ok += 1
                if dz > 0.05:
                    cat += 1
        v2v_phz.append({"min_z_rel": rcut, "n_gal": n, "agree_pct": round(100.0 * ok / n, 2), "cat_pct": round(100.0 * cat / n, 2)})

    gold_vis = [v for v in visits_matched if v["di"] in gold_ids and v["vcls"] == "galaxy" and v["verr"] == 0]
    gold_by_prob = []
    for lo, hi in [(0.0, 0.5), (0.5, 0.9), (0.9, 0.99), (0.99, 0.999), (0.999, 1.0001)]:
        sub = [v for v in gold_vis if lo <= v["vprob"] < hi]
        ok = sum(1 for v in sub if abs(v["vz"] - deep[v["di"]]["z"]) / (1.0 + deep[v["di"]]["z"]) < 0.01)
        cat = sum(1 for v in sub if abs(v["vz"] - deep[v["di"]]["z"]) / (1.0 + deep[v["di"]]["z"]) > 0.05)
        gold_by_prob.append({"prob_bin": f"[{lo},{min(hi,1.0)})", "n": len(sub), "exact_pct": round(100.0 * ok / len(sub), 2), "cat_pct": round(100.0 * cat / len(sub), 2)})

    res["edfn"] = {
        "n_deep": len(deep),
        "n_visits_matched": len(visits_matched),
        "n_gold_truth": len(gold_ids),
        "v2v_by_z_rel": v2v_curve,
        "v2v_with_phz": v2v_phz,
        "visit_vs_gold_by_prob": gold_by_prob,
    }

    # --- PART 2: SDSS DR18 Ground Truth vs Euclid DR1 Wide ---
    sdss = []
    with open(os.path.join(data_dir, "sdss_n3.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ra, dec, z = ffloat(r["ra"]), ffloat(r["dec"]), ffloat(r["z"])
            if ra is None or dec is None or z is None:
                continue
            sdss.append({"ra": ra, "dec": dec, "z": z, "cls": r["class"].strip(), "sub": r["subClass"].strip()})

    cos_s = math.cos(math.radians(58.5))
    cell_s = 0.01

    def sep_s(ra1, dec1, ra2, dec2):
        return math.hypot((ra1 - ra2) * cos_s, dec1 - dec2) * 3600.0

    euc, egrid = [], defaultdict(list)
    with open(os.path.join(data_dir, "euclid_wide_n3_full.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ra, dec, z = ffloat(r["ra"]), ffloat(r["dec"]), ffloat(r["spe_z"])
            if ra is None or dec is None or z is None:
                continue
            idx = len(euc)
            euc.append({
                "id": r["object_id"], "ra": ra, "dec": dec, "fh": ffloat(r["fh"], 0.0),
                "ecls": r["spe_class"].strip(), "ez": z,
                "ez_prob": ffloat(r["spe_z_prob"], 0.0), "ez_rel": ffloat(r["spe_z_rel"], 0.0),
                "err": fint(r["spe_gal_error_flag"], 0), "phz": ffloat(r["phz_median"]),
            })
            egrid[(int(ra / cell_s), int(dec / cell_s))].append(idx)

    def xmatch(shift_arcsec=0.0):
        out = []
        for s in sdss:
            sdec = s["dec"] + shift_arcsec / 3600.0
            cx, cy = int(s["ra"] / cell_s), int(sdec / cell_s)
            bi, bs = None, 1.0
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for ei in egrid.get((cx + dx, cy + dy), ()):
                        sp = sep_s(s["ra"], sdec, euc[ei]["ra"], euc[ei]["dec"])
                        if sp < bs:
                            bs, bi = sp, ei
            if bi is not None:
                out.append((s, euc[bi], bs))
        return out

    real_m = xmatch(0.0)
    null_m = xmatch(60.0)
    by_class = {}
    for scls in ["GALAXY", "QSO", "STAR"]:
        sub = [m for m in real_m if m[0]["cls"] == scls]
        eg = [m for m in sub if m[1]["ecls"] == "galaxy" and m[1]["err"] == 0]
        p99 = [m for m in eg if m[1]["ez_prob"] >= 0.99]
        r50 = [m for m in p99 if m[1]["ez_rel"] >= 0.5]
        ok99 = sum(1 for s, e, _ in p99 if abs(e["ez"] - s["z"]) / (1.0 + max(0.0, s["z"])) < 0.01)
        cat99 = sum(1 for s, e, _ in p99 if abs(e["ez"] - s["z"]) / (1.0 + max(0.0, s["z"])) > 0.05)
        ha99 = sum(1 for s, e, _ in p99 if abs(e["ez"] - s["z"]) / (1.0 + max(0.0, s["z"])) > 0.05 and 0.90 <= e["ez"] <= 1.82)
        cat50 = sum(1 for s, e, _ in r50 if abs(e["ez"] - s["z"]) / (1.0 + max(0.0, s["z"])) > 0.05)
        by_class[scls] = {
            "n_match": len(sub), "n_spe_galaxy": len(eg),
            "n_p99": len(p99), "exact_p99": ok99, "cat_p99": cat99, "placed_ha_p99": ha99,
            "n_r50": len(r50), "cat_r50": cat50,
        }

    # Aliasing on high-rel low-z SDSS galaxies
    hi_gals = [
        (s["z"], e["ez"]) for s, e, _ in real_m
        if s["cls"] == "GALAXY" and e["ecls"] == "galaxy" and e["err"] == 0
        and e["ez_prob"] >= 0.99 and e["ez_rel"] >= 0.5
        and abs(e["ez"] - s["z"]) / (1.0 + s["z"]) > 0.05
    ]
    rng = random.Random(42)
    alias_summary = {}
    for name, R0 in [("PaB_Ha", 12818.0 / 6563.0), ("HeI_Ha", 10830.0 / 6563.0)]:
        real_c = sum(1 for sz, ez in hi_gals if abs((1.0 + ez) / (1.0 + sz) - R0) < 0.025)
        ezs = [ez for _, ez in hi_gals]
        ntot = 0
        for _ in range(500):
            rng.shuffle(ezs)
            ntot += sum(1 for k, (sz, _) in enumerate(hi_gals) if abs((1.0 + ezs[k]) / (1.0 + sz) - R0) < 0.025)
        alias_summary[name] = {"real": real_c, "n": len(hi_gals), "shuffled_null_mean": round(ntot / 500.0, 2)}

    res["sdss_wide"] = {
        "n_sdss": len(sdss), "n_euclid_wide": len(euc),
        "n_match_real": len(real_m), "n_match_null_60as": len(null_m),
        "false_match_pct": round(100.0 * len(null_m) / max(1, len(real_m)), 2),
        "by_class": by_class,
        "high_rel_lowz_aliases": alias_summary,
    }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="Download public CSVs from ESA Euclid DR1 TAP and SDSS DR18")
    ap.add_argument("--data-dir", default="./euclid_audit_cache", help="Directory containing/receiving CSVs")
    ap.add_argument("--out", default=None, help="Optional JSON output path")
    args = ap.parse_args()
    if args.fetch:
        fetch_data(args.data_dir)
    res = run_audit(args.data_dir)
    txt = json.dumps(res, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
