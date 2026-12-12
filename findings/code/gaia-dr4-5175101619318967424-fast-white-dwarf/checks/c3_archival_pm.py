"""C3: measure each star's proper motion from ground-based survey positions, with no Gaia input.

Positions come from single-exposure detections in Pan-STARRS1 DR2 (2009-2014,
from MAST) and the NOIRLab Source Catalog DR2 (DECam, 2012-2019, from Astro
Data Lab), plus survey mean positions with dated epochs: SDSS DR16, VHS DR5,
SkyMapper DR4.

Gaia is used only to say where on the sky to look (the centre of a search
circle wide enough to hold several years of motion). Inside the circle the
script looks for straight-line tracks blind: every pair of detections at
least a year apart defines a trial track, the track collecting the most
detections wins, its detections are removed, and the search repeats. A
stationary star or galaxy gives a track with zero motion; the moving star
gives one with a large motion. The winning moving track is then refitted by
weighted least squares and only afterwards compared with Gaia DR4.

Controls: the same search on an empty field 90 arcsec away (must find no
moving track) and on control stars from controls.json (must return their Gaia
proper motions).

Usage: python c3_archival_pm.py <cache_dir> <gaia_rows.json> <controls.json> <out.json> <epochs.csv>
"""
import csv
import json
import math
import os
import sys
import urllib.parse

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (TARGETS, cached, csv_rows, datalab_sql, fnum, gaia_tap, http, jyear, propagate,  # noqa: E402
                    vizier_tsv, write_json)

MAST = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv"
INLIER = 0.30      # arcsec: a detection belongs to a trial track if it lies this close
MIN_N, MIN_SPAN = 6, 1.5
RNG = np.random.default_rng(20261211)
N_CONTROLS_EACH = 3


def ps1(ra, dec, radius_as, cache_dir):
    cols = "[objID,filterID,obsTime,ra,dec,raErr,decErr,psfFlux,psfFluxErr,psfQfPerfect]"
    url = MAST + "?" + urllib.parse.urlencode({"ra": f"{ra:.7f}", "dec": f"{dec:.7f}",
                                               "radius": f"{radius_as / 3600.0:.6f}", "columns": cols,
                                               "pagesize": 20000})
    rows = csv_rows(cached(cache_dir, "ps1det:" + url, lambda: http(url, timeout=120)).decode("utf-8", "replace"))
    out = []
    for r in rows:
        v = {k: fnum(r.get(k)) for k in ("obsTime", "ra", "dec", "raErr", "decErr", "psfFlux", "psfFluxErr",
                                         "psfQfPerfect")}
        if None in v.values() or v["psfFlux"] <= 0 or v["psfFluxErr"] <= 0 or v["raErr"] <= 0:
            continue
        if v["psfQfPerfect"] < 0.85 or v["psfFlux"] / v["psfFluxErr"] < 4:
            continue
        out.append({"survey": "PS1", "t": jyear(v["obsTime"]), "ra": v["ra"], "dec": v["dec"],
                    "sig": math.hypot(max(v["raErr"], v["decErr"]), 0.02), "band": "grizy"[int(fnum(r["filterID"])) - 1],
                    "flux_jy": v["psfFlux"], "flux_err_jy": v["psfFluxErr"]})
    return out


def nsc(ra, dec, radius_as, cache_dir):
    objs = datalab_sql("SELECT id FROM nsc_dr2.object WHERE q3c_radial_query(ra,dec,"
                       f"{ra:.7f},{dec:.7f},{radius_as / 3600.0:.6f})", cache_dir)
    if not objs:
        return []
    ids = ",".join("'" + o["id"] + "'" for o in objs)
    rows = datalab_sql("SELECT mjd,ra,dec,raerr,decerr,filter,mag_auto,magerr_auto FROM nsc_dr2.meas "
                       f"WHERE objectid IN ({ids})", cache_dir)
    out = []
    for r in rows:
        v = {k: fnum(r.get(k)) for k in ("mjd", "ra", "dec", "raerr", "decerr", "magerr_auto")}
        if None in v.values() or v["magerr_auto"] > 0.3:
            continue
        out.append({"survey": "NSC", "t": jyear(v["mjd"]), "ra": v["ra"], "dec": v["dec"],
                    "sig": math.hypot(max(v["raerr"], v["decerr"]), 0.03), "band": r["filter"]})
    return out


