#!/usr/bin/env python
"""Archive coverage check.

For each sky position, query public astronomical archives and report which actually hold
images or catalogue data there (dates, instruments, filters, exposure times / depths).
Nothing is inferred from survey footprints: every entry comes from a live query, and a failed
query is reported as FAILED, never as "no data". Every archive function is also run at a
control position where data certainly exist (positive control); a "none" result whose control
did not pass is reported as "none_unverified".

Statuses in summary.csv: found | none (queried, nothing there, control passed) | none_unverified
(nothing returned but the control failed) | none_partial (nothing returned and some sub-queries
failed) | failed (query error, timeout, blocked, service down) | n/a (archive cannot cover the
position or the query needs a time) | not_checked (needs an account or key; no query made).

usage:
    coverage.py --csv positions.csv --out DIR      # csv columns: id,ra,dec[,utc[,rate_arcsec_h,pa_deg]]
    coverage.py RA DEC [--utc 2026-12-08T02:54:00] [--id NAME] [--out DIR]
    coverage.py --list                             # list archive functions
    options: --only a,b,c  --skip a,b,c  --no-controls  --threads N (max 4)  --window DAYS
             --update (with --only: replace only those archives in existing outputs, to retry failed services)
             --rate ARCSEC_PER_H --pa DEG --observer HORIZONS_ID (moving candidates; with --utc)

Outputs in DIR: <id>_coverage.csv (every row found), summary.csv (position x archive),
queries.log (UTC time, method, URL, HTTP status, bytes, seconds; positive-control results).

All requests are anonymous, read-only, carry only the User-Agent "archive-coverage-check/1.0",
and contain no credentials or personal information.  Run from the project root (the Roman
bucket lookup reads data/index/keys.tsv).
"""
import argparse, csv, io, json, math, os, re, subprocess, sys, threading, time, traceback, warnings
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlencode, urlparse

import requests

warnings.simplefilter("ignore")
UA = "archive-coverage-check/1.0"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEYS_TSV = os.path.join(ROOT, "data", "index", "keys.tsv")
CACHE = os.path.join(ROOT, "work", "archives", "cache")
BUCKET = "https://stpubdata.s3.amazonaws.com/"

COLS = ["pos_id", "archive", "survey", "instrument", "date_utc", "mjd", "dt_days", "filter", "exptime_s",
        "depth_mag", "sep_arcsec", "ident", "url", "note"]


# ----------------------------------------------------------------------------- helpers
class ServiceError(Exception):
    pass


def mjd_to_iso(mjd):
    try:
        mjd = float(mjd)
    except (TypeError, ValueError):
        return ""
    if not (mjd == mjd) or mjd < 30000 or mjd > 90000:
        return ""
    t = (mjd - 40587.0) * 86400.0
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t))


def iso_to_mjd(s):
    if s is None or s == "":
        return None
    s = str(s).strip().replace(" ", "T").rstrip("Z")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2})(?::(\d{2}(?:\.\d*)?))?)?", s)
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hh = int(m.group(4) or 0); mm = int(m.group(5) or 0); ss = float(m.group(6) or 0)
    a = (14 - mo) // 12; yy = y + 4800 - a; m2 = mo + 12 * a - 3
    jdn = d + (153 * m2 + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    return jdn - 2400001 + (hh + mm / 60.0 + ss / 3600.0) / 24.0


def fnum(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(math.radians, (float(ra1), float(dec1), float(ra2), float(dec2)))
    s = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((a2 - a1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(s)))) * 3600.0


def gal_lb(ra, dec):
    """ICRS -> Galactic (deg)."""
    a, d = math.radians(ra), math.radians(dec)
    ag, dg, lcp = math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
    sb = math.sin(d) * math.sin(dg) + math.cos(d) * math.cos(dg) * math.cos(a - ag)
    b = math.asin(sb)
    y = math.cos(d) * math.sin(a - ag)
    x = math.sin(d) * math.cos(dg) - math.cos(d) * math.sin(dg) * math.cos(a - ag)
    l = (lcp - math.atan2(y, x)) % (2 * math.pi)
    return math.degrees(l), math.degrees(b)


def tan_xy(ra, dec, ra0, dec0):
    """Gnomonic projection: (xi east, eta north) in degrees about (ra0, dec0); None if > 90 deg away."""
    a, d, a0, d0 = map(math.radians, (ra, dec, ra0, dec0))
    c = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a - a0)
    if c <= 1e-6:
        return None
    xi = math.cos(d) * math.sin(a - a0) / c
    eta = (math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a - a0)) / c
    return math.degrees(xi), math.degrees(eta)


def offset_pos(ra, dec, dist_arcsec, pa_deg):
    """Position reached from (ra,dec) going dist along position angle pa (E of N)."""
    d = math.radians(dist_arcsec / 3600.0); pa = math.radians(pa_deg)
    a1, d1 = math.radians(ra), math.radians(dec)
    d2 = math.asin(math.sin(d1) * math.cos(d) + math.cos(d1) * math.sin(d) * math.cos(pa))
    a2 = a1 + math.atan2(math.sin(pa) * math.sin(d) * math.cos(d1), math.cos(d) - math.sin(d1) * math.sin(d2))
    return math.degrees(a2) % 360.0, math.degrees(d2)


def parse_sregion(s):
    """Parse an STC-S footprint string into a list of ('poly', [(ra,dec),...]) / ('circle', (ra,dec,r))."""
    out = []
    if not s:
        return out
    for kind, body in re.findall(r"(POLYGON|CIRCLE)\s*([^A-Zc-z]*(?:ICRS|FK5|J2000|GSC1)?[^A-Zc-z]*)", str(s).upper().replace(",", " ")):
        nums = [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", body)]
        if kind == "CIRCLE" and len(nums) >= 3:
            out.append(("circle", tuple(nums[:3])))
        elif kind == "POLYGON" and len(nums) >= 6:
            out.append(("poly", list(zip(nums[0::2], nums[1::2]))))
    return out


def in_sregion(ra, dec, s):
    """True/False if (ra,dec) is inside the footprint; None if the footprint cannot be parsed."""
    shapes = parse_sregion(s)
    if not shapes:
        return None
    for kind, g in shapes:
        if kind == "circle":
            if sep_arcsec(ra, dec, g[0], g[1]) <= g[2] * 3600.0:
                return True
        else:
            pts = [tan_xy(a, d, ra, dec) for a, d in g]
            if any(p is None for p in pts):
                continue
            inside = False
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
                if (y1 > 0) != (y2 > 0):
                    xint = x1 + (0 - y1) * (x2 - x1) / (y2 - y1)
                    if xint > 0:
                        inside = not inside
            if inside:
                return True
    return False


class Net:
    """HTTP with a descriptive User-Agent, retries, per-host pause, and a log of every request."""

    def __init__(self, logpath, pause=0.4):
        self.logpath = logpath
        self.pause = pause
        self.lock = threading.Lock()
        self.hostlocks = {}
        self.last = {}
        self.fails = {}   # consecutive network/5xx failures per host; after 3 the host is treated as down for this run
        self.tl = threading.local()
        os.makedirs(os.path.dirname(os.path.abspath(logpath)), exist_ok=True)
        self.log("# archive coverage check; UA=%s; started %s UTC" % (UA, time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())))
        self.log("# columns: utc | context | method | url [| query] | http_status | bytes | seconds | attempt")

    def log(self, line):
        with self.lock:
            with open(self.logpath, "a") as f:
                f.write(line.rstrip("\n") + "\n")

    def context(self, s):
        self.tl.ctx = s

    def request(self, method, url, params=None, data=None, json_body=None, timeout=120, retries=2, headers=None,
                ok_status=(200,), stream=False, quiet_body=False):
        host = urlparse(url).netloc
        with self.lock:
            # at most 2 concurrent requests per host (4 for the public S3 bucket, which is built for bulk reads)
            hl = self.hostlocks.setdefault(host, threading.BoundedSemaphore(4 if host.endswith("amazonaws.com") else 2))
        full = url + ("?" + urlencode(params) if params else "")
        payload = ""
        if data is not None and not quiet_body:
            if isinstance(data, dict) and "QUERY" in data:
                payload = "QUERY=" + str(data["QUERY"])
            else:
                payload = (data if isinstance(data, str) else "&".join("%s=%s" % kv for kv in data.items()))
        elif json_body is not None and not quiet_body:
            payload = json.dumps(json_body)
        payload = re.sub(r"\s+", " ", payload)[:900]
        h = {"User-Agent": UA}
        if headers:
            h.update(headers)
        err = None
        if self.fails.get(host, 0) >= 3:
            self.log(" | ".join([time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), getattr(self.tl, "ctx", "-"), method.upper(), full, "SKIPPED(host failed 3 consecutive requests earlier in this run)", "0", "0.0", "0"]))
            raise ServiceError("host %s marked down after 3 consecutive failed requests in this run" % host)
        for attempt in range(1, retries + 2):
            with hl:
                with self.lock:
                    wait = (0.05 if host.endswith("amazonaws.com") else self.pause) - (time.time() - self.last.get(host, 0))
                    self.last[host] = time.time() + max(0.0, wait)
                if wait > 0:
                    time.sleep(wait)
                t0 = time.time()
                status, nbytes, r = "ERR", 0, None
                try:
                    r = requests.request(method, url, params=params, data=data, json=json_body, headers=h, timeout=timeout, stream=stream)
                    status = r.status_code
                    nbytes = int(r.headers.get("Content-Length") or 0) if stream else len(r.content)
                except Exception as e:  # network-level failure
                    err = "%s: %s" % (type(e).__name__, re.sub(r"\s+", " ", str(e))[:200])
            self.log(" | ".join([time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), getattr(self.tl, "ctx", "-"), method.upper(), full]
                                + ([payload] if payload else []) + [str(status) if r is not None else "ERR(" + str(err) + ")",
                                                                    str(nbytes), "%.1f" % (time.time() - t0), str(attempt)]))
            if r is not None and status in ok_status:
                self.fails[host] = 0
                return r
            if r is None or status >= 500:
                self.fails[host] = self.fails.get(host, 0) + 1
            if r is not None:
                err = "HTTP %s: %s" % (status, re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", (r.text if not stream else "")[:600]))[:200])
                if status in (400, 401, 403, 404, 405, 422):
                    break  # not worth retrying
            if attempt <= retries:
                time.sleep(min(20, 3 * attempt))
        raise ServiceError(err or "request failed")

    def get(self, url, **kw):
        return self.request("GET", url, **kw)

    def post(self, url, **kw):
        return self.request("POST", url, **kw)


def parse_table(content):
    """Parse CSV/TSV or VOTable bytes into a list of dicts. Raises ServiceError on a TAP error document."""
    if isinstance(content, bytes):
        head = content[:6000].decode("utf-8", "replace")
    else:
        head = content[:6000]; content = content.encode("utf-8")
    hs = head.lstrip()
    if hs.startswith("<?xml") or hs.startswith("<VOTABLE") or hs.startswith("<!DOCTYPE") or hs.startswith("<html") or hs.startswith("<HTML"):
        if "<VOTABLE" not in head:
            raise ServiceError("non-table response: " + re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", head))[:200])
        m = re.search(r'QUERY_STATUS"\s+value="ERROR"\s*/?>(.*?)(</INFO>|$)', head, re.S)
        if m:
            raise ServiceError("TAP error: " + re.sub(r"\s+", " ", m.group(1))[:300])
        from astropy.io.votable import parse
        vot = parse(io.BytesIO(content), verify="ignore")
        for res in vot.resources:
            for info in res.infos:
                if info.name == "QUERY_STATUS" and str(info.value).upper() == "ERROR":
                    raise ServiceError("TAP error: " + re.sub(r"\s+", " ", str(info.content))[:300])
        try:
            tab = vot.get_first_table().to_table(use_names_over_ids=True)
        except Exception:
            return []
        rows = []
        for r in tab:
            d = {}
            for c in tab.colnames:
                v = r[c]
                try:
                    if hasattr(v, "mask") and v.mask is not False and bool(getattr(v, "mask", False)) is True:
                        v = ""
                except Exception:
                    pass
                if isinstance(v, bytes):
                    v = v.decode("utf-8", "replace")
                d[c] = v if isinstance(v, str) else (v.item() if hasattr(v, "item") and getattr(v, "shape", ()) == () else str(v))
                if d[c] is None or (isinstance(d[c], float) and d[c] != d[c]):
                    d[c] = ""
            rows.append(d)
        return rows
    text = content.decode("utf-8", "replace")
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]
    if not lines:
        return []
    delim = "\t" if lines[0].count("\t") > lines[0].count(",") else ("|" if lines[0].count("|") > lines[0].count(",") + 1 else ",")
    return [dict((k.strip(), (v or "").strip()) for k, v in row.items() if k is not None)
            for row in csv.DictReader(io.StringIO("\n".join(lines)), delimiter=delim)]


def tap(net, base, adql, fmt="csv", timeout=180, maxrec=None, retries=2):
    data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": re.sub(r"\s+", " ", adql).strip()}
    if maxrec:
        data["MAXREC"] = str(maxrec)
    r = net.post(base.rstrip("/") + "/sync", data=data, timeout=timeout, retries=retries)
    return parse_table(r.content)


def _st(rows, errs):
    """Status of a function made of several sub-queries: nothing found while some sub-queries failed is not 'none'."""
    return "found" if rows else ("none_partial" if errs else "none")


def R(status, rows=None, note="", error=""):
    return {"status": status, "rows": rows or [], "note": note, "error": error}


def row(survey="", instrument="", date="", mjd=None, filt="", exptime=None, depth=None, sep=None, ident="", url="", note=""):
    if mjd is None and date:
        mjd = iso_to_mjd(date)
    if not date and mjd is not None:
        date = mjd_to_iso(mjd)
    return {"survey": survey, "instrument": instrument, "date_utc": str(date)[:19], "mjd": ("%.5f" % mjd) if fnum(mjd) is not None and 30000 < float(mjd) < 90000 else "",
            "filter": filt, "exptime_s": ("%.1f" % float(exptime)) if fnum(exptime) is not None else "",
            "depth_mag": ("%.2f" % float(depth)) if fnum(depth) is not None else "",
            "sep_arcsec": ("%.2f" % float(sep)) if fnum(sep) is not None else "", "ident": str(ident), "url": str(url), "note": str(note)}


def ab_from_nmgy(f):
    f = fnum(f)
    return 22.5 - 2.5 * math.log10(f) if f and f > 0 else None


def ab_from_ujy(f):
    f = fnum(f)
    return 23.9 - 2.5 * math.log10(f) if f and f > 0 else None


class Pos:
    def __init__(self, pid, ra, dec, utc=None, rate=None, pa=None, window=3.0, observer="-211"):
        self.id = pid; self.ra = float(ra); self.dec = float(dec)
        # JPL Horizons id of the spacecraft the candidate was measured from (-211 = Roman); None/"" = Earth-based
        self.observer = observer if (observer and str(observer).lower() not in ("none", "earth", "500")) else None
        self.utc = utc or None
        self.mjd = iso_to_mjd(utc) if utc else None
        self.rate = fnum(rate); self.pa = fnum(pa)
        self.window = window
        # extra search radius (deg) to allow for motion inside the time window
        self.drift_deg = (self.rate * 24.0 * window / 3600.0) if self.rate else 0.0

    def predicted(self, mjd):
        """Linear-motion prediction (rough guide only) at mjd: (ra, dec, offset_arcsec)."""
        if self.rate is None or self.pa is None or self.mjd is None:
            return None
        off = self.rate * 24.0 * (mjd - self.mjd)
        ra, dec = offset_pos(self.ra, self.dec, abs(off), self.pa if off >= 0 else (self.pa + 180.0) % 360.0)
        return ra, dec, off


# ----------------------------------------------------------------------------- Roman public bucket
_roman_lock = threading.Lock()


def _roman_cache():
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "roman_projregions.json")
    if os.path.exists(p) and os.path.getmtime(p) >= os.path.getmtime(KEYS_TSV):
        return json.load(open(p))
    # one pass over the key list: one example association key per projection region
    regs = {}
    with open(KEYS_TSV) as f:
        for line in f:
            if "_asn.json" not in line:
                continue
            k = line.split("\t", 1)[0]
            m = re.search(r"_(\d{3}[pm]\d{2})x(\d+)y(\d+)_", k)
            if m and m.group(1) not in regs:
                regs[m.group(1)] = {"example": k}
    json.dump(regs, open(p, "w"))
    return regs


