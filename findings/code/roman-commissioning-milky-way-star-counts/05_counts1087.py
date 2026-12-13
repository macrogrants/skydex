import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# 1087 counts: per-exposure loop over all 988 F146 catalogues (read-only
# work/pm/kepler1087/roman/), coverage-weighted density (RULES v1).
# Footprint denominator: sum of per-exposure-detector polygon areas from
# work/pm/kepler1087/footprint_det.csv (shoelace, cos(dec) scaling).
TH=json.load(open("work/muse_starcounts/thresholds.json")); THR=TH["thr1087"]
F=pd.read_csv("work/pm/kepler1087/footprint_det.csv")
def poly_area(ra,dec):
    decm=np.radians(np.mean(dec)); x=np.asarray(ra)*np.cos(decm); y=np.asarray(dec)
    return 0.5*abs(np.dot(x,np.roll(y,-1))-np.dot(np.roll(x,-1),y))
areas=[]
for r in F.itertuples():
    areas.append(poly_area([r.ra1,r.ra2,r.ra3,r.ra4],[r.dec1,r.dec2,r.dec3,r.dec4]))
F["area"]=areas; Aexp=F.groupby("exp").area.sum()
print("footprint rows",len(F),"exposures",len(Aexp),"sum_area_deg2",float(Aexp.sum()),"mean per exp",float(Aexp.mean()),flush=True)
medra=float(F[["ra1","ra2","ra3","ra4"]].values.mean()); meddec=float(F[["dec1","dec2","dec3","dec4"]].values.mean())
edges=np.arange(17.5,27.01,0.5); nb=len(edges)-1
Nq=np.zeros(nb,int); Ns=np.zeros(nb,int); Ng=np.zeros(nb,int); NextF=np.zeros(nb,int); Nstar_extF=np.zeros(nb,int)
files=sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))
print("files",len(files),flush=True)
cols=["ra_psf","dec_psf","fwhm","psf_flux","psf_flux_err","is_extended","psf_flags"]
used_area=0.0; used=0
for i,f in enumerate(files):
    exp=os.path.basename(f).replace("_f146.parquet","")
    if exp not in Aexp.index: print("no footprint",exp,flush=True); continue
    used_area+=float(Aexp.loc[exp]); used+=1
    d=pd.read_parquet(f,columns=cols)
    m=np.full(len(d),np.nan); okf=np.isfinite(d.psf_flux.values)&(d.psf_flux.values>0)
    m[okf]=31.4-2.5*np.log10(d.psf_flux.values[okf])
    sn=np.where(np.isfinite(d.psf_flux_err.values)&(d.psf_flux_err.values>0),d.psf_flux.values/np.where(d.psf_flux_err.values>0,d.psf_flux_err.values,np.nan),np.nan)
    q=np.isfinite(m)&np.isfinite(sn)&(sn>=5)&(m>=17)&(m<=27.5)&(d.psf_flags.values==0)&np.isfinite(d.ra_psf.values)&np.isfinite(d.fwhm.values)
    fw=d.fwhm.values; ext=d.is_extended.values.astype(bool)
    star=q&(fw<THR); gal=q&(fw>=THR)
    idx=np.digitize(m,edges)-1; valid=(idx>=0)&(idx<nb)
    for arr,mask in [(Nq,q),(Ns,star),(Ng,gal),(NextF,q&(~ext)),(Nstar_extF,star&(~ext))]:
        sel=mask&valid; np.add.at(arr,idx[sel],1)
    if (i+1)%100==0: print("done",i+1,"used_area",round(used_area,1),flush=True)
    del d
print("exposures used",used,"sum footprint area",used_area,flush=True)
A=float(used_area)
inj=pd.read_csv("work/muse_starcounts/results/inject_1087.csv")
def fr(kind,cut,c):
    r=inj[(inj.kind==kind)&(inj.cut==cut)&(np.isclose(inj.mag_true,c))]
    return (float(r.frac.iloc[0]),float(r.frac_err.iloc[0])) if len(r) else (np.nan,np.nan)
