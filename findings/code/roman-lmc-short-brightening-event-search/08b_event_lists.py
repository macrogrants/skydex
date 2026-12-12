#!/usr/bin/env python
"""Step 8b (LMC): are the positions in published microlensing EVENT lists toward the LMC?

The cone searches of 08_crossmatch.py cannot prove that an event list answered (no event lies near its control
position), so here each list is fetched WHOLE and matched locally; a list counts as checked only if it returned
events with coordinates, and the number of its events inside the Roman field is reported.
  1. SIMBAD (TAP, CfA mirror first): every object typed as a lensing event or candidate within 4 degrees of the LMC
     centre, and, by survey, every object that carries an event identifier (MACHO LMC n, MACHO yy-LMC-n, EROS...LMC...,
     OGLE LMC-n, MOA...LMC...); a survey with no such object in SIMBAD is recorded as not checked.
  2. The local copy of the OGLE-III + OGLE-IV LMC event table of Mroz et al. 2024 (table5.txt, downloaded from
     the OGLE archive by the first LMC search of this project).
  3. VizieR: the catalogue identifiers one would expect for the MACHO, EROS-2 and OGLE event tables are asked for
     on the CfA mirror; a "not found" answer is recorded as such (the event tables of those papers are not in VizieR
     under these identifiers, or the mirror does not hold them).

  08b_event_lists.py --list positions.csv [--radius 5]      (columns name, ra, dec; degrees)
Outputs: <list stem>_event_lists.csv, _event_lists.txt next to the list.
"""
import os, sys, io, argparse
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from vizier import tap, now

HDR = {"User-Agent": "python-requests"}
SIMBAD_TAPS = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
VIZ_ASU = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
IDS = {"MACHO 5.7 yr LMC events (Alcock et al. 2000)": "J/ApJ/542/281", "EROS-2 Magellanic candidates (Tisserand et al. 2007)": "J/A+A/469/387",
       "OGLE-II LMC (Wyrzykowski et al. 2009)": "J/MNRAS/397/1228", "OGLE-III LMC (Wyrzykowski et al. 2011)": "J/MNRAS/413/493",
       "OGLE-III+IV LMC (Mroz et al. 2024)": "J/ApJS/273/4"}
FIELD = (80.6, -69.5, 0.6)          # centre and radius (deg) enclosing the Roman LMC field


