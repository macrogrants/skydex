"""Field C step 3: Gaia DR3 sources (all astrometric solution types, including two-parameter ones) for every cone of cones.csv,
from the IRSA copy (ESA archive as fallback), 4 requests at a time, resumable.
usage: 40_fetch_gaia.py [nthreads=4]     out: work/pm/kepler1087/gaia/cone_<n>.parquet, gaia_fetch.log"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import time
from concurrent.futures import ThreadPoolExecutor
OUT = W + "/kepler1087"; os.makedirs(OUT + "/gaia", exist_ok=True)
nth = min(4, int(sys.argv[1])) if len(sys.argv) > 1 else 4
Q = ("SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,bp_rp,ruwe,"
     "astrometric_params_solved,astrometric_excess_noise,ipd_frac_multi_peak,duplicated_source FROM %s WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.5f,%.5f,%.3f))")
C = pd.read_csv(OUT + "/cones.csv")
def one(r):
    dest = "%s/gaia/cone_%03d.parquet" % (OUT, r.cone)
    if os.path.exists(dest): return None
    err = None
    for url, tab in ((IRSA, "gaia_dr3_source"), (IRSA, "gaia_dr3_source"), (GAIA, "gaiadr3.gaia_source")):
        t0 = time.time()
        try:
            d = tap_sync(url, Q % (tab, r.ra, r.dec, r.radius + 0.005), "gaia cone %d" % r.cone, tries=1, timeout=600)
            if "source_id" not in d.columns: err = "bad header"; continue
            d.to_parquet(dest + ".part", compression="zstd"); os.replace(dest + ".part", dest)
            return "%d %d rows %.0f s %s" % (r.cone, len(d), time.time() - t0, tab)
        except Exception as e: err = repr(e)[:150]
    return "%d FAILED %s" % (r.cone, err)
log = open(OUT + "/gaia_fetch.log", "a")
with ThreadPoolExecutor(nth) as ex:
    for m in ex.map(one, [r for _, r in C.iterrows()]):
        if m: log.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + m + "\n"); log.flush()
log.write("done\n")
