import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
RAP=180.0
EDGES=np.arange(18.0,26.51,0.5)
CENTRES=0.5*(EDGES[:-1]+EDGES[1:])
clusters=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv")
def sep_as(ra,dec,cra,cdec):
    return np.hypot((ra-cra)*np.cos(np.radians(cdec)),dec-cdec)*3600.0
def grid_points(cra,cdec,r1,r2):
    pts=[]
    lim=int(np.ceil(r2/10.0))
    for ix in range(-lim,lim+1):
        for iy in range(-lim,lim+1):
            dx=ix*10.0; dy=iy*10.0; rr=np.hypot(dx,dy)
            if rr>=r1 and rr<=r2: pts.append((dx,dy))
    pts=np.array(pts)
    ra=cra+pts[:,0]/(3600.0*np.cos(np.radians(cdec))); dec=cdec+pts[:,1]/3600.0
    return ra,dec
def coverage(tree_merged,cosd,cra,cdec,r1,r2):
    ra,dec=grid_points(cra,cdec,r1,r2)
    q=np.column_stack([ra*cosd,dec])
    d,_=tree_merged.query(q,k=1)
    frac=float(np.mean(d<=30.0/3600.0))
    return frac,len(ra)
def counts_in(ra,dec,mag,c1,cra,cdec,r1,r2,rs_c1c):
    sel=(np.abs(ra-cra)*np.cos(np.radians(cdec))*3600.0<=r2+60)&(np.abs(dec-cdec)*3600.0<=r2+60)
    ra2,dec2,m2,c12=ra[sel],dec[sel],mag[sel],c1[sel]
    rr=np.hypot((ra2-cra)*np.cos(np.radians(cdec)),dec2-cdec)*3600.0
    inr=(rr>=r1)&(rr<r2) if r1>0 else (rr<r2)
    out={}
    h,_=np.histogram(m2[inr],bins=EDGES); out["ALL"]=h.astype(float)
    rs=inr&(np.abs(c12-rs_c1c)<=0.20)
    h2,_=np.histogram(m2[rs],bins=EDGES); out["RS"]=h2.astype(float)
    out["n_all"]=float(inr.sum()); out["n_rs"]=float(rs.sum())
    return out
def excess_and_sigma(ncl,ctrl_counts,areas_cl,areas_ctrl):
    act=float(np.sum(areas_ctrl)); acl=float(areas_cl)
    nct=np.sum(ctrl_counts)
    B=nct*(acl/act) if act>0 else np.nan
    E=ncl-B
    pois_var=((acl/act)**2)*nct if act>0 else np.nan
    scaled=np.array(ctrl_counts)* (acl/np.array(areas_ctrl)) if len(ctrl_counts)>0 else np.array([])
    scat_var=float(np.var(scaled,ddof=1)/len(scaled)) if len(scaled)>=2 else 0.0
    bg_var=max(pois_var,scat_var)
    sig=np.sqrt(max(ncl,0.0)+bg_var)
    return E,B,sig,pois_var,scat_var
def schechter_model(mlo,mhi,logA,mstar,alpha):
    mm=np.linspace(mlo,mhi,21)
    x=10**(-0.4*(mm-mstar))
    dens=(10**logA)*(x**(alpha+1.0))*np.exp(-x)
    return np.trapz(dens,mm)