def mean_position_surveys(star, cache_dir):
    """Catalogue mean positions with a stated epoch. Returns (points, status per survey)."""
    pts, status = [], {}

    def at(epoch):
        return propagate(star["ra"], star["dec"], star["pmra"], star["pmdec"], 2017.5, epoch)

    def rad(years):
        return (star["pm"] * years / 1000.0 + 2.0) / 3600.0

    try:   # SkyMapper DR4: mean position at mean_epoch (MJD)
        r0, d0 = at(2016.5)
        rows = datalab_sql("SELECT raj2000,dej2000,mean_epoch,e_raj2000,e_dej2000,ngood FROM skymapper_dr4.master "
                           f"WHERE q3c_radial_query(raj2000,dej2000,{r0:.7f},{d0:.7f},{rad(3.5):.6f})", cache_dir)
        for r in rows:
            e = max(fnum(r["e_raj2000"]) or 100.0, fnum(r["e_dej2000"]) or 100.0) / 1000.0
            pts.append({"survey": "SkyMapper", "t": jyear(fnum(r["mean_epoch"])), "ra": fnum(r["raj2000"]),
                        "dec": fnum(r["dej2000"]), "sig": math.hypot(e, 0.08), "band": "mean"})
        status["SkyMapper DR4"] = f"ok, {len(rows)} rows"
    except Exception as e:
        status["SkyMapper DR4"] = f"not checked: {e}"
    try:   # VHS DR5: position at the J (or Ks) observation
        r0, d0 = at(2013.5)
        rows = datalab_sql("SELECT ra2000,dec2000,jmjd,ksmjd,ymjd,hmjd,japermag3err FROM vhs_dr5.vhs_cat_v3 "
                           f"WHERE q3c_radial_query(ra2000,dec2000,{r0:.7f},{d0:.7f},{rad(4.5):.6f})", cache_dir)
        for r in rows:
            mjd = next((fnum(r[k]) for k in ("jmjd", "ksmjd", "ymjd", "hmjd") if (fnum(r[k]) or 0) > 50000), None)
            if mjd:
                pts.append({"survey": "VHS", "t": jyear(mjd), "ra": fnum(r["ra2000"]), "dec": fnum(r["dec2000"]),
                            "sig": 0.12, "band": "J"})
        status["VHS DR5"] = f"ok, {len(rows)} rows"
    except Exception as e:
        status["VHS DR5"] = f"not checked: {e}"
    try:   # SDSS DR16 photometric catalogue: position at the imaging date (MJD)
        r0, d0 = at(2004.0)
        _, tabs = vizier_tsv({"-source": "V/154/sdss16", "-c": f"{r0:.6f} {d0:+.6f}",
                              "-c.rs": f"{star['pm'] * 6 / 1000.0 + 2.0:.1f}", "-out.max": "50",
                              "-out": "RA_ICRS,DE_ICRS,MJD,e_RA_ICRS,e_DE_ICRS,mode,class,rmag"}, cache_dir)
        n = 0
        for t in tabs:
            for r in t["rows"]:
                if fnum(r.get("MJD")) is None or r.get("mode") != "1":
                    continue
                e = max(fnum(r["e_RA_ICRS"]) or 0.1, fnum(r["e_DE_ICRS"]) or 0.1)
                pts.append({"survey": "SDSS", "t": jyear(fnum(r["MJD"])), "ra": fnum(r["RA_ICRS"]),
                            "dec": fnum(r["DE_ICRS"]), "sig": math.hypot(e, 0.06), "band": "mean"})
                n += 1
        status["SDSS DR16"] = f"ok, {n} rows"
    except Exception as e:
        status["SDSS DR16"] = f"not checked: {e}"
    return pts, status


