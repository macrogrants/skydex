"""External catalogue lookups (anonymous, read-only; generic client name; nothing but coordinates is sent).
vizier_cone(): one VizieR table around a position.  check_position(): a fixed list of catalogues, each queried at the match radius and,
when nothing is returned, at a control radius (default 180 arcsec) to tell "no source here" from "catalogue does not cover this sky";
a failed request is recorded as FAILED, never as "none".  Every reply is cached and every request logged with its UTC time."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import io, json, time, datetime, hashlib, numpy as np, pandas as pd, requests
UA = {"User-Agent": "astro-catalogue-check/1.0"}
# the CDS (Strasbourg) VizieR and SIMBAD front ends answered "Page unavailable" (HTTP 404) on 2026-12-12; the CfA mirrors are tried first
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
VIZ_ALT = "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"
CACHE = "work/tde/ext/cache"; LOG = "work/tde/ext/queries.log"
def _log(s):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "a").write("%s %s\n" % (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), s))
def _get(url, params, tag, timeout=90, tries=3):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5((url + json.dumps(params, sort_keys=True)).encode()).hexdigest(); f = "%s/%s_%s.txt" % (CACHE, tag.replace("/", "_"), key)
    if os.path.exists(f): return open(f).read(), "cached"
    err = None
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=(15, timeout))
            _log("GET %s %s -> %d, %d bytes" % (url, json.dumps(params), r.status_code, len(r.content)))
            if r.status_code == 200: open(f, "w").write(r.text); return r.text, "ok"
            err = "HTTP %d" % r.status_code
        except Exception as e: err = repr(e)[:80]; _log("GET %s %s -> FAILED %s" % (url, json.dumps(params), err))
        time.sleep(3 * (k + 1))
    return None, "FAILED " + str(err)
def vizier_cone(source, ra, dec, radius, maxrows=200, allcols=True):
    p = {"-source": source, "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%.2f" % radius, "-out.max": str(maxrows), "-out.add": "_r,_RAJ2000,_DEJ2000", "-sort": "_r"}
    if allcols: p["-out.all"] = "1"
    txt, st = _get(VIZ, p, "viz_" + source, tries=2)
    if txt is None: txt, st = _get(VIZ_ALT, p, "viz_" + source, tries=1)
    if txt is None: return None, st
    lines = [l for l in txt.split("\n") if l and not l.startswith("#")]
    if len(lines) < 4: return pd.DataFrame(), st
    hdr = lines[0].split("\t"); rows = [l.split("\t") for l in lines[3:] if l.count("\t") == len(hdr) - 1]
    t = pd.DataFrame(rows, columns=hdr)
    for c in t.columns:
        v = pd.to_numeric(t[c].str.strip(), errors="coerce")
        if v.notna().sum() >= max(1, t[c].str.strip().ne("").sum()): t[c] = v
    return t, st
# name -> (VizieR table, match radius arcsec, what it tells)
CATS = {
    "Gaia DR3": ("I/355/gaiadr3", 1.0, "star (parallax / proper motion)"),
    "SDSS DR16 photo": ("V/154/sdss16", 2.0, "optical photometry, spectra, class"),
    "Pan-STARRS1 DR1": ("II/349/ps1", 2.0, "optical photometry"),
    "DES DR2": ("II/371/des_dr2", 2.0, "optical photometry"),
    "Legacy Surveys DR8 photo-z (Duncan 2022)": ("VII/292/north", 2.0, "photometric redshift (north)"),
    "Legacy Surveys DR8 photo-z south": ("VII/292/south", 2.0, "photometric redshift (south)"),
    "AllWISE": ("II/328/allwise", 3.0, "mid-infrared colours"),
    "CatWISE2020": ("II/365/catwise", 3.0, "mid-infrared colours, motion"),
    "Chandra CSC 2.1": ("IX/70/csc21mas", 5.0, "X-ray source"),
    "XMM 4XMM-DR13": ("IX/69/xmm4d13s", 8.0, "X-ray source"),
    "eROSITA eRASS1 main": ("J/A+A/682/A34/erass1-m", 15.0, "X-ray source"),
    "ROSAT 2RXS": ("IX/47/2rxs", 30.0, "X-ray source"),
    "VLASS QL epoch 1 (Gordon 2021)": ("J/ApJS/255/30/comp", 5.0, "radio source"),
    "FIRST 2014": ("VIII/92/first14", 5.0, "radio source"),
    "NVSS": ("VIII/65/nvss", 20.0, "radio source"),
    "RACS-mid": ("J/other/PASA/41.3/gausscut", 8.0, "radio source"),
    "Milliquas v8": ("VII/294/catalog", 3.0, "known quasar / active nucleus"),
    "COSMOS2020 Classic": ("J/ApJS/258/11/classic", 1.0, "photometry, photo-z, mass (COSMOS only)"),
    "Chandra COSMOS Legacy (Civano 2016)": ("J/ApJ/819/62/table5", 3.0, "X-ray source (COSMOS only)"),
    "Chandra COSMOS Legacy optical IDs (Marchesi 2016)": ("J/ApJ/817/34/catalog", 2.0, "X-ray source counterpart (COSMOS only)"),
    "VLA-COSMOS 3 GHz (Smolcic 2017)": ("J/A+A/602/A1/table1", 2.0, "radio source (COSMOS only)"),
    "zCOSMOS bright DR3": ("J/ApJS/184/218/zcosmos", 1.5, "spectroscopic redshift (COSMOS only)"),
    "DESI DR1 redshifts": ("V/161/zcat", 1.5, "spectroscopic redshift"),
    "GALEX GR6+7 AIS/MIS": ("II/335/galex_ais", 4.0, "ultraviolet"),
    "2MASS PSC": ("II/246/out", 2.0, "near-infrared"),
    "ZTF DR variables (Chen 2020)": ("J/ApJS/249/18/table2", 3.0, "known periodic variable"),
}
# control radius: 180 arcsec for dense catalogues, 1800 arcsec for sparse ones (X-ray, radio, quasars, spectroscopy, ultraviolet, variables)
DENSE = {"Gaia DR3", "SDSS DR16 photo", "Pan-STARRS1 DR1", "DES DR2", "Legacy Surveys DR8 photo-z (Duncan 2022)", "Legacy Surveys DR8 photo-z south", "AllWISE", "CatWISE2020",
         "COSMOS2020 Classic", "2MASS PSC"}
def check_position(ra, dec, cats=None, control_radius=None):
    rows = []
    for name, (src, rad, what) in CATS.items():
        if cats and name not in cats: continue
        control_radius = 180.0 if name in DENSE else 1800.0
        t, st = vizier_cone(src, ra, dec, rad)
        row = dict(catalogue=name, table=src, radius=rad, what=what, date=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"))
        if t is None: row.update(status=st, n=-1); rows.append(row); continue
        row.update(status="found" if len(t) else "none", n=len(t))
        if len(t): row["sep"] = float(t["_r"].iloc[0]); row["data"] = t
        else:
            c, st2 = vizier_cone(src, ra, dec, control_radius, maxrows=5, allcols=False)
            row["control"] = ("FAILED" if c is None else ("covered (%d rows within %.0f arcsec)" % (len(c), control_radius) if len(c) else "NO ROWS within %.0f arcsec: catalogue does not cover this sky or is not served by the mirror (NOT CHECKED)" % control_radius))
        rows.append(row)
    return rows
def simbad_cone(ra, dec, radius):
    q = "SELECT main_id, otype, ra, dec, rvz_redshift, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.6f, %.6f))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1 ORDER BY sep" % (ra, dec, ra, dec, radius / 3600.0)
    txt, st = _get("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", {"request": "doQuery", "lang": "adql", "format": "csv", "query": q}, "simbad", tries=1, timeout=45)
    if txt is None: txt, st = _get("https://simbad.cds.unistra.fr/simbad/sim-tap/sync", {"request": "doQuery", "lang": "adql", "format": "csv", "query": q}, "simbad", tries=1, timeout=30)
    if txt is None: return None, st
    try: return pd.read_csv(io.StringIO(txt)), st
    except Exception: return pd.DataFrame(), st
def ned_cone(ra, dec, radius):
    q = "SELECT prefname, prefphytype, ra, dec, z, zflag, z_bibcode, n_crosref FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.6f)) = 1" % (ra, dec, radius / 3600.0)
    txt, st = _get("https://ned.ipac.caltech.edu/tap/sync", {"request": "doQuery", "lang": "ADQL", "format": "csv", "query": q}, "ned", timeout=120)
    if txt is None: return None, st
    try:
        t = pd.read_csv(io.StringIO(txt)); t["sep"] = np.hypot((t.ra - ra) * np.cos(np.radians(dec)), t.dec - dec) * 3600; return t.sort_values("sep"), st
    except Exception: return pd.DataFrame(), st
