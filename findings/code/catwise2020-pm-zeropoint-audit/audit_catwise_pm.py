#!/usr/bin/env python3
"""
Reproducible audit of CatWISE2020 formal proper-motion uncertainties and
hemispheric zero-point drift against the Gaia-AllWISE ICRF quasar frame
(exact zero true proper motion) at the North and South Galactic Poles.

Usage:
  python3 audit_catwise_pm.py --fetch --data-dir ./catwise_audit_cache --out results.json
  python3 audit_catwise_pm.py --data-dir ./catwise_audit_cache --out results.json
"""
import argparse, csv, json, math, os, statistics
from collections import defaultdict

IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"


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


def parse_allwise_name(name):
    s = name.strip()
    if not s.startswith("J") or len(s) < 18:
        return None, None
    hh, mm, ss = int(s[1:3]), int(s[3:5]), float(s[5:10])
    sign = 1.0 if s[10] == "+" else -1.0
    dd, dm, ds = int(s[11:13]), int(s[13:15]), float(s[15:])
    return 15.0 * (hh + mm / 60.0 + ss / 3600.0), sign * (dd + dm / 60.0 + ds / 3600.0)


def fetch_data(data_dir):
    import requests
    os.makedirs(data_dir, exist_ok=True)

    def tap_save(q, path):
        r = requests.post(IRSA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
        r.raise_for_status()
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(r.text)

    tap_save("SELECT allwise_name, source_id FROM gaia_dr2_allwise_agn_gdr2_xid WHERE allwise_name LIKE 'J12%+2%'",
             os.path.join(data_dir, "irsa_gaia_agn_12h_p20.csv"))
    tap_save("SELECT allwise_name, source_id FROM gaia_dr2_allwise_agn_gdr2_xid WHERE allwise_name LIKE 'J01%-2%'",
             os.path.join(data_dir, "irsa_gaia_agn_01h_m20.csv"))

    out_ngp = os.path.join(data_dir, "catwise_ngp.csv")
    wrote = False
    for ra1 in range(180, 185):
        q = f"""
        SELECT source_id, ra, dec, pmra, pmdec, sigpmra, sigpmdec,
               w1mpro_pm, w2mpro_pm, rchi2_pm, nb, na, ab_flags, cc_flags
        FROM catwise_2020
        WHERE ra BETWEEN {ra1}.0 AND {ra1+1}.0 AND dec BETWEEN 22.0 AND 27.0 AND w1mpro_pm < 17.0
        """
        r = requests.post(IRSA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
        r.raise_for_status()
        lines = r.text.strip().splitlines()
        with open(out_ngp, "a" if wrote else "w", encoding="utf-8", newline="") as f:
            if not wrote and lines:
                f.write(lines[0] + "\n")
                wrote = True
            for l in lines[1:]:
                f.write(l + "\n")

    tap_save("""SELECT source_id, ra, dec, pmra, pmdec, sigpmra, sigpmdec,
                       w1mpro_pm, w2mpro_pm, rchi2_pm, nb, na, ab_flags, cc_flags
                FROM catwise_2020
                WHERE ra BETWEEN 15.0 AND 18.0 AND dec BETWEEN -25.0 AND -22.0 AND w1mpro_pm < 17.0""",
             os.path.join(data_dir, "catwise_sgp.csv"))


def analyze_region(data_dir, agn_csv, cw_csv, ra_lo, ra_hi, dec_lo, dec_hi):
    cosd = math.cos(math.radians(0.5 * (dec_lo + dec_hi)))
    agns = []
    with open(os.path.join(data_dir, agn_csv), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ra, dec = parse_allwise_name(r["allwise_name"])
            if ra is not None and ra_lo <= ra <= ra_hi and dec_lo <= dec <= dec_hi:
                agns.append((ra, dec))

    cw, grid = [], defaultdict(list)
    with open(os.path.join(data_dir, cw_csv), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ra, dec = ffloat(r["ra"]), ffloat(r["dec"])
            pmra, pmdec = ffloat(r["pmra"]), ffloat(r["pmdec"])
            spra, spdec = ffloat(r["sigpmra"]), ffloat(r["sigpmdec"])
            if None in (ra, dec, pmra, pmdec, spra, spdec) or spra <= 0 or spdec <= 0:
                continue
            idx = len(cw)
            cw.append({
                "ra": ra, "dec": dec, "pmra": pmra * 1000.0, "pmdec": pmdec * 1000.0,
                "spra": spra * 1000.0, "spdec": spdec * 1000.0,
                "w1": ffloat(r["w1mpro_pm"], 99.0), "nb": fint(r["nb"], 1), "na": fint(r["na"], 0),
                "ab": r["ab_flags"].strip(), "cc": r["cc_flags"].strip(),
            })
            grid[(int(ra / 0.01), int(dec / 0.01))].append(idx)

    def xmatch(shift_arcsec=0.0):
        out = []
        for ara, adec in agns:
            sd = adec + shift_arcsec / 3600.0
            cx, cy = int(ara / 0.01), int(sd / 0.01)
            bi, bs = None, 1.5
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for ci in grid.get((cx + dx, cy + dy), ()):
                        s = math.hypot((ara - cw[ci]["ra"]) * cosd, sd - cw[ci]["dec"]) * 3600.0
                        if s < bs:
                            bs, bi = s, ci
            if bi is not None:
                out.append(cw[bi])
        return out

    matched = xmatch(0.0)
    null_m = xmatch(60.0)
    n = len(matched)
    mra = statistics.median([c["pmra"] for c in matched])
    mdec = statistics.median([c["pmdec"] for c in matched])
    f_mra = statistics.median([c["pmra"] for c in cw if c["w1"] < 15.0])
    f_mdec = statistics.median([c["pmdec"] for c in cw if c["w1"] < 15.0])

    def stats_for(rows, bias_ra=0.0, bias_dec=0.0, floor=0.0):
        m = len(rows)
        if m == 0:
            return {"n": 0}
        zra = [(c["pmra"] - bias_ra) / math.hypot(c["spra"], floor) for c in rows]
        zdec = [(c["pmdec"] - bias_dec) / math.hypot(c["spdec"], floor) for c in rows]
        snr = [math.hypot(zra[i], zdec[i]) for i in range(m)]
        return {
            "n": m,
            "mad_sig_ra": round(1.4826 * statistics.median([abs(x) for x in zra]), 2),
            "mad_sig_dec": round(1.4826 * statistics.median([abs(x) for x in zdec]), 2),
            "snr_gt3": sum(1 for x in snr if x > 3.0),
            "snr_gt3_pct": round(100.0 * sum(1 for x in snr if x > 3.0) / m, 2),
            "snr_gt4": sum(1 for x in snr if x > 4.0),
            "snr_gt4_pct": round(100.0 * sum(1 for x in snr if x > 4.0) / m, 2),
            "snr_gt5": sum(1 for x in snr if x > 5.0),
            "snr_gt5_pct": round(100.0 * sum(1 for x in snr if x > 5.0) / m, 2),
        }

    # Blind recovery check: genuine high-PM clean field stars (pm > 150 mas/yr, ab=00, cc=0000, nb=1, raw SNR>5)
    hpm_raw = [c for c in cw if c["ab"] == "00" and c["cc"] == "0000" and c["nb"] == 1
               and math.hypot(c["pmra"], c["pmdec"]) > 150.0
               and math.hypot(c["pmra"] / c["spra"], c["pmdec"] / c["spdec"]) > 5.0]
    hpm_kept = [c for c in hpm_raw
                if math.hypot((c["pmra"] - mra) / math.hypot(c["spra"], 12.0),
                              (c["pmdec"] - mdec) / math.hypot(c["spdec"], 12.0)) > 5.0]

    by_w1 = []
    for lo, hi in [(10.0, 14.0), (14.0, 15.0), (15.0, 16.0), (16.0, 17.0)]:
        sub = [c for c in matched if lo <= c["w1"] < hi]
        by_w1.append({
            "w1_bin": f"[{int(lo)},{int(hi)})",
            "w1_mid": 0.5 * (lo + hi) if lo >= 14 else 13.5,
            "raw": stats_for(sub, 0.0, 0.0, 0.0),
            "fixed": stats_for(sub, mra, mdec, 12.0),
        })

    return {
        "n_agn_in_box": len(agns),
        "n_catwise": len(cw),
        "n_matched": n,
        "n_null_60as": len(null_m),
        "qso_median_pm_mas_yr": [round(mra, 2), round(mdec, 2)],
        "field_w1lt15_median_pm_mas_yr": [round(f_mra, 2), round(f_mdec, 2)],
        "raw": stats_for(matched, 0.0, 0.0, 0.0),
        "clean_unblended_raw": stats_for([c for c in matched if c["ab"] == "00" and c["cc"] == "0000" and c["nb"] == 1 and c["na"] == 0]),
        "debiased_only": stats_for(matched, mra, mdec, 0.0),
        "debiased_plus_12mas": stats_for(matched, mra, mdec, 12.0),
        "by_w1": by_w1,
        "hpm_gt150_retention": {"raw_clean_n": len(hpm_raw), "kept_after_fix_n": len(hpm_kept),
                                "retention_pct": round(100.0 * len(hpm_kept) / max(1, len(hpm_raw)), 2)},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--data-dir", default="./catwise_audit_cache")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.fetch:
        fetch_data(args.data_dir)
    res = {
        "ngp": analyze_region(args.data_dir, "irsa_gaia_agn_12h_p20.csv", "catwise_ngp.csv", 180.0, 185.0, 22.0, 27.0),
        "sgp": analyze_region(args.data_dir, "irsa_gaia_agn_01h_m20.csv", "catwise_sgp.csv", 15.0, 18.0, -25.0, -22.0),
    }
    txt = json.dumps(res, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
