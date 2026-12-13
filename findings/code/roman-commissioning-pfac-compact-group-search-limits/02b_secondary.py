import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
from collections import defaultdict
def dedupe_bright(ra,dec,mag):
    dec0=np.median(dec); cosd=np.cos(np.radians(dec0)); ra0=np.median(ra)
    X=(ra-ra0)*cosd*3600; Y=(dec-dec0)*3600; XY=np.c_[X,Y]
    tree=cKDTree(XY); pairs=tree.query_pairs(0.5)
    parent={}
    def find(x):
        parent.setdefault(x,x)
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    n05=0
    for a,b in pairs:
        th=3600*np.hypot((ra[a]-ra[b])*np.cos(np.radians(dec[b])),dec[a]-dec[b])
        if th<0.5:
            n05+=1; ra_,rb_=find(int(a)),find(int(b))
            if ra_!=rb_: parent[max(ra_,rb_)]=min(ra_,rb_)
    groups=defaultdict(list)
    for i in range(len(ra)): groups[find(i)].append(i)
    reps=[]
    for mems in groups.values():
        # brightest (smallest mag, tie smallest ra index order by mag then ra)
        reps.append(sorted(mems,key=lambda i:(mag[i],ra[i]))[0])
    return np.array(sorted(reps)), n05, XY, ra0, dec0, cosd
