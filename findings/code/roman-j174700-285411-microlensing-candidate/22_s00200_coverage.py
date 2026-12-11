"""Every Roman exposure (any program in the public bucket index) that covers a sky position.
Step 1 (done by the transients agent's script, reused unchanged):
    code/transients/27_skycell_coverage.py <ra> <dec> 1054 <L3 asn key list> work/bulge/s00200/skycell
    -> the L3 sky cells that contain the position and every L3 association (all programs) on those cells.
Step 2 (this script): read the member exposure/detector lists of those associations, fetch the per-exposure L4
    catalogue of each member (compact npz, as 01_fetch.py), and test whether the position lies on the detector:
    inside the s_region polygon AND at a pixel position (local linear fit ra,dec -> x,y to catalogue sources within
    60") at least EDGE px from the detector edge.
Programs that have L2 images but no L3 products in data/index/keys.tsv cannot be tested this way; they are listed with
the distance of their first pointing (data/index/wcs_first) from the position.
Usage: 22_s00200_coverage.py [ra dec id]     Output: work/bulge/s00200/coverage_<id>.csv"""
import os, sys, json, glob, importlib, warnings, numpy as np, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
warnings.simplefilter("ignore")
RA0, DEC0, TID = (float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (266.753121, -28.903165, "S00200")
OUT = os.path.join(WORK, "s00200"); EDGE = 25
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
F01 = importlib.import_module("01_fetch")
C0 = np.cos(np.radians(DEC0))


def members():
    K = pd.read_csv(os.path.join(OUT, "skycell_keys.csv"))
    K = K[K.key.str.endswith("_asn.json")]

    def get(k):
        j = requests.get(B + k, headers=UA, timeout=60).json()
        return [(k, m["expname"]) for p in j["products"] for m in p["members"]]
    with ThreadPoolExecutor(4) as ex:
        R = [x for l in ex.map(get, K.key) for x in l]
    M = pd.DataFrame(R, columns=["asn", "expname"]).drop_duplicates("expname")
    M["program"] = M.asn.str.split("/").str[2]
    s = M.expname.str.replace("_cal.asdf", "").str.split("_")
    M["exp"] = s.str[0] + "_" + s.str[1]; M["det"] = s.str[2]; M["filt"] = s.str[3].str.upper()
    return M


def tangent(ra, dec):
    return (np.asarray(ra) - RA0) * C0 * 3600, (np.asarray(dec) - DEC0) * 3600


def check(r):
    p = os.path.join(CAT, r.filt.lower(), f"{r.exp}_{r.det}_{r.filt.lower()}.npz")
    if not os.path.exists(p):
        return dict(inside=False, note="catalogue missing")
    z = np.load(p)
    nums = [float(v) for v in str(z["s_region"]).replace("POLYGON", "").replace("ICRS", "").split()]
    px, py = tangent(nums[0::2], nums[1::2])
    # signed distance to the polygon edges (convex quadrilateral): positive inside
    n = len(px); d = []
    for i in range(n):
        x1, y1, x2, y2 = px[i], py[i], px[(i + 1) % n], py[(i + 1) % n]
        d.append((x1 * y2 - x2 * y1) / np.hypot(x2 - x1, y2 - y1))      # cross product of edge with the vector to the origin
    d = np.array(d); margin = float(min(d) if d.sum() > 0 else min(-d))
    xi, eta = tangent(z["ra_psf"], z["dec_psf"])
    near = np.nonzero(np.hypot(xi, eta) < 60)[0]
    out = dict(margin_arcsec=round(margin, 1), nnear=len(near), t_start=str(z["t_start"]), t_end=str(z["t_end"]))
    if len(near) < 20:
        return dict(out, inside=False, note="fewer than 20 catalogue sources within 60 arcsec")
    A = np.c_[np.ones(len(near)), xi[near], eta[near]]
    cx = np.linalg.lstsq(A, z["x_psf"][near].astype(float), rcond=None)[0]; cy = np.linalg.lstsq(A, z["y_psf"][near].astype(float), rcond=None)[0]
    x, y = float(cx[0]), float(cy[0])
    dn = np.hypot(xi, eta)
    return dict(out, x=round(x, 2), y=round(y, 2), inside=bool(margin > 0 and EDGE < x < 4088 - EDGE and EDGE < y < 4088 - EDGE),
                edge_px=round(min(x, y, 4088 - x, 4088 - y), 1), cat_sep_arcsec=round(float(dn.min()), 3), note="")


if __name__ == "__main__":
    M = members()
    print(f"{len(M)} member exposure-detectors in {M.asn.nunique()} L3 associations on the sky cells containing the position; programs: {sorted(M.program.unique())}")
    for filt, g in M.groupby("filt"):
        F01.FILT = filt
        jobs = [(r.exp, r.det) for r in g.itertuples()]
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(F01.one, jobs))
        print(filt, len(jobs), "catalogues;", sum(s == "ok" for _, _, s in res), "fetched,", sum(s == "skip" for _, _, s in res), "already present,", sum(s.startswith("ERR") for _, _, s in res), "errors", flush=True)
    R = pd.DataFrame([dict(exp=r.exp, det=r.det, filt=r.filt, program=r.program, **check(r)) for r in M.itertuples()])
    from astropy.time import Time
    ok = R.t_start.notna()
    R.loc[ok, "mjd"] = (Time(list(R.t_start[ok])).mjd + Time(list(R.t_end[ok])).mjd) / 2
    R = R.sort_values(["mjd", "det"]).reset_index(drop=True)
    R.to_csv(os.path.join(OUT, f"coverage_{TID}.csv"), index=False)
    C = R[R.inside].copy(); C["date"] = Time(C.mjd.values, format="mjd").strftime("%Y-%m-%d")
    print(f"{len(C)} exposure-detectors contain the position (>= {EDGE} px from the edge); {len(R)-len(C)} members do not")
    print(C.groupby(["filt", "date"]).agg(n=("exp", "size"), dets=("det", lambda v: ",".join(sorted(set(v)))), min_edge_px=("edge_px", "min")).to_string())
    # programs without L3 products
    keys = {}
    for f in glob.glob(os.path.join(ROOT, "data/index/wcs_first/*_wcs.asdf")):
        keys[os.path.basename(f)[1:6]] = f
    l3 = set(l.split("/")[2] for l in open(os.path.join(TMP, "l3_asn_keys.tsv")))
    print("programs in the index with L3 products (tested through the sky cells):", len(l3))
    import asdf
    rows = []
    for prog, f in sorted(keys.items()):
        p4 = prog[1:] if prog.startswith("0") else prog
        try:
            with asdf.open(f) as af:
                t = af.tree
                w = t.get("wcsinfo") or t.get("roman", {}).get("meta", {}).get("wcsinfo") or {}
                ra, dec = float(w.get("ra_ref", np.nan)), float(w.get("dec_ref", np.nan))
        except Exception as e:
            ra = dec = np.nan
        rows.append(dict(program=p4, has_L3=p4 in l3, first_ra=ra, first_dec=dec, sep_deg=float(np.hypot((ra - RA0) * C0, dec - DEC0)) if np.isfinite(ra) else np.nan))
    P = pd.DataFrame(rows); P.to_csv(os.path.join(OUT, "programs_first_pointing.csv"), index=False)
    print(P[~P.has_L3].round(3).to_string(index=False))
    print("programs whose first pointing is within 3 deg of the position:", P[P.sep_deg < 3].program.tolist())
