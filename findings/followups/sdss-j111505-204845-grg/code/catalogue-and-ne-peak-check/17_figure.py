"""Reviewer figure: 70" x 70" cutouts centred on the NE LoTSS peak in LoTSS-DR3 6", FIRST and VLASS 1.2, with galaxies A and B marked.
Output: figures/ne_peak_panels.png"""
import json, os, warnings, numpy as np
warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
import astropy.units as u
os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 9, "figure.facecolor": "#FAFAFA", "axes.facecolor": "#FAFAFA"})
pk = json.load(open("tables/lotss_peaks.json"))["high"]["NE"]
cen = SkyCoord(pk["ra"]*u.deg, pk["dec"]*u.deg)
A = SkyCoord(168.7938003732498*u.deg, 20.83534368834301*u.deg); B = SkyCoord(168.7921111137939*u.deg, 20.83472503623826*u.deg)
panels = [("LoTSS-DR3 144 MHz, 6\" beam", "data/lotss_dr3_high.fits"), ("FIRST 1.4 GHz, 5.4\" beam", "data/radio/first_skyview.fits"), ("VLASS 1.2 3 GHz, 2.5\" beam", "data/radio/vlass1.2_legacyviewer.fits")]
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.9))
H = 35.0
for ax, (ttl, fn) in zip(axs, panels):
    h = fits.open(fn)[0]; d = np.squeeze(h.data).astype(float); w = WCS(h.header).celestial
    ny, nx = d.shape; yy, xx = np.mgrid[:ny, :nx]; c = w.pixel_to_world(xx, yy)
    dx = -(c.ra.deg - cen.ra.deg)*np.cos(np.deg2rad(cen.dec.deg))*3600; dy = (c.dec.deg - cen.dec.deg)*3600     # east to the left
    r = np.hypot(dx, dy); _, med, rms = sigma_clipped_stats(d[(r > 25) & (r < 60) & np.isfinite(d)], sigma=3)
    m = (np.abs(dx) < H + 3) & (np.abs(dy) < H + 3)
    sn = (d - med)/rms
    vmax = max(5.0, float(np.nanmax(sn[m])))
    sc = ax.scatter(dx[m], dy[m], c=sn[m], s=(210.0/(2*H/np.sqrt(m.sum())))**0 * (3.2*72/ (2*H) * abs(h.header.get("CDELT2", h.header.get("CD2_2", 1/3600))*3600))**2, marker="s", cmap="Greys", vmin=-2, vmax=vmax, linewidths=0)
    for nm, g, col in [("A", A, "#C0504D"), ("B", B, "#4F81BD")]:
        gx = -(g.ra.deg - cen.ra.deg)*np.cos(np.deg2rad(cen.dec.deg))*3600; gy = (g.dec.deg - cen.dec.deg)*3600
        ax.add_patch(plt.Circle((gx, gy), 2.5, fill=False, color=col, lw=1.2)); ax.text(gx + 3.2, gy + 3.2, nm, color=col, fontsize=10, fontweight="bold")
    ax.plot(0, 0, marker="+", color="#E69F00", ms=9, mew=1.2)
    ax.set_xlim(-H, H); ax.set_ylim(-H, H); ax.set_aspect("equal"); ax.set_title(f"{ttl}\nlocal rms {rms*1e3:.2f} mJy/beam, grey scale -2 to {vmax:.0f} sigma", fontsize=8.5)
    ax.set_xlabel("offset west (arcsec); east is left"); ax.tick_params(length=2)
    for s in ax.spines.values(): s.set_color("#BBBBBB")
axs[0].set_ylabel("offset north (arcsec)")
fig.suptitle("NE lobe peak of the SDSS J111505.90+204845.1 candidate. Orange cross: LoTSS 6\" peak pixel. Circles (2.5\" radius): galaxies A and B", fontsize=9, y=0.995)
fig.tight_layout(); fig.savefig("figures/ne_peak_panels.png", dpi=110, facecolor="#FAFAFA")
print(os.path.getsize("figures/ne_peak_panels.png"))
