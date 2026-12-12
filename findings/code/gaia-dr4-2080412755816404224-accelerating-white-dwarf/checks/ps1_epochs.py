"""A position test before Gaia: Pan-STARRS1 individual detections (2009-2014) of the star.

If the acceleration is real, the star was already slightly off the Gaia DR4 straight line before Gaia's first
measurement, by L(t) x a (a few mas to 14 mas across 2010-2014). Pan-STARRS's catalogue mean position is not usable
for a star moving 142 mas/yr, so this script uses the individual detections (MAST, PS1 DR2 "detection" table):

  - every detection within 60 arcsec of the star is fetched and matched to Gaia DR4 stars moved to the detection's
    own date (proper motion and parallax);
  - for each Pan-STARRS image holding the star and at least 4 matched neighbours, the neighbours' median
    "Pan-STARRS minus Gaia" offset is that image's local frame error; it is subtracted from the star's offset;
  - the same is done with each neighbour in turn playing the star (left out of its own frame estimate), which gives
    the real scatter of such a mean for ordinary stars of similar brightness;
  - the star's corrected offsets are compared with zero and with the acceleration's prediction per detection:
    the fitted amplitude k is 1 if the acceleration is real and 0 if the star moves on the Gaia line.

Usage: python ps1_epochs.py <gaia bulk dir> <target epoch csv> <gaia_target.csv> <c8_predictions.json> <out.json>
"""
import csv, glob, json, math, os, sys, urllib.parse, urllib.request
import numpy as np
import pyarrow.dataset as ds
from astropy.coordinates import get_body_barycentric
from astropy.time import Time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaia_epoch_lib as L

UA = {"User-Agent": "prior-claim-sweep/1.0 (research audit)"}
SID = 2080412755816404224
COLS = "[objID,detectID,filterID,obsTime,ra,dec,raErr,decErr,psfFlux,psfFluxErr,psfQfPerfect,infoFlag,infoFlag2,infoFlag3,imageID]"
MAS = 3.6e6


def detections(ra, dec, radius_deg):
    rows, page = [], 1
    while True:
        q = {"ra": ra, "dec": dec, "radius": radius_deg, "pagesize": 5000, "page": page, "columns": COLS, "format": "json"}
        url = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.json?" + urllib.parse.urlencode(q)
        j = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read())
        names = [c["name"] for c in j.get("info", [])]
        got = [dict(zip(names, r)) for r in j.get("data", [])]
        rows += got
        if len(got) < 5000:
            return rows
        page += 1


