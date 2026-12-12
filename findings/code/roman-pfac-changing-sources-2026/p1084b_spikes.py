"""Diffraction-spike directions of the Roman WFI measured on a saturated star in program-1084 F158 images at several roll angles.
For each exposure: star pixel position from the detector's WCS, azimuthal profile (median over radii 100-400 px of the
background-subtracted image along each direction, 0.5 deg steps, detector frame angle = atan2(dy, dx)), peaks of the profile,
and each peak's position angle on the sky (east of north) from the WCS.  Prints peak detector angles, sky position angles and
sky angle minus roll_ref (a constant if the spikes are fixed in the telescope frame).
usage: p1084b_spikes.py   -> work/transients2/p1084_b/spikes.csv, spikes.txt, spikes_profile.png"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, numpy as np, pandas as pd, asdf, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calio, cls_cover as C
from scipy.signal import find_peaks
OUT = "work/transients2/p1084_b/"
G = pd.read_csv("work/transients2/pfac1084/gaia.csv"); T60 = (264.882793, 72.960745)
s = np.hypot((G.ra - T60[0]) * np.cos(np.radians(T60[1])), G.dec - T60[1]) * 3600; star = G[(s < 120) & (G.gmag < 9)].iloc[0]; RA, DEC = float(star.ra), float(star.dec)
print("star: Gaia G %.2f at %.6f %.6f" % (star.gmag, RA, DEC))
P = pd.read_csv("work/transients2/cls/p1084_t/plan_all.csv", dtype={"prog": str}); P = P[(P.id == "P1084_T60") & (P.filt == "f158")].sort_values("start")
rows = []; prof = {}; done = set()
for r in P.itertuples():
    blk = int(round(r.roll / 10.0))
    if blk in done: continue
    name = "%s_wfi%02d_%s" % (r.exp, r.det, r.filt)
    try: x, y = C.sky2pix(r.prog, name, RA, DEC); x, y = float(x[0]), float(y[0])
    except Exception: continue
    if not (430 < x < 4088 - 430 and 430 < y < 4088 - 430): continue
    arr, meta = calio.read_cal("roman/public/%s/L2/%s_cal.asdf" % (r.prog, name), names=("data", "dq")); img = arr["data"].astype(float); img[(arr["dq"] & 1) > 0] = np.nan
    img -= np.nanmedian(img[::5, ::5]); th = np.radians(np.arange(0, 360, 0.5)); rad = np.arange(100, 400, 2.0)
    xx = x + rad[None, :] * np.cos(th[:, None]); yy = y + rad[None, :] * np.sin(th[:, None])
    v = img[np.clip(np.round(yy).astype(int), 0, 4087), np.clip(np.round(xx).astype(int), 0, 4087)] * (rad[None, :] / 200.0) ** 2   # r^2 weight flattens the halo
    p = np.nanmedian(v, axis=1); p = p - np.nanmedian(p); sd = 1.4826 * np.nanmedian(np.abs(p)); prof[r.roll] = p
    pk, pr = find_peaks(np.r_[p, p[:40]], height=6 * sd, distance=10, prominence=4 * sd); pk = np.unique(pk % len(p))
    with asdf.open(C.wcs_path(r.prog, name)) as af:
        w = af["roman"]["wcs_l2"]; ra0, de0 = w(x, y)
        for k in pk:
            ra1, de1 = w(x + 300 * np.cos(th[k]), y + 300 * np.sin(th[k])); pa = np.degrees(np.arctan2((ra1 - ra0) * np.cos(np.radians(de0)), de1 - de0)) % 360
            rows.append(dict(exp=name, date=r.start[:10], roll=r.roll, x=x, y=y, det_angle=float(np.degrees(th[k])), height_sd=float(p[k] / sd), sky_pa=float(pa), pa_minus_roll=float((pa - r.roll) % 360)))
    done.add(blk); print(name, "roll %.2f star at %.0f %.0f: %d peaks" % (r.roll, x, y, len(pk)), flush=True)
    if len(done) >= 4: break
o = pd.DataFrame(rows); o.to_csv(OUT + "spikes.csv", index=False); pd.set_option("display.width", 200)
print(o.round(1).to_string(index=False))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(9, 4))
for k, p in prof.items(): ax.plot(np.arange(0, 360, 0.5), p / np.nanmax(p), lw=0.7, label="roll %.0f" % k)
ax.set_xlabel("detector-frame angle (deg)"); ax.set_ylabel("normalised azimuthal profile"); ax.legend(); fig.tight_layout(); fig.savefig(OUT + "spikes_profile.png", dpi=80)
