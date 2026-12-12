import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
from astropy.cosmology import FlatLambdaCDM
cosmo=FlatLambdaCDM(H0=70,Om0=0.3); NMAD=0.086
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet")
ra=P.ra.values; dec=P.dec.values; zall=P.z_phot.values
ra0=float(np.median(ra)); dec0=float(np.median(dec)); cosd0=np.cos(np.radians(dec0))
X=(ra-ra0)*cosd0*3600; Y=(dec-dec0)*3600
CL=pd.read_csv("work/muse_clusterpairs/clusters_used.csv")
cra=CL.ra.values; cdec=CL.dec.values
def sep_to(i_arr, cra, cdec):
    return 3600*np.hypot((ra[i_arr][:,None]-cra[None,:])*np.cos(np.radians(cdec[None,:])), dec[i_arr][:,None]-cdec[None,:])
def env_bins(rcl):
    e=np.full(len(rcl),"FIELD",dtype=object)
    e[rcl<1800]="MID"; e[rcl<600]="NEAR"; e[rcl<180]="CORE"
    return e
ENVS=["CORE","NEAR","MID","FIELD"]
def tier_idx(name):
    m=(P.z_phot>=0.06)&(P.z_phot<=0.49)&(P.ncol>=3)&(~P.is_outlier.fillna(False).astype(bool))
    m=m&(P.m_f158<=21) if name=="P21" else m&(P.m_f158<=22)
    return np.where(m.values)[0]
def exact_theta(gi,gj):
    return 3600*np.hypot((ra[gi]-ra[gj])*np.cos(np.radians(dec[gj])),dec[gi]-dec[gj])
def primary_mask(theta,zi,zj):
    zm=0.5*(zi+zj); dz=np.abs(zi-zj); DA=cosmo.angular_diameter_distance(zm).to("kpc").value
    return (theta>=1.5)&(theta<=20)&(dz<=2*NMAD*(1+zm))&(theta*DA/206265.0<=100), zm, dz/(NMAD*(1+zm)), theta*DA/206265.0
def dedupe(idx, pairs_local, theta):
    # union-find over theta<0.5 pairs (local idx into idx)
    parent=list(range(len(idx)))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for k in np.where(theta<0.5)[0]:
        a,b=int(pairs_local[k,0]),int(pairs_local[k,1]); ra_,rb=find(a),find(b)
        if ra_!=rb: parent[max(ra_,rb)]=min(ra_,rb)
    roots=np.array([find(i) for i in range(len(idx))])
    sid=P.sid.values[idx]
    rep_local=np.zeros(len(idx),int)
    for r in np.unique(roots):
        mem=np.where(roots==r)[0]; rep_local[mem]=mem[np.argmin(sid[mem])]
    keep=np.unique(rep_local)
    remap={old:new for new,old in enumerate(keep)}
    loc=np.array([remap[r] for r in rep_local])
    return keep, loc  # keep: local positions in idx retained; loc: local->deduped position
