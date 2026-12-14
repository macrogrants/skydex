"""muse_1043flatpix 04_pixelcheck: independent median-stack verification.
Frozen RULES: for each REPRODUCIBLE group, fresh re-read pass with an
independent estimator (per-pixel MEDIAN over 12 exposures, three-pass
4-sigma clip, own plane from 256-px block medians, high-pass 64 px).
PASS iff corr(verification map [stride-4], frozen H_all [stride-4,
winsorised at its own robust 5-sigma bounds]) >= 0.5."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, traceback
sys.path.insert(0, "code/muse_1043flatpix")
import numpy as np, pandas as pd
import pixlib as L

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1043flatpix"
H = Wd = 4088


def plane_256(data, usable):
    edges = list(range(0, 4088, 256)) + [4088]
    nb = len(edges) - 1
    G = np.full((nb, nb), np.nan)
    for iy in range(nb):
        for ix in range(nb):
            ys, ye, xs, xe = edges[iy], edges[iy + 1], edges[ix], edges[ix + 1]
            u = usable[ys:ye, xs:xe]
            cnt = int(u.sum())
            if cnt >= 10000 and cnt >= 0.20 * u.size:
                G[iy, ix] = float(np.median(data[ys:ye, xs:xe][u].astype(np.float64))) * L.SB
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return (np.nan, np.nan, np.nan)
    cx = 0.5 * (np.array(edges[:-1]) + np.array(edges[1:]) - 1)
    cy = cx.copy()
    u = (cx[xs] - 2043.5) / 2043.5
    v = (cy[ys] - 2043.5) / 2043.5
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, G[ys, xs], rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2])


def verify_group(filt, det, exps):
    stack = []
    for exp in exps:
        data, dq, dq2, cat = L.fetch_frame(exp, det, filt)
        cmask = L.bbox_mask_diff(data.shape, cat)
        del cat
        base = np.isfinite(data) & (dq == 0) & (dq2 == 0) & (~cmask)
        usable0 = L.f_clip(data.astype(np.float32), base, passes=2, sigma=5.0)
        a, bx, by = plane_256(data, usable0)
        if not (np.isfinite(a) and a > 0):
            raise ValueError("bad verify plane")
        f = L._frac_map(data, a, bx, by)
        del data, dq, dq2
        u = L.f_clip(f, base, passes=3, sigma=4.0)
        f[~u] = np.nan
        stack.append(f)
    arr = np.stack(stack)
    cnt = np.sum(np.isfinite(arr), axis=0)
    with np.errstate(invalid="ignore"):
        med = np.nanmedian(arr, axis=0).astype(np.float32)
    del arr, stack
    valid = cnt >= 3
    Hv, hv = L.highpass(med, valid, block=64, min_valid=2000)
    return Hv, hv


def main():
    sample = pd.read_csv("work/muse_1043skyflat/sample.csv", dtype={"exp": str})
    V = pd.read_csv(f"{W}/verdicts_prepixel.csv", dtype={"filt": str, "det": str})
    pas = V[V.verdict == "REPRODUCIBLE-PER-PIXEL-FLAT"]
    rows = []
    lines = [f"pixelcheck finalists: {len(pas)}"]
    for r in pas.itertuples():
        filt, det = str(r.filt), str(r.det)
        exps = list(sample[sample.filt == filt].sort_values("start")["exp"].astype(str))
        try:
            Hv, hv = verify_group(filt, det, exps)
            z = np.load(f"{W}/maps_stride4/{filt}_{det}.npz")
            Hall4, valid4 = z["Hall4"], z["valid4"]
            vals = Hall4[valid4 & np.isfinite(Hall4)].astype(np.float64)
            med = float(np.median(vals)); s = 1.4826 * float(np.median(np.abs(vals - med)))
            clipped4 = np.clip(Hall4, med - 5 * s, med + 5 * s)
            vs = Hv[::4, ::4]; vv = hv[::4, ::4]
            m = vv & valid4 & np.isfinite(vs) & np.isfinite(clipped4)
            corr = float(np.corrcoef(vs[m].astype(np.float64), clipped4[m].astype(np.float64))[0, 1]) if int(m.sum()) > 1000 else np.nan
            status = "PASS" if np.isfinite(corr) and corr >= 0.5 else "FAIL"
            rows.append(dict(filt=filt, det=det, corr_pixel=corr, n=int(m.sum()), status=status))
            lines.append(f"{filt} {det} corr {corr:.4f} n {int(m.sum())} [{status}]")
        except Exception as e:
            traceback.print_exc()
            rows.append(dict(filt=filt, det=det, corr_pixel=np.nan, n=0, status=f"ERROR {type(e).__name__}"))
            lines.append(f"{filt} {det} ERROR {type(e).__name__}: {str(e)[:120]}")
    pd.DataFrame(rows, columns=["filt", "det", "corr_pixel", "n", "status"]).to_csv(f"{W}/pixelcheck.csv", index=False)
    txt = "\n".join(lines) + "\n"
    open(f"{W}/pixelcheck_report.txt", "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
