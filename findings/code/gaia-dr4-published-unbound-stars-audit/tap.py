"""Thin Gaia archive TAP helper (sync for small, async for big)."""
import pyvo
from astropy.table import Table

URL = "https://gea.esac.esa.int/tap-server/tap"
_svc = None


def svc():
    global _svc
    if _svc is None:
        _svc = pyvo.dal.TAPService(URL)
    return _svc


def query(adql: str, async_: bool = True, maxrec: int = 3_000_000) -> Table:
    if async_:
        job = svc().submit_job(adql, maxrec=maxrec)
        job.run()
        import time
        t0 = time.time()
        while True:
            ph = job.phase
            if ph in ("COMPLETED", "ERROR", "ABORTED"):
                break
            if time.time() - t0 > 7200:
                raise TimeoutError(job.url)
            time.sleep(15)
        if ph != "COMPLETED":
            raise RuntimeError(f"{ph}: {job.url}: {getattr(job, 'errorsummary', None)}")
        t = job.fetch_result().to_table()
        try:
            job.delete()
        except Exception:
            pass
        return _clean(t)
    return _clean(svc().search(adql, maxrec=maxrec).to_table())


def _clean(t):
    import numpy as np
    for c in t.colnames:
        if t[c].dtype == object:
            t[c] = np.array([("" if v is None or v is np.ma.masked else str(v)) for v in t[c]], dtype="U32")
    return t
