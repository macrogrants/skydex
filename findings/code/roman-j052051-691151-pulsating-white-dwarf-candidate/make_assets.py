"""Cutouts and plot series for the Skydex entry of the pulsating white dwarf candidate RLMCV 09-011245.
usage (from the project root): python skydex/lmcvar_zzceti/roman-j052051-691151-pulsating-white-dwarf-candidate/make_assets.py
Cutouts: program 1006 L2 images (2026-11-09/10), four filters, median of three exposures each, resampled north-up with a
local affine fit of the catalogue stars within 60 arcsec (cubic interpolation), 9 arcsec across.  Reads work/lmcvar/zz."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np, pandas as pd
from PIL import Image
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "lmcvar")); sys.path.insert(0, os.path.join(ROOT, "code", "lmc"))
import vlib as V
from calcut import fetch_cutout                      # earlier agent's range-request cutout reader; imported, not modified
ZZ = os.path.join(V.W, "zz"); SID = 11245; RA, DEC = 80.213913, -69.197687; CD = np.cos(np.radians(DEC)); FOV = 9.0; NPX = 512; HALF = 60

if __name__ == "__main__":
    meta = {}
    # ---- plot series: periodograms
    pg = pd.read_csv(os.path.join(ZZ, "periodogram.csv")); m = (pg.f_cd >= 150) & (pg.f_cd <= 300)
    series = [dict(label="2026-11-29/30, F146, catalogue fluxes (646 exposures)", color="#257de0", style="line", points=[[round(a, 3), round(b, 2)] for a, b in zip(pg.f_cd[m], pg.Z_catalogue[m])])]
    if "Z_pixel" in pg: series.append(dict(label="2026-11-29/30, F146, own pixel apertures", color="#f47230", style="line", points=[[round(a, 3), round(b, 2)] for a, b in zip(pg.f_cd[m], pg.Z_pixel[m])]))
    fn = os.path.join(ZZ, "multiband_periodogram.csv")
    if os.path.exists(fn):
        q = pd.read_csv(fn); mq = (q.f_cd >= 150) & (q.f_cd <= 300)
        series.append(dict(label="2026-11-09/10, eight filters, program 1006 (480 exposures)", color="#00b894", style="line", points=[[round(a, 3), round(b, 2)] for a, b in zip(q.f_cd[mq], q.Z_target[mq])]))
    json.dump(series, open(os.path.join(HERE, "plot_series.json"), "w")); meta["plot_points"] = [len(s["points"]) for s in series]
    # ---- cutouts
    X = pd.read_csv(os.path.join(ZZ, "multiband_exposures.csv"), dtype={"det": str}); X = X[(X.status == "ok") & (X.program == 1006) & X.has_target]
    Fl = pd.read_parquet(os.path.join(ZZ, "multiband_flux.parquet")); st = pd.read_csv(os.path.join(ZZ, "multiband_stars.csv")).set_index("sid")
    xi_all = (st.ra - RA) * CD * 3600; eta_all = (st.dec - DEC) * 3600; imgs = []
    for filt in ["F062", "F106", "F158", "F213"]:
        cand = X[X.filt == filt].sort_values("margin", ascending=False); stack = []; used = []
        for _, e in cand.iterrows():
            g = Fl[Fl.exp == e.exp]; tg = g[g.sid == SID]
            if len(tg) != 1: continue
            xt, yt = float(tg.x.iloc[0]), float(tg.y.iloc[0])
            if min(xt, yt) < 150 or max(xt, yt) > 3938: continue
            key = "roman/public/1006/L2/%s_wfi%s_%s_cal.asdf" % (e.exp, e.det, filt.lower())
            try: c = fetch_cutout(None, None, xt, yt, half=HALF, want_dq=False, key=key)
            except Exception as ex: print("fetch failed", key, repr(ex)[:100]); continue
            # local affine: (xi, eta) arcsec -> (x, y) pixels, from catalogue stars within 30 arcsec measured in this exposure
            gg = g[g.sid.isin(st.index)]; xi = xi_all.reindex(gg.sid).values; eta = eta_all.reindex(gg.sid).values; near = np.hypot(xi, eta) < 30
            A = np.c_[xi[near], eta[near], np.ones(near.sum())]; cx, *_ = np.linalg.lstsq(A, gg.x.values[near], rcond=None); cy, *_ = np.linalg.lstsq(A, gg.y.values[near], rcond=None)
            rms = float(np.sqrt(np.mean((A @ cx - gg.x.values[near]) ** 2 + (A @ cy - gg.y.values[near]) ** 2)))
            jj, ii = np.mgrid[0:NPX, 0:NPX]; sc = FOV / NPX; xi_o = (NPX / 2 - 0.5 - ii) * sc; eta_o = (NPX / 2 - 0.5 - jj) * sc       # east left, north up
            xo = cx[0] * xi_o + cx[1] * eta_o + cx[2] - c["x0"]; yo = cy[0] * xi_o + cy[1] * eta_o + cy[2] - c["y0"]
            d = np.nan_to_num(c["data"].astype("f8") * c["njy_per_dn"]); im = map_coordinates(d, [yo, xo], order=3, mode="nearest")
            bg = np.median(im); stack.append(im - bg); used.append(dict(exposure=e.exp, det="wfi" + e.det, start_time=e.start_time, x=round(xt, 1), y=round(yt, 1), affine_rms_px=round(rms, 3), n_stars=int(near.sum())))
            print(filt, e.exp, e.det, "rms", round(rms, 3), "n", int(near.sum()), flush=True)
            if len(stack) == 3: break
        im = np.median(np.array(stack), axis=0); lo = np.percentile(im, 20); hi = np.percentile(im, 99.95)
        v = np.arcsinh(20 * np.clip((im - lo) / (hi - lo), 0, 1)) / np.arcsinh(20); name = "roman_%s.webp" % filt.lower()
        Image.fromarray((255 * v).astype("u1")).convert("RGB").save(os.path.join(HERE, name), "WEBP", quality=88, method=6)
        imgs.append(dict(file=name, filt=filt, bytes=os.path.getsize(os.path.join(HERE, name)), stretch_nJy_per_native_pix=[float(lo), float(hi)], stretch="asinh", exposures=used))
    meta["cutouts"] = dict(target="wfi09 star 11245 (RLMCV 09-011245)", ra=RA, dec=DEC, field_of_view_arcsec=FOV, pixels=NPX, orientation="north up, east left", program=1006,
                           note="median of three 66 s exposures per filter; resampled from the detector frame with a cubic spline; native pixel 0.11 arcsec", images=imgs)
    json.dump(meta, open(os.path.join(HERE, "assets.json"), "w"), indent=1); print(json.dumps(meta)[:600])
