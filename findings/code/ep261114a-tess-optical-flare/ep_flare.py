import sys, glob, numpy as np
sys.path.insert(0, "."); import knpipe as K
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from astropy.time import Time
name, ra, dec, tiso = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
te = Time(tiso, scale="utc").tdb.jd - 2457000
for p in sorted(glob.glob(f"cutouts/{name}/*.fits")):
    t, F, B, w, meta = K.load(p)
    R, ref, rr, sysd = K.regress(F, t)
    x, y = w.all_world2pix([[ra, dec]], 0)[0]; cx, cy = int(round(x)), int(round(y))
    print(p.split("/")[-1], meta, "star pixel", cx, cy, "cadence min", round(np.median(np.diff(t)) * 1440, 2))
    w0 = np.abs(t - te) < 0.3
    lc = R[:, cy - 1:cy + 2, cx - 1:cx + 2].sum(axis=(1, 2)); raw = F[:, cy - 1:cy + 2, cx - 1:cx + 2].sum(axis=(1, 2))
    z = (lc - np.median(lc)) / K.rsig(lc)
    i = np.argmax(np.where(w0, z, -np.inf)); print(" peak z %.1f at %+.4f d from trigger (%.1f min); raw flux %.0f vs median %.0f e/s -> dmag %.2f; ref (3x3) %.0f e/s ~ T=%.2f" % (
        z[i], t[i] - te, (t[i] - te) * 1440, raw[i], np.median(raw), -2.5 * np.log10(raw[i] / np.median(raw)), ref[cy-1:cy+2, cx-1:cx+2].sum(), K.ZP - 2.5 * np.log10(max(ref[cy-1:cy+2, cx-1:cx+2].sum(), 1))))
    # where is the excess at peak? (pixel map of R at peak)
    m = R[i]; py, px = np.unravel_index(np.argmax(m), m.shape); print(" brightest residual pixel at peak:", px, py, "(star at", cx, cy, ")")
    # durations: frames above 5 sigma near peak
    above = np.where((z > 5) & w0)[0]; print(" frames >5 sigma near trigger:", len(above), "span %.1f min" % ((t[above].max() - t[above].min()) * 1440 if len(above) else 0))
    # other >10 sigma events in sector (flare rate)
    ev = t[z > 10]; print(" other >10 sigma frames in sector:", len(ev), np.unique(np.round(ev, 1))[:20])
    # off-star control: ring pixels
    ctrl = (R.sum(axis=(1, 2)) - R[:, cy - 1:cy + 2, cx - 1:cx + 2].sum(axis=(1, 2))) / (R.shape[1] * R.shape[2] - 9) * 9
    print(" off-star mean (scaled to 3x3) at peak: z %.1f" % ((ctrl[i] - np.median(ctrl)) / K.rsig(ctrl)))
    fig, ax = plt.subplots(2, 1, figsize=(9, 6))
    ax[0].plot(t - te, z, ".", ms=2); ax[0].axvline(0, color="r", lw=0.8); ax[0].set_ylabel("z (3x3 at star)"); ax[0].set_title(f"{name} TESS s{meta['sector']} (trigger = 0)")
    ww = np.abs(t - te) < 0.15; ax[1].plot((t[ww] - te) * 1440, raw[ww], ".-", ms=3); ax[1].axvline(0, color="r", lw=0.8); ax[1].set_xlabel("minutes from EP trigger"); ax[1].set_ylabel("raw 3x3 flux e/s")
    plt.tight_layout(); plt.savefig(f"./{name}_tess_s{meta['sector']}.png", dpi=110)
