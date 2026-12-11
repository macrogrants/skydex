"""Archive look-ups at the position of the two-epoch candidate S00200 (RA 266.753121, Dec -28.903165), with explicit
bookkeeping of failures.  Only coordinates are sent (generic User-Agent); every request is a read-only query of a public
archive.  A path counts as 'no match' only if the same path returned rows for its positive control; anything else is
recorded as FAILED / not checked.

 A. ESO catalogue TAP (archive.eso.org/tap_cat): VIRAC2 (VVV/VVVX 2010-2019) sources within 5" and 90", Ks/J/H/Z/Y time
    series of the target, its neighbours and of comparison stars of similar Ks (for the scatter reference).
 B. VizieR (CfA mirror): 2MASS, UKIDSS GPS, GLIMPSE, Spitzer/IRAC GC, GALACTICNUCLEUS, VIRAC v1, VVV DR2, Gaia DR3, VSX,
    VIVACE, GC LPV lists, VVV microlensing lists, Chandra (CSC 2, Muno+ 2006/2009), XMM (4XMM), Swift (2SXPS, 1SXPS).
 C. CXC Chandra Source Catalog 2.1 cone search; HEASARC TAP (Chandra / Swift / XMM observation lists at the position).
 D. MAST: HST/JWST/Spitzer observations at the position (CAOM cone) and Hubble Source Catalog v3.
 E. SIMBAD cone (5", 120") ; Gaia Science Alerts list; MOA 2026, PRIME and RGES alert pages.
 F. Swift XRT live catalogue LSXPS (swifttools client; package: swifttools).
Usage: 23_s00200_archives.py [steps e.g. ABCDEFG]     Output: work/bulge/s00200/ext/*, work/bulge/s00200/archives.json"""
import os, sys, io, json, time, datetime, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
RA0, DEC0 = 266.753121, -28.903165
SGR = (266.41684, -29.00781)          # Sgr A*: positive control for the X-ray and Galactic-centre catalogues
OUT = os.path.join(WORK, "s00200"); EXT = os.path.join(OUT, "ext"); os.makedirs(EXT, exist_ok=True)
UA = {"User-Agent": "python-requests"}
STEPS = sys.argv[1] if len(sys.argv) > 1 else "ABCDEFG"
JS = os.path.join(OUT, "archives.json")
RES = json.load(open(JS)) if os.path.exists(JS) else {}
C0 = np.cos(np.radians(DEC0))


def now():
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def rec(key, status, detail=""):
    RES[key] = dict(status=status, detail=detail, utc=now())
    print(f"[{key}] {status}: {detail}"[:1500], flush=True)
    json.dump(RES, open(JS, "w"), indent=1)


def http(method, url, tries=3, timeout=120, **kw):
    err = ""
    for k in range(tries):
        try:
            r = requests.request(method, url, headers=UA, timeout=timeout, **kw)
            if r.status_code == 200:
                return r, ""
            err = f"HTTP {r.status_code}"
        except Exception as e:
            err = type(e).__name__
        time.sleep(3 + 4 * k)
    return None, err


def sep(ra, dec, ra0=RA0, dec0=DEC0):
    return np.hypot((np.asarray(ra, float) - ra0) * np.cos(np.radians(dec0)), np.asarray(dec, float) - dec0) * 3600