def ps1_mags(members):
    """Mean PSF magnitude per band (AB) from the single-exposure detections on the track."""
    out = {}
    for band in "grizy":
        f = np.array([p["flux_jy"] for p in members if p["survey"] == "PS1" and p["band"] == band])
        e = np.array([p["flux_err_jy"] for p in members if p["survey"] == "PS1" and p["band"] == band])
        if len(f) == 0:
            continue
        w = 1.0 / e ** 2
        mean = float(np.sum(w * f) / np.sum(w))
        err = max(float(1.0 / math.sqrt(np.sum(w))), float(np.std(f) / math.sqrt(len(f))) if len(f) > 2 else 0.0)
        out[band] = {"mag": round(-2.5 * math.log10(mean / 3631.0), 3), "err": round(1.0857 * err / mean, 3),
                     "n": int(len(f))}
    return out


def to_xy(pts, ra0, dec0):
    c = math.cos(math.radians(dec0))
    return (np.array([p["t"] for p in pts]), np.array([(p["ra"] - ra0) * c * 3600.0 for p in pts]),
            np.array([(p["dec"] - dec0) * 3600.0 for p in pts]), np.array([p["sig"] for p in pts]))


def line_fit(t, x, y, s, t0):
    """Weighted straight line in each coordinate. Returns pos at t0 (arcsec), pm (arcsec/yr), errors, chi2."""
    w = 1.0 / s ** 2
    A = np.column_stack([np.ones_like(t), t - t0])
    cov = np.linalg.inv((A * w[:, None]).T @ A)
    px, py = cov @ (A.T @ (w * x)), cov @ (A.T @ (w * y))
    chi2 = float(np.sum(w * ((x - A @ px) ** 2 + (y - A @ py) ** 2)))
    return px, py, np.sqrt(np.diag(cov)), chi2


def blind_tracks(t, x, y, max_tracks=6):
    """Greedy pair-seeded search for straight tracks. No proper-motion prior of any kind."""
    left = np.ones(len(t), bool)
    tracks = []
    for _ in range(max_tracks):
        idx = np.flatnonzero(left)
        best = None
        for a in idx:
            for b in idx:
                if t[b] - t[a] < 1.0:
                    continue
                vx, vy = (x[b] - x[a]) / (t[b] - t[a]), (y[b] - y[a]) / (t[b] - t[a])
                d = np.hypot(x[idx] - (x[a] + vx * (t[idx] - t[a])), y[idx] - (y[a] + vy * (t[idx] - t[a])))
                n = int(np.sum(d < INLIER))
                if best is None or n > best[0]:
                    best = (n, a, b)
        if best is None or best[0] < MIN_N:
            break
        n, a, b = best
        vx, vy = (x[b] - x[a]) / (t[b] - t[a]), (y[b] - y[a]) / (t[b] - t[a])
        d = np.hypot(x - (x[a] + vx * (t - t[a])), y - (y[a] + vy * (t - t[a])))
        members = left & (d < INLIER)
        if t[members].max() - t[members].min() >= MIN_SPAN:
            tracks.append(members.copy())
        left &= ~members
    return tracks


def refine(t, x, y, s, members, t0):
    for _ in range(4):
        px, py, err, chi2 = line_fit(t[members], x[members], y[members], s[members], t0)
        d = np.hypot(x - (px[0] + px[1] * (t - t0)), y - (py[0] + py[1] * (t - t0)))
        new = d < np.maximum(INLIER, 3 * s)
        if (new == members).all() or new.sum() < MIN_N:
            break
        members = new
    return members


