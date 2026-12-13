import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Census: frozen gate + controls + injection + SIMBAD-field recovery aggregates.
# Gate/thresholds per RULES.md (frozen before this script was run).
import json, numpy as np, pandas as pd
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
rng=np.random.default_rng(20261213)
COLS=["ra","dec","x","y","mag","qual","date","nn","is_ext","sharp","sat_frac","det","r_arcmin","sid",
 "m_f062","e_f062","m_f087","e_f087","m_f106","e_f106","m_f129","e_f129","m_f146","e_f146",
 "m_f158","e_f158","m_f184","e_f184","m_f213","e_f213","m_f087_d0","e_f087_d0","m_f213_d0","e_f213_d0",
 "gaia_source_id","gaia_sep","pm_member","k_SIMBAD","ksep_SIMBAD","k_GaiaDR3","ksep_GaiaDR3"]
st=pd.read_parquet(f"{ROOT}/work/m13/results/startable.parquet",columns=COLS)
d=st[(st.date==1)&st.qual.fillna(False)].copy()
STRATA=["0-2","2-5","5-8","8-15","15+"]
def strat(r):
    if r<2: return "0-2"
    if r<5: return "2-5"
    if r<8: return "5-8"
    if r<15: return "8-15"
    return "15+"
d["stratum"]=d.r_arcmin.map(strat)
fin=d[np.isfinite(d.m_f158)&np.isfinite(d.m_f213)&np.isfinite(d.m_f106)&np.isfinite(d.m_f184)].copy()
def is_parent(df,sat=True):
    m=(df.e_f158<0.15)&(df.e_f213<0.15)&(df.e_f106<0.15)&(df.e_f184<0.15)&(df.m_f213>=18.0)&(df.m_f213<=25.0)
    if sat: m=m&(df.sat_frac.fillna(1)==0)
    return m
fin["tierP"]=is_parent(fin,True); fin["tierS"]=is_parent(fin,False)
P=fin[fin.tierP].copy().reset_index(drop=True)
S=fin[fin.tierS].copy().reset_index(drop=True)
print(f"qual_finite={len(fin)} TierP={len(P)} TierS={len(S)}",flush=True)
# locus per stratum from TierP
def fit_locus(sub):
    x=(sub.m_f106-sub.m_f158).values; y=(sub.m_f158-sub.m_f213).values
    for width,minn in [(0.25,200),(0.5,100),(1.0,50)]:
        edges=np.arange(-2,4.0001,width); idx=np.digitize(x,edges)
        cents=[]; meds=[]
        for b in range(1,len(edges)):
            m=idx==b
            if m.sum()>=minn: cents.append(float(np.median(x[m]))); meds.append(float(np.median(y[m])))
        if len(cents)>=3: return np.array(cents),np.array(meds),width,minn
    return np.array(cents),np.array(meds),width,minn
loci={}; lrows=[]
for sname in STRATA:
    sub=P[P.stratum==sname]
    c,m,w,mn=fit_locus(sub); loci[sname]=(c,m)
    lrows.append(dict(stratum=sname,n_tierP=int(len(sub)),width=w,min_n=mn,n_bins=len(c),
                      x_min=float(c.min()) if len(c) else np.nan,x_max=float(c.max()) if len(c) else np.nan))
    print("locus",sname,w,mn,len(c),flush=True)
pd.DataFrame(lrows).to_csv(f"{W}/locus_used.csv",index=False)
def colours(df,m158=None,m184=None,m213=None):
    m158=df.m_f158.values if m158 is None else m158
    m184=df.m_f184.values if m184 is None else m184
    m213=df.m_f213.values if m213 is None else m213
    y=m158-m213; y2=m158-m184; x=df.m_f106.values-m158
    sy=np.hypot(df.e_f158.values,df.e_f213.values); sy2=np.hypot(df.e_f158.values,df.e_f184.values)
    loc=np.full(len(df),np.nan)
    for sname,(c,m) in loci.items():
        mm=(df.stratum.values==sname)
        if len(c) and mm.any():
            loc[mm]=np.interp(x[mm],c,m)
            outside=mm&((x<c.min())|(x>c.max())); loc[outside]=np.nan
    r=y-loc
    return x,y,y2,sy,sy2,loc,r
