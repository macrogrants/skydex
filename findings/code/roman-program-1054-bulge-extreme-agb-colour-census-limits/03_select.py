import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# Frozen very-red selection (RULES 2026-12-13 sec.2-4): parent, real vs shifted/blue-mirror/shuffle
# controls, bright-tier diagnostic, staged known-LPV recovery (SIMBAD + on-disk OGLE/VSX/VIVACE).
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"
EMU=2.5/np.log(10)
def mag(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
def emag(f,e): return EMU*np.where(f>0,e/np.where(f>0,f,np.nan),np.nan)
def cerr(f1,e1,f2,e2): return np.sqrt(emag(f1,e1)**2+emag(f2,e2)**2)
THR={"SC":(0.80,0.35),"SA":2.00,"SB":1.00}
def prep_sc(df):
    df=df.copy(); df["m_ref"]=mag(df.f158); df["sn_ref"]=df.f158/df.e158
    df["sn106"]=df.f106/df.e106; df["sn129"]=df.f129/df.e129
    df["c106_158"]=mag(df.f106)-df.m_ref; df["c129_158"]=mag(df.f129)-df.m_ref
    df["ec106_158"]=cerr(df.f106,df.e106,df.f158,df.e158); df["ec129_158"]=cerr(df.f129,df.e129,df.f158,df.e158)
    df["parent"]=(df.sn_ref>=10)&(df.sn106>=10)&(df.sn129>=8)&(df.sharp158.between(0.2,1.6))&(df.m_ref.between(17.5,25))&(df.nn158>=0.8)
    df["bright_diag"]=(df.m_ref<17.5)&(df.sn_ref>=10)
    df["box"]=df.parent&(df.c106_158>=0.80)&(df.c129_158>=0.35)
    df["sig"]=np.minimum((df.c106_158-0.80)/df.ec106_158,(df.c129_158-0.35)/df.ec129_158)
    return df
def prep_pair(df,refname,bluename,thr):
    df=df.copy(); df["m_ref"]=mag(df.f_ref); df["sn_ref"]=df.f_ref/df.e_ref; df["sn_blue"]=df.f_blue/df.e_blue
    cn="c_"+bluename+"_"+refname; df[cn]=mag(df.f_blue)-df.m_ref
    df["ec"]=cerr(df.f_blue,df.e_blue,df.f_ref,df.e_ref)
    df["parent"]=(df.sn_ref>=10)&(df.sn_blue>=10)&(df.sharp_ref.between(0.2,1.6))&(df.m_ref.between(17.5,25))&(df.nn_ref>=0.8)
    df["bright_diag"]=(df.m_ref<17.5)&(df.sn_ref>=10)
    df["box"]=df.parent&(df[cn]>=thr); df["sig"]=(df[cn]-thr)/df.ec
    return df
SC=prep_sc(pd.read_parquet(f"{W}/loose_sc.parquet"))
SA=prep_pair(pd.read_parquet(f"{W}/loose_sa.parquet"),"184","062",2.00)
SB=prep_pair(pd.read_parquet(f"{W}/loose_sb.parquet"),"213","087",1.00)
SUBS=[("SC",SC,"c106_158"),("SA",SA,"c_062_184"),("SB",SB,"c_087_213")]
for nm,P,cn in SUBS:
    print(f"{nm}: loose={len(P)} parent={int(P.parent.sum())} box_rows={int(P.box.sum())} bright_diag={int(P.bright_diag.sum())}",flush=True)
# ---- controls ----
ctrl=[]; rng=np.random.default_rng(20261213)
def add(sub,kind,n): ctrl.append(dict(subfield=sub,control=kind,n=float(n)))
def shifted_sc(df,d):
    return int((df.parent&(df.c106_158>=0.80+d)&(df.c129_158>=0.35+d)).sum())
for d in (-0.30,-0.15,0.15,0.30): add("SC",f"shift_{d:+.2f}",shifted_sc(SC,d))
add("SC","real",int(SC.box.sum())); add("SC","parent_n",int(SC.parent.sum())); add("SC","loose_n",len(SC)); add("SC","bright_diag_n",int(SC.bright_diag.sum()))
par=SC[SC.parent]; med=float(np.nanmedian(par.c106_158)); med2=float(np.nanmedian(par.c129_158))
add("SC","blue_mirror_primary_n",int((par.c106_158<=2*med-0.80).sum()))
add("SC","blue_mirror_both_n",int(((par.c106_158<=2*med-0.80)&(par.c129_158<=2*med2-0.35)).sum()))
add("SC","parent_median_primary",med); add("SC","parent_median_secondary",med2)
mb=np.floor(par.m_ref).astype(int).to_numpy(); shuf=[]
for s in range(20):
    c1=par.c106_158.to_numpy().copy(); c2=par.c129_158.to_numpy().copy()
    for b in np.unique(mb):
        idx=np.nonzero(mb==b)[0]
        if len(idx)>1: c1[idx]=rng.permutation(c1[idx]); c2[idx]=rng.permutation(c2[idx])
    shuf.append(int(((c1>=0.80)&(c2>=0.35)).sum()))
add("SC","shuffle_mean",float(np.mean(shuf))); add("SC","shuffle_sd",float(np.std(shuf)))
print("SC shifts/mirror/shuffle",med,med2,float(np.mean(shuf)),float(np.std(shuf)),flush=True)
for sub,P,cn,thr in [("SA",SA,"c_062_184",2.00),("SB",SB,"c_087_213",1.00)]:
    base=P.parent.to_numpy(); c=P[cn].to_numpy()
    for d in (-0.30,-0.15,0.15,0.30): add(sub,f"shift_{d:+.2f}",int((base&(c>=thr+d)).sum()))
    add(sub,"real",int(P.box.sum())); add(sub,"parent_n",int(P.parent.sum())); add(sub,"loose_n",len(P)); add(sub,"bright_diag_n",int(P.bright_diag.sum()))
    parp=P[P.parent]; medp=float(np.nanmedian(parp[cn])); add(sub,"parent_median_primary",medp)
    add(sub,"blue_mirror_primary_n",int((parp[cn]<=2*medp-thr).sum()))
    # single-colour shuffle is permutation-invariant (same count); recorded vacuous per RULES sec.4(c)
    add(sub,"shuffle_mean_vacuous_equals_real",int(P.box.sum()))
    print(sub,"median",medp,"mirror",int((parp[cn]<=2*medp-thr).sum()),flush=True)
C=pd.DataFrame(ctrl); C.to_csv(f"{W}/control_counts.csv",index=False); print(C.to_string(),flush=True)
# locus percentiles
loc=[]
for sub,P,cn in SUBS:
    parp=P[P.parent]; v=parp[cn].to_numpy()
    loc.append(dict(subfield=sub,n_parent=len(parp),p50=float(np.percentile(v,50)),p95=float(np.percentile(v,95)),p99=float(np.percentile(v,99)),p999=float(np.percentile(v,99.9)),p9999=float(np.percentile(v,99.99))))
pd.DataFrame(loc).to_csv(f"{W}/locus_percentiles.csv",index=False); print(loc,flush=True)
# ---- staged known-LPV recovery ----
def stage(cat,name,P,sub,cn):
    rows=[]
    if not len(cat): return rows
    dec=cat.dec.to_numpy(float)
    if sub not in TREES:
        xy=np.c_[P.ra.to_numpy()*np.cos(np.radians(P.dec.to_numpy())),P.dec.to_numpy()]*3600
        TREES[sub]=cKDTree(xy*1.0); print(f"built tree {sub} n={len(P)}",flush=True)
    q=np.c_[cat.ra.to_numpy(float)*np.cos(np.radians(dec)),dec]*3600
    dd,jj=TREES[sub].query(q,k=1)
    # dx in arcsec already via *3600 on degrees
    for n in range(len(cat)):
        r=cat.iloc[n]; rec=dict(subfield=sub,source=name,cat_id=str(r.get("cat_id",r.get("main_id",""))),cls=str(r.get("cls",r.get("otype",""))),ra=float(r.ra),dec=float(r.dec),sep_as=float(dd[n]),matched_loose=bool(dd[n]<1.0),in_parent=False,pass_box=False,bright_diag=False)
        if dd[n]<1.0:
            pr=P.iloc[int(jj[n])]; rec["in_parent"]=bool(pr.parent); rec["pass_box"]=bool(pr.box); rec["bright_diag"]=bool(pr.bright_diag)
            rec["m_ref"]=float(pr.m_ref); rec["c_primary"]=float(pr[cn])
        rows.append(rec)
    return rows
sim=pd.read_csv(f"{W}/simbad_box.csv") if os.path.exists(f"{W}/simbad_box.csv") else pd.DataFrame()
sim=sim.rename(columns={"main_id":"cat_id"})
cats=[(sim,"SIMBAD_MiSR_C")]
bc=f"{ROOT}/work/muse_bulgecross"
for fn,keep,nm in [("matched_OGLE_OCVS.csv",("lpv","o3lpv"),"OGLE_OCVS_LPV"),("matched_VSX.csv",("M","SR","SRS","SRA","SRB"),"VSX_MSR"),("matched_VIVACE.csv",("LPV",),"VIVACE_LPV")]:
    try:
        t=pd.read_csv(f"{bc}/{fn}",usecols=["cat_id","cls","ra","dec"],low_memory=False)
        t=t[t.cls.astype(str).isin(keep)&np.isfinite(t.ra)&np.isfinite(t.dec)]
        cats.append((t,nm)); print(nm,"on-disk rows in class filter",len(t),flush=True)
    except Exception as e: print("cat load fail",nm,type(e).__name__,e,flush=True)
TREES={}
allst=[]
for cat,name in cats:
    for sub,P,cn in SUBS: allst+=stage(cat,name,P,sub,cn)
ST=pd.DataFrame(allst); ST.to_csv(f"{W}/known_matched_staged.csv",index=False)
rec=[]
for (sub,src),g in ST.groupby(["subfield","source"]):
    rec.append(dict(subfield=sub,source=src,n_in_sample=len(g),n_matched_loose=int(g.matched_loose.sum()),n_in_parent=int(g.in_parent.sum()),n_pass_box=int(g.pass_box.sum()),n_bright_diag_matched=int((g.matched_loose&g.bright_diag).sum()),med_c_primary_loose=float(np.nanmedian(g.loc[g.matched_loose,"c_primary"])) if g.matched_loose.any() else np.nan,med_m_ref_loose=float(np.nanmedian(g.loc[g.matched_loose,"m_ref"])) if "m_ref" in g and g.matched_loose.any() else np.nan))
R=pd.DataFrame(rec); R.to_csv(f"{W}/recovery_counts.csv",index=False); print(R.to_string(),flush=True)
# ---- dedupe passers <1as by sig ----
def dedupe(df,sub):
    # Amendment A1 (2026-12-13, RULES): box_rows are ~8.3M; dedupe/disposition sample = top-20000 by sig per subfield, then <1arcsec greedy with 1arcsec spatial hash. Thresholds/parent unchanged.
    d=df[df.box].copy(); d["subfield"]=sub
    if not len(d): return d
    d=d.sort_values("sig",ascending=False).head(20000).reset_index(drop=True)
    xy=np.c_[d.ra.to_numpy()*np.cos(np.radians(d.dec.to_numpy())),d.dec.to_numpy()]*3600
    cells={}; kept=[]
    for i in range(len(d)):
        cx,cy=int(np.floor(xy[i,0])),int(np.floor(xy[i,1])); dup=False
        for gx in (cx-1,cx,cx+1):
            for gy in (cy-1,cy,cy+1):
                for j in cells.get((gx,gy),[]):
                    if np.hypot(xy[j,0]-xy[i,0],xy[j,1]-xy[i,1])<1.0: dup=True; break
                if dup: break
            if dup: break
        if dup: continue
        kept.append(i); cells.setdefault((cx,cy),[]).append(i)
    return d.iloc[kept].copy()
parts=[]
for sub,P,cn in SUBS:
    dd=dedupe(P,sub); parts.append(dd); print(f"{sub}: deduped {len(dd)} of rows {int(P.box.sum())}",flush=True)
PASS=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
if len(PASS): PASS.to_parquet(f"{W}/passers_allcols.parquet",index=False)
summ={nm:dict(loose=int(len(P)),parent=int(P.parent.sum()),box_rows=int(P.box.sum()),bright_diag=int(P.bright_diag.sum())) for nm,P,cn in SUBS}
summ["passers_deduped"]=int(len(PASS)); json.dump(summ,open(f"{W}/select_summary.json","w"),indent=1); print(summ,flush=True)
print("DONE03",flush=True)
