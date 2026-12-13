import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, time, json, re
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-radiocounter/1.0 (public catalogue cross-match)"}
SIMBAD="https://simbad.harvard.edu/simbad/sim-tap/sync"; NED="https://ned.ipac.caltech.edu/tap/sync"
OUT="work/muse_radiocounter"; log=open(f"{OUT}/05_log.txt","w")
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
c,st=tap(SIMBAD,"SELECT TOP 3 main_id,ra,dec,otype FROM basic WHERE main_id='M 31'"); say("SIMBAD ctrl",st,c.to_dict("records") if c is not None else None)
c2,st2=tap(NED,"SELECT TOP 3 prefname,prefphytype,ra,dec FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',10.6847,41.2687,0.01))"); say("NED ctrl",st2,(c2.to_dict("records")[:2] if c2 is not None else None))
def classify(simbad_txt,ned_txt):
    s=str(simbad_txt); n=str(ned_txt)
    if s.startswith("FAILED") or n.startswith("FAILED"): return "FAILED_PARTIAL"
    if s.startswith("none") and n.startswith("none"): return "uncatalogued"
    # nearest type token from simbad cone string
    m=re.search(r"\(([^,]+),([0-9.]+)\"",s)
    typ=m.group(1) if m else ""
    if typ in ("AGN","QSO","Sy1","Sy2","BLL","LIN","Sy*","BLLac") or typ.startswith(("AGN","QSO","Sy","BLL")): return "known-AGN/QSO-like"
    if typ in ("G","rG","EmG","G *","PaG","IG","CllG") or typ.startswith("G") and "radio" not in typ.lower(): return "galaxy-host"
    if typ.startswith("*") or typ in ("PM*","WD*","V*","SR*","Mi*"): return "star"
    if typ=="X" or "radio" in typ.lower() or typ in ("Rad","rG") and False: return "radio/X-source-itself-or-galaxy"
    # NED fallback tokens
    if re.search(r"\((AGN|QSO|Sy1|Sy2|BLL)",n): return "known-AGN/QSO-like(NED)"
    if re.search(r"\((G|rG|EmG|IG)",n): return "galaxy-host(NED)"
    if s.startswith("none") and not n.startswith("none"): return "NED-only-object"
    return "other-named-object"
rows=[]
for prog in ["1062","1084"]:
    try: B=pd.read_csv(f"{OUT}/bright_matches_{prog}.csv")
    except Exception as e: say(prog,"no bright file",e); continue
    say(prog,"bright classifying",len(B))
    for _,r in B.iterrows():
        ra,dec=float(r.roman_ra),float(r.roman_dec); rad_as=5 if str(r["cat"])=="racs_low" else 3; rad=rad_as/3600
        sdf,sst=tap(SIMBAD,f"SELECT TOP 20 main_id,ra,dec,otype FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad:.6f}))")
        if sdf is not None and len(sdf):
            sdf["sep"]=np.hypot((sdf.ra-ra)*np.cos(np.deg2rad(dec))*3600,(sdf.dec-dec)*3600); sdf=sdf.sort_values("sep")
            sim="; ".join(f"{a.main_id}({a.otype},{a.sep:.2f}[\"])" for a in sdf.itertuples())
        elif sdf is not None: sim=f"none<={rad_as}arcsec"
        else: sim=f"FAILED({sst})"
        ndf,nst=tap(NED,f"SELECT TOP 20 prefname,prefphytype,ra,dec,z FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad:.6f}))")
        if ndf is not None and len(ndf):
            ndf["sep"]=np.hypot((ndf.ra-ra)*np.cos(np.deg2rad(dec))*3600,(ndf.dec-dec)*3600); ndf=ndf.sort_values("sep")
            ned="; ".join(f"{a.prefname}({a.prefphytype},z={a.z},{a.sep:.2f}[\"])" for a in ndf.itertuples())
        elif ndf is not None: ned=f"none<={rad_as}arcsec"
        else: ned=f"FAILED({nst})"
        cls=classify(sim,ned)
        rows.append(dict(prog=prog,cat=r["cat"],radio_id=r.radio_id,flux_mJy=r.flux_mJy,ra=float(r.ra),dec=float(r.dec),sep=float(r.sep),roman_ra=ra,roman_dec=dec,class_frozen=cls,simbad_cone=sim,ned_cone=ned,simbad_status=sst,ned_status=nst,filtinfo_json=r.filtinfo_json))
        say(prog,r.radio_id,"class",cls,"SIM:",sim[:150],"| NED:",ned[:150])
        time.sleep(1)
pd.DataFrame(rows).to_csv(f"{OUT}/bright_classification.csv",index=False)
say("done",len(rows))