def _roman_calibrate(net, regs, name):
    """Fetch one association file of a projection region and derive (tangent point, centre-cell indices)."""
    g = regs[name]
    if "ra0" in g:
        return g
    j = net.get(BUCKET + g["example"], timeout=60).json()
    w = j["skycell_wcs_info"]
    m = re.search(r"x(\d+)y(\d+)$", w["name"])
    xi, yi = int(m.group(1)), int(m.group(2))
    stride = 4800.0  # 5000-pixel cells overlapping by 100 pixels on each side (checked against neighbouring cells)
    g.update(ra0=w["ra_projection_center"], dec0=w["dec_projection_center"], scale=w["pixel_scale"], nx=w["nx"], ny=w["ny"],
             stride=stride, x0=w["x0_projection"], y0=w["y0_projection"], xi=xi, yi=yi)
    # sanity: the cell centre must project to pixel (nx-1)/2
    xy = tan_xy(w["ra_center"], w["dec_center"], g["ra0"], g["dec0"])
    px = g["x0"] - xy[0] / g["scale"]; py = g["y0"] + xy[1] / g["scale"]
    g["check_px"] = [round(px - (w["nx"] - 1) / 2.0, 2), round(py - (w["ny"] - 1) / 2.0, 2)]
    json.dump(regs, open(os.path.join(CACHE, "roman_projregions.json"), "w"))
    return g


def _roman_cells(net, ra, dec, margin_pix=0):
    """Sky cells (names) whose 5000x5000 pixel area contains the position, for every nearby projection region."""
    with _roman_lock:
        regs = _roman_cache()
        cells = []
        for name in sorted(regs):
            ra_n = float(name[:3]); dec_n = float(name[4:6]) * (1 if name[3] == "p" else -1)
            if abs(dec_n - dec) > 6 or sep_arcsec(ra, dec, ra_n, max(-89.9, min(89.9, dec_n))) > 9 * 3600:
                continue
            g = _roman_calibrate(net, regs, name)
            xy = tan_xy(ra, dec, g["ra0"], g["dec0"])
            if xy is None:
                continue
            # Cell naming, checked against association files of both kinds present in the bucket: the cell holding the
            # tangent point is x50y50 and cells step by 4800 pixels (5000-pixel cells, 100-pixel overlap on each side).
            # Products made with the current sky-cell reference file (vparity=-1) have pixel x to the west and names
            # x<50+nx>y<50+ny>; products from the earlier file have pixel x to the east and the two indices swapped.
            # Candidates are made for every combination and each is verified later against the geometry written in its
            # own association file (_roman_cell_pixel), so a wrong guess here can only cost a lookup, not a false match.
            dy = xy[1] / g["scale"]; stride = 4800.0; half = (g["nx"] - 1) / 2.0
            for par in (-1, 1):
                dx = par * xy[0] / g["scale"]
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        n_x = round(dx / stride) + ox; n_y = round(dy / stride) + oy
                        px = half + dx - n_x * stride; py = half + dy - n_y * stride
                        if not (-margin_pix <= px <= g["nx"] - 1 + margin_pix and -margin_pix <= py <= g["ny"] - 1 + margin_pix):
                            continue
                        for cx, cy in ((50 + n_x, 50 + n_y), (50 + n_y, 50 + n_x)):
                            nm = "%sx%02dy%02d" % (name, cx, cy)
                            if cx >= 0 and cy >= 0 and nm not in [c[0] for c in cells]:
                                cells.append((nm, round(px, 1), round(py, 1)))
        return cells


def _roman_cell_pixel(w, ra, dec):
    """Pixel of (ra, dec) in a sky cell, from the cell's own skycell_wcs_info; None if it cannot be computed.
    The x parity is taken from the cell itself: its catalogued centre must land on pixel (nx-1)/2."""
    try:
        sc = w["pixel_scale"]; ra0 = w["ra_projection_center"]; dec0 = w["dec_projection_center"]
        c = tan_xy(w["ra_center"], w["dec_center"], ra0, dec0); t = tan_xy(ra, dec, ra0, dec0)
        mid = (w["nx"] - 1) / 2.0
        e_east = abs(w["x0_projection"] + c[0] / sc - mid); e_west = abs(w["x0_projection"] - c[0] / sc - mid)
        if abs(e_east - e_west) < 2.0:      # cell on the tangent meridian: parity not measurable, use the file's keyword
            par = -1 if w.get("vparity", 1) == -1 else 1
        else:
            par = 1 if e_east < e_west else -1
        if min(e_east, e_west) > 5.0 or abs(w["y0_projection"] + c[1] / sc - (w["ny"] - 1) / 2.0) > 5.0:
            return None
        return (w["x0_projection"] + par * t[0] / sc, w["y0_projection"] + t[1] / sc, w["nx"], w["ny"])
    except Exception:
        return None


def _roman_wcs_meta(net, key):
    """Read exposure start time, exposure time and detector footprint from a small *_wcs.asdf (cached)."""
    import asdf
    base = os.path.basename(key)
    for d in (os.path.join(ROOT, "data", "index", "wcs"), os.path.join(CACHE, "roman_wcs")):
        p = os.path.join(d, base)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            break
    else:
        os.makedirs(os.path.join(CACHE, "roman_wcs"), exist_ok=True)
        p = os.path.join(CACHE, "roman_wcs", base)
        r = net.get(BUCKET + key, timeout=120)
        with open(p + ".part", "wb") as f:
            f.write(r.content)
        os.replace(p + ".part", p)
    with asdf.open(p) as af:
        m = af["roman"]["meta"]
        return {"start": str(m["exposure"]["start_time"]), "exptime": float(m["exposure"]["effective_exposure_time"]),
                "s_region": str(m["wcsinfo"].get("s_region", "")), "filter": str(m["instrument"]["optical_element"])}


def _roman_fp(ra, dec, ra_ref, dec_ref, roll, sense):
    """Offset (deg) of a sky position from an exposure's reference point, rotated by the roll angle (either sense)."""
    xy = tan_xy(ra, dec, ra_ref, dec_ref)
    if xy is None:
        return None
    c, s_ = math.cos(math.radians(roll * sense)), math.sin(math.radians(roll * sense))
    return (xy[0] * c - xy[1] * s_, xy[0] * s_ + xy[1] * c)


def _roman_l2_only(net, pos, max_exp=150):
    """Exposures of visits that have NO L3 coadd at all (so the sky-cell route cannot see them), e.g. the newest visits.
    Needs the project's exposure index (data/index/exposures_<program>.csv: pointing and roll of every exposure). For
    each such exposure pointed within 1 deg, the detectors that can contain the position are picked from a focal-plane
    template (detector centres measured once from one exposure, both roll senses tried) and only their small
    *_wcs.asdf files are read; the footprint test decides."""
    import glob
    files = sorted(glob.glob(os.path.join(ROOT, "data", "index", "exposures_*.csv")))
    if not files:
        return [], "no exposure index (data/index/exposures_*.csv): exposures of visits without L3 coadds were NOT checked"
    near = []; progs = []
    for f in files:
        prog = re.search(r"exposures_(\d+)\.csv", f).group(1); progs.append(prog)
        for d in csv.DictReader(open(f)):
            try:
                e = (d["exp"], prog, d["filt"], float(d["mjd_mid"]), d["start"], float(d["exptime"]), float(d["ra_ref"]), float(d["dec_ref"]), float(d["roll_ref"]))
            except (KeyError, ValueError):
                continue
            if abs(e[7] - pos.dec) < 1.0 and sep_arcsec(pos.ra, pos.dec, e[6], e[7]) < 3600.0:
                near.append(e)
    note = "L2-only route covers programs with an exposure index (%s)" % ",".join(progs)
    if not near:
        return [], note
    # visits of those programs that do have L3 products
    args = ["grep", "-F"]
    for prog in sorted(set(e[1] for e in near)):
        args += ["-e", "/%s/L3/" % prog]
    out = subprocess.run(args + [KEYS_TSV], capture_output=True, text=True).stdout
    l3 = set(re.findall(r"/(\d+)/L3/r\d+_[a-z0-9]+_v(\d{14})_", out))
    out2 = subprocess.run(["grep", "-F"] + sum((["-e", "/%s/L2/" % p_] for p_ in sorted(set(e[1] for e in near))), []) + [KEYS_TSV], capture_output=True, text=True).stdout
    l2keys = set(k for k in (l.split("\t")[0] for l in out2.splitlines()) if k.endswith("_wcs.asdf"))
    cand = [e for e in near if (e[1], e[0][6:20]) not in l3]
    if not cand:
        return [], note + "; every visit pointed within 1 deg has L3 coadds"
    cand.sort(key=(lambda e: abs(e[3] - pos.mjd)) if pos.mjd is not None else (lambda e: -e[3]))
    skipped = max(0, len(cand) - max_exp); cand = cand[:max_exp]
    # focal-plane template from the first candidate: all 18 detectors
    e0 = cand[0]; tmpl = {}
    for det in range(1, 19):
        key = "roman/public/%s/L2/%s_wfi%02d_%s_wcs.asdf" % (e0[1], e0[0], det, e0[2].lower())
        if key not in l2keys:
            continue
        try:
            w = _roman_wcs_meta(net, key)
            poly = [x for k_, x in parse_sregion(w["s_region"]) if k_ == "poly"][0]
            cra = sum(v[0] for v in poly) / len(poly); cdec = sum(v[1] for v in poly) / len(poly)
            tmpl[det] = [_roman_fp(cra, cdec, e0[6], e0[7], e0[8], sense) for sense in (1, -1)]
        except Exception:
            continue
    if not tmpl:
        return [], note + "; detector template could not be read: L2-only exposures NOT checked"
    rows = []; nfetch = 0; nerr = 0
    for e in cand:
        dets = set()
        for i, sense in enumerate((1, -1)):
            uv = _roman_fp(pos.ra, pos.dec, e[6], e[7], e[8], sense)
            if uv is None:
                continue
            dets.update(det for det, c in tmpl.items() if c[i] and math.hypot(uv[0] - c[i][0], uv[1] - c[i][1]) < 0.13)
        for det in sorted(dets):
            key = "roman/public/%s/L2/%s_wfi%02d_%s_wcs.asdf" % (e[1], e[0], det, e[2].lower())
            if key not in l2keys:
                continue
            try:
                w = _roman_wcs_meta(net, key); nfetch += 1
            except Exception:
                nerr += 1; continue
            if in_sregion(pos.ra, pos.dec, w["s_region"]):
                rows.append(row("Roman L2 exposure (visit without L3 coadd)", "WFI wfi%02d" % det, date=w["start"], filt=w["filter"], exptime=w["exptime"],
                                ident="%s_wfi%02d" % (e[0], det), url=BUCKET + key.replace("_wcs.asdf", "_cal.asdf"), note="program %s; footprint contains the position" % e[1]))
    note += "; %d exposures of visits without L3 coadds pointed within 1 deg, %d tested (%d detector footprints read, %d unreadable), %d contain the position" % (
        len(cand) + skipped, len(cand), nfetch, nerr, len(rows))
    if skipped:
        note += "; %d further exposures NOT tested (cap)" % skipped
    return rows, note


def a_roman_bucket(net, pos, max_wcs=400):
    """Roman public bucket (stpubdata/roman/public): L3 sky-cell coadds covering the position, their member
    exposures, and (from the small per-detector *_wcs.asdf) which exposures really contain the position; plus
    exposures of visits that have no L3 coadd yet (found through the project's exposure index)."""
    res = _roman_l3(net, pos, max_wcs)
    if res["status"] == "failed":
        return res
    try:
        rows2, note2 = _roman_l2_only(net, pos)
    except Exception as e:
        rows2, note2 = [], "L2-only route failed (%s: %s): exposures of visits without L3 coadds NOT checked" % (type(e).__name__, str(e)[:120])
    rows = res["rows"] + rows2
    return R("found" if rows else "none", rows, note=(res.get("note", "") + " || " + note2).strip(" |"))


def _roman_l3(net, pos, max_wcs=400):
    """Sky-cell (L3) route of a_roman_bucket."""
    if not os.path.exists(KEYS_TSV):
        return R("failed", error="key index %s not found" % KEYS_TSV)
    cells = _roman_cells(net, pos.ra, pos.dec)
    if not cells:
        return R("none", note="no Roman projection region with public L3 products within 9 deg")
    args = ["grep", "-F"]
    for c, _, _ in cells:
        args += ["-e", "_%s_" % c]
    out = subprocess.run(args + [KEYS_TSV], capture_output=True, text=True).stdout
    keys = [l.split("\t")[0] for l in out.splitlines()]
    asn = sorted(k for k in keys if k.endswith("_asn.json"))
    if not asn:
        return R("none", note="position falls in sky cell(s) %s but no public L3 product exists for them" % ",".join(c for c, _, _ in cells))
    cellpix = dict((c, (x, y)) for c, x, y in cells)
    # member exposures of every association
    members = {}

    ctx = getattr(net.tl, "ctx", "-")

    def get_members(k):
        net.context(ctx)
        try:
            j = net.get(BUCKET + k, timeout=60).json()
            return k, [m["expname"] for p in j.get("products", []) for m in p.get("members", [])], _roman_cell_pixel(j.get("skycell_wcs_info") or {}, pos.ra, pos.dec)
        except Exception as e:
            return k, None, None
    outside = set(); unverified = 0
    with ThreadPoolExecutor(2) as ex:
        for k, mem, pix in ex.map(get_members, asn):
            members[k] = mem
            cell_ = re.search(r"_(\d{3}[mp]\d{2}x\d+y\d+)_", k)
            if pix is None:
                unverified += 1
            elif not (-0.5 <= pix[0] <= pix[2] - 0.5 and -0.5 <= pix[1] <= pix[3] - 0.5):
                outside.add(k)        # this cell (as defined in its own association file) does not contain the position
            elif cell_:
                cellpix[cell_.group(1)] = (round(pix[0], 1), round(pix[1], 1))
    asn = [k for k in asn if k not in outside]
    if not asn:
        return R("none", note="candidate sky cell(s) %s have public L3 products, but none of those cells contains the position (checked with the geometry in each association file)" % ",".join(c for c, _, _ in cells))
    keyset = None
    rows = []; wcs_done = 0; exp_seen = {}
    for k in asn:
        m = re.search(r"/(\d+)/L3/(r\d+)_([a-z0-9]+)_(v\d+)_(\w+?x\d+y\d+)_(f\d+|grism|prism)_asn", k)
        prog, visit, cell, filt = (m.group(1), m.group(4), m.group(5), m.group(6).upper()) if m else ("", "", "", "")
        mem = members.get(k)
        if mem is None:
            rows.append(row("Roman L3 coadd (visit)", "WFI", filt=filt, ident=os.path.basename(k).replace("_asn.json", ""), url=BUCKET + k.replace("_asn.json", "_coadd.asdf"),
                            note="program %s; cell %s pix %s; member list not retrieved" % (prog, cell, cellpix.get(cell))))
            continue
        hits = []
        for e in mem:
            wkey = "roman/public/%s/L2/%s" % (prog, e.replace("_cal.asdf", "_wcs.asdf"))
            if wkey not in exp_seen:
                if wcs_done < max_wcs:
                    try:
                        exp_seen[wkey] = _roman_wcs_meta(net, wkey); wcs_done += 1
                    except Exception as ex_:
                        exp_seen[wkey] = {"error": str(ex_)[:80]}
                else:
                    exp_seen[wkey] = {"error": "wcs cap reached"}
            w = exp_seen[wkey]
            if "error" in w:
                hits.append((e, None, w)); continue
            hits.append((e, in_sregion(pos.ra, pos.dec, w["s_region"]), w))
        inside = [h for h in hits if h[1]]
        unk = [h for h in hits if h[1] is None]
        t = sorted(h[2]["start"] for h in inside) if inside else sorted(h[2]["start"] for h in hits if "start" in h[2])
        rows.append(row("Roman L3 coadd (visit)", "WFI", date=t[0] if t else "", filt=filt,
                        exptime=sum(h[2]["exptime"] for h in inside) if inside else None,
                        ident=os.path.basename(k).replace("_asn.json", ""), url=BUCKET + k.replace("_asn.json", "_coadd.asdf"),
                        note="program %s visit %s cell %s pix (%s,%s); %d member detector exposures, %d contain the position%s"
                             % (prog, visit, cell, cellpix[cell][0], cellpix[cell][1], len(mem), len(inside),
                                ("; %d not checked" % len(unk)) if unk else "")))
        for e, ins, w in inside:
            rows.append(row("Roman L2 exposure", "WFI " + (re.search(r"wfi\d+", e).group(0) if re.search(r"wfi\d+", e) else ""), date=w["start"], filt=w["filter"], exptime=w["exptime"],
                            ident=e.replace("_cal.asdf", ""), url=BUCKET + "roman/public/%s/L2/%s" % (prog, e), note="position inside detector footprint; in " + os.path.basename(k)))
    # de-duplicate L2 rows (an exposure can be a member of several cells)
    seen = set(); out_rows = []
    for r_ in rows:
        key = (r_["survey"], r_["ident"])
        if key in seen:
            continue
        seen.add(key); out_rows.append(r_)
    n_in = sum(1 for r_ in out_rows if r_["survey"] == "Roman L2 exposure")
    note = "%d L3 visit coadds in cell(s) %s; %d detector exposures contain the position" % (len(asn), ",".join(sorted(set(m_.group(1) for m_ in (re.search(r"_(\d{3}[mp]\d{2}x\d+y\d+)_", k_) for k_ in asn) if m_))), n_in)
    if wcs_done >= max_wcs:
        note += " (footprint check capped at %d exposures: more may exist)" % max_wcs
    if n_in == 0 and wcs_done < max_wcs:
        return R("none", out_rows, note=note + " (cells partly filled: no exposure footprint contains the position)")
    return R("found", out_rows, note=note)


