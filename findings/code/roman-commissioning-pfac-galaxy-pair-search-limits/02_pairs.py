import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, itertools, json
from scipy.spatial import cKDTree
from astropy.cosmology import FlatLambdaCDM
cosmo=FlatLambdaCDM(H0=70,Om0=0.3)
NMAD=0.086
Pdat=pd.read_parquet('work/muse_photoz/sample_photoz.parquet')
# tier masks on full array (local index = row position)
def tier_mask(name):
    z=Pdat.z_phot.values; m=Pdat.m_f158.values
    outl=Pdat.is_outlier.fillna(False).values.astype(bool); ncol=Pdat.ncol.values
    if name=='P21': return (z>=0.06)&(z<=0.49)&(m<=21)&(ncol>=3)&(~outl)
    if name=='P22': return (z>=0.06)&(z<=0.49)&(m<=22)&(ncol>=3)&(~outl)
    if name=='S': return (z>=0.06)&(z<=0.49)
    raise ValueError(name)
ra=Pdat.ra.values; dec=Pdat.dec.values; zarr=Pdat.z_phot.values
dec0=np.median(dec); cosd=np.cos(np.radians(dec0))
# tangent-plane arcsec coords about field centre
ra0=np.median(ra); 
X=(ra-ra0)*cosd*3600; Y=(dec-dec0)*3600
def sep_exact(i,j):
    return 3600*np.hypot((ra[i]-ra[j])*np.cos(np.radians(dec[j])), dec[i]-dec[j])
def spatial_pairs(idx, XY=None, rmax=45.0):
    xy = XY if XY is not None else np.c_[X[idx],Y[idx]]
    tree=cKDTree(xy); pairs=tree.query_pairs(rmax)
    if not pairs: return np.zeros((0,2),int)
    a=np.array(sorted(pairs))
    return a  # local to idx subset
def pair_table(idx, localpairs, zvals):
    """localpairs indices into idx/zvals arrays. Returns dataframe with theta_exact etc."""
    if len(localpairs)==0:
        return pd.DataFrame(columns=['i','j','theta','zmean','dzU','rproj_kpc','sid_i','sid_j'])
    gi=idx[localpairs[:,0]]; gj=idx[localpairs[:,1]]
    theta=3600*np.hypot((ra[gi]-ra[gj])*np.cos(np.radians(dec[gj])), dec[gi]-dec[gj])
    # for shifted controls XY differs; caller recomputes theta separately if needed
    zm=0.5*(zvals[localpairs[:,0]]+zvals[localpairs[:,1]])
    dz=np.abs(zvals[localpairs[:,0]]-zvals[localpairs[:,1]])
    U=NMAD*(1+zm)
    DA=cosmo.angular_diameter_distance(zm).to('kpc').value  # kpc
    rproj=theta*DA/206265.0
    return pd.DataFrame(dict(i=localpairs[:,0],j=localpairs[:,1],gi=gi,gj=gj,theta=theta,zmean=zm,dzU=dz/U,rproj_kpc=rproj,sid_i=Pdat.sid.values[gi],sid_j=Pdat.sid.values[gj]))
TH_BINS=[1.5,3,5,10,20,40]; DZ_BINS=[0,1,2,4]; Z_BINS=[0.06,0.20,0.35,0.49]
def grid_counts(df):
    """returns dict (tb,db,zb)->count for theta in [1.5,40) etc; also diag bin"""
    out={}
    if len(df)==0: return out
    tb=np.digitize(df.theta.values,TH_BINS)-1; db=np.digitize(df.dzU.values,DZ_BINS)-1; zb=np.digitize(df.zmean.values,Z_BINS)-1
    for a,b,c in zip(tb,db,zb):
        if 0<=a<5 and 0<=b<3 and 0<=c<3: out[(int(a),int(b),int(c))]=out.get((int(a),int(b),int(c)),0)+1
    return out
def primary_count(df):
    m=(df.theta>=1.5)&(df.theta<=20)&(df.dzU<=2)&(df.rproj_kpc<=100)
    return int(m.sum()), m
def counts_from_z(idx, localpairs, zvals):
    df=pair_table(idx,localpairs,zvals); pc,_=primary_count(df); return pc, grid_counts(df), df

