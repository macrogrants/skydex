"""Do the L3 coadds preserve diffuse light?  Direct test on a catalogued diffuse dwarf: the flux inside a fixed circular
aperture (radius 2 Re, sky from the median of an annulus 3-5 Re, same procedure everywhere) is measured in the visit coadd
and in each single L2 exposure that covers the object. The same sky apertures are used in both, so sources inside them cancel;
the scatter of (exposure - coadd) over 8 comparison apertures around the object gives the error.
usage: a19_coadd_vs_exposure.py <tag> <prog> <visit> <filt> <id> [<id> ...]      output: work/dwarfgal/<tag>/coadd_vs_exposure.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, io, re, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); import dwlib, calio, l3io
SR = (np.pi / 648000) ** 2          # steradian per arcsec2
def aper(im, x0, y0, rap, rin, rout):
    """sum of (I - sky) over the aperture, in image units x pixels; radii in pixels; non-finite pixels are replaced by the aperture mean"""
    yy, xx = np.ogrid[:im.shape[0], :im.shape[1]]; r = np.hypot(yy - y0, xx - x0); a = im[r < rap]; s = im[(r > rin) & (r < rout)]
    if np.isfinite(a).mean() < 0.9 or np.isfinite(s).mean() < 0.5: return np.nan
    return (np.nanmean(a) - np.nanmedian(s)) * (r < rap).sum()
OFF = [(0.0, 0.0)] + [(7.5 * np.cos(t), 7.5 * np.sin(t)) for t in np.arange(10) * np.pi / 5]       # sky offsets (east, north) in units of Re
def fluxes(im, xy, pix, re_as): return np.array([aper(im, x, y, 2 * re_as / pix, 3 * re_as / pix, 5 * re_as / pix) for x, y in xy]) * pix ** 2 * SR * 1e12     # microjansky
if __name__ == "__main__":
    tag, prog, visit, filt = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; W = dwlib.W + "/" + tag; F = pd.read_csv(W + "/fits_b16.csv"); L = []; allr = []
    def P(s): L.append(s); print(s, flush=True)
    D = pd.read_parquet("work/dwarfgal/hosts/detectors.parquet"); C = dwlib.cells_new(prog); C = C[C.visit == visit]
    for cid in sys.argv[5:]:
        f = F[F.id == cid].iloc[0]; ra, de, re_as = float(f.fit_ra), float(f.fit_dec), float(f.re_as); cd = np.cos(np.radians(de)); sky = [(ra + a * re_as / 3600 / cd, de + b * re_as / 3600) for a, b in OFF]
        P("%s at %.5f %.5f, Re %.2f arcsec, fitted <mu>e %.2f, fitted total %.2f AB; aperture radius %.1f arcsec; 10 comparison apertures %.0f arcsec away" % (cid, ra, de, re_as, f.mu_e_mean, f.mtot, 2 * re_as, 7.5 * re_as))
        c, cell, (x, y) = dwlib.coadd_cutout(prog, visit, ra, de, max(13 * re_as, 80.0)); r = C[C.cell == cell].iloc[0].to_dict(); w = dwlib.cellwcs(r); pc = w.all_world2pix(sky, 0); pc = pc - pc[0] + [x, y]; fc = fluxes(np.array(c, "f8"), pc, 0.055, re_as)
        P("   coadd cell %s: flux %.2f uJy; the comparison apertures: %s" % (cell, fc[0], np.round(fc[1:], 1).tolist()))
        d = D[D.visit.astype(str).str.endswith(visit) & (D.filt.astype(str).str.lower() == filt) & (np.abs(D.decc - de) < 0.12) & (np.abs(D.rac - ra) * cd < 0.12)]
        for q in d.itertuples():
            stem = "roman/public/%d/L2/%s_wfi%02d_%s" % (prog, q.exp, int(q.det), filt)
            with l3io.slot(): g = requests.get(dwlib.B.split("roman/")[0] + stem.replace("/L2/", "/L4/") + "_cat.parquet", headers=dwlib.UA, timeout=300)
            if g.status_code != 200: continue
            T = pd.read_parquet(io.BytesIO(g.content)); dx = (T.ra_centroid - ra) * cd * 3600; dy = (T.dec_centroid - de) * 3600; m = (np.hypot(dx, dy) < 150) & np.isfinite(T.x_centroid) & np.isfinite(T.y_centroid)
            if m.sum() < 20: continue
            A = np.c_[dx[m], dy[m], np.ones(m.sum())]; cx = np.linalg.lstsq(A, T.x_centroid[m].values, rcond=None)[0]; cy = np.linalg.lstsq(A, T.y_centroid[m].values, rcond=None)[0]; pix = 1 / np.sqrt(abs(cx[0] * cy[1] - cx[1] * cy[0]))
            pl = np.array([[cx[0] * a * re_as + cx[1] * b * re_as + cx[2], cy[0] * a * re_as + cy[1] * b * re_as + cy[2]] for a, b in OFF]); h = 5.2 * re_as / pix
            if pl[0].min() < h or pl[0].max() > 4088 - h: P("   %s wfi%02d: object at pixel (%.0f, %.0f), too close to the detector edge; skipped" % (q.exp, int(q.det), pl[0, 0], pl[0, 1])); continue
            hd = calio._rng(stem + "_cal.asdf", 0, 400000).decode("latin1"); conv = float(re.search(r"conversion_megajanskys: ([0-9.eE+-]+)", hd).group(1)); fstep = re.search(r"flux: ([A-Z/]+)", hd).group(1)
            out, meta = calio.read_cal(stem + "_cal.asdf", names=("data", "dq")); im = np.array(out["data"], "f8") * (conv if fstep != "COMPLETE" else 1.0); im[out["dq"] != 0] = np.nan
            fe = fluxes(im, pl, pix, re_as)
            # compact sources of the exposure catalogue (psf flux 3-200 uJy, not extended, within 78 arcsec): 1 arcsec apertures in both images
            k = (np.hypot(dx, dy) < 78) & np.isfinite(T.x_centroid) & (T.psf_flux > 3e3) & (T.psf_flux < 2e5) & (T.is_extended == False) & (np.hypot(dx, dy) > 3 * re_as); sk = np.c_[ra + dx[k] / 3600 / cd, de + dy[k] / 3600]; pcs = w.all_world2pix(sk, 0) - w.all_world2pix([[ra, de]], 0)[0] + [x, y]
            rc = []
            for (xl, yl), (xc, yc) in zip(np.c_[T.x_centroid[k], T.y_centroid[k]], pcs):
                a1 = aper(im, xl, yl, 1.0 / pix, 2.0 / pix, 3.0 / pix) * pix ** 2; a2 = aper(np.array(c, "f8"), xc, yc, 1.0 / 0.055, 2.0 / 0.055, 3.0 / 0.055) * 0.055 ** 2
                if np.isfinite(a1) and np.isfinite(a2) and a2 > 0 and 30 < xc < c.shape[1] - 30 and 30 < yc < c.shape[0] - 30: rc.append(a1 / a2)
            Rc = np.median(rc) if len(rc) >= 5 else np.nan; eRc = 1.4826 * np.median(np.abs(np.array(rc) - Rc)) / np.sqrt(len(rc)) if len(rc) >= 5 else np.nan
            ok = np.isfinite(fe[1:]) & np.isfinite(fc[1:]); dd = (fe[1:] / Rc - fc[1:])[ok]; dsc = 1.4826 * np.median(np.abs(dd - np.median(dd))) if ok.sum() >= 4 else np.nan; Rd = fe[0] / fc[0]
            P("   exposure %s wfi%02d (%.0f s): pixel (%.0f, %.0f), local pixel scale %.4f arcsec; L2 flux step %s, so the image was multiplied by photometry.conversion_megajanskys = %.4f; median sky L2 %.4f vs coadd %.4f MJy/sr" % (q.exp, int(q.det), q.exptime, pl[0, 0], pl[0, 1], pix, fstep, conv, np.nanmedian(im[::8, ::8]), np.nanmedian(c)))
            P("      compact sources: %d, median exposure / coadd = %.3f +- %.3f" % (len(rc), Rc, eRc))
            md = np.median(dd) if ok.sum() >= 4 else np.nan; n_ok = int(ok.sum()); emd = dsc / np.sqrt(max(n_ok, 1)) * 1.25; D0 = fe[0] / Rc - fc[0]; rel = (D0 - md) / fc[0]; erel = np.hypot(dsc, emd) / fc[0]
            P("      dwarf: exposure %.2f uJy, coadd %.2f uJy, exposure / coadd = %.3f (%.3f after normalising by the compact sources)" % (fe[0], fc[0], Rd, Rd / Rc))
            P("      difference (exposure / compact ratio - coadd): dwarf aperture %+.2f uJy; %d comparison apertures: median %+.2f uJy, robust scatter %.2f uJy" % (D0, n_ok, md, dsc))
            P("      diffuse flux in the coadd relative to the exposure, after removing the offset seen in the comparison apertures: %.3f +- %.3f" % (1 / (1 + rel), erel / (1 + rel) ** 2))
            allr.append((cid, 1 / (1 + rel), erel / (1 + rel) ** 2, Rc, Rc / Rd, md / fc[0]))
    if allr:
        a = np.array([x[1:] for x in allr if np.isfinite(x[2]) and x[2] > 0]); w8 = 1 / a[:, 1] ** 2
        P("all %d exposure measurements: diffuse flux in the coadd relative to the exposures (compact-normalised, comparison-aperture offset removed): weighted mean %.3f +- %.3f, median %.3f, rms %.3f; without the offset correction: median %.3f; compact sources exposure / coadd: median %.3f" % (len(a), (a[:, 0] * w8).sum() / w8.sum(), 1 / np.sqrt(w8.sum()), np.median(a[:, 0]), np.std(a[:, 0]), np.median(a[:, 3]), np.median(a[:, 2])))
    open("%s/coadd_vs_exposure%s.txt" % (W, os.environ.get("A19_SUFFIX", "")), "w").write("\n".join(L) + "\n")