# ----------------------------------------------------------------------------- MAST
def a_mast_caom(net, pos, radius_deg=0.003):
    """MAST CAOM cone search (HST, JWST, TESS, GALEX, PS1, Roman, HLSP...) via Mast.Caom.Cone."""
    moving = pos.mjd is not None and pos.rate is not None
    rad = (pos.drift_deg + 0.06) if moving else radius_deg
    if moving:
        # time-filtered position search: far fewer rows than a plain cone in a crowded field
        req = {"service": "Mast.Caom.Filtered.Position", "format": "json", "pagesize": 20000, "page": 1,
               "params": {"columns": "*", "position": "%.6f, %.6f, %.5f" % (pos.ra, pos.dec, rad),
                          "filters": [{"paramName": "t_min", "values": [{"min": pos.mjd - pos.window - 0.5, "max": pos.mjd + pos.window}]}]}}
    else:
        req = {"service": "Mast.Caom.Cone", "params": {"ra": pos.ra, "dec": pos.dec, "radius": rad}, "format": "json",
               "pagesize": 20000, "page": 1, "timeout": 300}
    j = {}; err = ""
    for attempt in range(3):          # the service is slow (40-400 s) and sometimes answers ERROR under load: try three times
        try:
            for poll in range(8):
                r = net.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, timeout=500, retries=1)
                j = r.json()
                if j.get("status") != "EXECUTING":
                    break
                time.sleep(10)
        except ServiceError as e:
            err = str(e)[:200]; j = {}
        if j.get("status") == "COMPLETE":
            break
        time.sleep(20)
    if j.get("status") != "COMPLETE":
        return R("failed", error="MAST status %s: %s %s (3 attempts)" % (j.get("status"), str(j.get("msg"))[:200], err))
    rows = []
    for d in j.get("data", []):
        t0 = fnum(d.get("t_min"))
        if moving:
            # keep only observations inside the time window whose footprint contains a predicted track position
            t1 = fnum(d.get("t_max")) or t0
            if t0 is None or abs(0.5 * (t0 + t1) - pos.mjd) > pos.window:
                continue
            try:
                hits = [lab for lab, ra_, dec_ in track_positions(net, pos, 0.5 * (t0 + t1)) if in_sregion(ra_, dec_, d.get("s_region"))]
            except Exception as e:
                hits = ["track not computed: %s" % str(e)[:60]]
            if not hits:
                continue
            rows.append(row(d.get("obs_collection") or "", d.get("instrument_name") or "", mjd=t0, filt=d.get("filters") or "", exptime=d.get("t_exptime"),
                            ident=d.get("obs_id") or "", url=d.get("dataURL") or "",
                            note="%s; calib %s; prop %s; rights %s; footprint contains the predicted track position for: %s" % (d.get("dataproduct_type"), d.get("calib_level"), d.get("proposal_id"), d.get("dataRights"), ", ".join(hits))))
            continue
        ins = in_sregion(pos.ra, pos.dec, d.get("s_region"))
        if ins is False:
            continue  # footprint intersects the search cone but does not contain the position
        rows.append(row(d.get("obs_collection") or "", d.get("instrument_name") or "", mjd=t0, filt=d.get("filters") or "", exptime=d.get("t_exptime"),
                        ident=d.get("obs_id") or "", url=d.get("dataURL") or "",
                        note="%s; calib %s; prop %s; rights %s; %s" % (d.get("dataproduct_type"), d.get("calib_level"), d.get("proposal_id"), d.get("dataRights"),
                                                                       "footprint contains position" if ins else ("footprint not parsed" if ins is None else "footprint within drift radius"))))
    return R("found" if rows else "none", rows, note=("cone radius %.4f deg; moving candidate: only observations within +-%.0f d whose footprint contains a predicted track position "
                                                        "(linear motion, PA +-20 deg, distances 15 AU to infinity) are kept" % (rad, pos.window)) if moving else
             "cone radius %.4f deg; rows whose footprint excludes the position dropped" % rad)


def a_mast_ps1(net, pos):
    """Pan-STARRS1 DR2 (MAST catalogs API): stack/mean objects within 5 arcsec, and stack image list."""
    if pos.dec < -31.0:
        return R("n/a", note="PS1 3pi covers Dec > -30 only; not queried")
    rows = []
    r = net.get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv", timeout=120,
                params={"ra": pos.ra, "dec": pos.dec, "radius": 5.0 / 3600, "nDetections.gte": 0, "primaryDetection": 1,
                        "columns": "[objName,objID,raMean,decMean,gKronMag,rKronMag,iKronMag,zKronMag,yKronMag,rPSFMag,iPSFMag]"})
    for d in parse_table(r.content):
        mags = " ".join("%s=%s" % (b, d.get(b + "KronMag")) for b in "grizy" if fnum(d.get(b + "KronMag")) and float(d[b + "KronMag"]) > 0)
        if fnum(d.get("raMean")) is None:
            continue
        rows.append(row("PS1 DR2 stack catalogue", "GPC1", ident=d.get("objName", ""), sep=sep_arcsec(pos.ra, pos.dec, d["raMean"], d["decMean"]), note="Kron AB: " + mags))
    r = net.get("https://ps1images.stsci.edu/cgi-bin/ps1filenames.py", params={"ra": pos.ra, "dec": pos.dec, "filters": "grizy", "type": "stack"}, timeout=120)
    imgs = parse_table(r.content.replace(b" ", b","))
    for d in imgs:
        rows.append(row("PS1 3pi stack image", "GPC1", filt=d.get("filter", ""), depth={"g": 23.3, "r": 23.2, "i": 23.1, "z": 22.3, "y": 21.3}.get(d.get("filter")),
                        ident=d.get("shortname", ""), url="https://ps1images.stsci.edu" + d.get("filename", ""),
                        note="stack of 2009-2014 epochs; depth is the nominal 3pi stack 5-sigma value, not measured here; cutout: https://ps1images.stsci.edu/cgi-bin/fitscut.cgi"))
    if not imgs:
        return R("none", rows, note="no PS1 stack image at this position")
    return R("found", rows, note="%d stack images, %d catalogue objects within 5 arcsec" % (len(imgs), len(rows) - len(imgs)))


def a_mast_tess(net, pos):
    """TESS full-frame-image sectors containing the position (TESScut sector lookup)."""
    r = net.get("https://mast.stsci.edu/tesscut/api/v0.1/sector", params={"ra": pos.ra, "dec": pos.dec}, timeout=120)
    res = r.json().get("results", [])
    rows = [row("TESS FFI", "TESS cam%s ccd%s" % (d.get("camera"), d.get("ccd")), ident=d.get("sectorName", ""), filt="T",
                url="https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=%s&dec=%s&y=5&x=5&sector=%s" % (pos.ra, pos.dec, d.get("sector")),
                note="sector %s; 21 arcsec pixels, single-FFI limit about T=16-17" % d.get("sector")) for d in res]
    return R("found" if rows else "none", rows, note="%d sectors" % len(rows))


# ----------------------------------------------------------------------------- IRSA
IRSA_TAP = "https://irsa.ipac.caltech.edu/TAP"


def a_irsa_obscore(net, pos):
    """IRSA ObsCore image/cube holdings (Euclid Q1/DR1, SPHEREx, WISE/NEOWISE, Spitzer, 2MASS, IRAS...) whose
    footprint contains the position."""
    # IRSA's ObsCore accepts only CONTAINS(POINT, s_region); for a moving candidate the nominal position is tested
    # (its drift inside the time window is small compared with these instruments' footprints)
    where = "CONTAINS(POINT('ICRS',%.6f,%.6f), s_region)=1" % (pos.ra, pos.dec)
    t = tap(net, IRSA_TAP, "SELECT obs_collection, instrument_name, dataproduct_type, energy_bandpassname, t_min, t_max, t_exptime, obs_id, "
                           "access_url, calib_level FROM ivoa.obscore WHERE " + where, timeout=300, maxrec=50000)
    rows = []
    for d in t:
        rows.append(row(d.get("obs_collection", ""), d.get("instrument_name", ""), mjd=fnum(d.get("t_min")), filt=d.get("energy_bandpassname", ""),
                        exptime=d.get("t_exptime"), ident=d.get("obs_id", ""), url=d.get("access_url", ""),
                        note="%s; calib %s" % (d.get("dataproduct_type"), d.get("calib_level"))))
    return R("found" if rows else "none", rows)


def a_irsa_ztf(net, pos):
    """ZTF public science exposures containing the position (IRSA IBE), with per-exposure limiting magnitude."""
    if pos.dec < -32.0:
        return R("n/a", note="ZTF observes Dec > about -30 only; not queried")
    params = {"POS": "%.6f,%.6f" % (pos.ra, pos.dec), "ct": "csv",
              "COLUMNS": "obsjd,obsdate,filtercode,exptime,maglimit,seeing,field,ccdid,qid,filefracday,ipac_pub_date"}
    if pos.drift_deg > 0:
        params["SIZE"] = "%.4f" % (2 * pos.drift_deg)
    r = net.get("https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci", params=params, timeout=300)
    rows = []
    for d in parse_table(r.content):
        jd = fnum(d.get("obsjd"))
        if jd is None:
            continue
        ffd = d.get("filefracday", "")
        url = ""
        if len(ffd) >= 14:
            url = "https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/ztf_%s_%06d_%s_c%02d_o_q%s_sciimg.fits" % (
                ffd[:4], ffd[4:8], ffd[8:], ffd, int(d.get("field") or 0), d.get("filtercode", ""), int(d.get("ccdid") or 0), d.get("qid", ""))
        rows.append(row("ZTF public", "ZTF", mjd=jd - 2400000.5, filt=d.get("filtercode", ""), exptime=d.get("exptime"), depth=d.get("maglimit"),
                        ident="ztf_%s_f%s_c%s_q%s" % (ffd, d.get("field"), d.get("ccdid"), d.get("qid")), url=url,
                        note="5-sigma maglimit from archive; seeing %s" % d.get("seeing")))
    return R("found" if rows else "none", rows, note="public data releases only (partnership data are released with a delay)")


IRSA_CATS = [  # (label, table, extra columns, radius arcsec, function making a note)
    ("CatWISE2020", "catwise_2020", "source_name AS ident, w1mpro, w1sigmpro, w2mpro, w2sigmpro, w1mjdmin, w1mjdmax, w1nm", 6.0),
    ("unWISE 2019", "unwise_2019", "unwise_objid AS ident, flux_1, dflux_1, flux_2, dflux_2", 6.0),
    ("AllWISE", "allwise_p3as_psd", "designation AS ident, w1mpro, w1sigmpro, w2mpro, w2sigmpro", 6.0),
    ("2MASS PSC", "fp_psc", "designation AS ident, j_m, h_m, k_m, jdate", 5.0),
]


def a_irsa_wise_2mass(net, pos):
    """WISE-family and 2MASS catalogue sources (CatWISE2020, unWISE, AllWISE, 2MASS PSC) and NEOWISE-R
    single-exposure detections (epochs) near the position."""
    rows = []; errs = []
    for label, table, cols, rad in IRSA_CATS:
        try:
            t = tap(net, IRSA_TAP, "SELECT ra, dec, %s FROM %s WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1"
                    % (cols, table, pos.ra, pos.dec, rad / 3600.0), timeout=180)
        except ServiceError as e:
            errs.append("%s: %s" % (label, e)); continue
        for d in t:
            extra = "; ".join("%s=%s" % (k, v) for k, v in d.items() if k not in ("ra", "dec", "ident") and v not in ("", None))
            mj = fnum(d.get("w1mjdmin")) or ((fnum(d.get("jdate")) - 2400000.5) if fnum(d.get("jdate")) else None)
            rows.append(row(label, "WISE" if "WISE" in label else "2MASS", mjd=mj, ident=d.get("ident", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]),
                            note=extra + (" (Vega mags)" if "mpro" in extra or "j_m" in extra else " (fluxes in Vega nMgy)")))
    try:
        t = tap(net, IRSA_TAP, "SELECT ra, dec, mjd, w1mpro, w1sigmpro, w2mpro, w2sigmpro, source_id FROM neowiser_p1bs_psd WHERE "
                               "CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (pos.ra, pos.dec, 4.0 / 3600.0), timeout=300, maxrec=20000)
        for d in t:
            rows.append(row("NEOWISE-R single exposure source", "WISE", mjd=fnum(d.get("mjd")), filt="W1/W2", ident=d.get("source_id", ""),
                            sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]), note="W1=%s+-%s W2=%s+-%s (Vega)" % (d.get("w1mpro"), d.get("w1sigmpro"), d.get("w2mpro"), d.get("w2sigmpro"))))
    except ServiceError as e:
        errs.append("NEOWISE-R: %s" % e)
    if errs and len(errs) == len(IRSA_CATS) + 1:
        return R("failed", error="; ".join(errs)[:400])
    return R(_st(rows, errs), rows, note=("partial failures: " + "; ".join(errs)[:300]) if errs else
             "catalogue sources within 4-6 arcsec; single-exposure W1 limit is about 15.3 Vega (18.0 AB), unWISE coadd about 17.5 Vega (20.2 AB)")


EUCLID_TABLES = [("Euclid DR1 deep survey", "euclid_dr1_mer_catalogue_deep_survey", "euclid_dr1_phz_photo_z_deep_survey", "euclid_dr1_spectro_z_spe_galaxy_candidates_deep"),
                 ("Euclid DR1 wide survey", "euclid_dr1_mer_catalogue_wide_survey", "euclid_dr1_phz_photo_z_wide", "euclid_dr1_spectro_z_spe_galaxy_candidates_wide_survey"),
                 ("Euclid Q1", "euclid_q1_mer_catalogue", "euclid_q1_phz_photo_z", "euclid_q1_spectro_zcatalog_spe_galaxy_candidates")]


