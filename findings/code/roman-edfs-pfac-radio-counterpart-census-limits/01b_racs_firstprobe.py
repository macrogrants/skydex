import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, json, time, datetime
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-radiocounter/1.0 (public catalogue cross-match)"}
OUT="work/muse_radiocounter"
log=open(f"{OUT}/01b_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
# FIRST dec probe
VIZ="https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
def parse_tsv(txt):
    lines=[l for l in txt.split("\n") if l and not l.startswith("#")]
    if len(lines)<3: return pd.DataFrame()
    hdr=lines[0].split("\t"); body=[l.split("\t") for l in lines[3:]]; body=[b for b in body if len(b)==len(hdr)]
    d=pd.DataFrame(body,columns=hdr)
    for c in d.columns:
        s=d[c].astype(str).str.strip(); v=pd.to_numeric(s.replace("",np.nan),errors="coerce")
        d[c]=v if (v.notna().sum()>=0.98*(s!="").sum() and (s!="").sum()>0 and c not in ("CompName","FIRST")) else s
    return d
probe={}
for dec in [62.0,65.0,68.0,70.0,73.0]:
    q="-source=VIII/92/first14&-out.max=100&-out=FIRST,_RAJ2000,_DEJ2000,Fpeak&-c=150.200000%+.6f&-c.rd=0.50000&-c.eq=J2000"%dec
    r=requests.get(VIZ+"?"+q,headers=UA,timeout=60)
    d=parse_tsv(r.text) if r.status_code==200 else pd.DataFrame()
    probe[str(dec)]=dict(n=int(len(d)),status=r.status_code,checked=now())
    say(now(),"FIRST probe ra150.2 dec",dec,"rows",len(d))
    time.sleep(1)
json.dump(probe,open(f"{OUT}/first_dec_probe.json","w"),indent=1)
# RACS-low grid over 1062 bbox, agy columns
CASDA="https://casda.csiro.au/casda_vo_tools/tap/sync"
def tap(q,timeout=90):
    for att in range(2):
        try:
            r=requests.post(CASDA,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="50000",QUERY=q),headers=UA,timeout=timeout)
            say(now(),"racs tap",r.status_code,len(r.text))
            if r.status_code==200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
            say(" bad",r.text[:250])
        except Exception as e: say(" err",repr(e)[:250])
        time.sleep(3)
    return None
frames=[]; centres=[]
for cra in np.arange(58.1,59.81,0.45):
    for cdec in np.arange(-49.75,-48.79,0.35):
        centres.append((float(cra),float(cdec)))
for cra,cdec in centres:
    q="SELECT source_name, ra, e_ra, dec, e_dec, total_flux_source, peak_flux, maj_axis FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',%.5f,%.5f,0.30000))"%(cra,cdec)
    d=tap(q)
    if d is not None and len(d): frames.append(d); say(" cone",cra,cdec,"rows",len(d))
    time.sleep(1)
D=pd.concat(frames,ignore_index=True).drop_duplicates("source_name") if frames else pd.DataFrame()
D.to_csv(f"{OUT}/radio_raw_1062_racs_low_grid.csv",index=False)
say("RACS grid raw dedup",len(D),"cones",len(centres))
json.dump(dict(status="OK" if len(D) else "EMPTY",n_raw=int(len(D)),n_cones=len(centres),checked=now()),open(f"{OUT}/fetch_1062_racs_low.json","w"),indent=1)
say("DONE")
