"""Amendment B5: rate of each survivor relative to Neptune from the displacement of its centroid between the first-half and second-half
S/N maps at Neptune's own rate (<ccd>_sn_bound0.npz). Known moons are the positive control and give the measurement error.
usage: python -I code/satellite/B8_halves.py <caldat> -> work/satellite/B8_<caldat>_halves.csv, B8_<caldat>.txt"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")          # one thread per process, set before numpy is imported
import sys, os, json, numpy as np, pandas as pd
night = sys.argv[1]; W = "work/satellite"; D = "%s/B4/%s" % (W, night); S = pd.read_csv("%s/B5_%s_survivors.csv" % (W, night)); out = open("%s/B8_%s.txt" % (W, night), "w"); man = pd.read_csv("%s/decam/%s/manifest.csv" % (W, night)) if os.path.exists("%s/decam/%s/manifest.csv" % (W, night)) else None
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
ESC = lambda s_deg: float(np.interp(s_deg, [0.1, 0.2, 0.4, 0.8, 1.2], [0.23, 0.16, 0.12, 0.08, 0.07]))
def centroid(a, x, y, h=9):
    """flux-weighted centroid of the positive S/N above 40% of the local peak, within +-h binned pixels of (x, y)"""
    y0, x0 = max(y - h, 0), max(x - h, 0); c = a[y0:y + h + 1, x0:x + h + 1].astype(np.float32); pk = float(np.nanmax(c))
    if not np.isfinite(pk) or pk <= 0: return np.nan, np.nan, pk
    # keep the connected region around the peak
    from scipy import ndimage
    lab, n = ndimage.label(c > 0.4 * pk); j = np.unravel_index(np.nanargmax(c), c.shape); m = lab == lab[j]; yy, xx = np.mgrid[:c.shape[0], :c.shape[1]]; w = np.where(m, c, 0)
    return x0 + (w * xx).sum() / w.sum(), y0 + (w * yy).sum() / w.sum(), pk
rows = []
for r in S.itertuples():
    f = "%s/%s_sn_bound0.npz" % (D, r.ccd)
    if not os.path.exists(f): continue
    z = np.load(f); m = json.load(open("%s/%s_meta.json" % (D, r.ccd))); A_ = np.array([[m["e1"][0], m["n1"][0]], [m["e1"][1], m["n1"][1]]]); dt = (m["mjd1"] - m["mjd0"]) / 2.0 * 24.0
    x1, y1, p1 = centroid(z["s1"], int(r.x), int(r.y)); x2, y2, p2 = centroid(z["s2"], int(r.x), int(r.y)); xa, ya, pa = centroid(z["sn"], int(r.x), int(r.y))
    en = np.linalg.solve(A_, [(x2 - x1) * 2, (y2 - y1) * 2]) if np.isfinite(x1 + x2) else [np.nan, np.nan]
    rows.append(dict(ccd=r.ccd, x=r.x, y=r.y, ra=r.ra, dec=r.dec, sn=r.sn, mag=r.mag, known=r.known if isinstance(r.known, str) else "", glare=r.glare, rnep_arcmin=r.rnep_arcmin, peak1=p1, peak2=p2, peak_all_rate0=pa, dE=en[0], dN=en[1], dt_h=dt,
                     rel_rate=np.hypot(en[0], en[1]) / dt, rel_rate_E=en[0] / dt, rel_rate_N=en[1] / dt, esc=ESC(r.rnep_arcmin / 60.0)))
R = pd.DataFrame(rows); kn = R[(R.known != "") & ~R.known.str.contains("Nereid")]; err = max(0.05, float(np.sqrt(np.mean(kn.rel_rate ** 2)))) if len(kn) else 0.05
R["co_moving"] = R.rel_rate < R.esc + 2 * err; R.to_csv("%s/B8_%s_halves.csv" % (W, night), index=False)
say("time between half-night mid-points %.2f h; known moons (positive control): relative rates %s arcsec/h -> measurement error taken as %.3f arcsec/h" % (R.dt_h.median(), ", ".join("%s %.3f" % (k.known.split(" (")[0], k.rel_rate) for k in kn.itertuples()), err))
say("survivors outside the glare zone (rates in arcsec/h relative to Neptune; esc = escape-speed rate at that projected distance):")
say(R[~R.glare].sort_values("sn", ascending=False)[["ccd", "x", "y", "ra", "dec", "sn", "mag", "known", "rnep_arcmin", "peak1", "peak2", "dE", "dN", "rel_rate_E", "rel_rate_N", "rel_rate", "esc", "co_moving"]].round(3).to_string(index=False))
g = R[R.glare]
if len(g): say("glare-zone survivors with maps: %d; relative rates median %.2f, range %.2f to %.2f arcsec/h" % (len(g), g.rel_rate.median(), g.rel_rate.min(), g.rel_rate.max()))
