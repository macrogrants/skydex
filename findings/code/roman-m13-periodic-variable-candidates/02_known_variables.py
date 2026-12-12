#!/usr/bin/env python
"""Step 2: positive-control list of known variables / binaries / compact objects in the M13 field.

Sources (all read-only, generic client name, every query logged with UTC time and status in
work/m13/ext/query_log.txt; a failed query is recorded as FAILED, never as "no match"):
  * Clement catalogue of variable stars in globular clusters, file C1639p365 (U. Toronto web page)
  * Gaia DR3 (ESA archive TAP): gaia_source in a 0.9 deg cone (proper motions, G, BP-RP, variable flag)
    and the vari_* tables joined on source_id
  * SIMBAD (CfA mirror TAP): all objects in a 0.75 deg cone
  * ATNF pulsar catalogue (web form, cone search) for the millisecond pulsars
  * VSX through VizieR (B/vsx/vsx; CfA mirror asu-tsv)  -- the AAVSO VSX API itself answers scripted
    requests with HTTP 403 and is NOT used
Output: work/m13/ext/known_all.csv  (src, name, ra, dec, type, period_d, mag, amp, note)
        work/m13/ext/known_{clement,gaia,simbad,psr,vsx}.csv
Re-running re-uses any raw file already on disk (delete it to refresh); the query log is appended.
"""
import os, sys, io, re, time, datetime
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(__file__))
from common import *

EXT = os.path.join(WORK, "ext"); os.makedirs(EXT, exist_ok=True)
HDR = {"User-Agent": "python-requests"}
LOGF = os.path.join(EXT, "query_log.txt")
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD_TAPS = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
VIZ = ["https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]


def log(what, status):
    line = f"[{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}] {what:38s} {status}"
    print(line, flush=True)
    with open(LOGF, "a") as f: f.write(line + "\n")


def tap(urls, adql, timeout=110, tries=3):
    last = "FAILED: not attempted"
    for a in range(tries):
        for url in ([urls] if isinstance(urls, str) else urls):
            try:
                r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="500000", QUERY=adql), headers=HDR, timeout=timeout)
                if r.status_code != 200 or r.text.lstrip().startswith("<"):
                    last = f"FAILED: HTTP {r.status_code} from {url.split('/')[2]}"; continue
                return pd.read_csv(io.StringIO(r.text)), "OK"
            except Exception as e:      # noqa
                last = f"FAILED: {type(e).__name__} from {url.split('/')[2]}"
        time.sleep(4 * (a + 1))
    return None, last


def sex2deg(ra, dec):
    h, m, s = [float(x) for x in ra.split(":")]
    sg = -1 if dec.strip().startswith("-") else 1
    d, mi, se = [abs(float(x)) for x in dec.split(":")]
    return 15 * (h + m / 60 + s / 3600), sg * (d + mi / 60 + se / 3600)


# ------------------------------------------------------------------ Clement
def clement():
    p = os.path.join(EXT, "clement_C1639p365.txt")
    if not os.path.exists(p):
        try:
            r = requests.get("https://www.astro.utoronto.ca/~cclement/cat/C1639p365", headers=HDR, timeout=60)
            r.raise_for_status(); open(p, "w").write(r.text); log("Clement C1639p365", f"OK {len(r.text)} bytes")
        except Exception as e:      # noqa
            log("Clement C1639p365", f"FAILED: {e!r}"); return pd.DataFrame()
    rows = []
    for line in open(p):
        m = re.match(r"^(\d+)\s+(\d\d:\d\d:\d\d\.\d+)\s+([+-]\d\d:\d\d:\d\d\.\d+)\s+(\S+)\s*(.*)$", line)
        if not m: continue
        vid, ra, dec, mem, rest = m.groups()
        r_, d_ = sex2deg(ra, dec)
        # fixed-width fields after the membership flag (file header): period 37-44, mag 46-51, ampl 53-57, colour 59, type 61-65
        per = line[36:44].strip(); mag = line[45:51].strip(); amp = line[52:57].strip(); typ = line[60:66].strip(); note = line[66:].strip()
        f = lambda s: float(s) if re.match(r"^\d+\.?\d*$", s) else np.nan
        rows.append(dict(src="Clement", name=f"V{vid}", ra=r_, dec=d_, type=typ, period_d=f(per), mag=f(mag), amp=f(amp), note=f"mem={mem};{note}"))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(EXT, "known_clement.csv"), index=False)
    log("Clement parsed", f"OK n={len(df)} ({(df.type != 'CST').sum()} not CST)")
    return df


