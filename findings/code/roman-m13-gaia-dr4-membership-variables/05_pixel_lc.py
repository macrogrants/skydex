import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"./code/muse_gaiadr4m13")
import numpy as np, pandas as pd
from calcut import fetch_cutout
ROOT="."; RES=ROOT+"/work/muse_gaiadr4m13/results"
F=pd.read_csv(RES+"/finalists.csv").head(30).copy()
print("finalists for LC:",len(F),"cols sid/det present:", "sid" in F.columns, "det" in F.columns, flush=True)
# --- Roman LC stats from startable (date1 row by sid+det; fallback nearest sid)
lc_cols=["sid","det","date","ra","dec","ls_f1","ls_p1","ls_f2","ls_p2","ls_fs","ls_ps","sig_psf","sig_eff","S_pos","S_neg","eta","qual","mag"]
st=pd.read_parquet(ROOT+"/work/m13/results/startable.parquet",columns=lc_cols)
st1=st[st.date==1]
key={(str(d),float(s)):i for i,(d,s) in enumerate(zip(st1.det,st1.sid))}
rows=[]
for _,r in F.iterrows():
    i=key.get((str(r.det),float(r.sid)))
    if i is None:
        rows.append(dict(fin_rank=int(r.fin_rank),lc_status="no_startable_row")); continue
    s=st1.iloc[i]
    # LS freq agreement with DR4 period
    agree=""
    if np.isfinite(r.dr4_period_d) and r.dr4_period_d>0 and np.isfinite(s.ls_f1) and s.ls_f1>0:
        f_dr4=1.0/float(r.dr4_period_d); rel=abs(float(s.ls_f1)-f_dr4)/f_dr4
        agree=f"ls_f1={float(s.ls_f1):.4f}/d period={1/float(s.ls_f1):.5f}d rel_diff_vs_DR4freq={rel:.3f}"
    rows.append(dict(fin_rank=int(r.fin_rank),lc_status="ok",ls_f1=s.ls_f1,ls_p1=s.ls_p1,ls_f2=s.ls_f2,ls_p2=s.ls_p2,sig_psf=s.sig_psf,sig_eff=s.sig_eff,S_pos=s.S_pos,S_neg=s.S_neg,eta=s.eta,qual=s.qual,lc_freq_agree=agree))
LC=pd.DataFrame(rows); LC.to_csv(RES+"/finalist_lc.csv",index=False); print(LC.to_string(index=False),flush=True)
# --- pixel stamps ranks 1-12
samp=F.head(12).copy()
def aper_stats(cut):
    data=cut["data"].astype(float)*cut["njy_per_dn"]; S=data.shape[0]; c=S//2
    yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-c,yy-c)
    border=np.median(np.concatenate([data[:3,:].ravel(),data[-3:,:].ravel(),data[:,:3].ravel(),data[:,-3:].ravel()]))
    d=data-border
    def ap(rad): return float(np.nansum(np.where(rr<=rad,d,0)))
    a2,a4,a6=ap(2),ap(4),ap(6)
    m=rr<=3; w=np.where(m,np.clip(d,0,None),0); tot=w.sum()
    cx=float((w*xx).sum()/tot-c) if tot>0 else np.nan; cy=float((w*yy).sum()/tot-c) if tot>0 else np.nan
    pk=np.unravel_index(np.nanargmax(np.where(rr<=4,d,-np.inf)),d.shape); peak_off=float(np.hypot(pk[1]-c,pk[0]-c))
    return dict(bg=float(border),aper2=a2,aper4=a4,aper6=a6,growth=a6/a2 if a2>0 else np.nan,centroid_off_pix=float(np.hypot(cx,cy)),peak_off_pix=peak_off)
prows=[]
for _,r in samp.iterrows():
    det=str(r.det); sid=int(r.sid)
    try:
        ref=pd.read_parquet(f"{ROOT}/work/m13/lc/{det}_d1_ref.parquet")
        rr=ref[ref.sid==sid]
        if len(rr)==0: prows.append(dict(fin_rank=int(r.fin_rank),det=det,sid=sid,status="no_ref_row")); continue
        rr=rr.iloc[0]; xc,yc=float(rr.x_psf),float(rr.y_psf)
        expfile=pd.read_csv(f"{ROOT}/work/m13/lc/{det}_d1_exposures.csv")
        exp=expfile.exp.values[100] if len(expfile)>100 else expfile.exp.values[0]
        cut=fetch_cutout(exp,det,xc,yc,half=15,want_dq=False); stats=aper_stats(cut)
        comp=ref[(ref.psf_flux>2e4)&(ref.psf_flux<3e5)&(ref.nn_distance>5)].head(200)
        growths=[]
        for _,cr in comp.iterrows():
            if abs(cr.x_psf-xc)<40 and abs(cr.y_psf-yc)<40: continue
            try:
                cc=fetch_cutout(exp,det,float(cr.x_psf),float(cr.y_psf),half=15,want_dq=False); growths.append(aper_stats(cc)["growth"])
            except Exception: pass
            if len(growths)>=3: break
        gmed=float(np.nanmedian(growths)) if growths else np.nan
        dd=np.hypot(ref.x_psf.values-xc,ref.y_psf.values-yc); near=ref[dd<6]
        near2=near[np.hypot(near.x_psf.values-xc,near.y_psf.values-yc)>0.5]
        bright_flux=float(near2.psf_flux.max()) if len(near2) else 0.0
        latent_est=1.2e-4*bright_flux; lat_frac=latent_est/stats["aper4"] if stats["aper4"]>0 else np.nan
        pix_pass=bool(stats["centroid_off_pix"]<2.7 and stats["peak_off_pix"]<=2.5 and np.isfinite(gmed) and abs(stats["growth"]/gmed-1)<0.35 and stats["aper4"]>0)
        prows.append(dict(fin_rank=int(r.fin_rank),det=det,sid=sid,exp=str(exp),status="ok",**stats,growth_comp_med=gmed,latent_bright_flux=bright_flux,latent_est_njy=latent_est,latent_frac=lat_frac,pix_pass=pix_pass))
        print(prows[-1],flush=True)
    except Exception as e:
        prows.append(dict(fin_rank=int(r.fin_rank),det=det,sid=sid,status=f"fail {e!r}"[:160])); print(prows[-1],flush=True)
PR=pd.DataFrame(prows); PR.to_csv(RES+"/pixel_finalists.csv",index=False)
print("PIXEL DONE",PR.status.value_counts().to_dict(),"pass",int(PR.pix_pass.fillna(False).sum()) if "pix_pass" in PR else 0,flush=True)
