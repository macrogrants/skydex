"""Pixel-level check of quartets on Roman data: (a) the calibrated L2 detector images of program 1059 (exact gwcs,
unstretched DN/s, data-quality flags incl. SATURATED) and (b) the release raster (display saturation, centroid offsets).

For each quartet in the input JSON (list of dicts with name, source_ids[4], labels) and each of the eight filters, up to
NEXP detector-exposures that contain all four stars are read by HTTP range requests (no full files are downloaded).
Per star and exposure: position from the exposure gwcs at the Gaia position propagated to 2026.81, the offset of the
nearest local maximum, peak DN/s, DQ flags in the 3x3 core, fraction of the 3x3 core flagged SATURATED, and the largest
contaminating neighbour (brightest other local maximum within 1").

Inputs : work/trapezium/pixel_check_targets.json, work/trapezium/gaia_all.parquet, l2 index, release TIFF
Outputs: work/trapezium/images/l2cut/<name>_<exposure>.npz (small cutouts), work/trapezium/pixel_checks.csv,
         deliverables/plates/<name>_L2_pixels.png
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/11_pixel_checks.py [NEXP=2]
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import l2cut
from scipy.ndimage import maximum_filter
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

NEXP = int(sys.argv[1]) if len(sys.argv) > 1 else 2
targets = json.load(open(os.path.join(W, "pixel_check_targets.json")))
cat = Cat(load_gaia())
pos = {int(s): i for i, s in enumerate(cat.sid)}
CUT = os.path.join(W, "images/l2cut"); os.makedirs(CUT, exist_ok=True)
PL = os.path.join(DELIV, "plates"); os.makedirs(PL, exist_ok=True)
FILTS = ["f062", "f087", "f106", "f129", "f158", "f184", "f213", "f146"]
rows = []
im = ReleaseImage()
for tg in targets:
    name = tg["name"]; idx = np.array([pos[int(s)] for s in tg["source_ids"]])
    dt = EPOCH_IMG - EPOCH_GAIA
    Xe = cat.X[idx] + np.nan_to_num(cat.pmra[idx]) * dt / 1000.0; Ye = cat.Y[idx] + np.nan_to_num(cat.pmdec[idx]) * dt / 1000.0
    ra, dec = tan_inverse(Xe / 3600.0, Ye / 3600.0, cat.wcs.crval)
    rac, decc = tan_inverse(Xe.mean() / 3600.0, Ye.mean() / 3600.0, cat.wcs.crval)
    R4 = np.hypot(Xe - Xe.mean(), Ye - Ye.mean()).max()
    half = int(np.ceil(max(R4 * 1.6, 5.0) / 0.11)) + 8
    # ---------- (b) release raster
    for k in range(4):
        c, c0, r0 = im.cutout(cat.xpix[idx[k]], cat.ypix[idx[k]], 8)
        lum = c.astype(float).sum(2)
        mx = c.max(2)
        core = mx[6:11, 6:11]
        bg = np.median(np.r_[lum[0], lum[-1], lum[:, 0], lum[:, -1]])
        s = np.clip(lum - bg, 0, None)
        yy, xx = np.mgrid[-8:9, -8:9]
        w = np.exp(-(xx ** 2 + yy ** 2) / (2 * 2.0 ** 2)) * s
        cx = (w * xx).sum() / max(w.sum(), 1e-9); cy = (w * yy).sum() / max(w.sum(), 1e-9)
        fx = cat.xpix[idx[k]] - round(cat.xpix[idx[k]]); fy = cat.ypix[idx[k]] - round(cat.ypix[idx[k]])
        rows.append(dict(name=name, star="ABCD"[k], source_id=int(cat.sid[idx[k]]), product="release raster (STScI 2026-211a TIFF)", filt="RGB", exposure="",
                         peak=float(core.max()), n_core_saturated=int((core >= 250).sum()), core_saturated=bool((core >= 250).sum() >= 4),
                         centroid_offset_px=float(np.hypot(cx - fx, cy - fy)), bg=float(bg / 3), contrast=float(lum[6:11, 6:11].max() / 3 - bg / 3)))
    # ---------- (a) calibrated L2 images
    cov = l2cut.covering(float(rac), float(decc), margin=half + 5)
    figrows = []
    for f in FILTS:
        cf = cov[cov.filt == f].sort_values("start").head(NEXP)
        for e in cf.itertuples():
            fn = os.path.join(CUT, "%s_%s.npz" % (name, e.file))
            if os.path.exists(fn):
                z = np.load(fn); data, dq, xc0, yc0 = z["data"], z["dq"], int(z["x0"]), int(z["y0"])
            else:
                t0 = time.time()
                o = l2cut.fetch_cutout(e.key_cal, e.xdet, e.ydet, half=half)
                data, dq, xc0, yc0 = o["data"], o["dq"], o["x0"], o["y0"]
                np.savez_compressed(fn, data=data, dq=dq, x0=xc0, y0=yc0, mjy_sr_per_dn_s=o["mjy_sr_per_dn_s"])
                print(name, e.file, "%.1fs" % (time.time() - t0), flush=True)
            w = l2cut.detector_wcs(e.file)
            xs, ys = w.invert(ra, dec)
            xs = np.asarray(xs) - xc0; ys = np.asarray(ys) - yc0
            d0 = np.nan_to_num(data, nan=-1e9)
            lm = (d0 == maximum_filter(d0, size=3)) & (d0 > np.nanmedian(data) + 5 * 1.4826 * np.nanmedian(np.abs(data - np.nanmedian(data))))
            ly, lx = np.nonzero(lm)
            for k in range(4):
                ix, iy = int(round(xs[k])), int(round(ys[k]))
                if not (1 <= ix < data.shape[1] - 1 and 1 <= iy < data.shape[0] - 1):
                    continue
                core = data[iy - 1:iy + 2, ix - 1:ix + 2]; cdq = dq[iy - 1:iy + 2, ix - 1:ix + 2]
                r = np.hypot(lx - xs[k], ly - ys[k]) if len(lx) else np.array([np.inf])
                j = int(np.argmin(r)) if len(lx) else -1
                peak = float(data[ly[j], lx[j]]) if j >= 0 and r[j] <= 2 else float(np.nanmax(core))
                others = [(data[ly[m], lx[m]]) for m in range(len(lx)) if m != j and 0 < r[m] <= 1.0 / 0.11]
                rows.append(dict(name=name, star="ABCD"[k], source_id=int(cat.sid[idx[k]]), product="L2 cal (program 1059)", filt=f, exposure=e.file,
                                 peak=peak, n_core_saturated=int(((cdq & 2) > 0).sum()), core_saturated=bool(((cdq & 2) > 0).sum() > 0),
                                 n_core_do_not_use=int(((cdq & 1) > 0).sum()), core_dq_or=int(np.bitwise_or.reduce(cdq.ravel())),
                                 centroid_offset_px=float(r[j]) if j >= 0 else np.nan, bg=float(np.nanmedian(data)),
                                 brightest_neighbour_within_1as_frac=float(max(others) / peak) if others and peak > 0 else 0.0,
                                 x_det=float(xs[k] + xc0), y_det=float(ys[k] + yc0), exptime=float(e.exptime)))
            if e.Index == cf.index[0]:
                figrows.append((f, e.file, data, dq, xs, ys))
    # figure: one exposure per filter
    if figrows:
        n = len(figrows); fig, axs = plt.subplots(2, 4, figsize=(16, 8.4), dpi=170); axs = axs.ravel()
        for ax, (f, file, data, dq, xs, ys) in zip(axs, figrows):
            med = np.nanmedian(data); mad = 1.4826 * np.nanmedian(np.abs(data - med))
            v = np.arcsinh((data - med) / (5 * mad))
            ax.imshow(v, origin="lower", cmap="gray", vmin=-1, vmax=np.nanpercentile(v, 99.9))
            sat = (dq & 2) > 0
            if sat.any():
                yy, xx = np.nonzero(sat); ax.plot(xx, yy, "s", color="#ff3030", ms=2.2, alpha=0.8, mew=0)
            for k in range(4):
                ax.add_patch(plt.Circle((xs[k], ys[k]), 4.5, fill=False, color="#00d0ff", lw=0.9))
                ax.text(xs[k] + 6, ys[k] + 6, "ABCD"[k], color="#00d0ff", fontsize=11, fontweight="bold")
            ax.set_title("%s  %s" % (f.upper(), file[-17:]), fontsize=9); ax.set_xticks([]); ax.set_yticks([])
        for ax in axs[n:]: ax.axis("off")
        fig.suptitle("%s: calibrated Roman WFI L2 pixels (program 1059), detector orientation, 0.11\"/px, asinh stretch;\nred = pixels flagged SATURATED in the L2 data-quality array; circles = Gaia DR3 positions at 2026.81 through each exposure's own WCS" % tg.get("title", name), fontsize=10)
        fig.tight_layout(rect=[0, 0, 1, 0.93], h_pad=2.2); fig.savefig(os.path.join(PL, "%s_L2_pixels.png" % name), dpi=170); plt.close(fig)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(W, "pixel_checks.csv"), index=False)
l2 = R[R["product"].str.startswith("L2")]
if len(l2):
    s = l2.groupby(["name", "star", "filt"]).agg(n_exp=("peak", "size"), frac_core_saturated=("core_saturated", "mean"), peak_med=("peak", "median"),
                                                 offset_med_px=("centroid_offset_px", "median"), neigh=("brightest_neighbour_within_1as_frac", "max")).reset_index()
    s.to_csv(os.path.join(W, "pixel_checks_summary.csv"), index=False)
    print(s.groupby(["name", "star"]).agg(n=("n_exp", "sum"), filters_saturated=("frac_core_saturated", lambda v: int((v > 0).sum())), max_offset=("offset_med_px", "max")).to_string())
print(R[R["product"].str.startswith("release")][["name", "star", "peak", "n_core_saturated", "core_saturated", "centroid_offset_px", "contrast"]].to_string())
