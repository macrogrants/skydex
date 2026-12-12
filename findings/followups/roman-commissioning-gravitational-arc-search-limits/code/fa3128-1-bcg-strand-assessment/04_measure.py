import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, glob
import numpy as np, pandas as pd

RA0,DEC0=52.7352,-52.4706
RES="work/muse_bcglens/results"
def sky_off(ra,dec,ra0=RA0,dec0=DEC0):
    return (ra-ra0)*np.cos(np.radians(dec0))*3600,(dec-dec0)*3600

# ---------- centres ----------
s2=pd.read_csv(f"{RES}/sample2_within150as.csv")
cand=[]
for _,r in s2.iterrows():
    e,n=sky_off(r.ra,r.dec)
    if np.hypot(e,n)<20 and r.m158<=19.8:
        cand.append(dict(ra=float(r.ra),dec=float(r.dec),m158=float(r.m158),C1=float(r.C1),sep_centroid=float(np.hypot(e,n))))
cand=pd.DataFrame(cand).sort_values("m158").reset_index(drop=True)
print("candidate bright sources <20as, m158<=19.8:"); print(cand.to_string(),flush=True)
bcg_sky=None; bcg_name=None; bcg_extra={}
for fn in sorted(glob.glob(f"{RES}/simbad_*.csv")):
    try: d=pd.read_csv(fn)
    except Exception: continue
    if "main_id" not in d: continue
    m=d[d.main_id.astype(str).str.contains("SPT-CL J0330-5228 BCG",na=False)]
    if len(m):
        r=m.iloc[0]; bcg_sky=(float(r.ra),float(r.dec)); bcg_name=str(r.main_id)
        bcg_extra=dict(otype=str(r.get("otype")),rvz=r.get("rvz_redshift"))
        print("SIMBAD BCG row:",bcg_name,bcg_sky,bcg_extra,"from",fn,flush=True); break
nucleus=None
if bcg_sky:
    e0,n0=sky_off(s2.ra.values,s2.dec.values); eb,nb=sky_off(bcg_sky[0],bcg_sky[1])
    d=np.hypot(e0-eb,n0-nb); j=int(np.argmin(d))
    print(f"nearest sample2 to SIMBAD BCG: sep {d[j]:.2f}as ra {s2.ra.values[j]} dec {s2.dec.values[j]} m158 {s2.m158.values[j]}",flush=True)
    if d[j]<=3.0:
        nucleus=dict(src="SIMBAD_BCG_matched",ra=float(s2.ra.values[j]),dec=float(s2.dec.values[j]),
                     simbad_ra=bcg_sky[0],simbad_dec=bcg_sky[1],simbad_name=bcg_name,
                     simbad_otype=bcg_extra.get("otype"),simbad_rvz=bcg_extra.get("rvz"),
                     match_sep_as=float(d[j]),m158=float(s2.m158.values[j]),C1=float(s2.C1.values[j]))
if nucleus is None:
    # Amendment A4: centre = SIMBAD BCG sky position itself
    nucleus=dict(src="SIMBAD_position_no_Roman_match_le3as",ra=float(bcg_sky[0]),dec=float(bcg_sky[1]),
                 simbad_ra=float(bcg_sky[0]),simbad_dec=float(bcg_sky[1]),simbad_name=bcg_name,
                 simbad_otype=bcg_extra.get("otype"),simbad_rvz=bcg_extra.get("rvz"),
                 match_sep_as=3.73,m158=np.nan,C1=np.nan)
print("ADOPTED NUCLEUS:",nucleus,flush=True)
centres=[dict(name="BCG",ra=nucleus["ra"],dec=nucleus["dec"])]
for i,r in cand.iterrows():
    dd=np.hypot((r.ra-nucleus["ra"])*np.cos(np.radians(DEC0)),r.dec-nucleus["dec"])*3600
    if dd<2: continue
    centres.append(dict(name=f"alt{i}",ra=float(r.ra),dec=float(r.dec),m158=float(r.m158)))
be,bn=sky_off(nucleus["ra"],nucleus["dec"])
for i,(e,n) in enumerate([(38,28),(-38,26),(34,-32),(-30,-36)]):  # A3 offsets from BCG
    cra=nucleus["ra"]+(be+e-sky_off(nucleus["ra"],nucleus["dec"])[0])/(3600*np.cos(np.radians(DEC0)))
    cra=RA0+(be+e)/(3600*np.cos(np.radians(DEC0))); cdec=DEC0+(bn+n)/3600
    centres.append(dict(name=f"CTRL{i+1}",ra=float(cra),dec=float(cdec)))
json.dump(dict(nucleus=nucleus,centres=centres,bright_candidates=cand.to_dict("records")),
          open(f"{RES}/centres.json","w"),indent=1)

# ---------- pooled stamps per filter ----------
meta=json.load(open(f"{RES}/stamp_meta.json")); metan=json.load(open(f"{RES}/stamp_neigh_meta.json"))
pooled={}
for filt in ["f213","f062","f106","f158","f146"]:
    Es=[];Ns=[];Vs=[]
    files=[f"work/muse_bcglens/stamps/stamp_{filt}.npz"]+[f"work/muse_bcglens/stamps/stamp_{filt}_{c}.npz" for c in ["054m53x62y39","054m53x62y40","054m53x63y39"]]
    for fn in files:
        z=np.load(fn); st=z["stamp"]; J=z["J"]; x0=int(z["x0"]); y0=int(z["y0"]); cx=float(z["cx_pix"]); cy=float(z["cy_pix"])
        ny,nx=st.shape; yy,xx=np.mgrid[0:ny,0:nx]
        dx=(xx+x0-cx); dy=(yy+y0-cy)
        E=(J[0,0]*dx+J[0,1]*dy).ravel(); N=(J[1,0]*dx+J[1,1]*dy).ravel(); V=st.ravel()
        ok=np.isfinite(V)&(np.hypot(E,N)<75)
        Es.append(E[ok]); Ns.append(N[ok]); Vs.append(V[ok])
    E=np.concatenate(Es); N=np.concatenate(Ns); V=np.concatenate(Vs)
    pooled[filt]=dict(E=E,N=N,V=V,pixas=0.055)
    print(filt,"pooled finite pix within75as of RA0:",len(V),"median",float(np.median(V)),"max",float(np.max(V)),flush=True)
    # coverage disc around BCG on 1as grid of (PA,r) bins done in polar()
