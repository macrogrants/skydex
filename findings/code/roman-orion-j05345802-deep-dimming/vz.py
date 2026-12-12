"""VizieR ASU access (CfA mirror first, IDIA mirror second), every request logged to work/irvar/arch/query_log.jsonl.
Inputs: none (library). Outputs: raw TSV under work/irvar/arch/raw/.
"""
import os, sys, io, time, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import requests, pandas as pd

HOSTS = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.idia.ac.za/viz-bin/asu-tsv"]
RAW = os.path.join(W, "arch", "raw"); os.makedirs(RAW, exist_ok=True)
LOG = os.path.join(W, "arch", "query_log.jsonl")
_s = requests.Session(); _s.headers.update(UA)


def log(rec):
    rec["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


def parse(text):
    """asu-tsv -> list of (table name, DataFrame of str)."""
    out = []; name = None; header = None; rows = []; state = 0
    def flush():
        nonlocal header, rows
        if name is not None and header is not None:
            out.append((name, pd.DataFrame(rows, columns=header)))
        header = None; rows = []
    for line in text.split("\n"):
        if line.startswith("#"):
            if line.startswith("#Name:"):
                flush(); name = line.split(":", 1)[1].strip(); state = 0
            continue
        if not line.strip():
            if header is not None and state == 3:
                flush(); state = 0
            continue
        if name is None: continue
        if state == 0: header = line.split("\t"); state = 1
        elif state == 1: state = 2
        elif state == 2: state = 3
        else: rows.append((line.split("\t") + [""] * len(header))[:len(header)])
    flush()
    return out


def query(params, tag, force=False, timeout=900, host=None):
    """GET with params; cached by tag. Returns the response text."""
    p = os.path.join(RAW, tag + ".tsv")
    if os.path.exists(p) and not force:
        return open(p, encoding="utf8", errors="replace").read()
    last = None
    for h in ([host] if host else HOSTS):
        for a in range(3):
            try:
                r = _s.get(h, params=params, timeout=timeout)
                if r.status_code != 200: raise IOError("HTTP %d" % r.status_code)
                t = r.text
                if "#INFO\tError=" in t or "Content-Type: application/x-votable" in t[:400]:
                    i = t.find("#INFO\tError=")
                    raise IOError("VizieR error: " + t[max(i, 0):max(i, 0) + 300].replace("\n", " "))
                open(p, "w", encoding="utf8").write(t)
                n = sum(len(d) for _, d in parse(t))
                log(dict(tag=tag, url=r.url, status=200, bytes=len(t), rows=n))
                return t
            except Exception as e:
                last = e; log(dict(tag=tag, host=h, params=params, error=str(e)[:300])); time.sleep(3 * (a + 1))
    raise last


def box(source, ra0, ra1, dec0, dec1, tag, cols="**", extra=None, force=False, host=None):
    """All rows of a table inside an RA/Dec box (J2000 computed by VizieR)."""
    rc = (ra0 + ra1) / 2; dc = (dec0 + dec1) / 2
    w = (ra1 - ra0) * np.cos(np.radians(dc)) * 60.0; h = (dec1 - dec0) * 60.0
    params = {"-source": source, "-c": "%.6f %+.6f" % (rc, dc), "-c.bm": "%.3fx%.3f" % (w * 1.02, h * 1.0), "-out.max": "unlimited",
              "-out": cols, "-out.add": "_RAJ2000,_DEJ2000", "-c.eq": "J2000"}
    if extra: params.update(extra)
    t = query(params, tag, force=force, host=host)
    tabs = parse(t)
    return tabs


def cone(source, ra, dec, rad_arcsec, tag, cols="**", extra=None, force=False, host=None):
    params = {"-source": source, "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%.2f" % rad_arcsec, "-out.max": "unlimited",
              "-out": cols, "-out.add": "_r,_RAJ2000,_DEJ2000", "-c.eq": "J2000", "-sort": "_r"}
    if extra: params.update(extra)
    return parse(query(params, tag, force=force, host=host))


def num(df, cols=None):
    """Convert a column to numbers only if EVERY non-empty value is numeric (so flag strings such as 2MASS Cflg survive)."""
    d = df.copy()
    for c in (cols or d.columns):
        st = d[c].str.strip()
        v = pd.to_numeric(st, errors="coerce")
        nonempty = st != ""
        if nonempty.sum() > 0 and v[nonempty].notna().all():
            d[c] = v
        else:
            d[c] = st
    return d
