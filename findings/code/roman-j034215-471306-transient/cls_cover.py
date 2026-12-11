"""Which Roman imaging detector-exposures (any program) contain a sky position, with the pixel position on each.
Method (no per-program footprint table needed):
  1. release-wide visit index (first/last exposure of each visit, detector 01 wcsinfo) -> visits pointed within 1.3 deg;
  2. for every exposure of those visits the detector-01 _wcs.asdf (51 KB; local copy if one exists) gives ra_ref/dec_ref/roll_ref;
  3. a focal-plane template (18 detector polygons relative to detector 01's reference point and roll, built from one exposure of
     program 1062 whose 18 wcs files are local) predicts which detector holds the position;
  4. that detector's own _wcs.asdf gives the exact pixel position (gwcs inverse) and the exposure times.
The template is only used to pick the detector; step 4 is exact.  Template accuracy is printed by the self-test
(python cls_cover.py --selftest): predicted versus true corners for exposures at other rolls/programs.
Library use:  plan = cover(cands_df)   -> DataFrame id, prog, visit, exp, det, filt, mjd, start, exptime, x, y, key"""
import os, re, io, sys, json, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
import asdf
from astropy.time import Time
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
WCS_LOCAL = ["work/transients/wcs/%s/%s", "work/transients2/wcs/%s/%s", "work/transients2/cls/wcs/%s/%s"]
WCS_CACHE = "work/transients2/cls/wcs/%s/%s"
ARC = 3600.0
_sess = requests.Session(); _sess.headers.update(UA)