def fit_schechter(mlo,mhi,E,sig):
    ok=np.isfinite(E)&np.isfinite(sig)&(sig>0)
    mlo,mhi,E,sig=mlo[ok],mhi[ok],E[ok],sig[ok]
    scale=max(np.sum(np.clip(E,0,None)),10.0)
    def resid(p):
        pred=np.array([schechter_model(a,b,p[0],p[1],p[2]) for a,b in zip(mlo,mhi)])
        return (pred-E)/sig
    best=None
    for ms0 in [21.0,22.5,24.0]:
        for al0 in [-1.3,-0.8]:
            try:
                sol=least_squares(resid,[np.log10(scale/6.0+1),ms0,al0],bounds=([-3,15.0,-3.0],[6,27.0,0.5]),max_nfev=300)
            except Exception:
                continue
            chi=float(np.sum(sol.fun**2))
            if best is None or chi<best[0]: best=(chi,sol.x)
    if best is None: return None
    chi,x=best; dof=max(len(E)-3,1)
    return dict(logA=float(x[0]),mstar=float(x[1]),alpha=float(x[2]),chi2=chi,dof=int(dof),at_bound=bool(abs(x[2]+3.0)<1e-3 or abs(x[2]-0.5)<1e-3 or abs(x[1]-15.0)<1e-3 or abs(x[1]-27.0)<1e-3))
