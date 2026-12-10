"""D11b step 14: odd and even transit depths on the fitted ephemeris (fit_<tic>.json, density-prior run), from the TESScut
cutout light curves of every sector with a recovered transit and, separately, from the QLP light curves. Box of the fitted
first-to-last-contact duration times 0.6 (the flat part for these high-impact-parameter transits is short), depth relative to the
out-of-transit level, detrended with lcm.detrend. Usage: 14_oddeven.py <tic>"""
import sys, json, numpy as np
import lcm
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; F = json.load(open(f"fit_{tic}.json")); fp = F["density_prior"]; P, T0, dur = fp["P_d"][0], fp["T0_btjd"][0], 0.6 * fp["T14_h"][0] / 24
lcm.BIN = 0.0; out = dict(tic=tic, P=P, T0=T0, box_h=round(24 * dur, 2))
for prov, items in (("CUT", [("CUT", s) for s in F["sectors_with_recovery"]]), ("QLP", [("QLP", s) for s in C["qlp"]])):
    T, Y = [], []
    for src, sec in items:
        try: z = np.load(f"lc/{tic}_{src}_{sec}.npz")
        except FileNotFoundError: continue
        t, y = lcm.detrend(z["t"], z["f"].astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); T.append(t[k]); Y.append(y[k])
    t, y = np.concatenate(T), np.concatenate(Y); r = {}
    for lab, t0 in (("even", T0), ("odd", T0 + P)):
        d, e, n = lcm.box(t, y, 2 * P, t0, dur); r[lab] = [round(1e3 * d, 2), round(1e3 * e, 2), int(n)]
    diff = r["odd"][0] - r["even"][0]; err = float(np.hypot(r["odd"][1], r["even"][1])); r["odd_minus_even_ppt"] = [round(diff, 2), round(err, 2)]; r["sigma"] = round(abs(diff) / err, 1)
    out[prov] = r; print(prov, r)
json.dump(out, open(f"oddeven_{tic}.json", "w"), indent=1)