# ---------------------------------------------------------------- A. VIRAC2 at ESO
def eso(q, timeout=170):
    r, err = http("POST", "https://archive.eso.org/tap_cat/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q, MAXREC="2000000"), timeout=timeout)
    if r is None:
        return None, err
    try:
        return pd.read_csv(io.StringIO(r.text)), ""
    except Exception as e:
        return None, "parse " + type(e).__name__


def step_A():
    box = lambda r: "ra BETWEEN %.6f AND %.6f AND de BETWEEN %.6f AND %.6f" % (RA0 - r / 3600 / C0, RA0 + r / 3600 / C0, DEC0 - r / 3600, DEC0 + r / 3600)
    S, err = eso("SELECT * FROM safcat.VVVX_VIRAC_V2_SOURCES WHERE " + box(90))
    if S is None:
        return rec("virac2_sources", "FAILED", err)
    S["sep"] = sep(S.ra, S.de); S = S.sort_values("sep").reset_index(drop=True)
    S.to_csv(os.path.join(EXT, "virac2_sources_90as.csv"), index=False)
    n5 = S[S.sep < 5]
    rec("virac2_sources", "match" if (S.sep < 0.5).any() else "no match within 0.5\"",
        f"{len(S)} sources in a 180\" box; within 5\": " + "; ".join(f"{r.sourceid} sep {r.sep:.2f}\" Ks {r.phot_ks_mean_mag:.2f} H {r.phot_h_mean_mag:.2f} J {r.phot_j_mean_mag:.2f} n_ep {r.phot_ks_n_epochs}" for r in n5.itertuples()))
    tgt = S.iloc[0]
    comp = S[(S.sep > 3) & (np.abs(S.phot_ks_mean_mag - tgt.phot_ks_mean_mag) < 0.4) & (S.ks_n_det > 0.8 * S.ks_n_obs)]
    ids = list(n5.sourceid) + list(comp.sourceid)
    L = []
    for i in range(0, len(ids), 40):
        d, err = eso("SELECT * FROM safcat.VVVX_VIRAC_V2_LC WHERE sourceid IN (%s)" % ",".join(str(x) for x in ids[i:i + 40]))
        if d is None:
            return rec("virac2_lc", "FAILED", err)
        L.append(d)
    L = pd.concat(L); L.to_csv(os.path.join(EXT, "virac2_lc.csv"), index=False)
    rec("virac2_lc", "match", f"{len(L)} time-series rows for {L.sourceid.nunique()} sources (target {tgt.sourceid}, {len(n5)-1} neighbours within 5\", {len(comp)} comparison stars with |dKs|<0.4 within 90\")")
    for tb in ("safcat.VVVX_VIRAC_V2_REJECTED_SOURCES",):               # VVV_VAR_V2 has no coordinate columns: see step G
        cols, err = eso("SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='%s'" % tb)
        if cols is None:
            rec("eso_" + tb.split(".")[1], "FAILED", err); continue
        names = list(cols.column_name)
        cr = [n for n in names if n.lower() in ("ra", "ra2000", "raj2000")]; cd = [n for n in names if n.lower() in ("de", "dec", "dec2000", "dej2000", "decj2000")]
        if not cr or not cd:
            rec("eso_" + tb.split(".")[1], "FAILED", "no coordinate columns recognised: " + " ".join(names[:12])); continue
        c = (cr[0], cd[0])
        q = "SELECT * FROM %s WHERE %s BETWEEN %.6f AND %.6f AND %s BETWEEN %.6f AND %.6f" % (tb, c[0], RA0 - 30 / 3600 / C0, RA0 + 30 / 3600 / C0, c[1], DEC0 - 30 / 3600, DEC0 + 30 / 3600)
        d, err = eso(q)
        if d is None:
            rec("eso_" + tb.split(".")[1], "FAILED", err); continue
        d["sep"] = sep(d[c[0]], d[c[1]]); d = d.sort_values("sep"); d.to_csv(os.path.join(EXT, tb.split(".")[1] + "_30as.csv"), index=False)
        rec("eso_" + tb.split(".")[1], ("match" if (d.sep < 1).any() else "no match within 1 arcsec") if len(d) else "NOT CHECKED (control: no rows in a 60 arcsec box)",
            f"{len(d)} rows in a 60\" box; nearest {d.sep.min() if len(d) else np.nan:.2f}\"; nearest rows: " + d.head(3).to_json(orient="records")[:900])


# ---------------------------------------------------------------- B. VizieR
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"


def viz(cat, ra, dec, rad, nmax=200):
    for k in range(4):
        r, err = http("GET", VIZ, tries=2, timeout=90, params={"-source": cat, "-c": "%.7f %+.7f" % (ra, dec), "-c.rs": str(rad), "-out.add": "_r", "-out": "**", "-out.max": str(nmax), "-sort": "_r"})
        if r is not None and "#RESOURCE" in r.text and "Content-Type: application/x-votable" not in r.text[:300]:
            break
        r = None if r is None or "#RESOURCE" not in r.text else r
        if r is not None:
            break
        time.sleep(5 + 5 * k)
    if r is None:
        # an answer without any #RESOURCE block is what the mirror returns for 'no rows'; distinguish it from an error document
        r2, err2 = http("GET", VIZ, tries=2, timeout=90, params={"-source": cat, "-c": "%.7f %+.7f" % (ra, dec), "-c.rs": str(rad), "-out.max": "5"})
        if r2 is not None and r2.text.lstrip().startswith("#") and "error" not in r2.text.lower()[:2000]:
            return [], ""
        return None, err or "error document"
    tabs = []
    for blk in r.text.split("#RESOURCE")[1:]:
        for tb in blk.split("#Table")[1:]:
            name = tb.split("\n")[0].strip()
            lines = [l for l in tb.split("\n")[1:] if l.strip() and not l.startswith("#")]
            if len(lines) >= 4:
                hdr = [h.strip() for h in lines[0].split("\t")]
                rows = [dict(zip(hdr, [v.strip() for v in l.split("\t")])) for l in lines[3:] if len(l.split("\t")) == len(hdr)]
                if rows:
                    tabs.append((name, rows))
    return tabs, ""


VCATS = [  # (key, catalogue, radius for target ["], control position, control radius ["], columns to print)
    ("2mass", "II/246/out", 4, None, 30, ["_r", "2MASS", "Jmag", "Hmag", "Kmag", "Qflg", "Cflg"]),
    ("ukidss_gps6", "II/316/gps6", 2, None, 30, ["_r", "UGPS", "Jmag1", "Jmag", "Hmag", "Kmag1", "Kmag", "Kmag2", "e_Kmag1", "e_Kmag2", "K1cl", "K2cl", "Epoch", "EpK1", "EpK2", "pmRA", "pmDE"]),
    ("glimpse", "II/293/glimpse", 3, None, 30, ["_r", "GLIMPSE", "3.6mag", "4.5mag", "5.8mag", "8.0mag"]),
    ("spitzer_gc_ramirez08", "II/295/SSTGC", 3, None, 30, ["_r", "SSTGC", "3.6mag", "4.5mag", "5.8mag", "8.0mag"]),
    ("galacticnucleus", "J/A+A/631/A20", 2, SGR, 10, ["_r", "Jmag", "Hmag", "Ksmag"]),
    ("virac1", "II/364/virac", 2, None, 30, ["_r", "srcid", "Ksmag", "e_Ksmag", "pmRA", "pmDE", "Nep"]),
    ("vvv_dr2", "II/348/vvv2", 2, None, 30, ["_r", "srcid", "iauname", "Jmag3", "Hmag3", "Ksmag3", "e_Ksmag3", "Ksperrbits", "Mclass"]),
    ("gaia_dr3", "I/355/gaiadr3", 2, None, 30, ["_r", "Source", "Gmag", "RPmag"]),
    ("panstarrs1", "II/349/ps1", 2, None, 30, ["_r", "objID", "imag", "zmag", "ymag"]),
    ("vsx", "B/vsx/vsx", 10, (268.51908, -28.69929), 3, ["_r", "Name", "Type", "Period"]),
    ("vivace", "J/MNRAS/509/2566/vivace", 5, (268.03723669, -29.44982603), 3, ["_r", "ID", "Type", "Per"]),
    ("gc_lpv_matsunaga09", "J/MNRAS/399/1709", 5, SGR, 120, ["_r", "Seq", "Per", "Ksmag"]),
    ("vvv_microlensing_navarro", "J/ApJ/889/56", 5, None, 1800, ["_r"]),
    ("vvv_microlensing_husseiniova21", "J/MNRAS/506/2482", 5, None, 1800, ["_r"]),
    ("chandra_csc2", "IX/57/csc2master", 5, SGR, 10, ["_r", "2CXO", "r0", "Fluxb", "S/N"]),
    ("chandra_csc2_60as", "IX/57/csc2master", 60, SGR, 10, ["_r", "2CXO", "r0", "Fluxb", "S/N"]),
    ("xmm_4xmm_dr13_60as", "IX/69/xmm4d13s", 60, SGR, 15, ["_r", "4XMM", "ePos", "Flux8", "SC_EP_8_FLUX", "SC_POSERR"]),
    ("swift_2sxps_60as", "IX/58/2sxps", 60, SGR, 15, ["_r", "IAUName", "Err90", "OffAxis", "NObs", "NDet", "Det", "Det0", "Det1", "Det2", "Det3", "FField", "CR0", "E_CR0", "PCR0", "HR2", "t.exp", "3XMMDR8", "2CSC"]),
    ("xmm_3xmm_dr8", "IX/55/xmm3r8s", 15, SGR, 15, ["_r", "3XMM", "ePos", "Flux8"]),
    ("chandra_gc_muno09", "J/ApJS/181/110", 5, SGR, 10, ["_r", "CXOGC", "PosErr", "Fph"]),
    ("chandra_gc_muno06", "J/ApJS/165/173", 5, SGR, 10, ["_r"]),
    ("xmm_4xmm_dr13", "IX/69/xmm4d13s", 10, SGR, 15, ["_r", "4XMM", "ePos", "Flux8"]),
    ("swift_2sxps", "IX/58/2sxps", 10, SGR, 15, ["_r", "IAUName", "Err90", "OffAxis", "NObs", "NDet", "Det", "Det0", "Det1", "Det2", "Det3", "FField", "CR0", "E_CR0", "PCR0", "HR2", "t.exp", "3XMMDR8", "2CSC"]),
    ("swift_1sxps", "IX/43/sources", 10, SGR, 15, ["_r", "1SXPS"]),
    ("integral_ibis", "J/ApJS/223/15", 300, SGR, 300, ["_r", "Name", "RAJ2000", "DEJ2000", "e_pos", "Class"]),
]


def step_B():
    allrows = []
    for key, cat, rad, cpos, crad, cols in VCATS:
        cp = cpos or (RA0, DEC0)
        ctl, err = viz(cat, cp[0], cp[1], crad, 5)
        nctl = sum(len(t[1]) for t in ctl) if ctl else 0
        if ctl is None or nctl == 0:
            rec("vizier_" + key, "FAILED" if ctl is None else "NOT CHECKED (positive control returned no rows: catalogue missing on the mirror or region not covered)",
                f"{cat}; control at {cp[0]:.5f} {cp[1]:.5f} r={crad}\": {err or 'no rows'}"); continue
        t, err = viz(cat, RA0, DEC0, rad)
        if t is None:
            rec("vizier_" + key, "FAILED", f"{cat}: {err} (control ok, {nctl} rows)"); continue
        n = sum(len(x[1]) for x in t)
        det = []
        for name, rows in t:
            for r in rows:
                r2 = dict(r); r2["_cat"] = cat; r2["_table"] = name; allrows.append(r2)
                det.append(" ".join(f"{c}={r.get(c, '').strip()}" for c in cols if c in r))
        rec("vizier_" + key, "match" if n else "no match", f"{cat} r={rad}\" ({n} rows; control {nctl} rows at r={crad}\"" + (" around Sgr A*/known object" if cpos else " around the target") + "): " + " | ".join(det[:6]))
    json.dump(allrows, open(os.path.join(EXT, "vizier_rows.json"), "w"), indent=0)


# ---------------------------------------------------------------- C. Chandra Source Catalog 2.1, HEASARC observation lists
def votable(text):
    from astropy.io.votable import parse_single_table
    return parse_single_table(io.BytesIO(text.encode())).to_table().to_pandas()


def step_C():
    for key, (ra, dec, sr) in (("control", (SGR[0], SGR[1], 10 / 3600)), ("target", (RA0, DEC0, 10 / 3600)), ("target_60as", (RA0, DEC0, 60 / 3600))):
        for base in ("https://cda.cfa.harvard.edu/csc21scs/coneSearch", "https://cda.cfa.harvard.edu/csc21_snapshot_scs/coneSearch", "https://cda.cfa.harvard.edu/csc2scs/coneSearch"):
            r, err = http("GET", base, tries=2, params=dict(RA=ra, DEC=dec, SR=sr, VERB=2), timeout=120)
            if r is not None:
                break
        err = err + " (all three CXC cone-search URLs)" if r is None else base
        try:
            d = votable(r.text) if r is not None else None
        except Exception as e:
            d, err = None, "parse " + type(e).__name__
        if d is None:
            rec("csc21_" + key, "FAILED", err)
            if key == "control":
                break
            continue
        if key == "control" and len(d) == 0:
            rec("csc21_control", "FAILED (control returned no rows)", ""); break
        d.to_csv(os.path.join(EXT, f"csc21_{key}.csv"), index=False)
        cols = [c for c in d.columns if c.lower() in ("name", "ra", "dec", "err_ellipse_r0", "significance", "flux_aper_b", "var_inter_index_b")]
        if len(d) and "ra" in d and "dec" in d:
            d["sep"] = sep(d.ra, d.dec, ra, dec); d = d.sort_values("sep"); cols.append("sep")
        rec("csc21_" + key, "match" if len(d) else "no match", f"[{base}] {len(d)} master sources within {sr*3600:.0f}\": " + d[cols].head(6).to_string(index=False).replace("\n", " | ") if len(d) else f"0 sources within {sr*3600:.0f}\"")
    H = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
    for key, tb, cols, rad in (("chandra_obs", "chanmaster", "obsid,ra,dec,time,exposure", 8.0 / 60), ("swift_obs", "swiftmastr", "obsid,ra,dec,start_time,xrt_exposure", 11.0 / 60),
                               ("xmm_obs", "xmmmaster", "obsid,ra,dec,time,duration", 13.0 / 60)):
        q = f"SELECT {cols} FROM {tb} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA0},{DEC0},{rad:.4f}))=1"
        r, err = http("POST", H, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="votable", QUERY=q), timeout=150)
        try:
            d = votable(r.text) if r is not None else None
            d.columns = ["obsid" if c.lower() == "datalinkid" else c.lower() for c in d.columns]      # astropy names the column by its VOTable ID
        except Exception as e:
            d, err = None, "parse " + type(e).__name__
        if d is None or "obsid" not in d.columns:
            rec("heasarc_" + key, "FAILED", err or (r.text[:200] if r is not None else "")); continue
        d["off_arcmin"] = sep(d.ra, d.dec) / 60; d = d.sort_values("off_arcmin"); d.to_csv(os.path.join(EXT, f"heasarc_{key}.csv"), index=False)
        expc = [c for c in d.columns if "exposure" in c or c == "duration"][0]
        tc = [c for c in d.columns if "time" in c][0]
        recent = d[d[tc] > 61280] if len(d) else d
        rec("heasarc_" + key, "match" if len(d) else "no observation", f"{len(recent)} pointings after MJD 61280 (2026-08-28), latest MJD {np.nanmax(d[tc]) if len(d) else np.nan:.1f}; {len(d)} pointings within {rad*60:.0f}' of the position; total listed exposure {np.nansum(d[expc])/1e3:.0f} ks; "
            f"MJD range {np.nanmin(d[tc]) if len(d) else np.nan:.0f}-{np.nanmax(d[tc]) if len(d) else np.nan:.0f}; nearest pointing {d.off_arcmin.min() if len(d) else np.nan:.1f}'")


