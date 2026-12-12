"""Task 8 (T03): calibrate the prism trace position, wavelength zero point/pitch and flux scale on stars, per visit and detector.
usage: spec_t03_cal.py <tag> <det> <prism exposures, comma list> <f062:exp,f087:exp,f106:exp,f129:exp,f158:exp,f184:exp>
For every isolated point source (AB(F158) 16.5-21) with catalogue fluxes in >=4 bands:
  - rows y0-130..y0+200 around the direct position, sky from side bands per row
  - cross-dispersion centroid in 15-row bins -> x_c(y) = x0 + dx0 + dx1*(y - y0)
  - 1-D spectrum (sum over |x - x_c| <= 4 px) compared with the model  A * F_lambda(w_i) * S_i  placed at  y_i = y0 + y_blue - pitch*i
    (w_i, S_i: CRDS prism absflux grid; F_lambda from the star's own broad-band catalogue fluxes), smoothed with a 1-px Gaussian;
    free parameters y_blue, pitch, A.  A = 1 means that the CRDS sensitivity reproduces the observed DN/s (flux-scale control).
Outputs: work/transients2/spec/trace/cal_<tag>.csv (per star), cal_<tag>.png, and an entry in work/transients2/spec/trace_model.json."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
DXG = float(sys.argv[5]) if len(sys.argv) > 5 else 23.6      # trace x offset at the detector centre (first guess); +17.4 px per half detector in x
tag, det = sys.argv[1], int(sys.argv[2]); names = sys.argv[3].split(","); ef = dict(kv.split(":") for kv in sys.argv[4].split(","))
img, sd, n = L.load_stack(names, det, mask=False); wl, S = L.sensitivity(det)
c = pd.read_parquet("work/transients/cat/1062/%s_f158.parquet" % ef["f158"]); c = c[c.det == det]
ab = 31.4 - 2.5 * np.log10(c.psf_flux.clip(lower=1e-3))
s = c[(~c.is_extended) & (ab > 16.5) & (ab < 21.0) & (c.psf_flags == 0) & (c.x_psf > 30) & (c.x_psf < 4020) & (c.y_psf > 140) & (c.y_psf < 3880)].copy(); s["ab"] = ab[s.index]
b = c[ab < 23.5]; tb = cKDTree(b[["x_psf", "y_psf"]].values); babs = 31.4 - 2.5 * np.log10(b.psf_flux.clip(lower=1e-3).values)
keep = []
for r in s.itertuples():      # isolation: nothing within 3 mag of the star inside the trace box (+-25 px in x, -220..+150 px in y of the star)
    idx = tb.query_ball_point([r.x_psf, r.y_psf], 230.0); bad = 0
    for i in idx:
        dx, dy = b.x_psf.values[i] - r.x_psf, b.y_psf.values[i] - r.y_psf
        if abs(dx - (DXG + 17.4 * (r.x_psf - 2044) / 2044)) < 25 and -220 < dy < 150 and (abs(dx) + abs(dy)) > 2 and babs[i] < r.ab + 3: bad += 1
    keep.append(bad == 0)
s = s[np.array(keep)]; print("%s det %d: %d exposures combined; isolated stars: %d" % (tag, det, n, len(s)), flush=True)
rows = []; prof = []
for r in s.itertuples():
    x0, y0 = r.x_psf, r.y_psf; ys = np.arange(int(round(y0)) - 130, int(round(y0)) + 201); gx = DXG + 17.4 * (x0 - 2044) / 2044; xs = np.arange(int(round(x0 + gx)) - 20, int(round(x0 + gx)) + 21)
    if xs.min() < 0 or xs.max() > 4087: continue
    cut = img[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].copy(); off = xs - (x0 + gx)
    side = (np.abs(off) > 8); cut -= np.nanmedian(cut[:, side], axis=1)[:, None]
    # cross-dispersion position: Gaussian-weighted centroid of the bright part of the trace (rows y0-45..y0+60), tilt from two halves
    def cen(k0, k1):
        p = np.nansum(cut[k0:k1], axis=0); core = np.abs(off) <= 12
        if not np.isfinite(p).all() or p[core].max() <= 8 * np.nanstd(p[side]): return np.nan
        xcg = xs[core][p[core].argmax()]
        for _ in range(8):
            w = np.exp(-0.5 * ((xs - xcg) / 1.5) ** 2) * (p > 0); xcg = (w * p * xs).sum() / (w * p).sum()
        return xcg
    j0 = int(round(y0)) - ys[0]
    xm = cen(j0 - 45, j0 + 60); xlo = cen(j0 - 45, j0); xhi = cen(j0 + 20, j0 + 100)
    if not np.isfinite(xm): continue
    dx1 = (xhi - xlo) / (60.0 + 22.5) if np.isfinite(xlo) and np.isfinite(xhi) else 0.0      # centres of the two halves: -22.5 and +60
    dx0 = xm - x0 - dx1 * 7.5
    pm = np.nansum(cut[j0 - 45:j0 + 60], axis=0); wm = np.abs(xs - xm) <= 4.5; psig = np.sqrt(max((pm[wm] * (xs[wm] - xm) ** 2).sum() / pm[wm].sum(), 0.01))
    xc = x0 + dx0 + dx1 * (ys - y0); spec = np.array([np.nansum(cut[j][np.abs(xs - xc[j]) <= 4]) for j in range(len(ys))])
    # red edge (sharp long-wavelength cut-off): half-maximum crossing below the peak of the smoothed spectrum
    sm = np.convolve(spec, np.ones(3) / 3, mode="same"); kpk = np.nanargmax(sm[j0 - 90:j0 + 20]) + j0 - 90; pk = np.median(sm[kpk:kpk + 15]); k = kpk
    while k > 2 and sm[k] > 0.5 * pk: k -= 1
    y_red = ys[k] + (0.5 * pk - sm[k]) / max(sm[k + 1] - sm[k], 1e-9)
    fb = L.band_fluxes("1062", ef, det, x0, y0); fb = {k_: v for k_, v in fb.items() if not k_.endswith("_kron")}
    if len(fb) < 4: continue
    base = L.flam_from_bands(fb, wl) * S                                # DN/s per wavelength sample
    def model(p):
        pitch, A = p; yi = y_red + pitch * (194 - np.arange(195))       # sample 194 (1796 nm) at the red edge
        m = np.interp(ys, yi[::-1], (base / pitch)[::-1], left=0, right=0)
        return A * gaussian_filter1d(m, 1.0)
    best = least_squares(lambda p: (model(p) - spec), [0.97, 0.5], bounds=([0.8, 0.02], [1.2, 20]))
    pitch, A = best.x; res = spec - model(best.x); yb = y_red - y0 + 194 * pitch
    # wavelength-scale control on red stars: wavelength of the minimum between the J and H peaks (water band, ~1400 nm in M dwarfs)
    wy = np.interp(ys, (y_red + pitch * (194 - np.arange(195)))[::-1], wl[::-1]); band = (wy > 1280) & (wy < 1560)
    ratio = sm / np.maximum(model(best.x), 1e-9); wdip = wy[band][np.argmin(ratio[band])] if band.sum() > 5 else np.nan
    depth = 1 - np.min(ratio[band]) / np.median(ratio[(wy > 1220) & (wy < 1300) | (wy > 1560) & (wy < 1680)]) if band.sum() > 5 else np.nan
    rows.append(dict(x0=x0, y0=y0, ab=r.ab, psf_sigma=psig, dx0=dx0, dx1=dx1, y_red=y_red - y0, y_blue=yb, pitch=pitch, A=A, rms_frac=np.std(res) / max(spec.max(), 1e-9), nband=len(fb), peak=spec.max(),
                     col_106_158=-2.5 * np.log10(fb.get("f106", np.nan) / fb.get("f158", np.nan)), w_dip=wdip, dip_depth=depth))
    prof.append((ys - y0, spec, model(best.x)))
T = pd.DataFrame(rows); T.to_csv("%s/trace/cal_%s.csv" % (L.W, tag), index=False)
g = T[(T.rms_frac < 0.10) & (T.pitch > 0.82) & (T.pitch < 1.18)].reset_index(drop=True)
print("stars measured %d, good fits (rms < 8%% of peak) %d" % (len(T), len(g)))
def rob(v): return float(np.median(v)), float(1.4826 * np.median(np.abs(v - np.median(v))))
out = dict(det=det, exposures=names, nstars=len(g))
for k in ("dx0", "dx1", "y_red", "y_blue", "pitch", "A", "psf_sigma"):
    m, sdv = rob(g[k].values); out[k] = m; out[k + "_scatter"] = sdv; print("  %-7s median %9.4f  robust scatter %.4f" % (k, m, sdv))
# field dependence (linear) of dx0 and y_blue
for k in ("dx0", "y_red", "A"):
    M = np.c_[np.ones(len(g)), (g.x0 - 2044) / 2044, (g.y0 - 2044) / 2044]; okk = np.ones(len(g), bool)
    for _ in range(4):
        co, *_ = np.linalg.lstsq(M[okk], g[k].values[okk], rcond=None); rr = g[k].values - M @ co; sg = 1.4826 * np.median(np.abs(rr[okk])); okk = np.abs(rr) < 3.5 * max(sg, 1e-6)
    rr = rr[okk]; out[k + "_field_n"] = int(okk.sum())
    out[k + "_field"] = [float(v) for v in co]; out[k + "_field_rms"] = float(np.std(rr)); print("  %-7s = %.3f %+.3f*u %+.3f*v  (u,v = (x,y)-2044)/2044); rms %.3f" % (k, *co, np.std(rr)))
out["length_px"] = 194 * out["pitch"]
d = g[(g.dip_depth > 0.08) & (g.col_106_158 > 0.15)]
if len(d): print("  water-band control (stars with a >8%% dip and red colour): n=%d  wavelength of the minimum: median %.0f nm, scatter %.0f nm (expected ~1400 nm for M dwarfs)" % (len(d), d.w_dip.median(), 1.4826 * np.median(np.abs(d.w_dip - d.w_dip.median())))); out["w_dip_median_nm"] = float(d.w_dip.median()); out["w_dip_n"] = len(d)
js = "%s/trace_model.json" % L.W; J = json.load(open(js)) if os.path.exists(js) else {}
J[tag] = out
if "prism" not in J or tag.endswith("wfi01_e2"):
    J["prism"] = dict(dx_blue=out["dx0"] + out["dx1"] * out["y_blue"], dy_blue=out["y_blue"], dx_red=out["dx0"] + out["dx1"] * out["y_red"], dy_red=out["y_red"],
                      note="offset of the 0.751 um and 1.796 um ends of the prism trace from the undispersed detector position (px); measured on %s" % tag)
json.dump(J, open(js, "w"), indent=1)
fig, ax = plt.subplots(2, 3, figsize=(16, 8)); ax = ax.ravel()
order = np.argsort(T.ab.values)
for a, k in zip(ax[:3], order[[0, len(order) // 2, -1]]):
    dy, sp, mo = prof[k]; a.plot(dy, sp, "k", lw=0.8, label="observed (DN/s per row)"); a.plot(dy, mo, "r", lw=1, label="A*F_lambda*S model"); a.set_title("star AB(F158)=%.2f  A=%.2f pitch=%.3f y_red=%.1f" % (T.ab[k], T.A[k], T.pitch[k], T.y_red[k]), fontsize=9)
    a.set_xlabel("y - y_direct (px)"); a.legend(fontsize=7)
ax[3].scatter(g.ab, g.A, s=10); ax[3].axhline(1, color="gray"); ax[3].set_xlabel("AB F158"); ax[3].set_ylabel("A = observed / predicted (flux-scale control)"); ax[3].set_ylim(0, 2.5)
ax[4].scatter(g.x0, g.dx0, s=10, label="dx0 vs x"); ax[4].scatter(g.y0, g.dx0, s=10, label="dx0 vs y"); ax[4].legend(); ax[4].set_xlabel("detector x or y (px)"); ax[4].set_ylabel("trace x offset at y_direct (px)")
ax[5].scatter(g.x0, g.y_red, s=10, label="y_red vs x"); ax[5].scatter(g.y0, g.y_red, s=10, label="y_red vs y"); ax[5].legend(); ax[5].set_ylabel("y offset of the red (1.80 um) edge (px)")
plt.tight_layout(); plt.savefig("%s/trace/cal_%s.png" % (L.W, tag), dpi=80); print("wrote", js)
