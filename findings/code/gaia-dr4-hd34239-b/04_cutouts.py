"""Vetting sheet: HiPS cutouts (CDS hips2fits) of a candidate companion in several surveys, with the position predicted
at each survey epoch from the Gaia DR4 position and motion (cross) and the DR4 position (circle).
usage: python3 04_cutouts.py <ra> <dec> <pmra> <pmdec> <ref_epoch> <label> <out.png> [fov_arcsec]"""
import sys, io, time, urllib.request, urllib.parse
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
UA = {"User-Agent": "Mozilla/5.0 (generic research client)"}
ra, dec, pmra, pmdec, t0 = map(float, sys.argv[1:6]); label, out = sys.argv[6], sys.argv[7]
FOV = float(sys.argv[8]) if len(sys.argv) > 8 else 40.0
SURVEYS = [("CDS/P/DSS2/red", "DSS2 red", 1990.0), ("CDS/P/2MASS/J", "2MASS J", 1999.0),
           ("CDS/P/2MASS/K", "2MASS Ks", 1999.0), ("CDS/P/PanSTARRS/DR1/g", "PS1 g", 2012.0), ("CDS/P/PanSTARRS/DR1/i", "PS1 i", 2012.0), ("CDS/P/PanSTARRS/DR1/z", "PS1 z", 2012.0),
           ("CDS/P/PanSTARRS/DR1/y", "PS1 y", 2012.0), ("CDS/P/DES-DR2/z", "DES DR2 z", 2016.0),
           ("wfau.roe.ac.uk/P/VISTA/VHS/K", "VHS Ks", 2013.0), ("CDS/P/DESI-Legacy-Surveys/DR10/z", "LS DR10 z", 2017.0), ("CDS/P/unWISE/W1", "unWISE W1", 2015.0),
           ("CDS/P/unWISE/W2", "unWISE W2", 2015.0)]
import os
if os.environ.get("SV"): SURVEYS = [x for x in SURVEYS if x[1] in os.environ["SV"].split(",")]
def cut(hips, n=160):
    p = dict(hips=hips, width=n, height=n, fov=FOV / 3600, projection="TAN", coordsys="icrs", ra=ra, dec=dec, format="png")
    url = "https://alasky.cds.unistra.fr/hips-image-services/hips2fits?" + urllib.parse.urlencode(p)
    for k in range(2):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
            return plt.imread(io.BytesIO(b), format="png")
        except Exception:
            time.sleep(3)
    return None
fig, axs = plt.subplots(1, len(SURVEYS), figsize=(2.0 * len(SURVEYS), 2.4), facecolor="#FAFAFA")
for ax, (h, name, ep) in zip(axs, SURVEYS):
    im = cut(h); ax.set_xticks([]); ax.set_yticks([])
    if im is None or (im.ndim >= 2 and np.nanstd(im) == 0):
        ax.text(0.5, 0.5, "no data", ha="center", va="center", transform=ax.transAxes, fontsize=8); ax.set_title(name, fontsize=8); continue
    n = im.shape[0]; s = n / FOV  # px per arcsec
    g = im[..., :3].mean(axis=2) if im.ndim == 3 else im.astype(float)
    try:
        from scipy.ndimage import median_filter
        g = g - median_filter(g, size=max(5, int(4 * s)))  # remove smooth halo of bright neighbours
    except Exception: pass
    cc = g[n // 4: 3 * n // 4, n // 4: 3 * n // 4]
    lo, hi = np.percentile(cc, 5), np.percentile(cc, 99.7)
    ax.imshow(np.clip((g - lo) / (hi - lo + 1e-9), 0, 1), origin="upper", cmap="gray_r")
    dx = -pmra * (ep - t0) / 1000 * s; dy = -pmdec * (ep - t0) / 1000 * s  # east left, north up (image y down)
    c = n / 2
    ax.plot(c + dx, c + dy, "+", color="#d62728", ms=10, mew=1.2)
    ax.add_patch(plt.Circle((c, c), 2.5 * s, fill=False, color="#1f77b4", lw=0.8))
    ax.set_title(f"{name} (~{ep:.0f})", fontsize=8)
fig.suptitle(f"{label}: circle = Gaia DR4 position ({t0}), cross = predicted at survey epoch; {FOV:.0f}\" N up E left", fontsize=8)
fig.tight_layout(); fig.savefig(out, dpi=110, facecolor="#FAFAFA")
print("saved", out)
