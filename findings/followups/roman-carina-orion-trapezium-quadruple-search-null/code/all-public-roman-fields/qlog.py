"""Logged, read-only catalogue queries (TAP over HTTPS with `requests`).

Every call saves the raw response under work/trapezium/queries/ and appends one record to
work/trapezium/queries/QUERY_LOG.jsonl (UTC time, service, exact query text or URL, row count,
output file, HTTP status).  00_render_query_log.py turns the JSONL into QUERY_LOG.md.

Inputs : none (imported by the numbered scripts).
Outputs: work/trapezium/queries/<tag>.csv|.vot|.json|.html and QUERY_LOG.jsonl
Run    : not run directly.

No identifying information is sent: a generic User-Agent, no account, no key, no uploads other than
ADQL text (and, for TAP uploads, tables of public Gaia source positions).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import io, json, time, datetime, re
import requests

ROOT = "the project root"
QDIR = os.path.join(ROOT, "work/trapezium/queries")
LOG = os.path.join(QDIR, "QUERY_LOG.jsonl")
UA = {"User-Agent": "astro-research-script/1.0"}

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap"
SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap"   # CDS Strasbourg host answered "Page unavailable" (HTTP 404) on 2026-12-11; this is the CfA mirror of SIMBAD
SIMBAD_TAP_CDS = "https://simbad.cds.unistra.fr/simbad/sim-tap"

os.makedirs(QDIR, exist_ok=True)


def _utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _log(rec):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


def _nrows_csv(text):
    lines = [l for l in text.splitlines() if l.strip()]
    return max(len(lines) - 1, 0)


def tap_sync(service, adql, tag, fmt="csv", maxrec=None, timeout=600, force=False):
    """Synchronous TAP query.  Returns path of the saved response (CSV by default)."""
    out = os.path.join(QDIR, tag + "." + fmt)
    if os.path.exists(out) and not force:
        return out
    data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": adql}
    if maxrec is not None:
        data["MAXREC"] = str(maxrec)
    t = _utc()
    for attempt in range(4):
        try:
            r = requests.post(service + "/sync", data=data, headers=UA, timeout=timeout)
            break
        except Exception as e:
            err = repr(e)
            if attempt == 3:
                _log(dict(utc=t, service=service + "/sync", query=adql, tag=tag, status="EXCEPTION", error=err, rows=None, file=None))
                raise
            time.sleep(5 * (attempt + 1))
    text = r.text
    ok = r.status_code == 200 and "<INFO name=\"QUERY_STATUS\" value=\"ERROR\"" not in text[:5000]
    if ok:
        with open(out, "w") as f:
            f.write(text)
    else:
        with open(out + ".error", "w") as f:
            f.write(text)
    _log(dict(utc=t, service=service + "/sync", query=adql, tag=tag, status=r.status_code, ok=ok,
              rows=_nrows_csv(text) if (ok and fmt == "csv") else None, file=os.path.relpath(out if ok else out + ".error", ROOT)))
    if not ok:
        raise RuntimeError("TAP error %s for %s: %s" % (r.status_code, tag, text[:600]))
    return out


def tap_async(service, adql, tag, fmt="csv", timeout=3600, force=False, poll=5, maxrec=None):
    """Asynchronous TAP job (anonymous).  Returns path of the saved result."""
    out = os.path.join(QDIR, tag + "." + fmt)
    if os.path.exists(out) and not force:
        return out
    t = _utc()
    form = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "PHASE": "RUN", "QUERY": adql}
    if maxrec is not None:
        form["MAXREC"] = str(maxrec)
    r = requests.post(service + "/async", data=form, headers=UA, timeout=120, allow_redirects=False)
    job = r.headers.get("Location")
    if job is None:
        r2 = requests.post(service + "/async", data=form, headers=UA, timeout=120)
        job = r2.url
    job = job.replace("http://", "https://")
    if not re.search(r"/async/[^/]+$", job):          # the service did not create a job (for example HTTP 503)
        _log(dict(utc=t, service=service + "/async", query=adql, tag=tag, status="NO JOB (HTTP %s)" % r.status_code, ok=False, rows=None, file=None))
        raise RuntimeError("async TAP: no job created (HTTP %s)" % r.status_code)
    t0 = time.time(); phase = "?"; bad = 0
    while time.time() - t0 < timeout:
        try:
            phase = requests.get(job + "/phase", headers=UA, timeout=60).text.strip()
        except Exception:
            phase = "?"
        if phase in ("COMPLETED", "ERROR", "ABORTED"):
            break
        bad = bad + 1 if phase not in ("PENDING", "QUEUED", "EXECUTING", "HELD", "SUSPENDED", "UNKNOWN") else 0
        if bad > 30:
            phase = "NO PHASE"; break
        time.sleep(poll)
    if phase != "COMPLETED":
        msg = requests.get(job + "/error", headers=UA, timeout=60).text[-300:] if phase in ("ERROR", "ABORTED") else ""
        _log(dict(utc=t, service=service + "/async", query=adql, tag=tag, status=phase, ok=False, rows=None, file=None, error=msg))
        raise RuntimeError("async TAP job %s ended in phase %s %s" % (job, phase, msg))
    res = requests.get(job + "/results/result", headers=UA, timeout=timeout, stream=True)
    n = 0
    with open(out + ".part", "wb") as f:
        for ch in res.iter_content(1 << 20):
            f.write(ch); n += ch.count(b"\n")
    os.replace(out + ".part", out)
    _log(dict(utc=t, service=service + "/async", query=adql, tag=tag, status="COMPLETED", ok=True,
              rows=(n - 1) if fmt == "csv" else None, file=os.path.relpath(out, ROOT), job=re.sub(r".*/", "", job)))
    return out


def tap_upload_sync(service, adql, tag, upload_name, upload_votable_bytes, fmt="csv", timeout=900, force=False, note=""):
    """Synchronous TAP query with one uploaded VOTable (TAP_UPLOAD.<upload_name>)."""
    out = os.path.join(QDIR, tag + "." + fmt)
    if os.path.exists(out) and not force:
        return out
    t = _utc()
    data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": adql, "UPLOAD": "%s,param:upl" % upload_name}
    r = requests.post(service + "/sync", data=data, files={"upl": ("upl.vot", upload_votable_bytes, "application/x-votable+xml")},
                      headers=UA, timeout=timeout)
    text = r.text
    ok = r.status_code == 200 and "QUERY_STATUS\" value=\"ERROR\"" not in text[:5000]
    with open(out if ok else out + ".error", "w") as f:
        f.write(text)
    _log(dict(utc=t, service=service + "/sync (with TAP upload: %s)" % note, query=adql, tag=tag, status=r.status_code, ok=ok,
              rows=_nrows_csv(text) if (ok and fmt == "csv") else None, file=os.path.relpath(out if ok else out + ".error", ROOT)))
    if not ok:
        raise RuntimeError("TAP upload error %s for %s: %s" % (r.status_code, tag, text[:600]))
    return out


def http_get(url, tag, ext, params=None, timeout=300, force=False, binary=False, count=None):
    """Plain GET; saved verbatim.  `count` may be a function text->row count."""
    out = os.path.join(QDIR, tag + "." + ext)
    if os.path.exists(out) and not force:
        return out
    t = _utc()
    r = requests.get(url, params=params, headers=UA, timeout=timeout)
    with open(out, "wb") as f:
        f.write(r.content)
    rows = None
    if count is not None:
        try:
            rows = count(r.text)
        except Exception:
            rows = None
    _log(dict(utc=t, service=url.split("/")[2], query=r.url, tag=tag, status=r.status_code, ok=r.status_code == 200, rows=rows,
              file=os.path.relpath(out, ROOT)))
    return out


def note(tag, text, **kw):
    """Record a non-query event (e.g. a manual download) in the log."""
    _log(dict(utc=_utc(), service="note", query=text, tag=tag, **kw))
