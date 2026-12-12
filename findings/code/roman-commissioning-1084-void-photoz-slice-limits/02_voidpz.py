import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen redshift follow-up of PR851 (muse_voids) 1084 voids.
RULES.md frozen 2026-12-12 BEFORE this script was run. Reads muse_voids
centres/regions, muse_photoz sample_photoz, DESI local table (read-only)."""
import warnings, json, math
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy import ndimage
from scipy.special import erf
R=4.0; SEED=20261212; NPERM=2000
rng=np.random.default_rng(SEED)
SLICES=[(0.0,0.2),(0.2,0.4),(0.4,0.6)]
def slice_id(z):
    z=np.asarray(z,float); out=np.full(len(z),-1,int)
    for i,(a,b) in enumerate(SLICES): out[(z>=a)&(z<b)]=i
    return out
def perm_p(real_f, perm_f):
    med=np.median(perm_f,axis=0); obs=np.abs(real_f-med)
    cnt=(np.abs(perm_f-med)>=obs).sum(axis=0)
    return (cnt+1.0)/(len(perm_f)+1.0), med
cent=pd.read_csv("work/muse_voids/centres_1084.csv")
cen=json.load(open("work/muse_voids/census_1084.json")); ra0=float(cen["ra0"]); dec0=float(cen["dec0"])
cosd=math.cos(math.radians(dec0)); Nmed=float(cen["full"]["Nmed"])
gx=np.sort(cent.x.unique()); gy=np.sort(cent.y.unique()); nx,ny=len(gx),len(gy)
assert len(cent)==nx*ny, (len(cent),nx,ny)
vgrid=cent.void_full.values.reshape(ny,nx)
lab,nlab=ndimage.label(vgrid,structure=np.ones((3,3),int))
reg_orig=pd.read_csv("work/muse_voids/regions_1084.csv")
regions=[]
for i in range(1,nlab+1):
    m=(lab==i); nc=int(m.sum())
    if nc<5: continue
    idx=np.where(m.ravel())[0]; cx=float(cent.x.values[idx].mean()); cy=float(cent.y.values[idx].mean())
    cra=ra0+cx/(cosd*60.0); cdec=dec0+cy/60.0
    d=((reg_orig.centre_ra-cra)*cosd)**2+(reg_orig.centre_dec-cdec)**2
    j=int(np.argmin(d.values))
    regions.append(dict(region_id=int(reg_orig.region_id.values[j]),label=i,idx=idx,n_cells=nc,
                        centre_ra=cra,centre_dec=cdec,
                        mean_ratio=float(np.mean(cent.N_full.values[idx]/Nmed)),
                        orig_n=int(reg_orig.n_cells.values[j])))
    print("region label",i,"orig",regions[-1]["region_id"],"ncells",nc,"orig_n",regions[-1]["orig_n"],flush=True)
assert len(regions)==len(reg_orig) and all(r["n_cells"]==r["orig_n"] for r in regions), "region reconstruction mismatch STOP"
pd.DataFrame([{k:r[k] for k in ("region_id","label","n_cells","centre_ra","centre_dec","mean_ratio")} for r in regions]).to_csv("work/muse_voidpz/region_recon.csv",index=False)
void_idx=np.where(cent.eligible.values & cent.void_full.values)[0]
ctrl_idx=np.where(cent.eligible.values & (~cent.void_full.values))[0]
print("eligible void",len(void_idx),"ctrl",len(ctrl_idx),"Nmed",Nmed,"nxny",nx,ny,flush=True)
def xy(ra,dec): return np.column_stack([(np.asarray(ra)-ra0)*cosd*60.0,(np.asarray(dec)-dec0)*60.0])
Cxy=cent[["x","y"]].values.astype(float)
def member_mask(gxy, centre_idx):
    if len(centre_idx)==0: return np.zeros(len(gxy),bool)
    tree=cKDTree(Cxy[centre_idx]); d,_=tree.query(gxy,k=1); return d<=R
def aperture_counts(gxy, zlab, centre_idx):
    sel=zlab>=0; sub=gxy[sel]; lab=zlab[sel]
    tree=cKDTree(sub); ball=tree.query_ball_point(Cxy[centre_idx],r=R)
    out=np.zeros((len(centre_idx),4))
    for i,q in enumerate(ball):
        if len(q)==0: continue
        ll=lab[list(q)]; out[i,0]=len(q)
        for k in range(3): out[i,1+k]=int((ll==k).sum())
    return out
def analyse(name, ra, dec, z):
    gxy=xy(ra,dec); zlab=slice_id(z)
    sets={}
    sets["void_union"]=member_mask(gxy,void_idx)
    sets["control_only"]=member_mask(gxy,ctrl_idx) & (~sets["void_union"])
    for r in regions: sets["region_%d"%r["region_id"]]=member_mask(gxy,r["idx"])
    ov={}
    for a in range(len(regions)):
        for b in range(a+1,len(regions)):
            ka="region_%d"%regions[a]["region_id"]; kb="region_%d"%regions[b]["region_id"]
            ov[ka+"x"+kb]=int((sets[ka]&sets[kb]).sum())
    allcounts=np.bincount(zlab[zlab>=0],minlength=3).astype(float)
    fall=allcounts/allcounts.sum() if allcounts.sum() else allcounts
    rows=[]
    for sname,mask in sets.items():
        n=int(mask.sum()); cnt=np.bincount(zlab[mask&(zlab>=0)],minlength=3).astype(float)
        denom=int((mask&(zlab>=0)).sum()); f=cnt/denom if denom else cnt*0.0
        pf=np.zeros((NPERM,3))
        for p in range(NPERM):
            zp=rng.permutation(zlab); c=np.bincount(zp[mask&(zp>=0)],minlength=3).astype(float)
            pf[p]=c/max(int((mask&(zp>=0)).sum()),1)
        pv,med=perm_p(f,pf)
        for k in range(3):
            rows.append(dict(sample=name,set=sname,slice=k,zlo=SLICES[k][0],zhi=SLICES[k][1],
                N_set=n,N_in_slices=denom,N_slice=int(cnt[k]),f_slice=float(f[k]),f_field=float(fall[k]),
                D=float(f[k]/fall[k]) if fall[k]>0 else np.nan,perm_med=float(med[k]),perm_p=float(pv[k]),
                N_field_slice=int(allcounts[k]),N_field=int(allcounts.sum())))
    ac_v=aperture_counts(gxy,zlab,void_idx); ac_c=aperture_counts(gxy,zlab,ctrl_idx)
    arows=[]
    for k in range(4):
        labname="all" if k==0 else "slice%d"%(k-1)
        mv=float(ac_v[:,k].mean()); mc=float(ac_c[:,k].mean())
        arows.append(dict(sample=name,quantity=labname,mean_void_ap=mv,mean_ctrl_ap=mc,
            ratio=float(mv/mc) if mc else np.nan,sd_void=float(ac_v[:,k].std()),sd_ctrl=float(ac_c[:,k].std()),
            n_void_ap=len(void_idx),n_ctrl_ap=len(ctrl_idx)))
    return pd.DataFrame(rows),pd.DataFrame(arows),sets,ov
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet")
print("photoz all",len(P),flush=True)
prim=P[np.isfinite(P.z_phot.values)&np.isfinite(P.ra.values)&np.isfinite(P.dec.values)&(~P.is_outlier.values)].copy()
print("photoz primary",len(prim),"zrange",float(prim.z_phot.min()),float(prim.z_phot.max()),flush=True)
print("ncol",prim.ncol.value_counts().sort_index().to_dict(),"single_visit",int(prim.single_visit.sum()),flush=True)
out_rows=[]; ap_rows=[]; prim_sets=None; region_ov=None; prim_sub=None
for nm,sub in [("photoz_primary",prim),("photoz_all",P[np.isfinite(P.z_phot.values)]),
               ("photoz_primary_multi",prim[(prim.ncov_f158.values>=2)&(prim.ncol.values>=3)])]:
    r,a,sets,ov=analyse(nm,sub.ra.values,sub.dec.values,sub.z_phot.values)
    out_rows.append(r); ap_rows.append(a); print(nm,"done",flush=True)
    if nm=="photoz_primary":
        prim_sets=sets; region_ov=ov; prim_sub=sub.reset_index(drop=True)
pd.concat(out_rows,ignore_index=True).to_csv("work/muse_voidpz/slice_counts.csv",index=False)
pd.concat(ap_rows,ignore_index=True).to_csv("work/muse_voidpz/aperture_counts.csv",index=False)
print("region overlaps photoz_primary",region_ov,flush=True)
D=pd.read_csv("work/highz/spec/field_redshifts_desi.csv")
dprim=D[(D.zwarn==0)&(D.spectype=="GALAXY")&(D.z>0.05)&(D.z<0.5)&(D.deltachi2>100)]
print("DESI primary",len(dprim),"all",len(D),flush=True)
r,a,_,_=analyse("spec_primary",dprim.mean_fiber_ra.values,dprim.mean_fiber_dec.values,dprim.z.values)
r2,a2,_,_=analyse("spec_all206",D.mean_fiber_ra.values,D.mean_fiber_dec.values,D.z.values)
pd.concat([r,r2],ignore_index=True).to_csv("work/muse_voidpz/spec_counts.csv",index=False)
pd.concat([a,a2],ignore_index=True).to_csv("work/muse_voidpz/spec_aperture_counts.csv",index=False)
# planted
mask=prim_sets["void_union"]; zl=slice_id(prim_sub.z_phot.values)
keep=~(mask&(zl==1)); m2=mask[keep]; l2=zl[keep]
cnt0=int((m2&(l2==1)).sum()); nvoid=int(m2.sum())
pf=np.zeros((500,3))
for p in range(500):
    zp=rng.permutation(l2); c=np.bincount(zp[m2&(zp>=0)],minlength=3).astype(float)
    pf[p]=c/max(int((m2&(zp>=0)).sum()),1)
realf=np.bincount(l2[m2&(l2>=0)],minlength=3).astype(float)/max(int((m2&(l2>=0)).sum()),1)
pv,med=perm_p(realf,pf)
pd.DataFrame([dict(test="planted_remove_all_void_slice_0.2-0.4",N_void_after=nvoid,N_void_slice1=cnt0,
    f_slice1=float(realf[1]),perm_med_slice1=float(med[1]),perm_p_slice1=float(pv[1]),
    pass_recovery=bool(cnt0==0))]).to_csv("work/muse_voidpz/planted.csv",index=False)
print("planted",cnt0,pv[1],flush=True)
# highlighted
rows=[]; regmask={}
for r in regions: regmask[r["region_id"]]=prim_sets["region_%d"%r["region_id"]]
def add_row(i,tag):
    rr=prim_sub.iloc[int(i)]; regs=[str(k) for k,v in regmask.items() if v[int(i)]]
    rows.append(dict(tag=tag,sid=int(rr.sid),ra=float(rr.ra),dec=float(rr.dec),m_f158=float(rr.m_f158),
        z_phot=float(rr.z_phot),ncol=int(rr.ncol),ncov_f158=float(rr.ncov_f158),
        single_visit=bool(rr.single_visit),is_outlier=bool(rr.is_outlier),regions=";".join(regs)))
vm=np.where(mask)[0]; order=vm[np.argsort(prim_sub.m_f158.values[vm])]
for i in order[:5]: add_row(i,"brightest_void_union_top5")
for rid,mm in regmask.items():
    ii=np.where(mm)[0]
    if len(ii): add_row(ii[int(np.argmin(prim_sub.m_f158.values[ii]))],"brightest_region_%d"%rid)
H=pd.DataFrame(rows).drop_duplicates(subset=["ra","dec"]).reset_index(drop=True)
H.insert(0,"hid",["VZ-%02d"%(i+1) for i in range(len(H))])
H.to_csv("work/muse_voidpz/highlighted.csv",index=False)
print(H.to_string(),flush=True)
# scale calibration from stated NMAD
NMAD=0.086; c_km=299792.458; H0=70.0; Om=0.3
zz=np.linspace(0,0.6,1201); Ez=np.sqrt(Om*(1+zz)**3+(1-Om)); integrand=c_km/(H0*Ez)
chi=np.concatenate([[0],np.cumsum(0.5*(integrand[1:]+integrand[:-1])*np.diff(zz))])
def chi_at(z): return float(np.interp(z,zz,chi))
dchidz=c_km/(H0*math.sqrt(Om*1.25**3+0.7)); sig=NMAD*dchidz
w02=chi_at(0.4)-chi_at(0.2); chi025=chi_at(0.25); trans=chi025*math.tan(math.radians(4/60))
tt=np.linspace(0.2,0.4,401)
ret=float(np.mean(0.5*(erf((0.4-tt)/(NMAD*math.sqrt(2)))-erf((0.2-tt)/(NMAD*math.sqrt(2))))))
cal=dict(NMAD=NMAD,z_ref=0.25,dchi_dz_Mpc=float(dchidz),sigma_chi_Mpc=float(sig),
         slice02_width_Mpc=float(w02),chi_z025_Mpc=float(chi025),
         transverse_R4arcmin_Mpc_at_z025=float(trans),gauss_retention_slice02=ret)
json.dump(cal,open("work/muse_voidpz/scale_calibration.json","w"),indent=1)
print(cal,flush=True); print("DONE 02",flush=True)
