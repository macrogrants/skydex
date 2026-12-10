"""Step 2: find the times at which many unrelated stars dip (or brighten) together, per camera, so that the
search can leave those cadences out. Uses a pilot set of sample stars; no star's own signal can make a window,
because a window needs an excess over many stars. Usage: SECTOR=97 02_sysmask.py [n_pilot] -> sysmask.json"""
import os, sys, csv, json, io, random, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
import lcm
lcm.MASK = None                                         # the pilot always works on unmasked data
SECTOR = int(os.environ.get("SECTOR", "97")); N = int(sys.argv[1]) if len(sys.argv) > 1 else 450
rows = [r for r in csv.DictReader(open("sample.csv")) if r["Tmag"] not in ("", "None") and 9.0 < float(r["Tmag"]) < 12.5]
random.Random(SECTOR).shuffle(rows); rows = rows[:N]
s = requests.Session(); BW = 0.05
def one(r):
    raw = lcm.fetch(s, lcm.url(r["ID"], SECTOR))
    if raw is None: return None
    with fits.open(io.BytesIO(raw)) as h: cam = int(h[0].header.get("CAMERA", 0))
    x = lcm.read_lc(raw)
    if x is None: return None
    t, y = lcm.detrend(*x)
    if len(t) < 500: return None
    return cam, t, y / lcm.rsig(y)
with ThreadPoolExecutor(3) as ex: got = [g for g in ex.map(one, rows) if g]
out = {}; t0 = min(g[1][0] for g in got); nb = int((max(g[1][-1] for g in got) - t0) / BW) + 1
for cam in sorted({g[0] for g in got}):
    lo = np.zeros(nb); hi = np.zeros(nb); n = np.zeros(nb)
    for c, t, z in got:
        if c != cam: continue
        b = ((t - t0) / BW).astype(int)
        # one vote per star per bin: is the star's median residual in this bin beyond 1.5 sigma?
        for k in np.unique(b):
            m = np.median(z[b == k]); n[k] += 1; lo[k] += m < -1.5; hi[k] += m > 1.5
    ok = n >= 15; f_lo = np.where(ok, lo / np.maximum(n, 1), 0); f_hi = np.where(ok, hi / np.maximum(n, 1), 0)
    base = max(np.median(f_lo[ok]), np.median(f_hi[ok]), 0.01)
    bad = ok & ((f_lo > 0.15) | (f_hi > 0.15) | (f_lo > 5 * base) | (f_hi > 5 * base))
    bad = bad | np.roll(bad, 1) | np.roll(bad, -1)          # pad by one bin each side
    win = []; k = 0
    while k < nb:
        if bad[k]:
            j = k
            while j + 1 < nb and bad[j + 1]: j += 1
            win.append([round(float(t0 + k * BW), 3), round(float(t0 + (j + 1) * BW), 3)]); k = j + 1
        else: k += 1
    out[str(cam)] = win
    print("camera", cam, "stars", sum(1 for g in got if g[0] == cam), "base fraction %.3f" % base, "windows", len(win), "masked days %.2f" % sum(b - a for a, b in win), win[:12], flush=True)
json.dump(dict(sector=SECTOR, n_pilot=len(got), bin_days=BW, windows=out), open("sysmask.json", "w"))
