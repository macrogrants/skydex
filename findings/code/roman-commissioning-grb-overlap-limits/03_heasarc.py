"""HEASARC public TAP (https://heasarc.gsfc.nasa.gov/xamin/vo/tap): Fermi GBM burst and trigger catalogues and the
GRB position tables HEASARC holds.  Each table is fetched whole (small) or by date; a control query on a known burst
(GRB 170817A = GBM bn170817529) proves the service answers.

Inputs : none.   Outputs: work/grb/raw/heasarc/<table>.csv, heasarc_log.json
Run    : .venv/bin/python code/grb/03_heasarc.py      (sequential requests, generic client name)
"""
import os, sys, io, json, time, warnings
import requests, pandas as pd
from astropy.io.votable import parse_single_table
warnings.filterwarnings("ignore")
O = "the project root/work/grb/raw/heasarc"; os.makedirs(O, exist_ok=True)
T = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"; S = requests.Session(); S.headers["User-Agent"] = "astro-research-script/1.0"
log = {}


def q(adql, name):
    t0 = time.time()
    try:
        r = S.post(T, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="votable", QUERY=adql), timeout=300)
        if "QUERY_STATUS\" value=\"ERROR" in r.text[:2000]:
            log[name] = dict(query=adql, status="error", detail=r.text[:600]); print(name, "ERROR", r.text[300:600]); return None
        t = parse_single_table(io.BytesIO(r.content)).to_table().to_pandas()
        for c in t.columns:
            if t[c].dtype == object: t[c] = t[c].map(lambda v: v.decode() if isinstance(v, bytes) else v)
        t.to_csv(os.path.join(O, name + ".csv"), index=False)
        log[name] = dict(query=adql, status="ok", rows=len(t), http=r.status_code, seconds=round(time.time() - t0, 1), date=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        print(name, len(t), list(t.columns)[:14]); return t
    except Exception as e:
        log[name] = dict(query=adql, status="exception", detail=repr(e)[:300]); print(name, "EXC", repr(e)[:200]); return None
    finally:
        json.dump(log, open(os.path.join(O, "heasarc_log.json"), "w"), indent=1)


c = q("SELECT name,ra,dec,error_radius,trigger_time,t90 FROM fermigbrst WHERE name='GRB170817529'", "control_gbm_170817")
print(c)
q("SELECT table_name, description FROM TAP_SCHEMA.tables WHERE table_name LIKE '%grb%' OR table_name LIKE '%gbm%' OR table_name LIKE '%fermig%' OR table_name LIKE '%burst%' OR table_name LIKE '%ipn%' OR table_name LIKE '%hete%' OR table_name LIKE '%sax%' OR table_name LIKE '%maxi%' OR table_name LIKE '%calet%' OR table_name LIKE '%integral%'", "tables")
q("SELECT * FROM fermigbrst WHERE trigger_time > 61250", "fermigbrst_2026")     # MJD 61250 = 2026-07-29
q("SELECT * FROM fermigtrig WHERE trigger_time > 61250", "fermigtrig_2026")
q("SELECT * FROM swiftgrb", "swiftgrb")
q("SELECT * FROM grbcat", "grbcat")