def a_irsa_euclid_cat(net, pos, radius=5.0):
    """Euclid Q1 and DR1 MER catalogue sources within 5 arcsec (IRSA TAP), with Euclid photometric and
    spectroscopic redshifts where the PHZ/SPE tables have the object."""
    rows = []; errs = []; nq = 0
    for label, mer, phz, spe in EUCLID_TABLES:
        try:
            t = tap(net, IRSA_TAP, "SELECT object_id, ra, dec, flux_vis_psf, flux_vis_sersic, flux_y_templfit, flux_j_templfit, flux_h_templfit, "
                                   "flux_g_ext_decam_templfit, flux_r_ext_decam_templfit, flux_i_ext_decam_templfit, flux_z_ext_decam_templfit, "
                                   "point_like_prob, spurious_flag, det_quality_flag FROM %s WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1"
                    % (mer, pos.ra, pos.dec, radius / 3600.0), timeout=240)
            nq += 1
        except ServiceError as e:
            errs.append("%s: %s" % (label, e)); continue
        ids = [d["object_id"] for d in t]
        zp, zs = {}, {}
        if ids:
            try:
                for d in tap(net, IRSA_TAP, "SELECT object_id, phz_median, %s, phz_mode_1 FROM %s WHERE object_id IN (%s)" % ("phz_70_int1 AS phz_70_int_1, phz_70_int2 AS phz_70_int_2" if "_q1_" in phz else "phz_70_int_1, phz_70_int_2", phz, ",".join(ids)), timeout=240):
                    zp[d["object_id"]] = d
            except ServiceError as e:
                errs.append("%s photo-z: %s" % (label, e))
            try:
                for d in tap(net, IRSA_TAP, "SELECT object_id, spe_rank, spe_z, spe_z_err, spe_z_prob FROM %s WHERE object_id IN (%s) AND spe_rank=0" % (spe, ",".join(ids)), timeout=240):
                    zs[d["object_id"]] = d
            except ServiceError as e:
                errs.append("%s spec-z: %s" % (label, e))
        for d in t:
            mags = []
            for nm, col in (("VIS", "flux_vis_sersic"), ("VISpsf", "flux_vis_psf"), ("Y", "flux_y_templfit"), ("J", "flux_j_templfit"), ("H", "flux_h_templfit"),
                            ("g", "flux_g_ext_decam_templfit"), ("r", "flux_r_ext_decam_templfit"), ("i", "flux_i_ext_decam_templfit"), ("z", "flux_z_ext_decam_templfit")):
                m_ = ab_from_ujy(d.get(col))
                if m_ is not None:
                    mags.append("%s=%.2f" % (nm, m_))
            note = "AB: " + " ".join(mags) + "; point_like_prob=%s spurious=%s" % (d.get("point_like_prob"), d.get("spurious_flag"))
            z = zp.get(d["object_id"])
            if z and fnum(z.get("phz_median")) is not None:
                note += "; PHOTO-Z phz_median=%s (70%% %s-%s, mode %s)" % (z.get("phz_median"), z.get("phz_70_int_1"), z.get("phz_70_int_2"), z.get("phz_mode_1"))
            z = zs.get(d["object_id"])
            if z and fnum(z.get("spe_z")) is not None:
                note += "; SPEC-Z(NISP grism) spe_z=%s +-%s prob=%s" % (z.get("spe_z"), z.get("spe_z_err"), z.get("spe_z_prob"))
            rows.append(row(label + " MER catalogue", "VIS+NISP", ident=d["object_id"], sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]), note=note))
    if nq == 0:
        return R("failed", error="; ".join(errs)[:400])
    return R(_st(rows, errs), rows, note=("partial failures: " + "; ".join(errs)[:300]) if errs else "sources within %.0f arcsec" % radius)


def a_irsa_cosmos(net, pos, radius=5.0):
    """COSMOS2020 (Classic) catalogue sources within 5 arcsec with LePhare/EAZY photo-z (IRSA TAP)."""
    t = tap(net, IRSA_TAP, "SELECT id, ra, dec, hsc_i_mag_auto, uvista_h_mag_auto, lp_zbest, lp_zpdf, lp_zpdf_l68, lp_zpdf_u68, ez_z_phot FROM cosmos2020c "
                           "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (pos.ra, pos.dec, radius / 3600.0), timeout=240)
    rows = [row("COSMOS2020 Classic", "multi", ident=d.get("id", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]),
                note="i=%s H=%s; PHOTO-Z lp_zBEST=%s (68%% %s-%s) ez=%s" % (d.get("hsc_i_mag_auto"), d.get("uvista_h_mag_auto"), d.get("lp_zbest"), d.get("lp_zpdf_l68"), d.get("lp_zpdf_u68"), d.get("ez_z_phot")))
            for d in t]
    return R("found" if rows else "none", rows, note="catalogue covers the 2 deg2 COSMOS field only; 'none' elsewhere is expected")


# ----------------------------------------------------------------------------- NOIRLab
NOIR_FOV = {"decam": 1.10, "mosaic3": 0.42, "mosaic": 0.42, "mosaic_1": 0.42, "mosaic_1_1": 0.42, "mosaic_2": 0.42, "90prime": 0.75, "newfirm": 0.33, "bok23m-90prime": 0.75}
NOIR_M5 = {"u": 22.6, "g": 23.6, "r": 23.3, "i": 22.9, "z": 22.3, "Y": 21.2, "VR": 23.8}  # nominal DECam 5-sigma point-source depth in 90 s, dark sky, 1 arcsec


def a_noirlab_archive(net, pos):
    """NOIRLab Astro Data Archive (astroarchive.noirlab.edu): raw and pipeline-calibrated exposures (DECam, Mosaic3,
    90prime, NEWFIRM...) whose pointing centre is within the instrument field radius of the position."""
    w = 1.3
    cosd = max(0.05, math.cos(math.radians(pos.dec)))
    today = time.strftime("%Y-%m-%d", time.gmtime())
    if pos.mjd is not None:
        d1 = mjd_to_iso(pos.mjd - pos.window - 1)[:10]; d2 = mjd_to_iso(pos.mjd + pos.window + 1)[:10]
        spans = [(d1, d2)]
    else:
        spans = [("2004-01-01", "2030-01-01")]
    fields = ["archive_filename", "instrument", "telescope", "proc_type", "prod_type", "obs_type", "ifilter", "exposure", "dateobs_min", "caldat",
              "proposal", "release_date", "depth", "seeing", "url", "ra_center", "dec_center"]
    recs = []; truncated = False

    def query(d1, d2, proc):
        js = {"outfields": fields, "search": [["ra_center", pos.ra - w / cosd, pos.ra + w / cosd], ["dec_center", pos.dec - w, pos.dec + w],
                                              ["caldat", d1, d2], ["prod_type", "image"], ["obs_type", "object"], ["proc_type", proc]]}
        r = net.post("https://astroarchive.noirlab.edu/api/adv_search/find/?rectype=file&limit=50000", json_body=js, timeout=400)
        j = r.json()
        if isinstance(j, dict):
            raise ServiceError("astroarchive: " + str(j.get("errorMessage", j))[:300])
        return j[1:]
    for d1, d2 in spans:
        for proc in ("raw", "instcal"):
            got = query(d1, d2, proc)
            if len(got) >= 50000:
                truncated = True
            recs += got
    best = {}
    for d in recs:
        inst = d.get("instrument") or ""
        if inst.startswith("hlsp"):
            continue
        try:
            sp = sep_arcsec(pos.ra, pos.dec, d["ra_center"], d["dec_center"]) / 3600.0
        except Exception:
            continue
        if sp > NOIR_FOV.get(inst, 0.15):
            continue
        key = (inst, (d.get("dateobs_min") or "")[:19])
        if key not in best or d.get("proc_type") == "instcal":
            d["_sep"] = sp
            d["_has_raw"] = True if d.get("proc_type") == "raw" else best.get(key, {}).get("_has_raw", False)
            best[key] = d
    rows = []
    for (inst, t), d in sorted(best.items(), key=lambda kv: kv[0][1]):
        filt = (d.get("ifilter") or "").split(" ")[0]
        public = (d.get("release_date") or "9999") <= today
        est = None
        et = fnum(d.get("exposure"))
        if inst == "decam" and filt in NOIR_M5 and et and et > 0:
            est = NOIR_M5[filt] + 1.25 * math.log10(et / 90.0)
        rows.append(row("NOIRLab archive " + (d.get("proc_type") or ""), "%s/%s" % (d.get("telescope"), inst), date=t, filt=filt, exptime=et, depth=d.get("depth"),
                        ident=os.path.basename(d.get("archive_filename") or ""), url=d.get("url") or "",
                        note="prop %s; %s (release %s); pointing centre %.2f deg from position (chip gaps not checked)%s"
                             % (d.get("proposal"), "PUBLIC" if public else "PROPRIETARY", d.get("release_date"), d["_sep"],
                                ("; nominal 5-sigma depth about %.1f for this exposure time (not measured)" % est) if est else "")))
    npub = sum(1 for r_ in rows if "PUBLIC" in r_["note"])
    return R("found" if rows else "none", rows, note="%d exposures (%d public); selection by pointing-centre distance%s%s"
             % (len(rows), npub, "; time window only" if pos.mjd is not None else "", "; RESULT TRUNCATED at 50000 files" if truncated else ""))


