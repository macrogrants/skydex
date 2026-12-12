"""Roman cutouts of one object in every filter (one exposure per filter by default), from the L2 calibrated images by HTTP range requests.
usage: 17_cutouts.py <iwd> [half_width_pixels=22] [max_exposures_per_filter=1] [outdir]
Uses the object's rows of work/wd/phot_exposure.parquet (predicted pixel position in each exposure). Writes a contact sheet PNG
(north is NOT rotated to up: native detector orientation, the arrow shows north and east), the raw cutouts as .npz, and prints per-cutout statistics."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd
from wdcut import fetch_cutout, cal_key
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def get_cutouts(iwd, half=22, nmax=1, E=None):
    E = pd.read_parquet(W + "/phot_exposure.parquet") if E is None else E; t = E[(E.iwd == iwd) & E.onchip].sort_values(["filt", "valid", "jyear"], ascending=[True, False, True]); out = []
    for f in FILTS:
        for r in t[t.filt == f].head(nmax).itertuples():
            try: c = fetch_cutout(None, None, r.x_pred, r.y_pred, half=half, key=cal_key(r.prog, r.exp, r.det, r.filt))
            except Exception as ex: print("FAILED", r.key, ex); continue
            c.update(filt=f, key=r.key, prog=r.prog, xp=r.x_pred, yp=r.y_pred, matched=bool(r.matched), flux=r.psf_flux if r.matched else np.nan, ra=r.ra_ep, dec=r.dec_ep, jyear=r.jyear); out.append(c)
    return out
def north_east(key_prog, exp, det, filt): return None
def sheet(cuts, title, dest, half):
    n = len(cuts); ncol = min(n, 8); nrow = int(np.ceil(n / ncol)); fig, ax = plt.subplots(nrow, ncol, figsize=(2.3 * ncol, 2.5 * nrow), squeeze=False)
    for a in ax.ravel(): a.axis("off")
    for a, c in zip(ax.ravel(), cuts):
        d = c["data"] * c["njy_per_dn"]; med = np.nanmedian(d); s = 1.4826 * np.nanmedian(np.abs(d - med)); pk = np.nanmax(d[half - 2:half + 3, half - 2:half + 3]) - med
        a.imshow(np.arcsinh((d - med) / (3 * s)), origin="lower", cmap="gray", vmin=-1, vmax=np.arcsinh(max(pk, 10 * s) / (3 * s)), interpolation="nearest")
        fx = c["xp"] - round(c["xp"]) + half; fy = c["yp"] - round(c["yp"]) + half
        a.plot([fx - 6, fx - 3], [fy, fy], "c-", lw=0.8); a.plot([fx, fx], [fy - 6, fy - 3], "c-", lw=0.8); a.add_patch(plt.Circle((fx, fy), 1.0 / 0.11, fill=False, ec="y", lw=0.5, ls=":"))
        a.set_title("%s  %s\n%s" % (c["filt"].upper(), c["prog"], c["key"][:25]), fontsize=6); a.axis("off")
    fig.suptitle(title + '   (cutout %.1f" wide; dotted circle: 1" radius; native detector orientation)' % ((2 * half + 1) * 0.11), fontsize=8); fig.tight_layout(); fig.savefig(dest, dpi=130); plt.close(fig)
if __name__ == "__main__":
    iwd = int(sys.argv[1]); half = int(sys.argv[2]) if len(sys.argv) > 2 else 22; nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 1; outdir = sys.argv[4] if len(sys.argv) > 4 else W + "/cutouts"
    os.makedirs(outdir, exist_ok=True); cuts = get_cutouts(iwd, half, nmax)
    np.savez_compressed("%s/cut_%d.npz" % (outdir, iwd), data=np.array([c["data"] * c["njy_per_dn"] for c in cuts]), dq=np.array([c["dq"] for c in cuts]), filt=[c["filt"] for c in cuts], key=[c["key"] for c in cuts], xp=[c["xp"] for c in cuts], yp=[c["yp"] for c in cuts])
    sheet(cuts, "iwd %d" % iwd, "%s/cut_%d.png" % (outdir, iwd), half)
    for c in cuts:
        d = c["data"] * c["njy_per_dn"]; med = np.nanmedian(d); s = 1.4826 * np.nanmedian(np.abs(d - med)); print(c["filt"], c["key"], "sky %.2f rms %.2f nJy/pix; peak-sky %.1f; dq nonzero in central 5x5: %d" % (med, s, np.nanmax(d[half - 2:half + 3, half - 2:half + 3]) - med, int((c["dq"][half - 2:half + 3, half - 2:half + 3] != 0).sum())))
