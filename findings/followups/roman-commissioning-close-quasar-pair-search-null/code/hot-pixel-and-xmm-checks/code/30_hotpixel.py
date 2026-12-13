"""Rule FA4 part 3: is the companion's detector pixel a hot pixel? (see RULES_followup 2026-12-12T15:30Z)
usage: 30_hotpixel.py -> work/qsopair/sel/open_cases/hotpixel.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, warnings
import numpy as np, pandas as pd, asdf
warnings.simplefilter("ignore")
ROOT = "the project root"; os.chdir(ROOT); sys.path.insert(0, ROOT + "/code"); import s3util
W = ROOT + "/work/qsopair"; T = W + "/hotpix_tmp"; os.makedirs(T, exist_ok=True); PRE = ""
TARGETS = [("var_F24_00425", "positive control"), ("var_F24_00339", ""), ("var_F25_00364", ""), ("var_F25_00204", ""), ("g1_F02_00308", ""), ("g1_F02_00308_b", "")]
keys = pd.read_csv(ROOT + "/data/index/keys.tsv", sep="\t", header=None, usecols=[0], names=["key"]).key
cal = keys[keys.str.endswith("_cal.asdf") & keys.str.contains("_f158_")]
def prog(k): return k.split("/")[2]  # key = roman/public/<prog>/L2/...
def fetch(k):
    fn = T + "/" + os.path.basename(k); s3util.get(PRE + k, fn); return fn
def stats(data, dq, x, y):
    xi, yi = int(round(x)), int(round(y)); box = data[yi - 7:yi + 8, xi - 7:xi + 8]
    med = np.nanmedian(box); sig = 1.4826 * np.nanmedian(np.abs(box - med))
    nb = data[yi - 1:yi + 2, xi - 1:xi + 2]
    return dict(x=xi, y=yi, pix_sigma=float((data[yi, xi] - med) / sig), max3x3_sigma=float((np.nanmax(nb) - med) / sig), dq=int(dq[yi, xi]), dq3x3_or=int(np.bitwise_or.reduce(dq[yi - 1:yi + 2, xi - 1:xi + 2].ravel())))
rows = []
for tag, note in TARGETS:
    P = pd.read_csv(W + "/cand/%s/phot.csv" % tag); p = json.load(open(W + "/cand/%s/pos.json" % tag))
    r0 = P[P.filt == "F158"].iloc[0]; exp, det = r0.exp, r0.det
    k = [k for k in keys[keys.str.contains(exp + "_" + det + "_")] if k.endswith("_cal.asdf")][0]
    fn = fetch(k)
    with asdf.open(fn, lazy_load=False, memmap=False) as af:
        m = af["roman"]; w = m["meta"]["wcs"]; data = np.asarray(m["data"], float); dq = np.asarray(m["dq"])
        x2, y2 = w.invert(p["ra2"], p["dec2"]); x1, y1 = w.invert(p["ra1"], p["dec1"])
        s = stats(data, dq, x2, y2)
    rows.append(dict(tag=tag, note=note, image=os.path.basename(k), kind="detection exposure", det=det, primary_xy="%.1f,%.1f" % (x1, y1), **s))
    os.remove(fn)
    # three unrelated pointings, same detector, F158, three different programs other than the object's own
    own = prog(k); cands = cal[cal.str.contains("_%s_" % det) & (cal.map(prog) != own)]
    chosen = []; seen = set()
    for kk in cands:
        if prog(kk) in seen: continue
        seen.add(prog(kk)); chosen.append(kk)
        if len(chosen) == 3: break
    for kk in chosen:
        fn = fetch(kk)
        with asdf.open(fn, lazy_load=False, memmap=False) as af:
            m = af["roman"]; data = np.asarray(m["data"], float); dq = np.asarray(m["dq"]); s = stats(data, dq, x2, y2)
        rows.append(dict(tag=tag, note=note, image=os.path.basename(kk), kind="unrelated pointing", det=det, primary_xy="", **s)); os.remove(fn)
    R = pd.DataFrame(rows); print(R[R.tag == tag].round(2).to_string(index=False), flush=True)
R = pd.DataFrame(rows); out = []
for tag, g in R[R.kind == "unrelated pointing"].groupby("tag", sort=False):
    n10 = int((g.max3x3_sigma > 10).sum()); n5 = int((g.max3x3_sigma > 5).sum())
    out.append(dict(tag=tag, n_unrelated=len(g), n_above10=n10, n_above5=n5, verdict="HOT PIXEL" if n10 >= 2 else ("clean" if n5 == 0 else "undecided")))
V = pd.DataFrame(out); R.round(3).to_csv(W + "/sel/open_cases/hotpixel.csv", index=False); V.to_csv(W + "/sel/open_cases/hotpixel_verdicts.csv", index=False); print(V.to_string(index=False))
