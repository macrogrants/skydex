"""Channel A step 1b: list of distinct Roman imaging pointings and the regions used / excluded.
Input: release-wide visit index. Keeps exposure_type WFI_IMAGE with an imaging filter. One row per distinct
(wfi01 reference position rounded to 0.001 deg, roll rounded to 0.1 deg) with programs, filters, max exposure time, dates.
Region labels: LMC (within 6 deg of 80.5,-69.5), BULGE (program 1054 or |l|<12,|b|<6), PLANE (|b|<5), M13CORE (within
0.15 deg of 250.423,+36.461: applied per star later, pointing kept), ORION (within 3 deg of 83.8,-5.4), SMC (within 4 deg
of 13.2,-72.8), else CLEAN. Only CLEAN (+ M13 outside the core) is used for the main sample; ORION and SMC are kept
as separately-treated regions."""
import pandas as pd, numpy as np
from astropy.coordinates import SkyCoord; import astropy.units as u
d = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv")
d = d[(d.exposure_type == "WFI_IMAGE") & ~d.filt.isin(["grism", "prism"])].copy()
d["k"] = d.ra_ref.round(3).astype(str) + "_" + d.dec_ref.round(3).astype(str) + "_" + d.roll_ref.round(1).astype(str)
g = d.groupby("k").agg(ra1=("ra_ref", "median"), dec1=("dec_ref", "median"), roll=("roll_ref", "median"), progs=("prog", lambda x: ",".join(map(str, sorted(set(x))))),
                       filts=("filt", lambda x: ",".join(sorted(set(x)))), nvis=("exp", "size"), exptime_max=("exptime", "max"), mjd_min=("mjd_mid", "min"), mjd_max=("mjd_mid", "max"), exp_example=("exp", "first"), filt_example=("filt", "first"), prog_example=("prog", "first")).reset_index(drop=True)
c = SkyCoord(g.ra1.values * u.deg, g.dec1.values * u.deg); gl = c.galactic; g["l"] = gl.l.deg; g["b"] = gl.b.deg
def sep(ra, dec): return c.separation(SkyCoord(ra * u.deg, dec * u.deg)).deg
lab = np.array(["CLEAN"] * len(g), dtype=object)
lab[np.abs(g.b) < 5] = "PLANE"
lw = (g.l + 180) % 360 - 180; lab[(np.abs(lw) < 12) & (np.abs(g.b) < 6)] = "BULGE"; lab[g.progs.str.contains("1054")] = "BULGE"
lab[sep(80.5, -69.5) < 6] = "LMC"; lab[sep(13.2, -72.8) < 4] = "SMC"; lab[sep(83.8, -5.4) < 3] = "ORION"
g["region"] = lab; g.to_csv("work/dyson/chanA/pointings.csv", index=False)
print(len(d), "imaging visit rows ->", len(g), "distinct pointings"); print(g.region.value_counts())
print(g.groupby("region").apply(lambda x: pd.Series(dict(n=len(x), progs=",".join(sorted(set(",".join(x.progs).split(","))))))).to_string())
