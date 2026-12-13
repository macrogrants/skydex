import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
from astropy.cosmology import FlatLambdaCDM
from collections import defaultdict
cosmo=FlatLambdaCDM(H0=70,Om0=0.3)
NMAD=0.086
Pdat=pd.read_parquet("work/muse_photoz/sample_photoz.parquet")
ra_all=Pdat.ra.values; dec_all=Pdat.dec.values; z_all=Pdat.z_phot.values; m_all=Pdat.m_f158.values; sid_all=Pdat.sid.values
dec0=np.median(dec_all); cosd=np.cos(np.radians(dec0)); ra0=np.median(ra_all)
Xall=(ra_all-ra0)*cosd*3600; Yall=(dec_all-dec0)*3600
zg=np.arange(0.0,0.6001,0.001); DAg=cosmo.angular_diameter_distance(zg).to("kpc").value
def DA_interp(z): return np.interp(z,zg,DAg)
sel=zg>0.01; err=float(np.max(np.abs(DA_interp(zg[sel])-DAg[sel])/DAg[sel]))
print("DA interp max rel err",err,flush=True); assert err<2e-3
def exact_theta(gi,gj,ra,dec):
    return 3600*np.hypot((ra[gi]-ra[gj])*np.cos(np.radians(dec[gj])),dec[gi]-dec[gj])
def tier_mask(name):
    z=z_all; m=m_all; outl=Pdat.is_outlier.fillna(False).values.astype(bool); ncol=Pdat.ncol.values
    if name=="P21": return (z>=0.06)&(z<=0.49)&(m<=21)&(ncol>=3)&(~outl)
    if name=="P22": return (z>=0.06)&(z<=0.49)&(m<=22)&(ncol>=3)&(~outl)
    raise ValueError(name)
def dedupe(idx):
    xy=np.c_[Xall[idx],Yall[idx]]; tree=cKDTree(xy); pairs=tree.query_pairs(0.5)
    parent={}
    def find(x):
        parent.setdefault(x,x)
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    np05=0
    for a,b in pairs:
        gi,gj=idx[a],idx[b]
        if float(exact_theta(gi,gj,ra_all,dec_all))<0.5:
            np05+=1; ra_,rb_=find(int(sid_all[gi])),find(int(sid_all[gj]))
            if ra_!=rb_: parent[max(ra_,rb_)]=min(ra_,rb_)
    groups=defaultdict(list)
    for gi in idx: groups[find(int(sid_all[gi]))].append(int(gi))
    sid_to_g={int(sid_all[g]):g for g in idx}; reps=[]; ngt=0
    for mems in groups.values():
        reps.append(sid_to_g[min(int(sid_all[g]) for g in mems)])
        if len(mems)>1: ngt+=1
    return np.array(sorted(reps)), np05, ngt
class Union:
    def __init__(self,n): self.p=list(range(n))
    def find(self,x):
        p=self.p
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    def union(self,a,b):
        ra_,rb_=self.find(a),self.find(b)
        if ra_!=rb_: self.p[ra_]=rb_
def components_from_edges(n, ea, eb):
    u=Union(n)
    for a,b in zip(ea,eb): u.union(int(a),int(b))
    comp=defaultdict(list)
    for i in range(n): comp[u.find(i)].append(i)
    return [v for v in comp.values() if len(v)>=2]
