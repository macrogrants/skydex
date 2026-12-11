"""Task 8a: which Roman prism/grism exposures cover a list of positions.
usage (from the project root):  spec_coverage.py <cands.csv> <out.csv> [--window 30]
  cands.csv : columns id,ra,dec and optionally a detection date in a column named date / first_det / det_date (ISO, may be partial
              like 2026-11; empty = no date, then only the any-date counts are filled)
  out.csv   : one row per (candidate, dispersed detector-exposure) whose detector footprint contains the position
  <out>_summary.csv : one row per candidate
Three local tables are combined (no per-candidate archive query; build them once with the scripts named):
 (A) work/transients2/spec/mast_caom_dispersed_regions.json  (spec_caom_dump.py): every MAST CAOM row of obs_collection ROMAN with
     filters PRISM or GRISM, with its detector footprint polygon.  Includes exposures held only as Level-1 uncal at MAST.
 (B) work/transients2/spec/dispersed_index.csv  (spec_build_index.py): every dispersed exposure with Level-2 products in the public
     bucket (CAOM lacks ~4300 of those detector-exposures: programs 1012, 1015, 1061, 1084 and parts of 1013/1016/1028/1033/1034/1042);
     footprints predicted from one detector WCS per exposure and a rigid 18-detector template, so every (B)-only hit is confirmed with
     the detector's own _wcs.asdf (position must fall on pixels 0..4087).
 (C) work/transients2/spec/extra_l1_dispersed.csv  (spec_probe_1062.py): program-1062 prism exposures that exist at MAST as Level-1
     files but are absent from CAOM (the 2026-09-29 visits), found by probing product names; footprints of the same-pointing imaging.
For hits with a _wcs.asdf in the bucket (or a same-pointing imaging WCS) the undispersed detector pixel of the position is given.
trace_on_det (prism only): from the star calibrations of spec_t03_cal.py (WFI01, WFI10; program 1062) and spec_hf_extract.py (WFI05;
programs 1042/1028) the 0.75-1.80 um prism trace runs along detector y, 190 px long, red end at lower y.  Its offset from the
undispersed pixel depends on the detector (dx +23..+31, -25, +60 px and red end at dy -53..-70, -65, -100 px on WFI01, WFI10, WFI05).
The column uses the envelope of those three (dx -45..+95, dy -110..+150, in work/transients2/spec/trace_model.json): True when
50 < x < 3985 and 115 < y < 3930.  A False near those limits means "partly or possibly off the detector" (for T03 on WFI10, x = 4062,
the explicit calibration shows the trace is on the detector).  The grism geometry was not calibrated (column empty).
Read-only and anonymous; archive queries are logged in work/transients2/spec/queries_mast.log."""
import sys, os, json, re, io, time, hashlib, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
W = "work/transients2/spec"; os.makedirs(W + "/mast_cache", exist_ok=True)
UA = {"User-Agent": "python-requests"}; B = "https://stpubdata.s3.amazonaws.com/"
DISP = ("PRISM", "GRISM")

