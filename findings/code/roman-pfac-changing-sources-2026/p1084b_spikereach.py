"""How far do the diffraction spikes of a bright star reach at a level that matters for 0.2 arcsec aperture photometry?
On the F158 exposure of 2026-12-07 used by p1084b_spikes.py (G 8.19 star at detector position 3640, 839 of WFI10) the excess along each of
the 12 measured spike directions is measured in strips 5 px wide and 60 px long, centred at radii of 150 to 3000 px, against the mean
of the two strips rotated by +-4 degrees about the star (local background); converted to nJy in a 0.2 arcsec aperture (10.4 px;
1 MJy/sr = 284.4 nJy per 0.11 arcsec pixel).  The median over the spikes that stay on the detector is reported per radius, and the
radius where it falls below 10 nJy and 3 nJy; a star fainter by dG scales by 10^(-0.4 dG).
usage: p1084b_spikereach.py -> work/transients2/p1084_b/spike_reach.csv, spike_reach.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calio
OUT = "work/transients2/p1084_b/"; S = pd.read_csv(OUT + "spikes.csv"); rows = []; L = []; P = lambda s: (L.append(s), print(s))
for name, g in S.groupby("exp"):
    x0, y0 = g.x.iloc[0], g.y.iloc[0]; prog = "1084"
    arr, meta = calio.read_cal("roman/public/%s/L2/%s_cal.asdf" % (prog, name), names=("data", "dq")); img = arr["data"].astype(float); img[(arr["dq"] & 1) > 0] = np.nan
    def strip(ang, r):
        t = np.radians(ang); u = np.arange(-30, 31); v = np.arange(-2, 3); uu, vv = np.meshgrid(u, v)
        xx = np.round(x0 + (r + uu) * np.cos(t) - vv * np.sin(t)).astype(int); yy = np.round(y0 + (r + uu) * np.sin(t) + vv * np.cos(t)).astype(int)
        ok = (xx >= 4) & (xx < 4084) & (yy >= 4) & (yy < 4084)
        if ok.mean() < 0.9: return np.nan
        return float(np.nanmedian(img[yy[ok], xx[ok]]))
    for r in list(range(150, 1000, 100)) + list(range(1000, 3100, 200)):
        ex = []
        for a in g.det_angle:
            s = strip(a, r); b = np.nanmean([strip(a + 4, r), strip(a - 4, r)])
            if np.isfinite(s) and np.isfinite(b): ex.append((s - b) * 284.4 * 10.4)
        if len(ex) >= 2: rows.append(dict(exp=name, roll=round(g.roll.iloc[0], 1), radius_px=r, radius_arcsec=round(r * 0.11, 1), n_spikes=len(ex), excess_nJy_median=round(float(np.median(ex)), 1), excess_nJy_max=round(float(np.max(ex)), 1), scatter=round(float(np.std(ex)), 1)))
    print(name, "done", flush=True)
o = pd.DataFrame(rows); o.to_csv(OUT + "spike_reach.csv", index=False); pd.set_option("display.width", 200); P("G 8.19 star (Gaia DR3), F158; excess along the spikes in a 0.2 arcsec aperture (nJy):"); P(o.to_string(index=False))
open(OUT + "spike_reach.txt", "w").write("\n".join(L) + "\n")
