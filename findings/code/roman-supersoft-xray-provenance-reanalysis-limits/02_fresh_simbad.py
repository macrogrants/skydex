import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, time, math
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-supersoft/1.0 (public catalogue cross-match)"}
SIMBAD="https://simbad.harvard.edu/simbad/sim-tap/sync"
VIZIER="https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
OUT="work/muse_supersoft"
log=open(f"{OUT}/02_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def tap(url,q,timeout=60):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
        if r.status_code==200 and not r.text.lstrip().startswith("<"):
            try: return pd.read_csv(io.StringIO(r.text)),"OK"
            except Exception as e: return None,f"FAILED parse {e!r}"[:200]
        return None,f"FAILED {r.status_code} {r.text[:150]!r}"
    except Exception as e:
        return None,f"FAILED {e!r}"[:200]
CHANDRA_PREFIXES=("[CMC2016]","CXOC","COSMOS2015")
def is_chandra_label(mid):
    return isinstance(mid,str) and (mid.startswith("[CMC2016]") or mid.startswith("CXOC") or mid.startswith("COSMOS2015"))
def sep(ra1,dec1,ra2,dec2):
    return math.hypot((ra1-ra2)*math.cos(math.radians(dec1))*3600.0,(dec1-dec2)*3600.0)

# must-return control
c,st=tap(SIMBAD,"SELECT TOP 3 main_id,ra,dec,otype FROM basic WHERE main_id='M 31'",timeout=60)
say("SIMBAD M31 control",st, c.to_dict("records") if c is not None else None)
ctrl_ok = c is not None and len(c)>0
# VizieR: ONE retry, 60 s TAP_SCHEMA control (frozen)
v,vst=tap(VIZIER,"SELECT TOP 5 table_name FROM TAP_SCHEMA.tables",timeout=60)
say("VizieR one retry TAP_SCHEMA (60s)",vst, (v.to_dict("records")[:2] if v is not None else None), "=> VizieR survey tables", "NOT CHECKED" if not ctrl_ok or v is None else "control answered (no survey query run)")

ps=pd.read_csv(f"{OUT}/subset_matches.csv")
rows=[]
if ctrl_ok:
    for _,r in ps.iterrows():
        ra,dec=float(r.ra),float(r.dec)
        rad_arcsec=30.0 if r.prefix=="1RXS" else 3.0
        rad=rad_arcsec/3600.0
        sdf,sst=tap(SIMBAD,f"SELECT TOP 20 main_id,ra,dec,otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad:.6f}))",timeout=60)
        rec=dict(prog=r.prog,main_id=r.main_id,prefix=r.prefix,cone_radius_arcsec=rad_arcsec,status=sst,
                 n_rows=0,self_match_name="FALSE",self_sep_arcsec=None,nearest_x_name=None,nearest_x_sep_arcsec=None,
                 nearest_x_otype=None,nearest_chandra_label_x_name=None,nearest_chandra_label_x_sep_arcsec=None,
                 cone_contents="")
        if sdf is not None and len(sdf):
            sdf=sdf.copy(); sdf["sep"]=[sep(ra,dec,float(a),float(b)) for a,b in zip(sdf.ra,sdf.dec)]
            sdf=sdf.sort_values("sep"); rec["n_rows"]=len(sdf)
            rec["cone_contents"]="; ".join(f"{a.main_id}({a.otype},{a.sep:.2f}\")" for a in sdf.itertuples())
            xs=sdf[sdf.otype=="X"]
            if len(xs):
                a=xs.iloc[0]; rec.update(nearest_x_name=a.main_id,nearest_x_sep_arcsec=float(a.sep),nearest_x_otype=a.otype)
                ch=xs[xs.main_id.map(is_chandra_label)]
                if len(ch):
                    b=ch.iloc[0]; rec.update(nearest_chandra_label_x_name=b.main_id,nearest_chandra_label_x_sep_arcsec=float(b.sep))
            sm=sdf[sdf.main_id==r.main_id]
            if len(sm): rec.update(self_match_name="TRUE",self_sep_arcsec=float(sm.iloc[0].sep))
        rows.append(rec); say(r.prog,r.main_id,f"r={rad_arcsec}",sst,rec["cone_contents"][:180])
        time.sleep(0.3)
else:
    say("SIMBAD control FAILED: fresh cones NOT CHECKED")
pd.DataFrame(rows).to_csv(f"{OUT}/fresh_simbad_cones_S.csv",index=False)
say("done rows",len(rows))