def group_stats(members, XY, mags, zvals, sids, tree_all, mags_all, sigma_field, ra_t=None, dec_t=None):
    mem=np.array(members); xy=XY[mem]; cen=xy.mean(axis=0)
    # pairwise exact-ish via XY tangent separations (arcsec) - XY is tangent arcsec, accurate at these scales; Dmax/min reported also checked
    if ra_t is not None:
        dra=(ra_t[mem][:,None]-ra_t[mem][None,:])*np.cos(np.radians(dec_t[mem][None,:])); ddec=dec_t[mem][:,None]-dec_t[mem][None,:]
        d=3600*np.hypot(dra,ddec)
    else:
        d=np.sqrt(((xy[:,None,:]-xy[None,:,:])**2).sum(axis=2))
    iu=np.triu_indices(len(mem),1); paird=d[iu]
    Dmax=float(paird.max()) if len(paird) else 0.0; Dmin=float(paird.min()) if len(paird) else 0.0
    RG=float(np.sqrt(((xy-cen)**2).sum(axis=1)).max())
    mm=mags[mem]; zz=zvals[mem]
    mtot=-2.5*np.log10(np.sum(10**(-0.4*mm)))
    muG=float(mtot+2.5*np.log10(max(np.pi*RG*RG,1e-9))) if RG>0 else np.nan
    sigma=(len(mem)/(np.pi*RG*RG)) if RG>0 else np.inf
    # isolation: outside member with m <= bright+3 within 3*RG of centroid
    bright=float(mm.min())
    neigh=tree_all.query_ball_point(cen, 3*RG) if RG>0 else []
    memset=set(mem.tolist())
    iso=True
    for j in neigh:
        if j in memset: continue
        if mags_all[j] <= bright+3.0: iso=False; break
    return dict(n=len(mem), members_sids=";".join(map(str,sids[mem].tolist())), member_idx=";".join(map(str,mem.tolist())),
        Dmax=Dmax, Dmin=Dmin, RG=RG, cen_x=float(cen[0]), cen_y=float(cen[1]),
        ra_cen=float(ra0+cen[0]/(cosd*3600)), dec_cen=float(dec0+cen[1]/3600),
        mag_min=bright, mag_max=float(mm.max()), mag_range=float(mm.max()-mm.min()), m_tot=float(mtot), mu_G=muG,
        sigma_ratio=float(sigma/sigma_field) if sigma_field>0 else np.nan,
        zmean=float(zz.mean()), dzrange=float(zz.max()-zz.min()), isolated=bool(iso))
def primary_edges(pairs, thetas, zvals, use_interp=True):
    za=zvals[pairs[:,0]]; zb=zvals[pairs[:,1]]; zm=0.5*(za+zb)
    DA=DA_interp(zm) if use_interp else cosmo.angular_diameter_distance(zm).to("kpc").value
    rp=thetas*DA/206265.0
    return (thetas>=1.5)&(thetas<=20)&(np.abs(za-zb)<=2*NMAD*(1+zm))&(rp<=100)
def count_primary(pairs, thetas, XY, mags, zvals, sids, sigma_field, want_rows=False, ra_t=None, dec_t=None):
    """Returns (n_primary_groups, rows_ge4, n_primary_isolated). Rows for components>=4 with gate flags."""
    tree_all=cKDTree(XY)
    emask=primary_edges(pairs,thetas,zvals,use_interp=True)
    comps=components_from_edges(len(XY), pairs[emask,0], pairs[emask,1])
    rows=[]; nprim=0; niso=0
    for mem in comps:
        if len(mem)<4: continue
        st=group_stats(mem, XY, mags, zvals, sids, tree_all, mags, sigma_field, ra_t=ra_t, dec_t=dec_t)
        gates=dict(g_N_le9=bool(st["n"]<=9), g_Dmax=bool(st["Dmax"]<=40), g_Dmin=bool(st["Dmin"]>=1.5),
                   g_mag=bool(st["mag_range"]<=3.0), g_sigma=bool(st["sigma_ratio"]>=20))
        isprim=all(gates.values())
        st.update(gates); st["primary"]=bool(isprim)
        if isprim:
            nprim+=1; niso+=int(st["isolated"])
        if want_rows: rows.append(st)
    return nprim, rows, niso, comps
def grid_index(st):
    # Nbin 0:[4],1:[5],2:[6-9]; Dbin 0:<20,1:>=20; iso 0/1; zbin 0,1,2 -> 36 cells
    nb=0 if st["n"]==4 else (1 if st["n"]==5 else 2)
    db=0 if st["Dmax"]<20 else 1
    ib=1 if st["isolated"] else 0
    zb=0 if st["zmean"]<0.20 else (1 if st["zmean"]<0.35 else 2)
    return ((nb*2+db)*2+ib)*3+zb
