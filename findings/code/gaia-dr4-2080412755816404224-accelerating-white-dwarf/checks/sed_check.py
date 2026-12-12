"""Is there extra infrared light at the star's position, and is anything else detected next to it?

1. Pan-STARRS1 DR2 mean photometry (g r i z y, AB magnitudes) from the MAST catalogue service, at the star's
   position around 2012-2013, with a control query on a neighbouring Gaia star that must be returned.
2. A blackbody is fitted to the Gaia (G, BP, RP) and Pan-STARRS fluxes; it predicts the brightness in Roman's
   F146 band (0.93-2.0 micron). The Roman per-exposure catalogue (L4, used here only for brightness, not for
   position) gives the measured F146 magnitude. A cool companion would show up as excess F146 light.
   A white dwarf is not exactly a blackbody; the comparison is good to roughly 0.1-0.15 mag.
3. Every source the Roman catalogue lists within 3 arcsec of the star in each frame.
4. For the record, the Pan-STARRS mean position against the Gaia DR4 straight line (not usable as astrometry).

Usage: python sed_check.py <dir with the three *_cat.parquet> <gaia_target.csv> <roman_summary.json> <out.json> [<gaia_neighbours.csv>]
"""
import csv, glob, json, math, os, sys, urllib.parse, urllib.request
import numpy as np
import pyarrow.parquet as pq
from scipy.optimize import least_squares

UA = {"User-Agent": "prior-claim-sweep/1.0 (research audit)"}
PIVOT = {"G": 0.6218, "BP": 0.5110, "RP": 0.7769, "g": 0.4849, "r": 0.6201, "i": 0.7535, "z": 0.8674, "y": 0.9628, "F146": 1.464}
VEGA_TO_AB = {"G": 0.1136, "BP": 0.0155, "RP": 0.3561}  # Gaia DR3 zero points, AB minus Vega


def ps1(ra, dec, radius_arcsec):
    q = {"ra": ra, "dec": dec, "radius": radius_arcsec / 3600.0, "nDetections.gte": 2, "pagesize": 20, "format": "json",
         "columns": "[objName,raMean,decMean,epochMean,nDetections,gMeanPSFMag,gMeanPSFMagErr,rMeanPSFMag,rMeanPSFMagErr,"
                    "iMeanPSFMag,iMeanPSFMagErr,zMeanPSFMag,zMeanPSFMagErr,yMeanPSFMag,yMeanPSFMagErr]"}
    url = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.json?" + urllib.parse.urlencode(q)
    j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read())
    names = [c["name"] for c in j.get("info", [])]
    return [dict(zip(names, row)) if isinstance(row, list) else row for row in j.get("data", [])]


def bb_mag(T, norm, lam):
    x = 14387.77 / (lam * T)
    fnu = (1.0 / lam) ** 3 / np.expm1(x)
    return norm - 2.5 * np.log10(fnu)


