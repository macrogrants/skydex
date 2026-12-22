"""Velocity check: DESI DR1 spectra (Data Lab desi_dr1.zpix) within 8.6 deg of M31, matched to every census
candidate (1.5"). Stellar redshifts -> line-of-sight velocity v = c z. Also reports the velocity distribution of
all DESI stars in the same area as the comparison sample (Milky Way foreground vs M31).
Outputs: results/census_desi_all.csv (all DESI spectra in the area), results/census_desi_match.csv, census_desi.txt"""
import time
from pathlib import Path
import numpy as np, pandas as pd, pyvo, astropy.units as u
from astropy.coordinates import SkyCoord
R = Path(__file__).resolve().parents[1] / "results"
tap = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap")
q = ("SELECT targetid, survey, program, mean_fiber_ra AS ra, mean_fiber_dec AS dec, spectype, subtype, z, zerr, zwarn, "
     "deltachi2, coadd_numexp FROM desi_dr1.zpix "
     "WHERE q3c_radial_query(mean_fiber_ra,mean_fiber_dec,10.6847,41.269,8.6)='t'")
for i in range(8):
    try: D = tap.search(q, maxrec=100000).to_table().to_pandas(); break
    except Exception as e: print("retry", i, str(e)[:80], flush=True); time.sleep(30)
D.to_csv(R / "census_desi_all.csv", index=False)
D["v"] = D.z * 299792.458; D["verr"] = D.zerr * 299792.458
C = pd.read_csv(R / "census_xmatch.csv")
K = pd.read_csv(R / "census_candidates_clean.csv")[["field", "src", "mw_star", "proj_kpc"]]
C = C.drop(columns=[c for c in ("mw_star", "proj_kpc") if c in C]).merge(K, on=["field", "src"], how="left")
C["final"] = C.clean & ~C.mw_star.astype(str).str.lower().eq("true")
cc = SkyCoord(C.ra.values * u.deg, C.dec.values * u.deg); dc = SkyCoord(D.ra.values * u.deg, D.dec.values * u.deg)
idx, sep, _ = cc.match_to_catalog_sky(dc); ok = sep.arcsec < 1.5
M = pd.concat([C[ok].reset_index(drop=True), D.iloc[idx[ok]].reset_index(drop=True).add_prefix("desi_")], axis=1)
M["desi_sep"] = sep.arcsec[ok]
M.to_csv(R / "census_desi_match.csv", index=False)
lines = [f"DESI DR1 spectra within 8.6 deg: {len(D)} ({D.spectype.value_counts().to_dict()})",
         f"census candidates with a DESI spectrum within 1.5\": {len(M)} (final sample: {int(M.final.sum())})"]
cols = ["kind", "final", "ra", "dec", "w1", "period_d", "proj_kpc", "desi_spectype", "desi_subtype", "desi_v", "desi_verr",
        "desi_zwarn", "desi_deltachi2", "desi_program", "desi_sep"]
lines.append(M[cols].round(3).to_string(index=False))
S = D[(D.spectype.str.strip() == "STAR") & (D.zwarn == 0)]
lines.append(f"All DESI good stars in area: {len(S)}; v < -150 km/s: {(S.v < -150).sum()}, -150..-50: {S.v.between(-150, -50).sum()}, > -50: {(S.v > -50).sum()}")
(R / "census_desi.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
