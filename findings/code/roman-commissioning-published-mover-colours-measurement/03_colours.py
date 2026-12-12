import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, json, math, itertools
OUT="work/muse_kbocolors"
M=pd.read_csv(OUT+"/measurements.csv")
M=M[M.match_ok==1].copy()
# proper units sanity: same date 2026-12-08 CT1 vs MOV-1049-A matched positions
def sepdeg(a,b):
    return math.degrees(math.acos(max(-1,min(1,math.sin(math.radians(a[1]))*math.sin(math.radians(b[1]))+math.cos(math.radians(a[1]))*math.cos(math.radians(b[1]))*math.cos(math.radians(a[0]-b[0]))))))
units=None
try:
    sub=M[(M.object.isin(["CT1","MOV-1049-A"]))&(M.mjd>61380)&(M.mjd<61384)]
    c1=sub[sub.object=="CT1"].iloc[0]; a1=sub[sub.object=="MOV-1049-A"].iloc[0]
    units=sepdeg((c1.ra_psf,c1.dec_psf),(a1.ra_psf,a1.dec_psf))
except Exception as e: units=str(e)
print("units CT1 vs MOV-1049-A 2026-12-08 sep deg =",units,"(expect ~0.137)")
FLUXES=[("aper04","aper04_flux","aper04_flux_err"),("aper08","aper08_flux","aper08_flux_err"),("psf","psf_flux","psf_flux_err")]
def wmean(g,fc,ec):
    f=g[fc].values.astype(float); e=g[ec].values.astype(float)
    ok=np.isfinite(f)&np.isfinite(e)&(e>0)
    f=f[ok]; e=e[ok]
    if len(f)==0: return (np.nan,np.nan,0,np.nan,0)
    w=1.0/e**2; mu=float(np.sum(w*f)/np.sum(w)); formal=float(math.sqrt(1.0/np.sum(w)))
    chi2=float(np.sum(((f-mu)/e)**2)); dof=int(len(f)-1)
    err=formal*math.sqrt(max(1.0,chi2/dof)) if dof>=1 and len(f)>=3 else formal
    return (mu,err,int(len(f)),chi2,dof)
rows=[]
for (tier,obj,visit,filt),g in M.groupby(["tier","object","visit","filt"]):
    if filt=="f213":
        rows.append(dict(tier=tier,object=obj,visit=visit,filt=filt,n=int(len(g)),note="f213_excluded_primary")); continue
    r=dict(tier=tier,object=obj,visit=visit,filt=filt,n=int(len(g)),rate_arcsec_h=float(g.rate_arcsec_h.iloc[0]),class_label=g.class_label.iloc[0],mjd_min=float(g.mjd.min()),mjd_max=float(g.mjd.max()))
    for nm,fc,ec in FLUXES:
        mu,err,nn,chi2,dof=wmean(g,fc,ec)
        r[nm+"_flux"]=mu; r[nm+"_err"]=err; r[nm+"_n"]=nn; r[nm+"_chi2"]=chi2; r[nm+"_dof"]=dof
        r[nm+"_sn"]=mu/err if err and np.isfinite(err) and err>0 else np.nan
    rows.append(r)
F=pd.DataFrame(rows); F.to_csv(OUT+"/per_filter_means.csv",index=False)
print("per-filter rows",len(F),"filters",sorted(F.filt.unique().tolist()))
print(F.groupby("filt").size())
# colours per visit
def colour_row(fa,fb,i,j,pairkind):
    out={}
    for nm,_,_ in FLUXES:
        Fa=getattr(fa,nm+"_flux"); Fb=getattr(fb,nm+"_flux"); ea=getattr(fa,nm+"_err"); eb=getattr(fb,nm+"_err")
        if not (np.isfinite(Fa) and np.isfinite(Fb) and Fa>0 and Fb>0 and getattr(fa,nm+"_sn",0)>=3 and getattr(fb,nm+"_sn",0)>=3):
            out[nm+"_colour"]=np.nan; out[nm+"_colour_err"]=np.nan; continue
        out[nm+"_colour"]=float(-2.5*math.log10(Fa/Fb))
        out[nm+"_colour_err"]=float((2.5/math.log(10))*math.sqrt((ea/Fa)**2+(eb/Fb)**2))
    return out
ADJ=[("f062","f087"),("f087","f106"),("f106","f129"),("f129","f158"),("f158","f184")]
crows=[]
for (tier,obj,visit),g in F[F.filt!="f213"].groupby(["tier","object","visit"]):
    fd={r.filt:r for r in g.itertuples()}
    fl=sorted(fd.keys())
    for a,b in itertools.combinations(fl,2):
        kind="headline" if set([a,b])=={"f062","f158"} else ("adjacent" if (a,b) in ADJ else "secondary")
        d=dict(tier=tier,object=obj,visit=visit,filt_a=a,filt_b=b,pairkind=kind,class_label=g.class_label.iloc[0],rate_arcsec_h=float(g.rate_arcsec_h.iloc[0]))
        d.update(colour_row(fd[a],fd[b],a,b,kind)); crows.append(d)
C=pd.DataFrame(crows); C.to_csv(OUT+"/colours_per_visit.csv",index=False)
print("colour rows",len(C)); print(C.groupby(["tier","pairkind"]).size())
# per-object pooled (per pair, aper04)
prows=[]
for (tier,obj,a,b),g in C.groupby(["tier","object","filt_a","filt_b"]):
    gg=g[np.isfinite(g.aper04_colour)]
    if len(gg)==0: continue
    w=1.0/gg.aper04_colour_err.values**2; mu=float(np.sum(w*gg.aper04_colour.values)/np.sum(w)); err=float(math.sqrt(1.0/np.sum(w)))
    chi2=float(np.sum(((gg.aper04_colour.values-mu)/gg.aper04_colour_err.values)**2)) if len(gg)>1 else 0.0
    if len(gg)>=3 and chi2>0: err*=math.sqrt(max(1.0,chi2/(len(gg)-1)))
    prow=dict(tier=tier,object=obj,filt_a=a,filt_b=b,pairkind=gg.pairkind.iloc[0],class_label=gg.class_label.iloc[0],n_visits=int(len(gg)),aper04_colour=mu,aper04_colour_err=err)
    for nm in ("aper08","psf"):
        col=nm+"_colour"; ecol=nm+"_colour_err"; gg2=g[np.isfinite(g[col])]
        if len(gg2):
            w2=1.0/gg2[ecol].values**2; prow[col]=float(np.sum(w2*gg2[col].values)/np.sum(w2)); prow[ecol]=float(math.sqrt(1.0/np.sum(w2)))
        else: prow[col]=np.nan; prow[ecol]=np.nan
    prows.append(prow)
P=pd.DataFrame(prows); P.to_csv(OUT+"/colours_per_object.csv",index=False)
print("per-object colour rows",len(P))
print(P[P.pairkind=="headline"][["tier","object","filt_a","filt_b","aper04_colour","aper04_colour_err","aper08_colour","psf_colour"]].to_string(index=False))
json.dump(dict(units_sep_deg_same_date=units,n_match=int(len(M))),open(OUT+"/colours_meta.json","w"),indent=1)
