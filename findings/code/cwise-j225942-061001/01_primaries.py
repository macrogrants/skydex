# Gaia DR3 primaries within 100 pc, pm > 80 mas/yr (Gaia DR3 gaia_source as served by IRSA TAP; the ESA archive timed out on 2026-12-09).
# Queried in parallax slices and checked against COUNT(*) to guard against silent row caps.
import sys; sys.path.insert(0,"code")
from tap import tap_async
from astropy.table import vstack
B="https://irsa.ipac.caltech.edu/TAP"
W = """FROM gaia_dr3_source WHERE parallax > {lo} AND parallax <= {hi} AND parallax_over_error > 10
AND pm > 80 AND astrometric_params_solved > 3"""
C = """source_id, ra, dec, parallax, parallax_error, pmra, pmdec, pmra_error, pmdec_error, ruwe,
phot_g_mean_mag, bp_rp, phot_bp_mean_mag, phot_rp_mean_mag, ref_epoch"""
edges = [10,10.5,11,11.5,12,12.5,13,14,15,16,17,18,20,22,25,30,40,1000]
out=[]
for lo,hi in zip(edges[:-1],edges[1:]):
    w = W.format(lo=lo,hi=hi)
    n = int(tap_async(B,"SELECT COUNT(*) AS n "+w)["n"][0])
    r = tap_async(B,"SELECT "+C+" "+w)
    print(lo,hi,n,len(r),flush=True)
    assert len(r)==n, "row cap hit"
    out.append(r)
t = vstack(out); print("total",len(t)); t.write("raw/primaries_gaiadr3.fits", overwrite=True)
