import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Fresh SIMBAD/NED cones (top60 cap) + Skydex for the headline pool. Frozen RULES (+NED honesty).
import io, datetime, subprocess, sys, time
import pandas as pd, numpy as np, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_gaiadr41061qso")
def load(fn):
    p=os.path.join(OUT,fn)
    return pd.read_csv(p,dtype={"source_id":str}) if os.path.exists(p) else pd.DataFrame()
U=load("headline_top60_for_cones.csv"); POOL=load("headline_pool_pre.csv")
S=requests.Session(); S.headers["User-Agent"]="sky-gaiadr41061qso/1.0"
SIM=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://tap.cds.unistra.fr/TAPVizieR/tap/sync"]
NED=["https://ned.ipac.caltech.edu/tap/sync"]
def q(adql,eps,tries=3,timeout=90):
    err=""
    for ep in eps:
        for a in range(tries):
            try:
                r=S.post(ep,data=dict(request="doQuery",lang="adql",format="csv",query=adql),timeout=timeout)
                if r.status_code==200 and not r.text.lstrip().startswith("<"):
                    return pd.read_csv(io.StringIO(r.text)),ep,""
                err="HTTP %d head=%r"%(r.status_code,r.text[:160])
                r2=S.post(ep,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),timeout=timeout)
                if r2.status_code==200 and not r2.text.lstrip().startswith("<"):
                    return pd.read_csv(io.StringIO(r2.text)),ep,""
                err="HTTP %d head=%r"%(r2.status_code,r2.text[:160])
            except Exception as e:
                err=repr(e)
            time.sleep(4*(a+1))
    return None,None,err
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=["SIMBAD/NED cones for headline pool top60 n=%d (pool_pre n=%d); %s UTC"%(len(U),len(POOL),now)]
def llog(m): log.append(m); print(m,flush=True)
c,ep,e1=q("SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 101.287, -16.716, 0.05)) = 1",SIM)
sim_ok=c is not None and len(c)>0 and c.main_id.astype(str).str.contains("alf CMa").any()
llog("SIMBAD canary Sirius: %s via %s rows=%s err=%s"%("PASS" if sim_ok else "FAIL",ep,None if c is None else len(c),e1))
c2,ep2,e2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 170.0062, 6.6901, 0.2)) = 1",NED,timeout=120)
ned_ok=c2 is not None and len(c2)>0
llog("NED canary ULAS field: %s via %s rows=%s err=%s"%("PASS" if ned_ok else "FAIL",ep2,None if c2 is None else len(c2),e2))
rows=[]
for _,r in U.iterrows():
    rec=dict(source_id=str(r.source_id),ra=float(r.roman_ra),dec=float(r.roman_dec)); Rr=10/3600.0; time.sleep(0.3); hits=[]
    sim_checked=""; ned_checked=""
    if sim_ok:
        d,_,ee=q("SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %r, %r, %r)) = 1"%(r.roman_ra,r.roman_dec,Rr),SIM)
        if d is None: rec.update(simbad="NOT CHECKED (query failed: %s)"%ee,simbad_id="",simbad_sep=np.nan,simbad_type="")
        elif len(d)==0: rec.update(simbad="no match within 10as",simbad_id="",simbad_sep=np.nan,simbad_type=""); sim_checked="ok"
        else:
            sep=np.hypot((d.ra-r.roman_ra)*np.cos(np.deg2rad(r.roman_dec)),d.dec-r.roman_dec)*3600; j=int(np.argmin(sep)); zc=d.rvz_redshift.iloc[j] if "rvz_redshift" in d else ""
            rec.update(simbad="%s type=%s z=%s"%(d.main_id.iloc[j],d.otype.iloc[j],zc),simbad_id=str(d.main_id.iloc[j]),simbad_sep=float(sep.iloc[j]),simbad_type=str(d.otype.iloc[j])); hits.append((float(sep.iloc[j]),str(d.otype.iloc[j]),"SIMBAD")); sim_checked="ok"
    else: rec.update(simbad="NOT CHECKED (canary failed)",simbad_id="",simbad_sep=np.nan,simbad_type="")
    if ned_ok:
        d,_,ee=q("SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %r, %r, %r)) = 1"%(r.roman_ra,r.roman_dec,Rr),NED,timeout=120)
        if d is None: rec.update(ned="NOT CHECKED (query failed: %s)"%ee,ned_id="",ned_sep=np.nan,ned_type="")
        elif len(d)==0: rec.update(ned="no match within 10as",ned_id="",ned_sep=np.nan,ned_type=""); ned_checked="ok"
        else:
            sep=np.hypot((d.ra-r.roman_ra)*np.cos(np.deg2rad(r.roman_dec)),d.dec-r.roman_dec)*3600; j=int(np.argmin(sep))
            rec.update(ned="%s type=%s z=%s"%(d.prefname.iloc[j],d.prefphytype.iloc[j],d.z.iloc[j]),ned_id=str(d.prefname.iloc[j]),ned_sep=float(sep.iloc[j]),ned_type=str(d.prefphytype.iloc[j])); hits.append((float(sep.iloc[j]),str(d.prefphytype.iloc[j]),"NED")); ned_checked="ok"
    else: rec.update(ned="NOT CHECKED (canary failed)",ned_id="",ned_sep=np.nan,ned_type="")
    up=" ".join(h[1].upper() for h in hits if h[0]<=2.0); simup=" ".join(h[1].upper() for h in hits if h[0]<=2.0 and h[2]=="SIMBAD")
    def is_qso(t): return any(k in t for k in ("QSO","AGN","SEYFERT","BL LAC","BLAZAR"))
    def is_gal(t): return any(k in t for k in ("GALAXY","SFG","ELG","LRG")) or t.strip()=="G"
    def is_star(t): return any(k in t for k in ("STAR","WD ")) or t.strip().startswith("*")
    both=(sim_checked=="ok" and ned_checked=="ok")
    if any(h[0]<=2.0 for h in hits):
        disp="KNOWN-QSO/AGN" if is_qso(up) else ("KNOWN-GALAXY" if is_gal(up) else ("KNOWN-STAR" if is_star(simup) else "KNOWN-OTHER<=2as"))
    elif hits: disp="FIELD-NEIGHBOUR (>2as only)"
    elif both: disp="UNCATALOGUED-CANDIDATE"
    elif sim_checked=="ok" and ned_checked!="ok": disp="SIMBAD-CLEAN-NED-NOT-CHECKED"
    elif ned_checked=="ok" and sim_checked!="ok": disp="NED-CLEAN-SIMBAD-NOT-CHECKED"
    else: disp="NOT-CHECKED"
    rec["disposition"]=disp; rows.append(rec); llog("%s disp=%s SIMBAD[%s] NED[%s]"%(r.source_id,disp,rec["simbad"],rec["ned"]))