def summarise(t, x, y, s, m, t0):
    px, py, err, chi2 = line_fit(t[m], x[m], y[m], s[m], t0)
    dof = 2 * int(m.sum()) - 4
    scale = max(1.0, math.sqrt(chi2 / dof)) if dof > 0 else 1.0
    nights = np.round(t[m] * 365.25).astype(int)
    uniq = np.unique(nights)
    boots = []
    ii = np.flatnonzero(m)
    for _ in range(500):
        pick = RNG.choice(uniq, len(uniq))
        sel = np.concatenate([ii[nights == n] for n in pick])
        if t[sel].max() - t[sel].min() < 1.0:
            continue
        bx, by, _, _ = line_fit(t[sel], x[sel], y[sel], s[sel], t0)
        boots.append((bx[1], by[1]))
    boots = np.array(boots) * 1000.0
    return {"n_detections": int(m.sum()), "n_nights": int(len(uniq)),
            "epoch_span": [round(float(t[m].min()), 3), round(float(t[m].max()), 3)],
            "pmra_masyr": round(px[1] * 1000, 2), "pmdec_masyr": round(py[1] * 1000, 2),
            "pm_err_formal_masyr": round(err[1] * 1000 * scale, 2),
            "pmra_err_bootstrap_masyr": round(float(np.std(boots[:, 0])), 2) if len(boots) > 50 else None,
            "pmdec_err_bootstrap_masyr": round(float(np.std(boots[:, 1])), 2) if len(boots) > 50 else None,
            "chi2": round(chi2, 1), "dof": dof, "rms_arcsec": round(float(np.sqrt(np.mean(
                (x[m] - px[0] - px[1] * (t[m] - t0)) ** 2 + (y[m] - py[0] - py[1] * (t[m] - t0)) ** 2))), 3),
            "offset_at_2017.5_from_gaia_arcsec": [round(float(px[0] + px[1] * (2017.5 - t0)), 3),
                                                  round(float(py[0] + py[1] * (2017.5 - t0)), 3)]}