def a_datalab(net, pos, radius=5.0):
    """NOIRLab Astro Data Lab TAP: catalogue sources within 5 arcsec in Legacy Survey DR10 (with photo-z), DES DR2,
    DELVE DR2, DECaPS DR2, NSC DR2 (with per-exposure measurement dates), VHS DR5, SkyMapper DR4."""
    base = "https://datalab.noirlab.edu/tap"
    q3c = "'t'=Q3C_RADIAL_QUERY(%s,%s,%.6f,%.6f,%.6f)"
    r_deg = radius / 3600.0
    specs = [
        ("LS DR10 tractor", "SELECT t.ls_id AS ident, t.ra, t.dec, t.type, t.mag_g, t.mag_r, t.mag_i, t.mag_z, t.mag_w1, t.psfdepth_r, t.psfdepth_z, t.nobs_g, t.nobs_r, t.nobs_i, t.nobs_z, "
                            "t.mjd_min, t.mjd_max FROM ls_dr10.tractor AS t WHERE " + q3c % ("t.ra", "t.dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("LS DR10 photo-z", "SELECT t.ls_id AS ident, t.ra, t.dec, p.z_phot_median, p.z_phot_l68, p.z_phot_u68, p.z_spec FROM ls_dr10.tractor AS t JOIN ls_dr10.photo_z AS p ON t.ls_id=p.ls_id WHERE "
                            + q3c % ("t.ra", "t.dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("DES DR2", "SELECT coadd_object_id AS ident, ra, dec, mag_auto_g, mag_auto_r, mag_auto_i, mag_auto_z, mag_auto_y FROM des_dr2.main WHERE " + q3c % ("ra", "dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("DELVE DR2", "SELECT quick_object_id AS ident, ra, dec, mag_auto_g, mag_auto_r, mag_auto_i, mag_auto_z FROM delve_dr2.objects WHERE " + q3c % ("ra", "dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("DECaPS DR2", "SELECT obj_id AS ident, ra, dec, mean_mag_g, mean_mag_r, mean_mag_i, mean_mag_z FROM decaps_dr2.object WHERE " + q3c % ("ra", "dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("NSC DR2 object", "SELECT id AS ident, ra, dec, gmag, rmag, imag, zmag, mjd, deltamjd, ndet FROM nsc_dr2.object WHERE " + q3c % ("ra", "dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("NSC DR2 measurement", "SELECT m.measid AS ident, m.ra, m.dec, m.mjd, m.filter, m.mag_auto, m.exposure FROM nsc_dr2.meas AS m WHERE " + q3c % ("m.ra", "m.dec", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("VHS DR5", "SELECT sourceid AS ident, ra2000 AS ra, dec2000 AS dec, japermag3, hapermag3, ksapermag3 FROM vhs_dr5.vhs_cat_v3 WHERE " + q3c % ("ra2000", "dec2000", pos.ra, pos.dec, r_deg), "ra", "dec"),
        ("SkyMapper DR4", "SELECT object_id AS ident, raj2000 AS ra, dej2000 AS dec, g_psf, r_psf, i_psf, z_psf FROM skymapper_dr4.master WHERE " + q3c % ("raj2000", "dej2000", pos.ra, pos.dec, r_deg), "ra", "dec"),
    ]
    rows = []; errs = []; ok = 0
    for label, adql, rc, dc in specs:
        if ok == 0 and len(errs) >= 3:
            errs.append("remaining tables not tried after 3 consecutive failures"); break
        try:
            t = tap(net, base, adql, timeout=120, retries=0)
            ok += 1
        except ServiceError as e:
            errs.append("%s: %s" % (label, str(e)[:120])); continue
        for d in t:
            extra = "; ".join("%s=%s" % (k, v) for k, v in d.items() if k not in ("ra", "dec", "ident", "mjd") and v not in ("", None))
            rows.append(row(label, "DECam" if label[:2] in ("LS", "DE", "NS") else "", mjd=fnum(d.get("mjd")) or fnum(d.get("mjd_max")), filt=d.get("filter", ""), ident=d.get("ident", ""),
                            sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]) if fnum(d.get("ra")) is not None else None, note=extra))
    if ok == 0:
        return R("failed", error="; ".join(errs)[:500])
    return R(_st(rows, errs), rows, note=("%d of %d table queries failed: " % (len(errs), len(specs)) + "; ".join(errs)[:400]) if errs else "sources within %.0f arcsec" % radius)


# ----------------------------------------------------------------------------- Legacy Survey viewer
def a_legacysurvey(net, pos, radius=5.0):
    """Legacy Survey DR10 (legacysurvey.org viewer services): tractor catalogue sources within 5 arcsec, 5-sigma PSF
    depths at the position, and the list of DECam CCD exposures that overlap it (with dates via the exposures page)."""
    rows = []; errs = []; ok = 0
    from astropy.io import fits
    d_ra = radius / 3600.0 / max(0.05, math.cos(math.radians(pos.dec))); d_dec = radius / 3600.0
    for layer in ("ls-dr10", "ls-dr9-north"):
        if layer == "ls-dr9-north" and pos.dec < 30:
            continue
        try:
            r = net.get("https://www.legacysurvey.org/viewer/%s/cat.fits" % layer, timeout=180,
                        params={"ralo": pos.ra - d_ra, "rahi": pos.ra + d_ra, "declo": pos.dec - d_dec, "dechi": pos.dec + d_dec})
            ok += 1
            if r.content[:6] != b"SIMPLE":
                continue
            tab = fits.open(io.BytesIO(r.content))[1].data
        except ServiceError as e:
            errs.append("%s cat: %s" % (layer, str(e)[:100])); continue
        except Exception as e:
            errs.append("%s cat parse: %s" % (layer, str(e)[:100])); continue
        names = [n.lower() for n in tab.names]
        for t in tab:
            g = dict((n, t[i]) for i, n in enumerate(names))
            sp = sep_arcsec(pos.ra, pos.dec, g["ra"], g["dec"])
            if sp > radius:
                continue
            mags = []; deps = []
            for b in "griz":
                if "flux_" + b in g:
                    f = float(g["flux_" + b]); iv = float(g.get("flux_ivar_" + b, 0) or 0)
                    if iv > 0:
                        mags.append("%s=%s(S/N %.1f)" % (b, ("%.2f" % ab_from_nmgy(f)) if f > 0 else "<0", f * math.sqrt(iv)))
                    pd_ = float(g.get("psfdepth_" + b, 0) or 0)
                    if pd_ > 0:
                        deps.append((b, 22.5 - 2.5 * math.log10(5.0 / math.sqrt(pd_))))
            best = max(deps, key=lambda x: x[1]) if deps else (None, None)
            rows.append(row("Legacy Survey %s tractor" % layer[3:].upper(), "DECam" if layer == "ls-dr10" else "90prime/Mosaic3", mjd=fnum(g.get("mjd_max")), filt=best[0] or "", depth=best[1],
                            ident="%s-%s" % (str(g.get("brickname", "")).strip(), g.get("objid", "")), sep=sp,
                            note="type %s; AB %s; 5-sigma PSF depth %s; nobs g/r/i/z=%s/%s/%s/%s; images span MJD %.1f-%.1f"
                                 % (str(g.get("type", "")).strip(), " ".join(mags), " ".join("%s=%.2f" % x for x in deps), g.get("nobs_g"), g.get("nobs_r"), g.get("nobs_i"), g.get("nobs_z"),
                                    float(g.get("mjd_min", 0) or 0), float(g.get("mjd_max", 0) or 0))))
    # CCDs overlapping the position (DR10), then dates from the exposures page
    try:
        e = 2.0 / 3600.0
        r = net.get("https://www.legacysurvey.org/viewer/ccds/", timeout=180,
                    params={"ralo": pos.ra - e, "rahi": pos.ra + e, "declo": pos.dec - e, "dechi": pos.dec + e, "layer": "ls-dr10"})
        ok += 1
        polys = r.json().get("polys", [])
        info = {}
        try:
            h = net.get("https://www.legacysurvey.org/viewer/exposures/", params={"ra": pos.ra, "dec": pos.dec, "layer": "ls-dr10"}, timeout=180).text
            for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", h, re.S):
                txt = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", m.group(1))).strip()
                mm = re.search(r"CCD \w+ \w+ (\d+) ", txt)
                if mm:
                    info.setdefault(mm.group(1), txt[:230])
        except ServiceError as e2:
            errs.append("exposures page: %s" % str(e2)[:80])
        for p in polys:
            mm = re.match(r"(\w+) (\d+)-(\w+)-(\w+)", p.get("name", ""))
            if not mm:
                continue
            pts = p.get("radecs", [])
            ins = in_sregion(pos.ra, pos.dec, "POLYGON " + " ".join("%f %f" % (a_, d_) for a_, d_ in pts)) if pts else None
            if ins is False:
                continue
            txt = info.get(mm.group(2), "")
            dm = None
            mj = re.search(r"MJD (\d{5}\.\d+)", txt)
            et = re.search(r"([\d.]+) sec", txt)
            rows.append(row("Legacy Survey DR10 CCD", mm.group(1), mjd=float(mj.group(1)) if mj else None, filt=mm.group(4), exptime=float(et.group(1)) if et else None,
                            ident="expnum %s ccd %s" % (mm.group(2), mm.group(3)), url="https://www.legacysurvey.org/viewer/exposures/?ra=%s&dec=%s&layer=ls-dr10" % (pos.ra, pos.dec), note=txt))
    except ServiceError as e:
        errs.append("ccds: %s" % str(e)[:100])
    if ok == 0:
        return R("failed", error="; ".join(errs)[:400])
    return R(_st(rows, errs), rows, note=("partial failures: " + "; ".join(errs)[:300]) if errs else
             "cutouts: https://www.legacysurvey.org/viewer/fits-cutout?ra=..&dec=..&layer=ls-dr10&pixscale=0.262&bands=griz")


# ----------------------------------------------------------------------------- ESO
ESO_SQUARE = {"OMEGACAM": 1.0, "VIRCAM": 1.2, "WFI": 0.55}   # nominal full width (deg) of square mosaics (VIRCAM: a filled tile is about 1.0 x 1.5)
ESO_FOV = {"VIRCAM": 0.85, "OMEGACAM": 0.72, "WFI": 0.33, "VIMOS": 0.17, "HAWKI": 0.09, "FORS2": 0.08, "FORS1": 0.08, "EFOSC": 0.05, "SOFI": 0.05, "MUSE": 0.012, "ISAAC": 0.03, "EMMI": 0.08}


def a_eso(net, pos):
    """ESO archive (TAP_OBS): reduced phase-3 products (VISTA VHS/VIDEO/VMC/VVV, VST, ...) whose footprint contains
    the position, and raw science imaging frames whose pointing is within the instrument field radius."""
    base = "https://archive.eso.org/tap_obs"
    rows = []; errs = []; ok = 0
    try:
        t = tap(net, base, "SELECT obs_collection, instrument_name, filter, t_min, t_max, t_exptime, dp_id, dataproduct_type, dataproduct_subtype, abmaglim, obs_release_date "
                           "FROM ivoa.ObsCore WHERE CONTAINS(POINT('',%.6f,%.6f), s_region)=1" % (pos.ra, pos.dec), timeout=240, maxrec=20000)
        ok += 1
        for d in t:
            rows.append(row("ESO phase3 " + d.get("obs_collection", ""), d.get("instrument_name", "").strip(), mjd=fnum(d.get("t_min")), filt=d.get("filter", ""), exptime=d.get("t_exptime"),
                            depth=d.get("abmaglim"), ident=d.get("dp_id", ""), url="https://archive.eso.org/dataset/" + d.get("dp_id", ""),
                            note="%s %s; abmaglim as given by ESO; released %s" % (d.get("dataproduct_type"), d.get("dataproduct_subtype"), str(d.get("obs_release_date"))[:10])))
    except ServiceError as e:
        errs.append("ObsCore: %s" % str(e)[:150])
    try:
        w = 0.9; cosd = max(0.05, math.cos(math.radians(pos.dec)))
        tw = ""
        if pos.mjd is not None:
            tw = " AND mjd_obs BETWEEN %.3f AND %.3f" % (pos.mjd - pos.window, pos.mjd + pos.window)
        t = tap(net, base, "SELECT instrument, ra, dec, date_obs, mjd_obs, exposure, filter_path, dp_id, prog_id, dp_tech, release_date, tel_ambi_fwhm_start FROM dbo.raw WHERE ra BETWEEN %.5f AND %.5f AND dec BETWEEN %.5f AND %.5f "
                           "AND dp_cat='SCIENCE' AND dp_tech LIKE 'IMAGE%%'%s" % (pos.ra - w / cosd, pos.ra + w / cosd, pos.dec - w, pos.dec + w, tw), timeout=300, maxrec=50000)
        ok += 1
        today = time.strftime("%Y-%m-%d", time.gmtime())
        for d in t:
            inst = d.get("instrument", "").strip()
            sp = sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]) / 3600.0
            if sp > ESO_FOV.get(inst, 0.06):
                continue
            edge = ""
            if inst in ESO_SQUARE:   # square mosaics: say how far inside (+) or outside (-) the nominal field edge the position is
                h = ESO_SQUARE[inst] / 2.0
                m_ = h - max(abs((float(d["ra"]) - pos.ra) * cosd), abs(float(d["dec"]) - pos.dec))
                edge = "; %s the nominal %.2gx%.2g deg field by %.3f deg%s" % ("inside" if m_ >= 0 else "OUTSIDE", 2 * h, 2 * h, abs(m_), " (edge: not certain to be on a detector)" if 0 <= m_ < 0.03 else "")
            rows.append(row("ESO raw", inst, date=d.get("date_obs", ""), mjd=fnum(d.get("mjd_obs")), filt=d.get("filter_path", ""), exptime=d.get("exposure"), ident=d.get("dp_id", ""),
                            url="https://archive.eso.org/dataset/" + d.get("dp_id", ""),
                            note="prog %s; %s; %s (release %s); pointing %.3f deg from position" % (d.get("prog_id"), d.get("dp_tech"), "PUBLIC" if str(d.get("release_date"))[:10] <= today else "PROPRIETARY", str(d.get("release_date"))[:10], sp) + edge))
    except ServiceError as e:
        errs.append("raw: %s" % str(e)[:150])
    if ok == 0:
        return R("failed", error="; ".join(errs)[:400])
    return R("found" if rows else "none", rows, note=("partial failure: " + "; ".join(errs)[:300]) if errs else "phase-3 footprints contain the position; raw frames selected by pointing distance")


# ----------------------------------------------------------------------------- CADC
def a_cadc(net, pos):
    """CADC CAOM TAP (argus): CFHT (MegaPrime, WIRCam), Gemini, Subaru (CADC copy of SMOKA metadata), NOAO, VLASS, RACS,
    JCMT, etc. A per-collection summary of everything covering the position, plus individual observations from the
    last 3 years (or inside the time window when a utc is given)."""
    base = "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus"
    if pos.drift_deg > 0:
        geo = "INTERSECTS(CIRCLE('ICRS',%.6f,%.6f,%.5f), p.position_bounds)=1" % (pos.ra, pos.dec, pos.drift_deg)
    else:
        geo = "CONTAINS(POINT('ICRS',%.6f,%.6f), p.position_bounds)=1" % (pos.ra, pos.dec)
    rows = []
    t = tap(net, base, "SELECT o.collection, o.instrument_name, p.energy_bandpassName, COUNT(*) AS n, MIN(p.time_bounds_lower) AS t0, MAX(p.time_bounds_lower) AS t1, SUM(p.time_exposure) AS texp "
                       "FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE " + geo + " AND o.collection NOT IN ('TESS') "
                       "GROUP BY o.collection, o.instrument_name, p.energy_bandpassName", timeout=400)
    for d in t:
        rows.append(row("CADC summary: " + d.get("collection", ""), d.get("instrument_name", ""), mjd=fnum(d.get("t1")), filt=d.get("energy_bandpassName", ""), exptime=d.get("texp"),
                        ident="%s planes" % d.get("n"), note="SUMMARY ROW: %s planes from %s to %s (date column = latest); exptime = total" % (d.get("n"), mjd_to_iso(d.get("t0"))[:10], mjd_to_iso(d.get("t1"))[:10])))
    if pos.mjd is not None:
        tw = "p.time_bounds_lower BETWEEN %.3f AND %.3f" % (pos.mjd - pos.window, pos.mjd + pos.window)
    else:
        tw = "p.time_bounds_lower > %.1f" % (iso_to_mjd(time.strftime("%Y-%m-%d", time.gmtime())) - 3 * 365.25)
    t = tap(net, base, "SELECT TOP 5000 o.collection, o.instrument_name, o.observationID, o.type, o.intent, o.proposal_id, o.target_name, p.energy_bandpassName, p.time_bounds_lower, p.time_exposure, "
                       "p.calibrationLevel, p.dataProductType, p.dataRelease, p.publisherID FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE " + geo +
                       " AND o.collection NOT IN ('TESS') AND " + tw + " ORDER BY p.time_bounds_lower", timeout=400)
    today = time.strftime("%Y-%m-%d", time.gmtime())
    for d in t:
        rel = str(d.get("dataRelease", ""))[:10]
        rows.append(row("CADC " + d.get("collection", ""), d.get("instrument_name", ""), mjd=fnum(d.get("time_bounds_lower")), filt=d.get("energy_bandpassName", ""), exptime=d.get("time_exposure"),
                        ident=d.get("observationID", ""), url=d.get("publisherID", ""),
                        note="%s %s; calib %s; prop %s; target %s; %s (release %s)" % (d.get("dataProductType"), d.get("intent"), d.get("calibrationLevel"), d.get("proposal_id"), d.get("target_name"),
                                                                                  "PUBLIC" if rel and rel <= today else "PROPRIETARY or unreleased", rel)))
    return R("found" if rows else "none", rows, note="summary rows cover all dates; individual rows %s" % ("inside the time window only" if pos.mjd is not None else "from the last 3 years only"))


def a_ssois(net, pos):
    """CADC Solar System Object Image Search: cannot be driven by a bare position and date."""
    return R("not_checked", note="SSOIS needs an object name, orbital elements, or an arc of MPC-format astrometry from which it fits an orbit "
                                 "(the MPC option forwards the observations to the Minor Planet Center); it has no position+date mode. Not run: a 13-minute arc "
                                 "from L2 gives no usable orbit. The equivalent position/time-window image search is done by the cadc, noirlab_archive, eso and irsa_ztf functions.")


# ----------------------------------------------------------------------------- ESA: Gaia, Euclid archive, XMM
def a_gaia(net, pos, radius=5.0):
    """Gaia DR3 (and DR4 if the table is served) sources within 5 arcsec (ESA Gaia archive TAP)."""
    base = "https://gea.esac.esa.int/tap-server/tap"
    rows = []; errs = []; ok = 0
    for rel, table in (("DR3", "gaiadr3.gaia_source"), ("DR4", "gaiadr4.gaia_source")):
        try:
            t = tap(net, base, "SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec, ref_epoch FROM %s WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))"
                    % (table, pos.ra, pos.dec, radius / 3600.0), timeout=180)
            ok += 1
        except ServiceError as e:
            errs.append("%s: %s" % (rel, str(e)[:150])); continue
        for d in t:
            rows.append(row("Gaia " + rel, "Gaia", ident=d.get("source_id", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]),
                            note="G=%s parallax=%s pm=(%s,%s) epoch %s" % (d.get("phot_g_mean_mag"), d.get("parallax"), d.get("pmra"), d.get("pmdec"), d.get("ref_epoch"))))
    if ok == 0:
        return R("failed", error="; ".join(errs)[:400])
    return R("found" if rows else "none", rows, note=("; ".join(errs)[:300] + "; ") if errs else "" + "Gaia limit G about 20.7-21: only context for faint candidates")


def a_euclid_esa(net, pos):
    """ESA Euclid Science Archive (EAS TAP, anonymous): public products whose footprint contains the position."""
    base = "https://eas.esac.esa.int/tap-server/tap"
    t = tap(net, base, "SELECT obs_collection, instrument_name, dataproduct_type, dataproduct_subtype, filter, t_min, t_max, t_exptime, obs_id, access_url FROM ivoa.obscore "
                       "WHERE 1=CONTAINS(POINT('ICRS',%.6f,%.6f), s_region)" % (pos.ra, pos.dec), timeout=300, maxrec=20000)
    rows = [row("EAS " + str(d.get("obs_collection", "")), d.get("instrument_name", ""), mjd=fnum(d.get("t_min")), filt=d.get("filter", ""), exptime=d.get("t_exptime"), ident=d.get("obs_id", ""),
                url=d.get("access_url", ""), note="%s %s" % (d.get("dataproduct_type"), d.get("dataproduct_subtype"))) for d in t]
    return R("found" if rows else "none", rows)


def a_xmm_xsa(net, pos):
    """XMM-Newton Science Archive TAP (ESA): public observations within 15 arcmin and 4XMM sources within 30 arcsec."""
    base = "https://nxsa.esac.esa.int/tap-server/tap"
    rows = []
    t = tap(net, base, "SELECT observation_id, ra, dec, start_utc, duration, revolution FROM xsa.v_public_observations WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,0.25))"
            % (pos.ra, pos.dec), timeout=180)
    for d in t:
        rows.append(row("XMM observation", "EPIC", date=str(d.get("start_utc", "")), exptime=d.get("duration"), ident=d.get("observation_id", ""),
                        sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]), note="pointing within 15 arcmin"))
    t = tap(net, base, "SELECT iauname, ra, dec, ep_8_flux, ep_8_flux_err FROM xsa.v_epic_source_cat WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))"
            % (pos.ra, pos.dec, 30.0 / 3600), timeout=180)
    for d in t:
        rows.append(row("4XMM source", "EPIC", ident=d.get("iauname", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]), note="0.2-12 keV flux %s +- %s cgs" % (d.get("ep_8_flux"), d.get("ep_8_flux_err"))))
    return R("found" if rows else "none", rows)


# ----------------------------------------------------------------------------- X-ray: HEASARC, Chandra, eROSITA
HEASARC_TABLES = [  # (label, table, radius deg, time column (MJD) or None, exposure column or None, id column)
    ("XMM-Newton observation", "xmmmaster", 0.25, "time", "duration", "obsid"),
    ("Chandra observation", "chanmaster", 0.20, "time", "exposure", "obsid"),
    ("Swift observation", "swiftmastr", 0.20, "start_time", "xrt_exposure", "obsid"),
    ("NuSTAR observation", "numaster", 0.10, "time", "exposure_a", "obsid"),
    ("eROSITA eRASS1 main catalogue source", "erass1main", 0.0083, None, None, "name"),
    ("4XMM-DR13 source", "xmmssc", 0.0083, None, None, "name"),
    ("ROSAT 2RXS source", "rass2rxs", 0.0167, None, None, "name"),
]


def a_heasarc(net, pos):
    """HEASARC TAP (xamin): XMM, Chandra, Swift, NuSTAR observation logs (pointing within the field radius) and
    eRASS1 / 4XMM / 2RXS catalogue sources within 30-60 arcsec."""
    base = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap"
    rows = []; errs = []; ok = 0
    for label, table, rad, tcol, ecol, idcol in HEASARC_TABLES:
        cols = "ra, dec, %s AS ident" % idcol + (", %s AS t" % tcol if tcol else "") + (", %s AS e" % ecol if ecol else "")
        try:
            t = tap(net, base, "SELECT %s FROM %s WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.5f))" % (cols, table, pos.ra, pos.dec, rad), fmt="votable", timeout=180)
            ok += 1
        except ServiceError as e:
            errs.append("%s: %s" % (table, str(e)[:120])); continue
        for d in t:
            rows.append(row(label, table, mjd=fnum(d.get("t")), exptime=d.get("e"), ident=d.get("ident", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]),
                            note="pointing within %.0f arcmin" % (rad * 60) if tcol else "catalogue source within %.0f arcsec" % (rad * 3600)))
    if ok == 0:
        return R("failed", error="; ".join(errs)[:400])
    return R(_st(rows, errs), rows, note=("partial failures: " + "; ".join(errs)[:300]) if errs else "")