results={}; frac_rows=[]; strat_rows=[]; offset_rows=[]
for tier in ["P21","P22"]:
    idx=tier_idx(tier)
    tree=cKDTree(np.c_[X[idx],Y[idx]]); lp=np.array(sorted(tree.query_pairs(45.0)))
    th=exact_theta(idx[lp[:,0]],idx[lp[:,1]]); m=th<40
    lp=lp[m]; th=th[m]
    zvals=zall[idx]
    pm_raw,_,_,_=primary_mask(th,zvals[lp[:,0]],zvals[lp[:,1]])
    # dedupe
    keep,loc=dedupe(idx,lp,th)
    didx=idx[keep]; dzv=zall[didx]
    rcl_all=sep_to(didx,cra,cdec); rcl=rcl_all.min(axis=1); env=env_bins(rcl)
    pd.DataFrame(dict(sid=P.sid.values[didx],ra=ra[didx],dec=dec[didx],z_phot=dzv,m_f158=P.m_f158.values[didx],
        rcl_as=rcl,cluster_idx=rcl_all.argmin(axis=1),env=env,ncol=P.ncol.values[didx],
        ncov_f158=P.ncov_f158.values[didx],cell=P.cell.values[didx],x=P.x.values[didx],y=P.y.values[didx])).to_csv(f"work/muse_clusterpairs/galaxies_env_{tier}.csv",index=False)
    ri=loc[lp[:,0]]; rj=loc[lp[:,1]]; ok=ri!=rj
    pr=np.c_[np.minimum(ri,rj)[ok],np.maximum(ri,rj)[ok]]; pth=th[ok]
    # unique pairs keep first
    key=pr[:,0].astype(np.int64)*100000+pr[:,1]
    uk,uj=np.unique(key,return_index=True); pr=pr[uj]; pth=pth[uj]
    pm,zm,dzu,rproj=primary_mask(pth,dzv[pr[:,0]],dzv[pr[:,1]])
    env_i=env[pr[:,0]]; env_j=env[pr[:,1]]; same=env_i==env_j
    # pair table save
    pdf=pd.DataFrame(dict(i=pr[:,0],j=pr[:,1],sid_i=P.sid.values[didx][pr[:,0]],sid_j=P.sid.values[didx][pr[:,1]],theta=pth,zmean=zm,dzU=dzu,rproj_kpc=rproj,primary=pm,env_i=env_i,env_j=env_j))
    pdf.to_parquet(f"work/muse_clusterpairs/pairs_dedup_{tier}.parquet",index=False)
    res=dict(N_raw=int(len(idx)),N_dedup=int(len(didx)),pairs_raw_lt40=int(len(lp)),primary_raw=int(pm_raw.sum()),pairs_dedup_lt40=int(len(pdf)),primary_dedup=int(pm.sum()),primary_cross_env=int((pm&~same).sum()))
    print(tier,res,flush=True)
    # galaxy counts per env
    NG={e:int((env==e).sum()) for e in ENVS}
    real={e:int((pm&same&(env_i==e)).sum()) for e in ENVS}
    involv={}
    for e in ENVS:
        sel=set(np.where(env==e)[0]); s=set(pr[pm&same&(env_i==e),0].tolist())|set(pr[pm&same&(env_i==e),1].tolist()); involv[e]=len(s&sel)
    def counts_from_z(zv):
        m2,zm2,_,_=primary_mask(pth,zv[pr[:,0]],zv[pr[:,1]])
        return {e:int((m2&same&(env_i==e)).sum()) for e in ENVS}, m2, zm2
    # C1-env 200 (also stratified env x zmean, env x theta)
    ZB=[(0.06,0.20),(0.20,0.35),(0.35,0.49)]; TB=[(1.5,3),(3,5),(5,10),(10,20)]
    c1={e:[] for e in ENVS}; c1z=np.zeros((200,len(ENVS)*3),int); c1t=np.zeros((200,len(ENVS)*4),int)
    rng=np.random.RandomState(20261215)
    env_idx={e:np.where(env==e)[0] for e in ENVS}
    for k in range(200):
        zp=dzv.copy()
        for e in ENVS:
            ii=env_idx[e]; zp[ii]=rng.permutation(dzv[ii])
        c,m2,zm2=counts_from_z(zp)
        for ei,e in enumerate(ENVS): c1[e].append(c[e])
        for ei,e in enumerate(ENVS):
            sel=m2&same&(env_i==e)
            for zi,(lo,hi) in enumerate(ZB):
                c1z[k,ei*3+zi]=int((sel&(zm2>=lo)&(zm2<hi if zi<2 else zm2<=hi)).sum())
            for ti,(lo,hi) in enumerate(TB):
                c1t[k,ei*4+ti]=int((sel&(pth>=lo)&(pth<hi if ti<3 else pth<=hi)).sum())
    # C1-global 200 diagnostic (headline env counts only)
    c1g={e:[] for e in ENVS}; rngg=np.random.RandomState(20261216)
    for k in range(200):
        zp=rngg.permutation(dzv); c,_,_=counts_from_z(zp)
        for e in ENVS: c1g[e].append(c[e])
    # C3 scatter (core + total)
    rng3=np.random.RandomState(20261213); c3core=[]; c3tot=[]
    for k in range(200):
        zp=np.clip(dzv+rng3.normal(0,NMAD,len(dzv)),0.0,0.6); c,m2,_=counts_from_z(zp); c3core.append(c["CORE"]); c3tot.append(int(m2.sum()))
    # C2a displaced 20
    xy=np.c_[X[didx],Y[didx]]; zvals=dzv
    cra_t=(cra-ra0)*cosd0*3600; cdec_t=(cdec-dec0)*3600
    rng2=np.random.RandomState(20261214); c2={e:[] for e in ENVS}
    for k in range(20):
        ang=rng2.uniform(0,2*np.pi,len(didx)); xy2=xy+300*np.c_[np.cos(ang),np.sin(ang)]
        tr=cKDTree(xy2); pp=np.array(sorted(tr.query_pairs(40.0)))
        if len(pp)==0:
            for e in ENVS: c2[e].append(0)
            continue
        tt=np.hypot(*(xy2[pp[:,0]]-xy2[pp[:,1]]).T)
        rcl2=np.hypot(xy2[:,0][:,None]-cra_t[None,:],xy2[:,1][:,None]-cdec_t[None,:]).min(axis=1); env2=env_bins(rcl2)
        mm,_,_,_=primary_mask(tt,zvals[pp[:,0]],zvals[pp[:,1]])
        for e in ENVS: c2[e].append(int((mm&(env2[pp[:,0]]==e)&(env2[pp[:,1]]==e)).sum()))
    res.update(dict(NG=NG,real=real,involv=involv,
        C1env={e:dict(mean=float(np.mean(c1[e])),sd=float(np.std(c1[e],ddof=1)),max=int(np.max(c1[e]))) for e in ENVS},
        C1glob={e:dict(mean=float(np.mean(c1g[e])),sd=float(np.std(c1g[e],ddof=1))) for e in ENVS},
        C3core=dict(mean=float(np.mean(c3core)),sd=float(np.std(c3core,ddof=1)),p16=float(np.percentile(c3core,16)),p84=float(np.percentile(c3core,84))),
        C3tot_mean=float(np.mean(c3tot)),
        C2a={e:dict(mean=float(np.mean(c2[e])),sd=float(np.std(c2[e],ddof=1)) if len(c2[e])>1 else 0.0) for e in ENVS}))
    for e in ENVS:
        N=NG[e]; rp=real[e]; cm=res["C1env"][e]["mean"]; cs=res["C1env"][e]["sd"]
        frac_rows.append(dict(tier=tier,env=e,Ngal=N,primary_pairs=rp,pairs_per_gal=rp/N if N else np.nan,
            pairs_per_gal_err=np.sqrt(rp)/N if N else np.nan,involved=involv[e],involved_frac=involv[e]/N if N else np.nan,
            C1env_mean=cm,C1env_sd=cs,C1env_excess=rp-cm,C1env_sigma=(rp-cm)/cs if cs>0 else np.nan,
            C1glob_mean=res["C1glob"][e]["mean"],C2a_mean=res["C2a"][e]["mean"],
            excess95_upper=max(0.0,rp-cm)+1.645*np.sqrt(max(rp,1)+cs**2)))
    # stratified real vs C1env
    for ei,e in enumerate(ENVS):
        sel=pm&same&(env_i==e)
        for zi,(lo,hi) in enumerate(ZB):
            rr=int((sel&(zm>=lo)&(zm<hi if zi<2 else zm<=hi)).sum()); arr=c1z[:,ei*3+zi]
            strat_rows.append(dict(tier=tier,dim="zmean",env=e,bin=f"{lo}-{hi}",real=rr,C1env_mean=float(arr.mean()),C1env_sd=float(arr.std(ddof=1)),sigma=float((rr-arr.mean())/arr.std(ddof=1)) if arr.std(ddof=1)>0 else np.nan))
        for ti,(lo,hi) in enumerate(TB):
            rr=int((sel&(pth>=lo)&(pth<hi if ti<3 else pth<=hi)).sum()); arr=c1t[:,ei*4+ti]
            strat_rows.append(dict(tier=tier,dim="theta",env=e,bin=f"{lo}-{hi}",real=rr,C1env_mean=float(arr.mean()),C1env_sd=float(arr.std(ddof=1)),sigma=float((rr-arr.mean())/arr.std(ddof=1)) if arr.std(ddof=1)>0 else np.nan))
        # sub-core bins diagnostic (real only)
        if e=="CORE":
            for lab,lo,hi in [("r<60",0,60),("60-180",60,180)]:
                sub=(rcl>=lo)&(rcl<hi); selp=pm&same; ii=np.where(sel)[0]
                rr=int(sum(1 for a in ii if sub[pr[a,0]] and sub[pr[a,1]]))
                strat_rows.append(dict(tier=tier,dim="core_subbin",env=e,bin=lab,real=rr,C1env_mean=np.nan,C1env_sd=np.nan,sigma=np.nan))
            # mag split diagnostic
            mm_=P.m_f158.values[didx]
            for lab,lo_,hi_ in [("m<=20",0,20),("20<m<=21",20,21.01)]:
                sub=(mm_>=lo_)&(mm_<hi_)&(env==e); ii=np.where(sel)[0]
                rr=int(sum(1 for a in ii if sub[pr[a,0]] and sub[pr[a,1]]))
                strat_rows.append(dict(tier=tier,dim="mag",env=e,bin=lab,real=rr,C1env_mean=np.nan,C1env_sd=np.nan,sigma=np.nan))
    # offset apertures (real only, pooled print) - only for P21 headline but compute both
    offs=[]
    for ci in range(len(cra)):
        for dx,dy in [(1800.,0.),(-1800.,0.),(0.,1800.),(0.,-1800.)]:
            ora=cra[ci]+dx/(np.cos(np.radians(cdec[ci]))*3600); odec=cdec[ci]+dy/3600
            dd=3600*np.hypot((ora-cra)*np.cos(np.radians(cdec)),odec-cdec)
            keepap=bool((dd>=600).all()); offs.append((ci,dx,dy,ora,odec,keepap))
    for (ci,dx,dy,ora,odec,keepap) in offs:
        if not keepap: offset_rows.append(dict(tier=tier,cluster=int(ci),dx=dx,dy=dy,ra=ora,dec=odec,retained=False,Ngal=0,pairs=0)); continue
        dd=3600*np.hypot((ra[didx]-ora)*np.cos(np.radians(odec)),dec[didx]-odec); ins=dd<180
        ii=np.where(ins)[0]; sset=set(ii.tolist()); cnt=int(sum(1 for a in np.where(pm)[0] if pr[a,0] in sset and pr[a,1] in sset))
        offset_rows.append(dict(tier=tier,cluster=int(ci),dx=dx,dy=dy,ra=ora,dec=odec,retained=True,Ngal=int(ins.sum()),pairs=cnt))
    results[tier]=res; print(tier,"done",flush=True)
