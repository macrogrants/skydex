"""Step 1c: verify and refine the release-image WCS by matching stars in the full-resolution TIFF to Gaia DR3
positions propagated to the exposure epoch (2026.81), and build the blank-border coverage mask.

Method: every Gaia source with 16 <= G <= 20 that has no other Gaia source within 2.5" is projected with the AVM WCS;
a 25x25 px luminance (R+G+B) window around the prediction is cut from the TIFF; the brightest pixel within 6 px is taken
and refined with an iterated Gaussian-weighted centroid after subtracting the window-border median.
The display stretch clips the core of almost every Gaia star at 255, so the start is the maximum of the smoothed window and
the centroid weight is a 2.5 px Gaussian (20 iterations); stars with G < 18 are held out of the fit and used as a check.
Models fitted to (measured pixel) vs (Gaia tangent-plane coordinates): AVM as given; AVM + constant shift; free linear TAN
(CRPIX + CD, 6 parameters); TAN + polynomial of order 2..5.  Each is fitted on half of the stars (3-sigma clipped) and
scored on the other half; the lowest order beyond which the held-out rms does not improve by > 2% is adopted.

Inputs : work/trapezium/images/release/carina_fullres.tif, work/trapezium/avm_wcs.json, work/trapezium/gaia_all.parquet
Outputs: work/trapezium/wcs_matches.parquet (per-star measurements), work/trapezium/coverage_mask.npz,
         deliverables/roman_release_wcs.json, deliverables/roman_release_wcs_fits_header.txt,
         deliverables/wcs_residuals.png, work/trapezium/wcs_fit_report.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/03_refine_wcs.py [--refit]
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter

a = json.load(open(os.path.join(W, "avm_wcs.json")))
w0 = ImageWCS.from_json(a["array_wcs"])
MATCH = os.path.join(W, "wcs_matches.parquet")
HALF = 12; SEARCH = 6; BLOCK = 64

if not os.path.exists(MATCH) or "--remeasure" in sys.argv:
    g = pd.read_parquet(os.path.join(W, "gaia_all.parquet"))
    ra, dec = propagate(g.ra.values, g.dec.values, g.pmra.values, g.pmdec.values, EPOCH_IMG - EPOCH_GAIA)
    X, Y = local_xy(ra, dec, *w0.crval)
    tree = cKDTree(np.c_[X, Y])
    dnn = tree.query(np.c_[X, Y], k=2)[0][:, 1]
    xp, yp = w0.world2pix(ra, dec)
    G = g.phot_g_mean_mag.values
    sel = (G >= 16) & (G <= 20) & (dnn > 2.5) & (xp > 30) & (xp < NX - 31) & (yp > 30) & (yp < NY - 31)
    idx = np.flatnonzero(sel)
    print(len(g), "Gaia sources;", len(idx), "isolated 16<=G<=20 inside the image", flush=True)
    im = ReleaseImage()
    blank = np.zeros((NY // BLOCK + 1, NX // BLOCK + 1), bool)
    order = idx[np.argsort(yp[idx])]
    yo = yp[order]
    rec = []
    CH = 1024
    oy, ox = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
    t0 = time.time()
    for r0 in range(0, NY, CH):
        r1 = min(NY, r0 + CH)
        lo = max(0, r0 - HALF - 2); hi = min(NY, r1 + HALF + 2)
        rgb = im.rows(lo, hi)
        lum = rgb.astype(np.uint16).sum(2)
        # coverage mask for rows r0..r1 (blocks aligned to BLOCK; CH is a multiple of BLOCK)
        sub = lum[r0 - lo:r1 - lo]
        nb = (r1 - r0) // BLOCK + (1 if (r1 - r0) % BLOCK else 0)
        for b in range(nb):
            rows = sub[b * BLOCK:(b + 1) * BLOCK]
            nz = (rows > 0)
            cols = np.add.reduceat(nz.sum(0), np.arange(0, NX, BLOCK))
            blank[r0 // BLOCK + b, :len(cols)] = cols == 0
        a0 = np.searchsorted(yo, r0); a1 = np.searchsorted(yo, r1)
        if a1 > a0:
            ii = order[a0:a1]
            xc = np.round(xp[ii]).astype(int); yc = np.round(yp[ii]).astype(int)
            win = lum[(yc[:, None, None] - lo + oy[None]), (xc[:, None, None] + ox[None])].astype(float)   # (n,25,25)
            mx = rgb[(yc[:, None, None] - lo + oy[None]), (xc[:, None, None] + ox[None])].max(3)           # max channel
            border = np.concatenate([win[:, 0, :], win[:, -1, :], win[:, :, 0], win[:, :, -1]], axis=1)
            bg = np.median(border, axis=1); bsd = 1.4826 * np.median(np.abs(border - bg[:, None]), axis=1)
            s = win - bg[:, None, None]
            # starting point: maximum of the Gaussian-smoothed (sigma 2 px) window within SEARCH px of the prediction.
            # (Nearly every Gaia star is clipped at 255 in the display stretch, so the raw maximum is a plateau and its
            # first pixel is biased to the upper left; smoothing finds the middle of the plateau.)
            sm = gaussian_filter(np.clip(s, 0, None), sigma=(0, 2.0, 2.0), mode="nearest")
            cen = sm[:, HALF - SEARCH:HALF + SEARCH + 1, HALF - SEARCH:HALF + SEARCH + 1]
            flat = cen.reshape(len(ii), -1); am = flat.argmax(1)
            py = am // (2 * SEARCH + 1) - SEARCH; px = am % (2 * SEARCH + 1) - SEARCH
            peak = s[np.arange(len(ii)), py + HALF, px + HALF]
            cx = px.astype(float); cy = py.astype(float)
            for it in range(20):
                wgt = np.exp(-((ox[None] - cx[:, None, None]) ** 2 + (oy[None] - cy[:, None, None]) ** 2) / (2 * 2.5 ** 2))
                sw = np.clip(s, 0, None) * wgt
                tot = sw.sum((1, 2)) + 1e-9
                cx = (sw * ox[None]).sum((1, 2)) / tot; cy = (sw * oy[None]).sum((1, 2)) / tot
            # size of the clipped plateau (pixels at >= 250 in any channel within 5 px of the centroid)
            nsat = ((mx >= 250) & (np.hypot(ox[None] - cx[:, None, None], oy[None] - cy[:, None, None]) <= 5)).sum((1, 2))
            pkmax = mx[np.arange(len(ii)), py + HALF, px + HALF]
            rec.append(pd.DataFrame(dict(source_id=g.source_id.values[ii], G=G[ii], ra=ra[ii], dec=dec[ii], xpred=xp[ii], ypred=yp[ii],
                                         xmeas=xc + cx, ymeas=yc + cy, peak=peak, bg=bg, bsd=bsd, pkmax=pkmax, nsat=nsat,
                                         drift=np.hypot(cx - px, cy - py))))
        print("rows %d-%d  %d stars  %.0fs" % (r0, r1, a1 - a0, time.time() - t0), flush=True)
    m = pd.concat(rec, ignore_index=True)
    m.to_parquet(MATCH)
    np.savez_compressed(os.path.join(W, "coverage_mask.npz"), blank=blank, block=BLOCK)
m = pd.read_parquet(MATCH)
blank = np.load(os.path.join(W, "coverage_mask.npz"))["blank"]
print("measured", len(m), "; blank blocks %.3f of image" % blank[:NY // BLOCK, :NX // BLOCK].mean())

# ------------------------------------------------------------------ selection of usable stars
dx = m.xmeas - m.xpred; dy = m.ymeas - m.ypred
print("fraction of measured stars whose core reaches >= 250 in a channel (display-clipped): %.3f" % (m.pkmax >= 250).mean())
# Truly unclipped Gaia stars are too few (the stretch clips essentially every star with G < 20), so clipped stars are
# used: the clipped core is symmetric and the weighted centroid is taken over a 2.5 px Gaussian.  Faint end only (G >= 18)
# to keep diffraction spikes and plateau size small; the brighter stars are kept as an independent check of magnitude terms.
good = (m.peak > 60) & (m.peak > 8 * m.bsd) & (m.drift < 2.0) & (m.bg > 0) & (m.G >= 18)
print("usable (G >= 18, bright enough above the local background, stable centroid):", int(good.sum()))
u = m[good].reset_index(drop=True)
dx = (u.xmeas - u.xpred).values; dy = (u.ymeas - u.ypred).values
med = (float(np.median(dx)), float(np.median(dy)))
print("AVM residual medians (px): dx=%.3f dy=%.3f ; robust sd: %.3f %.3f" % (med[0], med[1], 1.4826 * np.median(np.abs(dx - med[0])), 1.4826 * np.median(np.abs(dy - med[1]))))
core = np.hypot(dx - med[0], dy - med[1]) < 2.0            # reject mismatches (wrong star picked up)
u = u[core].reset_index(drop=True)
print("within 2 px of the median offset:", len(u))
xi, eta = tan_forward(u.ra.values, u.dec.values, w0.crval)
xm = u.xmeas.values; ym = u.ymeas.values
rng = np.random.default_rng(20261211)
half = rng.random(len(u)) < 0.5
SC = 20000.0


def fit(order, tr):
    """Fit pixel = crpix + CDinv*(xi,eta) [+ poly(u,v)] on rows tr with 3-sigma clipping.  Returns ImageWCS."""
    keep = tr.copy()
    for it in range(4):
        A = np.c_[np.ones(keep.sum()), xi[keep], eta[keep]]
        cxf = np.linalg.lstsq(A, xm[keep], rcond=None)[0]; cyf = np.linalg.lstsq(A, ym[keep], rcond=None)[0]
        cdi = np.array([[cxf[1], cxf[2]], [cyf[1], cyf[2]]]); cd = np.linalg.inv(cdi)
        wc = ImageWCS(w0.crval, [cxf[0], cyf[0]], cd)
        if order >= 2:
            # linear part and polynomial fitted together by alternating (2 passes suffice: the terms are nearly orthogonal)
            for rep in range(3):
                ulin = cdi[0, 0] * xi + cdi[0, 1] * eta; vlin = cdi[1, 0] * xi + cdi[1, 1] * eta
                T = poly_terms(ulin[keep] / SC, vlin[keep] / SC, order)
                ax = np.linalg.lstsq(T, xm[keep] - (ulin[keep] + wc.crpix[0]), rcond=None)[0]
                ay = np.linalg.lstsq(T, ym[keep] - (vlin[keep] + wc.crpix[1]), rcond=None)[0]
                wc.poly = dict(order=order, scale=SC, ax=ax.tolist(), ay=ay.tolist())
                px_, py_ = poly_only(wc, ulin, vlin)
                cxf = np.linalg.lstsq(A, (xm - px_)[keep], rcond=None)[0]; cyf = np.linalg.lstsq(A, (ym - py_)[keep], rcond=None)[0]
                cdi = np.array([[cxf[1], cxf[2]], [cyf[1], cyf[2]]]); cd = np.linalg.inv(cdi)
                wc = ImageWCS(w0.crval, [cxf[0], cyf[0]], cd, wc.poly)
        rx, ry = resid(wc)
        s = 1.4826 * np.median(np.abs(np.r_[rx[keep] - np.median(rx[keep]), ry[keep] - np.median(ry[keep])]))
        keep = tr & (np.hypot(rx, ry) < 3 * np.sqrt(2) * s)
    return wc, keep


def poly_only(wc, ulin, vlin):
    T = poly_terms(ulin / SC, vlin / SC, wc.poly["order"])
    return T @ np.asarray(wc.poly["ax"]), T @ np.asarray(wc.poly["ay"])


def resid(wc):
    px_, py_ = wc.world2pix(u.ra.values, u.dec.values)
    return xm - px_, ym - py_


def stats(rx, ry, sel):
    r = np.hypot(rx[sel], ry[sel])
    s = 1.4826 * np.median(np.abs(np.r_[rx[sel] - np.median(rx[sel]), ry[sel] - np.median(ry[sel])]))
    cl = r < 3 * np.sqrt(2) * s
    return dict(n=int(sel.sum()), n_clipped=int(cl.sum()), rms_x=float(np.sqrt(np.mean(rx[sel][cl] ** 2))), rms_y=float(np.sqrt(np.mean(ry[sel][cl] ** 2))),
                rms_radial=float(np.sqrt(np.mean(r[cl] ** 2))), robust_sd_per_axis=float(s), med_x=float(np.median(rx[sel])), med_y=float(np.median(ry[sel])))


report = dict(n_measured=int(len(m)), n_usable=int(good.sum()), n_core=int(len(u)), avm_median_offset_px=med, models={})
rx, ry = resid(w0)
report["models"]["AVM_as_given"] = stats(rx, ry, ~half)
ws = ImageWCS(w0.crval, [w0.crpix[0] + np.median(rx[half]), w0.crpix[1] + np.median(ry[half])], w0.cd)
rx, ry = resid(ws); report["models"]["AVM_plus_shift"] = stats(rx, ry, ~half)
fits = {}
for order in (1, 2, 3, 4, 5):
    wc, keep = fit(order, half)
    rx, ry = resid(wc)
    name = "TAN_linear" if order == 1 else "TAN_poly%d" % order
    report["models"][name] = dict(train=stats(rx, ry, half), heldout=stats(rx, ry, ~half))
    fits[order] = wc
    print(name, "held-out rms/axis (px): %.4f %.4f  robust sd %.4f" % (report["models"][name]["heldout"]["rms_x"], report["models"][name]["heldout"]["rms_y"], report["models"][name]["heldout"]["robust_sd_per_axis"]))
# choose order
ho = {o: report["models"]["TAN_linear" if o == 1 else "TAN_poly%d" % o]["heldout"]["rms_radial"] for o in fits}
chosen = 1
for o in (2, 3, 4, 5):
    if ho[o] < 0.98 * ho[chosen]:
        chosen = o
report["chosen_order"] = chosen
# final fit on all stars with the chosen order
allsel = np.ones(len(u), bool)
wf, keep = fit(chosen, allsel)
rx, ry = resid(wf)
st = stats(rx, ry, allsel)
scale = float(np.sqrt(abs(np.linalg.det(wf.cd))) * 3600)
st["scale_arcsec_per_px"] = scale
st["rms_x_arcsec"] = st["rms_x"] * scale; st["rms_y_arcsec"] = st["rms_y"] * scale; st["rms_radial_arcsec"] = st["rms_radial"] * scale
report["final"] = st
# residual map on a 12 x 8 grid
gx = np.clip((xm / (NX / 12)).astype(int), 0, 11); gy = np.clip((ym / (NY / 8)).astype(int), 0, 7)
cells = []
for j in range(8):
    for i in range(12):
        c = keep & (gx == i) & (gy == j)
        if c.sum() >= 30:
            cells.append(dict(i=i, j=j, n=int(c.sum()), med_dx=float(np.median(rx[c])), med_dy=float(np.median(ry[c])),
                              rms=float(np.sqrt(np.mean(rx[c] ** 2 + ry[c] ** 2)))))
report["cells_12x8"] = cells
report["cell_median_offset_max_px"] = float(max(np.hypot(c["med_dx"], c["med_dy"]) for c in cells))
report["cell_median_offset_rms_px"] = float(np.sqrt(np.mean([c["med_dx"] ** 2 + c["med_dy"] ** 2 for c in cells])))
report["cell_rms_range_px"] = [float(min(c["rms"] for c in cells)), float(max(c["rms"] for c in cells))]
# residual vs magnitude
bins = [(16, 17), (17, 18), (18, 19), (19, 20)]
report["rms_radial_by_G"] = {"%d-%d" % b: float(np.sqrt(np.mean((rx ** 2 + ry ** 2)[keep & (u.G.values >= b[0]) & (u.G.values < b[1])]))) for b in bins}
# independent check on the brighter stars that were held out of the fit (G < 18; larger clipped plateaus and spikes)
chk = m[(m.peak > 60) & (m.peak > 8 * m.bsd) & (m.bg > 0) & (m.G < 18)]
px_, py_ = wf.world2pix(chk.ra.values, chk.dec.values)
cdx = chk.xmeas.values - px_; cdy = chk.ymeas.values - py_
report["heldout_bright_by_G"] = {}
for b in [(16, 16.5), (16.5, 17), (17, 17.5), (17.5, 18)]:
    k = (chk.G.values >= b[0]) & (chk.G.values < b[1]) & (np.hypot(cdx, cdy) < 3)
    report["heldout_bright_by_G"]["%g-%g" % b] = dict(n=int(k.sum()), med_dx=float(np.median(cdx[k])), med_dy=float(np.median(cdy[k])),
        robust_sd=float(1.4826 * np.median(np.abs(np.r_[cdx[k] - np.median(cdx[k]), cdy[k] - np.median(cdy[k])]))), frac_within_1px=float((np.hypot(cdx, cdy)[(chk.G.values >= b[0]) & (chk.G.values < b[1])] < 1).mean()))
print("held-out bright stars:", json.dumps(report["heldout_bright_by_G"]))
# geometry of the refined solution
cen = [float(v) for v in wf.pix2world((NX - 1) / 2, (NY - 1) / 2)]
corners = [[float(v) for v in wf.pix2world(cx, cy)] for cx, cy in [(-0.5, -0.5), (NX - 0.5, -0.5), (NX - 0.5, NY - 0.5), (-0.5, NY - 0.5)]]
ra_u, dec_u = wf.pix2world((NX - 1) / 2, (NY - 1) / 2 - 100)
ddx, ddy = local_xy(ra_u, dec_u, cen[0], cen[1])
pa_up = float(np.degrees(np.arctan2(ddx, ddy)) % 360)
parity = float(np.sign(np.linalg.det(wf.cd)))
report["refined"] = dict(center_radec=cen, corners_radec=corners, pa_image_up_deg_EofN=pa_up, det_sign_array_coords=parity, scale_arcsec_per_px=scale)
report["avm_vs_refined_shift_px"] = [wf.crpix[0] - w0.crpix[0], wf.crpix[1] - w0.crpix[1]]
json.dump(report, open(os.path.join(W, "wcs_fit_report.json"), "w"), indent=1)
out = dict(description="WCS of the Roman 'Carina Nebula Complex' release image (STScI 2026-211a), full-resolution 45680 x 28406 px. "
           "Array convention: x = 0-based column, y = 0-based row from the TOP. (xi,eta)[deg] = CD @ (x - crpix_x, y - crpix_y); TAN about crval. "
           "If poly is present it is a correction (pixels) added to the linear prediction when going sky -> pixel, in terms u^i v^j of (u,v)/scale.",
           epoch_of_reference_positions=EPOCH_IMG, avm=a["array_wcs"], refined=wf.to_json(),
           fit=dict(n_stars=st["n_clipped"], rms_x_px=st["rms_x"], rms_y_px=st["rms_y"], rms_radial_px=st["rms_radial"],
                    rms_radial_arcsec=st["rms_radial_arcsec"], chosen_order=chosen,
                    cell_median_offset_max_px=report["cell_median_offset_max_px"]),
           center_radec=cen, corners_radec=corners, pa_image_up_deg_EofN=pa_up, scale_arcsec_per_px=scale, credit=page_credit() or a["credit"], credit_release_page=page_credit(), credit_in_image_xmp=a["credit"])
json.dump(out, open(os.path.join(DELIV, "roman_release_wcs.json"), "w"), indent=1)
# FITS header (FITS convention: 1-based, y counted from the BOTTOM row; i.e. for the image flipped vertically as FITS readers show it)
cdf = wf.cd.copy(); cdf[:, 1] *= -1
hdr = ["WCSAXES =                    2", "NAXIS1  = %20d" % NX, "NAXIS2  = %20d" % NY, "CTYPE1  = 'RA---TAN'", "CTYPE2  = 'DEC--TAN'",
       "CRVAL1  = %20.10f" % wf.crval[0], "CRVAL2  = %20.10f" % wf.crval[1],
       "CRPIX1  = %20.4f" % (wf.crpix[0] + 1), "CRPIX2  = %20.4f" % (NY - wf.crpix[1]),
       "CD1_1   = %20.12E" % cdf[0, 0], "CD1_2   = %20.12E" % cdf[0, 1], "CD2_1   = %20.12E" % cdf[1, 0], "CD2_2   = %20.12E" % cdf[1, 1],
       "RADESYS = 'ICRS'", "DATEREF = '2026-10-23'",
       "COMMENT Roman release image STScI 2026-211a (Carina Nebula Complex / Gum 31), 45680 x 28406 px.",
       "COMMENT FITS pixel convention: 1-based, NAXIS2 counted from the BOTTOM row of the picture.",
       "COMMENT Array (top-down, 0-based) pixel: x = X_fits - 1, y = NAXIS2 - Y_fits.",
       "COMMENT Fitted to %d Gaia DR3 stars propagated to 2026.81; rms %.3f px (%.4f arcsec) radial." % (st["n_clipped"], st["rms_radial"], st["rms_radial_arcsec"]),
       "COMMENT Linear TAN terms only." + ("" if chosen == 1 else " A polynomial of order %d is given in roman_release_wcs.json." % chosen)]
open(os.path.join(DELIV, "roman_release_wcs_fits_header.txt"), "w").write("\n".join(hdr) + "\n")
print(json.dumps({k: report[k] for k in ("chosen_order", "final", "cell_median_offset_max_px", "cell_median_offset_rms_px", "cell_rms_range_px", "rms_radial_by_G", "refined", "avm_vs_refined_shift_px")}, indent=1))

# ------------------------------------------------------------------ figure
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(17, 5.2))
k = keep
ax[0].hist2d(rx[k], ry[k], bins=80, range=[[-0.6, 0.6], [-0.6, 0.6]], cmap="Greys")
ax[0].set_xlabel("x residual (px)"); ax[0].set_ylabel("y residual (px)")
ax[0].set_title("Measured - predicted, %d stars\nrms %.3f px = %.1f mas (radial)" % (k.sum(), st["rms_radial"], 1000 * st["rms_radial_arcsec"]))
ax[0].set_aspect("equal")
for c in cells:
    x0 = (c["i"] + 0.5) * NX / 12; y0 = (c["j"] + 0.5) * NY / 8
    ax[1].arrow(x0, y0, c["med_dx"] * 8000, c["med_dy"] * 8000, head_width=250, color="k", length_includes_head=True)
ax[1].arrow(2000, 26500, 0.1 * 8000, 0, head_width=250, color="C3", length_includes_head=True); ax[1].text(3100, 26600, "0.1 px", color="C3", va="center")
ax[1].set_xlim(0, NX); ax[1].set_ylim(NY, 0); ax[1].set_aspect("equal"); ax[1].set_xlabel("x (px)"); ax[1].set_ylabel("y (px)")
ax[1].set_title("Median residual per cell (12 x 8 grid)")
ax[2].plot(u.G.values[k][::10], np.hypot(rx, ry)[k][::10], ",", color="0.4")
ax[2].set_xlabel("Gaia G (mag)"); ax[2].set_ylabel("radial residual (px)"); ax[2].set_ylim(0, 1.0)
ax[2].set_title("Residual vs magnitude (every 10th star)")
fig.tight_layout(); fig.savefig(os.path.join(DELIV, "wcs_residuals.png"), dpi=150)
