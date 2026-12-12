"""Point-source excess of N1433_r_0392 with controls (amendment S-A2 of RULES_followup_2026-12-12.md).
Counts of peaks of the 0.2 arcsec aperture image (after subtracting the azimuthal mean profile and a 1.5 arcsec high-pass)
inside 1 and 2 Re against the 5-13 Re field, for the object, for blank positions, for smooth exponential models injected at
those positions (zero point and error), and for model galaxies built from the NGC 300 red-giant luminosity function at 9.04
and 18.63 Mpc (prediction). Epoch test: sources of one epoch measured in the other.
usage: s06_points_control.py <filt> [nplace=40] [grid offset "dx,dy" in Re]     output: work/dwarfgal/sbf/points_control_<filt>[_g<offset>].csv, .txt
The comparison grid has a spacing of 4.5 Re; grids offset by 2.25 Re in x, in y and in both give further positions whose 1 Re discs do not overlap
those of the first grid (their 2 Re discs do, so only the 1 Re statistic of the combined set is independent)."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, glob, warnings, numpy as np, pandas as pd
from scipy import ndimage as ndi
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); from s01_sbf import PIX, UJY, RAP, B1, apimage, apcorr, smooth_model
filt = sys.argv[1]; NPL = int(sys.argv[2]) if len(sys.argv) > 2 else 40; OFF = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.0, 0.0]; SUF = "" if len(sys.argv) <= 3 else "_g" + sys.argv[3].replace(",", "_").replace(".", "p"); O = "work/dwarfgal/sbf"; RE = 4.27; QAX = 0.87; re_px = RE / PIX; L = []
AB = lambda f: -2.5 * np.log10(np.maximum(f, 1e-9) / 3631e6); FL = lambda m: 3631e6 * 10 ** (-0.4 * m); h = int(13.5 * re_px); RNG = np.random.default_rng(20261212 + int(100 * OFF[0] + 10000 * OFF[1]))
def P(s=""): L.append(s); print(s, flush=True)
c = np.arange(2 * h + 1) - h; RR = np.hypot(c[:, None], c[None, :]); KR = (RR / 3).astype(int); RRe = RR / re_px
def detimg(sub):
    """aperture image of the sub-image after removing the azimuthal mean profile about its centre (sources clipped) and a 1.5 arcsec high-pass"""
    bad = ~np.isfinite(sub); z = np.where(bad, 0, sub).astype("f4"); H0 = z - ndi.gaussian_filter(z, 1.5 / PIX); s0 = 1.4826 * np.median(np.abs(H0[::3, ::3] - np.median(H0[::3, ::3])))
    m = ((~bad) & ~ndi.binary_dilation(H0 > 4 * s0, iterations=3)).astype("f4"); cnt = np.bincount(KR.ravel(), weights=m.ravel()); tot = np.bincount(KR.ravel(), weights=(z * m).ravel())
    prof = np.where(cnt >= 5, tot / np.maximum(cnt, 1), np.nan); g = np.isfinite(prof); rc = (np.arange(len(prof)) + 0.5) * 3; z2 = z - np.interp(RR, rc[g], prof[g]).astype("f4")
    return apimage(z2 - ndi.gaussian_filter(z2, 1.5 / PIX)), ~bad
def detect(sub, ac, sig=None):
    A, good = detimg(sub)
    if sig is None: v = A[::5, ::5]; sig = 1.4826 * np.median(np.abs(v - np.median(v)))
    pk = (A == ndi.maximum_filter(A, 7)) & (A > 3 * sig); y, x = np.nonzero(pk); return x, y, A[y, x] / ac, sig, A, good
def counts(x, y, f, good, lo, hi):
    r = np.hypot(x - h, y - h) / re_px; m = AB(f); b = (m >= lo) & (m < hi); a1 = (good & (RRe < 1)).sum(); a2 = (good & (RRe < 2)).sum(); af = (good & (RRe > 5) & (RRe < 13)).sum()
    n1 = int((b & (r < 1)).sum()); n2 = int((b & (r < 2)).sum()); nf = int((b & (r > 5) & (r < 13)).sum()); return n1, n2, nf, n1 - nf * a1 / af, n2 - nf * a2 / af
def star_gal(ftot, mags, spsf):
    """model galaxy: point sources of the given magnitudes distributed as an exponential disc, the remaining light smooth"""
    k = len(mags); r = RNG.gamma(2.0, re_px / B1, k); t = RNG.uniform(0, 2 * np.pi, k); x = np.rint(h + r * np.cos(t)).astype(int); y = np.rint(h + r * np.sin(t)).astype(int); g = (x >= 0) & (x <= 2 * h) & (y >= 0) & (y <= 2 * h)
    a = np.zeros((2 * h + 1, 2 * h + 1), "f4"); fs = FL(np.asarray(mags)); np.add.at(a, (y[g], x[g]), fs[g]); a = ndi.gaussian_filter(a, spsf); rest = max(ftot - fs.sum(), 0.0)
    return a + smooth_model(2 * h + 1, re_px, rest, QAX, RNG.uniform(0, np.pi))
# images
fl = sorted(glob.glob("%s/cand_%s_*.npy" % (O, filt))); fl = [f for f in fl if "_sbf" not in f]; ims = [np.load(f).astype("f4") * UJY for f in fl]
for a in ims: a[a == 0] = np.nan
im = np.nanmean(ims, axis=0) if len(ims) > 1 else ims[0]; J = json.load(open(fl[0].replace(".npy", ".json"))); x0, y0 = int(round(J["x"])), int(round(J["y"])); cut = lambda a, x, y: a[y - h:y + h + 1, x - h:x + h + 1]
ac, nac = apcorr(im); spsf = RAP / np.sqrt(-2 * np.log(1 - ac)); acs = [apcorr(a)[0] for a in ims]
# the object
sub = cut(im, x0, y0); x, y, f, sig, A, good = detect(sub, ac); r = np.hypot(x - h, y - h) / re_px; m = AB(f)
ann = good & (RRe > 4) & (RRe < 8); z = np.nan_to_num(sub); sky = np.median(z[ann]); ftot = float((z - sky)[good & (RRe < 2)].sum() / 0.848)
P("%s, mean of %d epochs: aperture correction %.3f (%d stars), 3-sigma limit %.2f AB; object flux inside 2 Re / 0.848 = %.1f uJy" % (filt.upper(), len(ims), ac, nac, AB(3 * sig / ac), ftot))
# completeness with the profile-subtracted detection: artificial stars inside 2 Re of the object
comp = {}
for mm in np.arange(24.25, 27.76, 0.5):
    rec = tot = 0
    for it in range(5):
        t = RNG.uniform(0, 2 * np.pi, 40); rad = 2 * re_px * np.sqrt(RNG.uniform(0, 1, 40)); ax = np.rint(h + rad * np.cos(t)).astype(int); ay = np.rint(h + rad * np.sin(t)).astype(int); add = np.zeros_like(sub); np.add.at(add, (ay, ax), FL(mm)); add = ndi.gaussian_filter(add, spsf)
        xd, yd, fd, _, _, _ = detect(sub + add, ac, sig)
        for a, b in zip(ax, ay):
            k = np.hypot(xd - a, yd - b) < 2.5; tot += 1; rec += bool(k.any() and np.abs(AB(fd[k].max()) - mm) < 0.75)
    comp[mm] = rec / tot
P("   completeness inside 2 Re: " + ", ".join("%.2f: %.2f" % (k, v) for k, v in comp.items())); good_bins = [k for k, v in comp.items() if v >= 0.3]; LO, HI = min(good_bins) - 0.25, max(good_bins) + 0.25
RANGES = {"complete": (LO, HI), "25.5-27.0": (25.5, 27.0)}
P("   mag bin    N(<1Re)  N(<2Re)  field 5-13 Re  (expected inside 1 Re, 2 Re)")
a1 = (good & (RRe < 1)).sum(); a2 = (good & (RRe < 2)).sum(); af = (good & (RRe > 5) & (RRe < 13)).sum()
for lo in np.arange(24.0, 27.6, 0.5):
    n1, n2, nf, e1, e2 = counts(x, y, f, good, lo, lo + 0.5); P("   %.1f-%.1f  %4d  %4d  %5d   (%.1f, %.1f)" % (lo, lo + 0.5, n1, n2, nf, nf * a1 / af, nf * a2 / af))
rows = []
for nm, (lo, hi) in RANGES.items():
    n1, n2, nf, e1, e2 = counts(x, y, f, good, lo, hi); rows.append(dict(kind="object", range=nm, px=x0, py=y0, n1=n1, n2=n2, nf=nf, ex1=e1, ex2=e2))
# luminosity function of NGC 300 red giants
lp = pd.read_csv("work/dwarfgal/N1433/detail/N1433_r_0392_legacy_phot.csv").set_index("band").mag; Vtot = lp["g"] - 0.59 * (lp["g"] - lp["r"]) - 0.01 + 2.5 * np.log10(0.848)
per = float(open("work/dwarfgal/n300/lum_scale.txt").read().split("luminosity: ")[1].split()[0]); p = json.load(open("work/dwarfgal/n300/b0_params.json")); M = pd.read_parquet("work/dwarfgal/n300/merged.parquet"); col = M.m062 - M.m158; rid = np.interp(M.m158 - p["trgb"], p["ridge_dm"], p["ridge_col"])
st = (M.sep_062 < 0.1) & (M.is_extended_158 == False) & (M.conc > p["conc_lo"]) & (M.conc < p["conc_hi"]) & (col > rid - p["blue_w"]) & (col < rid + p["red_w"]) & (M.r_arcmin > 14); dm = (M.m158 - p["trgb"])[st]; box = dm[(dm > p["dm_bright"]) & (dm < 3.0)].values
DIST = (9.04, 18.63); NORM = (1 / 1.6, 1.0, 1.6)
def mock_mags(d, norm):
    LV = 10 ** (-0.4 * (Vtot - 5 * np.log10(d * 1e5) - 4.83)); n = RNG.poisson(LV * per * norm); return RNG.choice(box, n) + p["trgb"] + 5 * np.log10(d / 1.94), LV
if filt == "f158":
    for d in DIST: mg, LV = mock_mags(d, 1.0); P("   model at %.2f Mpc: L_V = %.2e L_sun, %d red giants within 3 mag of the tip (tip at %.2f AB); they carry %.1f of %.1f uJy" % (d, LV, len(mg), p["trgb"] + 5 * np.log10(d / 1.94), FL(mg).sum(), ftot))
# comparison placements
g = np.arange(-40, 41) * 4.5 * re_px; PL = [(int(x0 + a + OFF[0] * re_px), int(y0 + b + OFF[1] * re_px)) for a in g for b in g if np.hypot(a + OFF[0] * re_px, b + OFF[1] * re_px) >= 10 * re_px and h <= x0 + a + OFF[0] * re_px < im.shape[1] - h - 1 and h <= y0 + b + OFF[1] * re_px < im.shape[0] - h - 1]
RNG.shuffle(PL); used = 0
for (px, py) in PL:
    if used >= NPL: break
    s = cut(im, px, py)
    if np.isfinite(s).mean() < 0.98: continue
    xb, yb, fb, sb, _, gb = detect(s, ac)
    if (AB(fb[np.hypot(xb - h, yb - h) < 2 * re_px]) < 24.0).any(): continue           # a bright source inside 2 Re: not comparable with the object
    used += 1; sets = [("blank", s)]; sm = smooth_model(2 * h + 1, re_px, ftot, QAX, RNG.uniform(0, np.pi)); sets.append(("smooth", s + sm))
    if filt == "f158":
        for d in DIST:
            for nrm in NORM: sets.append(("mock_%.2f_x%.2f" % (d, nrm), s + star_gal(ftot, mock_mags(d, nrm)[0], spsf)))
    for kind, img in sets:
        xd, yd, fd, _, _, gd = detect(img, ac, sb if kind == "blank" else None)
        for nm, (lo, hi) in RANGES.items():
            n1, n2, nf, e1, e2 = counts(xd, yd, fd, gd, lo, hi); rows.append(dict(kind=kind, range=nm, px=px, py=py, n1=n1, n2=n2, nf=nf, ex1=e1, ex2=e2))
R = pd.DataFrame(rows); R.to_csv("%s/points_control_%s%s.csv" % (O, filt, SUF), index=False)
for nm, (lo, hi) in RANGES.items():
    k = R[R.range == nm]; o = k[k.kind == "object"].iloc[0]; s = k[k.kind == "smooth"]; P(); P("RANGE %s (%.1f to %.1f AB); %d comparison positions" % (nm, lo, hi, used))
    P("   object: %d inside 1 Re, %d inside 2 Re, %d in the field -> excess %+.1f (1 Re), %+.1f (2 Re)" % (o.n1, o.n2, o.nf, o.ex1, o.ex2))
    for kind in [q for q in k.kind.unique() if q != "object"]:
        t = k[k.kind == kind]; P("   %-16s N(<1Re) mean %5.2f  N(<2Re) mean %5.2f | excess 1 Re: mean %+.2f rms %.2f, max %+.1f | excess 2 Re: mean %+.2f rms %.2f, max %+.1f | placements with excess >= object: %d (1 Re), %d (2 Re) of %d" % (kind, t.n1.mean(), t.n2.mean(), t.ex1.mean(), t.ex1.std(), t.ex1.max(), t.ex2.mean(), t.ex2.std(), t.ex2.max(), (t.ex1 >= o.ex1).sum(), (t.ex2 >= o.ex2).sum(), len(t)))
    P("   object against the smooth models: %+.1f scatter (1 Re), %+.1f scatter (2 Re)" % ((o.ex1 - s.ex1.mean()) / s.ex1.std(), (o.ex2 - s.ex2.mean()) / s.ex2.std()))
# epoch test
if len(ims) == 2 and not SUF:
    P(); P("EPOCH TEST (sources of 25.5-27.0 AB found in one epoch, measured at the same pixel in the other; fraction above 2 sigma there, median flux ratio)")
    def epoch(suba, subb, aca, acb, sel_r):
        xa, ya, fa, sa, _, _ = detect(suba, aca); Ab, gb = detimg(subb); v = Ab[::5, ::5]; sgb = 1.4826 * np.median(np.abs(v - np.median(v))); ma = AB(fa); r = np.hypot(xa - h, ya - h) / re_px
        k = (ma >= 25.5) & (ma < 27.0) & sel_r(r); fb = ndi.maximum_filter(Ab, 3)[ya[k], xa[k]] / acb; return int(k.sum()), int((fb * acb > 2 * sgb).sum()), float(np.median(fb / fa[k])) if k.sum() else np.nan
    E = []
    for i, j in ((0, 1), (1, 0)):
        for nm, sel in (("inside 1 Re", lambda r: r < 1), ("inside 2 Re", lambda r: r < 2), ("field 5-13 Re", lambda r: (r > 5) & (r < 13))):
            n, k, md = epoch(cut(ims[i], x0, y0), cut(ims[j], x0, y0), acs[i], acs[j], sel); E.append(("object", i, nm, n, k, md))
        # controls at the comparison positions: smooth models (noise peaks) and smooth models plus artificial stars of 26.25 AB
        tn = tk = an = ak = 0
        for (px, py) in list(R[(R.kind == "smooth") & (R.range == "complete")][["px", "py"]].itertuples(index=False))[:20]:
            sm = smooth_model(2 * h + 1, re_px, ftot, QAX, RNG.uniform(0, np.pi)); sa, sb_ = cut(ims[i], px, py) + sm, cut(ims[j], px, py) + sm; n, k, md = epoch(sa, sb_, acs[i], acs[j], lambda r: r < 2); tn += n; tk += k
            t = RNG.uniform(0, 2 * np.pi, 12); rad = 2 * re_px * np.sqrt(RNG.uniform(0, 1, 12)); axx = np.rint(h + rad * np.cos(t)).astype(int); ayy = np.rint(h + rad * np.sin(t)).astype(int); add = np.zeros_like(sm); np.add.at(add, (ayy, axx), FL(26.25))
            n2_, k2_, _ = epoch(sa + ndi.gaussian_filter(add, RAP / np.sqrt(-2 * np.log(1 - acs[i]))), sb_ + ndi.gaussian_filter(add, RAP / np.sqrt(-2 * np.log(1 - acs[j]))), acs[i], acs[j], lambda r: r < 2); an += n2_ - n; ak += k2_ - k
        E.append(("smooth models, inside 2 Re (20 positions)", i, "", tn, tk, np.nan)); E.append(("artificial stars 26.25 AB on smooth models (net of the smooth models)", i, "", an, ak, np.nan))
    for (kind, i, nm, n, k, md) in E: P("   found in epoch %d: %-70s %-14s %4d sources, %4d above 2 sigma in the other epoch (%.2f)%s" % (i + 1, kind, nm, n, k, k / max(n, 1), ("; median flux ratio %.2f" % md) if np.isfinite(md) else ""))
open("%s/points_control_%s%s.txt" % (O, filt, SUF), "w").write("\n".join(L) + "\n")