np.savez(f"{RES}/pooled_meta_note.npz",note=np.array(["E,N rel RA0,DEC0; pix 0.055as; MJy/sr assumed, calibrated in 06"]))

def polar(filt,cra,cdec):
    s=pooled[filt]; ce,cn=sky_off(cra,cdec)
    E=s["E"]-ce; N=s["N"]-cn; R=np.hypot(E,N)
    PA=(np.degrees(np.arctan2(E,N)))%360.0; V=s["V"]
    rb=np.arange(0,40.0001,2*s["pixas"]); rc=0.5*(rb[:-1]+rb[1:])
    pb=np.arange(0,360.0001,5.0); pc=0.5*(pb[:-1]+pb[1:])
    prof=np.full((len(pc),len(rc)),np.nan); cnt=np.zeros((len(pc),len(rc)))
    ri=np.digitize(R,rb)-1; pi=np.digitize(PA,pb)-1
    m=(ri>=0)&(ri<len(rc))&(pi>=0)&(pi<len(pc))
    key=pi[m]*1000+ri[m]; order=np.argsort(key); ks=key[order]; vs=V[m][order]
    uniq,start=np.unique(ks,return_index=True); ends=np.append(start[1:],len(vs))
    for u,a,b in zip(uniq,start,ends):
        prof[u//1000,u%1000]=np.median(vs[a:b]); cnt[u//1000,u%1000]=b-a
    bg=np.nanmedian(prof[:,(rc>=25)&(rc<=35)],axis=1,keepdims=True)
    sub=prof-bg
    sel=sub[:,(rc>=3)&(rc<=25)]
    sigma=1.4826*np.nanmedian(np.abs(sel-np.nanmedian(sel)))
    cov=float(np.mean(np.isfinite(prof[:,(rc>=3)&(rc<=25)])))
    return dict(rc=rc,pc=pc,prof=prof,sub=sub,sigma=float(sigma),bg=bg.ravel(),cov=cov,cnt=cnt)

def peaks_in_profile(P):
    rc,pc,sub,sig=P["rc"],P["pc"],P["sub"],P["sigma"]; out=[]
    for i in range(len(pc)):
        row=sub[i]
        for j in range(len(rc)):
            if rc[j]<3 or rc[j]>25: continue
            if not np.isfinite(row[j]) or row[j]<5*sig: continue
            lo=row[j-1] if j>0 else -np.inf; hi=row[j+1] if j<len(rc)-1 else -np.inf
            if row[j]>=lo and row[j]>=hi:
                rref=rc[j]
                if 0<j<len(rc)-1 and np.isfinite(row[j-1]) and np.isfinite(row[j+1]):
                    den=(row[j-1]-2*row[j]+row[j+1])
                    if den<0:
                        off=0.5*(row[j-1]-row[j+1])/den
                        if abs(off)<=1: rref=rc[j]+off*(rc[1]-rc[0])
                out.append(dict(pa=float(pc[i]),r=float(rref),rbin=float(rc[j]),val=float(row[j]),snr=float(row[j]/sig)))
    return pd.DataFrame(out)

def circle_fit(E,N):
    A=np.vstack([2*E,2*N,np.ones_like(E)]).T; b=E**2+N**2
    sol,*_=np.linalg.lstsq(A,b,rcond=None); xc,yc,c=sol; R=np.sqrt(max(c+xc**2+yc**2,0))
    resid=np.hypot(E-xc,N-yc)-R
    return float(xc),float(yc),float(R),float(np.sqrt(np.mean(resid**2))),resid

survey_rows=[]; polars={}
for c in centres:
    for filt in ["f158","f062","f106","f146","f213"]:
        P=polar(filt,c["ra"],c["dec"]); polars[(c["name"],filt)]=P
        pk=peaks_in_profile(P)
        if len(pk):
            pk.insert(0,"filter",filt); pk.insert(0,"centre",c["name"]); survey_rows.append(pk)
        print(c["name"],filt,"sigma %.4g"%P["sigma"],"cov %.2f"%P["cov"],"npeaks>5sig",len(pk),flush=True)
        if c["name"]=="BCG":
            np.savez(f"{RES}/polar_{filt}_BCG.npz",rc=P["rc"],pc=P["pc"],sub=P["sub"],sigma=P["sigma"],cnt=P["cnt"])
survey=pd.concat(survey_rows,ignore_index=True) if survey_rows else pd.DataFrame()
survey.to_csv(f"{RES}/peak_survey.csv",index=False)
print("survey peaks total",len(survey),flush=True)
pd.set_option("display.width",250)
print("TOP peaks:\n",survey.sort_values("snr",ascending=False).head(50).to_string(),flush=True)
b=survey[survey.centre=="BCG"]
print("BCG-centre TOP60 peaks by snr:\n",b.sort_values("snr",ascending=False).head(60).to_string(),flush=True)
for f in ["f158","f062"]:
    bf=b[b["filter"]==f].nlargest(40,"snr")
    print(f"BCG {f} top40:\n",bf.sort_values(["r","pa"]).to_string(),flush=True)
print("DONE survey stage")
