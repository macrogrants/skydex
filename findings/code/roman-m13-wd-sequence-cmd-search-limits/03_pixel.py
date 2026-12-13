import os, sys
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
sys.path.insert(0,"./code/muse_m13wd")
import numpy as np, pandas as pd
from calcut import fetch_cutout
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"
pas=pd.read_parquet(OUT+"/passers_a1.parquet")
pc2=pd.read_parquet(OUT+"/pc2_gaia_strict_a1.parquet")
samples=[]
def add(df,role):
 for _,r in df.iterrows(): samples.append(dict(role=role,ra=r.ra,dec=r.dec,mag=r.mag,det=r.det,sid=int(r.sid) if "sid" in r and np.isfinite(r.sid) else -1,tier=r.tier if "tier" in r else "C",C1=r.C1 if "C1" in r else r.C1v,C2=r.C2 if "C2" in r else r.C2v,r_arcmin=r.r_arcmin,sat_frac=r.sat_frac if "sat_frac" in r else np.nan))
add(pas[(pas.tier=="A")&(pas.major_zone=="cluster")],"clusterA")
add(pas[(pas.tier=="A")&(pas.major_zone=="inter")&(pas.nn>=1)].sort_values("mag").head(2),"interA_demo")
add(pas[(pas.tier=="A")&(pas.major_zone=="field")].sort_values("mag").head(3),"fieldA_demo")
# PC1 inbox 2: from pc1 recovery a1 matched inbox
pc1=pd.read_csv(OUT+"/pc1_simbad_recovery_a1.csv"); p1=pc1[pc1.inbox==True]
for _,r in p1.iterrows(): samples.append(dict(role="PC1_simbad",ra=r.ra,dec=r.dec,mag=r.mag,det="",sid=-1,tier=r.tier,C1=r.C1,C2=r.C2,r_arcmin=r.r_arcmin,sat_frac=np.nan))
add(pc2[(pc2.inbox)&(pc2.major_zone=="cluster")&(pc2.tier=="C")].sort_values("mag").head(3),"PC2_gaia_demo")
samp=pd.DataFrame(samples).drop_duplicates(subset=["ra","dec"],keep="first").reset_index(drop=True)
print("PIXEL SAMPLE",len(samp)); print(samp.to_string(index=False))
# resolve det/sid for PC1 rows via startable nearest
st=pd.read_parquet(ROOT+"/work/m13/results/startable.parquet"); d1=st[(st.date==1)&st.qual]
from scipy.spatial import cKDTree
RA0,DEC0=250.4218,36.4599; cosd=np.cos(np.radians(DEC0))
def tp(ra,dec): return np.c_[(np.asarray(ra)-RA0)*cosd*3600,(np.asarray(dec)-DEC0)*3600]
tree=cKDTree(tp(d1.ra.values,d1.dec.values))
for i,r in samp.iterrows():
 if not r.det:
  dd,idx=tree.query(tp([r.ra],[r.dec]),k=1); srow=d1.iloc[idx[0]]; samp.loc[i,"det"]=srow.det; samp.loc[i,"sid"]=int(srow.sid); samp.loc[i,"sep_arcsec"]=float(dd[0])
print("with det/sid\n",samp[["role","ra","dec","mag","det","sid"]].to_string(index=False))
def aper_stats(cut):
 data=cut["data"].astype(float)*cut["njy_per_dn"]; S=data.shape[0]; c=S//2
 yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-c,yy-c)
 border=np.median(np.concatenate([data[:3,:].ravel(),data[-3:,:].ravel(),data[:,:3].ravel(),data[:,-3:].ravel()]))
 d=data-border
 def ap(r): return float(np.nansum(np.where(rr<=r,d,0)))
 a2,a4,a6=ap(2),ap(4),ap(6)
 # centroid within r3
 m=rr<=3; w=np.where(m,np.clip(d,0,None),0); tot=w.sum()
 cx=float((w*xx).sum()/tot-c) if tot>0 else np.nan; cy=float((w*yy).sum()/tot-c) if tot>0 else np.nan
 # peak offset
 pk=np.unravel_index(np.nanargmax(np.where(rr<=4,d,-np.inf)),d.shape); peak_off=float(np.hypot(pk[1]-c,pk[0]-c))
 # second peak: max pixel with rr between 2 and 6 excluding peak 3x3
 d2=d.copy(); d2[rr<2]=-np.inf; d2[(np.abs(yy-pk[0])<=1)&(np.abs(xx-pk[1])<=1)]=-np.inf; d2[rr>6]=-np.inf
 second=float(np.nanmax(d2)) if np.isfinite(np.nanmax(d2)) else np.nan
 return dict(bg=float(border),aper2=a2,aper4=a4,aper6=a6,growth=a6/a2 if a2>0 else np.nan,centroid_off_pix=float(np.hypot(cx,cy)),peak_off_pix=peak_off,second_peak_frac=second/a4 if a4>0 else np.nan,peak_njy=float(d[pk]))