# ------------------------------------------------------------------ Gaia
def gaia():
    out = os.path.join(EXT, "gaia_dr3_field.csv")
    cone = f"1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{M13_RA},{M13_DEC},0.9))"
    if not os.path.exists(out):
        df, st = tap(GAIA_TAP, "SELECT g.source_id,g.ra,g.dec,g.parallax,g.parallax_error,g.pmra,g.pmra_error,g.pmdec,g.pmdec_error,"
                               "g.phot_g_mean_mag,g.bp_rp,g.ruwe,g.phot_variable_flag FROM gaiadr3.gaia_source AS g WHERE " + cone)
        log("Gaia DR3 gaia_source 0.9deg", st + (f" n={len(df)}" if df is not None else ""))
        if df is not None: df.to_csv(out, index=False)
    tabs = {}
    for tb in ("vari_summary", "vari_classifier_result", "vari_rrlyrae", "vari_eclipsing_binary", "vari_short_timescale", "vari_cepheid",
               "vari_long_period_variable", "vari_rotation_modulation", "vari_ms_oscillator", "vari_compact_companion", "vari_planetary_transit", "vari_agn"):
        p = os.path.join(EXT, f"gaia_{tb}.csv")
        if not os.path.exists(p):
            df, st = tap(GAIA_TAP, f"SELECT g.ra,g.dec,g.phot_g_mean_mag,s.* FROM gaiadr3.gaia_source AS g JOIN gaiadr3.{tb} AS s ON g.source_id=s.source_id WHERE {cone}")
            log(f"Gaia DR3 {tb}", st + (f" n={len(df)}" if df is not None else ""))
            if df is None: continue
            df.to_csv(p, index=False)
        try: tabs[tb] = pd.read_csv(p)
        except Exception: tabs[tb] = pd.DataFrame()
    rows = []
    c = tabs.get("vari_classifier_result", pd.DataFrame())
    per = {}
    if len(tabs.get("vari_rrlyrae", [])):
        for _, r in tabs["vari_rrlyrae"].iterrows(): per[r.source_id] = r.pf if np.isfinite(r.pf) else r.p1_o
    if len(tabs.get("vari_eclipsing_binary", [])):
        for _, r in tabs["vari_eclipsing_binary"].iterrows(): per[r.source_id] = 1.0 / r.frequency
    if len(tabs.get("vari_short_timescale", [])):
        for _, r in tabs["vari_short_timescale"].iterrows(): per.setdefault(r.source_id, 1.0 / r.frequency if r.frequency > 0 else np.nan)
    if len(tabs.get("vari_cepheid", [])):
        for _, r in tabs["vari_cepheid"].iterrows(): per[r.source_id] = r.pf if np.isfinite(r.pf) else r.p1_o
    if len(tabs.get("vari_ms_oscillator", [])):
        for _, r in tabs["vari_ms_oscillator"].iterrows(): per.setdefault(r.source_id, 1.0 / r.frequency1 if "frequency1" in r and r.frequency1 > 0 else np.nan)
    cls = dict(zip(c.source_id, c.best_class_name)) if len(c) else {}
    vs = tabs.get("vari_summary", pd.DataFrame())
    for _, r in vs.iterrows():
        rows.append(dict(src="GaiaDR3", name=f"Gaia DR3 {int(r.source_id)}", ra=r.ra, dec=r.dec, type=cls.get(r.source_id, "VARIABLE"),
                         period_d=per.get(r.source_id, np.nan), mag=r.phot_g_mean_mag, amp=r.get("range_mag_g_fov", np.nan), note=""))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(EXT, "known_gaia.csv"), index=False)
    log("Gaia DR3 variables compiled", f"OK n={len(df)}")
    return df


