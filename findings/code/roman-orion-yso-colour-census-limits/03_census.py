import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, glob
from scipy.spatial import cKDTree
OUT="./work/muse_orionyso"; MST="./work/irvar/master/orion_master.parquet"
FILTS=["f062","f106","f146","f158","f213"]; NIR=["f106","f146","f158","f213"]
cols=["cid","ra","dec"]
for f in FILTS: cols+=[f"f_{f}",f"e_{f}",f"n_{f}",f"sat_{f}",f"pflag_{f}",f"ext_{f}"]
m=pd.read_parquet(MST,columns=cols); print("master",len(m),flush=True)
def ab(fx): return 31.4-2.5*np.log10(np.where(fx>0,fx,np.nan))
for f in FILTS:
    m[f"mag_{f}"]=ab(m[f"f_{f}"].values); m[f"snr_{f}"]=m[f"f_{f}"].values/np.where(m[f"e_{f}"].values>0,m[f"e_{f}"].values,np.nan)
m["c106_213"]=m.mag_f106-m.mag_f213; m["c146_213"]=m.mag_f146-m.mag_f213; m["c158_213"]=m.mag_f158-m.mag_f213; m["c062_106"]=m.mag_f062-m.mag_f106
tierB=np.ones(len(m),bool)
for f in NIR: tierB &= (m[f"n_{f}"].values>=3)
def qual(f): return (m[f"sat_{f}"].values<0.5)&(m[f"pflag_{f}"].values==0)&np.isfinite(m[f"snr_{f}"].values)&(m[f"snr_{f}"].values>=20)
qNIR=np.ones(len(m),bool)
for f in NIR: qNIR &= qual(f)
extok=(m.ext_f106.values<0.5)&(m.ext_f213.values<0.5)
magok=(m.mag_f213.values>=14.0)&(m.mag_f213.values<=23.5)&(m.mag_f106.values<=24.5)&(m.mag_f146.values<=24.5)
tierA=tierB&(m.n_f062.values>=3)&qual("f062")
sample_mask=tierB&qNIR&extok&magok
for nm,mask in [("master",np.ones(len(m),bool)),("tierB_n3_NIR",tierB),("tierB+quality_NIR",tierB&qNIR),("tierB+quality+ext",tierB&qNIR&extok),("SAMPLE_tierB+qual+ext+mag",sample_mask),("tierA_subset_of_sample",sample_mask&tierA)]:
    print(nm,int(mask.sum()),flush=True)
s=m[sample_mask].copy()
def box(df,a,b,c): return (df.c106_213.values>=a)&(df.c146_213.values>=b)&(df.c158_213.values>=c)
s["primary"]=box(s,1.20,0.55,0.35); s["strong"]=box(s,1.80,0.90,0.50); s["bluer"]=box(s,0.80,0.35,0.20)
s["shift_blue"]=box(s,1.20-0.80,0.55-0.40,0.35-0.25); s["shift_red"]=box(s,1.20+0.80,0.55+0.40,0.35+0.25)
# note shift_blue as defined is the bluer-offset box (thresholds lowered); bluer tier above is intermediate
oncd=np.hypot((s.ra.values-83.81875)*np.cos(np.radians(-5.387224))*3600,(s.dec.values+5.387224)*3600)/3600.0
s["onc_deg"]=oncd
strata={}
for nm,lo,hi in [("core_lt0.15",0,0.15),("mid_0.15_0.60",0.15,0.60),("far_gt0.60",0.60,1e9)]:
    sel=(oncd>=lo)&(oncd<hi); strata[nm]={"n_sample":int(sel.sum()),"n_primary":int((sel&s.primary.values).sum()),"frac":float((sel&s.primary.values).sum()/max(sel.sum(),1))}
print("STRATA",json.dumps(strata),flush=True)
summ={"cutflow":{"master":int(len(m)),"tierB":int(tierB.sum()),"tierB_quality":int((tierB&qNIR).sum()),"plus_ext":int((tierB&qNIR&extok).sum()),"SAMPLE":int(sample_mask.sum()),"tierA_in_sample":int((sample_mask&tierA).sum())},
"primary":int(s.primary.sum()),"strong":int(s.strong.sum()),"bluer_tier":int(s.bluer.sum()),"shift_blue_box":int(s.shift_blue.sum()),"shift_red_box":int(s.shift_red.sum()),
"primary_in_tierA":int((s.primary.values&tierA[sample_mask]).sum()),"strata":strata}
# SIMBAD
sim=pd.read_csv(os.path.join(OUT,"simbad_cone17.csv")); print("simbad cone",len(sim),flush=True)
cosd=np.cos(np.radians(-5.37))
def XY(ra,dec): return np.c_[np.asarray(ra)*cosd*3600.0,np.asarray(dec)*3600.0]
mtree=cKDTree(XY(m.ra.values,m.dec.values))
def match_to_master(ra,dec):
    d2,idx=mtree.query(XY(ra,dec),k=1); return d2,idx
