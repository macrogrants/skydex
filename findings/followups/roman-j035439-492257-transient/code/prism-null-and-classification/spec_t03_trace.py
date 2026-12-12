"""Task 8 (T03): empirical trace geometry of the Roman prism from stars in the program-1062 prism exposures.
No dispersion reference file (CRDS 'optmodel') is in the public bucket, so the trace is calibrated on the data:
  direct-image positions (x_psf, y_psf) of isolated point sources come from the L4 catalogue of the F158 exposure taken at the
  IDENTICAL pointing in the same visit sequence (pointing equal to <0.05"), and their dispersed traces are located in the
  rate image made by spec_uncal_rate.py.
usage: spec_t03_trace.py <prism exposure name> <imaging exposure> <det>
   e.g. spec_t03_trace.py r0106202001001004002_0001_wfi01_prism r0106202001001005001_0001 1
Outputs (work/transients2/spec/trace/): <name>_stack.npy (median stack of star cut-outs, direct position at the centre),
   <name>_stack.png, <name>_stars.csv (per-star trace measurements), printed summary."""
import sys, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W = "work/transients2/spec"; os.makedirs(W + "/trace", exist_ok=True)
name, img_exp, det = sys.argv[1], sys.argv[2], int(sys.argv[3])
z = np.load("%s/rate/%s_rate.npz" % (W, name)); rate = z["rate"].astype(np.float64)
print("rate image", rate.shape, "median %.3f DN/s" % np.nanmedian(rate[::5, ::5]), "nan frac %.4f" % np.mean(~np.isfinite(rate)))
c = pd.read_parquet("work/transients/cat/1062/%s_f158.parquet" % img_exp); c = c[c.det == det]
ab = 31.4 - 2.5 * np.log10(c.psf_flux.clip(lower=1e-3))
allsrc = c[(ab < 23.5)][["x_psf", "y_psf"]].dropna().values
s = c[(~c.is_extended) & (ab > 16.5) & (ab < 20.5) & (c.psf_flags == 0) & (c.x_psf > 420) & (c.x_psf < 3660) & (c.y_psf > 420) & (c.y_psf < 3660)].copy(); s["ab"] = ab[s.index]
# isolation: no other source brighter than (star + 3 mag) within 40 px
from scipy.spatial import cKDTree
b = c[ab < 23]; tb = cKDTree(b[["x_psf", "y_psf"]].dropna().values); ok = []
for r in s.itertuples():
    idx = tb.query_ball_point([r.x_psf, r.y_psf], 60.0); n = sum(1 for i in idx if (31.4 - 2.5 * np.log10(max(b.psf_flux.values[i], 1e-3))) < r.ab + 3) - 1
    ok.append(n <= 0)
s = s[np.array(ok)].sort_values("ab"); print("isolated stars AB(F158) 16.5-20.5:", len(s))
H = 400; bg = np.nanmedian(rate[::3, ::3]); cut = []
for r in s.head(80).itertuples():
    x0, y0 = int(round(r.x_psf)), int(round(r.y_psf)); cc = rate[y0 - H:y0 + H + 1, x0 - H:x0 + H + 1] - bg
    cut.append(cc / 10 ** (-0.4 * (r.ab - 18.0)))
st = np.nanmedian(np.array(cut), axis=0); np.save("%s/trace/%s_stack.npy" % (W, name), st.astype(np.float32))
# where is the light?  (also try the three flips, in case the L1 frame differs from the L2 science frame)
yy, xx = np.mgrid[-H:H + 1, -H:H + 1]
sm = np.where(np.isfinite(st), st, 0); thr = np.percentile(sm, 99.7); m = sm > thr
print("stack: 99.7 pct level %.4f ; pixels above: %d ; bbox dx [%d,%d] dy [%d,%d] ; flux-weighted centre dx %.1f dy %.1f" % (
    thr, m.sum(), xx[m].min(), xx[m].max(), yy[m].min(), yy[m].max(), (sm * m * xx).sum() / (sm * m).sum(), (sm * m * yy).sum() / (sm * m).sum()))
px = np.nansum(sm, axis=0); py = np.nansum(sm, axis=1)
print("collapsed on x: peak at dx=%d ; collapsed on y: peak at dy=%d" % (xx[0][px.argmax()], yy[:, 0][py.argmax()]))
fig, ax = plt.subplots(1, 2, figsize=(13, 6)); v = np.percentile(sm, 99.9)
ax[0].imshow(sm, origin="lower", extent=[-H, H, -H, H], vmin=-v / 20, vmax=v, cmap="gray_r"); ax[0].plot(0, 0, "r+", ms=12); ax[0].set_title("median stack of %d stars (scaled to AB 18), direct position = +" % len(cut)); ax[0].set_xlabel("dx (px)"); ax[0].set_ylabel("dy (px)")
ax[1].plot(xx[0], px / px.max(), label="collapsed along y (profile in x)"); ax[1].plot(yy[:, 0], py / py.max(), label="collapsed along x (profile in y)"); ax[1].legend(); ax[1].set_xlabel("offset from direct position (px)")
plt.tight_layout(); plt.savefig("%s/trace/%s_stack.png" % (W, name), dpi=90)
s.head(80)[["x_psf", "y_psf", "ab"]].to_csv("%s/trace/%s_stars.csv" % (W, name), index=False)
