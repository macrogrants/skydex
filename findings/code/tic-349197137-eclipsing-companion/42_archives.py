"""Step 42 (added in sector-103 post-processing): earlier detections in ground archives at the TESS period.
For each star: ASAS-SN Sky Patrol V3 (cone 20 arcsec, nearest star, g and V light curves), SuperWASP DR1 public archive
(wasp.cerit-sc.cz, cone 20 arcsec, every object), KELT (NASA Exoplanet Archive kelttimeseries inventory, 30 arcsec box; light curve
fetched when the archive serves it). For each light curve: robust clipping, per-camera/field median normalisation, then (1) box depth at
the TESS ephemeris (width T14) with its error and the ephemeris uncertainty propagated to the median epoch, and (2) the strongest box
signal-to-noise within +-0.2 per cent of P over all phases (so a period match without a phase match is also seen), calibrated against
the same scan (coarser grid) at 40 random trial periods in 0.6-9 d. Positive control: WASP-4 b (P 1.33823 d, 2.4 per cent), same code.
A failed lookup is recorded as an error, never as no detection.
Usage: 42_archives.py <tic> <ra> <dec> <P> <T0_btjd> <P_err> <T0_err> <T14_d> <depth> out.json"""
import sys, io, re, json, numpy as np, requests
UA = {"User-Agent": "skydex-client"}; S = requests.Session(); S.headers.update(UA)
def get(u, **k):
    for i in range(3):
        try:
            r = S.get(u, timeout=120, **k)
            if r.status_code == 200: return r
        except Exception: pass
    return None
def norm(t, m, grp):
    t, m, grp = map(np.asarray, (t, m, grp)); ok = np.isfinite(t) & np.isfinite(m); t, m, grp = t[ok], m[ok], grp[ok]
    f = np.empty(len(m))
    for g in np.unique(grp):
        k = grp == g; f[k] = 10 ** (-0.4 * (m[k] - np.median(m[k])))
    med = np.median(f); mad = 1.4826 * np.median(np.abs(f - med)); keep = np.abs(f - med) < 5 * mad
    return t[keep], f[keep] / np.median(f[keep])
def box_at(t, f, P, T0, T14):
    ph = ((t - T0 + 0.5 * P) % P) - 0.5 * P; i = np.abs(ph) < 0.5 * T14; o = ~i
    if i.sum() < 3: return None
    d = np.median(f[o]) - np.mean(f[i]); e = 1.4826 * np.median(np.abs(f[o] - np.median(f[o]))) / np.sqrt(i.sum())
    return dict(n_in=int(i.sum()), depth=float(d), err=float(e), snr=float(d / e))
def scan(t, f, P, T14, nph=200, npr=41):
    sig = 1.4826 * np.median(np.abs(f - np.median(f))); best = 0.0
    for p in P * (1 + np.linspace(-0.002, 0.002, npr)):
        ph = (t / p) % 1.0; w = T14 / p
        for c in np.linspace(0, 1, nph, endpoint=False):
            dd = np.abs(((ph - c + 0.5) % 1.0) - 0.5) < 0.5 * w; n = dd.sum()
            if n >= 3: best = max(best, (1 - np.mean(f[dd])) / (sig / np.sqrt(n)))
    return float(best)
def analyse(t, f, P, T0, T14, Perr, T0err, rng):
    o = dict(n=int(len(t)), span=[float(t.min()), float(t.max())], rms=float(np.std(f)))
    o["at_tess_ephemeris"] = box_at(t, f, P, T0, T14)
    ep = np.median((t - T0) / P); o["ephemeris_sigma_d_at_median_epoch"] = float(np.hypot(T0err, abs(ep) * Perr))
    o["scan_snr_near_P"] = scan(t, f, P, T14)
    nulls = [scan(t, f, p, T14 * (p / P) ** (1 / 3), 100, 11) for p in rng.uniform(0.6, 9.0, 40)]
    o["scan_null_95"] = float(np.percentile(nulls, 95)); o["scan_null_max"] = float(np.max(nulls)); o["scan_p"] = float(np.mean(np.array(nulls) >= o["scan_snr_near_P"]))
    return o
