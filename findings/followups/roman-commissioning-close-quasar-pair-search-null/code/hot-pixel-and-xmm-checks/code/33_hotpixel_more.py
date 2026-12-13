"""Rule FA5 (b), RULES_followup 2026-12-12T21:15Z: F02_00308 hot-pixel test extended to six more unrelated images.
Same pixel (from hotpixel.csv, detection-exposure row), same statistic as 30_hotpixel.py. Positive control F24_00425.
usage: 33_hotpixel_more.py -> work/qsopair/sel/open_cases/hotpixel_more.csv, hotpixel_more_verdicts.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
import numpy as np, pandas as pd, asdf
warnings.simplefilter("ignore")
ROOT = "the project root"; os.chdir(ROOT); sys.path.insert(0, ROOT + "/code"); import s3util
W = ROOT + "/work/qsopair"; T = W + "/hotpix_tmp"; os.makedirs(T, exist_ok=True)
OC = W + "/sel/open_cases"
TARGETS = [("var_F24_00425", "positive control"), ("g1_F02_00308", "")]
USED = {"1006", "1007", "1008"}
H = pd.read_csv(OC + "/hotpixel.csv")
keys = pd.read_csv(ROOT + "/data/index/keys.tsv", sep="\t", header=None, usecols=[0], names=["key"]).key
cal = keys[keys.str.endswith("_cal.asdf") & keys.str.contains("_f158_")]


def prog(k): return k.split("/")[2]


def stats(data, dq, xi, yi):
    box = data[yi - 7:yi + 8, xi - 7:xi + 8]
    med = np.nanmedian(box); sig = 1.4826 * np.nanmedian(np.abs(box - med))
    nb = data[yi - 1:yi + 2, xi - 1:xi + 2]
    return dict(x=xi, y=yi, pix_sigma=float((data[yi, xi] - med) / sig), max3x3_sigma=float((np.nanmax(nb) - med) / sig),
                dq=int(dq[yi, xi]), dq3x3_or=int(np.bitwise_or.reduce(dq[yi - 1:yi + 2, xi - 1:xi + 2].ravel())))


rows = []
for tag, note in TARGETS:
    d0 = H[(H.tag == tag) & (H.kind == "detection exposure")].iloc[0]
    det, xi, yi = d0.det, int(d0.x), int(d0.y)
    own = prog([k for k in keys[keys.str.contains(d0.image.replace("_cal.asdf", ""))]][0])
    cands = cal[cal.str.contains("_%s_" % det) & ~cal.map(prog).isin(USED | {own})]
    chosen = []; seen = set()
    for kk in cands:
        if prog(kk) in seen: continue
        seen.add(prog(kk)); chosen.append(kk)
        if len(chosen) == 6: break
    print(tag, det, xi, yi, "own", own, "chosen programs", [prog(k) for k in chosen], flush=True)
    for kk in chosen:
        fn = T + "/" + os.path.basename(kk); s3util.get(kk, fn)
        try:
            with asdf.open(fn, lazy_load=False, memmap=False) as af:
                m = af["roman"]; data = np.asarray(m["data"], float); dq = np.asarray(m["dq"]); s = stats(data, dq, xi, yi)
            rows.append(dict(tag=tag, note=note, image=os.path.basename(kk), program=prog(kk), kind="unrelated pointing (FA5)", det=det, **s))
        except Exception as e:  # noqa
            rows.append(dict(tag=tag, note=note, image=os.path.basename(kk), program=prog(kk), kind="FAILED: %s" % str(e)[:100], det=det))
        os.remove(fn)
        print(pd.DataFrame(rows[-1:]).round(2).to_string(index=False, header=False), flush=True)
R = pd.DataFrame(rows); R.round(3).to_csv(OC + "/hotpixel_more.csv", index=False)
out = []
for tag, g in R[R.kind == "unrelated pointing (FA5)"].groupby("tag", sort=False):
    old = H[(H.tag == tag) & (H.kind == "unrelated pointing")]
    n10_all = int((g.max3x3_sigma > 10).sum() + (old.max3x3_sigma > 10).sum()); n_all = len(g) + len(old)
    n5_new = int((g.max3x3_sigma > 5).sum())
    v = "HOT PIXEL" if n10_all >= 3 else ("clean, single event" if n5_new == 0 else "undecided")
    out.append(dict(tag=tag, n_unrelated_all=n_all, n_new=len(g), n_above10_all=n10_all, n_above5_new=n5_new, verdict=v))
V = pd.DataFrame(out); V.to_csv(OC + "/hotpixel_more_verdicts.csv", index=False); print(V.to_string(index=False))