def a_chandra_csc(net, pos, radius=30.0):
    """Chandra Source Catalog 2 cone search (CXC) within 30 arcsec, and Chandra archive images covering the position (CXC SIAP)."""
    rows = []; errs = []; ok = 0
    try:
        r = net.get("https://cda.cfa.harvard.edu/csc2scs/coneSearch", params={"RA": pos.ra, "DEC": pos.dec, "SR": radius / 3600.0, "VERB": 2}, timeout=180)
        ok += 1
        for d in parse_table(r.content):
            rows.append(row("CSC 2 master source", "Chandra", ident=d.get("name", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]) if fnum(d.get("ra")) is not None else None,
                            note="flux_aper_b=%s significance=%s" % (d.get("flux_aper_b"), d.get("significance"))))
    except ServiceError as e:
        errs.append("CSC cone: %s" % str(e)[:150])
    try:
        r = net.get("https://cda.harvard.edu/cxcsiap/queryImages", params={"POS": "%.6f,%.6f" % (pos.ra, pos.dec), "SIZE": 0.01}, timeout=180)
        ok += 1
        seen = set()
        for d in parse_table(r.content):
            oid = str(d.get("obsid") or d.get("ObsId") or d.get("obs_id") or "")
            if oid in seen:
                continue
            seen.add(oid)
            rows.append(row("Chandra archive image", str(d.get("instrument") or d.get("Instrument") or "ACIS/HRC"), date=str(d.get("date_obs") or d.get("DateObs") or d.get("start_date") or ""),
                            exptime=fnum(d.get("exposure") or d.get("Exposure")), ident="obsid " + oid, url=str(d.get("access_ref") or d.get("AccessRef") or ""), note="image footprint overlaps position"))
    except ServiceError as e:
        errs.append("CXC SIAP: %s" % str(e)[:150])
    if ok == 0:
        return R("failed", error="; ".join(errs)[:400])
    return R("found" if rows else "none", rows, note=("partial failure: " + "; ".join(errs)[:300]) if errs else "")


def a_erosita(net, pos, radius=60.0):
    """eROSITA-DE DR1 (erosita.mpe.mpg.de): eRASS1 catalogue cone search within 60 arcsec. Only the western Galactic
    hemisphere (l = 180-360 deg) is public."""
    l, b = gal_lb(pos.ra, pos.dec)
    if not (180.0 <= l <= 360.0):
        return R("n/a", note="Galactic l=%.1f: outside the eROSITA-DE (western) hemisphere; the other half is not public. Not queried" % l)
    r = net.get("https://erosita.mpe.mpg.de/dr1/erodat/catalogue/SCS", params={"CAT": "DR1_Main", "RA": pos.ra, "DEC": pos.dec, "SR": radius / 3600.0, "VERB": 1}, timeout=120)
    rows = []
    for d in parse_table(r.content):
        rows.append(row("eRASS1 main catalogue", "eROSITA", ident=str(d.get("IAUNAME") or d.get("iauname") or ""), note="; ".join("%s=%s" % kv for kv in list(d.items())[:8])))
    return R("found" if rows else "none", rows, note="l=%.1f b=%.1f (inside eROSITA-DE sky); eRASS1 0.2-2.3 keV limit about 5e-14 cgs" % (l, b))


# ----------------------------------------------------------------------------- name resolvers / catalogues
def a_ned(net, pos, radius=30.0):
    """NED TAP: catalogued objects within 30 arcsec, with redshift where NED has one."""
    t = tap(net, "https://ned.ipac.caltech.edu/tap", "SELECT prefname, ra, dec, prefphytype, z, zunc, zflag, z_bibcode FROM NEDTAP.objdir WHERE "
            "1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%.6f,%.6f,%.6f))" % (pos.ra, pos.dec, radius / 3600.0), fmt="votable", timeout=180)
    rows = []
    for d in t:
        z = d.get("z")
        rows.append(row("NED", "", ident=str(d.get("prefname", "")).strip(), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]),
                        note="type %s; %s" % (d.get("prefphytype"), ("REDSHIFT z=%s (%s) %s" % (z, d.get("zflag"), d.get("z_bibcode"))) if fnum(z) is not None else "no redshift in NED")))
    rows.sort(key=lambda r_: float(r_["sep_arcsec"] or 99))
    return R("found" if rows else "none", rows)


def a_simbad(net, pos, radius=30.0):
    """SIMBAD TAP (CDS, then the Harvard mirror): objects within 30 arcsec, with redshift where present."""
    q = ("SELECT main_id, ra, dec, otype, rvz_redshift, rvz_type, rvz_bibcode FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1"
         % (pos.ra, pos.dec, radius / 3600.0))
    errs = []
    for host in ("simbad.cds.unistra.fr", "simbad.harvard.edu"):
        try:
            t = tap(net, "https://%s/simbad/sim-tap" % host, q, timeout=120, retries=1)
        except ServiceError as e:
            errs.append("%s: %s" % (host, str(e)[:100])); continue
        rows = []
        for d in t:
            rows.append(row("SIMBAD", "", ident=d.get("main_id", ""), sep=sep_arcsec(pos.ra, pos.dec, d["ra"], d["dec"]) if fnum(d.get("ra")) is not None else None,
                            note="otype %s; %s" % (d.get("otype"), ("REDSHIFT z=%s (%s) %s" % (d.get("rvz_redshift"), d.get("rvz_type"), d.get("rvz_bibcode"))) if fnum(d.get("rvz_redshift")) is not None else "no redshift")))
        rows.sort(key=lambda r_: float(r_["sep_arcsec"] or 99))
        return R("found" if rows else "none", rows, note="via %s%s" % (host, ("; " + "; ".join(errs)) if errs else ""))
    return R("failed", error="; ".join(errs)[:400])


VIZIER_CATS = [  # (VizieR table, label, radius arcsec)
    ("VIII/65/nvss", "NVSS 1.4 GHz", 60), ("VIII/81B/sumss212", "SUMSS 843 MHz", 60), ("VIII/92/first14", "FIRST 1.4 GHz", 30),
    ("J/ApJS/255/30/comp", "VLASS QL epoch 1 components", 30), ("J/other/PASA/38.58/galcut", "RACS-low DR1", 30), ("J/other/PASA/41.3/sources", "RACS-mid DR1", 30),
    ("VIII/100/gleamegc", "GLEAM EGC", 120), ("IX/69/xmm4d13s", "4XMM-DR13", 30), ("IX/57/csc2master", "Chandra CSC 2.0", 30),
    ("J/A+A/682/A34/erass1-m", "eROSITA eRASS1 main", 60), ("IX/10A/1rxs", "ROSAT 1RXS bright", 60), ("IX/29/rass_fsc", "ROSAT faint", 60),
    ("II/335/galex_ais", "GALEX AIS", 10), ("II/371/des_dr2", "DES DR2", 5), ("II/367/vhs_dr5", "VHS DR5", 5), ("II/379/smssdr4", "SkyMapper DR4", 5),
    ("II/349/ps1", "Pan-STARRS1 DR1", 5), ("I/355/gaiadr3", "Gaia DR3", 5), ("II/328/allwise", "AllWISE", 6), ("II/365/catwise", "CatWISE2020", 6),
    ("II/246/out", "2MASS PSC", 5), ("VII/292/north", "DESI LS DR8 photo-z (north)", 5), ("VII/292/south", "DESI LS DR8 photo-z (south)", 5),
]


def _vizier_parse(text):
    """Split an asu-tsv answer holding several tables into {table: [row dict,...]}."""
    out = {}; name = None; hdr = None; state = 0
    for line in text.splitlines():
        if line.startswith("#Name:"):
            name = line.split(":", 1)[1].strip(); out.setdefault(name, []); hdr = None; state = 0; continue
        if line.startswith("#") or not line.strip():
            if not line.strip():
                hdr = None; state = 0
            continue
        if name is None:
            continue
        if state == 0:
            hdr = line.split("\t"); state = 1
        elif state == 1:
            state = 2  # units line
        elif state == 2 and set(line.replace("\t", "")) <= set("-"):
            state = 3
        elif state >= 2:
            state = 3
            vals = line.split("\t")
            out[name].append(dict(zip(hdr, [v.strip() for v in vals])))
    return out


def a_vizier(net, pos):
    """VizieR cone search in a fixed list of radio / X-ray / UV / optical / IR catalogues (asu-tsv CGI; CDS first,
    then the CfA mirror). Radii 5-120 arcsec depending on the catalogue's resolution."""
    # One request per radius class: VizieR truncates each table to -out.max rows BEFORE sorting, so a wide cone on a
    # dense catalogue can drop the nearest source. Each class is therefore queried with its own small radius.
    groups = {}
    for c, lab, rr in VIZIER_CATS:
        groups.setdefault(10 if rr <= 10 else 30 if rr <= 30 else 120, []).append((c, lab, rr))
    rad = dict((c, (lab, rr)) for c, lab, rr in VIZIER_CATS)
    rows = []; errs = []; used = set(); counts = {}; down = set()
    for rs, cats in sorted(groups.items()):
        done = False
        for host, to, rt in (("vizier.cds.unistra.fr", 30, 0), ("vizier.cfa.harvard.edu", 200, 1)):
            if host in down:
                continue
            try:
                r = net.get("https://%s/viz-bin/asu-tsv" % host, params={"-source": ",".join(c for c, _, _ in cats), "-c": "%.6f %+.6f" % (pos.ra, pos.dec), "-c.rs": rs,
                                                                         "-out.max": 200, "-out.add": "_r", "-sort": "_r"}, timeout=to, retries=rt)
            except ServiceError as e:
                errs.append("%s (radius %d): %s" % (host, rs, str(e)[:80])); down.add(host); continue
            if "#Name:" not in r.text and "#RESOURCE" not in r.text and "#INFO" not in r.text:
                errs.append("%s (radius %d): unexpected answer" % (host, rs)); continue
            used.add(host); done = True
            for name, recs in _vizier_parse(r.text).items():
                if name not in rad:
                    continue
                lab, rr = rad[name]
                counts[name] = len(recs)
                for d in recs:
                    sp = fnum(d.get("_r"))
                    if sp is None or sp > rr:
                        continue
                    z = [(k, v) for k, v in d.items() if re.match(r"^(z|zph|zphot|zsp|z_phot|zspec|photo_z|z_spec)", k, re.I) and v]
                    rows.append(row("VizieR " + lab, "", sep=sp, ident=name, note="; ".join("%s=%s" % (k, v) for k, v in list(d.items())[:14] if v) + ((" | REDSHIFT " + str(z)) if z and name.startswith("VII") else "")))
            break
        if not done:
            errs.append("catalogues of radius class %d arcsec NOT searched: %s" % (rs, ",".join(c for c, _, _ in cats)))
    if not used:
        return R("failed", error="; ".join(errs)[:400])
    note = "via %s; rows returned per table inside its search cone: %s. A table with no entry returned nothing here (or is not served by that mirror): 'none' for it is only as good as the control%s" % (
        ",".join(sorted(used)), ", ".join("%s:%d" % kv for kv in sorted(counts.items()) if kv[1]) or "none", ("; " + "; ".join(errs)[:300]) if errs else "")
    nfail = [e for e in errs if "NOT searched" in e]
    return R(_st(rows, nfail), rows, note=note)


def a_casda(net, pos):
    """CSIRO ASKAP Science Data Archive (CASDA) TAP ObsCore: restored continuum images (RACS, EMU, VAST, deep-field
    monitoring...) whose footprint contains the position. Metadata only: file download needs a CSIRO account."""
    base = "https://casda.csiro.au/casda_vo_tools/tap"
    # CASDA files its images under dataproduct_type 'cube', so select on the subtype (restored continuum images)
    t = tap(net, base, "SELECT TOP 5000 obs_collection, dataproduct_subtype, t_min, t_exptime, em_min, s_resolution, obs_id, filename, access_url, quality_level, obs_release_date "
            "FROM ivoa.obscore WHERE 1=CONTAINS(POINT('ICRS',%.6f,%.6f), s_region) AND dataproduct_subtype LIKE 'cont.restored%%' ORDER BY t_min" % (pos.ra, pos.dec), fmt="votable", timeout=300)
    rows = []
    for d in t:
        fr = fnum(d.get("em_min"))
        rows.append(row("CASDA " + str(d.get("obs_collection", "")), "ASKAP", mjd=fnum(d.get("t_min")), filt=("%.0f MHz" % (2.998e8 / fr / 1e6)) if fr else "", exptime=d.get("t_exptime"),
                        ident=str(d.get("filename") or d.get("obs_id") or ""), url=str(d.get("access_url", "")),
                        note="%s; %s; resolution %s arcsec; quality %s; released %s" % (d.get("obs_id"), d.get("dataproduct_subtype"), str(d.get("s_resolution"))[:5], d.get("quality_level"), str(d.get("obs_release_date"))[:10])))
    other = ""
    try:
        n = tap(net, base, "SELECT COUNT(*) AS n FROM ivoa.obscore WHERE 1=CONTAINS(POINT('ICRS',%.6f,%.6f), s_region)" % (pos.ra, pos.dec), fmt="votable", timeout=200)
        other = "; %s ObsCore rows of all product types contain the position" % (n[0].get("n") if n else "?")
    except ServiceError:
        pass
    return R("found" if rows else "none", rows, note="restored continuum images (several files per observation: Stokes I/V, resolutions, Taylor terms)%s; metadata only: the download links answer "
                                                        "HTTP 401 without a (free) CSIRO login, so no image was fetched; source catalogues in CASDA were not searched" % other)


def a_smoka(net, pos):
    """SMOKA (Subaru/NAOJ archive): reachability test only; its position search is a web form that is not scripted here."""
    r = net.get("https://smoka.nao.ac.jp/", timeout=40, retries=1)
    return R("not_checked", note="SMOKA site reachable (HTTP %s) but its position search is an interactive form; not scripted. Subaru metadata held by CADC (collection SUBARU) are in the cadc rows" % r.status_code)


# ----------------------------------------------------------------------------- alert brokers / Rubin
def _track_note(net, pos, ra, dec, mjd):
    """For a moving candidate: where a detection at (ra,dec,mjd) sits relative to the parallax track (see observer_track)."""
    if pos.mjd is None or pos.rate is None:
        return ""
    try:
        tm = track_match(net, pos, ra, dec, mjd)
    except Exception as e:
        return " | track: not computed (%s)" % str(e)[:60]
    return " | track: along=%+.1f cross=%+.1f arcsec -> %s" % (tm["along"], tm["cross"], ("distance %.1f AU if the same object" % tm["delta_au"]) if tm["delta_au"] else "behind observer line (not consistent)")


def a_alerce_ztf(net, pos, radius=5.0):
    """ALeRCE broker, ZTF public alert stream: objects within 5 arcsec (or the drift radius for a moving candidate)."""
    if pos.dec < -32:
        return R("n/a", note="ZTF does not observe south of Dec about -30; not queried")
    rad = max(radius, pos.drift_deg * 3600.0)
    r = net.get("https://api.alerce.online/ztf/v1/objects", params={"ra": pos.ra, "dec": pos.dec, "radius": rad, "page_size": 200}, timeout=120)
    rows = []
    for d in r.json().get("items", []):
        rows.append(row("ALeRCE ZTF object", "ZTF", mjd=fnum(d.get("firstmjd")), ident=d.get("oid", ""), sep=sep_arcsec(pos.ra, pos.dec, d["meanra"], d["meandec"]),
                        url="https://alerce.online/object/" + str(d.get("oid")), note="ndet %s; first MJD %s last MJD %s; class %s" % (d.get("ndet"), d.get("firstmjd"), d.get("lastmjd"), d.get("class"))))
    return R("found" if rows else "none", rows, note="radius %.0f arcsec; ZTF alert depth about 20.5" % rad)


def a_alerce_lsst(net, pos, radius=5.0):
    """ALeRCE broker, Rubin/LSST public alert stream: diaObjects within 5 arcsec; for a moving candidate, every object
    first seen inside the time window within 20 arcmin, annotated with its place on the parallax track."""
    moving = pos.mjd is not None and pos.rate is not None
    rad = 1200.0 if moving else radius
    items = []
    for page in range(1, 200):
        r = net.get("https://api-lsst.alerce.online/object_api/list_objects", params={"ra": pos.ra, "dec": pos.dec, "radius": rad, "survey": "lsst", "page_size": 200, "page": page,
                                                                                    "order_by": "lastmjd", "order_mode": "DESC"}, timeout=180)
        j = r.json(); its = j.get("items", [])
        items += its
        if not j.get("has_next") or not its or (moving and its[-1]["lastmjd"] < pos.mjd - pos.window):
            break
    rows = []; ntot = len(items)
    for d in items:
        if moving and not (pos.mjd - pos.window <= d["firstmjd"] <= pos.mjd + pos.window):
            continue
        note = "n_det %s; first MJD %.4f last MJD %.4f; ALeRCE class %s (p=%s)" % (d.get("n_det"), d["firstmjd"], d["lastmjd"], d.get("class_name"), d.get("probability"))
        if moving:
            note += _track_note(net, pos, d["meanra"], d["meandec"], d["firstmjd"])
        rows.append(row("ALeRCE LSST diaObject", "LSSTCam", mjd=d["firstmjd"], ident=str(d.get("oid")), sep=sep_arcsec(pos.ra, pos.dec, d["meanra"], d["meandec"]),
                        url="https://api-lsst.alerce.online/lightcurve_api/detections?oid=%s&survey_id=lsst" % d.get("oid"), note=note))
    return R("found" if rows else "none", rows, note="radius %.0f arcsec; %d objects listed by the broker%s; single-visit LSST alert depth about 24"
             % (rad, ntot, ", kept those first seen inside the time window" if moving else ""))


