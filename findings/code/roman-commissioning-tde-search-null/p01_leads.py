"""Pilot: the three leads of the transient search (sources present at the reference epoch), geometry at Roman resolution.
Input: the 121x121-pixel cutouts already stored by code/transients2/cls_lightcurve.py (read-only) and its plan.csv.
For each lead, filter and epoch: north-up stack (0.055 arcsec pixels); difference = each later epoch minus the reference epoch;
positions: (a) host = Gaussian-fit peak and first-moment centroid (0.5 arcsec radius) of the reference-epoch stack,
(b) difference source = Gaussian fit to the difference stack.  Errors: leave-one-exposure-out jackknife.
Output: work/tde/pilot/<id>_geometry.csv, <id>_stacks.png, <id>_stacks.npz"""
import sys, glob, tdelib as L, stacklib as K
from tdelib import np, pd, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = L.WORK + "/pilot"; os.makedirs(OUT, exist_ok=True)
LEADS = {"S1009_F01": ("work/transients2/cls/vet4", None), "H1062_F18": ("work/transients2/cls/vet_h1062", None), "C1049_F04": ("work/transients2/cls/vet2", None)}
BADBITS = 1 | 2 | 1024 | 2048       # DO_NOT_USE, SATURATED, DEAD, HOT
G, S = 81, 0.055
def frames_of(base, lid, P):
    fr = {}
    for r in P.itertuples():
        f = "%s/cut/%s/%s_wfi%02d_%s.npz" % (base, lid, r.exp, r.det, r.filt)
        if not os.path.exists(f): continue
        z = np.load(f, allow_pickle=True); img = z["data"].astype(float); bad = ((z["dq"] & BADBITS) > 0) | ~np.isfinite(img)
        cx = 60 + (z["xy"][0] - z["x0y0"][0]); cy = 60 + (z["xy"][1] - z["x0y0"][1])
        fr.setdefault((r.filt, r.epoch), []).append(dict(img=img, bad=bad, cx=cx, cy=cy, A=np.linalg.inv(z["J"]), name=r.exp, det=r.det))
    return fr
def jack(frames, fn):
    """leave-one-out scatter of fn(stack) (returns tuple) -> jackknife standard errors"""
    if len(frames) < 2: return None
    v = []
    for i in range(len(frames)):
        st, _ = K.stack(frames[:i] + frames[i + 1:], G, S, rin=14, rout=28); v.append(fn(st))
    v = np.array(v, float); n = len(v)
    return np.sqrt((n - 1) / n * np.nansum((v - np.nanmean(v, 0)) ** 2, 0))
