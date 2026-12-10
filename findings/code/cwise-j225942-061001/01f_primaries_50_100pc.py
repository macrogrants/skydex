# Gaia DR3 primaries in the 50-100 pc shell (10 < parallax <= 20 mas), parallax S/N > 10, total PM > 80 mas/yr, 5/6-parameter solution,
# from the IRSA TAP mirror in parallax slices with a COUNT(*) check. White dwarfs already searched are removed.
# Sorted by descending total proper motion and written in blocks of BLOCK primaries.
import sys, numpy as np; sys.path.insert(0, "code")
from tap import tap_async
from astropy.table import Table, vstack
B = "https://irsa.ipac.caltech.edu/TAP"
W = "FROM gaia_dr3_source WHERE parallax > {lo} AND parallax <= {hi} AND parallax_over_error > 10 AND pm > 80 AND astrometric_params_solved > 3"
C = "source_id, ra, dec, parallax, pmra, pmdec, ruwe, phot_g_mean_mag, bp_rp"
edges = [10, 10.5, 11, 11.5, 12, 12.5, 13, 14, 15, 16, 17, 18, 20]; out = []
for lo, hi in zip(edges[:-1], edges[1:]):
    w = W.format(lo=lo, hi=hi); n = int(tap_async(B, "SELECT COUNT(*) AS n " + w)["n"][0]); r = tap_async(B, "SELECT " + C + " " + w, maxrec=5000000)
    print(lo, hi, n, len(r), flush=True); assert len(r) == n, "row cap hit"; out.append(r)
t = vstack(out); wd = Table.read("raw/prim_wd.fits")
keep = ~np.isin(np.array(t["source_id"], dtype="int64"), np.array(wd["pid"], dtype="int64")); print("total", len(t), "already searched as white dwarfs", int((~keep).sum()))
t = t[keep]; t = t[np.argsort(-np.hypot(t["pmra"], t["pmdec"]))]
o = Table({"pid": np.array(t["source_id"], dtype="int64"), "ra": np.array(t["ra"], float), "dec": np.array(t["dec"], float), "plx": np.array(t["parallax"], float),
           "pmra": np.array(t["pmra"], float), "pmdec": np.array(t["pmdec"], float), "gmag": np.array(t["phot_g_mean_mag"], float)})
o["rad_deg"] = np.minimum(10000.0 * o["plx"] / 1000.0, 300.0) / 3600.0
o.write("raw/prim_100pc.fits", overwrite=True); BLOCK = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
for k, i in enumerate(range(0, len(o), BLOCK)): o[i:i + BLOCK].write(f"raw/prim_100pc_b{k:02d}.fits", overwrite=True)
print("primaries", len(o), "blocks", k + 1, "median radius arcsec", float(np.median(o["rad_deg"]) * 3600))
