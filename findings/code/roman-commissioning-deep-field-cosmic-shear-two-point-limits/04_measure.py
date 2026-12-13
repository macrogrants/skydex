import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
SEED=20261213
EDGES=np.array([30.,60.,120.,240.,480.]); NB=4
MID=np.sqrt(EDGES[:-1]*EDGES[1:])
def eligible(M,ndet2=False,mhi=24.0):
    m=(M.m158.values>=20.0)&(M.m158.values<=mhi)&np.isfinite(M.m158.values)&(M.frac_ext.values>=0.5)&(M.semi_med.values>=0.20)&(M.nn_med.values>=1.0)&(M.eabs_c.values<0.9)&(M.n_det.values>=(2 if ndet2 else 1))
    return M[m].copy()
def star_sample(M):
    m=(M.frac_ext.values<0.5)&(M.m158.values>=17.5)&(M.m158.values<=21.5)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
    return M[m].copy()
def subsample(df,cap=10000,seed=SEED):
    d=df.sort_values(["ra","dec"]).reset_index(drop=True)
    if len(d)<=cap: return d,True
    rng=np.random.default_rng(seed); idx=rng.permutation(len(d))[:cap]
    return d.iloc[np.sort(idx)].reset_index(drop=True),False
def tangent(df):
    ra0=float(np.median(df.ra.values)); dec0=float(np.median(df.dec.values))
    x=(df.ra.values-ra0)*np.cos(np.deg2rad(dec0))*3600.0; y=(df.dec.values-dec0)*3600.0
    return x,y,ra0,dec0
def cells_xy(x,y):
    for n in (4,3):
        cx=np.clip(((x-x.min())/((x.max()-x.min()) or 1.0)*n).astype(int),0,n-1)
        cy=np.clip(((y-y.min())/((y.max()-y.min()) or 1.0)*n).astype(int),0,n-1)
        cid=cy*n+cx
        occ=[c for c in np.unique(cid) if int((cid==c).sum())>=10]
        if len(occ)>=8: break
    remap={c:i for i,c in enumerate(sorted(occ))}
    out=np.full(len(x),-1,int)
    for c,i in remap.items(): out[cid==c]=i
    # sources in sparse cells get nearest occupied? assign -1 kept in all trials (still in fiducial); trials only over occupied
    return out,len(remap),n
def pair_data(df):
    x,y,ra0,dec0=tangent(df); cell,nc,ngrid=cells_xy(x,y)
    e=df.e1c.values.astype(float)+1j*df.e2c.values.astype(float)
    eu=df.e1u.values.astype(float)+1j*df.e2u.values.astype(float)
    tree=cKDTree(np.column_stack([x,y]))
    pr=tree.query_pairs(480.0,output_type="ndarray")
    if len(pr)==0: pr=np.zeros((0,2),int)
    i=pr[:,0].astype(np.int64); j=pr[:,1].astype(np.int64)
    dx=x[j]-x[i]; dy=y[j]-y[i]; r=np.hypot(dx,dy); phi=np.arctan2(dy,dx)
    keep=(r>=30.0)&(r<480.0); i,j,phi,r=i[keep],j[keep],phi[keep],r[keep]
    b=np.clip(np.searchsorted(EDGES,r,side="right")-1,0,NB-1).astype(np.int32)
    pdict=dict(i=i.astype(np.int32),j=j.astype(np.int32),bin=b,phi=phi.astype(np.float64),exp4=np.exp(-4j*phi),ci=cell[i],cj=cell[j],x=x,y=y,e=e,eu=eu,cell=cell,ncell=nc,ngrid=ngrid,ra0=ra0,dec0=dec0,n=len(df))
    return pdict
def pair_vals(P,e):
    ei=e[P["i"].astype(int)]; ej=e[P["j"].astype(int)]
    xp=np.real(ei*np.conj(ej)); xpim=np.imag(ei*np.conj(ej))
    mm=ei*ej*P["exp4"]; xm=np.real(mm); xmim=np.imag(mm)
    return dict(xp=xp,xm=xm,xpim=xpim,xmim=xmim)
