"""Figure for the follow-up on N1433_r_0392: (a) F158 mean of two epochs, (b) the same after subtracting the azimuthal
profile and a 1.5 arcsec high-pass, with the peaks of 25.5-27.0 AB marked and circles at 1 and 2 Re, (c) the excess counts
inside 1 Re of the object against the smooth models and the star models at 9.04 and 18.63 Mpc (points_control_f158.csv).
usage: s10_followup_fig.py     output: skydex/dwarfgal/followup-distance-tests/points_f158.webp, points_f158_sources.csv"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, io, json, glob, warnings, numpy as np, pandas as pd
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); from s01_sbf import PIX, UJY, RAP, apimage, apcorr
O = "work/dwarfgal/sbf"; OUT = "skydex/dwarfgal/followup-distance-tests"; os.makedirs(OUT, exist_ok=True); RE = 4.27; re_px = RE / PIX; h = int(13.5 * re_px); AB = lambda f: -2.5 * np.log10(np.maximum(f, 1e-9) / 3631e6)
c = np.arange(2 * h + 1) - h; RR = np.hypot(c[:, None], c[None, :]); KR = (RR / 3).astype(int)
fl = sorted(f for f in glob.glob(O + "/cand_f158_*.npy")); ims = [np.load(f).astype("f4") * UJY for f in fl]
for a in ims: a[a == 0] = np.nan
im = np.nanmean(ims, axis=0); J = json.load(open(fl[0].replace(".npy", ".json"))); x0, y0 = int(round(J["x"])), int(round(J["y"])); ac = apcorr(im)[0]; sub = im[y0 - h:y0 + h + 1, x0 - h:x0 + h + 1]
bad = ~np.isfinite(sub); z = np.where(bad, 0, sub).astype("f4"); H0 = z - ndi.gaussian_filter(z, 1.5 / PIX); s0 = 1.4826 * np.median(np.abs(H0[::3, ::3] - np.median(H0[::3, ::3])))
m = ((~bad) & ~ndi.binary_dilation(H0 > 4 * s0, iterations=3)).astype("f4"); cnt = np.bincount(KR.ravel(), weights=m.ravel()); tot = np.bincount(KR.ravel(), weights=(z * m).ravel())
prof = np.where(cnt >= 5, tot / np.maximum(cnt, 1), np.nan); g = np.isfinite(prof); rc = (np.arange(len(prof)) + 0.5) * 3; z2 = z - np.interp(RR, rc[g], prof[g]).astype("f4"); H = z2 - ndi.gaussian_filter(z2, 1.5 / PIX); A = apimage(H)
v = A[::5, ::5]; sig = 1.4826 * np.median(np.abs(v - np.median(v))); pk = (A == ndi.maximum_filter(A, 7)) & (A > 3 * sig); y, x = np.nonzero(pk); mag = AB(A[y, x] / ac); r = np.hypot(x - h, y - h) / re_px
S = pd.DataFrame(dict(dx_arcsec=-(x - h) * PIX, dy_arcsec=(y - h) * PIX, r_re=r, f158_ab=mag)); S = S[S.r_re < 3].sort_values("r_re"); S.round(3).to_csv(OUT + "/points_f158_sources.csv", index=False)
k = int(13.0 / PIX); ext = (13.0, -13.0, -13.0, 13.0); fig, ax = plt.subplots(1, 3, figsize=(13.2, 4.5))
a = sub[h - k:h + k + 1, h - k:h + k + 1]; md = np.nanmedian(sub); sd = 1.4826 * np.nanmedian(np.abs(sub - md)); ax[0].imshow(ndi.gaussian_filter(np.nan_to_num(a - md), 1.0), origin="lower", cmap="gray", vmin=-1.5 * sd / 2, vmax=8 * sd / 2, extent=ext); ax[0].set_title("F158, mean of two epochs", fontsize=10)
b = H[h - k:h + k + 1, h - k:h + k + 1]; sh = 1.4826 * np.median(np.abs(H[::3, ::3])); ax[1].imshow(ndi.gaussian_filter(b, 1.0), origin="lower", cmap="gray", vmin=-2 * sh / 2, vmax=6 * sh / 2, extent=ext); ax[1].set_title("profile and smooth light removed; peaks of 25.5-27.0 AB", fontsize=10)
sel = (mag >= 25.5) & (mag < 27.0) & (np.abs(x - h) < k) & (np.abs(y - h) < k); ax[1].scatter(-(x[sel] - h) * PIX, (y[sel] - h) * PIX, s=70, facecolors="none", edgecolors="#f59e0b", linewidths=0.9)
for a_ in ax[:2]:
    for rr, ls in ((1, "-"), (2, "--")): a_.add_patch(plt.Circle((0, 0), rr * RE, fill=False, color="#38bdf8", lw=0.8, ls=ls))
    a_.set_xlabel("arcsec (east to the left)"); a_.set_xlim(13, -13); a_.set_ylim(-13, 13)
P = "%s/points_control_f158.csv" % O
if os.path.exists(P):
    R = pd.concat([pd.read_csv(P)] + [pd.read_csv(f).query("kind != 'object'") for f in sorted(glob.glob("%s/points_control_f158_g*.csv" % O))]); R = R[R.range == "25.5-27.0"]; o = R[R.kind == "object"].iloc[0]; bins = np.arange(-6.5, 26.6, 1.0)
    for kind, col, lab in (("smooth", "#64748b", "smooth models (no stars)"), ("mock_18.63_x1.00", "#16a34a", "star models at 18.63 Mpc"), ("mock_9.04_x1.00", "#dc2626", "star models at 9.04 Mpc")):
        t = R[R.kind == kind]; ax[2].hist(t.ex1, bins=bins, histtype="stepfilled", alpha=0.45, color=col, label="%s (%d)" % (lab, len(t)))
    ax[2].axvline(o.ex1, color="k", lw=2, label="the object"); ax[2].set_xlabel("sources inside 1 Re minus field expectation (25.5-27.0 AB)"); ax[2].set_ylabel("comparison positions"); ax[2].legend(fontsize=8, loc="upper right"); ax[2].set_title("F158 point-source excess inside 1 Re", fontsize=10)
plt.tight_layout(); buf = io.BytesIO(); plt.savefig(buf, dpi=110, format="png"); img = Image.open(buf).convert("RGB")
for q in (85, 75, 65, 55, 45):
    b = io.BytesIO(); img.save(b, "WEBP", quality=q)
    if b.tell() <= 150000: break
open(OUT + "/points_f158.webp", "wb").write(b.getvalue()); print("points_f158.webp", b.tell(), "bytes, quality", q, "; sources inside 3 Re listed:", len(S), "; inside 1 Re at 25.5-27.0:", int(((mag >= 25.5) & (mag < 27) & (r < 1)).sum()))