def main():
    cdir, gcsv, rsum, outp = sys.argv[1:5]
    g = next(csv.DictReader(open(gcsv)))
    ra, dec, pmra, pmdec = float(g["ra"]), float(g["dec"]), float(g["pmra"]), float(g["pmdec"])
    cd = math.cos(math.radians(dec))
    at = lambda yr: (ra + pmra * (yr - 2017.5) / 3.6e6 / cd, dec + pmdec * (yr - 2017.5) / 3.6e6)
    out = {}
    try:
        ctrl = ps1(295.60126876550027, 46.33819998382767, 2.0)  # the Gaia neighbour 6.4 arcsec away (G = 19.9)
        rows = ps1(*at(2012.5), 3.0)
        out["ps1"] = {"status": "hits" if rows else "none", "control_returned": len(ctrl) > 0, "rows": rows}
    except Exception as e:
        out["ps1"] = {"status": "error", "error": str(e)[:200]}
        rows = []
    if rows:
        r0 = min(rows, key=lambda r: math.hypot((r["raMean"] - at(2012.5)[0]) * cd, r["decMean"] - at(2012.5)[1]))
        out["ps1"]["used"] = r0["objName"]
        # Pan-STARRS mean position against the Gaia DR4 straight line at the Pan-STARRS mean date (for the record:
        # for a fast-moving star the catalogue's mean date and mean position are not averaged the same way)
        yr = 2000.0 + (r0["epochMean"] - 51544.5) / 365.25
        pra, pdec = at(yr)
        out["ps1"]["mean_epoch_jyear"] = yr
        out["ps1"]["position_minus_gaia_line_ra_dec_mas"] = [(r0["raMean"] - pra) * cd * 3.6e6, (r0["decMean"] - pdec) * 3.6e6]
    # the same Pan-STARRS-minus-Gaia comparison for the Gaia neighbours within 30 arcsec: Pan-STARRS's local frame
    nb = sys.argv[5] if len(sys.argv) > 5 else None
    if nb and rows:
        try:
            near = ps1(ra, dec, 32.0)
            offs = []
            for r in csv.DictReader(open(nb)):
                if r["source_id"] == g["source_id"] or not r["pmra"]:
                    continue
                best = None
                for p in near:
                    yr_ = 2000.0 + (p["epochMean"] - 51544.5) / 365.25
                    cdn = math.cos(math.radians(float(r["dec"])))
                    gra = float(r["ra"]) + float(r["pmra"]) * (yr_ - 2017.5) / 3.6e6 / cdn
                    gde = float(r["dec"]) + float(r["pmdec"]) * (yr_ - 2017.5) / 3.6e6
                    d_ = [(p["raMean"] - gra) * cdn * 3.6e6, (p["decMean"] - gde) * 3.6e6]
                    if math.hypot(*d_) < 300 and (best is None or math.hypot(*d_) < math.hypot(*best)):
                        best = d_
                if best:
                    offs.append({"source_id": r["source_id"], "G": float(r["phot_g_mean_mag"]), "ps1_minus_gaia_ra_dec_mas": best})
            o = np.array([x["ps1_minus_gaia_ra_dec_mas"] for x in offs])
            out["ps1"]["neighbours"] = {"n": len(offs), "median_ra_dec_mas": np.median(o, 0).tolist(),
                                        "robust_scatter_ra_dec_mas": (1.4826 * np.median(np.abs(o - np.median(o, 0)), 0)).tolist(), "stars": offs}
            out["ps1"]["target_minus_neighbour_median_ra_dec_mas"] = (np.array(out["ps1"]["position_minus_gaia_line_ra_dec_mas"]) - np.median(o, 0)).tolist()
        except Exception as e:
            out["ps1"]["neighbours"] = {"status": "error", "error": str(e)[:200]}
    mags = {"G": (float(g["phot_g_mean_mag"]) + VEGA_TO_AB["G"], 0.02), "BP": (float(g["phot_bp_mean_mag"]) + VEGA_TO_AB["BP"], 0.06),
            "RP": (float(g["phot_rp_mean_mag"]) + VEGA_TO_AB["RP"], 0.06)}
    if rows:
        r0 = min(rows, key=lambda r: math.hypot((r["raMean"] - at(2012.5)[0]) * cd, r["decMean"] - at(2012.5)[1]))
        for b in "grizy":
            m, e = r0.get(b + "MeanPSFMag"), r0.get(b + "MeanPSFMagErr")
            if m is not None and m > 0 and e is not None and e > 0:
                mags[b] = (m, max(e, 0.03))
    names = list(mags)
    lam = np.array([PIVOT[n] for n in names]); m = np.array([mags[n][0] for n in names]); e = np.array([mags[n][1] for n in names])
    fit = least_squares(lambda p: (bb_mag(p[0], p[1], lam) - m) / e, [7000.0, 20.0], bounds=([3000, -50], [40000, 80]))
    T, norm = fit.x
    J = fit.jac; cov = np.linalg.inv(J.T @ J) * max(1.0, (fit.fun ** 2).sum() / max(len(m) - 2, 1))
    pred = float(bb_mag(T, norm, PIVOT["F146"]))
    # prediction spread from the temperature uncertainty
    Ts = [T - math.sqrt(cov[0, 0]), T + math.sqrt(cov[0, 0])]
    spread = [float(bb_mag(t_, least_squares(lambda p: (bb_mag(t_, p[0], lam) - m) / e, [norm]).x[0], PIVOT["F146"])) for t_ in Ts]
    out["blackbody"] = {"bands": {n: list(mags[n]) for n in names}, "T_K": float(T), "T_err_K": float(math.sqrt(cov[0, 0])),
                        "chi2": float((fit.fun ** 2).sum()), "n_bands": len(names), "predicted_F146_ab": pred,
                        "predicted_F146_ab_at_T_minus_plus_1sigma": spread}
    frames = json.load(open(rsum))["frames"]
    out["roman_catalogue"] = []
    for fr in frames:
        p = glob.glob(os.path.join(cdir, fr["file"].replace("_cal.asdf", "_cat.parquet")))
        if not p:
            continue
        t = pq.read_table(p[0]).to_pydict()
        x0, y0 = fr["target_predicted_pixel"]
        d = np.hypot(np.array(t["x_centroid"], float) - x0, np.array(t["y_centroid"], float) - y0) * 0.11
        near = [{"sep_arcsec_from_prediction": round(float(d[i]), 3), "kron_abmag": t["kron_abmag"][i], "kron_abmag_err": t["kron_abmag_err"][i],
                 "fwhm_px": t["fwhm"][i], "ellipticity": t["ellipticity"][i], "is_extended": t["is_extended"][i], "psf_gof": t["psf_gof"][i],
                 "warning_flags": t["warning_flags"][i], "image_flags": t["image_flags"][i], "psf_flags": t["psf_flags"][i],
                 "sharpness": t["sharpness"][i]} for i in np.argsort(d) if d[i] < 3.0]
        out["roman_catalogue"].append({"file": os.path.basename(p[0]), "n_sources_within_3_arcsec": len(near), "sources": near})
    f1 = out["roman_catalogue"][0]["sources"][0] if out["roman_catalogue"] and out["roman_catalogue"][0]["sources"] else None
    if f1:
        obs = float(f1["kron_abmag"])
        out["f146_excess"] = {"observed_ab_sharp_frame": obs, "predicted_ab": pred, "observed_minus_predicted_mag": obs - pred,
                              "excess_flux_fraction": 10 ** (-0.4 * (obs - pred)) - 1,
                              "note": "negative means fainter in F146 than the blackbody; systematic about 0.1-0.15 mag"}
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "ps1"}, indent=1)[:3500])
    print("ps1:", out["ps1"].get("status"), out["ps1"].get("control_returned"), [(r["objName"], r["nDetections"], r.get("gMeanPSFMag"), r.get("rMeanPSFMag"), r.get("iMeanPSFMag"), r.get("zMeanPSFMag"), r.get("yMeanPSFMag")) for r in rows])


if __name__ == "__main__":
    main()