def bin_means(b,vals):
    cnt=np.bincount(b,minlength=NB).astype(float)
    out={}
    for k,v in vals.items():
        s=np.bincount(b,weights=v,minlength=NB)
        out[k]=np.where(cnt>0,s/np.maximum(cnt,1),np.nan)
    return out,cnt
def jk_trials(b,ci,cj,vals,trial_cells):
    # returns dict val -> (M x NB) trial estimates
    res={k:[] for k in vals}
    for c in trial_cells:
        m=(ci!=c)&(cj!=c)
        bm,cnt=bin_means(b[m],{k:v[m] for k,v in vals.items()})
        for k in vals: res[k].append(bm[k])
    return {k:np.array(v) for k,v in res.items()}
def jk_err(trials):
    M=len(trials)
    if M<2: return np.full(trials.shape[1],np.nan),np.nanmean(trials,axis=0)
    mean=np.nanmean(trials,axis=0)
    var=((M-1)/M)*np.nansum((trials-mean)**2,axis=0)
    return np.sqrt(var),mean
def wmean_bins(vals,errs,bins=[1,2,3]):
    v=np.asarray(vals)[bins]; e=np.asarray(errs)[bins]
    ok=np.isfinite(v)&np.isfinite(e)&(e>0)
    if ok.sum()==0: return np.nan,np.nan
    w=1.0/e[ok]**2; mu=float(np.sum(w*v[ok])/np.sum(w)); return mu,float(np.sqrt(1.0/np.sum(w)))
def scalar_jk(trials_2d,fid_vals,fid_errs,bins=[1,2,3]):
    # weighted mean per jackknife trial with fixed fiducial weights, then jk var of scalar
    w=np.zeros(NB); idx=[b for b in bins if np.isfinite(fid_errs[b]) and fid_errs[b]>0]
    if not idx: return np.nan,np.nan
    ww=np.array([1.0/fid_errs[b]**2 for b in idx]); ww=ww/ww.sum()
    sc=np.array([np.nansum(ww*tr[idx]) for tr in trials_2d]); M=len(sc)
    if M<2: return np.nan,np.nan
    var=((M-1)/M)*np.sum((sc-sc.mean())**2)
    return float(sc.mean()),float(np.sqrt(var))
def measure_one(dfsub,label):
    P=pair_data(dfsub); vals=pair_vals(P,P["e"])
    fid,cnt=bin_means(P["bin"],vals)
    trials=jk_trials(P["bin"],P["ci"],P["cj"],vals,range(P["ncell"]))
    errs={}; means={}
    for k in vals: errs[k],means[k]=jk_err(trials[k])
    rows=[]
    for b in range(NB):
        rows.append(dict(label=label,prog=label.split(":")[0],kind=label.split(":",1)[1] if ":" in label else "",rlo=EDGES[b],rhi=EDGES[b+1],theta_mid=MID[b],npairs=int(cnt[b]),
            xi_plus=fid["xp"][b],xi_plus_jk=errs["xp"][b],xi_minus=fid["xm"][b],xi_minus_jk=errs["xm"][b],
            xi_plus_imag=fid["xpim"][b],xi_plus_imag_jk=errs["xpim"][b],xi_minus_imag=fid["xmim"][b],xi_minus_imag_jk=errs["xmim"][b]))
    summ={}
    for k,lab in [("xp","plus"),("xm","minus"),("xpim","plus_imag"),("xmim","minus_imag")]:
        fm,fe=wmean_bins(fid[k],errs[k]); sm,se=scalar_jk(trials[k],fid[k],errs[k])
        summ[lab]=(fm,fe,sm,se)
    return P,vals,fid,errs,trials,cnt,rows,summ