results={}
allpairs={}  # tier -> (idx, localpairs, df_real)
for tier in ['P21','P22','S']:
    mask=tier_mask(tier); idx=np.where(mask)[0]
    lp=spatial_pairs(idx)
    # filter exact theta <=40 (KDTree tangent approx: keep <=45 then exact; also keep diag 0.5-1.5)
    df=pair_table(idx,lp,zarr[idx])
    # keep theta<40 plus diag bin analysis later; spatial exactly
    df=df[df.theta<40].reset_index(drop=True)
    allpairs[tier]=(idx,lp,df)
    pc,_=primary_count(df)
    print(tier,'N',len(idx),'spatial<40as pairs',len(df),'primary',pc,flush=True)
    df.to_parquet(f'work/muse_galaxypairs/pairs_{tier}.parquet',index=False)
    results[tier]=dict(N=int(len(idx)),pairs_lt40=int(len(df)),primary=pc)

# ---- grids real ----
grid_rows=[]
for tier in ['P21','P22','S']:
    idx,lp,df=allpairs[tier]; g=grid_counts(df)
    for a in range(5):
        for b in range(3):
            for c in range(3):
                grid_rows.append(dict(tier=tier,theta_bin=f'{TH_BINS[a]}-{TH_BINS[a+1]}',dz_bin=f'{DZ_BINS[b]}-{DZ_BINS[b+1]}U',z_bin=f'{Z_BINS[c]}-{Z_BINS[c+1]}',count=g.get((a,b,c),0)))
    # diag <1.5
    diag=int(((df.theta>=0.5)&(df.theta<1.5)).sum()) if len(df) else 0
    print(tier,'diag 0.5-1.5as',diag)
    results[tier]['diag_0p5_1p5']=diag
    # rproj bins for dz<=2U theta 1.5-40
    sub=df[(df.theta>=1.5)&(df.dzU<=2)]
    rb=[0,20,50,100,200]; rc=np.histogram(sub.rproj_kpc.values,bins=rb)[0] if len(sub) else [0]*4
    print(tier,'rproj hist dz<=2U',rc.tolist())
    results[tier]['rproj_hist_dzle2']=[int(x) for x in rc]
pd.DataFrame(grid_rows).to_csv('work/muse_galaxypairs/grid_real.csv',index=False)

# ---- C1 randomised z x200 for P21,P22 (primary + grid mean/sd) ----
for tier in ['P21','P22']:
    idx,lp,df=allpairs[tier]
    # local pairs restricted to df's theta<40 set: use df i,j
    pairs_ij=df[['i','j']].values
    zvals=zarr[idx]
    rng=np.random.RandomState(20261212)
    prim=[]; gridmat=np.zeros((200,45),int)
    for k in range(200):
        zp=rng.permutation(zvals)
        # build df fast from pairs_ij and zp, theta/rproj need recompute rproj (zmean changes)
        zm=0.5*(zp[pairs_ij[:,0]]+zp[pairs_ij[:,1]]); dz=np.abs(zp[pairs_ij[:,0]]-zp[pairs_ij[:,1]])
        U=NMAD*(1+zm); DA=cosmo.angular_diameter_distance(zm).to('kpc').value; rp=df.theta.values*DA/206265.0
        d2=pd.DataFrame(dict(theta=df.theta.values,zmean=zm,dzU=dz/U,rproj_kpc=rp))
        pc,_=primary_count(d2); prim.append(pc)
        g=grid_counts(d2)
        for (a,b,c),v in g.items(): gridmat[k,a*9+b*3+c]=v
    prim=np.array(prim)
    results[tier]['C1_primary_mean']=float(prim.mean()); results[tier]['C1_primary_sd']=float(prim.std(ddof=1)); results[tier]['C1_primary_p95']=float(np.percentile(prim,95))
    np.savez(f'work/muse_galaxypairs/C1_{tier}.npz',primary=prim,grid=gridmat)
    print(tier,'C1 primary mean/sd',prim.mean(),prim.std(ddof=1),flush=True)