rows=[]
for _,r in samp.iterrows():
 det=r.det; sid=int(r.sid)
 ref=pd.read_parquet(f"{ROOT}/work/m13/lc/{det}_d1_ref.parquet")
 rr=ref[ref.sid==sid]
 if len(rr)==0: rows.append(dict(role=r.role,ra=r.ra,dec=r.dec,mag=r.mag,det=det,sid=sid,status="no_ref_row")); continue
 rr=rr.iloc[0]; xc,yc=float(rr.x_psf),float(rr.y_psf)
 expfile=pd.read_csv(f"{ROOT}/work/m13/lc/{det}_d1_exposures.csv")
 exp=expfile.exp.values[100] if len(expfile)>100 else expfile.exp.values[0]
 # comparison stars: bright, nn_distance>8 pix (arcsec ~ >24? nn_distance in ref is arcsec) use >5 arcsec, mag flux between
 comp=ref[(ref.psf_flux>2e4)&(ref.psf_flux<3e5)&(ref.nn_distance>5)].head(200)
 try:
  cut=fetch_cutout(exp,det,xc,yc,half=15,want_dq=False); stats=aper_stats(cut)
 except Exception as e:
  rows.append(dict(role=r.role,ra=r.ra,dec=r.dec,mag=r.mag,det=det,sid=sid,status=f"fetch_fail {e!r}"[:120])); continue
 growths=[]
 for _,cr in comp.iterrows():
  if abs(cr.x_psf-xc)<40 and abs(cr.y_psf-yc)<40: continue
  try:
   cc=fetch_cutout(exp,det,float(cr.x_psf),float(cr.y_psf),half=15,want_dq=False); growths.append(aper_stats(cc)["growth"])
  except Exception: pass
  if len(growths)>=3: break
 gmed=float(np.nanmedian(growths)) if growths else np.nan
 # latent catalogue-level: ref stars within 6 pix (0.66 arcsec) of target pixel, brightest flux
 dd=np.hypot(ref.x_psf.values-xc,ref.y_psf.values-yc); near=ref[dd<6]
 bright_flux=0.0
 if len(near):
  # exclude target itself (dist<0.5 pix)
  near2=near[np.hypot(near.x_psf.values-xc,near.y_psf.values-yc)>0.5]
  if len(near2): bright_flux=float(near2.psf_flux.max())
 latent_est=1.2e-4*bright_flux
 lat_frac=latent_est/stats["aper4"] if stats["aper4"]>0 else np.nan
 pix_pass=bool(stats["centroid_off_pix"]<2.7 and stats["peak_off_pix"]<=2.5 and (not np.isfinite(stats["second_peak_frac"]) or stats["second_peak_frac"]<0.3) and np.isfinite(gmed) and abs(stats["growth"]/gmed-1)<0.35 and stats["aper4"]>0)
 rows.append(dict(role=r.role,ra=r.ra,dec=r.dec,mag=r.mag,det=det,sid=sid,exp=exp,x=xc,y=yc,status="ok",**stats,growth_comp_med=gmed,latent_bright_flux=bright_flux,latent_est_njy=latent_est,latent_frac=lat_frac,pix_pass=pix_pass,sat_frac=r.sat_frac,tier=r.tier,r_arcmin=r.r_arcmin))
 print(rows[-1],flush=True)
res=pd.DataFrame(rows); res.to_csv(OUT+"/pixel.csv",index=False); print("PIXEL_DONE",res.status.value_counts().to_dict(),"pass",int(res.pix_pass.fillna(False).sum()) if "pix_pass" in res else 0)
