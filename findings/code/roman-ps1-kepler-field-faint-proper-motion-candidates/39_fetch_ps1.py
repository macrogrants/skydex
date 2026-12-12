"""Field C step 2: first-epoch catalogue. Pan-STARRS1 DR2 mean objects (positions, mean epochs, grizy mean PSF and Kron
magnitudes) from the public MAST catalogue service, one 0.5-degree cone per row of cones.csv, 4 requests at a time, resumable.
usage: 39_fetch_ps1.py [nthreads=4]      out: work/pm/kepler1087/ps1/cone_<n>.parquet, ps1_fetch.log
Control of the query path is in 42 (Gaia stars moved to the PS1 epoch must be found at the PS1 positions)."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, time, requests
from concurrent.futures import ThreadPoolExecutor
OUT = W + "/kepler1087"; os.makedirs(OUT + "/ps1", exist_ok=True)
nth = min(4, int(sys.argv[1])) if len(sys.argv) > 1 else 4
COLS = ("objID,raMean,decMean,raMeanErr,decMeanErr,epochMean,nDetections,ng,nr,ni,nz,ny,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag,"
        "gMeanPSFMagErr,rMeanPSFMagErr,iMeanPSFMagErr,zMeanPSFMagErr,yMeanPSFMagErr,rMeanKronMag,iMeanKronMag,zMeanKronMag,qualityFlag,objInfoFlag")
URL = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv"
PAGE = 1000000
C = pd.read_csv(OUT + "/cones.csv").sort_values("ncov_arcmin2", ascending=False)   # best-covered cones first
def one(r):
    dest = "%s/ps1/cone_%03d.parquet" % (OUT, r.cone)
    if os.path.exists(dest): return None
    par = {"ra": "%.5f" % r.ra, "dec": "%.5f" % r.dec, "radius": "%.3f" % (r.radius + 0.005), "nDetections.gte": "5", "columns": "[" + COLS + "]", "pagesize": str(PAGE)}
    err = None
    for a in range(4):
        t0 = time.time()
        try:
            q = requests.get(URL, params=par, headers=UA, timeout=900)
            if q.status_code != 200: err = "HTTP %d" % q.status_code; continue
            d = pd.read_csv(io.StringIO(q.text))
            if len(d) >= PAGE: err = "page limit reached"; break
            if list(d.columns)[:3] != ["objID", "raMean", "decMean"]: err = "bad header"; continue
            for c in d.columns:
                if d[c].dtype == np.float64 and c not in ("raMean", "decMean", "epochMean"): d[c] = d[c].astype(np.float32)
            d.to_parquet(dest + ".part", compression="zstd"); os.replace(dest + ".part", dest)
            return "%d %d rows %.0f s" % (r.cone, len(d), time.time() - t0)
        except Exception as e: err = repr(e)[:150]
    return "%d FAILED %s" % (r.cone, err)
log = open(OUT + "/ps1_fetch.log", "a")
with ThreadPoolExecutor(nth) as ex:
    for m in ex.map(one, [r for _, r in C.iterrows()]):
        if m: log.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + m + "\n"); log.flush()
log.write("done\n")
