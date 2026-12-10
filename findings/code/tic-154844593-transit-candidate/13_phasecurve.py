"""D9 step 13: is the out-of-transit modulation locked to the orbital period? Per sector, least-squares sinusoid at P_orb
(and at P_orb/2) on QLP flux detrended only with a long (WIN-day) running median, transits removed. A companion-induced
signal (ellipsoidal, reflection, synchronised spots) keeps its phase from sector to sector; evolving spots do not.
Usage: 13_phasecurve.py <tic> <P> <t0> <dur> <qlp sectors>"""
import sys, json, numpy as np, lcm, warnings
warnings.filterwarnings("ignore")
from astropy.timeseries import LombScargle
tic, P, t0, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); out = {}
for s in [int(x) for x in sys.argv[5].split(",")]:
    q = np.load(f"lc/{tic}_QLP_{s}.npz"); lcm.WIN = 20.0; t, y = lcm.detrend(q["t"], q["f"].astype(float)); lcm.WIN = 1.0
    k = (np.abs((t - t0 + 0.5 * P) % P - 0.5 * P) > dur) & (np.abs(y - np.median(y)) < 5 * lcm.rsig(y)); t, y = t[k], y[k]
    o = {}
    for nm, per in (("P", P), ("P/2", P / 2)):
        ph = 2 * np.pi * (t - t0) / per; A = np.c_[np.ones(len(t)), np.sin(ph), np.cos(ph), t - t.mean()]; c, *_ = np.linalg.lstsq(A, y, rcond=None)
        o[nm] = dict(semi_amp_ppt=round(1e3 * float(np.hypot(c[1], c[2])), 2), phase_of_max=round(float((np.arctan2(c[1], c[2]) / (2 * np.pi)) % 1), 2))
    fq = np.linspace(1 / 25.0, 1 / 0.5, 8000); ls = LombScargle(t, y); pw = ls.power(fq); j = int(np.argmax(pw))
    o["ls_peak_d"] = round(float(1 / fq[j]), 2); o["ls_power"] = round(float(pw[j]), 3); o["span_d"] = round(float(t[-1] - t[0]), 1); o["rms_ppt"] = round(1e3 * float(np.std(y)), 2); out[s] = o; print(s, o)
json.dump(out, open(f"phasecurve_{tic}.json", "w"), indent=0)
