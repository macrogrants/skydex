import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, json, time, datetime
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-radiocounter/1.0 (public catalogue cross-match)"}
OUT="work/muse_radiocounter"
log=open(f"{OUT}/00b_canary_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
VIZ=["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv","https://vizier.cds.unistra.fr/viz-bin/asu-tsv","https://vizier.idia.ac.za/viz-bin/asu-tsv"]
def parse_tsv(txt):
    lines=[l for l in txt.split("\n") if l and not l.startswith("#")]
    if len(lines)<3: return pd.DataFrame()
    hdr=lines[0].split("\t"); body=[l.split("\t") for l in lines[3:]]; body=[b for b in body if len(b)==len(hdr)]
    d=pd.DataFrame(body,columns=hdr)
    for c in d.columns:
        s=d[c].astype(str).str.strip(); v=pd.to_numeric(s.replace("",np.nan),errors="coerce")
        if v.notna().sum()>=0.98*(s!="").sum() and (s!="").sum()>0 and c not in ("CompName","FIRST"):
            d[c]=v
        else: d[c]=s
    return d
def vizier(table,ra,dec,rad,cols,timeout=90):
    q="-source=%s&-out.max=200000&-out=%s&-c=%.6f%+.6f&-c.rd=%.5f&-c.eq=J2000"%(table,cols,ra,dec,rad)
    for host in VIZ:
        try:
            r=requests.get(host+"?"+q,headers=UA,timeout=timeout)
            say(now(),"vizier",host.split("/")[2],table,ra,dec,rad,r.status_code,len(r.text))
            if r.status_code==200 and "#" in r.text[:80]:
                d=parse_tsv(r.text); say(" rows",len(d)); return d,host
        except Exception as e: say(" err",repr(e)[:200])
        time.sleep(2)
    return None,"FAILED"
def sep_as(ra1,dec1,ra2,dec2): return float(np.hypot((ra1-ra2)*np.cos(np.deg2rad(dec1))*3600,(dec1-dec2)*3600))
def nearest(d,ra,dec,racol,deccol,idcol):
    if d is None or len(d)==0: return None
    ss=[sep_as(ra,dec,float(a),float(b)) for a,b in zip(d[racol],d[deccol])]
    j=int(np.argmin(ss)); return dict(name=str(d[idcol].values[j]),sep_as=ss[j],ra=float(d[racol].values[j]),dec=float(d[deccol].values[j]),row={k:str(v) for k,v in d.iloc[j].to_dict().items()})
res={}
# FIRST at 3C273 with numeric _RAJ
d,h=vizier("VIII/92/first14",187.27792,2.05239,0.05,"FIRST,RAJ2000,DEJ2000,p(S),Fpeak,Fint,Rms,Maj,Min,_RAJ2000,_DEJ2000")
n=nearest(d,187.27792,2.05239,"_RAJ2000","_DEJ2000","FIRST"); res["first_3c273"]=dict(ok=bool(n and n["sep_as"]<10),n=0 if d is None else len(d),nearest=n,host=str(h),checked=now())
say("first_3c273",res["first_3c273"])
# VLASS at 3C286 and at on-disk F34 VLASS component J172150.04+730234.9 (260.45851919,73.04303722)
for label,ra,dec in [("vlass_3c286",202.78453,30.50916),("vlass_f34known",260.45851919,73.04303722),("vlass_3c273_retry",187.27792,2.05239)]:
    d,h=vizier("J/ApJS/255/30/comp",ra,dec,0.05,"CompName,RAJ2000,DEJ2000,e_RAJ2000,e_DEJ2000,Ftot,e_Ftot,Fpeak,e_Fpeak,DCMaj,DupFlag,QualFlag,MainSample,_RAJ2000,_DEJ2000")
    n=nearest(d,ra,dec,"_RAJ2000","_DEJ2000","CompName"); res[label]=dict(ok=bool(n and n["sep_as"]<10),n=0 if d is None else len(d),nearest=n,host=str(h),checked=now())
    say(label,res[label])
    if d is not None: d.to_csv(f"{OUT}/canary_{label}.csv",index=False)
    time.sleep(1)
# RACS-low CASDA at Pictor A approx 79.867,-45.767 cone 0.2 and at EDFS centre cone 0.5
CASDA="https://casda.csiro.au/casda_vo_tools/tap/sync"
def tap(url,q,timeout=90):
    for att in range(2):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="10000",QUERY=q),headers=UA,timeout=timeout)
            say(now(),"tap",url.split("/")[2],r.status_code,len(r.text))
            if r.status_code==200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
            say(" bad",r.text[:250])
        except Exception as e: say(" err",repr(e)[:250])
        time.sleep(3)
    return None
for label,ra,dec,rad in [("racs_pictora",79.867,-45.767,0.2),("racs_edfscentre",58.90,-49.24,0.5)]:
    q="SELECT TOP 50 source_name, ra, e_ra, dec, e_dec, total_flux_source, peak_flux, maj_axis FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',%s,%s,%s))"%(ra,dec,rad)
    d=tap(CASDA,q); n=nearest(d,ra,dec,"ra","dec","source_name") if d is not None else None
    res[label]=dict(ok=bool(d is not None and len(d)>0),n=0 if d is None else len(d),nearest=n,checked=now())
    say(label,res[label])
    if d is not None: d.to_csv(f"{OUT}/canary_{label}.csv",index=False)
json.dump(res,open(f"{OUT}/00b_canary.json","w"),indent=1)
say("DONE",{k:v.get("ok") for k,v in res.items()})
