# Primaries for the blind-recovery test: every Gaia DR3 star passing the primary cuts (6.6667 < parallax <= 10 mas, S/N > 10,
# PM > 80 mas/yr, 5/6-parameter solution) within 300 arcsec of a published companion in raw/truth_ext.csv. The pipeline is
# not told which star is the host. usage: 01d_truth_primaries.py
import sys, numpy as np; sys.path.insert(0, "code")
from tap import tap_async, votable_bytes
from astropy.table import Table, unique
t = Table.read("raw/truth_ext.csv")
up = Table({"tid": np.arange(len(t)), "ra": np.array(t["ra"], float), "dec": np.array(t["dec"], float)})
q = """SELECT u.tid, g.source_id, g.ra, g.dec, g.parallax, g.parallax_over_error, g.pmra, g.pmdec, g.pm, g.phot_g_mean_mag
FROM gaia_dr3_source g, TAP_UPLOAD.tr u WHERE CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',u.ra,u.dec,0.0834))=1
AND g.parallax > 6.6667 AND g.parallax <= 10 AND g.parallax_over_error > 10 AND g.pm > 80 AND g.astrometric_params_solved > 3"""
r = tap_async("https://irsa.ipac.caltech.edu/TAP", q, uploads={"tr": votable_bytes(up)}, fmt="csv", maxrec=1000000)
print("rows", len(r), "truth entries with at least one qualifying star", len(set(r["tid"])))
r = unique(r, keys="source_id")
o = Table({"pid": np.array(r["source_id"], dtype="int64"), "ra": r["ra"], "dec": r["dec"], "plx": r["parallax"], "pmra": r["pmra"], "pmdec": r["pmdec"], "gmag": r["phot_g_mean_mag"]})
o["rad_deg"] = np.minimum(10000.0 * o["plx"] / 1000.0, 300.0) / 3600.0
o.write("raw/prim_truth150ext.fits", overwrite=True); print("primaries", len(o))