def count_groups(XY, ra, dec, mag, sigma_field, ra0med=None):
    dec0=np.median(dec) if ra0med is None else ra0med[1]; cosd=np.cos(np.radians(dec0))
    tree=cKDTree(XY); pp=np.array(sorted(tree.query_pairs(45.0))) if len(XY) else np.zeros((0,2),int)
    if len(pp):
        th=3600*np.hypot((ra[pp[:,0]]-ra[pp[:,1]])*np.cos(np.radians(dec[pp[:,1]])),dec[pp[:,0]]-dec[pp[:,1]])
        keep=th<40; pp=pp[keep]; th=th[keep]
    else: th=np.zeros(0)
    emask=(th>=1.5)&(th<=20)
    # union find over edges
    parent=list(range(len(XY)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in pp[emask]:
        ra_,rb_=find(int(a)),find(int(b))
        if ra_!=rb_: parent[ra_]=rb_
    comp=defaultdict(list)
    for i in range(len(XY)): comp[find(i)].append(i)
    rows=[]; nprim=0
    for mem in comp.values():
        if len(mem)<4: continue
        mem=np.array(mem); xy=XY[mem]; cen=xy.mean(axis=0)
        dra=(ra[mem][:,None]-ra[mem][None,:])*np.cos(np.radians(dec[mem][None,:])); ddec=dec[mem][:,None]-dec[mem][None,:]
        d=3600*np.hypot(dra,ddec); iu=np.triu_indices(len(mem),1); paird=d[iu]
        Dmax=float(paird.max()); Dmin=float(paird.min()); RG=float(np.sqrt(((xy-cen)**2).sum(axis=1)).max())
        mm=mag[mem]; sigma=(len(mem)/(np.pi*RG*RG)) if RG>0 else np.inf
        st=dict(n=int(len(mem)), Dmax=Dmax, Dmin=Dmin, RG=RG, mag_min=float(mm.min()), mag_max=float(mm.max()), mag_range=float(mm.max()-mm.min()),
                sigma_ratio=float(sigma/sigma_field), ra_cen=float(np.mean(ra[mem])), dec_cen=float(np.mean(dec[mem])),
                members_ra=";".join(f"{v:.6f}" for v in ra[mem]), members_dec=";".join(f"{v:.6f}" for v in dec[mem]), members_mag=";".join(f"{v:.2f}" for v in mm))
        isprim=bool(len(mem)<=9 and Dmax<=40 and Dmin>=1.5 and st["mag_range"]<=3.0 and st["sigma_ratio"]>=20)
        st["primary"]=isprim; rows.append(st); nprim+=int(isprim)
    return nprim, rows, len(pp), int(emask.sum())
results={}
for prog in [1049,1062]:
    df=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","m158"])
    df=df[df.m158<=21.0].reset_index(drop=True)
    ra=df.ra.values; dec=df.dec.values; mag=df.m158.values
    reps,n05,XYall,ra0,dec0,cosd=dedupe_bright(ra,dec,mag)
    ra2,dec2,mag2=ra[reps],dec[reps],mag[reps]; XY=XYall[reps]
    dec_med=float(np.median(dec2)); A_fp=float((ra2.max()-ra2.min())*np.cos(np.radians(dec_med))*(dec2.max()-dec2.min())*3600**2)
    sigma_field=len(reps)/A_fp
    nprim,rows,nsp,nep=count_groups(XY,ra2,dec2,mag2,sigma_field)
    rdf=pd.DataFrame(rows)
    if len(rdf):
        prim=rdf[rdf.primary].copy().sort_values(["Dmax","n"],ascending=[True,False]).reset_index(drop=True)
        prim.to_csv(f"work/muse_compactgroups/secondary_groups_{prog}.csv",index=False)
        rdf.to_csv(f"work/muse_compactgroups/secondary_components_ge4_{prog}.csv",index=False)
        cf=dict(comps_ge4=int(len(rdf)),N_ge10=int((rdf.n>=10).sum()),Dmax_gt40=int((rdf.Dmax>40).sum()),Dmin_lt15=int((rdf.Dmin<1.5).sum()),mag_gt3=int((rdf.mag_range>3).sum()),sigma_lt20=int((rdf.sigma_ratio<20).sum()),primary=int(rdf.primary.sum()))
    else:
        cf=dict(comps_ge4=0,N_ge10=0,Dmax_gt40=0,Dmin_lt15=0,mag_gt3=0,sigma_lt20=0,primary=0)
    print(prog,"tier_raw_mle21",len(df),"dedup05",len(reps),"pairs05",n05,"A_fp",A_fp,"sigma_field",sigma_field,"spatial<40",nsp,"edges1.5-20",nep,"cf",cf,flush=True)
    # D2 magnitude shuffle x200 (same positions/pairs/components geometry; mag range gate only varies)
    rng=np.random.RandomState(20261212); d2=[]
    for k in range(200):
        mp=rng.permutation(mag2)
        n2,_,_,_=count_groups(XY,ra2,dec2,mp,sigma_field)
        d2.append(n2)
    d2=np.array(d2)
    # D1 displaced x20
    rng=np.random.RandomState(20261214); d1=[]
    for k in range(20):
        ang=rng.uniform(0,2*np.pi,len(XY)); XY2=XY+300*np.c_[np.cos(ang),np.sin(ang)]
        ra_d=ra2+ (XY2[:,0]-XY[:,0])/(cosd*3600); dec_d=dec2+(XY2[:,1]-XY[:,1])/3600
        n1,_,_,_=count_groups(XY2,ra_d,dec_d,mag2,sigma_field)
        d1.append(n1)
    d1=np.array(d1)
    results[str(prog)]=dict(N_mle21=int(len(df)),Ndedup=int(len(reps)),pairs05=int(n05),A_fp_as2=float(A_fp),sigma_field=float(sigma_field),spatial_pairs_lt40=int(nsp),edges_1p5_20=int(nep),**cf,
        D2_magshuffle_mean=float(d2.mean()),D2_magshuffle_sd=float(d2.std(ddof=1)),D2_max=int(d2.max()),
        D1_displaced_mean=float(d1.mean()),D1_displaced_sd=float(d1.std(ddof=1)),D1_max=int(d1.max()),D1_values=d1.tolist())
    print(prog,"D2 mean/sd/max",d2.mean(),d2.std(ddof=1),d2.max(),"D1",d1.tolist(),flush=True)
json.dump(results,open("work/muse_compactgroups/secondary_summary.json","w"),indent=1)
print(json.dumps(results,indent=1))
