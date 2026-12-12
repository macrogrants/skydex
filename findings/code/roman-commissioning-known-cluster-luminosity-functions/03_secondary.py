import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
EDGES=np.arange(18.0,26.51,0.5); CENTRES=0.5*(EDGES[:-1]+EDGES[1:])
clusters=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
def sep_as(ra,dec,cra,cdec):
    return float(np.hypot((ra-cra)*np.cos(np.radians(cdec)),dec-cdec)*3600.0)
def coverage(tree,cosd,cra,cdec,r2):
    lim=int(np.ceil(r2/10.0)); pts=[]
    for ix in range(-lim,lim+1):
        for iy in range(-lim,lim+1):
            if np.hypot(ix*10.0,iy*10.0)<=r2: pts.append((ix*10.0,iy*10.0))
    pts=np.array(pts); ra=cra+pts[:,0]/(3600.0*np.cos(np.radians(cdec))); dec=cdec+pts[:,1]/3600.0
    d,_=tree.query(np.column_stack([ra*cosd,dec]),k=1)
    return float(np.mean(d<=30.0/3600.0))
def counts_in(ra,dec,mag,c1,cra,cdec,r2,c1c):
    sel=(np.abs(ra-cra)*np.cos(np.radians(cdec))*3600.0<=r2+60)&(np.abs(dec-cdec)*3600.0<=r2+60)
    ra2,dec2,m2,c12=ra[sel],dec[sel],mag[sel],c1[sel]
    rr=np.hypot((ra2-cra)*np.cos(np.radians(cdec)),dec2-cdec)*3600.0; inr=rr<r2
    rs=inr&(np.abs(c12-c1c)<=0.20)
    return {"ALL":np.histogram(m2[inr],bins=EDGES)[0].astype(float),"RS":np.histogram(m2[rs],bins=EDGES)[0].astype(float)}
def excess(ncl,carr,acl,acarr):
    act=float(np.sum(acarr)); nct=float(np.sum(carr)); B=nct*(acl/act)
    pv=((acl/act)**2)*nct
    scaled=np.array(carr)*(acl/np.array(acarr)); sv=float(np.var(scaled,ddof=1)/len(scaled)) if len(scaled)>=2 else 0.0
    return ncl-B,B,float(np.sqrt(max(ncl,0.0)+max(pv,sv))),float(np.sqrt(pv)),float(np.sqrt(sv))
def comp_setup(prog):
    fpath="work/muse_faintcounts/results/inject_"+prog+".csv"
    if not os.path.exists(fpath): return lambda m: np.nan
    inj=pd.read_csv(fpath); inj=inj[inj.kind=="gal"].sort_values("mag_true")
    cm=inj.mag_true.values; cf=inj.frac.values
    return lambda m: float(np.interp(m,cm,cf))
far_rows=[]; far_ctrl=[]
clus_ab=clusters[clusters.cluster_id=="Abell3128"].iloc[0]
prog="1061"
samp=pd.read_parquet("work/muse_clusters/cat/sample2_1061.parquet",columns=["ra","dec","m158","C1"])
ra,dec,mag,c1=samp.ra.values,samp.dec.values,samp.m158.values,samp.C1.values
merged=pd.read_parquet("work/muse_clusters/cat/merged_1061.parquet",columns=["ra","dec","fl158"])
merged=merged[merged.fl158>0]; cosd=float(np.cos(np.radians(np.median(dec))))
tree=cKDTree(np.column_stack([merged.ra.values*cosd,merged.dec.values]))
allc=[(float(r.ra_used),float(r.dec_used)) for _,r in clusters.iterrows()]
cra,cdec,c1c=float(clus_ab.ra_used),float(clus_ab.dec_used),float(clus_ab.C1c)
for RAP in [180.0,600.0]:
    ccov=coverage(tree,cosd,cra,cdec,RAP)
    valid=[]
    for label,dx,dy in [("E",1200.0,0.0),("W",-1200.0,0.0),("N",0.0,1200.0),("S",0.0,-1200.0),("NE",1200.0,1200.0),("NW",-1200.0,1200.0),("SE",1200.0,-1200.0),("SW",-1200.0,-1200.0)]:
        if len(valid)>=4: break
        if label not in ("E","W","N","S") and len(valid)>=2: break
        ora=cra+dx/(3600.0*np.cos(np.radians(cdec))); odec=cdec+dy/3600.0
        ocov=coverage(tree,cosd,ora,odec,RAP)
        dmin=min(sep_as(ora,odec,a,b) for a,b in allc)
        ok=(ocov>=0.80) and (dmin>RAP+60.0)
        far_ctrl.append(dict(R_ap=RAP,label=label,ra=ora,dec=odec,coverage=ocov,dist_nearest=float(dmin),valid=bool(ok)))
        if ok: valid.append((label,ora,odec,ocov))
    print("FAR R",RAP,"cov",ccov,"valid",[v[0] for v in valid],flush=True)
    clc=counts_in(ra,dec,mag,c1,cra,cdec,RAP,c1c)
    acl=ccov*np.pi*RAP**2; aarr=[v[3]*np.pi*RAP**2 for v in valid]
    for sample in ["RS","ALL"]:
        carr=np.array([counts_in(ra,dec,mag,c1,v[1],v[2],RAP,c1c)[sample] for v in valid]) if valid else np.zeros((0,len(CENTRES)))
        for ib in range(len(CENTRES)):
            if len(valid)>=2:
                E,B,sig,sp,ss=excess(clc[sample][ib],carr[:,ib],acl,aarr)
                prim=bool(ccov>=0.80 and float(np.sum(carr[:,ib]))>=20)
            else:
                E,B,sig,sp,ss=np.nan,np.nan,np.nan,np.nan,np.nan; prim=False
            far_rows.append(dict(cluster_id="Abell3128",R_ap=RAP,sample=sample,mag_lo=float(EDGES[ib]),mag_hi=float(EDGES[ib+1]),n_cluster=float(clc[sample][ib]),n_ctrl_total=float(np.sum(carr[:,ib])) if len(valid) else 0,n_ctrl_valid=len(valid),background=B,excess=E,sigma=sig,sigma_pois_bg=sp,sigma_scat_bg=ss,primary=prim,coverage=ccov,ctrl_labels=",".join([v[0] for v in valid])))
    for sample in ["RS","ALL"]:
        sel=[r for r in far_rows if r["R_ap"]==RAP and r["sample"]==sample and r["primary"]]
        if sel: print("FAR total R",RAP,sample,"excess",sum(r["excess"] for r in sel),"sig",sum(r["excess"] for r in sel)/np.sqrt(sum(r["sigma"]**2 for r in sel)),"nbins",len(sel),flush=True)
