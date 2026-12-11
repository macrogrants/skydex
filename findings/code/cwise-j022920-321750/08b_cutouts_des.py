# Cutout sheet per candidate from public HiPS image surveys (CDS hips2fits): DSS2 red, 2MASS J,
# 2MASS Ks, DES DR2 i and z (southern variant of 08_cutouts.py), unWISE W2. North up, East left, 30 arcsec on a side.
# Circle: CatWISE2020 position (epoch ~2015.4). Cross: position expected at that survey's epoch if the object shares
# the primary's Gaia proper motion.  usage: 08_cutouts.py <eval_or_surv.csv> <surv.csv> <outdir> [name ...]
import sys, io, os, numpy as np, requests
from astropy.io import fits
from astropy.table import Table
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = requests.Session(); S.headers["User-Agent"] = "python-astro-client"
PANELS = [("CDS/P/DSS2/red", "DSS2 red", 1990.0), ("CDS/P/2MASS/J", "2MASS J", 1999.5), ("CDS/P/2MASS/K", "2MASS Ks", 1999.5),
          ("CDS/P/DES-DR2/i", "DES DR2 i", 2016.0), ("CDS/P/DES-DR2/z", "DES DR2 z", 2016.0), ("CDS/P/unWISE/W2", "unWISE W2", 2015.4)]
FOV = 30.0; NPIX = 150
EPOCHS = {}   # optional per-object epoch overrides: {name: {label: epoch}}
def get(hips, ra, dec):
    try:
        r = S.get("https://alasky.cds.unistra.fr/hips-image-services/hips2fits", params=dict(hips=hips, width=NPIX, height=NPIX, fov=FOV / 3600, projection="TAN", coordsys="icrs", ra=ra, dec=dec, format="fits"), timeout=90)
        if r.status_code != 200: return None
        d = fits.open(io.BytesIO(r.content))[0].data.astype(float)
        return d if np.isfinite(d).sum() > 0.2 * d.size else None
    except Exception:
        return None
surv = Table.read(sys.argv[2]); outdir = sys.argv[3]; os.makedirs(outdir, exist_ok=True); want = set(sys.argv[4:])
for r in surv:
    name = str(r["source_name"])
    if want and name not in want: continue
    ra, dec = float(r["ra"]), float(r["dec"]); t0 = 2000 + (float(r["meanobsmjd"]) - 51544.5) / 365.25
    mura, mude = float(r["pmra_prim"]), float(r["pmdec_prim"])
    fig, axs = plt.subplots(2, 3, figsize=(7.5, 5.2), dpi=100, facecolor="#FAFAFA")
    for ax, (hips, label, ep) in zip(axs.flat, PANELS):
        d = get(hips, ra, dec)
        ax.set_xticks([]); ax.set_yticks([])
        if d is None:
            ax.text(0.5, 0.5, "no coverage", ha="center", va="center", transform=ax.transAxes, fontsize=8, color="#888"); ax.set_title(label, fontsize=8); continue
        med = np.nanmedian(d); sig = 1.4826 * np.nanmedian(np.abs(d - med)) + 1e-12; lo, hi = med - 2 * sig, med + 14 * sig
        ax.imshow(d, origin="lower", cmap="gray_r", vmin=lo, vmax=hi, extent=[FOV / 2, -FOV / 2, -FOV / 2, FOV / 2])
        ax.add_patch(plt.Circle((0, 0), 2.5, fill=False, color="#C0504D", lw=0.9))
        dt = ep - t0; ax.plot([mura * 1e-3 * dt], [mude * 1e-3 * dt], "+", color="#2E75B6", ms=9, mew=1.0)
        ax.set_title(f"{label} (~{ep:.0f})", fontsize=8)
    fig.suptitle(f"CWISE {name}   30 arcsec, N up, E left   circle: CatWISE position; cross: expected if co-moving", fontsize=7.5)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fn = f"{outdir}/{name}.png"; fig.savefig(fn, dpi=100, facecolor="#FAFAFA"); plt.close(fig)
    print(name, os.path.getsize(fn) // 1024, "KB", flush=True)
