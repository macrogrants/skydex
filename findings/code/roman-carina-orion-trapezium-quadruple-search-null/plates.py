"""Plate-making functions: clean and annotated crops of the Roman release image, the kinematic / CMD diagnostic
panel, and the calibrated-pixel (L2) panel.

Inputs : work/trapezium/images/release/carina_fullres.tif, deliverables/roman_release_wcs.json, Gaia table (via quartets.Cat)
Outputs: PNG files written by the caller (12_plates.py).      Run: not run directly.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from PIL import Image
import warnings

LAB = "ABCD"
_im = None


def image():
    global _im
    if _im is None: _im = ReleaseImage()
    return _im


def order_by_G(cat, idx):
    idx = np.asarray(idx); return idx[np.argsort(cat.G[idx])]


def sky_axes_px(wcs):
    """Unit vectors (in array pixel coordinates, x right, y down) of East and North, and px per arcsec."""
    e = wcs.cdi[:, 0]; n = wcs.cdi[:, 1]
    s = 1.0 / (np.sqrt(abs(np.linalg.det(wcs.cd))) * 3600)
    return e / np.hypot(*e), n / np.hypot(*n), s


def crop_plates(cat, idx, out_clean, out_annot, title, dpc, fov_arcsec=None, credit="", note="", wcs_rms_px=None, pm_scale=None):
    """idx: four catalogue indices ordered A..D.  Writes the clean crop (native pixels, lossless) and the annotated plate."""
    wcs = cat.wcs
    x = cat.xpix[idx]; y = cat.ypix[idx]
    xc, yc = x.mean(), y.mean()
    R4px = np.hypot(x - xc, y - yc).max()
    scale = np.sqrt(abs(np.linalg.det(wcs.cd))) * 3600           # arcsec / px
    if fov_arcsec is None:
        fov_arcsec = max(30.0, 6.0 * R4px * scale)
    half = int(round(fov_arcsec / scale / 2))
    crop, c0, r0 = image().cutout(xc, yc, half)
    Image.fromarray(crop).save(out_clean)                       # native-resolution lossless crop
    up = 6 if crop.shape[0] < 500 else 4
    big = Image.fromarray(crop).resize((crop.shape[1] * up, crop.shape[0] * up), Image.LANCZOS)
    big.save(out_clean.replace(".png", "_x%d.png" % up))
    # ---------------- annotated
    e, n, pxas = sky_axes_px(wcs)
    dpmra = cat.pmra[idx] - np.mean(cat.pmra[idx]); dpmde = cat.pmdec[idx] - np.mean(cat.pmdec[idx])
    sub = "Roman WFI release image (STScI 2026-211a), crop %.0f\" x %.0f\" at 0.11\"/px, native orientation. %s" % (fov_arcsec, fov_arcsec, note)
    pm_scale = _annotate(crop, c0, r0, x, y, e, n, scale, dpmra, dpmde, dpc, title, sub, ("Credit: " + credit) if credit else "", out_annot, pm_scale=pm_scale)
    return dict(xc=float(xc), yc=float(yc), half=half, fov_arcsec=float(fov_arcsec), pm_scale=float(pm_scale))


def _annotate(crop, c0, r0, x, y, e, n, scale, dpmra, dpmde, dpc, title, sub, credit, out_annot, pm_scale=None, cmap=None, labels=LAB, extra=None):
    """Annotated plate.  crop: image array (rows down); (c0, r0): pixel coordinates of its upper-left pixel; x, y: star pixel
    coordinates; e, n: unit vectors of East and North in (x right, y down) pixel axes; scale: arcsec/px; dpmra, dpmde:
    proper motions relative to the group mean (mas/yr)."""
    nst = len(x)
    xc, yc = np.mean(x), np.mean(y)
    half = crop.shape[0] // 2
    fov_arcsec = crop.shape[0] * scale
    fig = plt.figure(figsize=(8, 8.6), dpi=300)
    ax = fig.add_axes([0.02, 0.012, 0.96, 0.893])
    ax.imshow(crop, origin="upper", interpolation="lanczos" if cmap is None else "nearest", cmap=cmap, extent=[c0 - 0.5, c0 + crop.shape[1] - 0.5, r0 + crop.shape[0] - 0.5, r0 - 0.5])
    ax.set_xticks([]); ax.set_yticks([])
    pmmax = max(np.nanmax(np.hypot(dpmra, dpmde)), 1e-3)
    if pm_scale is None:
        pm_scale = 0.18 * 2 * half / pmmax                    # px per mas/yr: longest arrow = 18% of the frame
    rc = max(5.0, 0.014 * 2 * half)
    for k in range(nst):
        ax.add_patch(plt.Circle((x[k], y[k]), rc, fill=False, color="k", lw=2.0, alpha=0.9)); ax.add_patch(plt.Circle((x[k], y[k]), rc, fill=False, color="#00e5ff", lw=1.0))
        if np.isfinite(dpmra[k]):
            vx = (dpmra[k] * e[0] + dpmde[k] * n[0]) * pm_scale; vy = (dpmra[k] * e[1] + dpmde[k] * n[1]) * pm_scale
            ax.annotate("", xy=(x[k] + vx, y[k] + vy), xytext=(x[k], y[k]), arrowprops=dict(arrowstyle="-|>", color="#ffd400", lw=1.6, shrinkA=0, shrinkB=0, path_effects=[matplotlib.patheffects.withStroke(linewidth=3.2, foreground="k")]))
        # label away from the centroid
        ux, uy = x[k] - xc, y[k] - yc; nrm = max(np.hypot(ux, uy), 1e-6)
        lx, ly = x[k] + ux / nrm * (rc + 0.035 * 2 * half), y[k] + uy / nrm * (rc + 0.035 * 2 * half)
        ax.text(lx, ly, labels[k], color="w", fontsize=15, fontweight="bold", ha="center", va="center",
                path_effects=[matplotlib.patheffects.withStroke(linewidth=2.5, foreground="k")])
    L = 2 * half
    x0, y0 = c0, r0
    # compass (upper right)
    cx, cy = x0 + 0.86 * L, y0 + 0.16 * L; la = 0.09 * L
    for v, lab in ((n, "N"), (e, "E")):
        ax.annotate("", xy=(cx + v[0] * la, cy + v[1] * la), xytext=(cx, cy), arrowprops=dict(arrowstyle="-|>", color="w", lw=1.6, path_effects=[matplotlib.patheffects.withStroke(linewidth=3.4, foreground="k")]))
        ax.text(cx + v[0] * la * 1.28, cy + v[1] * la * 1.28, lab, color="w", fontsize=12, ha="center", va="center", fontweight="bold",
                path_effects=[matplotlib.patheffects.withStroke(linewidth=2.5, foreground="k")])
    # scale bars (lower left): angular and physical
    bar_as = [b for b in (1, 2, 5, 10, 20) if b <= 0.3 * fov_arcsec][-1]
    bar_au = [b for b in (200, 500, 1000, 2000, 5000, 10000, 20000, 50000) if b / dpc <= 0.3 * fov_arcsec][-1]
    bx, by = x0 + 0.05 * L, y0 + 0.93 * L
    pe = [matplotlib.patheffects.withStroke(linewidth=2.5, foreground="k")]
    ax.plot([bx, bx + bar_as / scale], [by, by], color="w", lw=2.5, solid_capstyle="butt", path_effects=[matplotlib.patheffects.withStroke(linewidth=4.5, foreground="k")])
    ax.text(bx + bar_as / scale / 2, by - 0.018 * L, "%d\"" % bar_as, color="w", fontsize=11, ha="center", va="bottom", path_effects=pe)
    by2 = by - 0.075 * L
    ax.plot([bx, bx + bar_au / dpc / scale], [by2, by2], color="w", lw=2.5, solid_capstyle="butt", path_effects=[matplotlib.patheffects.withStroke(linewidth=4.5, foreground="k")])
    ax.text(bx + bar_au / dpc / scale / 2, by2 - 0.018 * L, "{:,} AU (d = {:,.0f} pc)".format(bar_au, dpc), color="w", fontsize=11, ha="left" if bar_au / dpc / scale < 0.2 * L else "center", va="bottom", path_effects=pe)
    # PM key (lower right)
    key = [v for v in (0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10) if v * pm_scale <= 0.2 * L][-1]
    kx, ky = x0 + 0.95 * L, y0 + 0.93 * L
    ax.annotate("", xy=(kx, ky), xytext=(kx - key * pm_scale, ky), arrowprops=dict(arrowstyle="-|>", color="#ffd400", lw=1.6, shrinkA=0, shrinkB=0, path_effects=[matplotlib.patheffects.withStroke(linewidth=3.2, foreground="k")]))
    ax.text(kx - key * pm_scale / 2, ky - 0.018 * L, "%g mas/yr (%.1f km/s)\nrelative to group mean" % (key, key * K * dpc / 1000), color="#ffd400", fontsize=9.5, ha="center", va="bottom", path_effects=pe)
    ax.set_xlim(x0 - 0.5, x0 + crop.shape[1] - 0.5); ax.set_ylim(y0 + crop.shape[0] - 0.5, y0 - 0.5)
    import textwrap
    fig.text(0.02, 0.992, title, fontsize=11.0 if len(title) < 88 else 9.5, va="top", ha="left", fontweight="bold")
    fig.text(0.02, 0.968, "\n".join(textwrap.wrap(sub, 150)[:3]), fontsize=6.6, va="top", ha="left", linespacing=1.25)
    if credit:
        fig.text(0.02, 0.925, "\n".join(textwrap.wrap(credit, 185)[:1]), fontsize=5.6, va="top", ha="left")
    fig.savefig(out_annot, dpi=300)
    plt.close(fig)
    return pm_scale


def l2_plates(cat, idx, prog, filt, out_clean, out_annot, title, dpc, fov_arcsec=40.0, note="", labels=LAB, which=0, stretch_pct=(20.0, 99.7)):
    """Plates from one calibrated Roman L2 detector image (no release raster for this field).
    Stars are placed with the image's own gwcs at Gaia positions moved to the exposure epoch.  Returns metadata."""
    import l2cut
    from astropy.time import Time
    ra = cat.df.ra.values[idx].astype(float); dec = cat.df.dec.values[idx].astype(float)
    cov = l2cut.covering(float(ra.mean()), float(dec.mean()), margin=int(fov_arcsec / 0.11 / 2) + 5, prog=prog)
    cov = cov[cov.filt == filt].sort_values("start").reset_index(drop=True)
    if not len(cov): raise RuntimeError("no %s exposure of program %s covers the field" % (filt, prog))
    r = cov.iloc[min(which, len(cov) - 1)]
    ep = Time(r.start).jyear
    pr = np.nan_to_num(cat.pmra[idx]); pd_ = np.nan_to_num(cat.pmdec[idx])
    rae, dece = propagate(ra, dec, pr, pd_, ep - EPOCH_GAIA)
    w = l2cut.detector_wcs(r.file)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = w.invert(rae, dece)
        xc, yc = float(np.mean(x)), float(np.mean(y))
        half = int(round(fov_arcsec / 0.11 / 2))
        c = l2cut.fetch_cutout(r.key_cal, xc, yc, half, want_dq=True)
        # local East / North unit vectors in detector pixels, and scale
        r0_, d0_ = w(xc, yc); d = 1.0 / 3600.0
        xe, ye = w.invert(r0_ + d / np.cos(np.radians(d0_)), d0_); xn, yn = w.invert(r0_, d0_ + d)
    e = np.array([xe - xc, ye - yc]); n = np.array([xn - xc, yn - yc])
    scale = 2.0 / (np.hypot(*e) + np.hypot(*n)); e = e / np.hypot(*e); n = n / np.hypot(*n)
    img = c["data"]; fin = np.isfinite(img)
    lo, hi = np.percentile(img[fin], stretch_pct)
    v = np.arcsinh((np.clip(img, lo, None) - lo) / max(hi - lo, 1e-6) * 30) / np.arcsinh(30 * (np.nanmax(img[fin]) - lo) / max(hi - lo, 1e-6))
    v = np.clip(np.nan_to_num(v), 0, 1)
    sat = (c["dq"] & 2) > 0
    v[~fin] = 1.0                                   # pixels without a valid value (saturated from the first reads) are drawn white
    g8 = (255 * v).astype("u1")
    x = np.asarray(x, float) - c["x0"]; y = np.asarray(y, float) - c["y0"]      # local cutout coordinates from here on
    flipped = (e[0] * n[1] - e[1] * n[0]) < 0       # detector frame is a mirror image of the sky: flip left-right
    if flipped:
        g8 = g8[:, ::-1].copy(); sat = sat[:, ::-1]
        x = g8.shape[1] - 1 - x; e = e * np.array([-1.0, 1.0]); n = n * np.array([-1.0, 1.0])
    nrot = 0
    while not (-n[1] >= abs(n[0])) and nrot < 3:    # rotate by 90 degrees until North is within 45 degrees of up
        Wd = g8.shape[1]
        g8 = np.rot90(g8).copy(); sat = np.rot90(sat)
        x, y = y, Wd - 1 - x
        e = np.array([e[1], -e[0]]); n = np.array([n[1], -n[0]]); nrot += 1
    Image.fromarray(g8).save(out_clean)
    up = 6 if g8.shape[0] < 500 else 4
    Image.fromarray(g8).resize((g8.shape[1] * up, g8.shape[0] * up), Image.LANCZOS).save(out_clean.replace(".png", "_x%d.png" % up))
    dpmra = cat.pmra[idx] - np.nanmean(cat.pmra[idx]); dpmde = cat.pmdec[idx] - np.nanmean(cat.pmdec[idx])
    nsat = [int(sat[max(0, int(round(y[k])) - 1):int(round(y[k])) + 2, max(0, int(round(x[k])) - 1):int(round(x[k])) + 2].sum()) for k in range(len(idx))]
    orient = "detector pixel grid" + (", flipped left-right to sky parity" if flipped else "") + ((", rotated by %d deg" % (90 * nrot)) if nrot else "")
    sub = ("Roman WFI calibrated (L2) image %s, %s, exposure start %s UTC, %.0f s; crop %.0f\" x %.0f\" at %.3f\"/px, %s, asinh stretch. "
           "White: pixels with no valid value (%.1f%% of the crop); the L2 SATURATED flag is set on %.0f%% of the crop (slopes there come from the early reads). %s"
           % (r.file, filt.upper(), str(r.start)[:19], float(r.exptime), fov_arcsec, fov_arcsec, scale, orient, 100 * (~fin).mean(), 100 * sat.mean(), note))
    _annotate(np.dstack([g8] * 3), 0, 0, np.asarray(x), np.asarray(y), e, n, scale, dpmra, dpmde, dpc, title, sub,
              "Data: Roman WFI program %s, public calibrated image from the STScI public bucket (stpubdata/roman/public/%s/L2); this is not a release image and carries no release credit line." % (prog, prog), out_annot, labels=labels)
    return dict(file=r.file, key_cal=r.key_cal, filt=filt, start=str(r.start), exptime=float(r.exptime), x_plate=[float(v_) for v_ in x], y_plate=[float(v_) for v_ in y],
                cutout_x0=int(c["x0"]), cutout_y0=int(c["y0"]), scale=float(scale), n_saturated_px_3x3=nsat, n_exposures_in_filter=int(len(cov)), orientation=orient,
                frac_no_valid_value=float((~fin).mean()), frac_flagged_saturated=float(sat.mean()))


