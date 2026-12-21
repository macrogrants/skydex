"""Summarise the WISE-only pilot: LPV-like candidate density per field vs projected distance from M31.

Reads results/pilot/<field>_sources.csv.gz and _candidates.csv (tile_pilot.py analyse).
Adds Gaia DR3 (VizieR I/355/gaiadr3, CfA mirror, 2") to the candidates: a significant parallax or
proper motion marks a Milky Way star. Checks recovery of the three known objects.
Outputs: results/pilot_summary.csv, results/pilot_candidates_all.csv, results/fig_pilot_density.png
"""
from pathlib import Path
import numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.stats import poisson
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

import sys
SET = sys.argv[1] if len(sys.argv) > 1 else "pilot"
ROOT = Path(__file__).resolve().parents[1]; P = ROOT / "results" / SET
F = pd.read_csv(ROOT / "results" / f"{SET}_fields.csv")
KNOWN = {"J0059+41": (14.77971, 41.96469), "J0041+37": (10.42988, 37.34330), "J0055+35": (13.81697, 35.98411)}

def gaia(C):
    from astroquery.vizier import Vizier
    V = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1,
               columns=["Source", "Plx", "e_Plx", "pmRA", "e_pmRA", "pmDE", "e_pmDE", "Gmag", "_RAJ2000", "_DEJ2000"])
    out = []
    import time
    for i in range(0, len(C), 25):
        cc = SkyCoord(C.ra.values[i:i + 25] * u.deg, C.dec.values[i:i + 25] * u.deg)
        for attempt in range(5):
            try:
                res = V.query_region(cc, radius=2 * u.arcsec, catalog="I/355/gaiadr3"); break
            except Exception as e:
                print("gaia retry", i, attempt, str(e)[:60], flush=True); time.sleep(10 * (attempt + 1))
        else:
            raise RuntimeError(f"Gaia query failed for batch {i}")
        if len(res):
            t = res[0].to_pandas(); out.append(t)
    G = pd.concat(out) if out else pd.DataFrame(columns=["_RAJ2000", "_DEJ2000"])
    C = C.copy(); C["gaia_G"] = np.nan; C["gaia_plx_snr"] = np.nan; C["gaia_pm_snr"] = np.nan
    if len(G):
        gc = SkyCoord(G._RAJ2000.values * u.deg, G._DEJ2000.values * u.deg)
        idx, sep, _ = SkyCoord(C.ra.values * u.deg, C.dec.values * u.deg).match_to_catalog_sky(gc)
        ok = sep.arcsec < 2; g = G.iloc[idx[ok]]
        C.loc[ok, "gaia_G"] = g.Gmag.values
        C.loc[ok, "gaia_plx_snr"] = (g.Plx / g.e_Plx).values
        C.loc[ok, "gaia_pm_snr"] = np.hypot(g.pmRA / g.e_pmRA, g.pmDE / g.e_pmDE).values
    C["mw_star"] = (C.gaia_plx_snr > 3) | (C.gaia_pm_snr > 5)
    return C

rows, cands = [], []
for f in F.itertuples():
    sp, cp = P / f"{f.field}_sources.csv.gz", P / f"{f.field}_candidates.csv"
    if not sp.exists(): print("missing", f.field); continue
    S = pd.read_csv(sp); C = pd.read_csv(cp)
    base = S.w1.between(15.0, 16.5) & (S.n1 >= 12) & (S.n2 >= 10) & (S.nn > 6)
    if base.sum() < 1000:
        print(f"skip {f.field}: base sample {int(base.sum())} (incomplete epoch coverage)"); continue
    # area from the source footprint (tile interiors are ~1.56 x 1.56 deg)
    dra = (S.ra - S.ra.median() + 180) % 360 - 180
    area = (np.ptp(dra) * np.cos(np.radians(S.dec.median()))) * np.ptp(S.dec)
    area = min(area, 1.6 ** 2)
    rec = {}
    for k, (ra, dec) in KNOWN.items():
        d = SkyCoord(ra * u.deg, dec * u.deg).separation(SkyCoord(S.ra.values * u.deg, S.dec.values * u.deg)).arcsec
        if d.min() < 2:
            j = int(np.argmin(d)); rec[k] = ("candidate" if (C.index.size and (np.abs(C.ra - S.ra[j]) < 1e-6).any())
                                             else f"missed (ratio1 {S.ratio1[j]:.2f}, ratio2 {S.ratio2[j]:.2f}, corr {S.corr12[j]:.2f}, nn {S.nn[j]:.1f}\")")
    C["field"] = f.field; C["kind"] = f.kind; cands.append(C)
    rows.append(dict(field=f.field, kind=f.kind, l=f.l, b=f.b, proj_kpc=f.proj_kpc, area_deg2=area,
                     n_sources=len(S), n_base=int(base.sum()), n_cand=len(C), known=str(rec) if rec else ""))
T = pd.DataFrame(rows)
A = pd.concat(cands, ignore_index=True)
if len(A):
    A = gaia(A)
    A["proj_kpc"] = 783 * np.radians(A.sep_M31_deg.astype(float))
nm = A[~A.mw_star].groupby("field").size() if len(A) else pd.Series(dtype=int)
T["n_cand_noMW"] = T.field.map(nm).fillna(0).astype(int)
T["dens_per_deg2"] = T.n_cand_noMW / T.area_deg2
T["frac_of_base_pct"] = 100 * T.n_cand_noMW / T.n_base
ctrl = T[T.kind.str.startswith("control")]
bg = ctrl.n_cand_noMW.sum() / ctrl.area_deg2.sum()
T["expected_from_controls"] = bg * T.area_deg2
T["p_excess"] = [poisson.sf(n - 1, e) if n > 0 else 1.0 for n, e in zip(T.n_cand_noMW, T.expected_from_controls)]
T.to_csv(ROOT / "results" / f"{SET}_summary.csv", index=False)
A.to_csv(ROOT / "results" / f"{SET}_candidates_all.csv", index=False)
pd.set_option("display.width", 250)
print(T.round(3).to_string(index=False))
print(f"\ncontrol background: {bg:.3f} LPV-like candidates per deg^2")
if len(A):
    print(A[["field", "ra", "dec", "w1", "w2", "ratio1", "ratio2", "corr12", "nn", "gaia_G", "gaia_plx_snr",
             "gaia_pm_snr", "mw_star"]].round(2).to_string(index=False))

fig, ax = plt.subplots(figsize=(6.5, 4))
for k, c, m in (("halo", "#dc2626", "o"), ("control", "#2563eb", "s")):
    d = T[T.kind.str.startswith(k)]
    ax.errorbar(np.where(d.proj_kpc > 200, 200 + 0 * d.proj_kpc, d.proj_kpc), d.dens_per_deg2,
                yerr=np.sqrt(np.maximum(d.n_cand_noMW, 1)) / d.area_deg2, fmt=m, color=c, label=k, capsize=3)
ax.set_xlabel("projected distance from M31 (kpc; controls plotted at 200)")
ax.set_ylabel("LPV-like WISE variables per deg$^2$ (no Gaia motion)")
ax.legend(); ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(ROOT / "results" / f"fig_{SET}_density.png", dpi=130)