# controls: within 1.0 deg of ONC
sim_onc=np.hypot((sim.ra.values-83.81875)*np.cos(np.radians(-5.387224))*3600,(sim.dec.values+5.387224)*3600)/3600.0
sim["onc_deg"]=sim_onc
ctrl={}
midx_by_cid={int(c):i for i,c in enumerate(m.cid.values)}
sample_cid=set(s.cid.values.tolist()); primary_cid=set(s[s.primary].cid.values.tolist())
def reason_for(idx):
    r=m.iloc[idx]
    for f in NIR:
        if not (r[f"n_{f}"]>=3): return f"not_tierB_n_{f}<3"
    for f in NIR:
        if not (r[f"sat_{f}"]<0.5): return f"sat_{f}>=0.5"
        if not (r[f"pflag_{f}"]==0): return f"pflag_{f}!=0"
        if not (np.isfinite(r[f"snr_{f}"]) and r[f"snr_{f}"]>=20): return f"snr_{f}<20"
    if not (r.ext_f106<0.5 and r.ext_f213<0.5): return "ext>=0.5"
    if not (14.0<=r.mag_f213<=23.5 and r.mag_f106<=24.5 and r.mag_f146<=24.5): return "mag_limit"
    if not (r.c106_213>=1.20): return "colour_F106-F213<1.20"
    if not (r.c146_213>=0.55): return "colour_F146-F213<0.55"
    if not (r.c158_213>=0.35): return "colour_F158-F213<0.35"
    return "RECOVERED"
rows=[]
for otype in ["Y*O","Y*?","TT*","Or*"]:
    sub=sim[(sim.otype==otype)&(sim.onc_deg<1.0)]
    if len(sub)==0: ctrl[otype]={"n_cone1deg":0}; continue
    dd,ii=match_to_master(sub.ra.values,sub.dec.values)
    matched=dd<=1.0
    rec=0; reasons={}
    for j,k in enumerate(np.where(matched)[0]):
        cid=int(m.cid.values[ii[k]]); rn="RECOVERED" if cid in primary_cid else reason_for(int(ii[k]))
        rows.append(dict(otype=otype,main_id=sub.main_id.values[k],ra=float(sub.ra.values[k]),dec=float(sub.dec.values[k]),sep_arcsec=float(dd[k]),cid=cid,reason=rn))
        reasons[rn]=reasons.get(rn,0)+1
        if rn=="RECOVERED": rec+=1
    ctrl[otype]={"n_cone1deg":int(len(sub)),"n_matched_master_1arcsec":int(matched.sum()),"n_unmatched":int((~matched).sum()),"recovered_primary":int(rec),"recovery_frac_of_matched":float(rec/matched.sum()) if matched.sum() else None,"reasons":reasons}
    print("CTRL",otype,ctrl[otype],flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT,"control_recovery.csv"),index=False)
summ["controls"]=ctrl
# survivors disposition vs SIMBAD cone (any object, nearest within 1 / 3 arcsec)
surv=s[s.primary].copy()
stree=cKDTree(XY(sim.ra.values,sim.dec.values))
dd,ii=stree.query(XY(surv.ra.values,surv.dec.values),k=1)
surv["simbad_sep1"]=dd; surv["simbad_main"]=sim.main_id.values[ii]; surv["simbad_otype"]=sim.otype.values[ii]
dd3,ii3=stree.query(XY(surv.ra.values,surv.dec.values),k=1)
def disp(r):
    if r.simbad_sep1<=1.0:
        o=str(r.simbad_otype)
        if o in ("Y*O","Y*?","TT*"): return "known_YSOtype_"+o
        if o=="Or*": return "known_Orion_variable_Or*"
        if o.startswith("G") or o in ("QSO","AGN"): return "known_galaxy_"+o
        if o in ("Mira","C*","SR*","LPV*","As*","sg*","RG*"): return "known_AGB_RSG_"+o
        return "known_other_"+o
    return "no_SIMBAD_match_1arcsec"