def gate_mask(df,shift=0.0,m184=None,m213=None):
    x,y,y2,sy,sy2,loc,r=colours(df,m184=m184,m213=m213)
    with np.errstate(all="ignore"):
        sig_y=(y-(0.60+shift))/sy; sig_y2=(y2-(0.30+shift))/sy2; sig_r=(r-(0.30+shift))/sy
    m=(y>=0.60+shift)&(sig_y>=3)&(y2>=0.30+shift)&(sig_y2>=3)&(r>=0.30+shift)&(sig_r>=5)&(df.nn.values>=1.0)
    m=m&(df.m_f213.values>=18.0)&(df.m_f213.values<=25.0) if m213 is None else m
    sigmin=np.minimum(np.minimum(sig_y,sig_y2),sig_r)
    return m,sigmin,y,y2,x,r,sy,sy2
mP,sigmin,y,y2,x,r,sy,sy2=gate_mask(P)
P["x106"]=x; P["y"]=y; P["y2"]=y2; P["r_resid"]=r; P["sig_y"]=sy; P["sig_y2"]=sy2
P["sig_excess_y"]=(y-0.60)/sy; P["sig_excess_y2"]=(y2-0.30)/sy2; P["sig_r"]=r/sy; P["sigmin"]=sigmin
P["gate"]=mP
print(f"TierP gate passers={int(mP.sum())}",flush=True)
mS,_,_,_,_,_,_,_=gate_mask(S)
# funnel per stratum
frows=[]
for sname in STRATA+["TOTAL"]:
    sub=fin if sname=="TOTAL" else fin[fin.stratum==sname]
    psub=P if sname=="TOTAL" else P[P.stratum==sname]
    frows.append(dict(stratum=sname,n_qual_finite=int(len(sub)),n_tierP=int(len(psub)),
        n_tierP_nn1=float((psub.nn>=1.0).sum()),n_gate=int(psub.gate.sum()),
        n_tierS=int(len(S) if sname=="TOTAL" else (S.stratum==sname).sum()),
        n_tierS_gate=int(mS.sum() if sname=="TOTAL" else mS[(S.stratum.values==sname)].sum())))
funnel=pd.DataFrame(frows); funnel.to_csv(f"{W}/funnel_strata.csv",index=False); print(funnel.to_string(index=False),flush=True)
# shifted boxes + mirror
crows=[]
for sname in STRATA+["TOTAL"]:
    sel=np.ones(len(P),bool) if sname=="TOTAL" else (P.stratum.values==sname)
    row=dict(stratum=sname,n_tierP=int(sel.sum()),n_gate=int(mP[sel].sum()))
    for dlt in (-0.30,-0.15,0.15,0.30):
        mm,_,_,_,_,_,_,_=gate_mask(P,shift=dlt); row[f"shift{dlt:+.2f}"]=int(mm[sel].sum())
    mirr=(y<=-0.60)&((-0.60-y)/sy>=3)&(y2<=-0.30)&((-0.30-y2)/sy2>=3)&(r<=-0.30)&((-r)/sy>=5)&(P.nn.values>=1.0)
    row["blue_mirror"]=int(mirr[sel].sum())
    crows.append(row)
controls=pd.DataFrame(crows); controls.to_csv(f"{W}/control_counts.csv",index=False); print(controls.to_string(index=False),flush=True)
# shuffle x20: permute (m184,m213) jointly within det x 1mag m158 bin x stratum
P["_cell"]=P.det.astype(str)+"|"+np.floor(P.m_f158.values).astype(int).astype(str)+"|"+P.stratum
groups={}
for cell,idx in P.groupby("_cell").indices.items(): groups[cell]=np.asarray(idx)
shuf_counts={s:[] for s in STRATA+["TOTAL"]}
for it in range(20):
    pm184=P.m_f184.values.copy(); pm213=P.m_f213.values.copy()
    for idx in groups.values():
        if len(idx)>1:
            perm=rng.permutation(idx); pm184[idx]=P.m_f184.values[perm]; pm213[idx]=P.m_f213.values[perm]
    mm,_,_,_,_,_,_,_=gate_mask(P,m184=pm184,m213=pm213)
    for sname in STRATA: shuf_counts[sname].append(int(mm[(P.stratum.values==sname)].sum()))
    shuf_counts["TOTAL"].append(int(mm.sum()))
srows=[]
for sname in STRATA+["TOTAL"]:
    a=np.array(shuf_counts[sname],float)
    srows.append(dict(stratum=sname,shuffle_mean=float(a.mean()),shuffle_sd=float(a.std(ddof=1)) if len(a)>1 else 0.0,
                      shuffle_min=int(a.min()),shuffle_max=int(a.max())))
