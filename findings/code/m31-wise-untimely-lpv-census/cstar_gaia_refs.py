"""All Gaia DR3 LPVs flagged is_cstar (546,468), then those with an RVS velocity, |b|>15 and dec>-15 (DESI sky).
Output cache/cstar/gaia_cstar_rv.csv"""
import time, numpy as np, pyvo
from astropy.table import Table, vstack
g = pyvo.dal.TAPService("https://gea.esac.esa.int/tap-server/tap")
def run(q, uploads=None):
    for a in range(3):
        try:
            return g.run_sync(q, uploads=uploads, maxrec=2000000).to_table()
        except Exception as e:
            print("sync", str(e)[:80], flush=True); time.sleep(10)
    for a in range(0):
        try:
            job = g.submit_job(q, uploads=uploads, maxrec=2000000); job.run()
            for i in range(240):
                try: ph = job.phase
                except Exception: ph = "?"
                if ph in ("COMPLETED", "ERROR", "ABORTED"): break
                time.sleep(5)
            if ph == "COMPLETED": return job.fetch_result().to_table()
            print("job", ph, "retry", a, flush=True)
        except Exception as e:
            print("conn", str(e)[:80], "retry", a, flush=True)
        time.sleep(30)
    raise RuntimeError(q[:80])
import os
os.makedirs("cache/cstar/chunks", exist_ok=True)
edges = np.linspace(0, 6.92e18, 81).astype(np.int64)
out = []
for lo, hi in zip(edges[:-1], edges[1:]):
    fn = f"cache/cstar/chunks/{lo}.ecsv"
    if os.path.exists(fn): out.append(Table.read(fn)); continue
    try:
        ids = run(f"SELECT source_id FROM gaiadr3.vari_long_period_variable WHERE is_cstar='true' AND source_id >= {lo} AND source_id < {hi}")
        r = run("""SELECT s.source_id, s.ra, s.dec, s.l, s.b, s.phot_g_mean_mag, s.radial_velocity, s.radial_velocity_error, s.rv_nb_transits
                   FROM gaiadr3.gaia_source AS s JOIN TAP_UPLOAD.ids AS u ON s.source_id=u.source_id
                   WHERE s.radial_velocity IS NOT NULL AND s.dec > -15 AND ABS(s.b) > 15""", uploads={"ids": ids}) if len(ids) else ids[:0]
    except RuntimeError as e:
        print("SKIPPED chunk", lo, flush=True); open("cache/cstar/chunks/skipped.txt", "a").write(f"{lo} {hi}\n"); continue
    r.write(fn, overwrite=True); print(lo, len(ids), len(r), flush=True); out.append(r)
T = vstack([t for t in out if len(t) and "ra" in t.colnames]); T.write("cache/cstar/gaia_cstar_rv.csv", overwrite=True); print("total", len(T))