def main():
    bulk, epcsv, gcsv, c8, outp = sys.argv[1:6]
    g0 = next(csv.DictReader(open(gcsv)))
    ra0, dec0 = float(g0["ra"]), float(g0["dec"])
    cd0 = math.cos(math.radians(dec0))
    r = 70 / 3600
    d = ds.dataset(sorted(glob.glob(os.path.join(bulk, "GaiaSource_32123_*.parquet"))), format="parquet")
    f = (ds.field("dec") > dec0 - r) & (ds.field("dec") < dec0 + r) & (ds.field("ra") > ra0 - r / cd0) & (ds.field("ra") < ra0 + r / cd0)
    cols = ["source_id", "ra", "dec", "parallax", "pmra", "pmdec", "phot_g_mean_mag", "ruwe"]
    t = d.to_table(columns=cols, filter=f)
    G = {c: t[c].to_numpy(zero_copy_only=False) for c in cols}
    ok = np.isfinite(G["pmra"].astype(float)) & (G["phot_g_mean_mag"] < 20.6)
    G = {c: v[ok] for c, v in G.items()}
    det = detections(ra0 + 124.3 * 5 / MAS / cd0, dec0 + 68.05 * 5 / MAS, 60 / 3600)
    det = [x for x in det if x["ra"] is not None and x["raErr"] is not None and 0 < x["raErr"] < 0.15 and 0 < x["decErr"] < 0.15
           and (x["psfQfPerfect"] or 0) > 0.95 and x["obsTime"] and x["obsTime"] > 50000]
    mjd = np.array([x["obsTime"] for x in det])
    yr = 2000.0 + (mjd - 51544.5) / 365.25
    earth = get_body_barycentric("earth", Time(mjd, format="mjd"))
    X, Y, Z = earth.x.to_value("au"), earth.y.to_value("au"), earth.z.to_value("au")
    a_, d_ = np.radians(G["ra"].astype(float)), np.radians(G["dec"].astype(float))
    matched = []  # (detection index, gaia index, dra, ddec)
    for i, x in enumerate(det):
        dt = yr[i] - 2017.5
        pfa = X[i] * np.sin(a_) - Y[i] * np.cos(a_)
        pfd = X[i] * np.cos(a_) * np.sin(d_) + Y[i] * np.sin(a_) * np.sin(d_) - Z[i] * np.cos(d_)
        plx = np.nan_to_num(G["parallax"].astype(float))
        gra = G["ra"] + (G["pmra"] * dt + plx * pfa) / MAS / np.cos(d_)
        gde = G["dec"] + (G["pmdec"] * dt + plx * pfd) / MAS
        dra = (x["ra"] - gra) * np.cos(d_) * MAS; dde = (x["dec"] - gde) * MAS
        j = int(np.argmin(np.hypot(dra, dde)))
        if math.hypot(dra[j], dde[j]) < 400:
            matched.append((i, j, float(dra[j]), float(dde[j])))
    by_img = {}
    for i, j, dra, dde in matched:
        by_img.setdefault(det[i]["imageID"], []).append((i, j, dra, dde))
    jt = int(np.where(G["source_id"] == SID)[0][0])

    def series(star):
        """Frame-corrected offsets of one Gaia star, one per image, with the others as the frame."""
        out = []
        for img, lst in by_img.items():
            me = [m for m in lst if m[1] == star]
            oth = [m for m in lst if m[1] != star and m[1] != jt and G["ruwe"][m[1]] < 1.4 and G["phot_g_mean_mag"][m[1]] < 20.3]
            if len(me) != 1 or len(oth) < 4:
                continue
            fr = np.median(np.array([[m[2], m[3]] for m in oth]), 0)
            i = me[0][0]
            out.append((yr[i], me[0][2] - fr[0], me[0][3] - fr[1], det[i]["raErr"] * 1000, det[i]["decErr"] * 1000, len(oth), det[i]["filterID"]))
        return np.array(out)

    def rmean(v):
        med = np.median(v); s = 1.4826 * np.median(np.abs(v - med)) + 1e-9
        k = np.abs(v - med) < 3 * s
        return float(v[k].mean()), float(v[k].std() / math.sqrt(k.sum())), int(k.sum())

    S = series(jt)
    out = {"n_detections_fetched_good": len(det), "n_gaia_stars_in_field": int(len(G["ra"])), "n_images_with_target": int(len(S))}
    if len(S) < 8:
        out["status"] = "too few usable detections"
        json.dump(out, open(outp, "w"), indent=1); print(out); return
    mra, era, nra = rmean(S[:, 1]); mde, ede, nde = rmean(S[:, 2])
    out["target"] = {"date_range_jyear": [float(S[:, 0].min()), float(S[:, 0].max())], "mean_date_jyear": float(S[:, 0].mean()),
                     "mean_offset_ra_dec_mas": [mra, mde], "formal_error_ra_dec_mas": [era, ede], "n_used_ra_dec": [nra, nde],
                     "per_detection_scatter_ra_dec_mas": [float(1.4826 * np.median(np.abs(S[:, 1] - np.median(S[:, 1])))), float(1.4826 * np.median(np.abs(S[:, 2] - np.median(S[:, 2]))))],
                     "filters": {str(int(k)): int((S[:, 6] == k).sum()) for k in sorted(set(S[:, 6]))}}
    # ordinary stars through the same steps
    comp = []
    for j in range(len(G["ra"])):
        if j == jt or abs(G["phot_g_mean_mag"][j] - 19.8) > 0.8 or G["ruwe"][j] > 1.4:
            continue
        Sj = series(j)
        if len(Sj) >= 15:
            comp.append({"source_id": str(G["source_id"][j]), "G": float(G["phot_g_mean_mag"][j]), "n": len(Sj),
                         "mean_ra": rmean(Sj[:, 1])[0], "mean_dec": rmean(Sj[:, 2])[0]})
    cr = np.array([[c["mean_ra"], c["mean_dec"]] for c in comp])
    out["comparison_stars"] = {"n": len(comp), "scatter_of_mean_ra_dec_mas": cr.std(0).tolist() if len(comp) > 2 else None,
                               "median_of_mean_ra_dec_mas": np.median(cr, 0).tolist() if len(comp) else None, "stars": comp}
    # prediction per detection from the joint acceleration
    ja = json.load(open(c8))["joint_acceleration_mas_yr2"]
    a = np.array([ja["a_ra"], ja["a_dec"]])
    de = L.load_epochs(epcsv)
    pred = np.array([L.exact_lever(de, True, y - L.REF_EPOCH) @ a for y in S[:, 0]])
    out["prediction"] = {"mean_predicted_offset_ra_dec_mas": pred.mean(0).tolist(), "range_total_mas": [float(np.hypot(*pred.T).min()), float(np.hypot(*pred.T).max())]}
    sig = np.array(out["comparison_stars"]["scatter_of_mean_ra_dec_mas"] or [era, ede])  # error of a mean, from ordinary stars
    sig = np.maximum(sig, [era, ede])
    obs = np.array([mra, mde]); pm = pred.mean(0)
    k = float((obs / sig ** 2) @ pm / ((pm / sig ** 2) @ pm)); ke = float(1 / math.sqrt((pm / sig ** 2) @ pm))
    out["test"] = {"error_of_mean_used_ra_dec_mas": sig.tolist(), "amplitude_k": k, "amplitude_k_err": ke,
                   "chi2_against_no_acceleration_2dof": float(((obs / sig) ** 2).sum()),
                   "chi2_against_predicted_2dof": float((((obs - pm) / sig) ** 2).sum()),
                   "reading": "k = 1: on the accelerated path; k = 0: on the Gaia straight line"}
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({kk: vv for kk, vv in out.items() if kk != "comparison_stars"}, indent=1))
    print("comparison:", {kk: vv for kk, vv in out["comparison_stars"].items() if kk != "stars"})


if __name__ == "__main__":
    main()
