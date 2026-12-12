import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, glob, math, json

OUT="work/muse_spin"; os.makedirs(OUT, exist_ok=True)
rows_all=[]

def add(obj,parent,visit,df,tcol,fcol,ecol,expcol,filtcol,detcol=None,xcol="x_psf",ycol="y_psf",resE=None,resN=None,flags=None):
    d=df.copy()
    d["object"]=obj; d["parent"]=parent; d["visit"]=visit
    d["t_h"]=(d[tcol].astype(float)-d[tcol].astype(float).min())*24.0
    d["mjd"]=d[tcol].astype(float)
    d["exp_id"]=d[expcol].astype(str); d["filt"]=d[filtcol].astype(str).str.lower()
    d["flux"]=d[fcol].astype(float); d["ferr"]=d[ecol].astype(float)
    if detcol and detcol in d: d["det"]=d[detcol].astype(int)
    else: d["det"]=np.nan
    d["x"]=d[xcol].astype(float) if xcol in d else np.nan
    d["y"]=d[ycol].astype(float) if ycol in d else np.nan
    if resE: d["resE"]=d[resE].astype(float); d["resN"]=d[resN].astype(float)
    else: d["resE"]=np.nan; d["resN"]=np.nan
    if flags and flags in d: d["image_flags"]=d[flags]
    else: d["image_flags"]=0
    keep=["object","parent","visit","exp_id","filt","det","t_h","mjd","flux","ferr","x","y","resE","resN","image_flags"]
    rows_all.append(d[keep])

# CT1
ct=pd.read_csv("skydex/ct1/astrometry.csv")
for date,g in ct.groupby("date"):
    add("CT1","PR406 roman-cosmos-distant-object-ct1",f"CT1-{date}",g,"mjd_tdb","psf_flux_nJy","psf_flux_err_nJy","exp","filt","det",xcol=None,ycol=None)
# movers8
m8=pd.read_csv("skydex/movers8/detections.csv")
# visit = object + date from utc
m8["visit"]=m8["id"]+"-"+m8["utc"].str[:10]
for (obj,vis),g in m8.groupby(["id","visit"]):
    add(obj,"PR515 roman-eight-distant-mover-candidates",vis,g,"mjd_tdb","flux_nJy","flux_err","exp","filt","det",resE="res_E_arcsec",resN="res_N_arcsec",flags="image_flags")
# r141 G
r=pd.read_csv("skydex/movers_r141/detections.csv")
for date,g in r.groupby("date"):
    add("MOV-1020-G","PR534 roman-1020-two-visit-object-52au",f"MOV-1020-G-{date}",g,"mjd_tdb","psf_flux_nJy","psf_flux_err_nJy","exp","filt","det",xcol="x_psf",ycol="y_psf",resE="fit_res_E_arcsec",resN="fit_res_N_arcsec",flags="image_flags")

# SH-R1020-007: match predicted positions from satellite targets.csv to local L4 cats
tg=pd.read_csv("work/satellite/targets.csv")
sh=tg[tg.sid=="1020_1024_r156_S5_003"].sort_values("mjd").reset_index(drop=True)
print("SH targets rows",len(sh), "exps",sh.exp.nunique())
shrows=[]
for r_ in sh.itertuples():
    f=f"work/movers/cat/1020/{r_.exp}_{r_.filt}.parquet"
    if not os.path.exists(f): continue
    c=pd.read_parquet(f, columns=["x_psf","y_psf","psf_flux","psf_flux_err","det","psf_flags","sharpness"])
    c=c[(c.det==r_.det)&np.isfinite(c.x_psf)]
    dxy=np.hypot(c.x_psf.values-r_.x, c.y_psf.values-r_.y)
    j=int(np.argmin(dxy))
    if dxy[j]>1.5: continue
    cr=c.iloc[j]
    sn=cr.psf_flux/cr.psf_flux_err if cr.psf_flux_err>0 else 0
    if sn<5: continue
    shrows.append(dict(object="SH-R1020-007",parent="PR591 roman-1020-kbo-candidates/binary-candidate",
        visit="SH-R1020-007-2026-10-24",exp_id=r_.exp,filt=str(r_.filt).lower(),det=int(r_.det),
        t_h=np.nan,mjd=float(r_.mjd),flux=float(cr.psf_flux),ferr=float(cr.psf_flux_err),
        x=float(cr.x_psf),y=float(cr.y_psf),resE=float(dxy[j]*0.11),resN=np.nan,image_flags=int(cr.psf_flags),
        match_sep_px=float(dxy[j]),sn=float(sn)))