def mast_position(ra, dec, radius=0.004):
    req = {"service": "Mast.Caom.Filtered.Position", "format": "json", "pagesize": 50000, "page": 1,
           "params": {"columns": "obs_collection,obs_id,instrument_name,filters,t_min,t_max,t_exptime,calib_level,dataproduct_type,proposal_id,dataRights,dataURL,s_region,s_ra,s_dec",
                      "position": "%.6f, %.6f, %.5f" % (ra, dec, radius),
                      "filters": [{"paramName": "obs_collection", "values": ["ROMAN"]}]}}
    key = hashlib.md5(json.dumps(req, sort_keys=True).encode()).hexdigest(); cf = "%s/mast_cache/%s.json" % (W, key)
    if os.path.exists(cf): return json.load(open(cf))
    j = {}
    for attempt in range(4):
        try:
            for poll in range(20):
                r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, headers=UA, timeout=500); j = r.json()
                if j.get("status") != "EXECUTING": break
                time.sleep(5)
        except Exception as e:
            j = {"status": "EXC " + repr(e)[:100]}
        if j.get("status") == "COMPLETE": break
        time.sleep(10)
    with open(W + "/queries_mast.log", "a") as fh:
        fh.write("%s  Mast.Caom.Filtered.Position ROMAN  %.6f %.6f r=%.4f  status=%s rows=%d\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), ra, dec, radius, j.get("status"), len(j.get("data", []))))
    if j.get("status") != "COMPLETE": raise RuntimeError("MAST query failed: %s" % j.get("status"))
    json.dump(j["data"], open(cf, "w")); return j["data"]

def in_polygon(ra, dec, s_region):
    """point-in-polygon in the tangent plane at the point; s_region 'POLYGON [ICRS] ra1 dec1 ra2 dec2 ...' (several polygons allowed)"""
    if not s_region: return None
    ok = False
    for part in re.split(r"POLYGON", s_region.upper()):
        v = [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", part)]
        if len(v) < 6: continue
        v = np.array(v).reshape(-1, 2); a0, d0 = np.radians(ra), np.radians(dec); a, d = np.radians(v[:, 0]), np.radians(v[:, 1])
        c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
        x = np.cos(d) * np.sin(a - a0) / c; y = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c
        ins = False; n = len(x)
        for i in range(n):
            j = (i + 1) % n
            if (y[i] > 0) != (y[j] > 0) and 0 < (x[j] - x[i]) * (0 - y[i]) / (y[j] - y[i]) + x[i]: ins = not ins
        ok |= ins
    return ok

def parse_date(s):
    from astropy.time import Time
    if not isinstance(s, str) or not s.strip(): return np.nan
    s = s.strip()
    if re.fullmatch(r"\d{4}-\d{2}", s): s += "-15"
    try: return Time(s[:10]).mjd
    except Exception: return np.nan

_keys = None
def bucket_has(name):
    """which L2 products of this detector-exposure exist in the public bucket (from the cached listing)"""
    global _keys
    if _keys is None:
        _keys = {}
        for l in open("data/index/keys.tsv"):
            k = l.split("\t", 1)[0]
            if ("prism_" in k or "grism_" in k) and "/L2/" in k:
                b = k.rsplit("/", 1)[1]; m = re.match(r"(r\d{19}_\d{4}_wfi\d\d_(?:prism|grism))_(cal|wcs)\.asdf", b)
                if m: _keys.setdefault(m.group(1), {})[m.group(2)] = k
    return _keys.get(name, {})

_wk = None
def imaging_wcs_key(exp, det):
    """bucket key of the _wcs.asdf of an imaging detector-exposure (any filter)"""
    global _wk
    if _wk is None:
        _wk = {}
        for l in open("data/index/keys.tsv"):
            k = l.split("\t", 1)[0]
            if k.endswith("_wcs.asdf") and "/1062/L2/" in k:
                b = k.rsplit("/", 1)[1]; _wk[b[:31]] = k          # r<19>_<4>_wfiNN
    return _wk.get("%s_wfi%02d" % (exp, det))

SAME1062 = {}
if os.path.exists(W + "/extra_l1_dispersed.csv"):
    _e = pd.read_csv(W + "/extra_l1_dispersed.csv"); SAME1062 = {a[:25]: b for a, b in zip(_e.exposure, _e.same_pointing_imaging_exposure)}
_wcs_cache = {}
def pixel_from_wcs(key, ra, dec):
    import asdf
    if key in _wcs_cache:
        try:
            x, y = _wcs_cache[key].invert(ra, dec); return float(x), float(y)
        except Exception: return np.nan, np.nan
    try:
        r = requests.get(B + key, headers=UA, timeout=120); r.raise_for_status()
        with asdf.open(io.BytesIO(r.content)) as af:
            w = af["roman"]["wcs_l2"]; _wcs_cache[key] = w; x, y = w.invert(ra, dec); return float(x), float(y)
    except Exception as e:
        return np.nan, np.nan

def load_tables():
    from astropy.time import Time
    T = []
    J = json.load(open(W + "/mast_caom_dispersed_regions.json"))
    A = pd.DataFrame(J); A = A.rename(columns={"obs_id": "exposure"}); A["mjd"] = A.t_min.astype(float); A["exptime_s"] = A.t_exptime.astype(float)
    A["element"] = A.filters.str.upper(); A["src"] = "MAST CAOM"; A["calib_level_mast"] = A.calib_level; A["same_img"] = ""
    T.append(A[["exposure", "element", "mjd", "exptime_s", "s_region", "src", "calib_level_mast", "same_img"]])
    if os.path.exists(W + "/dispersed_index.csv"):
        Bx = pd.read_csv(W + "/dispersed_index.csv"); Bx = Bx[~Bx.exposure.isin(set(A.exposure))].copy()
        Bx["mjd"] = Time(list(Bx.start_utc)).mjd if len(Bx) else []; Bx["s_region"] = Bx.s_region_pred; Bx["src"] = "bucket index (not in CAOM)"; Bx["calib_level_mast"] = ""; Bx["same_img"] = ""
        T.append(Bx[["exposure", "element", "mjd", "exptime_s", "s_region", "src", "calib_level_mast", "same_img"]])
    else: print("WARNING: dispersed_index.csv missing - bucket exposures absent from CAOM are not searched")
    if os.path.exists(W + "/extra_l1_dispersed.csv"):
        Cx = pd.read_csv(W + "/extra_l1_dispersed.csv"); seen = set(pd.concat(T).exposure); Cx = Cx[~Cx.exposure.isin(seen)].copy()
        Cx["mjd"] = Time(list(Cx.start_utc)).mjd; Cx["src"] = "name probe at MAST (not in CAOM)"; Cx["calib_level_mast"] = 1; Cx["same_img"] = Cx.same_pointing_imaging_exposure
        T.append(Cx[["exposure", "element", "mjd", "exptime_s", "s_region", "src", "calib_level_mast", "same_img"]])
    T = pd.concat(T, ignore_index=True)
    P = [np.array(re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", str(x).upper().split("POLYGON")[-1]), float).reshape(-1, 2) for x in T.s_region]
    T["ra_c"] = [np.degrees(np.arctan2(np.sin(np.radians(p[:, 0])).mean(), np.cos(np.radians(p[:, 0])).mean())) % 360 if len(p) else np.nan for p in P]; T["dec_c"] = [p[:, 1].mean() if len(p) else np.nan for p in P]
    return T

def main():
    from astropy.time import Time
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; window = 30.0
    if "--window" in sys.argv: window = float(sys.argv[sys.argv.index("--window") + 1]); args = [a for a in args if a != sys.argv[sys.argv.index("--window") + 1]]
    cands = pd.read_csv(args[0], dtype={"id": str}); out = args[1]
    dcol = next((c for c in ("date", "det_date", "first_det") if c in cands.columns), None)
    T = load_tables(); print("dispersed detector-exposures searched: %d (%s)" % (len(T), T.src.value_counts().to_dict()), flush=True)
    rows = []; summ = []
    for c in cands.itertuples():
        mjd0 = parse_date(getattr(c, dcol)) if dcol else np.nan
        sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(c.dec)) * np.sin(np.radians(T.dec_c)) + np.cos(np.radians(c.dec)) * np.cos(np.radians(T.dec_c)) * np.cos(np.radians(T.ra_c - c.ra)), -1, 1)))
        near = T[sep < 0.11]; hits = []
        for d in near.itertuples():
            name = d.exposure; m = re.match(r"r(\d{5})\d{14}_\d{4}_wfi(\d\d)_", name); has = bucket_has(name); x = y = np.nan
            ins = in_polygon(c.ra, c.dec, d.s_region)
            if d.src.startswith("bucket"):                 # predicted footprint: decide with the detector's own WCS
                if "wcs" not in has: continue
                x, y = pixel_from_wcs(has["wcs"], c.ra, c.dec)
                if not (np.isfinite(x) and -0.5 <= x <= 4087.5 and -0.5 <= y <= 4087.5): continue
                ins = True
            else:
                if not ins: continue
                if "wcs" in has: x, y = pixel_from_wcs(has["wcs"], c.ra, c.dec)
                else:
                    simg = d.same_img
                    if not simg and name[1:6] == "01062":   # program 1062: imaging exposures of the same visit share the pointing
                        simg = SAME1062.get(name[:25])
                    k = imaging_wcs_key(simg, int(m.group(2))) if simg else None
                    if k: x, y = pixel_from_wcs(k, c.ra, c.dec)
            on = ""
            if "PRISM" in d.element and np.isfinite(x): on = bool(50 < x < 3985 and 115 < y < 3930)
            hits.append(dict(id=c.id, ra=c.ra, dec=c.dec, program=int(m.group(1)), exposure=name, detector="WFI" + m.group(2), element=d.element, start_utc=Time(d.mjd, format="mjd").isot[:19], mjd=round(d.mjd, 5),
                             exptime_s=round(float(d.exptime_s), 1), days_from_detection=round(d.mjd - mjd0, 2) if np.isfinite(mjd0) else np.nan, in_bucket_cal="cal" in has, in_bucket_wcs="wcs" in has,
                             calib_level_mast=d.calib_level_mast, x_undispersed=round(x, 1) if np.isfinite(x) else np.nan, y_undispersed=round(y, 1) if np.isfinite(y) else np.nan, trace_on_det=on, source=d.src,
                             products="bucket L2 cal" if "cal" in has else ("MAST Level-%s only" % d.calib_level_mast)))
        h = pd.DataFrame(hits); rows.append(h)
        def cnt(el, within):
            if not len(h): return 0, 0.0, "", ""
            s = h[h.element.str.contains(el)]
            if within: s = s[np.abs(s.days_from_detection) <= window]
            return len(s), float(pd.to_numeric(s.exptime_s, errors="coerce").sum()), " ".join(sorted(set(s.start_utc.str[:10]))), " ".join(sorted(set(s.detector)))
        r = dict(id=c.id, ra=c.ra, dec=c.dec, detection_date=getattr(c, dcol) if dcol else "")
        for el in ("PRISM", "GRISM"):
            for within, tag in ((True, "%dd" % window), (False, "any")):
                n, t, dates, dets = cnt(el, within)
                r["n_%s_%s" % (el.lower(), tag)] = n; r["exp_s_%s_%s" % (el.lower(), tag)] = round(t); r["dates_%s_%s" % (el.lower(), tag)] = dates
                if not within: r["dets_%s" % el.lower()] = dets
        r["n_prism_trace_on_det"] = int((h.trace_on_det == True).sum()) if len(h) else 0
        r["n_in_bucket_L2"] = int(h.in_bucket_cal.sum()) if len(h) else 0; r["n_mast_only"] = int((~h.in_bucket_cal).sum()) if len(h) else 0
        r["programs"] = " ".join(map(str, sorted(set(h.program)))) if len(h) else ""
        summ.append(r); print("%-14s dispersed detector-exposures containing the position: %d" % (c.id, len(h)), flush=True)
    R = pd.concat([x for x in rows if len(x)], ignore_index=True) if any(len(x) for x in rows) else pd.DataFrame()
    R.to_csv(out, index=False); S = pd.DataFrame(summ); S.to_csv(out.replace(".csv", "_summary.csv"), index=False)
    pd.set_option("display.width", 330); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 44)
    print(S.drop(columns=["ra", "dec"]).to_string(index=False))

if __name__ == "__main__":
    main()
