#!/usr/bin/env python
"""Step 8: is a candidate / by-catch object already known?

For each input position this script queries, read-only and without any identifying
information:
  * the local copy of the OGLE-IV OCVS LMC tables (downloaded by 02_ogle_catalog.py),
  * SIMBAD (TAP cone search),
  * VizieR (ASU cone search) for: VSX (B/vsx/vsx), Gaia DR3 variability classifier and summary
    (I/358/vclassre, I/358/varisum), MACHO variables (II/247/machovar), EROS-2 periodic
    variables (J/A+A/566/A43/table2), OGLE-III LMC microlensing candidates (J/MNRAS/413/493),
    OGLE-II LMC microlensing (J/MNRAS/397/1228), MACHO LMC microlensing (J/ApJ/542/281),
    EROS-2 microlensing candidates (J/A+A/469/387), OGLE-IV LMC microlensing (J/ApJS/273/4),
  * the ESA Gaia archive (TAP): gaiadr3.gaia_source phot_variable_flag,
  * the Skydex position index (work/skydex_index, built by code/skydex/build_index.py; 5 arcsec),
  * the Transient Name Server (one plain scripted request; recorded as NOT CHECKED if refused).
Every query is logged with UTC time and status.  A query that errors, times out or returns
a server error is recorded as FAILED (never as "no match").  For every query path a positive
control is run: the same code path must return a known object (found by a wide search in
the field and then re-queried with the small cone).

  08_crossmatch.py --list work/lmc/results/xmatch_input.csv --out work/lmc/results/xmatch
Input CSV columns: name, ra, dec (degrees, ICRS).
"""
import os, sys, io, json, time, argparse, datetime
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(__file__))
from common import *

HDR = {"User-Agent": "python-requests"}
VIZ_MIRRORS = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
SIMBAD_TAPS = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZ_CATS = {"VSX": "B/vsx/vsx", "GaiaDR3_vclass": "I/358/vclassre", "GaiaDR3_varisum": "I/358/varisum",
            "MACHO_var": "II/247/machovar", "EROS2_periodic": "J/A+A/566/A43/table2",
            "OGLE3_LMC_ulens": "J/MNRAS/413/493", "OGLE2_LMC_ulens": "J/MNRAS/397/1228",
            "MACHO_LMC_ulens": "J/ApJ/542/281", "EROS2_ulens": "J/A+A/469/387", "OGLE4_LMC_ulens": "J/ApJS/273/4"}
LOG = []


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


DEAD = set()        # mirrors that failed at connection level in this run (not retried for every query)


def _viz_one(url, cat, ra, dec, radius_arcsec, maxrows, timeout):
    host = url.split("/")[2]
    try:
        r = requests.get(url, params={"-source": cat, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": f"{radius_arcsec:g}",
                                      "-out.max": str(maxrows), "-out.add": "_r", "-sort": "_r"}, headers=HDR, timeout=timeout)
    except Exception as e:      # noqa
        return None, f"{host}: {type(e).__name__}", True
    txt = r.text
    if r.status_code != 200 or txt.lstrip().startswith("<"):
        return None, f"{host}: HTTP {r.status_code} / non-TSV page", True
    if "no connection" in txt or "STDB_ERR" in txt or "QUERY_STATUS=ERROR" in txt or "#INFO\tError=" in txt:
        return None, f"{host}: catalogue database error", False
    if "#Coosys" not in txt and "#RESOURCE=" not in txt:
        return None, f"{host}: unrecognised response", False
    if "#RESOURCE=" not in txt:
        # header only, no table block: for a catalogue that exists this means zero rows in the cone, but a
        # catalogue the mirror does not serve looks the same -> only trusted if the positive control passed
        return [], "OK", False
    rows = []; lines = txt.splitlines(); i = 0
    while i < len(lines):
        if lines[i].startswith("#") or not lines[i].strip(): i += 1; continue
        hdr = lines[i].split("\t")
        if i + 2 < len(lines) and lines[i + 2].startswith("---"):
            j = i + 3
            while j < len(lines) and lines[j].strip() and not lines[j].startswith("#"):
                rows.append(dict(zip(hdr, [v.strip() for v in lines[j].split("\t")]))); j += 1
            i = j
        else:
            i += 1
    return rows, "OK", False


