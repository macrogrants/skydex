"""Surface-brightness-fluctuation statistic on visit coadds (rules S1-S6 of RULES_followup_2026-12-12.md).
For one object and one image: the statistic at the object, at comparison placements (zero and error), on smooth Sersic
models injected at the placements (must be zero), and on models made of equal point sources (response).
usage: s01_sbf.py <label> <filt> <visit> <re_arcsec> [nplace] [axis ratio of the smooth control models]
input : work/dwarfgal/sbf/<label>_<filt>_<visit>.npy/.json (from s00_fetch.py)
output: work/dwarfgal/sbf/<label>_<filt>_<visit>_sbf.csv (one row per measurement), _sbf.json (set-up numbers)"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, numpy as np, pandas as pd
from scipy import ndimage as ndi
PIX = 0.055; UJY = PIX ** 2 * (np.pi / 648000) ** 2 * 1e12; BIN = 6; RAP = 0.2 / PIX; FMASK = 3631e6 * 10 ** (-0.4 * 24.5); B1 = 1.678
def disc(r):
    k = int(np.ceil(r)); y, x = np.ogrid[-k:k + 1, -k:k + 1]; return (x * x + y * y <= r * r).astype("f4")
def apimage(H): return ndi.correlate(H, disc(RAP), mode="constant")
def apcorr(im):
    """flux in 0.2 arcsec / flux in 1.0 arcsec for stars: 80th percentile of the ratio among isolated compact sources of 5-300 uJy"""
    z = np.nan_to_num(im); H = z - ndi.gaussian_filter(z, 1.5 / PIX); A = apimage(H); pk = (A == ndi.maximum_filter(A, 25)) & (A > 2) & (A < 300); ys, xs = np.nonzero(pk); R = []
    for y, x in zip(ys, xs):
        if min(y, x) < 40 or y > im.shape[0] - 40 or x > im.shape[1] - 40: continue
        c = z[y - 36:y + 37, x - 36:x + 37]; yy, xx = np.ogrid[-36:37, -36:37]; r = np.hypot(yy, xx); sky = np.median(c[(r > 25) & (r < 35)]); f1 = (c[r <= 1.0 / PIX] - sky).sum(); f0 = (c[r <= RAP] - sky).sum()
        if f1 > 5: R.append(f0 / f1)
    R = np.array(R); R = R[(R > 0.2) & (R < 1)]; return float(np.percentile(R, 80)), len(R)
def prep(z, bad, ac, m, niter):
    """mask sources brighter than 24.5 AB (0.2 arcsec aperture, corrected), high-pass with a masked Gaussian of 1.5 arcsec"""
    sig = 1.5 / PIX
    for it in range(niter):
        S = ndi.gaussian_filter(z * m, sig) / np.maximum(ndi.gaussian_filter(m, sig), 1e-3); H = (z - S) * (~bad)
        m = ((~bad) & ~ndi.binary_dilation(apimage(H) / ac > FMASK, structure=disc(0.4 / PIX) > 0)).astype("f4")
    S = ndi.gaussian_filter(z * m, sig) / np.maximum(ndi.gaussian_filter(m, sig), 1e-3); return np.where(m > 0, z - S, np.nan), S, m
def measure(sub, ac, re_px, M=None):
    """statistic for an object at the centre of the square sub-image; M = weight map (mean object flux per bin), derived from the image if None.
    Amendment S-A1: the azimuthal mean profile about the centre (masked pixels excluded) is subtracted before the high-pass, so that a smooth
    round model leaves no residual."""
    bad = ~np.isfinite(sub); z = np.where(bad, 0, sub).astype("f4"); H, S, m = prep(z, bad, ac, (~bad).astype("f4"), 1); N = sub.shape[0]
    c = np.arange(N) + 0.5 - N / 2; rr = np.hypot(c[:, None], c[None, :]); k = (rr / 3).astype(int); cnt = np.bincount(k.ravel(), weights=m.ravel()); tot = np.bincount(k.ravel(), weights=(z * m).ravel())
    prof = np.where(cnt >= 5, tot / np.maximum(cnt, 1), np.nan); g = np.isfinite(prof); rc = (np.arange(len(prof)) + 0.5) * 3; P2 = np.interp(rr, rc[g], prof[g]).astype("f4")
    H, S2, m = prep(z - P2, bad, ac, m, 1)
    n = N // BIN; Hb = H.reshape(n, BIN, n, BIN); ok = np.isfinite(Hb).all((1, 3)); X = np.where(ok, np.nan_to_num(Hb).sum((1, 3)), np.nan); Sb = S.reshape(n, BIN, n, BIN).sum((1, 3))
    cb = (np.arange(n) + 0.5) * BIN - N / 2; r = np.hypot(cb[:, None], cb[None, :]) / re_px; ann = ok & (r > 4) & (r < 8); ins = ok & (r < 2)
    if ann.sum() < 200 or ins.sum() < 20: return np.nan, None, {}
    Vb = float(np.mean(X[ann] ** 2)); sky = float(np.median(Sb[ann])); Mm = np.clip(Sb - sky, 0, None) if M is None else M
    f = float(np.sum(Mm[ins] * (X[ins] ** 2 - Vb)) / np.sum(Mm[ins] ** 2))
    return f, Mm, dict(n_in=int(ins.sum()), frac_in=float(ins.sum() / (r < 2).sum()), Vb=Vb, flux_2re=float(np.sum((Sb - sky)[r < 2])), vin=float(np.mean(X[ins] ** 2)))
def smooth_model(n, re_px, ftot, q=1.0, pa=0.0):
    c = np.arange(n) + 0.5 - n / 2; x = c[None, :] * np.cos(pa) + c[:, None] * np.sin(pa); y = -c[None, :] * np.sin(pa) + c[:, None] * np.cos(pa); r = np.hypot(x, y / q)
    return (ftot * B1 ** 2 / (2 * np.pi * q * re_px ** 2) * np.exp(-B1 * r / re_px)).astype("f4")
def star_model(n, re_px, ftot, f0, spsf, rng):
    k = rng.poisson(ftot / f0); r = rng.gamma(2.0, re_px / B1, k); t = rng.uniform(0, 2 * np.pi, k); x = np.rint(n / 2 + r * np.cos(t)).astype(int); y = np.rint(n / 2 + r * np.sin(t)).astype(int)
    g = (x >= 0) & (x < n) & (y >= 0) & (y < n); a = np.zeros((n, n), "f4"); np.add.at(a, (y[g], x[g]), f0); return ndi.gaussian_filter(a, spsf)
if __name__ == "__main__":
    lab, filt, visit, re_as = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); npl = int(sys.argv[5]) if len(sys.argv) > 5 else 32; QAX = float(sys.argv[6]) if len(sys.argv) > 6 else 0.87; O = "work/dwarfgal/sbf/%s_%s_%s" % (lab, filt, visit)
    im = np.load(O + ".npy").astype("f4") * UJY; im[im == 0] = np.nan; J = json.load(open(O + ".json")); x0, y0 = int(round(J["x"])), int(round(J["y"])); re_px = re_as / PIX; h = int(9 * re_px) // BIN * BIN; rng = np.random.default_rng(12345)
    if min(x0, y0) < h or x0 + h > im.shape[1] or y0 + h > im.shape[0]: print("%s: the 9 Re sub-image does not fit in the sky cell (object at pixel %d %d, half size %d): not measured" % (lab, x0, y0, h)); sys.exit(0)
    ac, nac = apcorr(im); spsf = RAP / np.sqrt(-2 * np.log(1 - ac)); cut = lambda x, y: im[y - h:y + h, x - h:x + h]; rows = []
    f, M, d = measure(cut(x0, y0), ac, re_px); ftot = d["flux_2re"] / 0.848; rows.append(dict(kind="object", x=x0, y=y0, f=f, **d))
    print("%s %s %s: ac(0.2\"/1\") %.3f from %d sources, Gaussian FWHM %.3f arcsec; object flux %.2f uJy (2 Re) total %.2f; f_raw %.5f uJy; bins %d" % (lab, filt, visit, ac, nac, 2.355 * spsf * PIX, d["flux_2re"], ftot, f, d["n_in"]), flush=True)
    # comparison placements: grid of 4.5 Re spacing, >= 10 Re from the object, sub-image inside the cell
    g = np.arange(-40, 41) * 4.5 * re_px; P = [(int(x0 + a), int(y0 + b)) for a in g for b in g if np.hypot(a, b) >= 10 * re_px and h <= x0 + a < im.shape[1] - h and h <= y0 + b < im.shape[0] - h]
    P = sorted(P, key=lambda p: np.hypot(p[0] - x0, p[1] - y0)); LEV = (27.0, 28.0, 29.0, 30.0); used = 0
    for (x, y) in P:
        if used >= npl: break
        s = cut(x, y)
        if not np.isfinite(s).mean() > 0.98: continue
        fb, _, db = measure(s, ac, re_px, M)
        if not np.isfinite(fb) or db["frac_in"] < 0.8 * d["frac_in"]: continue
        used += 1; rows.append(dict(kind="blank", x=x, y=y, f=fb, **db))
        fs, _, ds = measure(s + smooth_model(2 * h, re_px, ftot), ac, re_px); rows.append(dict(kind="smooth", x=x, y=y, f=fs, **ds))
        fq, _, dq = measure(s + smooth_model(2 * h, re_px, ftot, QAX, rng.uniform(0, np.pi)), ac, re_px); rows.append(dict(kind="smoothq", x=x, y=y, f=fq, **dq))
        for mb in LEV:
            f0 = 3631e6 * 10 ** (-0.4 * mb); fm, _, dm = measure(s + star_model(2 * h, re_px, ftot, f0, spsf, rng), ac, re_px); rows.append(dict(kind="mock%g" % mb, x=x, y=y, f=fm, f_true=f0, **dm))
    R = pd.DataFrame(rows); R.to_csv(O + "_sbf.csv", index=False); json.dump(dict(label=lab, filt=filt, visit=visit, re_as=re_as, ac=ac, n_ac=nac, fwhm_as=2.355 * spsf * PIX, ftot=ftot, n_place=used, edge=J["edge"], cell=J["row"]["cell"], nmem=J["row"]["nmem"]), open(O + "_sbf.json", "w"))
    b = R[R.kind == "blank"].f; s = R[R.kind == "smooth"].f; sq = R[R.kind == "smoothq"].f; print("   placements %d: blank mean %+.5f rms %.5f; smooth round models mean %+.5f rms %.5f; smooth models with b/a %.2f mean %+.5f rms %.5f; object %.5f -> %.1f sigma of the smooth-model scatter" % (used, b.mean(), b.std(), s.mean(), s.std(), QAX, sq.mean(), sq.std(), f, (f - sq.mean()) / sq.std()), flush=True)
    for mb in LEV:
        k = R[R.kind == "mock%g" % mb]; print("   point-source models mbar %.0f (f %.5f uJy): recovered median %.5f, 16-84%% %.5f to %.5f, response %.2f" % (mb, k.f_true.iloc[0], k.f.median(), *np.percentile(k.f, [16, 84]), k.f.median() / k.f_true.iloc[0]), flush=True)
