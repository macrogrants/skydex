"""Read-only catalogue queries for the white-dwarf infrared-excess search (VizieR TAP, SIMBAD TAP, Gaia TAP).
Every query is logged (UTC time, status, rows). A failed query is FAILED, never 'no match'.
No identifying information is sent (generic User-Agent, no contact fields, nothing uploaded)."""
import os
for _k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]: os.environ[_k] = "1"
import io, time, datetime, requests, pandas as pd
VIZ_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
HDR = {"User-Agent": "python-requests"}
LOG = "work/wd/queries.log"

def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def tap(url, adql, timeout=300, retries=2, maxrec=2000000, tag=""):
    last = "FAILED: unknown"; df = None
    for a in range(retries + 1):
        try:
            r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC=str(maxrec), QUERY=adql), headers=HDR, timeout=timeout)
            if r.status_code != 200: last = "FAILED: HTTP %d: %r" % (r.status_code, r.text[:200])
            elif r.text.lstrip().startswith("<"): last = "FAILED: non-CSV response: %r" % r.text[:200]
            else:
                df = pd.read_csv(io.StringIO(r.text)); last = "OK"; break
        except Exception as e: last = "FAILED: %r" % e
        time.sleep(3 * (a + 1))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as f: f.write("%s\t%s\t%s\t%s\t%s\n" % (now(), url.split("/")[2], tag, last if df is None else "OK rows=%d" % len(df), " ".join(adql.split())[:300]))
    return df, last