surv["disposition"]=surv.apply(disp,axis=1)
summ["disposition_counts"]={str(k):int(v) for k,v in surv.disposition.value_counts().items()}
print("DISP",summ["disposition_counts"],flush=True)
# colour excess significance rank + crowding (nearest other master source)
sig_col=np.sqrt((1.0857*s.snr_f106.values**-1)**2+(1.0857*s.snr_f213.values**-1)**2)
# surv already carries disposition/SIMBAD columns from above; do not rebuild it
sig=np.sqrt((1.0857/np.where(surv.snr_f106.values>0,surv.snr_f106.values,np.nan))**2+(1.0857/np.where(surv.snr_f213.values>0,surv.snr_f213.values,np.nan))**2)
surv["excess_sig"]=(surv.c106_213.values-1.20)/sig
ddn,iin=mtree.query(XY(surv.ra.values,surv.dec.values),k=3)
sep2=[]; 
for j in range(len(surv)):
    cand=[(float(ddn[j,k]),int(m.cid.values[iin[j,k]])) for k in range(3) if int(m.cid.values[iin[j,k]])!=int(surv.cid.values[j])]
    sep2.append(cand[0][0] if cand else np.nan)
surv["nearest_master_sep"]=sep2
# Skydex index nearest
sky_best=np.full(len(surv),np.inf); sky_name=[""]*len(surv)
for cand in ["./work/skydex_index/positions.csv","./work/skydex_index/findings.csv"]:
    try:
        sk=pd.read_csv(cand); print("skydex",cand,sk.shape,list(sk.columns)[:14],flush=True)
        rac=next((c for c in sk.columns if c.lower() in ("ra","ra_deg","raj2000","ra_j2000")),None)
        dcc=next((c for c in sk.columns if c.lower() in ("dec","dec_deg","dej2000","dec_j2000")),None)
        if rac and dcc:
            rr=pd.to_numeric(sk[rac],errors="coerce").values; dc=pd.to_numeric(sk[dcc],errors="coerce").values; ok=np.isfinite(rr)&np.isfinite(dc)
            tt=cKDTree(XY(rr[ok],dc[ok])); ddx,_=tt.query(XY(surv.ra.values,surv.dec.values),k=1)
            sky_best=np.minimum(sky_best,ddx)
            break
    except Exception as e: print("skydex err",e,flush=True)
surv["skydex_sep"]=sky_best
summ["skydex_within10arcsec"]=int((np.nan_to_num(sky_best,nan=1e9)<10).sum())
surv=surv.sort_values("excess_sig",ascending=False)
surv.to_csv(os.path.join(OUT,"survivors.csv"),index=False)
# sample colours subsample for figure
sub=s.sample(n=min(40000,len(s)),random_state=20261212) if len(s)>40000 else s
sub[["ra","dec","c106_213","c146_213","c158_213","c062_106","mag_f213","primary","strong","onc_deg"]].to_csv(os.path.join(OUT,"sample_colours.csv"),index=False)
# 1028 F146 repeat for survivors (read-only orionvars l4_1028)
p1028=[]
for fn in sorted(glob.glob("./work/muse_orionvars/l4_1028/*.parquet")):
    t=pd.read_parquet(fn,columns=["ra_psf","dec_psf","psf_flux","psf_flux_err","psf_flags"]); p1028.append(t)
p=pd.concat(p1028,ignore_index=True); p["snr"]=p.psf_flux.values/p.psf_flux_err.values
p=p[(p.psf_flags.values==0)&np.isfinite(p.psf_flux.values)&(p.psf_flux.values>0)&(p.snr.values>=5)]
p["mag"]=31.4-2.5*np.log10(p.psf_flux.values); print("1028 usable rows",len(p),flush=True)
tt=cKDTree(XY(p.ra_psf.values,p.dec_psf.values))
ddx,iix=tt.query(XY(surv.ra.values,surv.dec.values),k=1)
hit=ddx<=0.3
rows1028=[]
for j in np.where(hit)[0]:
    rows1028.append(dict(cid=int(surv.cid.values[j]),sep=float(ddx[j]),mag1028=float(p.mag.values[iix[j]]),mag1083=float(surv.mag_f146.values[j])))
r1028=pd.DataFrame(rows1028)
if len(r1028):
    med=r1028.groupby("cid").mag1028.median().reset_index()
    mm=surv[["cid","mag_f146"]].merge(med,on="cid"); mm["dm"]=mm.mag1028-mm.mag_f146
    summ["f146_1028_repeat"]={"n_survivors_matched":int(len(mm)),"median_dm":float(mm.dm.median()),"frac_abs_gt0p5":float((mm.dm.abs()>0.5).mean()),"mad":float(1.4826*np.median(np.abs(mm.dm-mm.dm.median())))}
    mm.to_csv(os.path.join(OUT,"f146_1028_repeat.csv"),index=False)
else: summ["f146_1028_repeat"]={"n_survivors_matched":0}
print("1028",summ["f146_1028_repeat"],flush=True)
json.dump(summ,open(os.path.join(OUT,"census_summary.json"),"w"),indent=1)
print(json.dumps(summ,indent=1)[:7000]); print("DONE")
