#!/usr/bin/env python
"""Step 7c: pixel-level check of the dip (eclipse-event) catalogue stars that fall in the downloaded strips.

Aperture light curves from the pixels exist for every star of a strip (06_pixphot.py).  For each date-B dip star:
  depth_pix = (median outside) - (mean inside the catalogue event window) of the detrended r = 1.5 px series;
  p-value   = fraction of 200 quiet stars of the nearest magnitude in the same strip with a depth at least as large
              in the same window (so a strip-wide systematic at that epoch does not confirm anything);
  ring test = as in 07b: (dF25 - dF15) / dF15 against the ring-to-core ratio rho0 of isolated stars.
dip_ok = p <= 0.01 and depth_pix / depth_cat in [0.5, 2];  on-target if rho - rho0 <= 0.5.
Output: work/lmcvar/pix/verify_dips.csv
"""
import os, sys, glob, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
pv = importlib.import_module("07_pixverify")
PIX = pv.PIX; S1 = pv.S1; SEL = os.path.join(V.W, "sel")

if __name__ == "__main__":
    D = pd.read_parquet(os.path.join(SEL, "catalogue_dips.parquet")); rows = []
    for fn in sorted(glob.glob(os.path.join(PIX, "wfi??_c*.npz"))):
        tag = os.path.basename(fn)[:-4]; det = tag[:5]
        z = dict(np.load(fn)); z.pop("stamps")
        d = D[(D.B_det == det) & D.B_sid.isin(z["sid"])]
        if not len(d): continue
        inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")).iloc[z["use"]].reset_index(drop=True)
        mjd = inf.mjd_mid.values
        st = pd.read_parquet(os.path.join(S1, f"{det}_d1_stars.parquet")).set_index("sid").loc[z["sid"]].reset_index()
        r15, nu, good, quiet, _ = pv.strip_lc(z, st, inf)
        z2 = dict(z); z2["a15"] = z["a25"]; r25, _, good2, _, _ = pv.strip_lc(z2, st, inf)
        m15 = np.nanmedian(np.where(z["a15"] > 0, z["a15"], np.nan), axis=1); m25 = np.nanmedian(np.where(z["a25"] > 0, z["a25"], np.nan), axis=1)
        iso = (st.mag.values < 20.5) & (st.nn.values > 1.0); rho0 = float(np.nanmedian(((m25 - m15) / m15)[iso]))
        pos = {s: i for i, s in enumerate(z["sid"])}
        pool = np.where(quiet & (np.isfinite(r15).mean(1) > 0.8) & ~np.isin(z["sid"], d.B_sid.values))[0]
        dt = np.nanmedian(np.diff(mjd))
        for e in d.itertuples():
            i = pos[e.B_sid]; win = np.abs(mjd - e.t_mid) <= e.w_exp * dt / 2
            def depth(r): return np.nanmedian(r[:, ~win & good], axis=1) - np.nanmean(r[:, win & good], axis=1)
            dp = depth(r15[[i]])[0]
            near = pool[np.argsort(np.abs(st.mag.values[pool] - st.mag.values[i]))[:200]]
            dc = depth(r15[near]); p = (1 + (dc >= dp).sum()) / (1 + len(near))
            g2 = good & good2
            dF15 = (np.nanmedian(r15[i, ~win & g2]) - np.nanmean(r15[i, win & g2])) * m15[i]
            dF25 = (np.nanmedian(r25[i, ~win & g2]) - np.nanmean(r25[i, win & g2])) * m25[i]
            rows.append(dict(strip=tag, det=det, sid=int(e.B_sid), name=e.name, mag=e.mag, depth_cat=e.depth, depth_pix=dp, n_in=int((win & good).sum()), pval=p,
                             ctl_sd=float(np.nanstd(dc)), rho=(dF25 - dF15) / dF15 if dF15 > 0 else np.nan, rho0=rho0))
        print(tag, len(d), flush=True)
    R = pd.DataFrame(rows)
    R["dip_ok"] = (R.pval <= 0.01) & (R.depth_pix / R.depth_cat >= 0.5) & (R.depth_pix / R.depth_cat <= 2)
    R["on_target"] = R.dip_ok & ((R.rho - R.rho0) <= 0.5)
    R.to_csv(os.path.join(PIX, "verify_dips.csv"), index=False)
    pd.set_option("display.width", 220)
    print(R.round(4).to_string())
    print(f"dip stars in strips: {len(R)}; dip reproduced in the pixel photometry: {int(R.dip_ok.sum())}; and centred on the star: {int(R.on_target.sum())}")