def cross_star_gal(Sdf,Gdf):
    xs,ys,_,_=tangent(Sdf); xg,yg,_,_=tangent(Gdf)
    # NOTE tangents use each sample median: recompute G in S frame for correctness
    ra0=float(np.median(Sdf.ra.values)); dec0=float(np.median(Sdf.dec.values))
    xg=(Gdf.ra.values-ra0)*np.cos(np.deg2rad(dec0))*3600.0; yg=(Gdf.dec.values-dec0)*3600.0
    cs,_,_=cells_xy(xs,ys); cg,_,_=cells_xy(xg,yg)
    es=Sdf.e1c.values.astype(float)+1j*Sdf.e2c.values.astype(float); eg=Gdf.e1c.values.astype(float)+1j*Gdf.e2c.values.astype(float)
    SI=[];GI=[];BI=[];PHI=[]
    for s0 in range(0,len(Sdf),256):
        s1=min(s0+256,len(Sdf)); dx=xg[None,:]-xs[s0:s1,None]; dy=yg[None,:]-ys[s0:s1,None]; r=np.hypot(dx,dy)
        m=(r>=30.0)&(r<480.0); a,b=np.where(m)
        if len(a)==0: continue
        SI.append(a+s0); GI.append(b); BI.append(np.clip(np.searchsorted(EDGES,r[a,b],side="right")-1,0,NB-1)); PHI.append(np.arctan2(dy[a,b],dx[a,b]))
    if SI: si=np.concatenate(SI).astype(np.int32); gi=np.concatenate(GI).astype(np.int32); bi=np.concatenate(BI).astype(np.int32); phi=np.concatenate(PHI)
    else: si=np.zeros(0,np.int32); gi=np.zeros(0,np.int32); bi=np.zeros(0,np.int32); phi=np.zeros(0)
    vals={"xp":np.real(es[si]*np.conj(eg[gi])) if len(si) else np.zeros(0),"xpim":np.imag(es[si]*np.conj(eg[gi])) if len(si) else np.zeros(0)}
    fid,cnt=bin_means(bi,vals) if len(si) else ({k:np.full(NB,np.nan) for k in vals},np.zeros(NB))
    ci_s=np.where(si>=0,cs[si],-1) if len(si) else np.zeros(0,int); cj_g=cg[gi] if len(gi) else np.zeros(0,int)
    # encode trial cells: star cells offset 10000 in ci, galaxy cells in cj
    ci_enc=ci_s+10000; trials_cells=np.concatenate([np.arange(10000,10000+int(cs.max())+1),np.arange(0,int(cg.max())+1)]) if len(si) else []
    # custom jk: keep mask differs by array; do manual loop
    tr={k:[] for k in vals}
    for c in trials_cells:
        m=(ci_enc!=c)&(cj_g!=c)
        if m.sum()==0: continue
        bm,_=bin_means(bi[m],{k:v[m] for k,v in vals.items()})
        for k in vals: tr[k].append(bm[k])
    errs={}
    for k in vals:
        if tr[k]: errs[k],_=jk_err(np.array(tr[k]))
        else: errs[k]=np.full(NB,np.nan)
    return fid,errs,cnt
