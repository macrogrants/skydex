import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, datetime
import numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def log(s=""):
    print(s,flush=True); L.append(str(s))
M=pd.read_parquet(os.path.join(RES,"roman_dr4_matched.parquet"))
log(f"loaded matched rows={len(M)}")
# recovery per prior object
CRA,CDEC=250.4218,36.4599; COSD=np.cos(np.radians(CDEC))
def xy(ra,dec): return np.column_stack([(np.asarray(ra)-CRA)*COSD*3600.0,(np.asarray(dec)-CDEC)*3600.0])
prior_files=["work/m13/results/periodic_catalogue.csv","work/m13/results/candidates_final.csv","work/m13/results/new_variable_candidates.csv","skydex/m13var/objects.csv"]
priors=[]
for f in prior_files:
    d=pd.read_csv(os.path.join(ROOT,f)); d["srcfile"]=f.split("/")[-1]; priors.append(d[["name","ra","dec","srcfile"]] if "name" in d.columns else d.assign(name="").iloc[:,[0,1,2,3]] if False else d[["ra","dec"]].assign(name="",srcfile=f))
P=pd.concat(priors,ignore_index=True).drop_duplicates(subset=["ra","dec"])
tree=cKDTree(xy(M.ra,M.dec))
dp,ip=tree.query(xy(P.ra,P.dec),k=1)
P["roman_sep"]=dp; P["roman_is_vari"]=[bool(M.dr4_is_vari.values[i]) if dp_j<=2 else False for i,dp_j in zip(ip,dp)]
P["roman_matched"]=dp<=2
log(f"prior dedup objects={len(P)} roman_row<=2as={int(P.roman_matched.sum())} of those DR4-vari={int(P.roman_is_vari.sum())}")
P.to_csv(os.path.join(RES,"prior_recovery.csv"),index=False)
# short timescale amplitudes
try:
    ST=pd.read_csv(os.path.join(RAW,"short_timescale_m13.csv"),dtype={"source_id":str})
    amp={str(k):v for k,v in zip(ST.source_id,ST.amplitude_estimate)}
except Exception: amp={}
M["st_amp"]=[amp.get(str(s),np.nan) for s in M.dr4_source_id]
M["plx_snr"]=M.dr4_parallax.values/np.where(M.dr4_parallax_error.values>0,M.dr4_parallax_error.values,np.nan)
def selA():
    x=M[M.v3_newvar & M.dr4_period_table.isin(["rrlyrae","cepheid","eclipsing","long_period","rotation"])].copy(); x["fin_class"]="A_v3_period"; return x.sort_values(["dr4_class_prob","dr4_phot_g_mean_mag"],ascending=[False,True],na_position="last")
def selB():
    x=M[M.dr4_only & (M.dr4_pm_verdict=="outlier")].copy(); x["fin_class"]="B_dr4only_outlier"; return x.sort_values(["plx_snr","dr4_phot_g_mean_mag"],ascending=[False,True],na_position="last")
def selC():
    x=M[M.v3_newvar & (M.dr4_period_table=="short_timescale")].copy(); x["fin_class"]="C_v3_short"; return x.sort_values(["dr4_class_prob","dr4_phot_g_mean_mag"],ascending=[False,True],na_position="last")
def selD():
    x=M[M.v3_newvar].copy(); x["fin_class"]="D_v3_general"; return x.sort_values(["dr4_class_prob","dr4_phot_g_mean_mag"],ascending=[False,True],na_position="last")
def selE():
    x=M[M.dr4_only].copy(); x["fin_class"]="E_dr4only_bright"; return x.sort_values(["mag"],ascending=[True])
parts=[]; seen=set()
for fn,cap in [(selA,10**9),(selB,10),(selC,10),(selD,20),(selE,5)]:
    x=fn()
    taken=0
    for _,r in x.iterrows():
        key=(round(float(r.ra),6),round(float(r.dec),6))
        if key in seen: continue
        seen.add(key); rr=r.copy(); rr["fin_rank"]=len(seen); parts.append(rr); taken+=1
        if taken>=cap or len(parts)>=30: break
    log(f"finalist class from {fn.__name__}: rows={len(x)} taken_cum={len(parts)}")