def tan_project(ra, dec, ra0, dec0):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    return np.degrees(np.cos(dec) * np.sin(ra - a0) / c) * ARC, np.degrees((np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c) * ARC

def wcs_path(prog, name, fetch=True):
    """local path of <name>_wcs.asdf (name = r..._NNNN_wfiDD_filt), downloading into the cls cache if needed"""
    f = name + "_wcs.asdf"
    for p in WCS_LOCAL:
        if os.path.exists(p % (prog, f)) and os.path.getsize(p % (prog, f)) > 0: return p % (prog, f)
    if not fetch: return None
    dest = WCS_CACHE % (prog, f); os.makedirs(os.path.dirname(dest), exist_ok=True)
    for k in range(4):
        try:
            r = _sess.get(B + "roman/public/%s/L2/%s" % (prog, f), timeout=120); r.raise_for_status()
            open(dest + ".part", "wb").write(r.content); os.replace(dest + ".part", dest); return dest
        except Exception as e: err = e
    raise err

def wcs_info(prog, name):
    """wcsinfo + times of one detector-exposure; small json cache next to the wcs cache"""
    cj = "work/transients2/cls/wcsinfo/%s/%s.json" % (prog, name)
    if os.path.exists(cj): return json.load(open(cj))
    with asdf.open(wcs_path(prog, name)) as af:
        m = af["roman"]["meta"]; w = m["wcsinfo"]; e = m["exposure"]
        t0 = Time(str(e["start_time"]), scale="utc"); t1 = Time(str(e["end_time"]), scale="utc")
        d = dict(ra_ref=float(w["ra_ref"]), dec_ref=float(w["dec_ref"]), roll_ref=float(w["roll_ref"]), s_region=str(w["s_region"]),
                 start=str(e["start_time"]), mjd=(t0.mjd + t1.mjd) / 2, exptime=float(e["effective_exposure_time"]), etype=str(e.get("type", "")))
    os.makedirs(os.path.dirname(cj), exist_ok=True); json.dump(d, open(cj, "w")); return d

def sky2pix(prog, name, ra, dec):
    with asdf.open(wcs_path(prog, name)) as af:
        w = af["roman"]["wcs_l2"]; x, y = w.invert(np.atleast_1d(ra), np.atleast_1d(dec))
    return np.atleast_1d(x).astype(float), np.atleast_1d(y).astype(float)

# ---------- focal-plane template
_T = None
def template():
    """dict det -> 4x2 corner offsets (arcsec) in the frame of detector 01's reference point, rotated so that roll_ref = 0"""
    global _T
    if _T is not None: return _T
    cj = "work/transients2/cls/fp_template.json"
    if os.path.exists(cj): _T = {int(k): np.array(v) for k, v in json.load(open(cj)).items()}; return _T
    exp = "r0106201001001005001_0001"; ref = wcs_info("1062", exp + "_wfi01_f158"); T = {}
    th = np.radians(ref["roll_ref"])
    for d in range(1, 19):
        w = wcs_info("1062", "%s_wfi%02d_f158" % (exp, d)); v = np.array(w["s_region"].replace("POLYGON ICRS", "").split(), float).reshape(-1, 2)
        xi, eta = tan_project(v[:, 0], v[:, 1], ref["ra_ref"], ref["dec_ref"])
        # rotate by -roll (position angle measured N through E): u along roll direction
        T[d] = np.c_[xi * np.cos(th) - eta * np.sin(th), xi * np.sin(th) + eta * np.cos(th)]
    os.makedirs(os.path.dirname(cj), exist_ok=True); json.dump({k: v.tolist() for k, v in T.items()}, open(cj, "w")); _T = T; return T

def predict(ra_ref, dec_ref, roll_ref):
    """predicted detector polygons (tangent-plane arcsec about ra_ref/dec_ref) for a detector-01 reference pointing"""
    th = np.radians(roll_ref); out = {}
    for d, uv in template().items():
        out[d] = np.c_[uv[:, 0] * np.cos(th) + uv[:, 1] * np.sin(th), -uv[:, 0] * np.sin(th) + uv[:, 1] * np.cos(th)]
    return out

def inside(px, py, poly, margin=0.0):
    c = poly.mean(0); ok = True
    for i in range(len(poly)):
        a = poly[i]; b = poly[(i + 1) % len(poly)]; n = np.array([-(b[1] - a[1]), b[0] - a[0]]); n = n / np.hypot(*n)
        if np.dot(c - a, n) < 0: n = -n
        ok &= ((px - a[0]) * n[0] + (py - a[1]) * n[1]) >= margin
    return ok

_K = None
def keys():
    """exposure list of the release from the wcs key listing: DataFrame prog, visit, exp, filt, dets(set)"""
    global _K
    if _K is None:
        rows = []
        for l in open("work/transients/followup/third/keys_wcs.tsv"):
            m = re.match(r"roman/public/(\d+)/L2/(r\d{19})_(\d{4})_wfi(\d\d)_(f\d{3})_wcs\.asdf", l)
            if m: rows.append((m.group(1), m.group(2), m.group(2) + "_" + m.group(3), m.group(5), int(m.group(4))))
        k = pd.DataFrame(rows, columns=["prog", "visit", "exp", "filt", "det"])
        _K = k.groupby(["prog", "visit", "exp", "filt"]).det.agg(lambda v: sorted(set(v))).reset_index()
    return _K

def cover(cands, edge=12, radius_deg=1.3, skip_types=("WFI_WFSC",), verbose=True):
    V = pd.read_csv("work/transients/followup/third/roman_visit_index.csv", dtype={"prog": str}); V = V[V.error.fillna("") == ""]
    V = V[V.filt.str.match(r"f\d{3}$") & ~V.exposure_type.isin(skip_types)]
    K = keys(); rows = []
    ra = cands.ra.values; dec = cands.dec.values
    # visits within radius of any candidate
    vis = set()
    for r in V.itertuples():
        d = np.hypot((ra - r.ra_ref) * np.cos(np.radians(dec)), dec - r.dec_ref)
        if (d < radius_deg).any(): vis.add(r.visit)
    E = K[K.visit.isin(vis)]
    if verbose: print("visits near the positions: %d ; exposures (name, filter): %d" % (len(vis), len(E)), flush=True)
    for n, e in enumerate(E.itertuples()):
        d0 = e.det[0]
        if d0 != 1: continue                      # (every exposure in the release has detector 01; guard only)
        try: w = wcs_info(e.prog, "%s_wfi01_%s" % (e.exp, e.filt))
        except Exception as ex: print("  WCS FAIL", e.exp, repr(ex)[:80]); continue
        if w["etype"] in skip_types: continue
        xi, eta = tan_project(ra, dec, w["ra_ref"], w["dec_ref"]); P = predict(w["ra_ref"], w["dec_ref"], w["roll_ref"])
        for i in range(len(cands)):
            if np.hypot(xi[i], eta[i]) > 0.9 * 3600: continue
            for d in e.det:
                if not inside(xi[i], eta[i], P[d], margin=-6.0): continue     # 6" tolerance on the template; exact test follows
                name = "%s_wfi%02d_%s" % (e.exp, d, e.filt)
                try:
                    x, y = sky2pix(e.prog, name, ra[i], dec[i]); wi = wcs_info(e.prog, name)
                except Exception as ex: print("  WCS FAIL", name, repr(ex)[:80]); continue
                if edge < x[0] < 4087 - edge and edge < y[0] < 4087 - edge:
                    rows.append(dict(id=cands.id.values[i], prog=e.prog, visit=e.visit, exp=e.exp, det=d, filt=e.filt, mjd=wi["mjd"], start=wi["start"], exptime=wi["exptime"],
                                     roll=wi["roll_ref"], x=x[0], y=y[0], key="roman/public/%s/L2/%s_cal.asdf" % (e.prog, name)))
        if verbose and n % 500 == 499: print("  %d / %d exposures, %d hits" % (n + 1, len(E), len(rows)), flush=True)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        # predicted versus true corners: program 1062 second epoch (other roll), programs 1084 and 1049 (local wcs)
        import glob
        tests = [("1062", "r0106202002001005001_0001", "f158"), ("1084", "r0108402001001001001_0001", "f184"), ("1084", "r0108413001001001004_0001", "f106"), ("1049", None, None)]
        for prog, exp, filt in tests:
            if exp is None:
                f = sorted(glob.glob("work/transients/wcs/1049/*_wfi01_*_wcs.asdf"))[-1]; b = os.path.basename(f); exp = b[:25]; filt = b.split("_")[3]
            ref = wcs_info(prog, "%s_wfi01_%s" % (exp, filt)); P = predict(ref["ra_ref"], ref["dec_ref"], ref["roll_ref"]); worst = 0
            for d in range(1, 19):
                w = wcs_info(prog, "%s_wfi%02d_%s" % (exp, d, filt)); v = np.array(w["s_region"].replace("POLYGON ICRS", "").split(), float).reshape(-1, 2)
                xi, eta = tan_project(v[:, 0], v[:, 1], ref["ra_ref"], ref["dec_ref"]); worst = max(worst, np.hypot(xi - P[d][:, 0], eta - P[d][:, 1]).max())
            print("template check %s %s %s roll %.1f : worst corner error %.2f arcsec" % (prog, exp, filt, ref["roll_ref"], worst))
    else:
        c = pd.read_csv(sys.argv[1], dtype={"id": str}); p = cover(c); p.to_csv(sys.argv[2], index=False); print(len(p), "detector-exposures")