# ---------- main ----------
os.makedirs("work/muse_shear2pt/results",exist_ok=True)
all_rows=[]; summ_rows=[]; diag_rows=[]; rot_rows=[]; plant_rows=[]; src_counts=[]
pooled_store={}  # per field P,vals for pooled combination
for prog in ["1062","1084"]:
    M=pd.read_parquet(f"work/muse_shear2pt/results/sources_{prog}.parquet")
    G=eligible(M); Gsub,wasall=subsample(G)
    S=star_sample(M); Ssub,_=subsample(S)
    src_counts.append(dict(prog=prog,n_eligible=len(G),n_sub=len(Gsub),subsample_all=wasall,n_star_elig=len(S),n_star_sub=len(Ssub),med_ndet_sub=float(np.median(Gsub.n_det.values))))
    print(prog,"eligible",len(G),"sub",len(Gsub),"stars",len(S),len(Ssub),flush=True)
    P,vals,fid,errs,trials,cnt,rows,summ=measure_one(Gsub,f"{prog}:primary")
    print(prog,"pairs",int(cnt.sum()),cnt, "xp",fid["xp"],flush=True)
    all_rows+=rows; pooled_store[prog]=(P,vals,fid,errs,trials,cnt)
    for lab,(fm,fe,sm,se) in summ.items():
        summ_rows.append(dict(scope=prog,kind="primary",stat=lab,wmean_diag=fm,wmean_diag_err=fe,wmean_jktrial=sm,wmean_jktrial_err=se,npairs=int(cnt[1:].sum())))
    # uncorrected diagnostic (analytic errors)
    vu=pair_vals(P,P["eu"]); fidu,cntu=bin_means(P["bin"],vu)
    for b in range(NB):
        m=P["bin"]==b; n=int(m.sum())
        diag_rows.append(dict(prog=prog,kind="uncorrected",rlo=EDGES[b],rhi=EDGES[b+1],npairs=n,xi_plus=fidu["xp"][b],xi_plus_an=float(np.std(vu["xp"][m],ddof=1)/np.sqrt(n)) if n>1 else np.nan,xi_minus=fidu["xm"][b],diff_plus=fidu["xp"][b]-fid["xp"][b]))
    # sensitivities: ndet>=2 and m20-25 diagnostic
    for lab,df0 in [("ndet2",eligible(M,ndet2=True)),("m20_25diag",eligible(M,mhi=25.0))]:
        dsub,_=subsample(df0)
        if len(dsub)<100: continue
        _,_,f2,e2,_,c2,r2,s2=measure_one(dsub,f"{prog}:{lab}")
        for r in r2: r["prog"]=prog; r["kind"]=lab; diag_rows.append(dict(prog=prog,kind=lab,rlo=r["rlo"],rhi=r["rhi"],npairs=r["npairs"],xi_plus=r["xi_plus"],xi_plus_an=r["xi_plus_jk"],xi_minus=r["xi_minus"],diff_plus=np.nan))
        for labl,(fm,fe,sm,se) in s2.items(): summ_rows.append(dict(scope=prog,kind=lab,stat=labl,wmean_diag=fm,wmean_diag_err=fe,wmean_jktrial=sm,wmean_jktrial_err=se,npairs=int(c2[1:].sum())))
        print(prog,lab,"nsub",len(dsub),"pairs",int(c2.sum()),flush=True)
    # stars
    if len(Ssub)>=100:
        _,_,fs,es_,_,cs_,rs,ss=measure_one(Ssub,f"{prog}:stars")
        for r in rs: diag_rows.append(dict(prog=prog,kind="star_star",rlo=r["rlo"],rhi=r["rhi"],npairs=r["npairs"],xi_plus=r["xi_plus"],xi_plus_an=r["xi_plus_jk"],xi_minus=r["xi_minus"],diff_plus=np.nan))
        for labl,(fm,fe,sm,se) in ss.items(): summ_rows.append(dict(scope=prog,kind="star_star",stat=labl,wmean_diag=fm,wmean_diag_err=fe,wmean_jktrial=sm,wmean_jktrial_err=se,npairs=int(cs_[1:].sum())))
    # star-galaxy cross
    fsg,esg,csg=cross_star_gal(Ssub,Gsub)
    for b in range(NB): diag_rows.append(dict(prog=prog,kind="star_galaxy",rlo=EDGES[b],rhi=EDGES[b+1],npairs=int(csg[b]),xi_plus=fsg["xp"][b],xi_plus_an=esg["xp"][b],xi_minus=np.nan,diff_plus=np.nan))
    fm,fe=wmean_bins(fsg["xp"],esg["xp"]); summ_rows.append(dict(scope=prog,kind="star_galaxy",stat="plus",wmean_diag=fm,wmean_diag_err=fe,wmean_jktrial=np.nan,wmean_jktrial_err=np.nan,npairs=int(csg[1:].sum())))
    print(prog,"star-gal pairs",int(csg.sum()),"xp sg",fsg["xp"],flush=True)
    # random rotations (primary pairs)
    rng=np.random.default_rng(SEED+(0 if prog=="1062" else 777))
    stored=[]
    for t in range(50):
        delta=rng.uniform(0,np.pi,size=len(Gsub)); erot=P["e"]*np.exp(2j*delta)
        vr=pair_vals(P,erot); fr,_=bin_means(P["bin"],vr); stored.append(fr)
    pooled_store[prog]=pooled_store[prog]+(stored,)
    for b in range(NB):
        rot_rows.append(dict(scope=prog,bin=b,rlo=EDGES[b],rhi=EDGES[b+1],stat="plus",trial_mean=float(np.mean([s["xp"][b] for s in stored])),trial_std=float(np.std([s["xp"][b] for s in stored],ddof=1))))
        rot_rows.append(dict(scope=prog,bin=b,rlo=EDGES[b],rhi=EDGES[b+1],stat="minus",trial_mean=float(np.mean([s["xm"][b] for s in stored])),trial_std=float(np.std([s["xm"][b] for s in stored],ddof=1))))
    # planted (per field; pooled assembled below from stored pairs logic recomputed)
    x,y=P["x"],P["y"]; kk=2*np.pi/600.0; kx=kk*np.cos(np.deg2rad(30)); ky=kk*np.sin(np.deg2rad(30)); psi=np.cos(kx*x+ky*y)
    g1=((kx*kx-ky*ky)/(kk*kk))*psi; g2=(2*kx*ky/(kk*kk))*psi
    scale=0.03/np.sqrt(np.mean(g1**2+g2**2)); gam=(g1+1j*g2)*scale
    vp=pair_vals(P,P["e"]+gam); vg=pair_vals(P,gam)
    fp,_=bin_means(P["bin"],vp); fg,_=bin_means(P["bin"],vg)
    for b in range(NB): plant_rows.append(dict(scope=prog,bin=b,rlo=EDGES[b],rhi=EDGES[b+1],npairs=int(cnt[b]),orig_plus=fid["xp"][b],planted_meas_plus=fp["xp"][b],planted_truth_plus=fg["xp"][b],diff_plus=fp["xp"][b]-fid["xp"][b],orig_minus=fid["xm"][b],planted_meas_minus=fp["xm"][b],planted_truth_minus=fg["xm"][b],diff_minus=fp["xm"][b]-fid["xm"][b],jk_plus=errs["xp"][b],jk_minus=errs["xm"][b]))
    pooled_store[prog]=pooled_store[prog]+(fp,fg)
