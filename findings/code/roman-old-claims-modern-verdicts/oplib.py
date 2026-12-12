"""Shared helpers for the old-papers agent ("old claim, modern verdict" tests against Roman commissioning images).

Logged read-only queries (SIMBAD TAP at the Harvard mirror, VizieR asu-tsv at the CfA mirror, Gaia TAP, ADS scans),
the Roman imaging footprint (every detector outline of every imaging exposure, rebuilt from the exposure index and
focal-plane template of the Trapezium agent, which are only read), old-equinox precession, tangent-plane helpers.

Inputs : work/trapezium/allfields/exposures.csv, focal_plane_template.json (read-only)
Outputs: work/oldpapers/queries/* (raw responses + QUERY_LOG.jsonl), work/oldpapers/footprint_polys.npz (cache)
Run    : not run directly.

No identifying information is sent: generic User-Agent, no account, no key.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, json, time, datetime, re, hashlib
import numpy as np
import pandas as pd
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "oldpapers")
QDIR = os.path.join(W, "queries")
LOG = os.path.join(QDIR, "QUERY_LOG.jsonl")
AF = os.path.join(ROOT, "work", "trapezium", "allfields")
UA = {"User-Agent": "astro-research-script/1.0"}
SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
VIZIER = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.idia.ac.za/viz-bin/asu-tsv"]
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
os.makedirs(QDIR, exist_ok=True)
_s = requests.Session(); _s.headers.update(UA)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _log(rec):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


def fetch(url, tag, ext, params=None, data=None, timeout=300, force=False, retries=3, okfn=None):
    """GET (or POST when data is given); response saved verbatim under queries/<tag>.<ext>; logged.  Returns path or None."""
    out = os.path.join(QDIR, tag + "." + ext)
    if os.path.exists(out) and not force:
        return out
    t = utc(); err = None; r = None
    for a in range(retries):
        try:
            r = _s.post(url, data=data, timeout=timeout) if data is not None else _s.get(url, params=params, timeout=timeout)
            if r.status_code == 200 and (okfn is None or okfn(r)):
                break
            err = "HTTP %s" % r.status_code
        except Exception as e:
            err = repr(e)[:300]; r = None
        time.sleep(3 * (a + 1))
    ok = r is not None and r.status_code == 200 and (okfn is None or okfn(r))
    if ok:
        with open(out, "wb") as f:
            f.write(r.content)
    _log(dict(utc=t, url=url, params=params, data=(data if data is None or len(str(data)) < 3000 else str(data)[:3000]), tag=tag,
              status=(r.status_code if r is not None else None), ok=bool(ok), bytes=(len(r.content) if r is not None else 0), error=None if ok else err))
    return out if ok else None


def simbad(adql, tag, force=False, timeout=600):
    """Synchronous ADQL on the Harvard SIMBAD mirror.  Returns DataFrame (None on failure)."""
    p = fetch(SIMBAD_TAP, tag, "csv", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql, "MAXREC": "2000000"},
              timeout=timeout, force=force, okfn=lambda r: "QUERY_STATUS\" value=\"ERROR" not in r.text[:3000] and not r.text.lstrip().startswith("<"))
    if p is None:
        return None
    try:
        return pd.read_csv(p)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def gaia(adql, tag, force=False, timeout=600):
    p = fetch(GAIA_TAP, tag, "csv", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=timeout, force=force,
              okfn=lambda r: not r.text.lstrip().startswith("<"))
    return None if p is None else pd.read_csv(p)


def parse_tsv(text):
    """asu-tsv response -> {table: DataFrame of str}, info lines."""
    tables = {}; info = []; name = None; header = None; rows = []; state = 0

    def flush():
        nonlocal header, rows
        if name is not None and header is not None:
            df = pd.DataFrame(rows, columns=header) if rows else pd.DataFrame(columns=header)
            tables[name] = pd.concat([tables[name], df]) if name in tables else df
        header = None; rows = []
    for line in text.split("\n"):
        if line.startswith("#"):
            if line.startswith("#Name:"):
                flush(); name = line.split(":", 1)[1].strip(); state = 0
            elif line.startswith("#INFO") or line.startswith("#++++") or "rror" in line:
                info.append(line.strip())
            continue
        if not line.strip():
            if header is not None and state == 3:
                flush(); state = 0
            continue
        if name is None:
            continue
        if state == 0:
            header = line.split("\t"); state = 1
        elif state == 1:
            state = 2
        elif state == 2:
            state = 3
        else:
            rows.append((line.split("\t") + [""] * len(header))[:len(header)])
    flush()
    return tables, info


def vizier(source, tag, extra=None, force=False, timeout=900):
    """Whole table (or constrained) through asu-tsv, all columns plus computed J2000 degrees.  Returns (tables, info)."""
    params = {"-source": source, "-out.max": "unlimited", "-out.all": "1", "-out.add": "_RAJ2000,_DEJ2000", "-oc.form": "d"}
    if extra:
        params.update(extra)
    for host in VIZIER:
        p = fetch(host, tag, "tsv", params=params, timeout=timeout, force=force, okfn=lambda r: "#Name:" in r.text or "#RESOURCE" in r.text or len(r.text) > 200)
        if p is not None:
            return parse_tsv(open(p, encoding="utf8", errors="replace").read())
    return {}, ["FAILED on all hosts"]


# ----------------------------------------------------------------------------- geometry
def tan_forward(ra, dec, ra0, dec0):
    """Gnomonic projection: arcsec east, north of (ra0, dec0)."""
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    x = np.cos(dec) * np.sin(ra - a0) / c
    y = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c
    return np.degrees(x) * 3600.0, np.degrees(y) * 3600.0


def tan_inverse(x, y, ra0, dec0):
    x = np.radians(np.asarray(x, float) / 3600.0); y = np.radians(np.asarray(y, float) / 3600.0); a0 = np.radians(ra0); d0 = np.radians(dec0)
    rho = np.hypot(x, y); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, y * np.sin(c) * np.cos(d0) / rho, 0.0))
        ra = a0 + np.arctan2(x * np.sin(c), rho * np.cos(d0) * np.cos(c) - y * np.sin(d0) * np.sin(c))
    return np.degrees(ra) % 360.0, np.degrees(dec)


def sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(lambda v: np.radians(np.asarray(v, float)), (ra1, dec1, ra2, dec2))
    h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * 3600.0


def pa_sep(ra1, dec1, ra2, dec2):
    """Position angle (deg east of north) and separation (arcsec) of 2 relative to 1."""
    x, y = tan_forward(ra2, dec2, ra1, dec1)
    return float(np.degrees(np.arctan2(x, y)) % 360.0), float(np.hypot(x, y))


def precess(ra, dec, equinox, fk4=True):
    """Mean place at Besselian `equinox` (FK4, no E-terms removed: old visual catalogues) -> ICRS degrees.  Arrays allowed."""
    from astropy.coordinates import SkyCoord, FK4, FK5
    import astropy.units as u
    from astropy.time import Time
    fr = FK4(equinox=Time(equinox, format="byear"), obstime=Time(equinox, format="byear")) if fk4 else FK5(equinox=Time(equinox, format="jyear"))
    c = SkyCoord(np.asarray(ra, float) * u.deg, np.asarray(dec, float) * u.deg, frame=fr).icrs
    return c.ra.deg, c.dec.deg


def unit(ra, dec):
    a = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]


# ----------------------------------------------------------------------------- footprint
SPEC = ("grism", "prism")
_fp = None


class Footprint:
    """All detector outlines of all imaging exposures (from the Trapezium agent's exposure index and template)."""

    def __init__(self):
        cache = os.path.join(W, "footprint_polys.npz")
        e = pd.read_csv(os.path.join(AF, "exposures.csv"))
        e = e[(e.exposure_type == "WFI_IMAGE") & ~e.filt.isin(SPEC) & np.isfinite(e.ra_ref)].reset_index(drop=True)
        self.e = e
        if os.path.exists(cache):
            z = np.load(cache); self.polys = z["polys"]; self.who = z["who"]; self.det = z["det"]
        else:
            T = json.load(open(os.path.join(AF, "focal_plane_template.json")))["template"]
            out = []; who = []; det = []
            for n, r in enumerate(e.itertuples()):
                t = np.radians(r.roll_ref); c, s = np.cos(t), np.sin(t)
                for d in str(r.dets).split():
                    P = np.array(T[r.refdet]["wfi%02d" % int(d)]); X = P[:, 0] * c + P[:, 1] * s; Y = -P[:, 0] * s + P[:, 1] * c
                    ra, dec = tan_inverse(X, Y, r.ra_ref, r.dec_ref)
                    out.append(np.c_[ra, dec]); who.append(n); det.append(int(d))
            self.polys = np.array(out); self.who = np.array(who); self.det = np.array(det)
            np.savez_compressed(cache, polys=self.polys, who=self.who, det=self.det)
        from scipy.spatial import cKDTree
        cen = unit(self.polys[:, :, 0].ravel(), self.polys[:, :, 1].ravel()).reshape(len(self.polys), 4, 3).mean(axis=1)
        cen /= np.linalg.norm(cen, axis=1)[:, None]
        self.tree = cKDTree(cen)
        self.rmax = 2 * np.sin(np.radians(330.0 / 3600.0) / 2)          # half-diagonal of a detector is ~318"

    def covering(self, ra, dec, margin=3.0):
        """Indices of detector outlines containing the point at least `margin` arcsec inside."""
        idx = np.array(self.tree.query_ball_point(unit(ra, dec)[0], self.rmax), int)
        if len(idx) == 0:
            return idx
        P = self.polys[idx]
        X, Y = tan_forward(P[:, :, 0], P[:, :, 1], ra, dec)                # (n, 4)
        Xb = np.roll(X, -1, axis=1); Yb = np.roll(Y, -1, axis=1)
        nx = -(Yb - Y); ny = (Xb - X); L = np.hypot(nx, ny); nx /= L; ny /= L
        c = nx * X + ny * Y                                                 # edge line: n.p = c
        sgn = np.sign(nx * X.mean(axis=1)[:, None] + ny * Y.mean(axis=1)[:, None] - c)
        dist = sgn * (0.0 - c)                                              # signed distance of the point (origin) inside each edge
        return idx[(dist >= margin).all(axis=1)]

    def count(self, ra, dec, margin=3.0):
        return np.array([len(self.covering(a, d, margin)) for a, d in zip(np.atleast_1d(ra), np.atleast_1d(dec))])

    def summary(self, ra, dec, margin=3.0):
        """dict(n, filters, programs, first, last, max_exptime) for one position."""
        k = self.covering(ra, dec, margin)
        if len(k) == 0:
            return dict(n=0, filters="", programs="", first="", last="", ndates=0, max_exptime=0.0)
        e = self.e.iloc[self.who[k]]
        return dict(n=len(k), filters=" ".join(sorted(set(e.filt))), programs=" ".join(str(p) for p in sorted(set(e.prog))),
                    first=e.start.min()[:10], last=e.start.max()[:10], ndates=e.start.str[:10].nunique(), max_exptime=float(e.exptime.max()))

    def exposures(self, ra, dec, margin=3.0):
        k = self.covering(ra, dec, margin)
        e = self.e.iloc[self.who[k]].copy(); e["det"] = self.det[k]
        return e.reset_index(drop=True)


def footprint():
    global _fp
    if _fp is None:
        _fp = Footprint()
    return _fp


def field_table():
    return pd.read_csv(os.path.join(ROOT, "work/trapezium/deliverables/allfields/fields.csv"))


def nearest_field(ra, dec):
    f = field_table()
    s = sep_arcsec(ra, dec, f.ra.values, f.dec.values)
    k = int(np.argmin(s)); return int(f.field.iloc[k]), (f.name.iloc[k] if isinstance(f.name.iloc[k], str) else ""), float(s[k] / 3600.0)