# ------------------------------------------------------------------ SIMBAD
VAR_OTYPES = {"RR*", "RR?", "EB*", "EB?", "SB*", "SB?", "BY*", "BY?", "RS*", "RS?", "SX*", "dS*", "V*", "V*?", "WV*", "WV?", "cC*", "LP*", "LP?",
              "Mi*", "Er*", "Ro*", "Pu*", "CV*", "CV?", "No*", "XB*", "LXB", "HXB", "X", "Psr", "bC*", "gD*", "El*", "Ir*", "BS*", "BS?", "Ce*", "Ce?",
              "s*b", "WD*", "WD?", "HS*", "HS?", "TT*", "Or*", "Em*", "Be*", "SN*", "gam", "AB*", "AB?", "HB*", "HB?", "PM*", "**", "LM*", "Pl?", "pA*", "Pe*"}
VAR_STRICT = {"RR*", "RR?", "EB*", "EB?", "SB*", "BY*", "RS*", "SX*", "dS*", "V*", "V*?", "WV*", "LP*", "CV*", "LXB", "X", "Psr", "El*", "Ir*", "Pu*", "Ro*", "Er*", "Ce*"}


def simbad():
    p = os.path.join(EXT, "simbad_field_0p75deg.csv")
    if not os.path.exists(p):
        df, st = tap(SIMBAD_TAPS, f"SELECT main_id, ra, dec, otype, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {M13_RA}, {M13_DEC}, 0.75)) = 1")
        log("SIMBAD cone 0.75deg", st + (f" n={len(df)}" if df is not None else ""))
        if df is None: return pd.DataFrame()
        df.to_csv(p, index=False)
    s = pd.read_csv(p)
    s = s[s.otype.isin(VAR_STRICT) & s.ra.notna()]
    df = pd.DataFrame(dict(src="SIMBAD", name=s.main_id.values, ra=s.ra.values, dec=s.dec.values, type=s.otype.values, period_d=np.nan, mag=np.nan, amp=np.nan, note=""))
    df.to_csv(os.path.join(EXT, "known_simbad.csv"), index=False)
    log("SIMBAD variables/X/Psr compiled", f"OK n={len(df)}")
    return df


