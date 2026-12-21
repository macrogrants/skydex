"""Checks on the outer-disk HI law: which term wins the ALFALFA/FASHI transfer, and what HI selection alone produces.

usage: python3 transfer_checks.py --data-dir ./hi_law_data [--out results.json]
Needs the catalogs that the finding's reproduce_hi_law.py downloads (xgass.fits, a100.csv, fashi_t2.csv,
fashi_t4_sga.csv, SGA-2020.fits, nsa_v1_0_1.fits).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd, astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.table import Table

ap = argparse.ArgumentParser(); ap.add_argument("--data-dir", type=Path, required=True)
ap.add_argument("--code-dir", type=Path, default=Path(__file__).resolve().parents[4] / "code" / "tobit-pysr-hi-outer-disk-law")
ap.add_argument("--out", type=Path); a = ap.parse_args()
sys.path.insert(0, str(a.code_dir)); import reproduce_hi_law as H
D = a.data_dir; rng = np.random.default_rng(7); OUT = {}

EC = ["RA", "DEC", "SGA_ID", "D26", "BA", "G_SMA50", "R_SMA50", "Z_SMA50", "SMA_SB26", "G_MAG_SB26", "R_MAG_SB26", "Z_MAG_SB26", "G_MAG_SB26_ERR", "R_MAG_SB26_ERR", "Z_MAG_SB26_ERR"]
with fits.open(D / "SGA-2020.fits", memmap=True) as h:
    e, t = h["ELLIPSE"].data, h["TRACTOR"].data
    sga = pd.DataFrame({c: np.asarray(e[c]).astype("i8" if c == "SGA_ID" else "f8") for c in EC})
    for c in ("EBV", "SERSIC", "FLUX_W1", "FLUX_IVAR_W1"): sga[c] = np.asarray(t[c]).astype("f8")
    for b in ("G", "R", "Z", "W1"): sga["MW_TRANS_" + b] = np.asarray(t["MW_TRANSMISSION_" + b]).astype("f8")
sga = sga.rename(columns={"RA": "SGA_RA", "DEC": "SGA_DEC"}); cs = SkyCoord(sga.SGA_RA.values * u.deg, sga.SGA_DEC.values * u.deg)

def match(df, ra, dec, rad):
    i, s, _ = SkyCoord(np.asarray(df[ra], float) * u.deg, np.asarray(df[dec], float) * u.deg).match_to_catalog_sky(cs)
    df = df.copy(); df["SGA_ID"] = sga.SGA_ID.values[i]; return df[s.arcsec < rad].merge(sga, on="SGA_ID")

xg = Table.read(D / "xgass.fits").to_pandas(); xg = H.compute_sga_features(match(xg, "RA", "DEC", 8), "zSDSS")
xg["y_pure"] = xg.lgMHI + .4 * (xg.m_w1_0 - 5 * np.log10(xg.Dlum.clip(lower=1e-3)) - 25 - H.M_SUN_W1_AB); xg["is_detection"] = xg.HIsrc != 4
xg = H.apply_sga_cuts(xg[xg.zSDSS.between(.003, .055, inclusive="neither") & np.isfinite(xg.y_pure)]).drop_duplicates("SGA_ID")
xg = xg[(xg.NUVr > .3) & (xg.NUVr < 9) & (xg.lgmust > 5)].sort_values("SGA_RA").reset_index(drop=True)
xg["NUVr_use"] = xg.NUVr; xg["fold"] = pd.qcut(xg.SGA_RA, 5, labels=False).astype(int)

F = lambda d: (d.NUVr_use.values, d.mu26.values, d.grad.values)
def grad1(d, p): x, m, g = F(d); return p[0] + p[1] * x + p[2] * m + g
def c11free(d, p): x, m, g = F(d); return p[2] - p[0] * x + m / (x + p[1]) + g
MOD = {"law (2p)": (H.law_c11, [.412, 1.44]), "linear mu26": (H.law_lin_mu26, [.2, -.4, .25]), "linear mu26 + free gradient": (H.law_lin_mu26_grad, [.2, -.4, .25, 1.]),
       "linear mu26 + gradient fixed at 1": (grad1, [.2, -.4, .25]), "law + free intercept": (c11free, [.412, 1.44, 0.])}
P = {n: H.fit_tobit(f, p0, xg) for n, (f, p0) in MOD.items()}; CV = {n: H.eval_xgass_5fold_cv(f, p0, xg)[0] for n, (f, p0) in MOD.items()}
rm = lambda r: float(np.sqrt(np.mean(np.asarray(r) ** 2)))
print(f"xGASS N={len(xg)} det={int(xg.is_detection.sum())}")
for n in MOD: print(f"  {n:36s} OOF NLL {CV[n].sum():7.2f}  params {np.round(P[n][0], 4)} sigma {P[n][1]:.3f}"); OUT.setdefault("xgass", {})[n] = dict(oof_nll=float(CV[n].sum()), params=P[n][0].tolist())

a1 = pd.read_csv(D / "a100.csv"); a1 = a1[(a1.HIcode == 1) & (a1.Dist > 5) & (a1.HIflux > 0)].copy(); a1["z_hi"] = a1.Vhelio / H.C_KMS
al = H.compute_sga_features(match(a1, "RAdeg_OC", "DECdeg_OC", 8), "z_hi")
f2, f4 = (pd.read_csv(D / n, skiprows=[1]).rename(columns=str.strip) for n in ("fashi_t2.csv", "fashi_t4_sga.csv"))
fm = f4.merge(f2, on="ID_FASHI"); fm["RA_SGA"] = pd.to_numeric(fm.RA_SGA, errors="coerce"); fm["DEC_SGA"] = pd.to_numeric(fm.DEC_SGA, errors="coerce")
fm = match(fm.dropna(subset=["RA_SGA", "DEC_SGA"]), "RA_SGA", "DEC_SGA", 5); fm["HIflux"] = pd.to_numeric(fm.S_bf, errors="coerce") / 1e3; fm["z_hi"] = pd.to_numeric(fm.z, errors="coerce")
fm = H.compute_sga_features(fm[(fm.HIflux > 0) & (fm.z_hi > .002)], "z_hi")
for d in (al, fm): d["y_pure"] = H.CONST_HI + np.log10(d.HIflux) + .4 * (d.m_w1_0 - H.M_SUN_W1_AB) - 10
al = H.apply_sga_cuts(al[(al.z_hi > .002) & np.isfinite(al.y_pure)]).drop_duplicates("SGA_ID"); fm = H.apply_sga_cuts(fm[np.isfinite(fm.y_pure)]).drop_duplicates("SGA_ID")
xi, ai = set(xg.SGA_ID), set(al.SGA_ID)
par = sga[(sga.SGA_DEC.between(0, 36))].copy()                               # optical parent for the selection mock
ex = H.attach_nsa_nuv(D, {"ALFALFA": al[~al.SGA_ID.isin(xi)], "FASHI": fm[~fm.SGA_ID.isin(xi | ai) & (fm.SGA_DEC < 32.375)], "xg": xg})
ex["ALFALFA, DECam only"] = ex["ALFALFA"][ex["ALFALFA"].SGA_DEC < 32.375]

def dboot(r1, r2, offset, n=3000):
    i = rng.integers(0, len(r1), (n, len(r1))); s = (lambda r: r[i].std(1)) if offset else (lambda r: np.sqrt((r[i] ** 2).mean(1)))
    d = s(r1) - s(r2); q = np.percentile(d, [2.5, 97.5]); return [float((r1.std() - r2.std()) if offset else rm(r1) - rm(r2)), float(q[0]), float(q[1])]
print("\n[1] frozen xGASS fits on the HI-selected surveys: RMSE / mean offset / scatter about the mean")
for s in ("ALFALFA", "ALFALFA, DECam only", "FASHI"):
    d = ex[s]; y = d.y_pure.values; R = {n: y - MOD[n][0](d, P[n][0]) for n in MOD}; OUT[s] = {"N": len(d)}
    for n, r in R.items(): print(f"  {s:20s} N={len(d):5d} {n:36s} {rm(r):.4f} {r.mean():+.4f} {r.std():.4f}"); OUT[s][n] = [rm(r), float(r.mean()), float(r.std())]
    for n in list(MOD)[1:4]:
        A, B = dboot(R["law (2p)"], R[n], False), dboot(R["law (2p)"], R[n], True); OUT[s]["law - " + n] = dict(rmse=A, scatter=B)
        print(f"     law - {n:34s} dRMSE {A[0]:+.4f} [{A[1]:+.4f},{A[2]:+.4f}]   dscatter {B[0]:+.4f} [{B[1]:+.4f},{B[2]:+.4f}]")

print("\n[2] NUV-r zero point: xGASS catalog minus NSA for the same galaxies"); q = ex["xg"]; dn = q.NUVr - q.NUVr_use
OUT["nuvr_offset"] = [len(q), float(dn.median()), float(1.4826 * (dn - dn.median()).abs().median())]; print("  N, median, MAD-sigma", OUT["nuvr_offset"], " by color:", {f"{lo}-{hi}": round(float(dn[q.NUVr.between(lo, hi)].median()), 3) for lo, hi in ((0, 2), (2, 3), (3, 4), (4, 9))})

print("\n[3] selection mock: HI drawn from the LINEAR plane for an optical parent sample, then flux-limited")
with fits.open(D / "nsa_v1_0_1.fits", memmap=True) as h:
    n = h[1].data; cn = SkyCoord(np.asarray(n["RA"], float) * u.deg, np.asarray(n["DEC"], float) * u.deg); zn = np.asarray(n["ZDIST"], float)
i, s, _ = SkyCoord(par.SGA_RA.values * u.deg, par.SGA_DEC.values * u.deg).match_to_catalog_sky(cn); par["znsa"] = np.where(s.arcsec < 8, zn[i], np.nan)
par = H.apply_sga_cuts(H.compute_sga_features(par[par.znsa.between(.002, .06)], "znsa")); par = H.attach_nsa_nuv(D, {"p": par})["p"]
DL = par.znsa.values * H.C_KMS / 70 * (1 + par.znsa.values / 2); LW = -.4 * (par.m_w1_0.values - 5 * np.log10(DL) - 25 - H.M_SUN_W1_AB)
for truth in ("linear mu26 + free gradient", "linear mu26 + gradient fixed at 1", "law (2p)"):
    p, sg = P[truth]; acc = []
    for lim in (.72, 1.2):
        o = []
        for k in range(20):
            y = MOD[truth][0](par, p) + rng.normal(0, sg, len(par)); S = 10 ** (y + LW) / (2.356e5 * DL ** 2); det = S > lim * 10 ** rng.normal(0, .1, len(S)); dd = par[det]
            r = {m: y[det] - MOD[m][0](dd, P[m][0]) for m in list(MOD)[:4]}; o.append([det.sum()] + [rm(r["law (2p)"]) - rm(r[m]) for m in list(MOD)[1:4]] + [r["law (2p)"].std() - r[m].std() for m in list(MOD)[1:4]] + [r["law (2p)"].mean(), r["linear mu26 + free gradient"].mean()])
        o = np.mean(o, 0); OUT.setdefault("mock", {})[f"{truth}|{lim}"] = o.tolist(); print(f"  truth={truth:36s} S>{lim}: N={o[0]:.0f}  law-minus-[lin, lin+free grad, lin+grad1] dRMSE {np.round(o[1:4], 4)}  dscatter {np.round(o[4:7], 4)}  mean offset law {o[7]:+.3f}, lin+free grad {o[8]:+.3f}")
if a.out: a.out.write_text(json.dumps(OUT, indent=1))