def sep(ra, dec, ra0, dec0):
    return np.hypot((np.asarray(ra, "f8") - ra0) * np.cos(np.radians(dec0)), np.asarray(dec, "f8") - dec0) * 3600.0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--list", required=True); ap.add_argument("--radius", type=float, default=5.0); a = ap.parse_args()
    T = pd.read_csv(a.list); out = []; rows = []
    def say(*x):
        s = " ".join(str(v) for v in x); print(s, flush=True); out.append(s)
    def match(label, names, ra, dec, status):
        nfield = int((sep(ra, dec, FIELD[0], FIELD[1]) < FIELD[2] * 3600).sum())
        r = dict(list=label, status=status, n_events=len(ra), n_in_roman_field=nfield); hits = []
        for t in T.itertuples():
            s = sep(ra, dec, t.ra, t.dec); k = int(np.argmin(s))
            if s[k] <= a.radius: hits.append(f"{t.name}: {names[k]} at {s[k]:.2f} arcsec")
            r[f"nearest_arcsec_{t.name}"] = round(float(s[k]), 2)
        r["matches"] = "; ".join(hits) if hits else "none"
        say(f"  {label}: {len(ra)} events with coordinates, {nfield} inside the Roman field; matches within {a.radius} arcsec: {r['matches']}"); rows.append(r)
    say(f"event-list check run {now()} for {len(T)} positions, radius {a.radius} arcsec")
    # 1. SIMBAD: (a) objects typed as lensing events; (b) by survey, objects carrying an event identifier
    def simbad(q):
        for url in SIMBAD_TAPS:
            df, st = tap(url, q, timeout=120, retries=1)
            if df is not None: return df, f"OK ({url.split('/')[2]}) {now()}"
        return None, st
    df, st = simbad("SELECT main_id, ra, dec, otype FROM basic WHERE (otype = 'Lev' OR otype = 'LI?' OR otype = 'Le?') AND ra IS NOT NULL AND "
                    "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 80.9, -69.75, 4.0)) = 1")
    if df is None or not len(df):
        say(f"  SIMBAD objects typed as lensing events: NOT CHECKED ({st})"); rows.append(dict(list="SIMBAD objects typed as lensing events, within 4 deg", status=f"NOT CHECKED: {st}", n_events=0))
    else:
        match("SIMBAD objects typed as lensing events, within 4 deg of the LMC centre", list(df.main_id.astype(str)), df.ra.values, df.dec.values, st)
    PAT = {"MACHO": ["MACHO LMC %", "MACHO %-LMC-%"], "EROS": ["EROS%LMC%"], "OGLE": ["OGLE LMC-%", "OGLE %-LMC-%"], "MOA": ["MOA%LMC%"]}
    for k, pats in PAT.items():
        cond = " OR ".join(f"i.id LIKE '{p_}'" for p_ in pats)
        d, st = simbad(f"SELECT TOP 5000 i.id, b.main_id, b.ra, b.dec, b.otype FROM ident AS i JOIN basic AS b ON i.oidref = b.oid WHERE ({cond}) AND b.ra IS NOT NULL" + (" AND b.otype = 'Lev'" if k == "OGLE" else ""))
        if d is None:
            say(f"  SIMBAD identifiers of {k} events: NOT CHECKED ({st})"); rows.append(dict(list=f"SIMBAD identifiers of {k} LMC events", status=f"NOT CHECKED: {st}", n_events=0)); continue
        d = d.drop_duplicates("main_id")
        if not len(d):
            say(f"  SIMBAD identifiers of {k} events ({' / '.join(pats)}): none listed: NOT CHECKED for {k}"); rows.append(dict(list=f"SIMBAD identifiers of {k} LMC events", status="none listed in SIMBAD under these patterns: not checked", n_events=0)); continue
        match(f"SIMBAD identifiers of {k} LMC events ({' / '.join(pats)}; object types {d.otype.value_counts().to_dict()})", list(d.id.astype(str)), d.ra.values, d.dec.values, st)
    # 2. local OGLE table
    up = os.path.join(ROOT, "work", "lmc", "ext", "ogle_ulens", "table5.txt")
    if os.path.exists(up):
        from astropy.coordinates import SkyCoord; import astropy.units as u
        ev = []
        for line in open(up):
            if line.startswith("#") or not line.strip(): continue
            w = line.split(); c = SkyCoord(w[1], w[2], unit=(u.hourangle, u.deg)); ev.append((w[0], c.ra.deg, c.dec.deg))
        ev = pd.DataFrame(ev, columns=["name", "ra", "dec"])
        match("OGLE-III+IV LMC events (Mroz et al. 2024, local copy of the OGLE archive table)", list(ev.name), ev.ra.values, ev.dec.values, "ok (local file, downloaded " + open(os.path.join(os.path.dirname(up), "download_date.txt")).read().strip() + ")")
    else:
        say("  local OGLE event table missing: NOT CHECKED")
    # 3. VizieR identifiers on the CfA mirror
    for label, cid in IDS.items():
        try:
            r = requests.get(VIZ_ASU, params={"-source": cid, "-out.max": "5", "-out.all": ""}, headers=HDR, timeout=60)
            err = [l for l in r.text.split("\n") if "Error=" in l]
            stt = ("not found on the CfA VizieR mirror: " + err[0].split("Error=")[1].strip()) if err else (f"HTTP {r.status_code}, {len(r.text)} bytes: table exists; NOT matched by this script")
        except Exception as e:      # noqa
            stt = f"NOT CHECKED: {type(e).__name__}"
        say(f"  VizieR {cid} ({label}): {stt}"); rows.append(dict(list=f"VizieR {cid} ({label})", status=stt, n_events=np.nan))
    stem = a.list[:-4]
    pd.DataFrame(rows).to_csv(stem + "_event_lists.csv", index=False); open(stem + "_event_lists.txt", "w").write("\n".join(out) + "\n")