rows = []
for lid, (base, _) in LEADS.items():
    P = pd.read_csv(base + "/plan.csv"); P = P[P.id == lid]
    fr = frames_of(base, lid, P); filts = sorted({k[0] for k in fr}); eps = sorted({k[1] for k in fr})
    if lid == "S1009_F01": eps = [e for e in eps if e != "2026-10-28"] ; fr = {(f, ("2026-10-29" if e == "2026-10-28" else e)): v for (f, e), v in fr.items()}
    ref = eps[0] if lid != "C1049_F04" else eps[-1]          # reference = first date; for C1049_F04 the last (faintest) date
    others = [e for e in eps if e != ref]
    fig, ax = plt.subplots(len(filts), len(eps) + len(others), figsize=(2.3 * (len(eps) + len(others)), 2.3 * len(filts)), squeeze=False)
    store = {}
    for i, f in enumerate(filts):
        st = {e: K.stack(fr.get((f, e), []), G, S, rin=14, rout=28)[0] for e in eps}
        if st[ref] is None: continue
        vmax = np.nanpercentile(st[ref], 99.7) * 1.3; rms = L.mad(st[ref][np.hypot(*np.mgrid[-40:41, -40:41]) > 25])
        for j, e in enumerate(eps):
            a = ax[i, j]
            if st[e] is not None: a.imshow(st[e], origin="lower", cmap="gray_r", vmin=-3 * rms, vmax=vmax); store["%s_%s" % (f, e)] = st[e]
            a.set_title("%s %s%s (n=%d)" % (f.upper(), e, " ref" if e == ref else "", len(fr.get((f, e), []))), fontsize=7); a.set_xticks([]); a.set_yticks([])
        # host position in the reference stack
        gh = K.gauss2d_fit(st[ref], rfit=5); hx, hy = K.centroid(st[ref], r=0.5 / S)
        eh = jack(fr[(f, ref)], lambda s: (K.gauss2d_fit(s, rfit=5).get("x", np.nan), K.gauss2d_fit(s, rfit=5).get("y", np.nan)) + K.centroid(s, r=0.5 / S))
        for j, e in enumerate(others):
            a = ax[i, len(eps) + j]
            if st[e] is None: a.axis("off"); continue
            d = st[e] - st[ref]; store["%s_diff_%s" % (f, e)] = d
            a.imshow(d, origin="lower", cmap="gray_r", vmin=-4 * rms * 1.4, vmax=8 * rms * 1.4); a.set_title("%s minus ref" % e, fontsize=7); a.set_xticks([]); a.set_yticks([])
            # difference source: brightest (or most negative) smoothed pixel within 0.8 arcsec of the nominal position, then a Gaussian fit
            sm = K.ndi.gaussian_filter(np.nan_to_num(d), 1.2); yy, xx = np.mgrid[0:G, 0:G]; m = np.hypot(xx - 40, yy - 40) <= 0.8 / S
            sgn = 1.0 if abs(np.max(sm[m])) >= abs(np.min(sm[m])) else -1.0; k = np.argmax(np.where(m, sgn * sm, -np.inf)); py, px = np.unravel_index(k, sm.shape)
            gd = K.gauss2d_fit(sgn * d, px, py, rfit=4)
            def fn(s_e, s_r=st[ref], px=px, py=py, sgn=sgn):
                g_ = K.gauss2d_fit(sgn * (s_e - s_r), px, py, rfit=4); return (g_.get("x", np.nan), g_.get("y", np.nan))
            ed = jack(fr[(f, e)], fn)
            # aperture S/N of the difference within 0.2 arcsec of the fitted position
            ap = (np.hypot(xx - gd.get("x", px), yy - gd.get("y", py)) <= 0.2 / S); fl = float(np.nansum(d[ap])); er = rms * 1.414 * np.sqrt(ap.sum()) * 2.0   # x2: correlated pixels after 2x resampling
            for (lab, x0, y0, ex) in (("gauss", gh.get("x", np.nan), gh.get("y", np.nan), None if eh is None else eh[:2]), ("moment", hx, hy, None if eh is None else eh[2:])):
                de, dn = K.pix2off(gd.get("x", np.nan), gd.get("y", np.nan), G, S); he, hn = K.pix2off(x0, y0, G, S)
                err_h = np.hypot(*(ex * S)) if ex is not None else np.nan; err_d = np.hypot(*(ed * S)) if ed is not None else np.nan
                rows.append(dict(id=lid, filt=f, ref=ref, epoch=e, host_method=lab, host_dE=he, host_dN=hn, diff_dE=de, diff_dN=dn, sign=sgn,
                                 offset_arcsec=float(np.hypot(de - he, dn - hn)), err_host=err_h, err_diff=err_d, diff_flux02=fl, diff_sn02=fl / er if er > 0 else np.nan,
                                 diff_sigma_px=gd.get("sigma", np.nan), host_sigma_px=gh.get("sigma", np.nan), n_ref=len(fr[(f, ref)]), n_ep=len(fr[(f, e)])))
            a.plot(gd.get("x", np.nan), gd.get("y", np.nan), "+", color="#ec4647", ms=10, mew=0.8); a.plot(gh.get("x", np.nan), gh.get("y", np.nan), "x", color="#257de0", ms=7, mew=0.8)
    fig.suptitle("%s: north up, east left, %.1f arcsec across. Red + = difference source, blue x = host peak (reference stack)" % (lid, G * S), fontsize=8)
    fig.tight_layout(); fig.savefig("%s/%s_stacks.png" % (OUT, lid), dpi=110); plt.close(fig); np.savez_compressed("%s/%s_stacks.npz" % (OUT, lid), **store)
R = pd.DataFrame(rows); R.to_csv(OUT + "/leads_geometry.csv", index=False)
pd.set_option("display.width", 250)
print(R[R.host_method == "gauss"].round(3).to_string(index=False))