pd.DataFrame(frac_rows).to_csv("work/muse_clusterpairs/env_fractions.csv",index=False)
pd.DataFrame(strat_rows).to_csv("work/muse_clusterpairs/stratified.csv",index=False)
pd.DataFrame(offset_rows).to_csv("work/muse_clusterpairs/offset_apertures.csv",index=False)
json.dump(results,open("work/muse_clusterpairs/env_summary.json","w"),indent=1)
# planted-pair code test (P21 deduped): append copies offset +10as in X, same z; count orig-copy primary pairs
G=pd.read_csv("work/muse_clusterpairs/galaxies_env_P21.csv")
sel=G[G.env=="FIELD"].head(200)
ra2=np.r_[G.ra.values, sel.ra.values+10.0/(np.cos(np.radians(sel.dec.values))*3600)]
dec2=np.r_[G.dec.values, sel.dec.values]; z2=np.r_[G.z_phot.values, sel.z_phot.values]
X2=(ra2-ra0)*cosd0*3600; Y2=(dec2-dec0)*3600
tr=cKDTree(np.c_[X2,Y2]); pp=np.array(sorted(tr.query_pairs(45.0)))
th2=3600*np.hypot((ra2[pp[:,0]]-ra2[pp[:,1]])*np.cos(np.radians(dec2[pp[:,1]])),dec2[pp[:,0]]-dec2[pp[:,1]])
kk=th2<40; pp=pp[kk]; th2=th2[kk]
pm2,_,_,_=primary_mask(th2,z2[pp[:,0]],z2[pp[:,1]])
want={(int(i),int(len(G)+k)) if i<len(G)+k else (int(len(G)+k),int(i)) for k,i in enumerate(sel.index.values)}
rec=sum(1 for a in range(len(pp)) if pm2[a] and (int(pp[a,0]),int(pp[a,1])) in want or (pm2[a] and (int(pp[a,1]),int(pp[a,0])) in want))
# simpler exact: pair set of tuples sorted
pset={(min(int(pp[a,0]),int(pp[a,1])),max(int(pp[a,0]),int(pp[a,1]))) for a in range(len(pp)) if pm2[a]}
rec2=sum(1 for w in want if (min(w),max(w)) in pset)
print("PLANTED orig-copy primary recovered",rec2,"of",len(want))
json.dump(dict(planted_N=int(len(want)),planted_recovered=int(rec2)),open("work/muse_clusterpairs/planted.json","w"),indent=1)
assert rec2==len(want)==200
print("02 DONE")
