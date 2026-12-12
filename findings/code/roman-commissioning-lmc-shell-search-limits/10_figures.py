import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Cutout figures (from retained 1.10-arcsec binned tiles) for the draft entry:
three artefact-class examples. Writes webp files <150 KB into the entry folder."""
import csv
import numpy as np

OUT = "skydex/muse_snr/roman-commissioning-lmc-shell-search-limits"
BIN_AS = 1.0990587311217596

def render(cell, R, ra, dec, fname, title):
    d = np.load(f"work/muse_snr/tiles/{cell}.npz", allow_pickle=True)
    raw = np.array(d["data"], dtype=np.float64); valid = np.array(d["valid"], dtype=bool)
    med = np.nanmedian(np.where(valid, raw, np.nan))
    data = np.clip(np.where(valid, raw-med, 0.0), -1, 20)
    from astropy.wcs import WCS
    w = WCS(naxis=2); w.wcs.cd = d["wcs_cd"]; w.wcs.crpix = d["wcs_crpix"]; w.wcs.crval = d["wcs_crval"]; w.wcs.ctype = ["TAN","TAN"]
    x, y = w.world_to_pixel_values(ra, dec)
    cx, cy = int(x//20), int(y//20)
    half = int(np.ceil(2.4*R/BIN_AS))
    y0, y1 = max(0, cy-half), min(250, cy+half); x0, x1 = max(0, cx-half), min(250, cx+half)
    sub = np.where(valid[y0:y1, x0:x1], data[y0:y1, x0:x1], np.nan)
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5, 5))
    vmax = max(np.nanpercentile(sub, 99.5), 0.2)
    ax.imshow(np.clip(sub, -0.05, vmax), cmap="inferno", origin="lower",
              extent=[x0*BIN_AS, x1*BIN_AS, y0*BIN_AS, y1*BIN_AS])
    th = np.linspace(0, 2*np.pi, 200)
    ax.plot(cx*BIN_AS + R*np.cos(th), cy*BIN_AS + R*np.sin(th), "c-", lw=1.2)
    ax.plot(cx*BIN_AS, cy*BIN_AS, "c+", ms=10)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("arcsec from cutout origin"); ax.set_ylabel("arcsec")
    fig.tight_layout()
    png = f"{OUT}/{fname}.png"
    fig.savefig(png, dpi=100); plt.close(fig)
    from PIL import Image
    im = Image.open(png).convert("RGB")
    webp = f"{OUT}/{fname}.webp"
    im.save(webp, quality=82)
    os.remove(png)
    print(webp, os.path.getsize(webp))

def main():
    os.makedirs(OUT, exist_ok=True)
    ver = list(csv.DictReader(open("work/muse_snr/verification.csv")))
    def find(cell, R):
        for r in ver:
            if r["cell"] == cell and float(r["radius_as"]) == R:
                return r
        raise SystemExit(f"missing {cell} {R}")
    r = find("135m68x34y31", 12.0)
    render(r["cell"], 12.0, float(r["ra"]), float(r["dec"]), "bright_filled_complex",
           "Top frozen peak (R=12as, z=60): filled bright glow, ring not\nabove interior (sig_inner=-2.3) - not a shell")
    r = find("082m68x64y34", 18.0)
    render(r["cell"], 18.0, float(r["ra"]), float(r["dec"]), "cluster_cell_peak",
           "R=18as peak in a cluster cell: SIMBAD cluster clump 33-49as\naway; ring not above interior (sig_inner=-1.4)")
    r = find("082m68x27y40", 12.0)
    render(r["cell"], 12.0, float(r["ra"]), float(r["dec"]), "hii_cluster_peak",
           "R=12as peak matching DEM L147 (HII) and NGC 1938/1939\nwithin 4-35as in SIMBAD")

if __name__ == "__main__":
    main()