def viz_cone(cat, ra, dec, radius_arcsec, maxrows=50, timeout=60, tries=3):
    """Returns (list of row dicts or None, status).  status 'OK' or 'FAILED: ...' (all mirror errors listed)."""
    errs = []
    for a in range(tries):
        for url in VIZ_MIRRORS:
            if url in DEAD: continue
            rows, st, conn = _viz_one(url, cat, ra, dec, radius_arcsec, maxrows, timeout)
            if rows is not None: return rows, "OK"
            errs.append(st)
            if conn and "cds.unistra" in url: DEAD.add(url)       # CDS Strasbourg was down on the query date
        time.sleep(6 * (a + 1))
    return None, "FAILED: " + "; ".join(sorted(set(errs))) + ("; vizier.cds.unistra.fr unreachable" if any("cds.unistra" in u for u in DEAD) else "")


def tap_csv(urls, adql, timeout=90, tries=2):
    last = "FAILED: not attempted"
    for a in range(tries):
        for url in ([urls] if isinstance(urls, str) else urls):
            try:
                r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), headers=HDR, timeout=timeout)
                if r.status_code != 200 or r.text.lstrip().startswith("<"):
                    last = f"FAILED: HTTP {r.status_code} from {url.split('/')[2]}"; continue
                return pd.read_csv(io.StringIO(r.text)), "OK"
            except Exception as e:      # noqa
                last = f"FAILED: {type(e).__name__} from {url.split('/')[2]}"
        time.sleep(3 * (a + 1))
    return None, last


def simbad_cone(ra, dec, radius_arcsec):
    q = (f"SELECT main_id, ra, dec, otype, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600 AS sep "
         f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec / 3600:.7f})) = 1 ORDER BY sep")
    return tap_csv(SIMBAD_TAPS, q)


def gaia_cone(ra, dec, radius_arcsec):
    q = (f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_variable_flag FROM gaiadr3.gaia_source "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec / 3600:.7f})) = 1")
    df, st = tap_csv(GAIA_TAP, q, tries=3)
    if df is not None:
        df["sep"] = np.hypot((df.ra - ra) * np.cos(np.radians(dec)), df.dec - dec) * 3600
        df = df.sort_values("sep").reset_index(drop=True)
    return df, st


def log(name, service, status, n, detail=""):
    LOG.append(dict(utc=now(), name=name, service=service, status=status, n_match=n, detail=detail))
    print(f"  [{now()}] {name:28s} {service:18s} {status[:150]} | n={n} {detail[:110]}", flush=True)


