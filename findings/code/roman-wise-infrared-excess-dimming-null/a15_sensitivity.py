"""Channel A step 8: sensitivity of the excess search. For every quality-passing star: the smallest F3/F3p and F4/F4p
that would have been selected (Sigma threshold with the star's own errors and the empirical rescaling, and the ratio
floor), and the fractional luminosity f = L_IR/L_star that this corresponds to for a 300 K (W3) or 150 K (W4) blackbody.
Table by stellar class and W1 magnitude."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT; import a12_dustfit as D
from astropy.coordinates import SkyCoord; import astropy.units as u
T = pd.read_parquet(OUT + "/matched.parquet"); T = T[T.region == "CLEAN"]; T = T[np.abs(SkyCoord(T.ra.values * u.deg, T.dec.values * u.deg).galactic.b.deg) >= 11]
cal0 = json.load(open(OUT + "/calib.json")); cal = cal0["cal"]
def width(b, m): e, w = cal0["widths"][b]; return np.maximum(1.0, np.array(w)[np.clip(np.digitize(m, e) - 1, 0, len(w) - 1)])
rows = []
T["cls"] = np.where(T.giant == 1, "giant", np.where(T.bp_rp < 0.8, "dwarf BP-RP<0.8 (AF/early G)", np.where(T.bp_rp < 1.8, "dwarf 0.8-1.8 (GK)", "dwarf >1.8 (M)")))
Teff = np.where(np.isfinite(T.teff_gspphot), T.teff_gspphot, D.teff_from_color(T.bp_rp.fillna(1.0))); Ls = D.LSUN * 10 ** (-0.4 * (T.MG + D.bc_g(Teff) - 4.74)); d = 1000.0 / T.parallax * D.PC
for b, thr, floor, lam, Td, q in (("3", 5, 1.3, D.L3, 300.0, "q3"), ("4", 4, 2.0, D.L4, 150.0, "q4")):
    Fp = T["F" + b + "p"]; sig = np.sqrt(T["e" + b] ** 2 + (cal[b] * Fp) ** 2 + (Fp * T.e1 / T.F1) ** 2) * width(b, T["m" + b + "p"].values)
    Rmin = np.maximum(floor, np.maximum(1 + thr * sig / Fp, 5 * T["e" + b] / Fp)); E = (Rmin - 1) * Fp; Om = E * 1e-26 / D.B(lam, Td); f = 4 * np.pi * d ** 2 * Om * D.sig * Td ** 4 / np.pi / Ls
    T["Rmin" + b] = Rmin; T["fmin" + b] = f
    for cls, g in T[T[q]].groupby("cls"):
        for lo in range(8, 16):
            m = (g.w1mpro >= lo) & (g.w1mpro < lo + 1)
            if m.sum() >= 20: rows.append(dict(band="W" + b, T_dust=Td, cls=cls, w1_lo=lo, n=int(m.sum()), Rmin_median=float(np.nanmedian(g["Rmin" + b][m])), fmin_median=float(np.nanmedian(g["fmin" + b][m])), fmin_p16=float(np.nanpercentile(g["fmin" + b][m], 16)), dist_pc_median=float(np.median(1000 / g.parallax[m]))))
    ok = T[q] & np.isfinite(T["fmin" + b]); print("W%s: stars with quality %d; f_min(%.0f K) < 1e-3: %d, < 1e-2: %d, < 0.1: %d, < 1: %d" % (b, ok.sum(), Td, (T["fmin" + b][ok] < 1e-3).sum(), (T["fmin" + b][ok] < 1e-2).sum(), (T["fmin" + b][ok] < 0.1).sum(), (T["fmin" + b][ok] < 1).sum()))
R = pd.DataFrame(rows); R.to_csv(OUT + "/sensitivity.csv", index=False); pd.set_option("display.width", 250); print(R.round(4).to_string(index=False))
# cumulative sensitivity (number of stars for which an excess of fractional luminosity f or larger would have been selected)
fg = np.geomspace(1e-4, 1.0, 81); k3 = T.q3 & np.isfinite(T.fmin3); k4 = T.q4 & np.isfinite(T.fmin4); s3 = np.sort(T.fmin3[k3].values); s4 = np.sort(T.fmin4[k4].values)
pd.DataFrame(dict(f=fg, n_W3_300K=np.searchsorted(s3, fg, side="right"), n_W4_150K=np.searchsorted(s4, fg, side="right"), n_W3_quality=int(k3.sum()), n_W4_quality=int(k4.sum()))).to_csv(OUT + "/sensitivity_cumulative.csv", index=False)
# the same fractional luminosity for the observed excess of each selected star (300 K from W3, 150 K from W4), same assumptions
E_ = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}); Ti = T.assign(source_id=T.source_id.astype(str)).set_index("source_id").reindex(E_.source_id)
f3 = Ti.fmin3.values * (E_.R3.values - 1) / (Ti.Rmin3.values - 1); f4 = Ti.fmin4.values * (E_.R4.values - 1) / (Ti.Rmin4.values - 1)
pd.DataFrame(dict(source_id=E_.source_id, f300_from_W3=np.where(E_.ex3, f3, np.nan), f150_from_W4=np.where(E_.ex4, f4, np.nan), fmin300_W3=Ti.fmin3.values, fmin150_W4=Ti.fmin4.values)).to_csv(OUT + "/excess_fractional_luminosity.csv", index=False)
print("star-weighted median f_min: W3 (300 K) %.4f, W4 (150 K) %.4f; 10th percentile %.4f, %.4f" % (np.median(s3), np.median(s4), np.percentile(s3, 10), np.percentile(s4, 10)))
