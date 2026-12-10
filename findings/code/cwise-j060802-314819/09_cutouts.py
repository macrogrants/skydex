"""Multi-survey vetting sheet from CDS hips2fits (N up, E left). Marks the VHS position (circle) and the position predicted at each
survey's nominal epoch from the CatWISE motion (cross). Usage: 09_cutouts.py in.csv outdir  (in: stage4 rows)
Needs numpy, matplotlib, requests. Minimal FITS reader (no astropy)."""
import sys, os, csv, math, time, io
import numpy as np, requests
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fl, prop, offs, UA
H2F = "https://alasky.cds.unistra.fr/hips-image-services/hips2fits"
SURV = [("CDS/P/DSS2/red", "DSS2 red", 1990.0), ("CDS/P/2MASS/J", "2MASS J", 1999.5), ("wfau.roe.ac.uk/P/VISTA/VHS/J", "VHS J", None),
        ("wfau.roe.ac.uk/P/VISTA/VHS/K", "VHS Ks", None), ("CDS/P/DES-DR2/z", "DES DR2 z", 2016.0), ("CDS/P/DESI-Legacy-Surveys/DR10/z", "LS DR10 z", 2017.0),
        ("CDS/P/Skymapper/DR4/z", "SkyMapper z", 2017.0), ("CDS/P/PanSTARRS/DR1/y", "PS1 y", 2012.0), ("CDS/P/allWISE/W2", "AllWISE W2", 2010.5), ("CDS/P/unWISE/W2", "unWISE W2", 2014.0)]
FOV = 40.0; NP = 160
def fits2d(b):
    hdr = {}; i = 0
    while True:
        blk = b[i:i + 2880]; i += 2880
        for k in range(0, 2880, 80):
            c = blk[k:k + 80].decode("ascii", "replace"); key = c[:8].strip()
            if key == "END": break
            if c[8:10] == "= ": hdr[key] = c[10:].split("/")[0].strip()
        else: continue
        break
    bp = int(hdr["BITPIX"]); n1, n2 = int(hdr["NAXIS1"]), int(hdr["NAXIS2"])
    dt = {-32: ">f4", -64: ">f8", 16: ">i2", 32: ">i4", 8: "u1"}[bp]
    a = np.frombuffer(b[i:i + n1 * n2 * abs(bp) // 8], dtype=dt).reshape(n2, n1).astype(float)
    return a * float(hdr.get("BSCALE", 1)) + float(hdr.get("BZERO", 0))
def get(hips, ra, dec):
    for k in range(2):
        try:
            r = requests.get(H2F, params=dict(hips=hips, width=NP, height=NP, fov=FOV / 3600, projection="TAN", coordsys="icrs", ra=ra, dec=dec, format="fits"), headers={"User-Agent": UA}, timeout=90)
            if r.status_code == 200 and r.content[:6] == b"SIMPLE": return fits2d(r.content)
        except Exception: pass
        time.sleep(3)
    return None
rows = list(csv.DictReader(open(sys.argv[1]))); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "sans-serif"], "font.size": 8})
for r in rows:
    name = r["source_name"]; va, vd, vm = fl(r["v_ra2000"]), fl(r["v_dec2000"]), fl(r["v_jmjd"]); pa, pd = fl(r["pmra"]), fl(r["pmdec"])
    vy = 2000 + (vm - 51544.5) / 365.25
    ims = []
    for hips, lab, ep in SURV:
        im = get(hips, va, vd); time.sleep(1.0)
        if im is None or not np.isfinite(im).any() or np.nanstd(im) == 0: continue
        ims.append((lab, ep if ep else vy, im))
    if not ims: print(name, "no images"); continue
    fig, axs = plt.subplots(1, len(ims), figsize=(2.3 * len(ims), 2.7), facecolor="#FAFAFA")
    axs = np.atleast_1d(axs)
    for ax, (lab, ep, im) in zip(axs, ims):
        lo, hi = np.nanpercentile(im, [20, 99.7]); ax.imshow(im, origin="lower", cmap="gray_r", vmin=lo, vmax=hi, extent=[FOV / 2, -FOV / 2, -FOV / 2, FOV / 2])
        dt = ep - vy; ax.plot([pa * dt], [pd * dt], "+", color="#C8553D", ms=12, mew=1.0)
        ax.add_patch(plt.Circle((0, 0), 2.5, fill=False, color="#3A7CA5", lw=0.8)); ax.set_title("%s ~%.0f" % (lab, ep), fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("CWISE %s  mu=(%+.0f,%+.0f) mas/yr  J=%.2f  VHS epoch %.1f   [40 arcsec, N up, E left; circle = VHS position, cross = predicted]" % (name, pa * 1000, pd * 1000, fl(r["v_japermag3"]), vy), fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(out, name + ".png"), dpi=110); plt.close(fig); print(name, len(ims), "panels", flush=True)
