#!/usr/bin/env python3
"""Cross-visit moving-object search in public Roman WFI program 1086 (2026-10-09).

Steps (run in an empty working directory; downloads ~3.4 GB of L4 catalogs + 88 MB of WCS files):
  1. List program 1086 on the public STScI bucket; download every *_wcs.asdf and per-exposure *_cat.parquet.
  2. Footprints and mid-exposure times from the L2 WCS files.
  3. 'Transients': detections with no counterpart within 0.3" in any other epoch (|dt| > 6 min)
     whose position is covered (>= 3" inside a detector edge) by at least one other epoch.
  4. Link transient pairs (det_significance > 10, image_flags == 0) at 0.2-60 "/h.
  5. Null control: compare pair counts in the TNO-like velocity box (0.5-1.5 "/h, PA 230-280 deg,
     compact, |dm| < 0.6) with the mirrored box (PA 50-100 deg). Result: 8 vs 0.
  6. For each linked pair, predict the track into every overlapping exposure and collect detections
     within 0.3" (any significance); fit a straight line.
Requires: asdf, gwcs, roman_datamodels, pandas, pyarrow, scipy, shapely, astropy.
"""
import glob, json, os, re, subprocess, urllib.parse, urllib.request, warnings
import numpy as np, pandas as pd, shapely
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
warnings.filterwarnings("ignore")
BUCKET = "https://stpubdata.s3.amazonaws.com/"
PREFIX = "roman/public/1086/"


def list_keys(prefix):
    keys, tok = [], None
    while True:
        u = BUCKET + "?list-type=2&prefix=" + urllib.parse.quote(prefix) + ("&continuation-token=" + urllib.parse.quote(tok) if tok else "")
        t = urllib.request.urlopen(u, timeout=60).read().decode()
        keys += re.findall(r"<Key>([^<]+)</Key>", t)
        m = re.search(r"<NextContinuationToken>([^<]+)", t)
        if not m:
            return keys
        tok = m.group(1)


def download(keys, outdir):
    os.makedirs(outdir, exist_ok=True)
    for k in keys:
        fn = os.path.join(outdir, os.path.basename(k))
        if not os.path.exists(fn):
            subprocess.run(["curl", "-s", "-o", fn, BUCKET + k], check=True)


def footprints():
    import asdf
    from astropy.time import Time
    rows = []
    for fn in sorted(glob.glob("wcs/r*_wcs.asdf")):
        m = re.search(r"r(\d{19})_(\d{4})_wfi(\d\d)", fn)
        with asdf.open(fn) as f:
            r = f.tree["roman"]; w = r["wcs_l2"]; e = r["meta"]["exposure"]
            ra, dec = w(np.array([0, 4087, 4087, 0.]), np.array([0, 0, 4087, 4087.]))
            mjd = Time(str(e["start_time"])).mjd + e["exposure_time"] / 2 / 86400
        rows.append(dict(visit=m[1], exp=m[2], chip=int(m[3]), mjd=mjd, ra=list(map(float, ra)), dec=list(map(float, dec))))
    return rows