# ------------------------------------------------------------------ ATNF pulsars
def psr():
    p = os.path.join(EXT, "atnf_m13.html")
    if not os.path.exists(p):
        url = ("https://www.atnf.csiro.au/research/pulsar/psrcat/proc_form.php?version=2.6.0&JName=JName&RaJ=RaJ&DecJ=DecJ&P0=P0&Binary=Binary&PB=PB"
               "&MinMass=MinMass&BinComp=BinComp&Assoc=Assoc&startUserDefined=true&sort_attr=jname&sort_order=asc&condition=&pulsar_names=&ephemeris=short"
               "&coords_unit=raj%2Fdecj&radius=0.5&coords_1=16%3A41%3A41.24&coords_2=%2B36%3A27%3A35.5&style=Long+with+errors&no_value=*&fsize=3"
               "&x_axis=&x_scale=linear&y_axis=&y_scale=linear&state=query&table_bottom.x=30&table_bottom.y=20")
        try:
            r = requests.get(url, headers=HDR, timeout=60); r.raise_for_status(); open(p, "w").write(r.text); log("ATNF psrcat cone 0.5deg", "OK")
        except Exception as e:      # noqa
            log("ATNF psrcat cone 0.5deg", f"FAILED: {e!r}"); return pd.DataFrame()
    txt = re.sub(r"<[^>]*>", "", open(p).read())
    rows = []
    for line in txt.splitlines():
        m = re.match(r"^\d+\s+(J\d{4}[+-]\d{4}\w?)\s+\S+\s+(\d\d:\d\d:\d\d\.\d+)\s+\S+\s+\S+\s+([+-]\d\d:\d\d:\d\d\.\d+)\s+\S+\s+\S+\s+(\S+)\s+\S+\s+\S+\s+(\S+)\s+(.*)$", line)
        if not m: continue
        nm, ra, dec, p0, binm, rest = m.groups()
        pb = np.nan
        if binm != "*":
            mm = re.match(r"^\S+\s+(\d+\.\d+)", rest)
            if mm: pb = float(mm.group(1))
        r_, d_ = sex2deg(ra, dec)
        rows.append(dict(src="ATNF", name="PSR " + nm, ra=r_, dec=d_, type="MSP" + ("" if binm == "*" else "+binary"), period_d=pb, mag=np.nan, amp=np.nan, note=f"P0={p0}s"))
    df = pd.DataFrame(rows); df.to_csv(os.path.join(EXT, "known_psr.csv"), index=False)
    log("ATNF pulsars parsed", f"OK n={len(df)}")
    return df


# ------------------------------------------------------------------ VSX via VizieR
def vsx():
    p = os.path.join(EXT, "vsx_vizier.tsv")
    if not os.path.exists(p):
        st = "FAILED: not attempted"
        for url in VIZ:
            try:
                r = requests.get(url, params={"-source": "B/vsx/vsx", "-c": f"{M13_RA} +{M13_DEC}", "-c.rm": "45", "-out.max": "20000",
                                              "-out": "OID,Name,V,Type,max,f_min,min,Period,RAJ2000,DEJ2000"}, headers=HDR, timeout=150)
                if r.status_code == 200 and "#RESOURCE=" in r.text and "------" in r.text:
                    open(p, "w").write(r.text); st = "OK"; break
                st = f"FAILED: HTTP {r.status_code} / no table from {url.split('/')[2]}"
            except Exception as e:      # noqa
                st = f"FAILED: {type(e).__name__} from {url.split('/')[2]}"
        log("VSX via VizieR B/vsx/vsx 45'", st)
        if st != "OK": return pd.DataFrame()
    lines = [l for l in open(p).read().splitlines() if l and not l.startswith("#")]
    hdr = lines[0].split("\t"); rows = [dict(zip(hdr, [v.strip() for v in l.split("\t")])) for l in lines[3:]]
    v = pd.DataFrame(rows)
    f = lambda s: pd.to_numeric(s, errors="coerce")
    amp = np.where(v.f_min.values == "Y", f(v["min"]).values, (f(v["min"]) - f(v["max"])).values)     # f_min = Y: "min" column is an amplitude
    df = pd.DataFrame(dict(src="VSX", name=v.Name.values, ra=f(v.RAJ2000).values, dec=f(v.DEJ2000).values, type=v.Type.values, period_d=f(v.Period).values,
                           mag=f(v["max"]).values, amp=amp, note="OID=" + v.OID.astype(str).values))
    df.to_csv(os.path.join(EXT, "known_vsx.csv"), index=False)
    log("VSX parsed", f"OK n={len(df)}")
    return df


if __name__ == "__main__":
    parts = [clement(), gaia(), simbad(), psr(), vsx()]
    allk = pd.concat([p for p in parts if len(p)], ignore_index=True)
    allk["r_arcmin"] = np.hypot((allk.ra - M13_RA) * np.cos(np.radians(M13_DEC)), allk.dec - M13_DEC) * 60
    allk.to_csv(os.path.join(EXT, "known_all.csv"), index=False)
    print(allk.groupby("src").size().to_string())