def solve_counts(Ns_,Ng_,Css,Lgs,Lsg,Cgg):
    M=np.array([[Css,Lgs],[Lsg,Cgg]],float); det=np.linalg.det(M)
    if not np.isfinite(det) or det==0: return np.nan,np.nan,det,None
    inv=np.linalg.inv(M); t=inv@np.array([Ns_,Ng_],float); return float(t[0]),float(t[1]),float(det),inv
rows=[]
for j in range(nb):
    lo,hi=edges[j],edges[j+1]; c=0.5*(lo+hi); ns=int(Ns[j]); ng=int(Ng[j]); nq=int(Nq[j])
    Css,eCss=fr("star","star",c); Lsg,eLsg=fr("star","gal",c); Lgs,eLgs=fr("gal","star",c); Cgg,eCgg=fr("gal","gal",c)
    Ts,Tg,det,inv=solve_counts(ns,ng,Css,Lgs,Lsg,Cgg)
    dens_corr=Ts/(A*0.5) if np.isfinite(Ts) else np.nan; dens_raw=ns/(A*0.5)
    dens_nosub=ns/(Css*A*0.5) if Css and np.isfinite(Css) and Css>0 else np.nan
    if inv is not None and np.isfinite(det):
        var_pois=(inv[0,0]**2)*max(ns,1)+(inv[0,1]**2)*max(ng,1)
        def Ts_of(css,cgg):
            t,_,_,_=solve_counts(ns,ng,css,Lgs,Lsg,cgg); return t
        dCss=(Ts_of(Css+eCss,Cgg)-Ts_of(max(Css-eCss,1e-6),Cgg))/2 if np.isfinite(eCss) else 0.0
        dCgg=(Ts_of(Css,Cgg+eCgg)-Ts_of(Css,max(Cgg-eCgg,1e-6)))/2 if np.isfinite(eCgg) else 0.0
        var_comp=(dCss*(eCss if np.isfinite(eCss) else 0))**2+(dCgg*(eCgg if np.isfinite(eCgg) else 0))**2
        err_tot=float(np.sqrt(max(var_pois,0)+max(var_comp,0))/(A*0.5)); err_pois=float(np.sqrt(max(var_pois,0))/(A*0.5))
    else: err_tot=err_pois=np.nan
    reliable=bool(np.isfinite(Css) and Css>=0.30 and np.isfinite(Lgs) and Lgs<=0.20 and ns>=20 and np.isfinite(det) and det>0.05 and np.isfinite(Ts) and Ts>0)
    rows.append(dict(prog="1087",band="F146",mag_lo=float(lo),mag_hi=float(hi),mag_c=float(c),area_deg2=A,
        area_src=f"sum per-exposure footprint areas, {used} exposures (coverage-weighted denominator)",
        med_ra=medra,med_dec=meddec,n_quality=nq,n_star_raw=ns,n_gal_raw=ng,n_neither=0,
        frac_extlt05_in_star=float(Nstar_extF[j]/ns) if ns else np.nan,
        Css=Css,Css_err=eCss,Lgs=Lgs,Lgs_err=eLgs,Lsg=Lsg,Lsg_err=eLsg,Cgg=Cgg,Cgg_err=eCgg,det=det,
        N_star_true=Ts,N_gal_true=Tg,dens_raw_perdeg2_permag=dens_raw,dens_corr_perdeg2_permag=dens_corr,
        dens_corr_nosub=dens_nosub,err_tot=err_tot,err_pois=err_pois,
        err_contam_sys=float(abs(dens_corr-dens_nosub)) if np.isfinite(dens_corr) and np.isfinite(dens_nosub) else np.nan,
        reliable=reliable,union_area_deg2=145.5,mean_multiplicity=float(A/145.5)))
    print(c,ns,ng,"Css",Css,"Lgs",Lgs,"rel",reliable,flush=True)
pd.DataFrame(rows).to_csv("work/muse_starcounts/results/counts_1087.csv",index=False)
pd.DataFrame([dict(n_exposures_used=used,sum_footprint_area_deg2=A,mean_per_exposure_deg2=A/max(used,1),
    union_once_deg2=145.5,union_twice_deg2=98.7,mean_multiplicity=A/145.5)]).to_csv("work/muse_starcounts/results/area_1087.csv",index=False)
print("saved 1087 counts",flush=True)
