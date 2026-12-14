"""Optional count verification from a local VizieR TABLEDATA response to QUERY."""
import sys
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

QUERY = ("https://vizier.cfa.harvard.edu/viz-bin/votable?-source=I%2F355%2Fgaiadr3"
         "&-out=Source%2CRA_ICRS%2CDE_ICRS%2CGmag%2CBP-RP%2CPlx%2Ce_Plx%2CpmRA"
         "%2CpmDE%2Ce_pmRA%2Ce_pmDE%2CRUWE&-c=117.63503971+-57.27988775"
         "&-c.rs=7200&-out.max=200000&-out.add=_r&Gmag=%3C15.5")


def count(path):
    table = ET.parse(path).find(".//{*}TABLE")
    names = [field.get("name") for field in table.findall("{*}FIELD")]
    rows = [[v.text for v in row] for row in table.findall(".//{*}TR")]
    cat = pd.DataFrame(rows, columns=names).apply(pd.to_numeric)
    assert len(cat) == cat.Source.nunique() == 18459
    field = cat[cat["_r"] > 180]  # arcsec
    subset = field[field.Gmag.between(12.5, 14.5)]
    pm = np.hypot(subset.pmRA + 64.04871, subset.pmDE - 29.567816)
    match = (pm <= 20) & ((subset.Plx - 5.949468).abs() <= 2)
    missing = pm.isna() | subset.Plx.isna()
    print("Field, brightness cut, matches, missing astrometry")
    print(len(field), len(subset), match.sum(), missing.sum())


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(QUERY)
    else:
        count(sys.argv[1])