import matplotlib.patheffects  # noqa: E402


def diagnostic_panel(cat, idx, out, title, dpc, kin_row=None, radius_arcsec=120.0, nir=None, labels=LAB):
    """(pmra,pmdec), (plx,pmra), (plx,pmdec) and CMD for the four stars against Gaia stars within `radius_arcsec`."""
    cat.trees()
    cx, cy = cat.X[idx].mean(), cat.Y[idx].mean()
    near = np.array(cat.treeall.query_ball_point([cx, cy], radius_arcsec), int)
    near = near[~np.isin(near, idx)]
    n1 = near[cat.s1[near]]
    gf = np.nanmax(cat.G[idx])
    win = n1[cat.G[n1] <= gf + 1.5]
    good = n1[(cat.eplx[n1] < 0.15)]
    fig, axs = plt.subplots(1, 4, figsize=(17.5, 4.7), dpi=200)
    cols = ["#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e", "#8c564b"]
    def base(ax, xa, ya, xl, yl):
        ax.plot(xa[n1], ya[n1], ".", color="0.82", ms=3, zorder=1, label="Gaia DR3 5/6-par. within %g' (N=%d)" % (radius_arcsec / 60, len(n1)))
        ax.plot(xa[win], ya[win], ".", color="0.45", ms=4.5, zorder=2, label="of these, G <= G(faintest)+1.5 (N=%d)" % len(win))
        ax.set_xlabel(xl); ax.set_ylabel(yl)
    xe = {"plx": cat.eplx, "pmra": cat.epmra, "pmdec": cat.epmdec}
    for ax, (a, b, la, lb) in zip(axs[:3], [("pmra", "pmdec", r"$\mu_{\alpha*}$ (mas/yr)", r"$\mu_\delta$ (mas/yr)"),
                                            ("plx", "pmra", "parallax (mas)", r"$\mu_{\alpha*}$ (mas/yr)"),
                                            ("plx", "pmdec", "parallax (mas)", r"$\mu_\delta$ (mas/yr)")]):
        xa = getattr(cat, a); ya = getattr(cat, b)
        base(ax, xa, ya, la, lb)
        for k, i in enumerate(idx):
            ax.errorbar(xa[i], ya[i], xerr=xe[a][i], yerr=xe[b][i], fmt="o", color=cols[k], ms=6, capsize=2.5, zorder=5, label="%s  G=%.2f" % (labels[k], cat.G[i]))
        mx, my = np.mean(xa[idx]), np.mean(ya[idx])
        sx = max(6 * np.max(xe[a][idx]), 1.6 * np.ptp(xa[idx]), 0.6 if a != "plx" else 0.35); sy = max(6 * np.max(xe[b][idx]), 1.6 * np.ptp(ya[idx]), 0.6)
        ax.set_xlim(mx - sx, mx + sx); ax.set_ylim(my - sy, my + sy)
        if a == "plx": ax.axvline(1000.0 / dpc, color="k", lw=0.6, ls=":", zorder=0)
    axs[0].legend(fontsize=6.5, loc="lower right", framealpha=0.85)
    if kin_row is not None:
        s = kin_row["sig_int"]
        axs[0].add_patch(Ellipse((kin_row["mean_pmra"], kin_row["mean_pmdec"]), 4 * s, 4 * s, fill=False, color="k", lw=0.8, ls="--", zorder=4))
        axs[0].text(0.03, 0.955, "dashed: 2 x internal floor (%.2f mas/yr = 2 km/s)" % s, transform=axs[0].transAxes, fontsize=6.5)
    # CMD
    ax = axs[3]
    bprp = cat.df.bp_rp.values.astype(float) if "bp_rp" in cat.df else np.full(cat.n, np.nan)
    ax.plot(bprp[n1], cat.G[n1], ".", color="0.82", ms=3)
    ax.plot(bprp[win], cat.G[win], ".", color="0.45", ms=4.5)
    for k, i in enumerate(idx):
        ax.plot(bprp[i], cat.G[i], "o", color=cols[k], ms=7, zorder=5)
        ax.text(bprp[i] + 0.06, cat.G[i], labels[k], fontsize=9, va="center")
    # zero-age main sequence from the Pecaut & Mamajek table at the adopted distance, A_V = 0 and 2
    try:
        import photom
        t = photom.mamajek().dropna(subset=["Bp-Rp", "M_G"])
        dm = 5 * np.log10(dpc / 10)
        for av, ls in ((0, "-"), (2, "--")):
            ax.plot(t["Bp-Rp"] + (photom.KBP - photom.KRP) * av, t["M_G"] + dm + photom.KG * av, ls, color="C1", lw=0.9, label="MS (P&M table), d=%.0f pc, A_V=%d" % (dpc, av))
        ax.legend(fontsize=6.5, loc="lower left")
    except Exception as ex:
        print("no MS overlay:", ex)
    ax.set_xlabel("BP - RP (mag)"); ax.set_ylabel("G (mag)")
    ax.set_xlim(-0.6, 4.0); ax.set_ylim(21, min(6, np.nanmin(cat.G[idx]) - 2))
    fig.suptitle(title, fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out, dpi=200); plt.close(fig)
    return dict(n_field_5p=int(len(n1)), n_in_window=int(len(win)))
