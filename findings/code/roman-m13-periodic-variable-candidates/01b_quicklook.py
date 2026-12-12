#!/usr/bin/env python
"""Quick-look: photometric precision versus magnitude for the four catalogue flux types
(PSF, 0.1", 0.2", 0.4" apertures) on one (detector, date) set, after the standard detrending.
  01b_quicklook.py wfi14 1 [nsub]
Output: work/m13/results/quicklook_{det}_d{date}.csv
"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *
det, date = sys.argv[1], int(sys.argv[2]); nsub = int(sys.argv[3]) if len(sys.argv) > 3 else 40000
S = load_set(det, date, names=("psf", "ap01", "ap02", "ap04", "dx", "dy", "iflag", "pflag", "err"))
ref, inf, t = S["ref"], S["inf"], S["t"]
rng = np.random.default_rng(1)
idx = np.sort(rng.choice(len(ref), min(nsub, len(ref)), replace=False))
refs = ref.iloc[idx].reset_index(drop=True)
print(det, date, len(ref), "stars", len(t), "exposures; shifts sx", np.ptp(inf.sx), "sy", np.ptp(inf.sy))
out = {}
for nm in ("psf", "ap01", "ap02", "ap04"):
    F = np.array(S[nm][idx], "f4")
    bad = ~np.isfinite(F) | (F <= 0) | ((np.asarray(S["pflag"][idx]) & BAD_PFLAG) != 0) | ((np.asarray(S["iflag"][idx]) & 1) != 0)
    F[bad] = np.nan
    D = detrend(F, refs, inf)
    Dn = detrend(F, refs, inf, decor=False)
    out[nm] = (D, Dn)
    print(nm, "bad exposures", int(D["bad_exp"].sum()), np.where(D["bad_exp"])[0][:20])
D0 = out["psf"][0]
mag = D0["mag"]; q = D0["usable"] & (D0["nvalid"] >= 0.9 * (~D0["bad_exp"]).sum())
err = np.nanmedian(np.asarray(S["err"][idx])[:, ::20].astype("f4"), axis=1) / D0["med"]
rows = []
for lo in np.arange(13, 25.5, 0.5):
    m = q & (mag >= lo) & (mag < lo + 0.5)
    if m.sum() < 5: continue
    r = dict(mag_lo=lo, n=int(m.sum()), caterr=float(np.nanmedian(err[m])))
    for nm in out:
        r["sig_" + nm] = float(np.nanmedian(out[nm][0]["sigma"][m])); r["signodecor_" + nm] = float(np.nanmedian(out[nm][1]["sigma"][m]))
        r["p16_" + nm] = float(np.nanpercentile(out[nm][0]["sigma"][m], 16))
    rows.append(r)
df = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print((df.set_index("mag_lo") * 100).round(3).to_string())
df.to_csv(os.path.join(WORK, "results", f"quicklook_{det}_d{date}.csv"), index=False)