shuf=pd.DataFrame(srows); shuf.to_csv(f"{W}/shuffle_controls.csv",index=False); print(shuf.to_string(index=False),flush=True)
# injection: every 10th TierP sorted by ra; brighten F184+F213 by delta
Ps=P.sort_values("ra").reset_index(drop=True); inj_idx=np.arange(0,len(Ps),10)
samp=Ps.iloc[inj_idx].copy()
irows=[]
for delta in (0.5,1.0,-0.5):
    mm,_,_,_,_,_,_,_=gate_mask(samp,m184=samp.m_f184.values-delta,m213=samp.m_f213.values-delta)
    row=dict(delta=delta,n_samp=int(len(samp)),n_pass=int(mm.sum()),frac=float(mm.mean()) if len(samp) else np.nan)
    for sname in STRATA:
        sel=samp.stratum.values==sname
        row[f"pass_{sname}"]=int(mm[sel].sum()); row[f"n_{sname}"]=int(sel.sum())
    irows.append(row)
inj=pd.DataFrame(irows); inj.to_csv(f"{W}/injection_counts.csv",index=False); print(inj.to_string(index=False),flush=True)
# population excess verdict per frozen rule
vrows=[]
for sname in STRATA+["TOTAL"]:
    real=int(controls[controls.stratum==sname].n_gate.iloc[0])
    sm=float(shuf[shuf.stratum==sname].shuffle_mean.iloc[0]); csd=float(shuf[shuf.stratum==sname].shuffle_sd.iloc[0])
    bm=int(controls[controls.stratum==sname].blue_mirror.iloc[0])
    sm15=int(controls[controls.stratum==sname]["shift-0.15"].iloc[0]); sp15=int(controls[controls.stratum==sname]["shift+0.15"].iloc[0])
    exc=bool(real>=sm+3*np.sqrt(sm) and real>bm and real>sm15 and real>sp15) if sm>0 else bool(real>bm and real>sm15 and real>sp15 and real>0)
    vrows.append(dict(stratum=sname,real=real,shuffle_mean=sm,shuffle_sd=csd,blue_mirror=bm,shift_m015=sm15,shift_p015=sp15,excess_rule_pass=exc))
verdict=pd.DataFrame(vrows); verdict.to_csv(f"{W}/excess_verdict.csv",index=False); print(verdict.to_string(index=False),flush=True)
# SIMBAD field recovery aggregates (matched <2as to TierP and TierS)
sim=pd.read_csv(f"{ROOT}/work/m13/ext/simbad_field_0p75deg.csv")
RA0,DEC0=250.4218,36.4599; cosd=np.cos(np.radians(DEC0))
def tp(ra,dec): return np.c_[(np.asarray(ra,float)-RA0)*cosd*3600.0,(np.asarray(dec,float)-DEC0)*3600.0]
from scipy.spatial import cKDTree
def group_of(o):
    o=str(o)
    for pref in ["Mi*","SR*","C*","PN","Y*O","WD","LP*","Emp*"]:
        if o.startswith(pref.rstrip("*")): return pref
    return o
sim["grp"]=sim.otype.map(group_of)
def recovery(df,label):
    tr=cKDTree(tp(df.ra.values,df.dec.values))
    dd,ii=tr.query(tp(sim.ra.values,sim.dec.values),k=1)
    sim2=sim.copy(); sim2["sep"]=dd; sim2["matched"]=dd<2.0
    # gate status of matched parent row
    if label=="TierP":
        gmap=df.gate.values
    else:
        mm,_,_,_,_,_,_,_=gate_mask(df); gmap=mm
    sim2["gate"]=sim2.matched.values & gmap[ii]
    out=[]
    for grp,sub in sim2.groupby("grp"):
        out.append(dict(tier=label,group=grp,n_sim_in_field=int(len(sub)),n_matched2as=int(sub.matched.sum()),
                        n_gate=int(sub.gate.sum())))
    return pd.DataFrame(out)
rec=pd.concat([recovery(P,"TierP"),recovery(S,"TierS")],ignore_index=True)
rec.to_csv(f"{W}/recovery_counts.csv",index=False); print(rec.to_string(index=False),flush=True)
# save passers (TierP gate) + TierP locus frame light
passers=P[P.gate].copy().sort_values("sigmin",ascending=False)
passers.to_parquet(f"{W}/passers_P.parquet",index=False)
print(f"passers_P={len(passers)} saved",flush=True)
print(passers[["ra","dec","m_f213","y","y2","r_resid","sigmin","stratum","nn","r_arcmin"]].head(50).to_string(index=False) if len(passers) else "NONE",flush=True)
json.dump(dict(n_tierP=int(len(P)),n_tierS=int(len(S)),n_gate_P=int(mP.sum()),n_gate_S=int(mS.sum())),open(f"{W}/census_summary.json","w"),indent=1)
print("CENSUS_DONE",flush=True)