def positive_controls(ra0, dec0):
    """For each path: wide search near the field centre to find a known object, then the
    standard small-cone query at that object's position must return it."""
    res = {}
    print("positive controls:")
    rows, st = None, None
    df, st = simbad_cone(ra0, dec0, 60)
    if df is not None and len(df):
        d2, st2 = simbad_cone(float(df.ra[0]), float(df.dec[0]), 3)
        ok = d2 is not None and len(d2) > 0 and str(df.main_id[0]) in set(d2.main_id.astype(str))
        res["SIMBAD"] = ok; log("control", "SIMBAD", st2 if ok else f"CONTROL FAILED ({st2})", len(d2) if d2 is not None else 0, f"known object {df.main_id[0]}")
    else:
        res["SIMBAD"] = False; log("control", "SIMBAD", f"CONTROL FAILED ({st})", 0)
    df, st = gaia_cone(ra0, dec0, 20)
    if df is not None and len(df):
        d2, st2 = gaia_cone(float(df.ra[0]), float(df.dec[0]), 1)
        ok = d2 is not None and len(d2) > 0 and int(df.source_id[0]) in set(d2.source_id.astype("int64"))
        res["Gaia"] = ok; log("control", "Gaia_DR3_source", st2 if ok else f"CONTROL FAILED ({st2})", len(d2) if d2 is not None else 0, f"known source {df.source_id[0]}")
    else:
        res["Gaia"] = False; log("control", "Gaia_DR3_source", f"CONTROL FAILED ({st})", 0)
    for nm, cat in VIZ_CATS.items():
        # microlensing lists are sparse: search the whole LMC (5 deg); variable catalogues: 5 arcmin
        wide = 5 * 3600 if "ulens" in nm else 300
        rows, st = viz_cone(cat, ra0, dec0, wide, maxrows=5)
        if rows:
            r0 = rows[0]
            rk = next((k for k in ("_RAJ2000", "RAJ2000", "RA_ICRS", "_RA") if k in r0), None); dk = next((k for k in ("_DEJ2000", "DEJ2000", "DE_ICRS", "_DE") if k in r0), None)
            try:
                if rk is None: raise ValueError("no coordinate column")
                if ":" in r0[rk] or " " in r0[rk].strip():
                    from astropy.coordinates import SkyCoord; import astropy.units as u
                    c = SkyCoord(r0[rk], r0[dk], unit=(u.hourangle, u.deg)); ra1, dec1 = c.ra.deg, c.dec.deg
                else:
                    ra1, dec1 = float(r0[rk]), float(r0[dk])
                r2, st2 = viz_cone(cat, ra1, dec1, 3)
                ok = bool(r2)
                res[nm] = ok; log("control", nm, st2 if ok else f"CONTROL FAILED ({st2}, rows={0 if not r2 else len(r2)})", len(r2) if r2 else 0, f"known row at {ra1:.5f},{dec1:.5f} (wide search returned {len(rows)})")
            except Exception as e:
                res[nm] = False; log("control", nm, f"CONTROL FAILED (parse: {e})", 0, str(list(r0.items())[:4]))
        else:
            res[nm] = False; log("control", nm, f"CONTROL FAILED ({st}; wide search rows={0 if rows is None else len(rows)})", 0)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--radius", type=float, default=2.0, help="match radius, arcsec")
    ap.add_argument("--wide", type=float, default=180.0, help="wide-cone radius used to prove that a catalogue answered, arcsec")
    a = ap.parse_args()
    cand = pd.read_csv(a.list)
    ctrl = positive_controls(80.5, -69.5)
    # SIMBAD holds the MACHO / EROS / OGLE microlensing events as objects of type 'Lev' (LensingEv):
    # control = it must return at least one such object within 3 deg of the LMC
    df, st = tap_csv(SIMBAD_TAPS, "SELECT TOP 20 main_id, ra, dec, otype FROM basic WHERE otype = 'Lev' AND "
                     "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 80.9, -69.75, 3.0)) = 1")
    ok = df is not None and len(df) > 0
    ctrl["SIMBAD_microlensing_objects"] = bool(ok)
    log("control", "SIMBAD_ulens(Lev)", st if ok else f"CONTROL FAILED ({st})", 0 if df is None else len(df), "" if not ok else "e.g. " + ", ".join(df.main_id.astype(str).head(4)))
    # local copy of the OGLE-III+IV LMC microlensing events (Mroz et al. 2024, Table 5, from the OGLE archive)
    ul = []
    up = os.path.join(WORK, "ext", "ogle_ulens", "table5.txt")
    if os.path.exists(up):
        from astropy.coordinates import SkyCoord; import astropy.units as u
        for line in open(up):
            if line.startswith("#") or not line.strip(): continue
            q = line.split(); c = SkyCoord(q[1], q[2], unit=(u.hourangle, u.deg)); ul.append((q[0], c.ra.deg, c.dec.deg))
    ul = pd.DataFrame(ul, columns=["name", "ra", "dec"])
    ctrl["OGLE_ulens_local"] = bool(len(ul) > 0)
    # Skydex (public index of findings by other groups mining the same Roman release): local position index
    # built by code/skydex/build_index.py; matched with the same logic as code/skydex/match.py (5 arcsec).
    sk_dir = os.path.join(ROOT, "work", "skydex_index"); skP = None; sk_ver = "index missing"
    try:
        sk_ver = open(os.path.join(sk_dir, "VERSION.txt")).read().split("\n")[0]
        skP = pd.read_csv(os.path.join(sk_dir, "positions.csv"))
        # positive control: the published LMC 15-min variable (program 1018 data) must be returned
        d = np.hypot((skP.ra_deg - 80.382557) * np.cos(np.radians(-69.18078)), skP.dec_deg + 69.180780) * 3600
        ctrl["Skydex_index"] = bool((d < 1).any() and (skP.finding_id[d < 1] == "roman-lmc-15min-ir-variable").any())
        log("control", "Skydex_index", "OK" if ctrl["Skydex_index"] else "CONTROL FAILED", int((d < 1).sum()), sk_ver)
    except Exception as e:
        ctrl["Skydex_index"] = False; log("control", "Skydex_index", f"CONTROL FAILED ({type(e).__name__})", 0)
    # Transient Name Server: one plain scripted request with an honest client name; TNS refuses scripts
    # without a registered bot id, in which case it is recorded as NOT CHECKED (no workaround attempted).
    tns_status = "NOT CHECKED"
    try:
        r = requests.get("https://www.wis-tns.org/search", params=dict(ra="80.5", decl="-69.5", radius="60", coords_unit="arcsec", format="csv"), headers=HDR, timeout=30)
        tns_ok = r.status_code == 200 and not r.text.lstrip().startswith("<")
        tns_status = "reachable" if tns_ok else f"NOT CHECKED: TNS refused the scripted request (HTTP {r.status_code})"
    except Exception as e:
        tns_ok = False; tns_status = f"NOT CHECKED: {type(e).__name__}"
    ctrl["TNS"] = bool(tns_ok); log("control", "TNS", tns_status, 0)
    og = pd.read_csv(os.path.join(WORK, "ext", "ogle_lmc_field.csv"))
    ogdate = open(os.path.join(WORK, "ext", "ogle", "download_date.txt")).read().strip()
    summ = []
    for _, c in cand.iterrows():
        print(f"{c['name']}  {c.ra:.5f} {c.dec:.5f}")
        row = dict(name=c["name"], ra=c.ra, dec=c.dec, query_utc=now())
        sep = np.hypot((og.ra.values - c.ra) * np.cos(np.radians(c.dec)), og.dec.values - c.dec) * 3600
        k = np.where(sep < a.radius)[0]
        row["OGLE_OCVS_local"] = "; ".join(f"{og.ogle_id[i]} ({og.cls[i]}/{og.subtype[i]}, P={og.period[i]} d, {sep[i]:.2f}\")" for i in k) if len(k) else "no match"
        log(c["name"], "OGLE_OCVS_local", "OK", len(k), f"files downloaded {ogdate}")
        if len(ul):
            sepu = np.hypot((ul.ra.values - c.ra) * np.cos(np.radians(c.dec)), ul.dec.values - c.dec) * 3600
            ku = np.where(sepu < 5.0)[0]
            row["OGLE_LMC_ulens_events_local"] = "; ".join(f"{ul.name[i]} ({sepu[i]:.2f}\")" for i in ku) if len(ku) else f"no match within 5\" (nearest {ul.name[int(np.argmin(sepu))]} at {sepu.min() / 60:.1f}')"
            log(c["name"], "OGLE_ulens_local", "OK", len(ku), row["OGLE_LMC_ulens_events_local"])
        else:
            row["OGLE_LMC_ulens_events_local"] = "FAILED: local table missing"
        if skP is not None and ctrl.get("Skydex_index"):
            d = np.hypot((skP.ra_deg.values - c.ra) * np.cos(np.radians(c.dec)), skP.dec_deg.values - c.dec) * 3600
            ks = np.where(d < 5.0)[0]
            row["Skydex"] = ("; ".join(f"{skP.finding_id[i]} ({skP.origin[i]}, {d[i]:.2f}\")" for i in ks[np.argsort(d[ks])][:5]) if len(ks)
                             else f"no match within 5 arcsec (nearest indexed position {d.min():.0f} arcsec; {sk_ver})")
            log(c["name"], "Skydex_index", "OK", len(ks), row["Skydex"])
        else:
            row["Skydex"] = "NOT CHECKED: index unavailable"; log(c["name"], "Skydex_index", "FAILED", 0)
        if tns_ok:
            try:
                r = requests.get("https://www.wis-tns.org/search", params=dict(ra=f"{c.ra:.6f}", decl=f"{c.dec:.6f}", radius="5", coords_unit="arcsec", format="csv"), headers=HDR, timeout=30)
                nl = [l for l in r.text.splitlines() if l.strip()]
                row["TNS"] = "no match within 5 arcsec" if len(nl) <= 1 else "; ".join(nl[1:4])[:300]
            except Exception as e:
                row["TNS"] = f"FAILED: {type(e).__name__}"
        else:
            row["TNS"] = tns_status
        log(c["name"], "TNS", row["TNS"][:60], 0)
        df, st = simbad_cone(c.ra, c.dec, a.radius)
        if df is None: row["SIMBAD"] = st
        else: row["SIMBAD"] = "; ".join(f"{m} ({o}, {s:.2f}\")" for m, o, s in zip(df.main_id, df.otype, df.sep)) if len(df) else "no match"
        log(c["name"], "SIMBAD", st if ctrl.get("SIMBAD") or df is None else st + " (control failed)", 0 if df is None else len(df), row["SIMBAD"])
        df, st = gaia_cone(c.ra, c.dec, 1.0)
        if df is None: row["Gaia_DR3_source"] = st
        else: row["Gaia_DR3_source"] = "; ".join(f"{sid} (G={g:.2f}, var={v}, {s:.2f}\")" for sid, g, v, s in zip(df.source_id, df.phot_g_mean_mag, df.phot_variable_flag, df.sep)) if len(df) else "no source within 1\""
        log(c["name"], "Gaia_DR3_source", st, 0 if df is None else len(df), row["Gaia_DR3_source"])
        for nm, cat in VIZ_CATS.items():
            if "ulens" in nm and not ctrl.get(nm):
                row[nm] = "NOT CHECKED: catalogue not reachable on any VizieR mirror (positive control failed)"
                log(c["name"], nm, "SKIPPED (control failed)", 0); continue
            # The mirror sometimes answers with an empty table although rows exist (seen in testing).  A cone
            # of the match radius alone therefore cannot establish "no match": query a WIDE cone sorted by
            # distance; "no match" is only accepted when that same answer contains other rows of the catalogue.
            wide = a.wide if "ulens" not in nm else 5 * 3600
            rows, st, k = None, "FAILED: not attempted", 0
            for k in range(3):
                rows, st = viz_cone(cat, c.ra, c.dec, wide, maxrows=5)
                if rows: break
                time.sleep(5)
            if rows is None:
                row[nm] = st; log(c["name"], nm, st, 0)
            elif not rows:
                row[nm] = f"INCONCLUSIVE: mirror returned no rows within {wide:g} arcsec in 3 attempts (empty region or silent failure)"
                log(c["name"], nm, "INCONCLUSIVE (no rows in wide cone)", 0)
            else:
                near = [r for r in rows if float(r.get("_r", "1e9") or 1e9) <= a.radius]
                if near:
                    row[nm] = "; ".join(" ".join(f"{kk}={v}" for kk, v in list(r.items())[:8]) for r in near[:3])
                else:
                    row[nm] = f"no match within {a.radius:g} arcsec (nearest catalogue row at {float(rows[0]['_r']):.1f} arcsec)"
                log(c["name"], nm, "OK", len(near), row[nm])
        summ.append(row)
    pd.DataFrame(summ).to_csv(a.out + "_summary.csv", index=False)
    pd.DataFrame(LOG).to_csv(a.out + "_querylog.csv", index=False)
    json.dump(ctrl, open(a.out + "_controls.json", "w"), indent=1)
    print("positive controls:", ctrl)
