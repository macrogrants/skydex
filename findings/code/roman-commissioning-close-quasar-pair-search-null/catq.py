"""Read-only catalogue queries (VizieR ASU through mirrors, HEASARC / IRSA / Gaia TAP). Every call is logged to
work/qsopair/queries.log with date, host, table, cone, HTTP status and row count. No identifying details are sent."""
import os, sys, io, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd

VIZ = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
if os.environ.get("VIZ_FIRST") == "idia":
    VIZ = [VIZ[1], VIZ[0], VIZ[2]]
LOG = os.path.join(WORK, "queries.log")


def now():
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def log(*a):
    with open(LOG, "a") as f:
        f.write("\t".join(str(x) for x in (now(),) + a) + "\n")


def parse_tsv(txt):
    """Parse a VizieR asu-tsv answer holding one table into a DataFrame of strings converted to numbers where possible."""
    lines = [l for l in txt.split("\n") if l and not l.startswith("#")]
    if len(lines) < 3:
        return pd.DataFrame()
    hdr = lines[0].split("\t")
    body = [l.split("\t") for l in lines[3:]]
    body = [b for b in body if len(b) == len(hdr)]
    d = pd.DataFrame(body, columns=hdr)
    for c in d.columns:
        s = d[c].str.strip()
        v = pd.to_numeric(s.replace("", np.nan), errors="coerce")
        if v.notna().sum() >= 0.98 * (s != "").sum() and (s != "").sum() > 0 and c not in ("Source", "DR3Name", "Name", "recno"):
            d[c] = v
        else:
            d[c] = s
    return d


def vizier(table, ra=None, dec=None, rad_deg=None, cols="**", extra="", maxrows=2000000, timeout=600):
    """Cone (or whole-table if ra is None) query of one VizieR table through the first mirror that answers."""
    q = "-source=%s&-out.max=%d&-out=%s" % (table, maxrows, cols)
    if ra is not None:
        q += "&-c=%.6f%+.6f&-c.rd=%.5f&-c.eq=J2000" % (ra, dec, rad_deg)
    if extra:
        q += "&" + extra
    err = None
    for host in VIZ:
        try:
            r = session().get(host + "?" + q, timeout=timeout)
            if r.status_code == 200 and "#" in r.text[:50]:
                d = parse_tsv(r.text)
                log(host.split("/")[2], table, "cone %s %s %s" % (ra, dec, rad_deg), r.status_code, len(d))
                return d
            err = "HTTP %d" % r.status_code
            log(host.split("/")[2], table, "cone %s %s %s" % (ra, dec, rad_deg), err, -1)
        except Exception as e:
            err = repr(e)[:100]
            log(host.split("/")[2], table, "cone %s %s %s" % (ra, dec, rad_deg), err, -1)
    raise IOError("VizieR %s failed: %s" % (table, err))


def tap(url, adql, fmt="csv", timeout=600):
    r = session().post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT=fmt, QUERY=adql), timeout=timeout)
    host = url.split("/")[2]
    if r.status_code != 200:
        log(host, adql[:150].replace("\n", " "), "HTTP %d" % r.status_code, -1)
        raise IOError("TAP %s HTTP %d: %s" % (host, r.status_code, r.text[:300]))
    try:
        d = pd.read_csv(io.StringIO(r.text))
    except Exception:
        d = pd.DataFrame()
    log(host, adql[:150].replace("\n", " "), 200, len(d))
    return d


HEASARC = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
NED = "https://ned.ipac.caltech.edu/tap/sync"
DATALAB = "https://datalab.noirlab.edu/tap/sync"