def analyse(star, cache_dir, epoch_rows=None, with_means=True):
    """star: ra, dec, pmra, pmdec, pm from Gaia DR4 (used for the search circle and the final comparison)."""
    out, pts = {"sources": {}}, []
    radius = star["pm"] * 4.5 / 1000.0 + 2.5
    for name, fn, epoch in (("Pan-STARRS1 DR2 detections", ps1, 2012.0), ("NSC DR2 (DECam) detections", nsc, 2016.0)):
        r0, d0 = propagate(star["ra"], star["dec"], star["pmra"], star["pmdec"], 2017.5, epoch)
        try:
            got = fn(r0, d0, radius, cache_dir)
            pts += got
            out["sources"][name] = f"ok, {len(got)} usable detections in a {radius:.1f} arcsec circle"
        except Exception as e:
            out["sources"][name] = f"not checked: {str(e)[:150]}"
    out["search_radius_arcsec"] = round(radius, 2)
    if len(pts) < MIN_N:
        out["status"] = f"no track possible: only {len(pts)} single-exposure detections in the circle"
        return out
    t, x, y, s = to_xy(pts, star["ra"], star["dec"])
    t0 = float(np.mean(t))
    tracks = [refine(t, x, y, s, m, t0) for m in blind_tracks(t, x, y)]
    found = []
    for m in tracks:
        if m.sum() < MIN_N:
            continue
        r = summarise(t, x, y, s, m, t0)
        r["_m"] = m
        found.append(r)
    out["tracks_found_blind"] = [{k: v for k, v in r.items() if k != "_m"} for r in found]
    moving = [r for r in found if math.hypot(r["pmra_masyr"], r["pmdec_masyr"]) > 100.0]
    out["n_moving_tracks"] = len(moving)
    if not moving:
        out["status"] = "no moving track found"
        return out
    best = max(moving, key=lambda r: r["n_detections"])
    m = best.pop("_m")
    out["single_exposure_fit"] = {k: v for k, v in best.items()}
    out["single_exposure_fit"]["surveys"] = sorted({pts[i]["survey"] for i in np.flatnonzero(m)})
    used = [dict(pts[i], used_in="single-exposure fit") for i in np.flatnonzero(m)]
    out["ps1_photometry_ab"] = ps1_mags([pts[i] for i in np.flatnonzero(m)])
    out["per_survey_fits"] = {}
    surv = np.array([p["survey"] for p in pts])
    for sv in ("PS1", "NSC"):
        ms = m & (surv == sv)
        if ms.sum() >= MIN_N and t[ms].max() - t[ms].min() >= MIN_SPAN:
            out["per_survey_fits"][sv] = summarise(t, x, y, s, ms, float(np.mean(t[ms])))

    if with_means:
        mp, st = mean_position_surveys(star, cache_dir)
        out["sources"].update(st)
        px, py, _, _ = line_fit(t[m], x[m], y[m], s[m], t0)
        extra = []
        if mp:
            tt, xx, yy, ss = to_xy(mp, star["ra"], star["dec"])
            d = np.hypot(xx - (px[0] + px[1] * (tt - t0)), yy - (py[0] + py[1] * (tt - t0)))
            for i, p in enumerate(mp):
                # compared with the ground-based track, not with Gaia; tolerance grows with extrapolation
                tol = 0.6 + 0.02 * max(0.0, max(t[m].min() - p["t"], p["t"] - t[m].max()))
                if d[i] < tol:
                    extra.append(dict(p, sep_from_track=round(float(d[i]), 3)))
        out["mean_position_points_on_track"] = [{"survey": p["survey"], "epoch": round(p["t"], 3),
                                                 "sep_from_ground_track_arcsec": p["sep_from_track"]} for p in extra]
        if extra:
            allp = [pts[i] for i in np.flatnonzero(m)] + extra
            t2, x2, y2, s2 = to_xy(allp, star["ra"], star["dec"])
            out["all_surveys_fit"] = summarise(t2, x2, y2, s2, np.ones(len(allp), bool), float(np.mean(t2)))
            out["all_surveys_fit"]["surveys"] = sorted({p["survey"] for p in allp})
            used += [dict(p, used_in="all-surveys fit") for p in extra]
        # Variant added on 2026-12-11 after WD2's DECam epochs (2015-2019, taken while it passed 1 arcsec from a
        # background galaxy) disagreed with its Pan-STARRS epochs: the same fit on epochs before 2015.5 only.
        early = [p for p in [pts[i] for i in np.flatnonzero(m)] + extra if p["t"] < 2015.5]
        if len(early) >= MIN_N and max(p["t"] for p in early) - min(p["t"] for p in early) >= MIN_SPAN:
            t3, x3, y3, s3 = to_xy(early, star["ra"], star["dec"])
            out["before_2015.5_fit"] = summarise(t3, x3, y3, s3, np.ones(len(early), bool), float(np.mean(t3)))
            out["before_2015.5_fit"]["surveys"] = sorted({p["survey"] for p in early})
    final = out.get("all_surveys_fit", out["single_exposure_fit"])
    e_ra = max(final["pm_err_formal_masyr"], final["pmra_err_bootstrap_masyr"] or 0.0)
    e_de = max(final["pm_err_formal_masyr"], final["pmdec_err_bootstrap_masyr"] or 0.0)
    out["ground_based_pm_masyr"] = {"pmra": final["pmra_masyr"], "pmra_err": e_ra, "pmdec": final["pmdec_masyr"],
                                    "pmdec_err": e_de}
    out["gaia_dr4_pm_masyr"] = {"pmra": round(star["pmra"], 2), "pmdec": round(star["pmdec"], 2)}
    out["ground_minus_gaia"] = {"dpmra_masyr": round(final["pmra_masyr"] - star["pmra"], 2),
                                "dpmdec_masyr": round(final["pmdec_masyr"] - star["pmdec"], 2),
                                "dpmra_in_sigma": round((final["pmra_masyr"] - star["pmra"]) / e_ra, 2),
                                "dpmdec_in_sigma": round((final["pmdec_masyr"] - star["pmdec"]) / e_de, 2),
                                "total_pm_ratio": round(math.hypot(final["pmra_masyr"], final["pmdec_masyr"])
                                                        / star["pm"], 4)}
    out["status"] = "ok"
    if epoch_rows is not None:
        for p in sorted(used, key=lambda p: p["t"]):
            epoch_rows.append([star["name"], p["survey"], p["band"], f"{p['t']:.4f}", f"{p['ra']:.7f}",
                               f"{p['dec']:.7f}", f"{p['sig']:.3f}", p["used_in"]])
    return out


