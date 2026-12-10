"""D9 step 10: for a lead with archive light curves, test the detection period in every other sector/reduction:
box S/N at the best epoch shift, against the best elsewhere in phase and the best on the flipped flux.
Usage: 10_lcscan.py <tic> <P> <t0> <dur> [det_sector]"""
import sys, glob, json, numpy as np, lcm, d9lib, warnings
warnings.filterwarnings("ignore")
tic, P, t0, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); out = []
for p in sorted(glob.glob(f"lc/{tic}_*.npz"), key=lambda p: (int(p.split("_")[-1][:-4]), p)):
    prov, sec = p.split("_")[-2], int(p.split("_")[-1][:-4]); z = np.load(p); t, y = lcm.detrend(z["t"], z["f"].astype(float))
    if len(t) < 300: continue
    sh, S, Dp = d9lib.scan(t, y, P, dur, t0); _, S2, _ = d9lib.scan(t, -y, P, dur, t0); i = int(np.argmax(S)); far = np.abs((sh - sh[i] + P / 2) % P - P / 2) > 2 * dur
    d0, e0, n0 = lcm.box(t, y, P, t0, dur)
    o = dict(prov=prov, sector=sec, sigma_ppt=round(1e3 * lcm.rsig(y), 2), at_det_ephem_ppt=[round(1e3 * d0, 2), round(1e3 * e0, 2)], best_shift_d=round(float((sh[i] + P / 2) % P - P / 2), 3), best_snr=round(float(S[i]), 1), best_depth_ppt=round(1e3 * float(Dp[i]), 2),
             next_elsewhere_snr=round(float(S[far].max()), 1), flipped_best_snr=round(float(S2.max()), 1)); out.append(o); print(o)
json.dump(out, open(f"lcscan_{tic}.json", "w"), indent=0)