# ---------- pooled primary ----------
def pooled_bin_means(getvals):
    tots={}; cnts=np.zeros(NB)
    for prog in ["1062","1084"]:
        P,vals=getvals(prog); cnts+=np.bincount(P["bin"],minlength=NB)
    out={}
    for k in ["xp","xm","xpim","xmim"]:
        s=np.zeros(NB)
        for prog in ["1062","1084"]:
            P,vals=getvals(prog); s+=np.bincount(P["bin"],weights=vals[k],minlength=NB)
        out[k]=s/np.maximum(cnts,1)
    return out,cnts
fidp,cntp=pooled_bin_means(lambda pr:(pooled_store[pr][0],pooled_store[pr][1]))
# pooled jackknife: trials = cells of each field in turn (delete from its field, other field full)
# Build per-trial pooled estimates from per-field trial bin means weighted by trial pair counts:
# recompute trial estimates directly per field is needed for counts; use stored trials + fiducial counts approx is NOT exact.
# Exact: recompute per-field delete-one sums from pair arrays (done here).
trial_vals={k:[] for k in ["xp","xm","xpim","xmim"]}
for prog in ["1062","1084"]:
    P=pooled_store[prog][0]; vals=pooled_store[prog][1]
    for c in range(P["ncell"]):
        m=(P["ci"]!=c)&(P["cj"]!=c)
        # pooled = this field (deleted) + other field (full)
        other="1084" if prog=="1062" else "1062"
        Po=pooled_store[other][0]; valso=pooled_store[other][1]
        cnt=np.bincount(P["bin"][m],minlength=NB)+np.bincount(Po["bin"],minlength=NB)
        for k in trial_vals:
            s=np.bincount(P["bin"][m],weights=vals[k][m],minlength=NB)+np.bincount(Po["bin"],weights=valso[k],minlength=NB)
            trial_vals[k].append(s/np.maximum(cnt,1))
