import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# NED-only fresh cones retry (03_cones NED canary got HTTP 502 proxy errors).
# Same frozen radii (30as query, 2as identity). More backoff tries.
import io, time, datetime, numpy as np, pandas as pd, requests
OUT="work/muse_keporphanx"; os.makedirs(f"{OUT}/cones",exist_ok=True)
HDR={"User-Agent":"keporphanx/1.0 public-data read-only TAP"}
Q=chr(39); LOG=open(f"{OUT}/cones_log.txt","a")
def lm(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); LOG.write(s+"\n"); LOG.flush()
NED="https://ned.ipac.caltech.edu/tap/sync"
def tap(name,adql,tries=5,timeout=120):
    open(f"{OUT}/cones/{name}.adql.txt","w").write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(NED,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"HTTP {r.status_code} head={r.text[:120]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(10*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"{OUT}/cones/{name}.csv",index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last=f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(10*(a+1))
    lm(f"{name} UNAVAILABLE :: {last}"); return None
def sep_as(ra1,dec1,ra2,dec2):
    ra1,dec1,ra2,dec2=[np.radians(x) for x in (ra1,dec1,ra2,dec2)]
    c=np.sin(dec1)*np.sin(dec2)+np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2)
    return float(np.degrees(np.arccos(np.clip(c,-1,1)))*3600)
nd=tap("ned_canary_retry","SELECT TOP 5 prefname, ra, dec FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, 50.673800, -37.208200, 0.010000)) = 1"%(Q,Q,Q,Q))
ned_ok=bool(nd is not None and len(nd)>0 and nd.prefname.astype(str).str.contains("NGC 1316").any())
lm(f"NED CANARY RETRY pass={ned_ok}")
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
rows=[]
for _,r in F.iterrows():
    rid=int(r.rid); ra=float(r.ra); dec=float(r.dec); name=f"ned_rid{rid}"
    def ned_cone():
        return tap(name,"SELECT TOP 10 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, %.6f, %.6f, %.6f)) = 1"%(Q,Q,Q,Q,ra,dec,30.0/3600),tries=3)
    if ned_ok:
        ndf=ned_cone()
        if ndf is None: nv="NOT_CHECKED (NED query failed)"; nn=None; nmin=np.nan
        else:
            nn=len(ndf)
            if nn:
                ndf=ndf.assign(sep=[sep_as(ra,dec,x,y) for x,y in zip(ndf.ra,ndf.dec)]).sort_values("sep")
                nmin=float(ndf.sep.iloc[0]); nid="; ".join(f"{m}({t},{s:.1f}as)" for m,t,s in zip(ndf.prefname,ndf.prefphytype,ndf.sep))
                nv="HIT<2as: "+nid if nmin<2 else "neighbour>=2as: "+nid
            else: nv="pass (no NED<30as)"; nmin=np.inf
    else: nv="NOT_CHECKED (NED canary failed)"; nn=None; nmin=np.nan
    rows.append(dict(rid=rid,ned_n=nn,ned_minsep=nmin,ned_verdict=nv))
    lm(f"rid{rid} NED[{nmin}] {nv}"); time.sleep(0.4)
pd.DataFrame(rows).to_csv(f"{OUT}/ned_retry_disposition.csv",index=False)
lm(f"NED RETRY DONE canary={ned_ok} n={len(rows)}")