pd.DataFrame(far_rows).to_csv("work/muse_clusterLF/results/lf_abell_far.csv",index=False)
pd.DataFrame(far_ctrl).to_csv("work/muse_clusterLF/results/controls_abell_far.csv",index=False)
# R90 secondary for all clusters using valid controls from primary controls.csv
ctrl=pd.read_csv("work/muse_clusterLF/results/controls.csv")
r90=[]
for prog in ["1049","1061","1062","1084"]:
    clus=clusters[clusters.prog.astype(str)==prog]
    if len(clus)==0: continue
    samp=pd.read_parquet("work/muse_clusters/cat/sample2_"+prog+".parquet",columns=["ra","dec","m158","C1"])
    ra,dec,mag,c1=samp.ra.values,samp.dec.values,samp.m158.values,samp.C1.values
    merged=pd.read_parquet("work/muse_clusters/cat/merged_"+prog+".parquet",columns=["ra","dec","fl158"])
    merged=merged[merged.fl158>0]; cosd=float(np.cos(np.radians(np.median(dec))))
    tree=cKDTree(np.column_stack([merged.ra.values*cosd,merged.dec.values]))
    compf=comp_setup(prog)
    for _,cr in clus.iterrows():
        cid=str(cr.cluster_id); cra,cdec,c1c=float(cr.ra_used),float(cr.dec_used),float(cr.C1c)
        vrows=ctrl[(ctrl.cluster_id==cid)&(ctrl.valid==True)]
        valid=[(str(r.label),float(r.ra),float(r.dec)) for _,r in vrows.iterrows()]
        ccov=coverage(tree,cosd,cra,cdec,90.0)
        clc=counts_in(ra,dec,mag,c1,cra,cdec,90.0,c1c)
        aarr=[]
        for label,ora,odec in valid: aarr.append(coverage(tree,cosd,ora,odec,90.0)*np.pi*90.0**2)
        acl=ccov*np.pi*90.0**2
        measured=bool(ccov>=0.80 and len(valid)>=2)
        for sample in ["RS","ALL"]:
            carr=np.array([counts_in(ra,dec,mag,c1,v[1],v[2],90.0,c1c)[sample] for v in valid]) if valid else np.zeros((0,len(CENTRES)))
            for ib in range(len(CENTRES)):
                if len(valid)>=1 and measured:
                    E,B,sig,sp,ss=excess(clc[sample][ib],carr[:,ib],acl,aarr)
                    cval=compf(CENTRES[ib]); prim=bool(float(np.sum(carr[:,ib]))>=20 and (np.isnan(cval) or cval>=0.50))
                elif len(valid)>=1:
                    E,B,sig,sp,ss=excess(clc[sample][ib],carr[:,ib],acl,aarr); prim=False
                else:
                    E,B,sig,sp,ss=np.nan,np.nan,np.nan,np.nan,np.nan; prim=False
                r90.append(dict(cluster_id=cid,prog=prog,sample=sample,R_ap=90.0,mag_lo=float(EDGES[ib]),mag_hi=float(EDGES[ib+1]),n_cluster=float(clc[sample][ib]),n_ctrl_total=float(np.sum(carr[:,ib])) if len(valid) else 0,n_ctrl_valid=len(valid),background=B,excess=E,sigma=sig,primary=prim,coverage=ccov,measured=measured,C1c=c1c))
        sel=[r for r in r90 if r["cluster_id"]==cid and r["sample"]=="RS" and r["primary"]]
        if sel: print("R90",cid,"RS excess",round(sum(r["excess"] for r in sel),1),"sig",round(sum(r["excess"] for r in sel)/np.sqrt(sum(r["sigma"]**2 for r in sel)),2),"nbins",len(sel),flush=True)
        else: print("R90",cid,"no primary bins / not measured",flush=True)
pd.DataFrame(r90).to_csv("work/muse_clusterLF/results/lf_r90.csv",index=False)
print("DONE secondary",flush=True)