def a_fink_lsst(net, pos, radius=5.0):
    """Fink broker, Rubin/LSST alert stream: cone search (5 arcsec; drift radius + 5 arcmin for a moving candidate)."""
    moving = pos.mjd is not None and pos.rate is not None
    rad = (pos.drift_deg * 3600.0 + 300.0) if moving else radius
    r = net.post("https://api.lsst.fink-portal.org/api/v1/conesearch", json_body={"ra": pos.ra, "dec": pos.dec, "radius": rad, "output-format": "json"}, timeout=240)
    rows = []; j = r.json()
    if isinstance(j, dict):
        raise ServiceError("Fink: " + str(j)[:200])
    for d in j:
        mj = fnum(d.get("r:midpointMjdTai")) or fnum(d.get("f:firstDiaSourceMjdTaiFink"))
        if moving and (mj is None or abs(mj - pos.mjd) > pos.window):
            continue
        fl = fnum(d.get("r:psfFlux"))
        note = "band %s; psfFlux %s nJy%s; first MJD(TAI) %s; is_sso %s" % (d.get("r:band"), d.get("r:psfFlux"), (" (AB %.2f)" % (31.4 - 2.5 * math.log10(fl))) if fl and fl > 0 else "",
                                                                         d.get("f:firstDiaSourceMjdTaiFink"), d.get("f:is_sso"))
        if moving and fnum(d.get("r:ra")) is not None:
            note += _track_note(net, pos, d["r:ra"], d["r:dec"], mj)
        rows.append(row("Fink LSST diaSource", "LSSTCam", mjd=mj, filt=str(d.get("r:band", "")), ident=str(d.get("r:diaObjectId", "")),
                        sep=sep_arcsec(pos.ra, pos.dec, d["r:ra"], d["r:dec"]) if fnum(d.get("r:ra")) is not None else None, note=note))
    return R("found" if rows else "none", rows, note="radius %.0f arcsec; %d rows returned by the broker" % (rad, len(j)))


def a_fink_ztf(net, pos, radius=5.0):
    """Fink broker, ZTF alert stream cone search."""
    if pos.dec < -32:
        return R("n/a", note="ZTF does not observe south of Dec about -30; not queried")
    rad = max(radius, pos.drift_deg * 3600.0)
    r = net.post("https://api.ztf.fink-portal.org/api/v1/conesearch", json_body={"ra": pos.ra, "dec": pos.dec, "radius": rad, "columns": "i:objectId,i:ra,i:dec,i:jd,i:magpsf,i:fid", "output-format": "json"},
                 timeout=60, retries=1)
    rows = []
    for d in r.json():
        jd = fnum(d.get("i:jd"))
        rows.append(row("Fink ZTF alert", "ZTF", mjd=(jd - 2400000.5) if jd else None, filt=str(d.get("i:fid", "")), ident=str(d.get("i:objectId", "")),
                        sep=sep_arcsec(pos.ra, pos.dec, d["i:ra"], d["i:dec"]), note="magpsf %s" % d.get("i:magpsf")))
    return R("found" if rows else "none", rows, note="radius %.0f arcsec" % rad)


def a_antares(net, pos, radius=5.0):
    """ANTARES broker (NOIRLab) locus cone search."""
    rad = max(radius, pos.drift_deg * 3600.0)
    q = {"query": {"bool": {"filter": {"sky_distance": {"distance": "%.1f arcsec" % rad, "htm16": {"center": "%.6f %.6f" % (pos.ra, pos.dec)}}}}}}
    r = net.get("https://api.antares.noirlab.edu/v1/loci", params={"elasticsearch_query[locus_listing]": json.dumps(q), "page[limit]": 100}, timeout=90, retries=1)
    rows = []
    for d in r.json().get("data", []):
        a_ = d.get("attributes", {}); p_ = a_.get("properties", {})
        rows.append(row("ANTARES locus", "ZTF/LSST", mjd=fnum(p_.get("oldest_alert_observation_time")), ident=str(d.get("id")), sep=sep_arcsec(pos.ra, pos.dec, a_["ra"], a_["dec"]) if fnum(a_.get("ra")) is not None else None,
                        note="n alerts %s; newest MJD %s" % (p_.get("num_alerts"), p_.get("newest_alert_observation_time"))))
    return R("found" if rows else "none", rows, note="radius %.0f arcsec" % rad)


def a_needs_account(what, url, extra=""):
    def f(net, pos):
        st = ""
        if url:
            try:
                r = net.request("GET", url, timeout=40, retries=0, ok_status=(200, 301, 302, 400, 401, 403, 404))
                st = "anonymous request returned HTTP %s; " % r.status_code
            except ServiceError as e:
                st = "anonymous request failed (%s); " % str(e)[:80]
        return R("not_checked", note=st + extra)
    f.__doc__ = what
    return f


a_lasair = a_needs_account("Lasair broker (ZTF and LSST): cone search API needs an account token.", "https://lasair.lsst.ac.uk/api/cone/?ra=10&dec=10&radius=5&requestType=all",
                           "Lasair's API needs a personal token (free account). No account was created; not checked")
a_rubin_rsp = a_needs_account("Rubin Science Platform (DP1/DP2 catalogues and images): TAP needs data-rights login.", "https://data.lsst.cloud/api/tap/sync?REQUEST=doQuery&LANG=ADQL&QUERY=SELECT+TOP+1+*+FROM+tap_schema.schemas",
                              "Rubin data previews (DP1, DP2) are served only to logged-in data-rights holders through data.lsst.cloud; not checked. The public Rubin alert stream is covered by alerce_lsst and fink_lsst")
a_tns = a_needs_account("Transient Name Server: not queried (scripted access needs a registered bot API key).", "",
                        "TNS requires a registered bot/API key for scripted queries and blocks other scripted access; it was not queried in any form. Check by hand at https://www.wis-tns.org/search with the coordinates")
a_hsc_ssp = a_needs_account("Subaru HSC-SSP public data release (PDR3): catalogue/cutout services need a registered account.", "",
                            "HSC-SSP PDR3 SQL and cutout services need a (free) registered account; not checked. COSMOS HSC photometry is included in COSMOS2020 (irsa_cosmos2020) and in Euclid DR1 deep mosaics")


# ----------------------------------------------------------------------------- solar system: observer geometry, known objects, ITF
AU_KM = 149597870.7
_hz_cache = {}
_hz_lock = threading.Lock()


def observer_vector(net, observer, mjd, site="500"):
    """State (km, km/s; ICRF) of spacecraft `observer` (JPL Horizons id; -211 = Roman Space Telescope) relative to
    an Earth site (MPC observatory code; 500 = geocentre) at mjd (UTC treated as TDB: < 0.1 km/s * 70 s error)."""
    key = (str(observer), str(site), round(float(mjd), 2))
    with _hz_lock:
        if key in _hz_cache:
            return _hz_cache[key]
    r = net.get("https://ssd.jpl.nasa.gov/api/horizons.api", timeout=120,
                params={"format": "text", "COMMAND": "'%s'" % observer, "OBJ_DATA": "NO", "MAKE_EPHEM": "YES", "EPHEM_TYPE": "VECTORS", "CENTER": "'%s@399'" % site,
                        "TLIST": "'%.5f'" % (key[2] + 2400000.5), "REF_SYSTEM": "ICRF", "REF_PLANE": "FRAME", "VEC_TABLE": "2", "OUT_UNITS": "KM-S", "CSV_FORMAT": "YES", "VEC_CORR": "NONE"})
    m = re.search(r"\$\$SOE\s*(.*?)\$\$EOE", r.text, re.S)
    if not m:
        raise ServiceError("Horizons: no vector for %s from %s: %s" % (observer, site, re.sub(r"\s+", " ", r.text[-300:])))
    v = [float(x) for x in m.group(1).strip().split(",")[2:8]]
    with _hz_lock:
        _hz_cache[key] = v
    return v


def track_match(net, pos, ra, dec, mjd, site="500"):
    """Compare a detection made from Earth at (ra, dec, mjd) with a candidate measured from a spacecraft.
    The candidate's position at mjd is extrapolated linearly (rough); seen from Earth it is displaced from that by the
    parallax R_perp/distance along the sky direction of the spacecraft. Returns the detection's offset along that
    direction ('along', arcsec; >0 is the allowed side), across it ('cross'), and the distance (AU) that 'along' implies."""
    pr, pd, off = pos.predicted(mjd)
    xy = tan_xy(ra, dec, pr, pd)
    dE, dN = xy[0] * 3600.0, xy[1] * 3600.0
    if not pos.observer:
        return {"along": math.hypot(dE, dN), "cross": 0.0, "delta_au": None, "pa_par": None, "par_1au": 0.0}
    R = observer_vector(net, pos.observer, mjd, site)
    a, d = math.radians(pr), math.radians(pd)
    e = (-math.sin(a), math.cos(a), 0.0); n = (-math.sin(d) * math.cos(a), -math.sin(d) * math.sin(a), math.cos(d))
    RE = sum(R[i] * e[i] for i in range(3)); RN = sum(R[i] * n[i] for i in range(3))
    rp = math.hypot(RE, RN)
    pE, pN = RE / rp, RN / rp
    along = dE * pE + dN * pN; cross = dE * pN - dN * pE
    return {"along": along, "cross": cross, "delta_au": (rp / math.radians(along / 3600.0) / AU_KM) if along > 0 else None,
            "pa_par": math.degrees(math.atan2(pE, pN)) % 360.0, "par_1au": math.degrees(rp / AU_KM) * 3600.0}


def track_positions(net, pos, mjd, dists=(None, 60.0, 45.0, 36.7, 30.0, 25.0, 20.0, 15.0), dpas=(-20.0, 0.0, 20.0), site="500"):
    """Predicted Earth-based positions of a moving candidate at mjd: linear motion as measured (PA varied by dpas, a rough
    guide only) plus, for a spacecraft observer, the parallax for a set of assumed distances (AU; None = infinity)."""
    out = []
    for dpa in dpas:
        p2 = Pos(pos.id, pos.ra, pos.dec, pos.utc, pos.rate, (pos.pa or 0.0) + dpa, pos.window, pos.observer)
        pr, pd, off = p2.predicted(mjd)
        if not pos.observer:
            out.append(("PA%+.0f" % dpa, pr, pd)); continue
        R = observer_vector(net, pos.observer, mjd, site)
        a, d = math.radians(pr), math.radians(pd)
        e = (-math.sin(a), math.cos(a), 0.0); n = (-math.sin(d) * math.cos(a), -math.sin(d) * math.sin(a), math.cos(d))
        RE = sum(R[i] * e[i] for i in range(3)); RN = sum(R[i] * n[i] for i in range(3))
        for D in dists:
            k = 0.0 if D is None else math.degrees(1.0 / (D * AU_KM))
            out.append(("PA%+.0f/D=%s" % (dpa, "inf" if D is None else "%gAU" % D), pr + RE * k / math.cos(d), pd + RN * k))
    return out


def _hms(ra, dec):
    h = ra / 15.0; hh = int(h); mm = int((h - hh) * 60); ss = (h - hh - mm / 60.0) * 3600
    sg = "M" if dec < 0 else ""; ad = abs(dec); dd = int(ad); dm = int((ad - dd) * 60); ds = (ad - dd - dm / 60.0) * 3600
    return "%02d-%02d-%05.2f" % (hh, mm, ss), "%s%02d-%02d-%04.1f" % (sg, dd, dm, ds)


def a_jpl_sbident(net, pos, hw=0.25):
    """JPL Small-Body Identification API: known small bodies within +-0.25 deg of the position at the given time, as
    seen from the actual observer (for Roman: geocentric state from JPL Horizons, id -211, so L2 parallax is handled)."""
    if pos.mjd is None:
        return R("n/a", note="needs an observation time (utc); not queried")
    ra_s, dec_s = _hms(pos.ra, pos.dec)
    params = {"obs-time": mjd_to_iso(pos.mjd).replace("T", "_"), "fov-ra-center": ra_s, "fov-dec-center": dec_s, "fov-ra-hwidth": hw, "fov-dec-hwidth": hw,
              "two-pass": "true", "suppress-first-pass": "true", "mag-required": "false", "req-elem": "false"}
    if pos.observer:
        v = observer_vector(net, pos.observer, pos.mjd, "500")
        params["xobs"] = ",".join("%.9E" % x for x in v)
        who = "observer = Horizons %s (geocentric distance %.0f km)" % (pos.observer, math.sqrt(sum(x * x for x in v[:3])))
    else:
        params["mpc-code"] = "500"; who = "geocentric"
    r = net.get("https://ssd-api.jpl.nasa.gov/sb_ident.api", params=params, timeout=600, retries=1)
    j = r.json()
    rows = []
    for d in j.get("data_second_pass", []) or []:
        sp = fnum(d[5]) if len(d) > 5 else None
        rows.append(row("JPL SB-ident known object", "", date=mjd_to_iso(pos.mjd), ident=d[0], sep=sp,
                        note="RA %s Dec %s; offsets (RA,Dec) %s,%s arcsec; V %s; rates (RA*cosDec, Dec) %s, %s arcsec/h; %s" % (d[1], d[2], d[3], d[4], d[6] if len(d) > 6 else "", d[7] if len(d) > 7 else "", d[8] if len(d) > 8 else "", who)))
    rows.sort(key=lambda r_: float(r_["sep_arcsec"] or 1e9))
    near = rows[0]["sep_arcsec"] if rows else ""
    return R("found" if rows else "none", rows, note="%s; %d known objects in a +-%.2f deg box; nearest %s arcsec. 'found' means known objects are in the box, not that one matches" % (who, len(rows), hw, near))


