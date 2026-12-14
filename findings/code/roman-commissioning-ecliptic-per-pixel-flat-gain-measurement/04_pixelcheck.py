"""muse_eclipticflatpix 04_pixelcheck: frozen median-stack verification.

For each pre-pixel REPRODUCIBLE-PIXEL-GAIN group (cap 20 sorted by
(prog,texp_class,filt,det); excess reported unverified), fresh range
reads of its frames; per-pixel MEDIAN of primary f over usable frames
(valid iff count >= ceil(2*n/3)) and the frozen full-primary MEAN map
recomputed from the same stack (valid iff usable in all frames),
both H8-transformed. PASS iff corr(median_h, mean_h) >= 0.5 over
common-valid stride-2 pixels (frozen in RULES before results)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, math
sys.path.insert(0, "code/muse_eclipticflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_eclipticflatpix"
H = Wd = 4088


def H8(Mmap, V):
    Hh, Ww = Mmap.shape
    X = np.where(V, Mmap, 0.0).astype(np.float32)
    Xr = X.reshape(Hh // 8, 8, Ww // 8, 8); Vr = V.reshape(Hh // 8, 8, Ww // 8, 8)
    cnt = Vr.sum(axis=(1, 3)); s = Xr.sum(axis=(1, 3))
    bm = np.where(cnt >= 32, s / np.maximum(cnt, 1), np.nan).astype(np.float32)
    bmp = np.repeat(np.repeat(bm, 8, axis=0), 8, axis=1)
    hp = (Mmap - bmp).astype(np.float32)
    vcnt = np.repeat(np.repeat(cnt, 8, axis=0), 8, axis=1)
    return hp, (V & (vcnt >= 32) & np.isfinite(bmp))


def main():
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str, "texp_class": str})
    sample = pd.read_csv("work/muse_eclipticskyflat/sample.csv", dtype={"exp": str})
    pas = V[V.verdict == "REPRODUCIBLE-PIXEL-GAIN"].sort_values(["prog", "texp_class", "filt", "det"]).reset_index(drop=True)
    rows = []
    lines = [f"muse_eclipticflatpix 04_pixelcheck {pd.Timestamp.utcnow().isoformat()}",
             f"pre-pixel passers={len(pas)} cap=20"]
    todo = pas.iloc[:20]
    for r in todo.itertuples():
        prog, texp, filt, det = int(r.prog), str(r.texp_class), str(r.filt), str(r.det)
        sub = sample[(sample.prog == prog) & (sample.texp_class == texp) & (sample.filt == filt)].sort_values("start")
        exps = list(sub["exp"].astype(str))
        n = len(exps)
        stack = np.full((n, H, Wd), np.nan, np.float32)
        for ei, exp in enumerate(exps):
            fP, fB, uP, uB, info = L.frame_f(exp, det, filt, prog)
            stack[ei][uP] = fP[uP]
            del fP, fB, uP, uB
        cnt = np.sum(np.isfinite(stack), axis=0)
        with np.errstate(invalid="ignore"):
            med = np.nanmedian(stack, axis=0)
        ssum = np.nansum(stack, axis=0)
        del stack
        meanfull = np.full((H, Wd), np.nan, np.float32)
        mfull = cnt == n
        meanfull[mfull] = ssum[mfull] / float(n)
        thresh = int(math.ceil(2.0 * n / 3.0))
        medh, vmed = H8(med, cnt >= thresh)
        meanh, vmean = H8(meanfull, mfull)
        del med, meanfull, ssum, cnt
        both = vmed & vmean
        xs = medh[::2, ::2].ravel(); ys = meanh[::2, ::2].ravel(); ms = both[::2, ::2].ravel()
        xs, ys = xs[ms], ys[ms]
        mie = np.isfinite(xs) & np.isfinite(ys)
        corr = float(np.corrcoef(xs[mie].astype(np.float64), ys[mie].astype(np.float64))[0, 1]) if int(mie.sum()) > 1000 else np.nan
        status = "PASS" if np.isfinite(corr) and corr >= 0.5 else "FAIL"
        rows.append(dict(prog=prog, texp_class=texp, filt=filt, det=det, corr_pixel=corr,
                         npix_stride2=int(mie.sum()), status=status))
        lines.append(f"{prog} {texp} {filt} {det} corr={corr:.4f} npix={int(mie.sum())} {status}")
        del medh, meanh, both, xs, ys
    for r in pas.iloc[20:].itertuples():
        rows.append(dict(prog=int(r.prog), texp_class=str(r.texp_class), filt=str(r.filt), det=str(r.det),
                         corr_pixel=np.nan, npix_stride2=0, status="UNVERIFIED-CAP"))
        lines.append(f"{int(r.prog)} {r.texp_class} {r.filt} {r.det} UNVERIFIED-CAP (excess over frozen cap 20)")
    out = pd.DataFrame(rows, columns=["prog", "texp_class", "filt", "det", "corr_pixel", "npix_stride2", "status"])
    out.to_csv(f"{W}/pixelcheck.csv", index=False)
    npx = int((out.status == "PASS").sum()) if len(out) else 0
    lines.append(f"verified {npx} of {len(todo)} checked")
    txt = "\n".join(lines) + "\n"
    open(f"{W}/pixelcheck_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
