"""Second cross-match round: DUSTiNGS II IRAC variables (Boyer+2015, J/ApJ/800/51 table3) and the INT
survey LPV candidates in M31 dSphs (Abdollahi+2026, J/ApJ/1000/69; LPVs = stars with light curves in table4).
Appends to results/census_xmatch.csv (columns dust_*, int_*) and results/census_xmatch.txt."""
from pathlib import Path
import numpy as np, pandas as pd, astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier
R = Path(__file__).resolve().parents[1] / "results"
C = pd.read_csv(R / "census_xmatch.csv")
K = pd.read_csv(R / "census_candidates_clean.csv")[["field", "src", "mw_star"]]
if "mw_star" not in C: C = C.merge(K, on=["field", "src"], how="left")
cc = SkyCoord(C.ra.values * u.deg, C.dec.values * u.deg)
V = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1)
D = V.get_catalogs("J/ApJ/800/51")["J/ApJ/800/51/table3"].to_pandas()
I = V.get_catalogs("J/ApJ/1000/69"); T3 = I["J/ApJ/1000/69/table3"].to_pandas(); T4 = I["J/ApJ/1000/69/table4"].to_pandas()
Gx = I["J/ApJ/1000/69/galaxies"].to_pandas()
lpv = T3.merge(T4[["Galaxy", "ID"]].drop_duplicates(), on=["Galaxy", "ID"])
def sky(df):
    try: return SkyCoord(df.RAJ2000.values.astype(float) * u.deg, df.DEJ2000.values.astype(float) * u.deg)
    except Exception: return SkyCoord(df.RAJ2000.astype(str).values, df.DEJ2000.astype(str).values, unit=(u.hourangle, u.deg))
lines = []
for name, df in (("dust", D), ("int", lpv)):
    k = sky(df); idx, sep, _ = cc.match_to_catalog_sky(k); ok = sep.arcsec < 3
    C[f"{name}_gal"] = np.where(ok, df.iloc[:, 0].astype(str).values[idx], "")
    C[f"{name}_sep"] = np.where(ok, sep.arcsec, np.nan)
    h = C[(C.kind == "halo") & C.clean & ~C.mw_star.astype(bool)]
    lines.append(f"{name}: catalogue {len(df)} rows; clean halo candidates matched <3\": {(h[f'{name}_gal'] != '').sum()} "
                 f"{h[h[f'{name}_gal'] != ''][f'{name}_gal'].value_counts().to_dict()}")
    # which catalogue galaxies fall in our footprint, and how many of our candidates lie within 10' of each
    gal = df.groupby(df.columns[0]).agg(ra=("RAJ2000", lambda s: np.median(sky(df.loc[s.index]).ra.deg)),
                                        dec=("DEJ2000", lambda s: np.median(sky(df.loc[s.index]).dec.deg)), n=("RAJ2000", "size"))
    hc = SkyCoord(h.ra.values * u.deg, h.dec.values * u.deg)
    for g, r in gal.iterrows():
        s = hc.separation(SkyCoord(r.ra * u.deg, r.dec * u.deg)).arcmin
        if (s < 30).any(): lines.append(f"   {g}: catalogue {int(r.n)} variables; our clean candidates within 10' {int((s < 10).sum())}, matched {int((h[f'{name}_gal'] == str(g)).sum())}")
C.to_csv(R / "census_xmatch.csv", index=False)
print("\n".join(lines))
with open(R / "census_xmatch.txt", "a") as f: f.write("\n".join(lines) + "\n")