# ---------------------------------------------------------------- D. MAST
def step_D():
    req = {"service": "Mast.Caom.Cone", "params": {"ra": RA0, "dec": DEC0, "radius": 5.0 / 3600}, "format": "json", "pagesize": 5000, "page": 1, "removenullcolumns": True}
    r, err = http("POST", "https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, timeout=150)
    try:
        d = pd.DataFrame(r.json()["data"]) if r is not None else None
    except Exception as e:
        d, err = None, "parse " + type(e).__name__
    if d is None:
        rec("mast_caom", "FAILED", err)
    else:
        d.to_csv(os.path.join(EXT, "mast_caom_5as.csv"), index=False)
        if len(d):
            g = d.groupby(["obs_collection", "instrument_name"]).size()
            det = "; ".join(f"{k[0]}/{k[1]}: {v}" for k, v in g.items())
            other = d[~d.obs_collection.isin(["ROMAN"])]
            rec("mast_caom", "match", f"{len(d)} observations whose footprint is within 5\" of the position: {det}")
            for col in ("HST", "JWST", "SPITZER_SHA", "HLA", "HLSP"):
                s = d[d.obs_collection == col]
                rec("mast_" + col.lower(), "match" if len(s) else "no observation", "; ".join(f"{r_.instrument_name} {r_.filters} t_min MJD {r_.t_min:.1f} exp {r_.t_exptime:.0f}s {r_.obs_id}" for r_ in s.head(12).itertuples()))
        else:
            rec("mast_caom", "FAILED (no rows although Roman program 1054 covers the position)", "")
    for key, (ra, dec) in (("control", SGR), ("target", (RA0, DEC0))):
        r, err = http("GET", "https://catalogs.mast.stsci.edu/api/v0.1/hsc/v3/summary/magaper2.json", params=dict(ra=ra, dec=dec, radius=5.0 / 3600, pagesize=50), timeout=120)
        try:
            j = r.json() if r is not None else None
            n = len(j["data"]) if j is not None else None
        except Exception as e:
            n, err = None, "parse " + type(e).__name__
        if n is None:
            rec("hsc_v3_" + key, "FAILED", err)
            if key == "control":
                break
            continue
        if key == "control" and n == 0:
            rec("hsc_v3_control", "FAILED (control returned no rows)", ""); break
        rec("hsc_v3_" + key, "match" if n else "no match", f"{n} Hubble Source Catalog v3 sources within 5\"")


# ---------------------------------------------------------------- E. SIMBAD, alert lists
def step_E():
    SIM = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
    for key, (ra, dec, rad) in (("control", (268.51908, -28.69929, 3)), ("target_5as", (RA0, DEC0, 5)), ("target_120as", (RA0, DEC0, 120))):
        q = ("SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', %.7f, %.7f))*3600 AS sep FROM basic "
             "WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) = 1 ORDER BY sep" % (ra, dec, ra, dec, rad / 3600))
        r, err = http("GET", SIM, params=dict(request="doQuery", lang="adql", format="tsv", query=q), timeout=90)
        if r is None or not r.text.lower().startswith("main_id"):
            rec("simbad_" + key, "FAILED", err); continue
        rows = [l.split("\t") for l in r.text.strip().split("\n")[1:] if l.strip()]
        if key == "control" and not rows:
            rec("simbad_control", "FAILED (control returned no rows)", ""); break
        open(os.path.join(EXT, f"simbad_{key}.tsv"), "w").write(r.text)
        rec("simbad_" + key, "match" if rows else "no match", f"{len(rows)} objects within {rad}\": " + "; ".join(f"{x[0].strip(chr(34))} [{x[1].strip(chr(34))}] {float(x[4]):.1f}\"" for x in rows[:25]))
    # Gaia Science Alerts (public list)
    r, err = http("GET", "https://gsaweb.ast.cam.ac.uk/alerts/alerts.csv", timeout=170)
    try:
        g = pd.read_csv(io.StringIO(r.text), skipinitialspace=True) if r is not None else None
        rc = [c for c in g.columns if c.strip().lower() == "raalert"][0]; dc = [c for c in g.columns if c.strip().lower() == "decalert"][0]
        g["sep"] = sep(g[rc], g[dc]); g = g.sort_values("sep")
        rec("gaia_alerts", "match" if g.sep.iloc[0] < 5 else "no match", f"{len(g)} alerts in the list; nearest {g.sep.iloc[0]:.0f}\" ({g.iloc[0, 0]})")
    except Exception as e:
        rec("gaia_alerts", "FAILED", err or type(e).__name__)
    # MOA / PRIME / RGES alert pages: try the known URL patterns; a page counts only if it lists event coordinates
    import re
    pages = {"moa_2026": ["https://moaprime.massey.ac.nz/alerts/index/moa/2026", "https://www.massey.ac.nz/~iabond/moa/alert2026/alert.php", "https://www.massey.ac.nz/~iabond/moa/alert2026/index.dat",
                          "http://www.massey.ac.nz/~iabond/moa/alert2026/alert.php", "https://www.massey.ac.nz/~iabond/moa/alerts/"],
             "prime_2026": ["https://moaprime.massey.ac.nz/alerts/index/prime/2026", "https://moaprime.massey.ac.nz/alerts/index/prime", "https://moaprime.massey.ac.nz/", "http://www-ir.ess.sci.osaka-u.ac.jp/prime/index.html"],
             "rges": ["https://rges-pit.org/", "https://rges-pit.org/alerts/", "https://roman.gsfc.nasa.gov/galactic_bulge_time_domain_survey.html"]}
    for key, urls in pages.items():
        notes = []; found = False
        for u in urls:
            try:
                r = requests.get(u, headers=UA, timeout=60, allow_redirects=True)
                txt = r.text if r.status_code == 200 else ""
                notes.append(f"{u} -> HTTP {r.status_code}, {len(r.content)} bytes" + (f" (final URL {r.url})" if r.url != u else ""))
            except Exception as e:
                txt = ""; notes.append(f"{u} -> {type(e).__name__}")
            if not txt:
                continue
            fn = os.path.join(EXT, f"{key}_{abs(hash(u)) % 10**8}.html"); open(fn, "w").write(txt)
            # event coordinates: sexagesimal RA 17:4x-18:1x with Dec -2x/-3x, or decimal degrees
            sx = re.findall(r"(1[78])[: ](\d\d)[: ](\d\d\.?\d*)[^0-9+-]{1,40}?(-[23]\d)[: ](\d\d)[: ](\d\d\.?\d*)", txt)
            ids = re.findall(r"(?:MOA|PRIME)-20\d\d-BLG-\d+|(?:20\d\d)-BLG-\d+", txt)
            if len(sx) >= 5:
                ra = np.array([15 * (int(a) + int(b) / 60 + float(c) / 3600) for a, b, c, d, e, f in sx]); dec = np.array([-(abs(int(d)) + int(e) / 60 + float(f) / 3600) for a, b, c, d, e, f in sx])
                s_ = sep(ra, dec); found = True
                y26 = sum("2026" in i for i in ids)
                notes.append(f"parsed {len(sx)} event positions ({len(set(ids))} event ids, {y26} id strings containing 2026); nearest to S00200: {s_.min()/60:.1f}'; within 10\": {(s_ < 10).sum()}")
                rec(key, "match" if (s_ < 10).any() else "no match", " || ".join(notes)); break
            else:
                notes.append(f"  no event coordinate table on that page ({len(set(ids))} event-id strings)")
        if not found:
            rec(key, "NOT CHECKED (no page with event positions could be retrieved)", " || ".join(notes))


def step_F():
    """Swift XRT live catalogue (LSXPS, UK Swift Science Data Centre) through the swifttools client: sources within 60 arcsec
    and the observation history at the nearest one (tells when Swift last covered the position)."""
    try:
        import swifttools.ukssdc.query as uq, swifttools.ukssdc.data.SXPS as uds
    except Exception as e:
        return rec("swift_lsxps", "NOT CHECKED (swifttools not installed)", type(e).__name__)
    try:
        q = uq.SXPSQuery(cat="LSXPS", table="sources", silent=True); q.addConeSearch(ra=SGR[0], dec=SGR[1], radius=20, units="arcsec"); q.submit()
        if q.results is None or len(q.results) == 0:
            return rec("swift_lsxps", "FAILED (control around Sgr A* returned no rows)", "")
        nctl = len(q.results)
        q = uq.SXPSQuery(cat="LSXPS", table="sources", silent=True); q.addConeSearch(ra=RA0, dec=DEC0, radius=60, units="arcsec"); q.submit()
        r = q.results
        if r is None or len(r) == 0:
            return rec("swift_lsxps", "no match", f"0 sources within 60 arcsec (control: {nctl} within 20 arcsec of Sgr A*)")
        r = r.sort_values("_r"); r.to_csv(os.path.join(EXT, "lsxps_60as.csv"), index=False)
        sid = int(r.LSXPS_ID.iloc[0]); d = uds.getSourceDetails(sourceID=sid, cat="LSXPS", silent=True); d = d.get(sid, d)
        json.dump({k: (v if isinstance(v, (int, float, str, type(None))) else str(v)[:3000]) for k, v in d.items()}, open(os.path.join(EXT, f"lsxps_{sid}.json"), "w"), indent=0)
        rec("swift_lsxps", "match" if r._r.iloc[0] < 10 else "no match within 10 arcsec", f"{len(r)} source(s) within 60 arcsec (control {nctl}); nearest {d.get('IAUName')} at {r._r.iloc[0]:.1f} arcsec, Err90 {d.get('Err90'):.1f} arcsec, "
            f"NumObs {d.get('NumObs')}, NumDetObs {d.get('NumDetObs')}, first/last observation {d.get('FirstObsDate')} / {d.get('LastObsDate')}, last detection {d.get('LastDetDate')}, "
            f"mean rate {d.get('Rate_band0')} (+{d.get('Rate_band0_pos')}) ct/s, peak rate {d.get('PeakRate_band0')}, DetFlag {d.get('DetFlag')}, FieldFlag {d.get('FieldFlag')}, entry modified {d.get('WhenModified')}")
    except Exception as e:
        rec("swift_lsxps", "FAILED", type(e).__name__ + " " + str(e)[:200])


def step_G():
    """ESO VVV variable-source table (safcat.VVV_VAR_V2: IAUNAME, SOURCEID, KSMEANMAG, KSAMPL, KSPROBVAR; no coordinate
    columns).  Rows are selected by the IAU name pattern of the 10 arcmin zone around the position and the coordinates are
    parsed from the name; the same path around Sgr A* is the control."""
    import re
    from astropy.coordinates import SkyCoord
    import astropy.units as u

    def zone(ra, dec):
        c = SkyCoord(ra * u.deg, dec * u.deg); h = c.ra.hms; d = c.dec.signed_dms
        pats = set()
        for dr in (-0.04, 0, 0.04):
            for dd in (-0.04, 0, 0.04):
                c2 = SkyCoord((ra + dr) * u.deg, (dec + dd) * u.deg); h, d = c2.ra.hms, c2.dec.signed_dms
                pats.add("VVV J%02d%02d%%%s%02d%d%%" % (h.h, h.m, "-" if d.sign < 0 else "+", d.d, d.m // 10))
        L = []
        for pat in sorted(pats):
            t, err = eso("SELECT * FROM safcat.VVV_VAR_V2 WHERE IAUNAME LIKE '%s'" % pat)
            if t is None:
                return None, err
            L.append(t)
        t = pd.concat(L).drop_duplicates("IAUNAME")
        if len(t) == 0:
            return t, ""
        m = t.IAUNAME.str.extract(r"J(\d\d)(\d\d)(\d\d\.\d+)([+-])(\d\d)(\d\d)(\d\d\.\d+)")
        t["ra"] = 15 * (m[0].astype(float) + m[1].astype(float) / 60 + m[2].astype(float) / 3600)
        t["dec"] = np.where(m[3] == "-", -1, 1) * (m[4].astype(float) + m[5].astype(float) / 60 + m[6].astype(float) / 3600)
        t["sep"] = sep(t.ra, t.dec, ra, dec)
        return t.sort_values("sep"), ""
    ctl, err = zone(SGR[0], SGR[1])
    if ctl is None or len(ctl) == 0 or ctl.sep.min() > 60:
        return rec("eso_VVV_VAR_V2", "NOT CHECKED (control around Sgr A* failed)", err)
    t, err = zone(RA0, DEC0)
    if t is None:
        return rec("eso_VVV_VAR_V2", "FAILED", err)
    t.to_csv(os.path.join(EXT, "VVV_VAR_V2_zone.csv"), index=False)
    near = t[t.sep < 30]
    rec("eso_VVV_VAR_V2", "match" if len(t) and t.sep.min() < 1.5 else "no match within 1.5 arcsec",
        f"{len(t)} rows in the name zone, {len(near)} within 30 arcsec; nearest {t.sep.min() if len(t) else np.nan:.1f} arcsec; control around Sgr A*: {len(ctl)} rows, {(ctl.sep < 30).sum()} within 30 arcsec; nearest rows: "
        + t.head(3)[["IAUNAME", "KSMEANMAG", "KSAMPL", "KSPROBVAR", "sep"]].round(3).to_json(orient="records"))


for s_ in STEPS:
    print(f"=== step {s_}  {now()}", flush=True)
    {"A": step_A, "B": step_B, "C": step_C, "D": step_D, "E": step_E, "F": step_F, "G": step_G}[s_]()
print("summary written to", JS)