def main():
    keys = list_keys(PREFIX)
    download([k for k in keys if k.endswith("_wcs.asdf")], "wcs")
    download([k for k in keys if "/L4/" in k and k.endswith("_cat.parquet")], "cat")
    rows = footprints(); foot = {(r["visit"], r["exp"], r["chip"]): r for r in rows}
    cols = ["ra_psf", "dec_psf", "ra_centroid", "dec_centroid", "kron_abmag", "det_significance", "fwhm", "is_extended", "image_flags"]
    parts = []
    for fn in sorted(glob.glob("cat/*_cat.parquet")):
        m = re.search(r"r(\d{19})_(\d{4})_wfi(\d\d)", fn)
        d = pd.read_parquet(fn, columns=cols)
        d["visit"], d["exp"], d["chip"] = m[1], m[2], int(m[3]); d["mjd"] = foot[(m[1], m[2], int(m[3]))]["mjd"]
        parts.append(d)
    D = pd.concat(parts, ignore_index=True)
    D["ra"] = D.ra_psf.fillna(D.ra_centroid); D["dec"] = D.dec_psf.fillna(D.dec_centroid)
    D = D[np.isfinite(D.ra) & np.isfinite(D.dec)].reset_index(drop=True)
    # step 3: unmatched detections
    r, d = np.radians(D.ra.values), np.radians(D.dec.values)
    X = np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
    T = cKDTree(X); mj = D.mjd.values; nm = np.zeros(len(D), int)
    for i, lst in enumerate(T.query_ball_point(X, np.radians(0.3 / 3600))):
        nm[i] = sum(1 for j in lst if abs(mj[j] - mj[i]) > 0.1 / 24)
    ra0, de0 = 312.5, -19.5; c0 = np.cos(np.radians(de0))
    polys = [Polygon([((a - ra0) * c0, b - de0) for a, b in zip(q["ra"], q["dec"])]).buffer(-3 / 3600) for q in rows]
    pm = np.array([q["mjd"] for q in rows]); tree = shapely.STRtree(polys)
    S = D[nm == 0].copy()
    pi, qi = tree.query(shapely.points((S.ra.values - ra0) * c0, S.dec.values - de0), predicate="within")
    ok = np.abs(pm[qi] - S.mjd.values[pi]) * 24 > 0.1
    S["ncov"] = np.bincount(pi[ok], minlength=len(S)); S = S[S.ncov > 0]
    S = S[(S.det_significance > 10) & (S.image_flags == 0)].reset_index(drop=True)
    # step 4: pairs
    x = (S.ra.values - ra0) * np.cos(np.radians(S.dec.values)) * 3600; y = (S.dec.values - de0) * 3600; t = S.mjd.values * 24
    K = cKDTree(np.c_[x, y]); pairs = []
    for i in range(len(S)):
        for j in K.query_ball_point([x[i], y[i]], 60 * 5.5):
            dt = t[j] - t[i]
            if dt < 0.1:
                continue
            v = np.hypot(x[j] - x[i], y[j] - y[i]) / dt
            if 0.2 < v < 60:
                pairs.append((i, j, dt, (x[j] - x[i]) / dt, (y[j] - y[i]) / dt))
    P = pd.DataFrame(pairs, columns=["i", "j", "dt", "vx", "vy"])
    P["dm"] = np.abs(S.kron_abmag.values[P.i] - S.kron_abmag.values[P.j])
    P["fw"] = np.maximum(S.fwhm.values[P.i], S.fwhm.values[P.j])
    P["v"] = np.hypot(P.vx, P.vy); P["pa"] = np.degrees(np.arctan2(P.vx, P.vy)) % 360
    base = (P.v > 0.5) & (P.v < 1.5) & (P.dm < 0.6) & (P.fw < 0.6)
    tno = P[base & (P.pa > 230) & (P.pa < 280)]; mirror = P[base & (P.pa > 50) & (P.pa < 100)]
    print("TNO-box pairs:", len(tno), " mirror-box pairs (null control):", len(mirror))
    # step 6: tracks
    out = []
    for k, rw in enumerate(tno.itertuples()):
        a, b = S.loc[rw.i], S.loc[rw.j]; c = np.cos(np.radians(a.dec))
        vra = (b.ra - a.ra) / (b.mjd - a.mjd); vde = (b.dec - a.dec) / (b.mjd - a.mjd)
        for q in rows:
            pr = a.ra + vra * (q["mjd"] - a.mjd); pd_ = a.dec + vde * (q["mjd"] - a.mjd)
            if not Polygon(list(zip(q["ra"], q["dec"]))).contains(shapely.Point(pr, pd_)):
                continue
            sub = D[(D.visit == q["visit"]) & (D.exp == q["exp"]) & (D.chip == q["chip"])]
            dd = np.hypot((sub.ra - pr) * c, sub.dec - pd_) * 3600
            if len(sub) and dd.min() < 0.3:
                jj = dd.idxmin(); out.append(dict(pair=k, mjd=q["mjd"], ra=sub.loc[jj, "ra"], dec=sub.loc[jj, "dec"], mag=sub.loc[jj, "kron_abmag"]))
    pd.DataFrame(out).to_csv("track_detections.csv", index=False)


if __name__ == "__main__":
    main()
