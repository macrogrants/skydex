#!/usr/bin/env python
"""Step 7b: second localisation test for the pixel-verified strips, usable at low amplitude.

The per-pixel amplitude map of 07_pixverify.py has S/N < 5 for most 1%-amplitude stars.  Here the in-phase flux
amplitude is measured in the r = 1.5 px aperture (A15) and in the r = 2.5 px aperture (A25) of the same pixels;
for a variable centred on the catalogued star the ring carries only the PSF wing: rho = (A25 - A15) / A15 equals
the ring-to-core ratio of the star's own flux profile, rho0 (measured per strip on isolated bright stars).  A
variable neighbour outside the core makes rho large.
  ring_on  : rho - rho0 <= 0.5 and sigma_rho <= 0.3
  ring_off : rho - rho0 > 0.5 and (rho - rho0) > 3 sigma_rho
  otherwise inconclusive.
Final localisation (column loc_final in verify_final.csv):
  amplitude map conclusive (peak S/N >= 8; the quiet-star control exceeds 8 in < 2%): on_target if the peak is
  within 0.8 px of the predicted position, else off_target;
  amplitude map not conclusive, or 6.0 <= f <= 9.5 c/d where the map centroid is biased along the sub-dither axis
  (amendment A8): the ring test decides.  loc_A7 / confirmed_A7 keep the rule before A8.
confirmed = var_ok and loc_final == on_target.
"""
import os, sys, glob, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
pv = importlib.import_module("07_pixverify")
PIX = pv.PIX; S1 = pv.S1

if __name__ == "__main__":
    R = pd.read_csv(os.path.join(PIX, "verify.csv")); out = []
    for fn in sorted(glob.glob(os.path.join(PIX, "wfi??_c*.npz"))):
        tag = os.path.basename(fn)[:-4]; det = tag[:5]
        z = dict(np.load(fn)); z.pop("stamps")
        inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")).iloc[z["use"]].reset_index(drop=True)
        t = inf.mjd_mid.values - inf.mjd_mid.values[0]
        st = pd.read_parquet(os.path.join(S1, f"{det}_d1_stars.parquet")).set_index("sid").loc[z["sid"]].reset_index()
        r15, nu, good, quiet, _ = pv.strip_lc(z, st, inf)
        z2 = dict(z); z2["a15"] = z["a25"]
        r25, nu2, good2, _, _ = pv.strip_lc(z2, st, inf)
        m15 = np.nanmedian(np.where(z["a15"] > 0, z["a15"], np.nan), axis=1); m25 = np.nanmedian(np.where(z["a25"] > 0, z["a25"], np.nan), axis=1)
        g = good & good2; nug = V.Nuisance(inf, g)
        # rho0: ring-to-core flux ratio of isolated bright stars
        iso = (st.mag.values < 20.5) & (st.nn.values > 1.0)        # nearest catalogued neighbour > 1 arcsec
        rho_star = (m25 - m15) / m15
        rho0 = float(np.nanmedian(rho_star[iso])); rho0_sd = float(1.4826 * np.nanmedian(np.abs(rho_star[iso] - rho0)))
        pos = {s: i for i, s in enumerate(z["sid"])}
        tg = R[R.strip == tag]
        ti = np.array([pos[s] for s in tg.sid]); f = tg.f_pix.values
        y15 = np.where(np.isfinite(r15[ti][:, g]), r15[ti][:, g], np.nan) * m15[ti, None]
        y25 = np.where(np.isfinite(r25[ti][:, g]), r25[ti][:, g], np.nan) * m25[ti, None]
        c15, _, rss15, n15 = V.sinfit(t[g], y15, f, Q=nug.Q); c25, _, rss25, n25 = V.sinfit(t[g], y25, f, Q=nug.Q)
        ring = y25 - y15; cr, _, rssr, nr = V.sinfit(t[g], ring, f, Q=nug.Q)
        A15 = np.hypot(c15[:, 1], c15[:, 2]); u = c15[:, 1:3] / np.maximum(A15, 1e-30)[:, None]
        Ar = (cr[:, 1:3] * u).sum(1)                                   # ring amplitude in phase with the core signal
        sA = lambda rss, n: np.sqrt(rss / np.maximum(n - nug.npar - 2, 1) * 2 / np.maximum(n, 1)) * np.sqrt(n / np.maximum(n - nug.npar, 1))
        s15 = sA(rss15, n15); sr = sA(rssr, nr)
        rho = Ar / A15; srho = np.sqrt(sr ** 2 + (rho * s15) ** 2) / A15
        out.append(pd.DataFrame(dict(det=det, sid=tg.sid.values, rho=rho, srho=srho, rho0=rho0, rho0_sd=rho0_sd, rho_star=rho_star[ti], A15_snr=A15 / s15)))
        print(tag, f"rho0 = {rho0:.3f} +- {rho0_sd:.3f}", flush=True)
    O = pd.concat(out); R = R.merge(O, on=["det", "sid"])
    d = R.rho - R.rho0
    R["ring"] = np.where((d <= 0.5) & (R.srho <= 0.3), "on", np.where((d > 0.5) & (d > 3 * R.srho), "off", "inconclusive"))
    mapc = R.loc_snr >= 8
    ringloc = np.where(R.ring == "on", "on_target", np.where(R.ring == "off", "off_target", "inconclusive"))
    R["loc_A7"] = np.where(mapc, np.where(R.loc_off <= 0.8, "on_target", "off_target"), ringloc)
    # A8: the amplitude-map centroid is biased along the sub-dither axis for frequencies near the sub-dither cycle
    mapc = mapc & ~((R.f_cat >= 6.0) & (R.f_cat <= 9.5))
    R["loc_final"] = np.where(mapc, np.where(R.loc_off <= 0.8, "on_target", "off_target"), ringloc)
    R["loc_method"] = np.where(mapc, "map", "ring")
    R["confirmed_A7"] = R.var_ok & (R.loc_A7 == "on_target")
    R["confirmed"] = R.var_ok & (R.loc_final == "on_target")
    mapc = R.loc_snr >= 8
    R.to_csv(os.path.join(PIX, "verify_final.csv"), index=False)
    pd.set_option("display.width", 250)
    print("ring test on stars whose amplitude map is conclusive (validation):")
    v = R[mapc & R.var_ok]; print(pd.crosstab(np.where(v.loc_off <= 0.8, "map on", np.where(v.loc_off <= 1.6, "map off 0.8-1.6 px", "map off > 1.6 px")), v.ring).to_string())
    print(R.groupby("kind")[["var_ok", "confirmed"]].agg(["sum", "size"]).to_string())
    print(pd.crosstab(R.kind, [R.var_ok, R.loc_final]).to_string())