lf_rows=[]; ann_rows=[]; ctrl_rows=[]; summ_rows=[]; comp_rows=[]
for prog in ["1049","1061","1062","1084"]:
    clus=clusters[clusters.prog.astype(str)==prog].copy()
    if len(clus)==0: continue
    samp=pd.read_parquet("work/muse_clusters/cat/sample2_"+prog+".parquet",columns=["ra","dec","m158","C1"])
    ra=samp.ra.values; dec=samp.dec.values; mag=samp.m158.values; c1=samp.C1.values
    merged=pd.read_parquet("work/muse_clusters/cat/merged_"+prog+".parquet",columns=["ra","dec","fl158"])
    merged=merged[(merged.fl158>0)&np.isfinite(merged.ra.values)&np.isfinite(merged.dec.values)]
    dec0=float(np.median(dec)); cosd=float(np.cos(np.radians(dec0)))
    tree=cKDTree(np.column_stack([merged.ra.values*cosd,merged.dec.values]))
    comp=None; comp_mag=None
    fpath="work/muse_faintcounts/results/inject_"+prog+".csv"
    if os.path.exists(fpath):
        inj=pd.read_csv(fpath); inj=inj[inj.kind=="gal"].sort_values("mag_true")
        comp_mag=inj.mag_true.values; comp=inj.frac.values
        for cm,cf in zip(comp_mag,comp): comp_rows.append(dict(prog=prog,mag_true=float(cm),completeness_faintcounts_gal=float(cf)))
    else:
        print("no faintcounts completeness for",prog,flush=True)
    def comp_at(m):
        if comp is None: return np.nan
        return float(np.interp(m,comp_mag,comp))
    all_centres=[(float(r.ra_used),float(r.dec_used)) for _,r in clusters.iterrows()]
    for _,cr in clus.iterrows():
        cid=str(cr.cluster_id); cra=float(cr.ra_used); cdec=float(cr.dec_used); c1c=float(cr.C1c)
        ccov,cnpt=coverage(tree,cosd,cra,cdec,0.0,RAP)
        cand_offsets=[("E",300.0,0.0),("W",-300.0,0.0),("N",0.0,300.0),("S",0.0,-300.0),("NE",300.0,300.0),("NW",-300.0,300.0),("SE",300.0,-300.0),("SW",-300.0,-300.0)]
        valid=[]
        for label,dx,dy in cand_offsets:
            if len(valid)>=4: break
            if label not in ("E","W","N","S") and len(valid)>=2: break
            ora=cra+dx/(3600.0*np.cos(np.radians(cdec))); odec=cdec+dy/3600.0
            ocov,_=coverage(tree,cosd,ora,odec,0.0,RAP)
            dmin=min(sep_as(np.array([ora]),np.array([odec]),np.array([a]),np.array([b]))[0] for a,b in all_centres)
            ok=(ocov>=0.80) and (dmin>RAP+60.0)
            ctrl_rows.append(dict(cluster_id=cid,prog=prog,label=label,ra=ora,dec=odec,coverage=ocov,dist_nearest_cluster_arcsec=float(dmin),valid=bool(ok)))
            if ok: valid.append((label,ora,odec,ocov))
        acl_cov=ccov*np.pi*RAP**2
        actrlard=np.pi*RAP**2
        ctrl_areas=[v[3]*actrlard for v in valid]
        cl_counts=counts_in(ra,dec,mag,c1,cra,cdec,0.0,RAP,c1c)
        ctrl_counts={"ALL":[],"RS":[]}
        for label,ora,odec,ocov in valid:
            oc=counts_in(ra,dec,mag,c1,ora,odec,0.0,RAP,c1c)
            ctrl_counts["ALL"].append(oc["ALL"]); ctrl_counts["RS"].append(oc["RS"])
        measured=(ccov>=0.80 and len(valid)>=2)
        for sample in ["RS","ALL"]:
            if len(valid)>=1:
                carr=np.array(ctrl_counts[sample])
                for ib in range(len(CENTRES)):
                    E,B,sig,pv,sv=excess_and_sigma(cl_counts[sample][ib],carr[:,ib],acl_cov,ctrl_areas)
                    ctot=float(np.sum(carr[:,ib])); cval=comp_at(CENTRES[ib])
                    prim=bool(measured and ctot>=20 and (np.isnan(cval) or cval>=0.50))
                    lf_rows.append(dict(cluster_id=cid,prog=prog,name=cr["name"],z=cr.z,sample=sample,mag_lo=float(EDGES[ib]),mag_hi=float(EDGES[ib+1]),mag_centre=float(CENTRES[ib]),n_cluster=float(cl_counts[sample][ib]),n_ctrl_total=ctot,n_ctrl_valid=len(valid),background=B,excess=E,sigma=sig,sigma_pois_bg=float(np.sqrt(pv)) if np.isfinite(pv) else np.nan,sigma_scat_bg=float(np.sqrt(sv)),completeness_faintcounts=cval,primary=prim,coverage=ccov,C1c=c1c,measured=bool(measured)))
            else:
                for ib in range(len(CENTRES)):
                    lf_rows.append(dict(cluster_id=cid,prog=prog,name=cr["name"],z=cr.z,sample=sample,mag_lo=float(EDGES[ib]),mag_hi=float(EDGES[ib+1]),mag_centre=float(CENTRES[ib]),n_cluster=float(cl_counts[sample][ib]),n_ctrl_total=0,n_ctrl_valid=0,background=np.nan,excess=np.nan,sigma=np.nan,sigma_pois_bg=np.nan,sigma_scat_bg=np.nan,completeness_faintcounts=comp_at(CENTRES[ib]),primary=False,coverage=ccov,C1c=c1c,measured=False))
        annuli=[(0.0,60.0),(60.0,120.0),(120.0,180.0),(180.0,300.0)]
        if cid=="Abell3128": annuli.append((300.0,450.0))
        for r1,r2 in annuli:
            acov,_=coverage(tree,cosd,cra,cdec,r1,r2)
            aarea=np.pi*(r2**2-r1**2); acl=acov*aarea
            cc=counts_in(ra,dec,mag,c1,cra,cdec,r1,r2,c1c)
            row=dict(cluster_id=cid,prog=prog,r_lo=r1,r_hi=r2,coverage=acov,n_ctrl_valid=len(valid))
            for sample in ["RS","ALL"]:
                if len(valid)>=1:
                    carrA=[]; areasA=[]
                    for label,ora,odec,ocov in valid:
                        oc=counts_in(ra,dec,mag,c1,ora,odec,r1,r2,c1c)
                        oacov,_=coverage(tree,cosd,ora,odec,r1,r2)
                        carrA.append(oc[sample]); areasA.append(oacov*aarea)
                    # integrated over all mag bins stored per bin then summed: use total counts
                    ncl_tot=float(cc[sample].sum())
                    ctot_vec=np.array([float(np.sum(x)) for x in carrA])
                    E,B,sig,pv,sv=excess_and_sigma(ncl_tot,ctot_vec,acl,areasA)
                    row[sample+"_n"]=ncl_tot; row[sample+"_bg"]=B; row[sample+"_excess"]=E; row[sample+"_sigma"]=sig
                else:
                    row[sample+"_n"]=float(cc[sample].sum()); row[sample+"_bg"]=np.nan; row[sample+"_excess"]=np.nan; row[sample+"_sigma"]=np.nan
            ann_rows.append(row)
        srow=dict(cluster_id=cid,prog=prog,name=cr["name"],z=cr.z,DM=cr.DM,C1c=c1c,coverage=ccov,n_ctrl_valid=len(valid),ctrl_labels=",".join([v[0] for v in valid]),measured=bool(measured),n_rs_aperture=float(cl_counts["RS"].sum()),n_all_aperture=float(cl_counts["ALL"].sum()))
        for sample in ["RS","ALL"]:
            sel=[r for r in lf_rows if r["cluster_id"]==cid and r["sample"]==sample and r["primary"]]
            if sel:
                Etot=sum(r["excess"] for r in sel); Vtot=sum(r["sigma"]**2 for r in sel)
                srow[sample+"_primary_excess"]=float(Etot); srow[sample+"_primary_sigma"]=float(np.sqrt(Vtot)); srow[sample+"_primary_significance"]=float(Etot/np.sqrt(Vtot))
                srow[sample+"_n_primary_bins"]=len(sel); srow[sample+"_n_positive"]=int(sum(1 for r in sel if r["excess"]>0))
            else:
                srow[sample+"_primary_excess"]=np.nan; srow[sample+"_primary_sigma"]=np.nan; srow[sample+"_primary_significance"]=np.nan; srow[sample+"_n_primary_bins"]=0; srow[sample+"_n_positive"]=0
        sch="NOT_CONSTRAINED"; mstar=np.nan; alpha=np.nan; logA=np.nan; chi2=np.nan; dof=np.nan; atb=np.nan
        sel=[r for r in lf_rows if r["cluster_id"]==cid and r["sample"]=="RS" and r["primary"]]
        sig_tot=srow.get("RS_primary_significance",np.nan)
        if measured and pd.notna(sig_tot) and sig_tot>=5.0 and srow.get("RS_n_positive",0)>=5 and len(sel)>=5:
            fit=fit_schechter(np.array([r["mag_lo"] for r in sel]),np.array([r["mag_hi"] for r in sel]),np.array([r["excess"] for r in sel]),np.array([r["sigma"] for r in sel]))
            if fit is not None:
                sch="FIT"; mstar=fit["mstar"]; alpha=fit["alpha"]; logA=fit["logA"]; chi2=fit["chi2"]; dof=fit["dof"]; atb=fit["at_bound"]
                if fit["at_bound"] or chi2/max(dof,1)>3.0: sch="FIT_UNCONSTRAINED"
        srow.update(dict(schechter_RS=sch,mstar_app=mstar,alpha=alpha,logA=logA,chi2=chi2,dof=dof,at_bound=atb))
        if pd.notna(cr.z) and pd.notna(mstar): srow["Mstar_noK"]=float(mstar-float(cr.DM))
        else: srow["Mstar_noK"]=np.nan
        summ_rows.append(srow)
        print(cid,"cov",round(ccov,3),"nctrl",len(valid),[v[0] for v in valid],"RSsig",srow.get("RS_primary_significance"),"sch",sch,flush=True)
pd.DataFrame(lf_rows).to_csv("work/muse_clusterLF/results/lf_bins.csv",index=False)
pd.DataFrame(ann_rows).to_csv("work/muse_clusterLF/results/annuli.csv",index=False)
pd.DataFrame(ctrl_rows).to_csv("work/muse_clusterLF/results/controls.csv",index=False)
pd.DataFrame(summ_rows).to_csv("work/muse_clusterLF/results/cluster_summary.csv",index=False)
pd.DataFrame(comp_rows).to_csv("work/muse_clusterLF/results/completeness_used.csv",index=False)
print("DONE rows",len(lf_rows),len(summ_rows),flush=True)
