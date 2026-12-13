import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, json, time, datetime, sys
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-radiocounter/1.0 (public catalogue cross-match)"}
OUT="work/muse_radiocounter"; os.makedirs(OUT,exist_ok=True)
log=open(f"{OUT}/00_canary_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
# VizieR ASU mirrors (copied pattern from code/qsopair/catq.py, generic UA)
VIZ=["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv","https://vizier.cds.unistra.fr/viz-bin/asu-tsv","https://vizier.idia.ac.za/viz-bin/asu-tsv"]
def parse_tsv(txt):
    lines=[l for l in txt.split("\n") if l and not l.startswith("#")]
    if len(lines)<3: return pd.DataFrame()
    hdr=lines[0].split("\t"); body=[l.split("\t") for l in lines[3:]]; body=[b for b in body if len(b)==len(hdr)]
    d=pd.DataFrame(body,columns=hdr)
    for c in d.columns:
        s=d[c].astype(str).str.strip(); v=pd.to_numeric(s.replace("",np.nan),errors="coerce")
        if v.notna().sum()>=0.98*(s!="").sum() and (s!="").sum()>0 and c not in ("CompName","FIRST","Name"):
            d[c]=v
    return d
def vizier(table,ra,dec,rad,cols,timeout=90):
    q="-source=%s&-out.max=200000&-out=%s&-c=%.6f%+.6f&-c.rd=%.5f&-c.eq=J2000"%(table,cols,ra,dec,rad)
    errs=[]
    for host in VIZ:
        try:
            r=requests.get(host+"?"+q,headers=UA,timeout=timeout)
            say(now(),"vizier",host.split("/")[2],table,"status",r.status_code,"len",len(r.text))
            if r.status_code==200 and "#" in r.text[:80]:
                d=parse_tsv(r.text); say(" -> rows",len(d)); return d,host
            errs.append(f"{host} HTTP{r.status_code} {r.text[:120]!r}")
        except Exception as e:
            errs.append(f"{host} {e!r}"); say("err",host,repr(e)[:200])
        time.sleep(2)
    return None,"FAILED "+" | ".join(errs)[:500]
def sep_as(ra1,dec1,ra2,dec2):
    return float(np.hypot((ra1-ra2)*np.cos(np.deg2rad(dec1))*3600,(dec1-dec2)*3600))
results={}
# 3C273 canary: 187.27792,+2.05239 famous radio quasar, VLASS+FIRST must return near source
for name,table,cols,idcol in [
 ("vlass_3c273","J/ApJS/255/30/comp","CompName,RAJ2000,DEJ2000,e_RAJ2000,e_DEJ2000,Ftot,e_Ftot,Fpeak,e_Fpeak,DCMaj,DupFlag,QualFlag,MainSample","CompName"),
 ("first_3c273","VIII/92/first14","FIRST,RAJ2000,DEJ2000,p(S),Fpeak,Fint,Rms,Maj,Min","FIRST")]:
    d,host=vizier(table,187.27792,2.05239,0.05,cols)
    ok=False; nearest=None
    if d is not None and len(d):
        try:
            ss=[sep_as(187.27792,2.05239,float(a),float(b)) for a,b in zip(d.RAJ2000,d.DEJ2000)]
            j=int(np.argmin(ss)); nearest=dict(name=str(d[idcol].values[j]),sep_as=ss[j],row={k:str(v) for k,v in d.iloc[j].to_dict().items()})
            ok=ss[j]<10
        except Exception as e: nearest={"err":repr(e)}
    results[name]=dict(ok=bool(ok),n=0 if d is None else len(d),host=str(host),nearest=nearest,checked=now())
    say(name,results[name])
    if d is not None: d.to_csv(f"{OUT}/canary_{name}.csv",index=False)
# RACS-low CASDA TAP canary at PKS 1934-638 (293.86,-63.71 approx J2000 19 39 25.0 -63 42 46) -> 293.854, -63.763
CASDA="https://casda.csiro.au/casda_vo_tools/tap/sync"
def tap(url,q,timeout=90):
    for att in range(2):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="10000",QUERY=q),headers=UA,timeout=timeout)
            say(now(),"tap",url.split("/")[2],r.status_code,len(r.text))
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),"OK"
            say(" tap bad",r.text[:300])
        except Exception as e: say(" tap err",repr(e)[:300])
        time.sleep(3)
    return None,"FAILED"
q="SELECT TOP 20 source_name, ra, e_ra, dec, e_dec, total_flux_source, peak_flux, maj_axis FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',293.854,-63.763,0.1))"
d,st=tap(CASDA,q)
ok=False; nearest=None
if d is not None and len(d):
    ss=[sep_as(293.854,-63.763,float(a),float(b)) for a,b in zip(d.ra,d.dec)]
    j=int(np.argmin(ss)); nearest=dict(sep_as=ss[j],row={k:str(v) for k,v in d.iloc[j].to_dict().items()}); ok=ss[j]<60
results["racs_low_pks1934"] =dict(ok=bool(ok),n=0 if d is None else len(d),status=st,nearest=nearest,checked=now())
say("racs_low_pks1934",results["racs_low_pks1934"])
if d is not None: d.to_csv(f"{OUT}/canary_racs_low.csv",index=False)
# SIMBAD Harvard canary (classification service)
d2,st2=tap("https://simbad.harvard.edu/simbad/sim-tap/sync","SELECT TOP 5 main_id, ra, dec, otype FROM basic WHERE main_id='M 31'")
results["simbad_m31"]=dict(ok=bool(d2 is not None and len(d2)>0),n=0 if d2 is None else len(d2),status=st2,checked=now(),rows=[] if d2 is None else d2.to_dict("records"))
say("simbad_m31",results["simbad_m31"])
json.dump(results,open(f"{OUT}/00_canary.json","w"),indent=1)
say("DONE canaries", {k:v.get("ok") for k,v in results.items()})