def a_mpc_mpchecker(net, pos, radius_arcmin=30):
    """Minor Planet Center MPChecker (geocentric, code 500): known objects within 30 arcmin at the given time.
    Geocentric only: for a spacecraft observer the positions are displaced by parallax, so this is context."""
    if pos.mjd is None:
        return R("n/a", note="needs an observation time (utc); not queried")
    iso = mjd_to_iso(pos.mjd)
    day = int(iso[8:10]) + (pos.mjd % 1.0)
    h = pos.ra / 15.0; hh = int(h); mm = int((h - hh) * 60); ss = (h - hh - mm / 60.0) * 3600
    ad = abs(pos.dec); dd = int(ad); dm = int((ad - dd) * 60); ds = (ad - dd - dm / 60.0) * 3600
    data = {"year": iso[:4], "month": iso[5:7], "day": "%.2f" % day, "which": "pos", "ra": "%02d %02d %05.2f" % (hh, mm, ss), "decl": "%s%02d %02d %04.1f" % ("-" if pos.dec < 0 else "+", dd, dm, ds),
            "TextArea": "", "radius": str(radius_arcmin), "limit": "26.0", "oc": "500", "sort": "d", "mot": "h", "tmot": "s", "pdes": "u", "needed": "f", "ps": "n", "type": "p"}
    r = net.post("https://www.minorplanetcenter.net/cgi-bin/mpcheck.cgi", data=data, timeout=180)
    m = re.search(r"<pre>(.*?)</pre>", r.text, re.S)
    rows = []
    if m:
        for line in re.sub(r"<[^>]*>", "", m.group(1)).splitlines():
            mm_ = re.match(r"\s*(.{24})\s+(\d\d \d\d \d\d\.\d)\s+([-+]\d\d \d\d \d\d)\s+([\d.]+)\s+([\d.]+)([EW])\s+([\d.]+)([NS])\s+(\S+)\s+(\S+)", line)
            if not mm_:
                continue
            de = float(mm_.group(5)) * (1 if mm_.group(6) == "E" else -1); dn = float(mm_.group(7)) * (1 if mm_.group(8) == "N" else -1)
            rows.append(row("MPChecker known object (geocentric)", "", date=iso, ident=mm_.group(1).strip(), sep=math.hypot(de, dn) * 60.0,
                            note="V %s; offset %+.1f' E %+.1f' N; motion/h RA %s Dec %s (geocentric; spacecraft parallax NOT applied)" % (mm_.group(4), de, dn, mm_.group(9), mm_.group(10))))
    elif "No known minor planets" not in r.text and "found in the" not in r.text:
        raise ServiceError("MPChecker: unexpected answer: " + re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", r.text))[:200])
    return R("found" if rows else "none", rows, note="geocentric, radius %d arcmin, V < 26; %d objects" % (radius_arcmin, len(rows)))


_itf = {"path": None, "lock": threading.Lock(), "err": None}


def _itf_file(net):
    with _itf["lock"]:
        if _itf["path"] or _itf["err"]:
            if _itf["err"]:
                raise ServiceError(_itf["err"])
            return _itf["path"]
        import atexit, shutil, tempfile
        os.makedirs(CACHE, exist_ok=True)
        for old in os.listdir(CACHE):     # temporary copies left by a run that was killed (older than 2 h)
            po = os.path.join(CACHE, old)
            if old.startswith("itf_tmp_") and time.time() - os.path.getmtime(po) > 7200:
                shutil.rmtree(po, True)
        tmp = tempfile.mkdtemp(prefix="itf_tmp_", dir=CACHE)
        atexit.register(shutil.rmtree, tmp, True)
        p = os.path.join(tmp, "itf.txt.gz")
        try:
            r = net.get("https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz", timeout=600, stream=True)
            with open(p, "wb") as f:
                for ch in r.iter_content(1 << 20):
                    f.write(ch)
        except Exception as e:
            _itf["err"] = "ITF download failed: %s" % str(e)[:200]
            raise ServiceError(_itf["err"])
        _itf["path"] = p
        return p


def a_mpc_itf(net, pos, radius_deg=0.6):
    """Minor Planet Center Isolated Tracklet File: unlinked tracklets observed within the time window and within 0.6 deg
    (+ drift) of the position. The file (about 130 MB) is downloaded to a temporary directory and deleted on exit.
    Each observation is annotated with its place on the parallax track of the candidate."""
    if pos.mjd is None:
        return R("n/a", note="needs an observation time (utc); not queried")
    import gzip
    p = _itf_file(net)
    days = set()
    k = pos.mjd - pos.window
    while k <= pos.mjd + pos.window + 1:
        iso = mjd_to_iso(math.floor(k)); days.add("%s %s %s" % (iso[:4], iso[5:7], iso[8:10])); k += 1
    rad = radius_deg + pos.drift_deg
    nwin = 0; hits = []
    with gzip.open(p, "rt", errors="replace") as f:
        for line in f:
            if line[15:25] not in days:
                continue
            try:
                mj = iso_to_mjd("%s-%s-%s" % (line[15:19], line[20:22], line[23:25])) + float("0" + line[25:32].strip())
                if abs(mj - pos.mjd) > pos.window:
                    continue
                nwin += 1
                ra = (float(line[32:34]) + float(line[35:37]) / 60.0 + float(line[38:44]) / 3600.0) * 15.0
                dec = (float(line[45:47]) + float(line[48:50]) / 60.0 + float(line[51:56]) / 3600.0) * (-1 if line[44] == "-" else 1)
            except ValueError:
                continue
            if abs(dec - pos.dec) > rad or sep_arcsec(pos.ra, pos.dec, ra, dec) > rad * 3600:
                continue
            hits.append((line[0:12].strip(), mj, ra, dec, line[65:71].strip(), line[77:80]))
    if pos.id == "control":
        return R("found" if nwin else "none", [row("MPC ITF", "", ident="%d observations" % nwin, note="CONTROL: number of ITF observations anywhere on the sky inside the time window")],
                 note="%d ITF observations inside the time window over the whole sky" % nwin)
    rows = []
    for trk, mj, ra, dec, mag, code in hits:
        note = "obs code %s; mag %s" % (code, mag)
        try:
            tm = track_match(net, pos, ra, dec, mj, "500")
            note += " | track: along=%+.1f cross=%+.1f arcsec%s" % (tm["along"], tm["cross"], (" -> distance %.2f AU if the same object" % tm["delta_au"]) if tm["delta_au"] else "")
        except Exception as e:
            note += " | track not computed: %s" % str(e)[:60]
        rows.append(row("MPC ITF tracklet observation", code, mjd=mj, filt=mag[-1:] if mag[-1:].isalpha() else "", ident=trk, sep=sep_arcsec(pos.ra, pos.dec, ra, dec), note=note))
    return R("found" if rows else "none", rows, note="%d ITF observations on the whole sky inside the +-%.0f d window; %d within %.2f deg of the position. Parallax handled by the 'track' annotation "
                                                    "(geocentre used for the Earth site)" % (nwin, pos.window, len(rows), rad))


def EXTRA_REGISTRY(C, cosmos):
    q3c273 = C(187.27792, 2.05239)
    mov = C(100.0, 23.2, "2026-12-08T03:00:00", 1.0, 270.0)
    return [
        ("noirlab_archive", a_noirlab_archive, C(150.11917, 2.20583), "COSMOS centre (DECam certain)"),
        ("datalab_tap", a_datalab, C(52.0, -28.0), "a DES DR2 / LS DR10 field"),
        ("legacysurvey", a_legacysurvey, cosmos, "COSMOS centre"),
        ("eso", a_eso, cosmos, "COSMOS centre (UltraVISTA / VST certain)"),
        ("cadc", a_cadc, cosmos, "COSMOS centre (CFHT certain)"),
        ("ssois", a_ssois, None, ""),
        ("smoka", a_smoka, None, ""),
        ("alerce_ztf", a_alerce_ztf, C(133.70365, 20.10851), "OJ 287 (variable blazar with ZTF alerts)"),
        ("alerce_lsst", a_alerce_lsst, C(150.22135, 2.37278, "2026-12-08T02:54:00", 1.0, 223.0), "COSMOS deep-drilling field on a night with LSST alerts"),
        ("fink_lsst", a_fink_lsst, C(150.22135, 2.37278, "2026-12-08T02:54:00", 1.0, 223.0), "COSMOS deep-drilling field on a night with LSST alerts"),
        ("fink_ztf", a_fink_ztf, C(133.70365, 20.10851), "OJ 287 (variable blazar with ZTF alerts)"),
        ("antares", a_antares, C(133.70365, 20.10851), "OJ 287 (variable blazar with ZTF alerts)"),
        ("lasair", a_lasair, None, ""),
        ("rubin_rsp", a_rubin_rsp, None, ""),
        ("tns", a_tns, None, ""),
        ("hsc_ssp", a_hsc_ssp, None, ""),
        ("gaia", a_gaia, q3c273, "3C 273"),
        ("euclid_esa", a_euclid_esa, C(58.66285, -49.38281), "Euclid Deep Field South"),
        ("xmm_xsa", a_xmm_xsa, cosmos, "COSMOS centre"),
        ("heasarc", a_heasarc, cosmos, "COSMOS centre (XMM/Chandra certain)"),
        ("chandra_csc", a_chandra_csc, C(187.27792, 2.05239), "3C 273"),
        ("erosita_dr1", a_erosita, q3c273, "3C 273 (l=290)"),
        ("ned", a_ned, q3c273, "3C 273"),
        ("simbad", a_simbad, q3c273, "3C 273"),
        ("vizier", a_vizier, q3c273, "3C 273"),
        ("casda", a_casda, C(187.27792, 2.05239), "3C 273 (RACS certain)"),
        ("jpl_sbident", a_jpl_sbident, mov, "ecliptic field at RA 100 Dec +23.2 seen from Roman"),
        ("mpc_mpchecker", a_mpc_mpchecker, mov, "ecliptic field at RA 100 Dec +23.2"),
        ("mpc_itf", a_mpc_itf, mov, "whole-sky count of ITF observations in the time window"),
    ]


# ----------------------------------------------------------------------------- registry and runner
def registry():
    """(name, function, control position, what the control is). Controls are positions where data certainly exist."""
    C = lambda ra, dec, utc=None, rate=None, pa=None: Pos("control", ra, dec, utc, rate, pa)
    cosmos = C(150.11917, 2.20583)
    reg = [
        ("roman_bucket", a_roman_bucket, C(150.24031, 2.35219), "centre of Roman sky cell 149p03x31y42 (COSMOS), which has public L3 coadds"),
        ("mast_caom", a_mast_caom, cosmos, "COSMOS centre (HST/GALEX/TESS certain)"),
        ("mast_ps1", a_mast_ps1, cosmos, "COSMOS centre"),
        ("mast_tess", a_mast_tess, C(270.0, 66.56), "north ecliptic pole (TESS CVZ)"),
        ("irsa_obscore", a_irsa_obscore, cosmos, "COSMOS centre"),
        ("irsa_ztf", a_irsa_ztf, cosmos, "COSMOS centre"),
        ("irsa_wise_2mass", a_irsa_wise_2mass, C(187.27792, 2.05239), "3C 273"),
        ("irsa_euclid_cat", a_irsa_euclid_cat, C(58.66285, -49.38281), "a catalogued galaxy in Euclid Deep Field South"),
        ("irsa_cosmos2020", a_irsa_cosmos, cosmos, "COSMOS centre"),
    ]
    reg += EXTRA_REGISTRY(C, cosmos) if "EXTRA_REGISTRY" in globals() else []
    return reg


def run_one(net, name, func, pos, tag):
    net.context("%s:%s" % (tag, name))
    t0 = time.time()
    try:
        res = func(net, pos)
    except ServiceError as e:
        res = R("failed", error=str(e)[:400])
    except Exception as e:
        res = R("failed", error="%s: %s" % (type(e).__name__, str(e)[:300]))
        net.log("# EXCEPTION %s %s\n# %s" % (tag, name, traceback.format_exc().replace("\n", "\n# ")))
    res["seconds"] = round(time.time() - t0, 1)
    net.context("-")
    return res


def summarise(pos, name, res, control):
    rows = res["rows"]
    mj = sorted(float(r["mjd"]) for r in rows if r.get("mjd"))
    deep = [r for r in rows if r.get("depth_mag")]
    best = max(deep, key=lambda r: float(r["depth_mag"])) if deep else None
    nwin = ""
    if pos.mjd is not None:
        nwin = sum(1 for r in rows if r.get("mjd") and abs(float(r["mjd"]) - pos.mjd) <= pos.window)
    status = res["status"]
    if status == "none" and control is not None and control != "pass":
        status = "none_unverified"
    return {"pos_id": pos.id, "archive": name, "status": status, "n": len(rows), "date_min": mjd_to_iso(mj[0])[:10] if mj else "",
            "date_max": mjd_to_iso(mj[-1])[:10] if mj else "", "n_in_window": nwin,
            "deepest": ("%s %s %s %s" % (best["depth_mag"], best["survey"], best["filter"], best["date_utc"][:10])).strip() if best else "",
            "control": control or "", "seconds": res.get("seconds", ""), "note": res.get("note", ""), "error": res.get("error", "")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("radec", nargs="*", help="RA DEC in ICRS degrees (single position mode)")
    ap.add_argument("--csv"); ap.add_argument("--out", default=os.path.join(ROOT, "work", "archives"))
    ap.add_argument("--id", default="pos"); ap.add_argument("--utc"); ap.add_argument("--rate", type=float); ap.add_argument("--pa", type=float)
    ap.add_argument("--observer", default="-211", help="JPL Horizons id of the spacecraft that measured the candidate (-211 = Roman; 'none' = Earth)")
    ap.add_argument("--window", type=float, default=3.0, help="half-width in days of the time window used when a utc is given")
    ap.add_argument("--only"); ap.add_argument("--skip"); ap.add_argument("--no-controls", action="store_true")
    ap.add_argument("--threads", type=int, default=3, help="worker threads (max 4; the Roman bucket function uses 2 more briefly, so 3 keeps the total at 4)"); ap.add_argument("--list", action="store_true")
    ap.add_argument("--update", action="store_true", help="with --only: replace only those archives' rows in the existing output files (e.g. to retry services that failed)")
    a = ap.parse_args(argv)
    reg = registry()
    if a.list:
        for name, f, c, what in reg:
            print("%-18s %s" % (name, (f.__doc__ or "").strip().split("\n")[0]))
        return 0
    only = set(a.only.split(",")) if a.only else None
    skip = set(a.skip.split(",")) if a.skip else set()
    reg = [x for x in reg if (only is None or x[0] in only) and x[0] not in skip]
    positions = []
    if a.csv:
        for d in csv.DictReader(open(a.csv)):
            d = dict((k.strip().lower(), (v or "").strip()) for k, v in d.items() if k)
            positions.append(Pos(d["id"], d["ra"], d["dec"], d.get("utc") or None, d.get("rate_arcsec_h") or None, d.get("pa_deg") or None, a.window, d.get("observer") or a.observer))
    elif len(a.radec) == 2:
        positions.append(Pos(a.id, a.radec[0], a.radec[1], a.utc, a.rate, a.pa, a.window, a.observer))
    else:
        ap.error("give --csv FILE or RA DEC")
    os.makedirs(a.out, exist_ok=True)
    net = Net(os.path.join(a.out, "queries.log"))
    nthr = max(1, min(4, a.threads))
    controls = {}
    with ThreadPoolExecutor(nthr) as ex:
        futs = {}
        if not a.no_controls:
            for name, f, c, what in reg:
                if c is not None:
                    futs[("control", name)] = ex.submit(run_one, net, name, f, c, "CONTROL")
        for pos in positions:
            for name, f, c, what in reg:
                futs[(pos.id, name)] = ex.submit(run_one, net, name, f, pos, pos.id)
        results = dict((k, v.result()) for k, v in futs.items())
    for name, f, c, what in reg:
        if a.no_controls or c is None:
            controls[name] = None; continue
        res = results[("control", name)]
        controls[name] = "pass" if res["status"] == "found" else "FAIL(%s%s)" % (res["status"], (": " + res["error"][:120]) if res["error"] else "")
        net.log("# POSITIVE CONTROL %s at %s (RA %.5f Dec %.5f): %s, %d rows, %.0f s" % (name, what, c.ra, c.dec, controls[name], len(res["rows"]), res["seconds"]))
    summ = []
    for pos in positions:
        allrows = []
        for name, f, c, what in reg:
            res = results[(pos.id, name)]
            for r in res["rows"]:
                r = dict(r); r["pos_id"] = pos.id; r["archive"] = name
                r["dt_days"] = ("%.3f" % (float(r["mjd"]) - pos.mjd)) if (pos.mjd is not None and r.get("mjd")) else ""
                if pos.mjd is not None and r.get("mjd") and abs(float(r["mjd"]) - pos.mjd) <= pos.window and pos.rate:
                    p = pos.predicted(float(r["mjd"]))
                    r["note"] += " | linear-motion guess: offset %+.0f arcsec along PA %.0f -> RA %.5f Dec %.5f (rough)" % (p[2], pos.pa, p[0], p[1])
                allrows.append(r)
            s = summarise(pos, name, res, controls[name])
            summ.append(s)
            net.log("# RESULT %s %s: %s n=%d %s %s" % (pos.id, name, s["status"], s["n"], s["note"][:200], ("ERROR " + s["error"][:300]) if s["error"] else ""))
        cp = os.path.join(a.out, "%s_coverage.csv" % pos.id)
        if a.update and os.path.exists(cp):   # keep the rows of archives that were not queried again
            done = set(x[0] for x in reg)
            allrows = [r for r in csv.DictReader(open(cp)) if r.get("archive") not in done] + allrows
        with open(cp, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore"); w.writeheader(); w.writerows(allrows)
    sp = os.path.join(a.out, "summary.csv")
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for s_ in summ:
        s_["checked_utc"] = now
    shown = list(summ)
    if a.update and os.path.exists(sp):
        new = set((s_["pos_id"], s_["archive"]) for s_ in summ)
        old = [r for r in csv.DictReader(open(sp)) if (r.get("pos_id"), r.get("archive")) not in new]
        order = [x[0] for x in registry()]
        summ = sorted(old + summ, key=lambda r: (r["pos_id"], order.index(r["archive"]) if r["archive"] in order else 999))
    with open(sp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0].keys()), extrasaction="ignore", restval=""); w.writeheader(); w.writerows(summ)
    for s in shown:
        print("%-6s %-18s %-16s n=%-5s %s..%s win=%s ctrl=%s %s" % (s["pos_id"], s["archive"], s["status"], s["n"], s["date_min"], s["date_max"], s["n_in_window"], s["control"], (s["error"] or s["note"])[:90]))
    print("wrote", sp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
