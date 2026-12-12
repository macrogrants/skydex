"""Print everything the local tables hold within a radius of a position: archival photometry at all epochs, Roman
master sources, SIMBAD and the known-object lists.  usage: lookup.py <field> <ra> <dec> [radius_arcsec]"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 80)
field = sys.argv[1]; ra, dec = float(sys.argv[2]), float(sys.argv[3]); rad = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
M = pd.read_parquet(os.path.join(W, "master", field + "_master.parquet"), filters=[("dec", ">", dec - rad / 3600), ("dec", "<", dec + rad / 3600)])
d = sph_sep_arcsec(M.ra.values, M.dec.values, ra, dec); M = M[d < rad].assign(sep=d[d < rad]).sort_values("sep")
fl = sorted(c[2:] for c in M.columns if c.startswith("f_f"))
out = M[["ra", "dec", "sep"]].copy()
for f in fl:
    out["AB_" + f] = ab(M["f_" + f].values.astype(float)).round(2); out["n_" + f] = M["nexp_" + f].values; out["sat_" + f] = M["sat_" + f].values
keep = np.zeros(len(M), bool)
for f in fl: keep |= np.nan_to_num(M["nexp_" + f].values) >= 2
print("Roman master sources (>=2 exposures in some filter):"); print(out[keep].round(6).to_string())
for s in arch.LOADERS:
    try: X = arch.load(field, s)
    except Exception: continue
    d = sph_sep_arcsec(X.ra.values, X.dec.values, ra, dec); k = d < rad
    if k.any():
        Y = X[k].assign(sep=d[k]).sort_values("sep").drop(columns=[c for c in X.columns if c.startswith(("org_", "bits_", "e_"))])
        for c in Y.columns:
            if c.startswith("mjd_"): Y[c] = (1858.879 + Y[c] / 365.25).round(2)
        print("==", s); print(Y.round(3).to_string())
for p in sorted(glob.glob(os.path.join(W, "known", field + "_*.parquet")) + glob.glob(os.path.join(W, "arch", field, "*.parquet"))):
    nm = os.path.basename(p)[:-8]
    if nm in arch.LOADERS or nm in ("gaia",): continue
    X = pd.read_parquet(p)
    rc = next((c for c in ("ra", "_RAJ2000", "RA_ICRS", "RAJ2000") if c in X), None); dc = next((c for c in ("dec", "_DEJ2000", "DE_ICRS", "DEJ2000") if c in X), None)
    if rc is None: continue
    d = sph_sep_arcsec(pd.to_numeric(X[rc], errors="coerce").values, pd.to_numeric(X[dc], errors="coerce").values, ra, dec); k = d < max(rad, 3.0)
    if k.any():
        print("==", nm); print(X[k].assign(sep=d[k].round(2)).dropna(axis=1, how="all").iloc[:, :45].to_string())
g = pd.read_parquet(os.path.join(W, "arch", field, "gaia.parquet")); d = sph_sep_arcsec(pd.to_numeric(g.RA_ICRS).values, pd.to_numeric(g.DE_ICRS).values, ra, dec)
if (d < rad).any(): print("== gaia"); print(g[d < rad].assign(sep=d[d < rad].round(2)).to_string())