results={}; tierdata={}
for tier in ["P21","P22"]:
    idx=np.where(tier_mask(tier))[0]
    gidx,np05,ngt=dedupe(idx)
    sids=sid_all[gidx]; ra=ra_all[gidx]; dec=dec_all[gidx]; zvals=z_all[gidx]; mags=m_all[gidx]
    XY=np.c_[Xall[gidx],Yall[gidx]]
    # footprint from deduped tier (frozen formula)
    ra_range=float(ra.max()-ra.min()); dec_range=float(dec.max()-dec.min()); dec_med=float(np.median(dec))
    A_fp=ra_range*np.cos(np.radians(dec_med))*dec_range*(3600**2)
    sigma_field=len(gidx)/A_fp
    tree=cKDTree(XY); pp=np.array(sorted(tree.query_pairs(45.0))) if len(XY) else np.zeros((0,2),int)
    th=exact_theta(gidx[pp[:,0]],gidx[pp[:,1]],ra_all,dec_all) if len(pp) else np.zeros(0)
    keep=th<40; pairs=pp[keep]; thetas=th[keep]
    nprim,rows,niso,comps=count_primary(pairs,thetas,XY,mags,zvals,sids,sigma_field,want_rows=True,ra_t=ra,dec_t=dec)
    # exact-theta DA real check for primary count (astropy, no interp) - recompute via interp already; also verify Dmax exact for primary rows later in verify? tangent vs exact diff printed
    df=pd.DataFrame(rows)
    print(tier,"raw",len(idx),"dedup",len(gidx),"pairs<0.5",np05,"dupgroups",ngt,"A_fp_as2",A_fp,"sigma_field",sigma_field,"pairs<40",len(pairs),"comps_ge4_anygate",len(df),"primary",nprim,"iso",niso,flush=True)
    if len(df):
        print(df[["n","Dmax","Dmin","mag_range","sigma_ratio","primary","isolated"]].describe().to_string(),flush=True)
        # cutflow
        cf={}
        cf["comps_ge4"]=int(len(df)); cf["N_ge10"]=int((df.n>=10).sum()); cf["Dmax_gt40"]=int((df.Dmax>40).sum())
        cf["Dmin_lt1.5"]=int((df.Dmin<1.5).sum()); cf["mag_gt3"]=int((df.mag_range>3).sum()); cf["sigma_lt20"]=int((df.sigma_ratio<20).sum())
        cf["primary"]=int(df.primary.sum()); cf["primary_iso"]=int((df.primary&df.isolated).sum())
        df.to_csv(f"work/muse_compactgroups/components_ge4_{tier}.csv",index=False)
        prim=df[df.primary].copy().sort_values(["Dmax","dzrange","members_sids"],kind="mergesort").reset_index(drop=True)
        prim.to_csv(f"work/muse_compactgroups/groups_{tier}.csv",index=False)
        prim.to_parquet(f"work/muse_compactgroups/groups_{tier}.parquet",index=False)
        # grid real 36
        gc=np.zeros(36,int)
        for st in prim.to_dict("records"): gc[grid_index(st)]+=1
    else:
        cf={"comps_ge4":0,"N_ge10":0,"Dmax_gt40":0,"Dmin_lt1.5":0,"mag_gt3":0,"sigma_lt20":0,"primary":0,"primary_iso":0}; gc=np.zeros(36,int)
        pd.DataFrame().to_csv(f"work/muse_compactgroups/groups_{tier}.csv",index=False)
    grows=[]
    for nb in range(3):
        for db in range(2):
            for ib in range(2):
                for zb in range(3):
                    cell=((nb*2+db)*2+ib)*3+zb
                    grows.append(dict(tier=tier,Nbin=["4","5","6-9"][nb],Dmaxbin=["<20","20-40"][db],isolated=bool(ib),zbin=["0.06-0.20","0.20-0.35","0.35-0.49"][zb],count=int(gc[cell])))
    pd.DataFrame(grows).to_csv(f"work/muse_compactgroups/grid_real_{tier}.csv",index=False)
    results[tier]=dict(Nraw=int(len(idx)),Ndedup=int(len(gidx)),pairs05_raw=int(np05),dup_groups_gt1=int(ngt),
        A_fp_as2=float(A_fp),sigma_field=float(sigma_field),spatial_pairs_lt40=int(len(pairs)),**cf)
    tierdata[tier]=dict(gidx=gidx,sids=sids,zvals=zvals,mags=mags,XY=XY,pairs=pairs,thetas=thetas,sigma_field=sigma_field,grid_real=gc,ra_t=ra,dec_t=dec)
    print(tier,"cutflow",cf,flush=True)
