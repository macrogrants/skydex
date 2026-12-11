"""Skydex cutouts and stack measurements for the COSMOS candidates C1049_T07 / C1049_T08 from the L2 cutouts saved by cls_lightcurve.py
(work/transients2/cls/cosmos_t/cut/<id>/).  Every exposure is resampled north up, east left on a 0.055 arcsec grid with its local WCS
Jacobian (do-not-use, jump-flagged, hot and warm pixels left out; a hot pixel of WFI04 at 3707,2172 would otherwise show as a false second source 2.3 arcsec east of C1049_T07 on 2026-12-08), background-subtracted and averaged per filter and epoch.
Outputs: skydex/<dir>/<filter>_<date>.webp (6.7 arcsec, one linear stretch per filter), <filter>_diff.webp (2026-12-08 minus the mean of
the earlier epochs), work/transients2/cosmos_t/<id>_stacks.npz, <id>_cutouts_overview.png, <id>_single_exposures.png (every exposure),
<id>_stack_centroids.txt (centroid of the source in the F062 and F158 stacks and difference stacks; of the underlying source in the
pre-event F158 stack; 0.2/0.4/0.6 arcsec aperture fluxes of the pre-event stacks).     usage: cos_assets.py   (no network)"""
import glob, os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W = "work/transients2/cosmos_t/"; PS = 0.055; H = 61
C = {"C1049_T07": "skydex/cosmos-t07", "C1049_T08": "skydex/cosmos-t08"}
EP = lambda mjd: "2026-10-24" if mjd < 61350 else ("2026-11-12" if mjd < 61370 else "2026-12-08")
gy, gx = np.mgrid[-H:H + 1, -H:H + 1]; E = -gx * PS; N = gy * PS; R = np.hypot(E, N)
def cen(img, r=0.25, it=6):
    x = y = 0.0
    for _ in range(it):
        m = np.hypot(E - x, N - y) < r; w = np.clip(img[m], 0, None)
        if w.sum() <= 0: return np.nan, np.nan
        x, y = (E[m] * w).sum() / w.sum(), (N[m] * w).sum() / w.sum()
    return x, y