def asassn(ra, dec):
    r = get("https://asassn-v3.ifa.hawaii.edu/v3/stars/cone", params=dict(ra=ra, dec=dec, r=20))
    if r is None: return dict(status="error", detail="cone failed")
    rows = r.json().get("rows", [])
    if not rows: return dict(status="no_star", detail="no ASAS-SN V3 star within 20 arcsec")
    s = min(rows, key=lambda x: x["sep_arcsec"])
    lc = get("https://asassn-v3.ifa.hawaii.edu/v3/stars/%d/lc" % s["star_id"], params=dict(aperture="default", band="all", cols="lean", exclude_quality=0, format="csv", rows="all"))
    if lc is None: return dict(status="error", detail="lc failed", star=s)
    L = [l for l in lc.text.splitlines() if l and not l.startswith("#")]; h = L[0].split(","); D = [dict(zip(h, l.split(","))) for l in L[1:]]
    D = [d for d in D if d.get("detected") == "1" and float(d["mag_err"]) < 0.5]
    out = dict(status="ok", star=s, bands={})
    for b in ("g", "V"):
        x = [d for d in D if d["band"] == b]
        if len(x) < 50: continue
        out["bands"][b] = (np.array([float(d["bjd"]) - 2457000 for d in x]), np.array([float(d["mag"]) for d in x]), np.array([d["camera"] for d in x]))
    return out
def wasp(ra, dec):
    r = get("https://wasp.cerit-sc.cz/search", params=dict(objid="", ra=ra, dec=dec, radius=20, radiusUnit="sec", limit=10))
    if r is None: return dict(status="error", detail="search failed")
    objs = sorted(set(re.findall(r"/csv\?object=([^\"]+)\"", r.text)))
    if not objs: return dict(status="no_star", detail="no SuperWASP object within 20 arcsec")
    out = dict(status="ok", objects={})
    for ob in objs:
        c = get("https://wasp.cerit-sc.cz/csv?object=" + ob)
        if c is None: out["objects"][ob] = "error"; continue
        a = np.genfromtxt(io.StringIO(c.text), delimiter=",", skip_header=1)
        if a.ndim != 2 or len(a) < 50: out["objects"][ob] = "too few points"; continue
        k = a[:, 3] < 0.1; out["objects"][ob] = (a[k, 0] - 2457000, a[k, 2], a[k, 1].astype(int))
    return out
def kelt(ra, dec):
    q = "select kelt_sourceid,kelt_field,kelt_orientation,proc_type,ra,dec,kelt_mag,npts,bjdstart,bjdstop from kelttimeseries where dec between %f and %f and ra between %f and %f" % (dec - 30 / 3600, dec + 30 / 3600, ra - 30 / 3600 / np.cos(np.radians(dec)), ra + 30 / 3600 / np.cos(np.radians(dec)))
    r = get("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", params=dict(query=q, format="csv"))
    if r is None: return dict(status="error", detail="TAP failed")
    L = r.text.strip().splitlines()
    return dict(status="ok" if len(L) > 1 else "no_star", rows=L[1:])
def run(tic, ra, dec, P, T0, Perr, T0err, T14, dep):
    rng = np.random.default_rng(3); res = dict(tic=tic, ra=ra, dec=dec, P=P, T0=T0, T14=T14, depth=dep)
    a = asassn(ra, dec); res["asassn_v3"] = {k: v for k, v in a.items() if k != "bands"}
    for b, (t, m, g) in a.get("bands", {}).items():
        tt, ff = norm(t, m, g); res["asassn_v3"]["band_" + b] = analyse(tt, ff, P, T0, T14, Perr, T0err, rng)
    w = wasp(ra, dec); res["superwasp"] = dict(status=w["status"], detail=w.get("detail", ""), objects={})
    for ob, v in w.get("objects", {}).items():
        if isinstance(v, str): res["superwasp"]["objects"][ob] = v; continue
        tt, ff = norm(*v); res["superwasp"]["objects"][ob] = analyse(tt, ff, P, T0, T14, Perr, T0err, rng)
    res["kelt"] = kelt(ra, dec)
    return res
if __name__ == "__main__":
    a = sys.argv; out = dict(control_wasp4=None, control_kelt=kelt(314.25401, 23.67482))
    ctrl = run("WASP-4", 353.56283, -42.06178, 1.33823147, 2455804.515752 - 2457000 + 0, 1e-7, 0.0005, 0.0896, 0.024)
    out["control_wasp4"] = ctrl
    out["target"] = run(a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5]), float(a[6]), float(a[7]), float(a[8]), float(a[9]))
    json.dump(out, open(a[10], "w"), indent=1, default=float); print(json.dumps(out, default=float)[:3000])