# C1 randomised-z x200
for tier in ["P21","P22"]:
    d=tierdata[tier]; rng=np.random.RandomState(20261212); arr=[]; isoarr=[]; gridmat=np.zeros((200,36),int)
    for k in range(200):
        zp=rng.permutation(d["zvals"])
        nprim,rows,niso,_=count_primary(d["pairs"],d["thetas"],d["XY"],d["mags"],zp,d["sids"],d["sigma_field"],want_rows=True,ra_t=d["ra_t"],dec_t=d["dec_t"])
        arr.append(nprim); isoarr.append(niso)
        for st in rows:
            if st["primary"]: gridmat[k,grid_index(st)]+=1
        if (k+1)%50==0: print(tier,"C1",k+1,flush=True)
    arr=np.array(arr)
    results[tier].update(C1_mean=float(arr.mean()),C1_sd=float(arr.std(ddof=1)),C1_max=int(arr.max()),C1_p95=float(np.percentile(arr,95)),
                         C1_iso_mean=float(np.mean(isoarr)),C1_iso_sd=float(np.std(isoarr,ddof=1)))
    np.savez(f"work/muse_compactgroups/C1_{tier}.npz",primary=arr,isolated=np.array(isoarr),grid=gridmat)
    print(tier,"C1 mean/sd/max",arr.mean(),arr.std(ddof=1),arr.max(),flush=True)
# C2a displaced x20
for tier in ["P21","P22"]:
    d=tierdata[tier]; XY=d["XY"]; rng=np.random.RandomState(20261214); prims=[]; isos=[]
    for k in range(20):
        ang=rng.uniform(0,2*np.pi,len(XY)); XY2=XY+300*np.c_[np.cos(ang),np.sin(ang)]
        tree=cKDTree(XY2); pp=np.array(sorted(tree.query_pairs(40.0))) if len(XY) else np.zeros((0,2),int)
        if len(pp):
            tt=np.sqrt(((XY2[pp[:,0]]-XY2[pp[:,1]])**2).sum(axis=1))
        else: tt=np.zeros(0)
        nprim,_,niso,_=count_primary(pp,tt,XY2,d["mags"],d["zvals"],d["sids"],d["sigma_field"],want_rows=False)
        prims.append(nprim); isos.append(niso)
    prims=np.array(prims)
    results[tier].update(C2a_mean=float(prims.mean()),C2a_sd=float(prims.std(ddof=1)),C2a_max=int(prims.max()),C2a_values=prims.tolist(),C2a_iso_mean=float(np.mean(isos)))
    print(tier,"C2a",prims.tolist(),flush=True)
# C3 scatter P21
for sig in [0.086,0.093]:
    d=tierdata["P21"]; rng=np.random.RandomState(20261213); arr=[]; isoarr=[]
    for k in range(200):
        zp=np.clip(d["zvals"]+rng.normal(0,sig,len(d["zvals"])),0.0,0.6)
        nprim,_,niso,_=count_primary(d["pairs"],d["thetas"],d["XY"],d["mags"],zp,d["sids"],d["sigma_field"],want_rows=False,ra_t=d["ra_t"],dec_t=d["dec_t"])
        arr.append(nprim); isoarr.append(niso)
    arr=np.array(arr); key=f"C3_sigma{sig}"
    results["P21"][key+"_mean"]=float(arr.mean()); results["P21"][key+"_sd"]=float(arr.std(ddof=1))
    results["P21"][key+"_iso_mean"]=float(np.mean(isoarr))
    print("P21",key,arr.mean(),arr.std(ddof=1),flush=True)
json.dump(results,open("work/muse_compactgroups/group_summary.json","w"),indent=1)
print(json.dumps(results,indent=1))