for cid, dst in C.items():
    os.makedirs(dst, exist_ok=True); st = {}; single = []; skipped = []; L = []; P = lambda s: (L.append(s), print(s))
    for p in sorted(glob.glob("work/transients2/cls/cosmos_t/cut/%s/*.npz" % cid)):
        n = os.path.basename(p)[:-4]; z = np.load(p, allow_pickle=True); filt = n.split("_")[-1]; det = n.split("_")[-2]; mjd = float(z["mjd"])
        Ji = np.linalg.inv(z["J"]); xy = 60 + np.asarray(z["xy"], float) - np.asarray(z["x0y0"], float)
        d = Ji @ np.vstack([E.ravel(), N.ravel()]); img = z["data"].astype(float) * float(z["njy_per_pix"]); bad = ((z["dq"] & 6149) > 0).astype(float); img0 = img.copy(); img[bad > 0] = np.nan      # 6149 = do-not-use, jump, hot, warm
        res = map_coordinates(img, [xy[1] + d[1], xy[0] + d[0]], order=1, cval=np.nan).reshape(gx.shape); raw = map_coordinates(img0, [xy[1] + d[1], xy[0] + d[0]], order=1, cval=np.nan).reshape(gx.shape)
        res = res * (PS / 0.11) ** 2; raw = raw * (PS / 0.11) ** 2      # nJy per resampled pixel (approximately; native pixel 0.11 arcsec)
        res -= np.nanmedian(res[(R > 1.0) & (R < 3.0)]); raw -= np.nanmedian(raw[(R > 1.0) & (R < 3.0)])
        ix, iy = int(round(xy[0])), int(round(xy[1])); nj = int(((z["dq"][iy - 3:iy + 4, ix - 3:ix + 4] & 4) > 0).sum())     # jump (cosmic-ray) flags within 3 px of the position
        single.append((mjd, filt, det, n, raw, nj))
        if nj: skipped.append("%s (%d jump-flagged pixels within 3 px of the position)" % (n, nj)); continue
        st.setdefault((filt, EP(mjd)), []).append(res)
    M = {k: np.nanmean(v, axis=0) for k, v in st.items()}; D = {}
    for f in ("f062", "f158"):
        pre = [r for k, v in st.items() if k[0] == f and k[1] != "2026-12-08" for r in v]; M[(f, "pre")] = np.nanmean(pre, axis=0); D[f] = M[(f, "2026-12-08")] - M[(f, "pre")]
    np.savez_compressed(W + cid + "_stacks.npz", **{"%s_%s" % k: v for k, v in M.items()}, **{"%s_diff" % f: v for f, v in D.items()})
    ap = lambda img, r: float(np.nansum(img[R < r]))
    P("%s: stacks north up, east left, %.3f arcsec pixels; fluxes are raw aperture sums in arbitrary units, the same for all stacks of a filter (no aperture correction)" % (cid, PS))
    P("  exposures left out of the stacks: " + ("; ".join(skipped) or "none"))
    for f in ("f062", "f158"):
        for k in ("pre", "2026-10-24", "2026-11-12", "2026-12-08"):
            if (f, k) not in M: continue
            im = M[(f, k)]; nz = 1.4826 * np.nanmedian(np.abs(im[(R > 1) & (R < 3)])); e = lambda r: nz * np.sqrt((R < r).sum())
            x, y = cen(im); P("  %s %-10s n=%2d  ap0.2 %7.1f+-%.1f  ap0.4 %7.1f+-%.1f  ap0.6 %7.1f+-%.1f  centroid (E,N) %+.3f %+.3f arcsec" % (f, k, len(st[(f, k)]) if k != "pre" else sum(len(v) for kk, v in st.items() if kk[0] == f and kk[1] != "2026-12-08"), ap(im, 0.2), e(0.2), ap(im, 0.4), e(0.4), ap(im, 0.6), e(0.6), x, y))
        x, y = cen(D[f]); nz = 1.4826 * np.nanmedian(np.abs(D[f][(R > 1) & (R < 3)])); P("  %s difference (12-08 minus pre): ap0.2 %.1f+-%.1f ap0.4 %.1f+-%.1f; centroid (E,N) %+.3f %+.3f arcsec" % (f, ap(D[f], 0.2), nz * np.sqrt((R < 0.2).sum()), ap(D[f], 0.4), nz * np.sqrt((R < 0.4).sum()), x, y))
    open(W + cid + "_stack_centroids.txt", "w").write("\n".join(L) + "\n")
    # webp cutouts and overview
    sl = slice(H - 61, H + 61); keys = ["2026-10-24", "2026-11-12", "2026-12-08", "diff"]; fig, ax = plt.subplots(2, 4, figsize=(10, 5.2))
    for i, f in enumerate(("f062", "f158")):
        sig = 1.4826 * np.nanmedian(np.abs(M[(f, "pre")][(R > 1) & (R < 3)])) * 1.5
        for j, k in enumerate(keys):
            im = D[f] if k == "diff" else M.get((f, k))
            if im is None: ax[i, j].axis("off"); continue
            g = np.flipud(np.nan_to_num(np.clip((im + 2 * sig) / (22 * sig), 0, 1)))
            Image.fromarray((255 * g).astype(np.uint8)).resize((492, 492), Image.NEAREST).convert("RGB").save("%s/%s_%s.webp" % (dst, f, k), "WEBP", quality=82, method=6)
            ax[i, j].imshow(1 - g, cmap="gray", vmin=0, vmax=1); ax[i, j].set_xticks([]); ax[i, j].set_yticks([]); ax[i, j].set_title("%s %s" % (f.upper(), k if k != "diff" else "12-08 minus earlier"), fontsize=8)
    fig.suptitle("%s  north up, east left, 6.7 arcsec; candidate at centre" % cid, fontsize=9); fig.tight_layout(); fig.savefig(W + cid + "_cutouts_overview.png", dpi=90); plt.close(fig)
    single.sort(key=lambda t: (t[1], t[0])); n = len(single); nc = 8; nr = int(np.ceil(n / nc)); fig, ax = plt.subplots(nr, nc, figsize=(2 * nc, 2.15 * nr)); ax = np.atleast_2d(ax)
    for a in ax.ravel(): a.axis("off")
    for a, (mjd, f, det, nme, raw, nj) in zip(ax.ravel(), single):
        sig = 1.4826 * np.nanmedian(np.abs(raw[(R > 1) & (R < 3)])); c = slice(H - 27, H + 28); a.axis("on"); a.imshow(np.flipud(raw[c, c]), cmap="gray_r", vmin=-2 * sig, vmax=8 * sig); a.set_xticks([]); a.set_yticks([])
        a.set_title("%s %s %s" % (f, EP(mjd)[5:], det) + (" J" if nj else ""), fontsize=7)
    fig.suptitle("%s: every exposure, 3 arcsec, north up east left (J = jump-flagged pixels in the cutout)" % cid, fontsize=9); fig.tight_layout(); fig.savefig(W + cid + "_single_exposures.png", dpi=80); plt.close(fig)