def main():
    cache_dir, rows_path, controls_path, out_path, table_path = sys.argv[1:6]
    rows = json.load(open(rows_path))["targets"]
    result = {"method": __doc__.split("Usage")[0].strip(), "inlier_radius_arcsec": INLIER,
              "min_detections": MIN_N, "stars": {}, "empty_field_nulls": {}, "controls": {}}
    epoch_rows = []
    stars = []
    for name, sid in TARGETS:
        g = rows[str(sid)]["gaia_dr4"]
        stars.append({"name": name, "sid": str(sid), "ra": g["ra"], "dec": g["dec"], "pmra": g["pmra"],
                      "pmdec": g["pmdec"], "pm": g["pm"]})
    for st in stars:
        result["stars"][st["sid"]] = dict(name=st["name"], **analyse(st, cache_dir, epoch_rows))
        r = result["stars"][st["sid"]]
        print(st["name"], r.get("status"), r.get("ground_based_pm_masyr"), r.get("ground_minus_gaia"), r["sources"])
        # nulls: the same search on 8 fields 90 arcsec away (no fast-moving star is expected there)
        nulls = []
        for k in range(8):
            ang = math.radians(45.0 * k)
            null = dict(st, ra=st["ra"] + 90.0 / 3600.0 * math.sin(ang) / math.cos(math.radians(st["dec"])),
                        dec=st["dec"] + 90.0 / 3600.0 * math.cos(ang))
            n = analyse(null, cache_dir, None, with_means=False)
            nulls.append({"position_angle_deg": 45 * k, "status": n.get("status"),
                          "n_moving_tracks": n.get("n_moving_tracks", 0),
                          "n_tracks_any": len(n.get("tracks_found_blind", [])), "sources": n["sources"]})
        result["empty_field_nulls"][st["sid"]] = {
            "n_fields": len(nulls), "n_fields_searched": sum(1 for n in nulls if "not checked: " not in str(
                n["sources"].get("Pan-STARRS1 DR2 detections", ""))),
            "n_moving_tracks_total": sum(n["n_moving_tracks"] or 0 for n in nulls), "fields": nulls}
        print("   null fields: moving tracks", result["empty_field_nulls"][st["sid"]]["n_moving_tracks_total"],
              "of", len(nulls), "fields")
        write_json(out_path, result)
    ctrl = json.load(open(controls_path))["controls"]
    picks = [c for c in ctrl if c["role"] == "halo_positive"][:N_CONTROLS_EACH] + \
            [c for c in ctrl if c["role"] == "disc_negative"][:N_CONTROLS_EACH]
    ids = ",".join(c["source_id"] for c in picks)
    cat = {r["source_id"]: r for r in csv_rows(gaia_tap(
        f"SELECT source_id, ra, dec, pmra, pmdec, pm FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", cache_dir))}
    for c in picks:
        g = cat[c["source_id"]]
        st = {"name": c["name"], "ra": fnum(g["ra"]), "dec": fnum(g["dec"]), "pmra": fnum(g["pmra"]),
              "pmdec": fnum(g["pmdec"]), "pm": fnum(g["pm"])}
        r = analyse(st, cache_dir, None)
        result["controls"][c["source_id"]] = dict(name=c["name"], role=c["role"], **r)
        print("control", c["name"], r.get("status"), r.get("ground_based_pm_masyr"), r.get("ground_minus_gaia"))
        write_json(out_path, result)
    with open(table_path, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["star", "survey", "band", "epoch_jyr", "ra_deg", "dec_deg", "sigma_arcsec", "used_in"])
        wr.writerows(epoch_rows)


if __name__ == "__main__":
    main()
