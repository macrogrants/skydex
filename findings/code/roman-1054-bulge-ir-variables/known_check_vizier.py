"""OGLE-IV and VVV RR Lyrae / eclipsing-binary checks added 2026-12-12 (VizieR, CfA mirror; needs astroquery, pandas).
Each catalogue is canaried first: the OGLE-IV eclipsing-binary catalogue must return the in-field OGLE-BLG-ECL-098452
(our star 4152); the two RR Lyrae catalogues must return their own first row. A failed canary logs 'error', never 'no-match'.
Also prints how many catalogue entries lie within 15' of the lead, because coverage near the Galactic Centre is thin.
Usage: python3 known_check_vizier.py   (prints rows in the known_check_log.csv format)"""
import datetime, pathlib
import pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

HERE = pathlib.Path(__file__).parent
SRV = "vizier.cfa.harvard.edu"
CATS = {"J/AcA/66/405": "OGLE-IV bulge ECL (VizieR J/AcA/66/405, CfA mirror)",
        "J/AcA/64/177": "OGLE-IV bulge RR Lyrae (VizieR J/AcA/64/177, CfA mirror)",
        "J/ApJ/863/79": "VVV Galactic-centre RRab (VizieR J/ApJ/863/79, CfA mirror)"}
c = pd.read_csv(HERE / "candidates.csv").set_index("star")
lead = SkyCoord(c.loc[15817, "ra"], c.loc[15817, "dec"], unit="deg")
for cat, label in CATS.items():
    V = Vizier(row_limit=-1, columns=["*", "_RAJ2000", "_DEJ2000"], vizier_server=SRV)
    if cat == "J/AcA/66/405":
        cra, cde, canary = c.loc[4152, "ra"], c.loc[4152, "dec"], "OGLE-BLG-ECL-098452"
    else:
        first = Vizier(row_limit=1, columns=["_RAJ2000", "_DEJ2000"], vizier_server=SRV).get_catalogs(cat)[0]
        cra, cde = float(first["_RAJ2000"][0]), float(first["_DEJ2000"][0]); canary = f"first catalogue row ({cra:.5f}, {cde:.5f})"
    ok = sum(len(t) for t in V.query_region(SkyCoord(cra, cde, unit="deg"), radius=2 * u.arcsec, catalog=cat)) > 0
    cover = sum(len(t) for t in V.query_region(lead, radius=15 * u.arcmin, catalog=cat))
    print(f"# {label}: canary returned {ok}; entries within 15' of the lead: {cover}")
    for s in c.index:
        n = sum(len(t) for t in V.query_region(SkyCoord(c.loc[s, "ra"], c.loc[s, "dec"], unit="deg"), radius=2 * u.arcsec, catalog=cat))
        st = "error" if not ok else ("match" if n else "no-match")
        print(f"{s},2.0,{label},{c.loc[s,'ra']},{c.loc[s,'dec']},{datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')},{canary},{st},{n} rows; canary returned: {ok}")