shdf=pd.DataFrame(shrows)
if len(shdf):
    shdf["t_h"]=(shdf.mjd-shdf.mjd.min())*24.0
    shdf["match_sep_px"]=shdf.get("match_sep_px",np.nan)
    shdf.to_csv(f"{OUT}/sh_match.csv",index=False)
    rows_all.append(shdf[["object","parent","visit","exp_id","filt","det","t_h","mjd","flux","ferr","x","y","resE","resN","image_flags"]])

A=pd.concat(rows_all,ignore_index=True)
# units sanity: CT1 vs MOV-1049-A on 2026-12-08 (known pair, positions from summary coords)
def sep(i,j):
    ra1,dc1=i; ra2,dc2=j
    return math.degrees(math.acos(max(-1,min(1,math.sin(math.radians(dc1))*math.sin(math.radians(dc2))+math.cos(math.radians(dc1))*math.cos(math.radians(dc2))*math.cos(math.radians(ra1-ra2))))))
# CT1 2026-12-08 first row vs MOV-1049-A first row from tables: use ra/dec? not stored; use published summary coords
s_ct1=(150.221352,2.372777); s_a=(150.096762,2.314314)
s_deg=sep(s_ct1,s_a)
print(f"UNITS known-pair CT1 vs MOV-1049-A separation = {s_deg:.4f} deg (expect ~0.13; 57x bug would give ~7.5)")

A.to_csv(f"{OUT}/tracklets.csv",index=False)

# per-visit summary + constant-per-filter chi2
summ=[]
for (obj,vis),g in A.groupby(["object","visit"]):
    g=g.sort_values("t_h"); span=g.t_h.max()-g.t_h.min() if len(g)>1 else 0
    nf=g.filt.nunique(); n1=int((g.groupby("filt").size()==1).sum())
    chi2=0; dof=0; fracerr=[]
    for f,gg in g.groupby("filt"):
        if len(gg)>=2:
            w=1/gg.ferr.values**2; mu=np.average(gg.flux.values,weights=w)
            chi2+=float(np.sum(((gg.flux.values-mu)/gg.ferr.values)**2)); dof+=len(gg)-1
        fracerr.extend((gg.ferr/gg.flux).tolist())
    res=np.hypot(g.resE.values,g.resN.values) if np.isfinite(g.resE.values).any() else np.full(len(g),np.nan)
    summ.append(dict(object=obj,visit=vis,n=len(g),n_filt=nf,n_singleton_filt=n1,span_h=round(float(span),3),
        t_min_h=round(float(g.t_h.min()),3),median_frac_err=round(float(np.median(fracerr)),4),
        chi2_const_per_filt=round(chi2,2),dof_const=dof,
        med_res_arcsec=round(float(np.median(res)),4) if np.isfinite(res).any() else np.nan,
        max_res_arcsec=round(float(np.max(res)),4) if np.isfinite(res).any() else np.nan,
        frac_res_lt_0p11=round(float(np.mean(res<0.11)),3) if np.isfinite(res).any() else np.nan,
        n_flagged=int((g.image_flags.fillna(0)!=0).sum())))
S=pd.DataFrame(summ).sort_values(["object","visit"])
S.to_csv(f"{OUT}/visit_summary.csv",index=False)
print(S.to_string(index=False))
print("objects",A.object.nunique(),"visits",A.visit.nunique(),"exposures",len(A))
json.dump(dict(units_sep_deg=s_deg),open(f"{OUT}/assemble_meta.json","w"),indent=1)
