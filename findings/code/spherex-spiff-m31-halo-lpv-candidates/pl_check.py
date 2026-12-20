"""Period-luminosity consistency check (inference, not a distance measurement).

Mean K is estimated as the 10-yr unTimely median W1 plus the K-W1 colour measured in each SPHEREx
pass (synthetic photometry from the per-exposure SPIFF rows, same band edges and Vega zero points
as the handoff code). For each candidate period P (best LS peak and its 6-month aliases) the
O-rich Mira K-band PL relation M_K = -3.51 (log P - 2.38) - 7.15 (Whitelock, Feast & van Leeuwen
2008, MNRAS 386, 313; LMC zero point) gives a distance modulus to compare with M31's 24.45.
Caveat: long-period, dusty or carbon-rich AGB stars depart from this relation (both directions);
SPHEREx gives only two epochs of K-W1.
"""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HAND = ROOT.parent / "spherex-m31-variables-handoff" / "library_spectra"
RES = ROOT / "results"
FILES = {"J0059+41": "PS1_DR2_J005907.13415752.9_moca_oid_4507423",
         "J0041+37": "PS1_DR2_J004143.17372035.9_moca_oid_4507116",
         "J0055+35": "PS1_DR2_J005516.07355902.8_moca_oid_4507109"}
BANDS = [(1.17, 1.33, 1594.0, "J"), (2.0, 2.3, 666.7, "Ks"), (3.0, 3.8, 309.5, "W1"), (4.1, 5.0, 171.8, "W2")]
MU_M31 = 24.45

def synth(name):
    g = pd.read_csv(HAND / f"{FILES[name]}_spt_unknown_spt_spherex_spectrum_raw_spiff.csv")
    g = g[(g.fits_analysis_status == "ok") & (g.near_detector_edge == 0)].sort_values("mjd_avg")
    g = g.assign(pid=np.concatenate([[0], np.cumsum(np.diff(g.mjd_avg.values) > 30)]))
    out = []
    for p, gp in g.groupby("pid"):
        r = dict(object=name, spherex_pass=p + 1, mjd=float(gp.mjd_avg.median()))
        for lo, hi, zp, lab in BANDS:
            s = gp[(gp.psf_scipy_wv_um > lo) & (gp.psf_scipy_wv_um < hi)].psf_scipy_flux_uJy
            f = np.median(s); e = 1.2533 * 1.4826 * np.median(np.abs(s - f)) / np.sqrt(len(s))
            r[lab] = -2.5 * np.log10(f * 1e-6 / zp); r[lab + "_err"] = 1.0857 * e / f
        out.append(r)
    return pd.DataFrame(out)

def mk(P):
    return -3.51 * (np.log10(P) - 2.38) - 7.15

S = pd.read_csv(RES / "untimely_summary.csv")
rows, syn = [], []
for name in FILES:
    sy = synth(name); syn.append(sy)
    kw1 = float((sy.Ks - sy.W1).mean())
    w1 = S[(S.object == name) & (S.band == "w1")].iloc[0]
    K = w1.mag + kw1
    P0 = w1.best_period_d
    f0 = 1 / P0
    for lab, P in [("best", P0), ("alias -1/yr2", 1 / abs(f0 - 1 / 182.6)), ("alias +1/yr2", 1 / (f0 + 1 / 182.6))]:
        if not (100 < P < 3000): continue
        rows.append(dict(object=name, which=lab, period_d=P, W1_median=w1.mag, K_minus_W1_spherex=kw1,
                         K_mean_est=K, M_K_PL=mk(P), mu_PL=K - mk(P), mu_minus_M31=K - mk(P) - MU_M31))
pd.concat(syn).to_csv(RES / "spherex_synthetic_mags.csv", index=False)
T = pd.DataFrame(rows); T.to_csv(RES / "pl_check.csv", index=False)
pd.set_option("display.width", 200)
print(pd.concat(syn).round(2).to_string(index=False)); print(T.round(2).to_string(index=False))
