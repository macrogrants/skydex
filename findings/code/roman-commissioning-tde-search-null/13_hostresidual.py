"""Is the varying point source at the centre of the galaxy light that is left when the point source is removed from the LOW-state image?
For an object whose low state already contains a point-like core (the transient may have been on at the first date), subtract
alpha x (difference image) from the low-state stack for alpha from 0 up to the value at which the core is flattened (central 3x3 pixels equal
to the mean of the ring at 0.14-0.20 arcsec), and measure the first-moment centroid of what remains within 0.6 arcsec.
usage: 13_hostresidual.py <field> <oid> <ea> <eb>   (needs png_cand/<oid>_<ea>_<eb>.npz from 07_cand.py --png)
Output: work/tde/<field>/hostresidual_<oid>.csv and .png"""
import sys, tdelib as L, stacklib as K
from tdelib import np, pd, os
f, oid, ea, eb = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); OUT = L.field_dir(f); z = np.load("%s/png_cand/%d_%d_%d.npz" % (OUT, oid, ea, eb)); G, SC = 41, 0.055
yy, xx = np.mgrid[0:G, 0:G]; rows = []; ims = {}
for fl in L.FIELDS[f]["filts"]:
    lo, d = z[fl + "_low"], z[fl + "_diff"]; g = K.gauss2d_fit(d, rfit=4.0); px, py = g["x"], g["y"]; r = np.hypot(xx - px, yy - py) * SC
    core = lambda im: np.nanmean(im[r <= 0.085]); ring = lambda im: np.nanmean(im[(r >= 0.14) & (r <= 0.20)])
    amax = (core(lo) - ring(lo)) / (core(d) - ring(d))
    for a in np.r_[0.0, np.linspace(0.25, 1.0, 4) * amax]:
        h = lo - a * d; cx, cy = K.centroid(h, px, py, r=0.6 / SC, iters=8); e, n = K.pix2off(cx, cy, G, SC); pe, pn = K.pix2off(px, py, G, SC)
        tot = np.nansum(h[r <= 0.6]); rows.append(dict(oid=oid, filt=fl, alpha=a, alpha_over_max=a / amax, point_fraction_of_high_state=a, host_flux_r06_nJy=tot, low_flux_r06_nJy=np.nansum(lo[r <= 0.6]), diff_flux_r06_nJy=np.nansum(d[r <= 0.6]),
                                       centroid_dE=e - pe, centroid_dN=n - pn, centroid_offset=float(np.hypot(e - pe, n - pn))))
        if abs(a - amax) < 1e-9: ims[fl] = (lo, h, d)
R = pd.DataFrame(rows); R.to_csv("%s/hostresidual_%d.csv" % (OUT, oid), index=False); pd.set_option("display.width", 200); print(R.round(3).to_string(index=False))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(len(ims), 3, figsize=(6.6, 2.3 * len(ims)), squeeze=False)
for i, (fl, (lo, h, d)) in enumerate(ims.items()):
    v = np.nanpercentile(lo, 99.7)
    for j, (im, t) in enumerate(((lo, "%s low state" % fl.upper()), (h, "low state minus point source"), (d, "difference (high - low)"))):
        ax[i, j].imshow(im, origin="lower", cmap="gray_r", vmin=-0.03 * v, vmax=(0.5 * v if j < 2 else np.nanmax(d) * 0.6)); ax[i, j].set_title(t, fontsize=7); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
        ax[i, j].plot(G // 2, G // 2, "+", color="#ec4647", ms=9, mew=0.7)
fig.suptitle("%s oid %d: N up, E left, 2.25 arcsec across; + catalogue position" % (f, oid), fontsize=7); fig.tight_layout(); fig.savefig("%s/hostresidual_%d.png" % (OUT, oid), dpi=110)