# ---- C2a per-source 300as random-direction displacement x20 (P21,P22 primary) ----
for tier in ['P21','P22']:
    idx=np.where(tier_mask(tier))[0]
    xy=np.c_[X[idx],Y[idx]]; zvals=zarr[idx]
    rng=np.random.RandomState(20261214); prims=[]
    for k in range(20):
        ang=rng.uniform(0,2*np.pi,len(idx)); xy2=xy+300*np.c_[np.cos(ang),np.sin(ang)]
        tree=cKDTree(xy2); pairs=np.array(sorted(tree.query_pairs(40.0))) if len(idx)>1 else np.zeros((0,2),int)
        if len(pairs)==0: prims.append(0); continue
        theta=np.hypot(*(xy2[pairs[:,0]]-xy2[pairs[:,1]]).T)  # tangent approx fine for control
        zm=0.5*(zvals[pairs[:,0]]+zvals[pairs[:,1]]); dz=np.abs(zvals[pairs[:,0]]-zvals[pairs[:,1]])
        DA=cosmo.angular_diameter_distance(zm).to('kpc').value; rp=theta*DA/206265.0
        pc=int(((theta>=1.5)&(theta<=20)&(dz<=2*NMAD*(1+zm))&(rp<=100)).sum()); prims.append(pc)
    prims=np.array(prims); results[tier]['C2a_primary_mean']=float(prims.mean()); results[tier]['C2a_primary_max']=int(prims.max()); results[tier]['C2a_primary_sd']=float(prims.std(ddof=1))
    print(tier,'C2a',prims,flush=True)

# ---- C2b cross-shift /2 (P21,P22 primary) ----
for tier in ['P21','P22']:
    idx=np.where(tier_mask(tier))[0]; xy=np.c_[X[idx],Y[idx]]; zvals=zarr[idx]
    vals=[]
    for dx,dy in [(300,0),(-300,0),(0,300),(0,-300)]:
        tree2=cKDTree(xy+np.array([dx,dy],float))
        lists=tree2.query_ball_point(xy,40.0)
        cnt=0
        for i,lst in enumerate(lists):
            for j in lst:
                if i==j: continue
                th=float(np.hypot(*(xy[i]-(xy[j]+np.array([dx,dy])))))
                if th<1.5: continue
                zm=0.5*(zvals[i]+zvals[j])
                if abs(zvals[i]-zvals[j])>2*NMAD*(1+zm): continue
                DA=float(cosmo.angular_diameter_distance(zm).to('kpc').value)
                if th*DA/206265.0>100 or th>20: continue
                cnt+=1
        vals.append(cnt/2.0)
    results[tier]['C2b_primary_div2']=vals; results[tier]['C2b_max']=float(max(vals))
    print(tier,'C2b/2',vals,flush=True)

# ---- C3 scatter perturbation x200 P21 primary ----
for tier,sig in [('P21',0.086),('P21',0.093)]:
    idx,lp,df=allpairs[tier]; pairs_ij=df[['i','j']].values; zvals=zarr[idx]
    rng=np.random.RandomState(20261213); prim=[]
    for k in range(200):
        zp=np.clip(zvals+rng.normal(0,sig,len(zvals)),0.0,0.6)
        zm=0.5*(zp[pairs_ij[:,0]]+zp[pairs_ij[:,1]]); dz=np.abs(zp[pairs_ij[:,0]]-zp[pairs_ij[:,1]])
        DA=cosmo.angular_diameter_distance(zm).to('kpc').value; rp=df.theta.values*DA/206265.0
        pc=int(((df.theta.values>=1.5)&(df.theta.values<=20)&(dz<=2*NMAD*(1+zm))&(rp<=100)).sum()); prim.append(pc)
    key=f'C3_sigma{sig}'
    results[tier][key+'_mean']=float(np.mean(prim)); results[tier][key+'_sd']=float(np.std(prim,ddof=1)); results[tier][key+'_p16']=float(np.percentile(prim,16)); results[tier][key+'_p84']=float(np.percentile(prim,84))
    print(tier,key,np.mean(prim),np.std(prim,ddof=1),flush=True)

json.dump(results,open('work/muse_galaxypairs/pair_summary.json','w'),indent=1)
print(json.dumps(results,indent=1))
