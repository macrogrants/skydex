#!/usr/bin/env python3
"""Gaia DR4 / DR3 variability status for a list of Gaia source IDs (ESA archive, synchronous TAP):
gaia_source.phot_variable_flag in both releases, and one query per DR4 vari_* table (the vari_summary table is not
used: filtering it by source_id timed out with HTTP 408 on 2026-12-09).  Every query is logged as ok / FAILED.
Control: a source taken from gaiadr4.vari_rotation_modulation itself must come back flagged.
Usage: 13_gaia_dr4_vari.py <candidates.csv with gaia_dr3> <out.json>"""
import sys, io, json, time, requests, pandas as pd
H={"User-Agent":"astro-research-script/1.0"}; ESA="https://gea.esac.esa.int/tap-server/tap/sync"
def q(s):
    for att in range(3):
        try:
            r=requests.get(ESA,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":s},headers=H,timeout=150)
            if r.status_code==200: return pd.read_csv(io.StringIO(r.text))
            err=f"http {r.status_code}"
        except Exception as e: err=repr(e)[:80]
        time.sleep(10)
    return err
ids=[int(x) for x in pd.read_csv(sys.argv[1]).gaia_dr3]
c=q("SELECT TOP 1 source_id FROM gaiadr4.vari_rotation_modulation"); ctrl=int(c.source_id[0]) if not isinstance(c,str) else None
lst=",".join(str(i) for i in ids+([ctrl] if ctrl else []))
out={"date_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"control_source":ctrl,"queries":{},"sources":{str(i):{} for i in ids+([ctrl] if ctrl else [])}}
for rel in ("gaiadr4","gaiadr3"):
    t=q(f"SELECT source_id,phot_variable_flag FROM {rel}.gaia_source WHERE source_id IN ({lst})")
    out["queries"][f"{rel}.gaia_source.phot_variable_flag"]="ok" if not isinstance(t,str) else "FAILED "+t
    if not isinstance(t,str):
        for r in t.itertuples(): out["sources"][str(r.source_id)][f"{rel}_phot_variable_flag"]=r.phot_variable_flag
tabs=q("SELECT table_name FROM tap_schema.tables WHERE schema_name=\x27gaiadr4\x27 AND table_name LIKE \x27%vari%\x27")
for tb in ([] if isinstance(tabs,str) else sorted(tabs.table_name)):
    if tb.endswith(("vari_summary","classifier_feature","rad_vel_statistics")): continue
    t=q(f"SELECT * FROM {tb} WHERE source_id IN ({lst})")
    out["queries"][tb]="ok" if not isinstance(t,str) else "FAILED "+t
    if isinstance(t,str): continue
    for r in t.to_dict("records"):
        keep={k:v for k,v in r.items() if k not in("solution_id","source_id") and not isinstance(v,float) or (isinstance(v,float) and v==v)}
        out["sources"][str(int(r["source_id"]))].setdefault("dr4_tables",{}).setdefault(tb.split(".")[1],[]).append({k:(round(v,5) if isinstance(v,float) else v) for k,v in list(keep.items())[:14]})
json.dump(out,open(sys.argv[2],"w"),indent=1,default=str)
for k,v in out["queries"].items(): print("QUERY",k,v)
for s,v in out["sources"].items(): print(s,("CONTROL " if ctrl and s==str(ctrl) else ""),v.get("gaiadr4_phot_variable_flag"),v.get("gaiadr3_phot_variable_flag"),json.dumps(v.get("dr4_tables",{}),default=str)[:700])
