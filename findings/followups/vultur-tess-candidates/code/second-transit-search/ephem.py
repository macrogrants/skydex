#!/usr/bin/env python
"""ephem.py datadir tic t0 dur_h dref_ppm P1[,P2..] [--alias base_dt kmax] [--plot out.png]
For each trial period: at every predicted epoch t0+nP covered by valid data, measure box depth/SNR in each product.
Reports hits (depth>=0.5*dref and snr>=3.5 in >=1 product, with no sensitive product contradicting) and misses,
and fits a linear ephemeris to the per-epoch best times.  --alias tests P = base_dt/k for k=1..kmax."""
import sys, glob, os, json, numpy as np
from stslib import *
datadir, tic, t0, dur_h, dref = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]) * 1e-6
dur = dur_h / 24
files = [f for f in sorted(glob.glob(os.path.join(datadir, tic, "**", "*.fits"), recursive=True)) if "fast-lc" not in f and "astrocut" not in f and not f.endswith("_tp.fits")]
lcs = [load_lc(f) for f in files] + [load_lc(f, "DET") for f in files if "hlsp_qlp" in f]
scans = []
for lc in [l for l in lcs if l is not None]:
    y = detrend(lc["time"], lc["flux"], max(1.0, 4 * dur), lc["cad"]); b = box_scan(lc["time"], y, dur, lc["cad"])
    if b is None or b["valid"].sum() < 20: continue
    sig = robust_sigma(b["depth"][b["valid"]]); med = np.nanmedian(b["depth"][b["valid"]])
    scans.append((lc, y, b, sig, med))
tmin = min(s[0]["time"][0] for s in scans); tmax = max(s[0]["time"][-1] for s in scans)

def probe(P, t0=t0, verbose=False):
    ns = np.arange(int(np.floor((tmin - t0) / P)), int(np.ceil((tmax - t0) / P)) + 1)
    hits, misses, rows = [], [], []
    for n in ns:
        te = t0 + n * P; meas = []
        for lc, y, b, sig, med in scans:
            if not (lc["time"][0] < te < lc["time"][-1]): continue
            m = np.abs(b["tc"] - te) <= 0.75 * dur
            if not m.any() or not b["valid"][m].all(): continue      # whole window must be valid (fully covered)
            i = np.where(m)[0][np.argmax(b["depth"][m])]
            meas.append((lc["author"], lc["sector"], float(b["tc"][i]), float(b["depth"][i] - med), float((b["depth"][i] - med) / sig), dref / sig >= 7))
        if not meas: continue
        det = [x for x in meas if x[3] >= 0.5 * dref and x[4] >= 3.5]
        sens_non = [x for x in meas if x[5] and not (x[3] >= 0.5 * dref and x[4] >= 3.5)]
        sens = [x for x in meas if x[5]]
        if det and not sens_non: hits.append((n, np.median([x[2] for x in det]), np.median([x[3] for x in det]), len(det)))
        elif sens and not det: misses.append((n, te, max(x[3] for x in sens)))
        elif det and sens_non: rows.append((n, te, "MIXED", [(x[0], x[1], round(x[3] * 1e6)) for x in meas]))
    return hits, misses, rows

Ps = [float(x) for x in sys.argv[6].split(",")]
for P in Ps:
    # refine P by iterating linear fit on hits
    for it in range(4):
        hits, misses, mixed = probe(P)
        if len(hits) >= 2:
            n = np.array([h[0] for h in hits]); tt = np.array([h[1] for h in hits])
            A = np.vstack([n, np.ones_like(n)]).T; (Pf, T0f), res = np.linalg.lstsq(A, tt, rcond=None)[:2]
            rms = np.sqrt(np.mean((tt - (Pf * n + T0f)) ** 2)); P = Pf
        else: Pf, T0f, rms = P, t0, np.nan; break
    print(f"P_trial -> fit P = {Pf:.5f} d, T0 = {T0f:.4f}, rms {rms*24*60:.1f} min; hits {len(hits)}, misses {len(misses)}, mixed {len(mixed)}")
    for h in hits: print("   hit  n=%4d  tc %.4f  depth %6.0f ppm  nprod %d" % (h[0], h[1], h[2] * 1e6, h[3]))
    for m in misses: print("   MISS n=%4d  te %.4f  max depth among sensitive products %6.0f ppm" % (m[0], m[1], m[2] * 1e6))
    for m in mixed: print("   mixed n=%4d te %.4f %s" % (m[0], m[1], m[3]))
if "--alias" in sys.argv:
    i = sys.argv.index("--alias"); base = float(sys.argv[i + 1]); kmax = int(sys.argv[i + 2]); allowed = []
    for k in range(1, kmax + 1):
        h, m, x = probe(base / k)
        ok = len(m) == 0
        if ok: allowed.append((k, base / k, len(h)))
    print("alias test: base", base, "kmax", kmax, "-> allowed (k, P, nhits):", [(k, round(p, 4), n) for k, p, n in allowed])
