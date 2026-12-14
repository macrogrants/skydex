"""muse_bulgecrosstalk 04_planted: planted recovery (RULES.md as amended by P1).
In-memory plant into a copy of the first OK sample frame: for every selected
aggressor peak, its 11x11 stamp pixels get c_true * pixel value added at the
simultaneously read victim pixel in channel ca+1 (kind same; channel-31
aggressors not planted). Cases +2e-4, -1e-4, and the 0 null (original frame).
Identical victim measurement (forced same aggressor selection) rerun; recovery
fitted on the pooled adjacent-pair group (cv-ca=1, kind same) with the identical
clipped-origin estimator, differential against the null frame.
PASS (frozen): +2e-4 differential recovered with correct sign, ratio in [0.5, 2]."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_bulgecrosstalk")
import numpy as np, pandas as pd
import calio
import importlib.util
spec = importlib.util.spec_from_file_location("m02", "code/muse_bulgecrosstalk/02_measure.py")
m02 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m02)
from xtalk_lib import catalogue_arrays, measure_frame, channel_of, clipped_origin, select_aggressors

W = "work/muse_bulgecrosstalk"


def plant(img, peaks, c_true):
    out = img.copy()
    nplant = 0
    for (xp, yp) in peaks:
        ca, _ = channel_of(xp)
        if ca >= 31:
            continue
        cv = ca + 1
        nplant += 1
        for dy in range(-5, 6):
            sy = yp + dy
            if not (0 <= sy < img.shape[0]):
                continue
            for dx in range(-5, 6):
                sx = xp + dx
                if not (0 <= sx < img.shape[1]):
                    continue
                _, o = channel_of(sx)
                xv = 128 * cv + o - 4
                if 0 <= xv < img.shape[1] and xv != sx:
                    out[sy, xv] += c_true * img[sy, sx]
    return out, nplant


def main():
    frames = pd.read_csv(f"{W}/frames_log.csv", dtype={"exp": str})
    ok_frames = frames[frames.status == "OK"]
    r = ok_frames.iloc[0]
    exp, det, filt, date = str(r.exp), str(r.det), str(r.filt), str(r.date)
    key = f"roman/public/1054/L2/{exp}_{det}_{filt.lower()}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64) * float(meta["njy_per_pix"])
    dq = arr["dq"]
    cat = m02.load_cat(exp, det, filt)
    x, y, pf, tree, ok = catalogue_arrays(cat)
    sel = select_aggressors(x, y, pf, tree, ok)
    peaks = []
    for idx in sel:
        xc, yc = int(round(x[idx])), int(round(y[idx]))
        x0, x1 = max(xc - 2, 0), min(xc + 3, img.shape[1])
        y0, y1 = max(yc - 2, 0), min(yc + 3, img.shape[0])
        box = img[y0:y1, x0:x1].astype(float)
        if not np.isfinite(box).any():
            continue
        j = int(np.nanargmax(box)); dy, dx = np.unravel_index(j, box.shape)
        peaks.append((x0 + int(dx), y0 + int(dy)))
    meta2 = dict(exp=exp, det=det, filt=filt, date=date)
    coefs = {}
    rows_out = []
    for label, c_true in (("null", 0.0), ("plus2e-4", 2e-4), ("minus1e-4", -1e-4)):
        pimg, nplant = (img, 0) if label == "null" else plant(img, peaks, c_true)
        rows, diag = measure_frame(pimg, dq, x, y, pf, tree, ok, meta2, forced_sel=sel)
        g = pd.DataFrame(rows)
        g = g[(g.cv - g.ca == 1) & (g.kind == "same")]
        c, se, nk, nt = clipped_origin(g.x_agg.to_numpy(float), g.d.to_numpy(float))
        coefs[label] = (c, se, nk, nt)
        rows_out.append(dict(exp=exp, det=det, filt=filt, group="cv-ca=1,same", case=label,
                             c_true=c_true, c_fit=c, se_fit=se, n_kept=nk, n_total=nt, n_agg_planted=nplant))
    c_null = coefs["null"][0]
    for label, c_true in (("plus2e-4", 2e-4), ("minus1e-4", -1e-4)):
        dcoef = coefs[label][0] - c_null
        ratio = dcoef / c_true
        if label == "plus2e-4":
            status = "PASS" if (np.isfinite(ratio) and np.sign(dcoef) == np.sign(c_true) and 0.5 <= ratio <= 2.0) else "FAIL"
        else:
            status = "reported"
        rows_out.append(dict(exp=exp, det=det, filt=filt, group="cv-ca=1,same", case=label + "_diff_vs_null",
                             c_true=c_true, c_fit=dcoef,
                             se_fit=float(np.hypot(coefs[label][1], coefs["null"][1])),
                             n_kept=coefs[label][2], n_total=coefs[label][3], ratio=ratio, status=status))
    P = pd.DataFrame(rows_out)
    P.to_csv(f"{W}/planted.csv", index=False)
    print(P.to_string(index=False))


if __name__ == "__main__":
    main()
