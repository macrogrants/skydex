import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, time, json
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-xray/1.0 (public catalogue cross-match)"}
SIMBAD="https://simbad.harvard.edu/simbad/sim-tap/sync"; NED="https://ned.ipac.caltech.edu/tap/sync"
OUT="work/muse_xray"; log=open(f"{OUT}/04_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def tap(url,q,timeout=70):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
        if r.status_code==200 and not r.text.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(r.text)),"OK"
        return None,f"FAILED {r.status_code} {r.text[:150]!r}"
    except Exception as e:
        return None,f"FAILED {e!r}"[:200]
# controls
c,st=tap(SIMBAD,"SELECT TOP 3 main_id,ra,dec,otype FROM basic WHERE main_id='M 31'"); say("SIMBAD ctrl",st, c.to_dict("records") if c is not None else None)
c2,st2=tap(NED,"SELECT TOP 3 prefname,prefphytype,ra,dec FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',10.6847,41.2687,0.01))"); say("NED ctrl",st2, (c2.to_dict("records")[:2] if c2 is not None else None))
rows=[]
for prog in ["1049","1062"]:
    R=pd.read_csv(f"{OUT}/match_dedup_real_{prog}.csv")
    M=R[R.match3].copy()
    say(prog,"classifying",len(M))
    for _,r in M.iterrows():
        ra,dec=float(r.roman_ra),float(r.roman_dec)
        rad=3/3600
        sdf,sst=tap(SIMBAD,f"SELECT TOP 20 main_id,ra,dec,otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad:.6f}))")
        if sdf is not None and len(sdf):
            sdf["sep"]=np.hypot((sdf.ra-ra)*np.cos(np.deg2rad(dec))*3600,(sdf.dec-dec)*3600); sdf=sdf.sort_values("sep")
            sim="; ".join(f"{a.main_id}({a.otype},{a.sep:.2f}\")" for a in sdf.itertuples())
        elif sdf is not None: sim="none<=3arcsec"
        else: sim=f"FAILED({sst})"
        ndf,nst=tap(NED,f"SELECT TOP 20 prefname,prefphytype,ra,dec,z FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad:.6f}))")
        if ndf is not None and len(ndf):
            ndf["sep"]=np.hypot((ndf.ra-ra)*np.cos(np.deg2rad(dec))*3600,(ndf.dec-dec)*3600); ndf=ndf.sort_values("sep")
            ned="; ".join(f"{a.prefname}({a.prefphytype},z={a.z},{a.sep:.2f}\")" for a in ndf.itertuples())
        elif ndf is not None: ned="none<=3arcsec"
        else: ned=f"FAILED({nst})"
        rows.append(dict(prog=prog,main_id=r.main_id,xra=r.xra,xdec=r.xdec,sep=float(r.sep_nearest),roman_ra=ra,roman_dec=dec,simbad_cone=sim,ned_cone=ned,simbad_status=sst,ned_status=nst))
        say(prog,r.main_id,"SIM:",sim[:160],"| NED:",ned[:160])
    time.sleep(1)
pd.DataFrame(rows).to_csv(f"{OUT}/classification_match3.csv",index=False)
say("done rows",len(rows))
