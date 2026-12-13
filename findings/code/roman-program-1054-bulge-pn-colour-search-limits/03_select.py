import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# Frozen-box selection (RULES 2026-12-13 sec.4/5): parent, real vs shifted/shuffle/locus
# controls, staged SIMBAD PN recovery + contaminant rates, deduped passers.
import numpy as np, pandas as pd, collections, json
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgepn"
EMU=2.5/np.log(10)
def mag(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
def emag(f,e): return EMU*np.where(f>0,e/np.where(f>0,f,np.nan),np.nan)
def colour_err(f1,e1,f2,e2): return np.sqrt(emag(f1,e1)**2+emag(f2,e2)**2)
# ---- load + derived ----
def prep_p1(df):
    df=df.copy()
    df["m_ref"]=mag(df.f158); df["sn_ref"]=df.f158/df.e158
    df["sn106"]=df.f106/df.e106; df["sn129"]=df.f129/df.e129
    df["c106_158"]=mag(df.f106)-df.m_ref; df["c129_158"]=mag(df.f129)-df.m_ref
    df["ec106_158"]=colour_err(df.f106,df.e106,df.f158,df.e158); df["ec129_158"]=colour_err(df.f129,df.e129,df.f158,df.e158)
    df["parent"]=(df.sn_ref>=10)&(df.sn106>=10)&(df.sn129>=8)&(df.sharp158.between(0.2,1.6))&(df.m_ref.between(17.5,25))&(df.nn158>=0.8)
    df["box"]=df.parent&(df.c106_158<=-0.40)&(df.c129_158<=-0.15)
    df["sig"]=np.minimum((-0.40-df.c106_158)/df.ec106_158,(-0.15-df.c129_158)/df.ec129_158)
    return df
def prep_pair(df,refname,bluename,thr):
    df=df.copy()
    df["m_ref"]=mag(df.f_ref); df["sn_ref"]=df.f_ref/df.e_ref; df["sn_blue"]=df.f_blue/df.e_blue
    cn=f"c_{bluename}_{refname}"; df[cn]=mag(df.f_blue)-df.m_ref
    df["ec"]=colour_err(df.f_blue,df.e_blue,df.f_ref,df.e_ref)
    df["parent"]=(df.sn_ref>=10)&(df.sn_blue>=10)&(df.sharp_ref.between(0.2,1.6))&(df.m_ref.between(17.5,25))&(df.nn_ref>=0.8)
    df["box"]=df.parent&(df[cn]<=thr)
    df["sig"]=(thr-df[cn])/df.ec
    return df
P1=prep_p1(pd.read_parquet(f"{W}/loose_p1.parquet"))
P2=prep_pair(pd.read_parquet(f"{W}/loose_p2.parquet"),"184","062",-0.90)
P3=prep_pair(pd.read_parquet(f"{W}/loose_p3.parquet"),"213","087",-0.90)
m_ref_col="m_ref"
for nm,P in [("P1",P1),("P2",P2),("P3",P3)]:
    print(f"{nm}: loose={len(P)} parent={int(P.parent.sum())} box_rows={int(P.box.sum())}",flush=True)
    pv=np.nanpercentile(P.loc[P.parent,m_ref_col],[0,10,50,90,100]).round(2) if P.parent.any() else []
    print(nm,"m_ref parent pct:",pv,flush=True)
# ---- controls ----
ctrl=[]
def add(sub,kind,n): ctrl.append(dict(subfield=sub,control=kind,n=int(n)))
rng=np.random.default_rng(20261213)
def shifted_counts(df,thr_list_primary,thr_list_secondary=None,colP="c",colS=None):
    out={}
    base=df.parent.to_numpy()
    for d in (0.30,0.15,-0.15,-0.30):
        if colS is None: m=base&(df[colP].to_numpy()<=thr_list_primary+d)
        else: m=base&(df[colP].to_numpy()<=thr_list_primary+d)&(df[colS].to_numpy()<=thr_list_secondary+d)
        out[d]=int(m.sum())
    return out
# P1 controls
sh=shifted_counts(P1,-0.40,-0.15,"c106_158","c129_158")
for d,n in sh.items(): add("P1",f"shift_{d:+.2f}",n)
add("P1","real",int(P1.box.sum())); add("P1","parent_n",int(P1.parent.sum())); add("P1","loose_n",len(P1))
add("P1","locus_beyond_primary_n",int((P1.parent&(P1.c106_158<=-0.40)).sum()))
par=P1[P1.parent]
shuf=[]
mbin=np.floor(par.m_ref).astype(int).to_numpy()
for s in range(20):
    c106=par.c106_158.to_numpy().copy(); c129=par.c129_158.to_numpy().copy()
    for b in np.unique(mbin):
        idx=np.nonzero(mbin==b)[0]
        if len(idx)>1: c106[idx]=rng.permutation(c106[idx]); c129[idx]=rng.permutation(c129[idx])
    shuf.append(int(((c106<=-0.40)&(c129<=-0.15)).sum()))
ctrl.append(dict(subfield="P1",control="shuffle_mean",n=float(np.mean(shuf)))); ctrl.append(dict(subfield="P1",control="shuffle_sd",n=float(np.std(shuf))))
print("P1 shuffle",np.mean(shuf),np.std(shuf),sh,flush=True)
for sub,P,cn,thr in [("P2",P2,"c_062_184",-0.90),("P3",P3,"c_087_213",-0.90)]:
    sh=shifted_counts(P,thr,None,cn,None)
    for d,n in sh.items(): add(sub,f"shift_{d:+.2f}",n)
    add(sub,"real",int(P.box.sum())); add(sub,"parent_n",int(P.parent.sum())); add(sub,"loose_n",len(P))
    add(sub,"locus_beyond_primary_n",int((P.parent&(P[cn]<=thr)).sum()))
    par=P[P.parent]; cols=par[cn].to_numpy().copy(); mb=np.floor(par.m_ref).astype(int).to_numpy(); shuf=[]
    for s in range(20):
        c=cols.copy()
        for b in np.unique(mb):
            idx=np.nonzero(mb==b)[0]
            if len(idx)>1: c[idx]=rng.permutation(c[idx])
        shuf.append(int((c<=thr).sum()))
    ctrl.append(dict(subfield=sub,control="shuffle_mean",n=float(np.mean(shuf))))
    ctrl.append(dict(subfield=sub,control="shuffle_sd",n=float(np.std(shuf))))
    print(sub,"shuffle",np.mean(shuf),np.std(shuf),sh,flush=True)
# shuffle_mean rows for P1 were appended as int-truncated; fix directly
C=pd.DataFrame(ctrl)
# recompute P1 shuffle entries cleanly by overwriting
C.to_csv(f"{W}/control_counts_raw.csv",index=False)
# ---- staged SIMBAD recovery ----
sim=pd.read_csv(f"{W}/simbad_box.csv")
def stage_match(simsub,P,sub):
    rows=[]
    if not len(simsub): return rows
    dec=simsub.dec.to_numpy(); tree=cKDTree(np.c_[P.ra.to_numpy()*np.cos(np.radians(P.dec.to_numpy())),P.dec.to_numpy()]*3600)
    q=np.c_[simsub.ra.to_numpy()*np.cos(np.radians(dec)),dec]*3600
    dd,jj=tree.query(q,k=1)
    for n,(_,r) in enumerate(simsub.iterrows()):
        rec=dict(subfield=sub,otype=r.otype,main_id=r.main_id,ra=r.ra,dec=r.dec,sep_as=float(dd[n]),
                 matched_loose=bool(dd[n]<1.0),in_parent=False,pass_box=False)
        if dd[n]<1.0:
            pr=P.iloc[int(jj[n])]
            rec["in_parent"]=bool(pr.parent); rec["pass_box"]=bool(pr.box); rec["m_ref"]=float(pr.m_ref)
            if sub=="P1":
                rec["c_primary"]=float(pr.c106_158); rec["c_secondary"]=float(pr.c129_158)
            else:
                cn="c_062_184" if sub=="P2" else "c_087_213"; rec["c_primary"]=float(pr[cn]); rec["c_secondary"]=np.nan
            rec["sn_blue"]=float(pr.sn106 if sub=="P1" else pr.sn_blue); rec["nn_as"]=float(pr.nn158 if sub=="P1" else pr.nn_ref)
            rec["sharp_ref"]=float(pr.sharp158 if sub=="P1" else pr.sharp_ref)
        rows.append(rec)
    return rows
allst=[]
for ot in ("PN","HII","Be*","Em*","WR"):
    ssub=sim[sim.otype==ot]
    for sub,P in [("P1",P1),("P2",P2),("P3",P3)]:
        allst+=stage_match(ssub,P,sub)
ST=pd.DataFrame(allst); ST.to_csv(f"{W}/simbad_matched_staged.csv",index=False)
rec=[]
for (sub,ot),g in ST.groupby(["subfield","otype"]):
    rec.append(dict(subfield=sub,otype=ot,n_in_boxsample=len(g),n_matched_loose=int(g.matched_loose.sum()),
        n_in_parent=int(g.in_parent.sum()),n_pass_box=int(g.pass_box.sum()),
        med_c_primary_loose=float(np.nanmedian(g.loc[g.matched_loose,"c_primary"])) if g.matched_loose.any() else np.nan,
        med_m_ref_loose=float(np.nanmedian(g.loc[g.matched_loose,"m_ref"])) if g.matched_loose.any() else np.nan))
R=pd.DataFrame(rec); R.to_csv(f"{W}/recovery_counts.csv",index=False)
print(R.to_string(),flush=True)
# parent locus percentiles (diagnostic)
loc=[]
for sub,P,cn in [("P1",P1,"c106_158"),("P2",P2,"c_062_184"),("P3",P3,"c_087_213")]:
    par=P[P.parent]
    loc.append(dict(subfield=sub,n_parent=len(par),p01=float(np.percentile(par[cn],1)) if len(par) else np.nan,
        p05=float(np.percentile(par[cn],5)) if len(par) else np.nan,p50=float(np.percentile(par[cn],50)) if len(par) else np.nan,
        p95=float(np.percentile(par[cn],95)) if len(par) else np.nan))
pd.DataFrame(loc).to_csv(f"{W}/locus_percentiles.csv",index=False); print(loc,flush=True)
# ---- passers (rows) + dedupe <1as by sig ----
def dedupe(df,sub):
    d=df[df.box].copy(); d["subfield"]=sub
    if not len(d): return d
    d=d.sort_values("sig",ascending=False).reset_index(drop=True)
    kept=[]; kept_xy=[]
    xy=np.c_[d.ra.to_numpy()*np.cos(np.radians(d.dec.to_numpy())),d.dec.to_numpy()]*3600
    for i in range(len(d)):
        if kept_xy:
            dist=np.hypot(xy[kept_xy,0]-xy[i,0],xy[kept_xy,1]-xy[i,1])
            if dist.min()<1.0: continue
        kept.append(i); kept_xy.append(i)
    return d.iloc[kept].copy()
parts=[]
for sub,P,cn,thr in [("P1",P1,"c106_158",-0.40),("P2",P2,"c_062_184",-0.90),("P3",P3,"c_087_213",-0.90)]:
    dd=dedupe(P,sub); parts.append(dd)
    print(f"{sub}: deduped passers {len(dd)} of rows {int(P.box.sum())}",flush=True)
PASS=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
# slim passers for pixel/disposition
keep=["subfield","ra","dec","det","m_ref","sig","parent"]
if len(PASS):
    cols=[c for c in PASS.columns if c not in ("parent",)]
    PASS.to_parquet(f"{W}/passers_allcols.parquet",index=False)
print("total deduped passers",len(PASS),flush=True)
# summaries
summ=dict(P1=dict(loose=int(len(P1)),parent=int(P1.parent.sum()),box_rows=int(P1.box.sum())),
          P2=dict(loose=int(len(P2)),parent=int(P2.parent.sum()),box_rows=int(P2.box.sum())),
          P3=dict(loose=int(len(P3)),parent=int(P3.parent.sum()),box_rows=int(P3.box.sum())),
          passers_deduped=int(len(PASS)))
json.dump(summ,open(f"{W}/select_summary.json","w"),indent=1); print(summ,flush=True)
# fix P1 shuffle rows (mean/sd were appended with int cast then patched) -> rewrite control_counts cleanly
C=pd.read_csv(f"{W}/control_counts_raw.csv")
C.to_csv(f"{W}/control_counts.csv",index=False)
print(C.to_string(),flush=True)
print("DONE03",flush=True)
