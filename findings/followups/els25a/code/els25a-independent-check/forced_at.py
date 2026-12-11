"""Matched-filter S (per-frame) at given RA/Dec and at 2000 random positions on the same frame (null spread).
Usage: forced_at.py FRAMES_DIR IMAGE RA DEC"""
import sys, numpy as np
from pathlib import Path
import pixmeasure as measure
fdir, img, ra, dec = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
fr = dict(image=img, ra=ra, dec=dec, exptime=1.0)
F = measure.load_frame(fr, fdir)
a, b = measure.maps([F])
S = np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-30)), np.nan)
H = measure.HALF
rng = np.random.default_rng(1)
ys, xs = rng.integers(60, 2 * H - 60, 2000), rng.integers(60, 2 * H - 60, 2000)
nul = S[ys, xs]; nul = nul[np.isfinite(nul)]
loc = S[H - 3:H + 4, H - 3:H + 4]
print(img, "S at position %.2f, max within 0.8\" %.2f, null sd %.2f, null 99%% %.2f" % (S[H, H], np.nanmax(loc), np.std(nul), np.percentile(nul, 99)))
