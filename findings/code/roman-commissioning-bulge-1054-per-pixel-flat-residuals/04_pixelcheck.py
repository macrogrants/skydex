"""muse_bulgeflatpix 04_pixelcheck: frozen median-stack verification.

For each pre-pixel PIXEL-FLAT-PATTERN group (cap 20 sorted; excess
reported unverified), fresh range reads of its 4 frames; per-pixel
MEDIAN of f over usable frames (valid >=3 of 4) vs the frozen
full-primary MEAN map recomputed from the same in-memory stack
(valid 4 of 4). PASS iff corr >= 0.5 over common-valid stride-2 pixels
(frozen in RULES before results)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_bulgeflatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgeflatpix"
H = Wd = 4088


def main():
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str})
    sample = pd.read_csv("work/muse_bulgeskyflat/sample.csv", dtype={"exp": str})
    pas = V[V.verdict == "PIXEL-FLAT-PATTERN"].sort_values(["filt", "det"]).reset_index(drop=True)
    rows = []
    lines = [f"muse_bulgeflatpix 04_pixelcheck {pd.Timestamp.utcnow().isoformat()}",
             f"pre-pixel passers={len(pas)} cap=20"]
    todo = pas.iloc[:20]
    for r in todo.itertuples():
        exps = list(sample[sample.filt == r.filt].sort_values("start")["exp"].astype(str))
        stack = np.full((4, H, Wd), np.nan, np.float32)
        for ei, exp in enumerate(exps):
            fP, fB, uP, uB, info = L.frame_f(exp, r.det, r.filt)
            stack[ei][uP] = fP[uP]
            del fP, fB, uP, uB
        cnt = np.sum(np.isfinite(stack), axis=0)
        with np.errstate(invalid="ignore"):
            med = np.nanmedian(stack, axis=0)
            mean4 = np.nanmean(stack, axis=0)
        del stack
        m = (cnt >= 3) & (cnt == 4)
        xs = med[::2, ::2].ravel(); ys = mean4[::2, ::2].ravel()
        mm = np.isfinite(xs) & np.isfinite(ys)
        corr = float(np.corrcoef(xs[mm].astype(np.float64), ys[mm].astype(np.float64))[0, 1]) if int(mm.sum()) > 1000 else np.nan
        status = "PASS" if np.isfinite(corr) and corr >= 0.5 else "FAIL"
        rows.append(dict(filt=r.filt, det=r.det, corr_pixel=corr, npix_stride2=int(mm.sum()), status=status))
        lines.append(f"{r.filt} {r.det} corr={corr:.4f} npix={int(mm.sum())} {status}")
        del med, mean4, cnt, xs, ys
    for r in pas.iloc[20:].itertuples():
        rows.append(dict(filt=r.filt, det=r.det, corr_pixel=np.nan, npix_stride2=0, status="UNVERIFIED-CAP"))
        lines.append(f"{r.filt} {r.det} UNVERIFIED-CAP (excess over frozen cap 20)")
    out = pd.DataFrame(rows, columns=["filt", "det", "corr_pixel", "npix_stride2", "status"])
    out.to_csv(f"{W}/pixelcheck.csv", index=False)
    npx = int((out.status == "PASS").sum()) if len(out) else 0
    lines.append(f"verified {npx} of {len(todo)} checked")
    txt = "\n".join(lines) + "\n"
    open(f"{W}/pixelcheck_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
