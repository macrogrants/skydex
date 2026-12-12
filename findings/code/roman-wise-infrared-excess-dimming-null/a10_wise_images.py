"""Channel A step 4b: WISE image checks for each excess star. Images: unWISE coadds of the AllWISE-era data
(unwise.me cutout service, version=allwise, W1 W3 W4, 2.75 arcsec/pixel, 87 pixels = 240 arcsec; one request per star).
The IRSA AllWISE Atlas cutout path (1.375 arcsec/pixel) is kept as source "atlas" (it returned HTTP 503 for most
requests on 2026-12-11 while the catalogue download was running).
Measures, in each band, the centroid of the source nearest the Gaia position at epoch 2010.5 (2-D Gaussian fit in a
box of +-11 arcsec), the W3-W1 and W4-W1 centroid offsets, and a cirrus measure: sigma-clipped rms of
the 20-60 arcsec annulus divided by the fitted peak. Flags (cuts_A section 6): OFFSET if W3 offset > 2.0 arcsec or
W4 offset > 4.0 arcsec; CIRRUS if rms/peak > 0.3. Writes wise_image_checks.csv and a PNG per star.
usage: a10_wise_images.py <candidates.csv with id,ra,dec,pmra,pmdec> [out.csv]"""
import sys, os, io, time, datetime, requests, numpy as np, pandas as pd
from astropy.io import fits; from astropy.wcs import WCS; from scipy.optimize import least_squares
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA, sep_arcsec
D = OUT + "/wisecut"; os.makedirs(D, exist_ok=True); LOG = OUT + "/queries_A.log"
def get(url, ctx):
    for att in range(4):
        t0 = time.time()
        try: r = requests.get(url, headers=UA, timeout=120); st = r.status_code
        except Exception as e: st = "EXC " + type(e).__name__; r = None
        open(LOG, "a").write("%s | %s | GET | %s | %s | %d | %.1f | %d\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), ctx, url, st, len(r.content) if r is not None else 0, time.time() - t0, att + 1))
        if st == 200: return r.content
        time.sleep(4 * (att + 1))
    return None
def gfit(img, x0, y0, hw=8):
    ix, iy = int(round(x0)), int(round(y0)); y1, y2, x1, x2 = iy - hw, iy + hw + 1, ix - hw, ix + hw + 1
    if y1 < 0 or x1 < 0 or y2 > img.shape[0] or x2 > img.shape[1]: return None
    s = img[y1:y2, x1:x2].astype(float); yy, xx = np.mgrid[y1:y2, x1:x2]
    def mod(p): return p[0] + p[1] * np.exp(-0.5 * ((xx - p[2]) ** 2 + (yy - p[3]) ** 2) / p[4] ** 2)
    if not np.isfinite(s).all(): return None
    p0 = [np.median(s), max(s.max() - np.median(s), 1e-6), x0, y0, 1.5]
    try: r = least_squares(lambda p: (mod(p) - s).ravel(), p0, bounds=([-np.inf, 0, x0 - hw, y0 - hw, 0.7], [np.inf, np.inf, x0 + hw, y0 + hw, 6.0]))
    except Exception: return None
    res = (mod(r.x) - s); return dict(bkg=r.x[0], peak=r.x[1], x=r.x[2], y=r.x[3], sig=r.x[4], rms=res.std())
def fetch_unwise(cid, ra, dec):
    import tarfile
    fn = D + "/%s_unwise.tar.gz" % cid
    if not os.path.exists(fn):
        x = get("https://unwise.me/cutout_fits?version=allwise&ra=%.6f&dec=%.6f&size=87&bands=134" % (ra, dec), "UNWISE cutout %s" % cid)
        if x is None or x[:2] != b"\x1f\x8b": return None
        open(fn, "wb").write(x)
    out = {}
    try:
        with tarfile.open(fn) as t:
            for m in t.getmembers():
                nm = os.path.basename(m.name)
                if not (m.isfile() and nm.endswith("-img-m.fits")): continue
                b = int(nm.split("-w")[1][0]); h = fits.open(io.BytesIO(t.extractfile(m).read()))
                if b not in out or h[0].data.size > out[b][0].size: out[b] = (h[0].data.astype(float), WCS(h[0].header))
    except Exception: return None
    return out
def fetch_atlas(cid, ra, dec):
    t = get("https://irsa.ipac.caltech.edu/ibe/search/wise/allwise/p3am_cdd?POS=%.6f,%.6f&columns=coadd_id,band&ct=csv" % (ra, dec), "WISEIMG search %s" % cid)
    if t is None: return None
    co = pd.read_csv(io.BytesIO(t)).coadd_id.iloc[0]; out = {}
    for b in (1, 3, 4):
        fn = D + "/%s_w%d.fits" % (cid, b)
        if not os.path.exists(fn):
            x = get("https://irsa.ipac.caltech.edu/ibe/data/wise/allwise/p3am_cdd/%s/%s/%s/%s-w%d-int-3.fits?center=%.6f,%.6f&size=0.0334&gzip=false" % (co[:2], co[:4], co, co, b, ra, dec), "WISEIMG cutout %s w%d" % (cid, b))
            if x is None or not x.startswith(b"SIMPLE"): continue
            open(fn, "wb").write(x)
        h = fits.open(fn); out[b] = (h[0].data.astype(float), WCS(h[0].header))
    return out
SRC = os.environ.get("WISE_IMG_SOURCE", "unwise"); PX = {"unwise": 2.75, "atlas": 1.375}[SRC]
def one(c):
    dt = 2010.5 - 2016.0; ra = c.ra + (c.pmra if np.isfinite(c.pmra) else 0) * dt / 3.6e6 / np.cos(np.radians(c.dec)); dec = c.dec + (c.pmdec if np.isfinite(c.pmdec) else 0) * dt / 3.6e6
    out = dict(id=c.id, ra10=ra, dec10=dec, source=SRC); I = (fetch_unwise if SRC == "unwise" else fetch_atlas)(c.id, ra, dec); ims = {}
    if not I: out["status"] = "not checked (%s cutout request failed)" % SRC; return out
    for b in (1, 3, 4):
        if b not in I: out["status"] = "partly checked (no W%d image)" % b; continue
        img, w = I[b]; x0, y0 = w.all_world2pix(ra, dec, 0); f = gfit(img, float(x0), float(y0), hw=int(round(11 / PX))); ims[b] = (img, float(x0), float(y0), f)
        yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]; r = np.hypot(xx - x0, yy - y0) * PX; a = img[(r > 20) & (r < 60) & np.isfinite(img)]; med = np.median(a)
        for _ in range(3): a = a[np.abs(a - med) < 3 * 1.4826 * np.median(np.abs(a - med)) + 1e-12]; med = np.median(a)
        out["w%d_ann_rms" % b] = a.std()
        if f:
            rr, dd = w.all_pix2world(f["x"], f["y"], 0); out["w%d_ra" % b] = float(rr); out["w%d_dec" % b] = float(dd); out["w%d_peak" % b] = f["peak"]; out["w%d_sig_pix" % b] = f["sig"]
            out["w%d_off_gaia" % b] = float(sep_arcsec(rr, dd, ra, dec)); out["w%d_peak_snr" % b] = f["peak"] / max(a.std(), 1e-12); out["w%d_cirrus" % b] = a.std() / max(f["peak"], 1e-12)
    for b in (3, 4):
        if "w%d_ra" % b in out and "w1_ra" in out: out["w%d_off_w1" % b] = float(sep_arcsec(out["w%d_ra" % b], out["w%d_dec" % b], out["w1_ra"], out["w1_dec"]))
    out["OFFSET"] = bool((out.get("w3_off_w1", 0) > 2.0 and out.get("w3_peak_snr", 0) > 5) or (out.get("w4_off_w1", 0) > 4.0 and out.get("w4_peak_snr", 0) > 5))
    out["CIRRUS"] = bool((out.get("w3_cirrus", 0) > 0.3) or (out.get("w4_cirrus", 0) > 0.3)); out.setdefault("status", "ok")
    if ims:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, len(ims), figsize=(3.6 * len(ims), 3.9))
        for a, (b, (img, x0, y0, f)) in zip(np.atleast_1d(ax), ims.items()):
            lo, hi = np.percentile(img, [5, 99.7]); a.imshow(img, origin="lower", cmap="gray_r", vmin=lo, vmax=hi); a.plot(x0, y0, "+", color="cyan", ms=12)
            if f: a.plot(f["x"], f["y"], "x", color="red", ms=8)
            for rad in (6, 12): a.add_patch(plt.Circle((x0, y0), rad / PX, fill=False, color="tab:orange", lw=0.7))
            a.set_title("W%d  off(Gaia)=%.1f\"  cirrus=%.2f" % (b, out.get("w%d_off_gaia" % b, np.nan), out.get("w%d_cirrus" % b, np.nan)), fontsize=8); a.set_xticks([]); a.set_yticks([])
        fig.suptitle("%s  %s (cyan + Gaia at 2010.5, red x fit; north up, east left)" % (c.id, SRC), fontsize=8); fig.tight_layout(); fig.savefig(D + "/%s_wise.png" % c.id, dpi=80); plt.close(fig)
    return out
if __name__ == "__main__":
    C = pd.read_csv(sys.argv[1], dtype={"id": str}); o = sys.argv[2] if len(sys.argv) > 2 else OUT + "/wise_image_checks.csv"
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: R = list(ex.map(one, list(C.itertuples())))
    R = pd.DataFrame(R); R.to_csv(o, index=False); print(R.round(3).to_string())