F=pd.DataFrame(parts)
log(f"FINALISTS n={len(F)} classes={F.fin_class.value_counts().to_dict() if len(F) else {}}")
# nearest known names
known=pd.read_csv(os.path.join(ROOT,"work/m13/ext/known_all.csv"))
simb=pd.read_csv(os.path.join(ROOT,"work/m13/ext/simbad_field_0p75deg.csv"))
def nearest(df,posx,posy,namecol):
    tr=cKDTree(xy(df.ra,df.dec)); d,i=tr.query(xy(posx,posy),k=1); return d,[str(df[namecol].values[j]) for j in i]
if len(F):
    dk,nk=nearest(known,F.ra.values,F.dec.values,"name"); F["known_name"]=nk; F["known_sep"]=dk
    ds,ns=nearest(simb,F.ra.values,F.dec.values,"main_id"); F["simbadfield_name"]=ns; F["simbadfield_sep"]=ds
F.to_csv(os.path.join(RES,"finalists_prefresh.csv"),index=False)
# fresh SIMBAD cones (canary Algol)
TAP="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR={"User-Agent":"sky-gaiadr4m13/1.0 public-data research read-only TAP"}
def slog(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line,flush=True)
    with open(os.path.join(RAW,"simbad_query_log.txt"),"a") as f: f.write(line+"\n")
def simtap(name,ra,dec,tries=2):
    adql="SELECT main_id, otype, ra, dec, DISTANCE(POINT("+chr(39)+"ICRS"+chr(39)+",ra,dec),POINT("+chr(39)+"ICRS"+chr(39)+","+format(float(ra),".6f")+chr(44)+format(float(dec),".6f")+"))*3600 AS sep FROM basic WHERE 1=CONTAINS(POINT("+chr(39)+"ICRS"+chr(39)+",ra,dec),CIRCLE("+chr(39)+"ICRS"+chr(39)+","+format(float(ra),".6f")+chr(44)+format(float(dec),".6f")+","+format(2.0/3600,".6f")+")) ORDER BY sep"
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=adql),headers=HDR,timeout=90)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                slog(name+" FAILED HTTP %d head=%r"%(r.status_code,r.text[:160])); time.sleep(2); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False); slog(name+" OK n=%d"%len(df)); return df
        except Exception as e:
            slog(name+" FAILED %s %s"%(type(e).__name__,e)); time.sleep(2)
    return None
_canrow=simb.iloc[0]; can=simtap("simbad_canary_field",float(_canrow.ra),float(_canrow.dec))
canok=can is not None and len(can)>=1
slog("SIMBAD CANARY on-disk-field-row %s n=%s"%("PASS" if canok else "FAIL",None if can is None else len(can)))
rows=[]
if canok and len(F):
    for _,r in F.iterrows():
        sid=str(r.dr4_source_id); df=simtap("simbad_"+sid,float(r.ra),float(r.dec))
        if df is None: verdict="NOT_CHECKED"
        elif len(df): verdict="HIT: "+" ; ".join("%s (%s, %.2fas)"%(a,b,c) for a,b,c in zip(df.main_id,df.otype,df.sep))
        else: verdict="no SIMBAD hit within 2as"
        rows.append(dict(dr4_source_id=sid,fin_rank=int(r.fin_rank),simbad_fresh=verdict))
else:
    slog("SIMBAD canary failed: finalist cones NOT attempted (NOT_CHECKED)")
SR=pd.DataFrame(rows); SR.to_csv(os.path.join(RES,"simbad_fresh.csv"),index=False)
if len(F) and len(SR):
    F=F.merge(SR,on=["dr4_source_id","fin_rank"],how="left")
elif len(F): F["simbad_fresh"]="NOT_CHECKED"
F.to_csv(os.path.join(RES,"finalists.csv"),index=False)
log("DISPOSE DONE simbad rows=%d"%len(SR))
open(os.path.join(RES,"dispose_summary.txt"),"w").write("\n".join(L)+"\n")
