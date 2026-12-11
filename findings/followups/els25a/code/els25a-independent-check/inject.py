"""Injection-recovery calibration for the old-frame stack: put a synthetic PSF of the finder's magnitude (by band and
year) into each frame at the same random offset from the predicted position (a 'shifted orbit'), mask catalogue
sources and clip exactly as in stack_search.py, and measure the stacked S there. Usage: inject.py RESULTS FRAMES CATDIR"""
import sys, json
from pathlib import Path
import numpy as np
import pixmeasure as measure
res, fdir, cdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
plan = json.load(open(res / "old_plan.json"))
st = json.load(open(res / "stack_search.json"))
THEIRS = ("c4d_141217_044100", "c4d_150112_024433", "c4d_150114_023717", "c4d_151205_031226", "c4d_160205_005916", "c4d_170831_082452", "c4d_181126_023922")
col = dict(g=0.59, r=0.0, i=-0.27, z=-0.67)
use = {f["image"] for f in st["frames"]}
PIX, H = measure.PIX, measure.HALF
FR = []
for fr in plan["frames"]:
    if fr["image"] not in use:
        continue
    F = measure.load_frame(fr, fdir)
    g = dict(night=int(fr["mjd"] - 0.5), filt=fr["filt"] + "_" + fr["image"][4:17], frames=[fr])
    M = measure.mask_for(measure.catalogue(g, cdir), fr)
    m = (24.28 if fr["mjd"] < 57750 else 24.16) + col[fr["filt"]]
    FR.append((fr, F, M, m))
rng = np.random.default_rng(7)
out = {"all": [], "unused": [], "theirs": []}
k = 0
while k < 40:
    dE, dN = rng.uniform(-110, 110, 2)
    r0, c0 = int(round(H + dN / PIX)), int(round(H - dE / PIX))
    acc = {"all": [0.0, 0.0], "unused": [0.0, 0.0], "theirs": [0.0, 0.0]}
    ok_any = False
    for fr, F, M, m in FR:
        if M[r0, c0] or not F["ok"][r0, c0]:
            continue
        s = F["fw"] / 2.3548
        add = np.zeros_like(F["img"])
        yy, xx = np.mgrid[r0 - 12:r0 + 13, c0 - 12:c0 + 13]
        fl = 10 ** (-0.4 * (m - F["zp"]))
        add[r0 - 12:r0 + 13, c0 - 12:c0 + 13] = fl * np.exp(-((yy - r0) ** 2 + (xx - c0) ** 2) / (2 * s * s)) / (2 * np.pi * s * s)
        a, b = measure.maps([F], [add])
        Sf = a[r0, c0] / np.sqrt(b[r0, c0])
        n_ = np.clip(Sf, -6, 6) * np.sqrt(b[r0, c0]); d_ = b[r0, c0]
        keys = ["all", "theirs" if fr["image"].startswith(THEIRS) else "unused"]
        for kk in keys:
            acc[kk][0] += n_; acc[kk][1] += d_
        ok_any = True
    if not ok_any:
        continue
    for kk, (n_, d_) in acc.items():
        if d_ > 0:
            out[kk].append(float(n_ / np.sqrt(d_)))
    k += 1
summ = {kk: dict(n=len(v), median=float(np.median(v)), p16=float(np.percentile(v, 16)), p84=float(np.percentile(v, 84))) for kk, v in out.items()}
print(json.dumps(summ, indent=1))
json.dump(dict(summary=summ, samples=out), open(res / "stack_injection.json", "w"), indent=1)