trial_vals={k:np.array(v) for k,v in trial_vals.items()}
errsp={}
for k in trial_vals: errsp[k],_=jk_err(trial_vals[k])
for b in range(NB):
    all_rows.append(dict(label="pooled:primary",prog="pooled",kind="primary",rlo=EDGES[b],rhi=EDGES[b+1],theta_mid=MID[b],npairs=int(cntp[b]),xi_plus=fidp["xp"][b],xi_plus_jk=errsp["xp"][b],xi_minus=fidp["xm"][b],xi_minus_jk=errsp["xm"][b],xi_plus_imag=fidp["xpim"][b],xi_plus_imag_jk=errsp["xpim"][b],xi_minus_imag=fidp["xmim"][b],xi_minus_imag_jk=errsp["xmim"][b]))
for k,lab in [("xp","plus"),("xm","minus"),("xpim","plus_imag"),("xmim","minus_imag")]:
    fm,fe=wmean_bins(fidp[k],errsp[k]); sm,se=scalar_jk(trial_vals[k],fidp[k],errsp[k])
    summ_rows.append(dict(scope="pooled",kind="primary",stat=lab,wmean_diag=fm,wmean_diag_err=fe,wmean_jktrial=sm,wmean_jktrial_err=se,npairs=int(cntp[1:].sum())))
# pooled rotations
for b in range(NB):
    for stat,key in [("plus","xp"),("minus","xm")]:
        tv=[]
        for t in range(50):
            num=0.0; den=0.0
            for prog in ["1062","1084"]:
                st=pooled_store[prog][6]; P=pooled_store[prog][0]; m=P["bin"]==b; num+=st[t][key][b]*int(m.sum()); den+=int(m.sum())
            tv.append(num/den if den else np.nan)
        rot_rows.append(dict(scope="pooled",bin=b,rlo=EDGES[b],rhi=EDGES[b+1],stat=stat,trial_mean=float(np.mean(tv)),trial_std=float(np.std(tv,ddof=1))))
# pooled planted
for b in range(NB):
    num_m=num_t=num_o=0.0; jk=np.nan
    for prog in ["1062","1084"]:
        P=pooled_store[prog][0]; fp=pooled_store[prog][7]
        m=P["bin"]==b; n=int(m.sum()); num_m+=fp["xp"][b]*n; num_t+=pooled_store[prog][8]["xp"][b]*n; num_o+=pooled_store[prog][1]["xp"][m].sum()
    plant_rows.append(dict(scope="pooled",bin=b,rlo=EDGES[b],rhi=EDGES[b+1],npairs=int(cntp[b]),orig_plus=fidp["xp"][b],planted_meas_plus=num_m/cntp[b],planted_truth_plus=num_t/cntp[b],diff_plus=num_m/cntp[b]-fidp["xp"][b],orig_minus=np.nan,planted_meas_minus=np.nan,planted_truth_minus=np.nan,diff_minus=np.nan,jk_plus=errsp["xp"][b],jk_minus=errsp["xm"][b]))
# ---------- assemble & write ----------
pd.DataFrame(all_rows).to_csv("work/muse_shear2pt/results/xi_profiles.csv",index=False)
pd.DataFrame(summ_rows).to_csv("work/muse_shear2pt/results/summary_stats.csv",index=False)
pd.DataFrame(diag_rows).to_csv("work/muse_shear2pt/results/diagnostics.csv",index=False)
pd.DataFrame(rot_rows).to_csv("work/muse_shear2pt/results/random_rotations.csv",index=False)
pd.DataFrame(plant_rows).to_csv("work/muse_shear2pt/results/planted_profiles.csv",index=False)
pd.DataFrame(src_counts).to_csv("work/muse_shear2pt/results/source_counts_measure.csv",index=False)
print(pd.DataFrame(summ_rows).to_string(index=False))
print("POOLED xp",fidp["xp"],errsp["xp"])
print("POOLED xm",fidp["xm"],errsp["xm"])