K=pd.DataFrame(rows); K.to_csv(os.path.join(OUT,"known_top60.csv"),index=False)
# Skydex for ALL pool_pre rows (local)
sky_hit=set(); sky_detail={}
if len(POOL):
    inp=os.path.join(OUT,"pool_skydex_input.csv"); outp=os.path.join(OUT,"pool_skydex_matches.csv")
    P2=POOL.copy(); P2["idx"]=range(len(P2))
    P2[["idx","roman_ra","roman_dec"]].rename(columns={"roman_ra":"ra","roman_dec":"dec"}).to_csv(inp,index=False)
    try:
        rr=subprocess.run([sys.executable,"code/skydex/match.py","--csv",inp,"--id-col","idx","--ra-col","ra","--dec-col","dec","--radius","5","--out",outp],cwd=ROOT,capture_output=True,text=True,timeout=900)
        llog("Skydex csv match rc=%d head=%s"%(rr.returncode,rr.stdout[:300]))
        if not os.path.exists(outp):
            # Amendment A2: match.py --csv writes no output file when there are 0 matches
            # (verified 2026-12-14: rc=0, stdout "0 match(es)", no file). Treat as 0 hits.
            if rr.returncode==0:
                llog("Skydex matches rows=0 (no output file written by match.py; rc=0 stdout above)")
                M=pd.DataFrame(columns=["query"])
            else:
                raise FileNotFoundError("match.py rc=%d and no output file"%rr.returncode)
        else:
            M=pd.read_csv(outp)
        llog("Skydex matches rows=%d cols=%s"%(len(M),list(M.columns)))
        idcol="query" if "query" in M.columns else ("idx" if "idx" in M.columns else None)
        if len(M) and idcol:
            for _,mr in M.iterrows():
                sid=str(P2.loc[P2.idx==int(mr[idcol]),"source_id"].iloc[0]) if (P2.idx==int(mr[idcol])).any() else None
                if sid: sky_hit.add(sid); sky_detail[sid]=str(mr.to_dict())
        llog("Skydex idcol=%s hits n=%d %s"%(idcol,len(sky_hit),sorted(sky_hit)[:20]))
    except Exception as e: llog("Skydex NOT CHECKED %r"%e)
    try:
        rr=subprocess.run([sys.executable,"code/skydex/match.py","--program","1061"],cwd=ROOT,capture_output=True,text=True,timeout=300)
        txt=(rr.stdout or "")+(rr.stderr or "")
        llog("Skydex --program 1061 rc=%d chars=%d head=%s"%(rr.returncode,len(txt),txt[:800].replace(chr(10)," | ")))
    except Exception as e: llog("Skydex --program 1061 NOT CHECKED %r"%e)
# merge dispositions onto pool_pre (rest NOT CHECKED by cap)
if len(POOL):
    F=POOL.copy()
    if len(K):
        F=F.merge(K.drop(columns=["ra","dec"]),on="source_id",how="left")
    else:
        F["disposition"]="NOT-CHECKED"
    F["disposition"]=F["disposition"].fillna("NOT-CHECKED (beyond top60 cap)")
    F["simbad"]=F.get("simbad",pd.Series(["NOT CHECKED (beyond top60 cap)"]*len(F))).fillna("NOT CHECKED (beyond top60 cap)")
    F["ned"]=F.get("ned",pd.Series(["NOT CHECKED (beyond top60 cap)"]*len(F))).fillna("NOT CHECKED (beyond top60 cap)")
    F["skydex_hit"]=F.source_id.astype(str).isin(sky_hit)
    F["skydex_detail"]=[sky_detail.get(s,"") for s in F.source_id.astype(str)]
else:
    F=pd.DataFrame()
F.to_csv(os.path.join(OUT,"pool_with_disposition.csv"),index=False)
if len(F):
    unk=F[(F.disposition=="UNCATALOGUED-CANDIDATE")&(~F.skydex_hit)].copy()
else: unk=pd.DataFrame()
unk.to_csv(os.path.join(OUT,"unknowns_final.csv"),index=False)
llog("UNKNOWN final n=%d (pool_pre=%d top60coned=%d skydex_hits_pool=%d)"%(len(unk),len(POOL),len(U),len(sky_hit)))
if len(K): llog("dispositions top60:\n"+K.disposition.value_counts().to_string())
if len(F): llog("dispositions pool_pre:\n"+F.disposition.value_counts().to_string())
open(os.path.join(OUT,"known_log.txt"),"w").write("\n".join(log)+"\n"); print("\n".join(log[-8:]))
print("DONE03")
