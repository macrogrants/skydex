"""Field C step 9: UKIRT Hemisphere Survey DR3 J-band sources (position, per-source epoch, J magnitude, class) over the
footprint, from the public TAP service of the WFCAM Science Archive (Edinburgh), in 0.4-degree cells, 4 requests at a
time, best-covered cells first, resumable. Third-epoch test T2 of rules A11.
usage: 46_fetch_uhs.py [nthreads=4]     out: work/pm/kepler1087/uhs/cell_<n>.parquet, uhs_cells.csv, uhs_fetch.log"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import io, time, requests
from concurrent.futures import ThreadPoolExecutor
OUT = W + "/kepler1087"; os.makedirs(OUT + "/uhs", exist_ok=True)
nth = min(4, int(sys.argv[1])) if len(sys.argv) > 1 else 4
URL = "http://tap.roe.ac.uk/wsa/sync"; STEP = 0.4
F = pd.read_csv(OUT + "/footprint_det.csv"); fra = F[["ra1", "ra2", "ra3", "ra4"]].mean(1).values; fdec = F[["dec1", "dec2", "dec3", "dec4"]].mean(1).values
cells = []
for d0 in np.arange(36.0, 53.0, STEP):
    w = STEP / np.cos(np.radians(d0 + STEP / 2)); inband = np.abs(fdec - (d0 + STEP / 2)) < STEP / 2 + 0.1
    for a0 in np.arange(279.0, 303.5, w):
        n = int((inband & (fra > a0 - 0.1 / np.cos(np.radians(d0))) & (fra < a0 + w + 0.1 / np.cos(np.radians(d0)))).sum())
        if n: cells.append((len(cells), round(a0, 5), round(a0 + w, 5), round(d0, 5), round(d0 + STEP, 5), n))
C = pd.DataFrame(cells, columns=["cell", "ra_lo", "ra_hi", "dec_lo", "dec_hi", "ndet"]); C.to_csv(OUT + "/uhs_cells.csv", index=False)
Q = ("SELECT sourceID,ra,dec,epoch,jAperMag3,jAperMag3Err,mergedClass,pStar,jEll,jppErrBits,priOrSec,frameSetID FROM UHSDR3.uhsSource "
     "WHERE dec BETWEEN %.5f AND %.5f AND ra BETWEEN %.5f AND %.5f")
def one(r):
    dest = "%s/uhs/cell_%04d.parquet" % (OUT, r.cell)
    if os.path.exists(dest): return None
    err = None
    for a in range(3):
        t0 = time.time()
        try:
            q = requests.post(URL, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": Q % (r.dec_lo, r.dec_hi, r.ra_lo, r.ra_hi)}, headers=UA, timeout=600)
            if q.status_code != 200 or not q.text.startswith("sourceID"): err = "HTTP %d %s" % (q.status_code, q.text[:60].replace("\n", " ")); continue
            d = pd.read_csv(io.StringIO(q.text)); d.to_parquet(dest + ".part", compression="zstd"); os.replace(dest + ".part", dest)
            return "%d %d rows %.0f s" % (r.cell, len(d), time.time() - t0)
        except Exception as e: err = repr(e)[:150]
    return "%d FAILED %s" % (r.cell, err)
log = open(OUT + "/uhs_fetch.log", "a")
with ThreadPoolExecutor(nth) as ex:
    for m in ex.map(one, [r for _, r in C.sort_values("ndet", ascending=False).iterrows()]):
        if m: log.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + m + "\n"); log.flush()
log.write("done\n")
