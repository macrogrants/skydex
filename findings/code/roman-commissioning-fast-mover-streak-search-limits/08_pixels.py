import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys; sys.path.insert(0,"code"); sys.path.insert(0,"code/muse_streaks")
import numpy as np, pandas as pd, asdf
from s3util import get
from pixlib import get_stamp, measure, pixel_pass, PIX
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_streaks"; os.makedirs(f"{W}/pixels/stamps",exist_ok=True); os.makedirs(f"{W}/pixels/tmp",exist_ok=True)
TOPN=30
frames=[]
for prog in ("1020","1084"):
    f=f"{W}/{prog}_candidates.parquet"
    if not os.path.exists(f): continue
    C=pd.read_parquet(f); C=C[~C["is_static"].values.astype(bool)].sort_values("score",ascending=False)
    # Amendment 2026-12-12 (d): trail-scale subset (semimajor<=10 arcsec) top TOPN by frozen
    # score, plus top 5 overall regardless of scale (giant-segment class). Recorded before
    # any pixel inspection; top catalogue scores seen had semimajor 37-52 arcsec.
    Csmall=C[C["semimajor"].values<=10].head(TOPN); Cbig=C.head(5)
    C=pd.concat([Csmall,Cbig]).drop_duplicates(subset=["exp","filt","det","ra_psf","dec_psf"]).copy(); C["prog"]=prog
    frames.append(C); print(prog,"nonstatic",len(C))
if not frames: print("no candidates"); frames=[pd.DataFrame()]
C=pd.concat(frames,ignore_index=True) if frames and len(frames[0]) else pd.DataFrame()
C.to_csv(f"{W}/pixel_checked_subset.csv",index=False); print("total pixel-check",len(C))
def download_l2(prog,exp,filt,det):
    fl=str(filt).lower(); key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{fl}_cal.asdf"; dest=f"{W}/pixels/tmp/{exp}_wfi{det:02d}_{fl}_cal.asdf"
    get(key,dest)
    with asdf.open(dest) as af:
        ro=af["roman"]; out={k:np.asarray(ro[k]) for k in ("data","dq")}
    os.remove(dest); return out
def download_wcs(prog,exp,filt,det):
    fl=str(filt).lower(); key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{fl}_wcs.asdf"; dest=f"{W}/pixels/tmp/{exp}_wfi{det:02d}_{fl}_wcs.asdf"
    try:
        get(key,dest)
        with asdf.open(dest) as af: w=af["roman"].wcs_l2
        # copy by evaluating? gwcs object tied to file? test convert inside context in caller instead: return key/dest handling there
        os.remove(dest); return w
    except Exception as e:
        return None
results=[]
# group by exp-det to reuse image
C=C.reset_index(drop=True)
for gi,(gkey,g) in enumerate(C.groupby(["prog","exp","filt","det"])):
    prog,exp,filt,det=gkey; print("group",gkey,len(g),flush=True)
    try: img=download_l2(str(prog),str(exp),str(filt),int(det))
    except Exception as e:
        for idx in g.index: results.append(dict(idx=int(idx),prog=prog,exp=exp,filt=filt,det=int(det),note=f"L2 download failed: {e}"))
        continue
    # wcs: keep file open approach - download again and convert inside
    wcs=None
    try:
        fl=str(filt).lower(); key=f"roman/public/{prog}/L2/{exp}_wfi{int(det):02d}_{fl}_wcs.asdf"; dest=f"{W}/pixels/tmp/{exp}_wfi{int(det):02d}_{fl}_wcs.asdf"
        get(key,dest)
        af=asdf.open(dest); wcs=af["roman"].wcs_l2
    except Exception as e:
        af=None; wcs=None
    # slim catalogue for bright-neighbour check
    sf=(f"work/movers/cat/1020/{exp}_{str(filt).lower()}.parquet" if str(prog)=="1020" else f"{W}/cat{prog}_slim/{exp}_{str(filt).lower()}.parquet")
    slim=pd.read_parquet(sf) if os.path.exists(sf) else None
    for idx,row in g.iterrows():
        x=float(row["x_psf"]); y=float(row["y_psf"]); ra=float(row["ra_psf"]); dec=float(row["dec_psf"])
        stamp,xi,yi=get_stamp(img["data"],x,y,50); dqstamp,_,_=get_stamp(img["dq"].astype(float),x,y,50)
        m=measure(stamp)
        # dq centre 7x7 around stamp centre (50,50)
        dqcent=dqstamp[47:54,47:54]; dqbad=int(np.sum((np.nan_to_num(dqcent).astype(np.int64)&(1|2|(1<<30)))!=0))
        # shifted controls +-40 pix perpendicular (pix coords: stamp centre offsets in image coords)
        dxp,dyp=m.get("dx",0),m.get("dy",0)
        if not np.isfinite(dxp): dxp,dyp=1.0,0.0
        perp=np.array([-dyp,dxp])
        ctrls=[]
        for sgn in (+1,-1):
            cxp=x+sgn*40*perp[0]; cyp=y+sgn*40*perp[1]
            stp,_,_=get_stamp(img["data"],cxp,cyp,50); mm=measure(stp); ctrls.append(mm)
        ctrl_ok=all((not np.isfinite(c["axis"])) or (c["axis"]<2.0) or (c["sn_peak"]<5) for c in ctrls)
        # bright neighbour within 5 arcsec, AB<19, excluding self match
        bright_n=0; bright_nearest=np.nan
        if slim is not None:
            pf=slim["psf_flux"].values.astype(float); mag=np.where(pf>0,31.4-2.5*np.log10(np.where(pf>0,pf,np.nan)),np.nan)
            dra=(slim["ra_psf"].values-ra)*3600*np.cos(np.radians(dec)); ddec=(slim["dec_psf"].values-dec)*3600; dd=np.hypot(dra,ddec)
            sel=(mag<19)&(dd<5)&(dd>0.2); bright_n=int(sel.sum())
            if bright_n: bright_nearest=float(dd[sel].min())
        # PA sky
        pa_sky=np.nan; wcs_off=np.nan
        if wcs is not None:
            try:
                # pixel_to_world expects (x,y) detector; try candidate centre first
                ra0,dec0=wcs.pixel_to_world_values(x,y); ra0=float(ra0); dec0=float(dec0)
                wcs_off=float(np.hypot((ra0-ra)*3600*np.cos(np.radians(dec)),(dec0-dec)*3600))
                p1=wcs.pixel_to_world_values(x+10*dxp,y+10*dyp); p2=wcs.pixel_to_world_values(x-10*dxp,y-10*dyp)
                dra_s=(float(p1[0])-float(p2[0]))*np.cos(np.radians(dec)); ddec_s=float(p1[1])-float(p2[1])
                pa_sky=float(np.degrees(np.arctan2(dra_s,ddec_s))%180)
            except Exception as e:
                pa_sky=np.nan
        if af is not None:
            try: af.close()
            except Exception: pass
            try: os.remove(dest)
            except Exception: pass
        centroid_off_pix=float(np.hypot(m.get("cx",np.nan),m.get("cy",np.nan))) if np.isfinite(m.get("cx",np.nan)) else np.nan
        passed=bool(pixel_pass(m) and dqbad==0 and bright_n==0 and ctrl_ok and (not np.isfinite(centroid_off_pix) or centroid_off_pix*PIX<=2.0))
        rec=dict(idx=int(idx),prog=int(prog),exp=exp,filt=filt,det=int(det),ra=ra,dec=dec,x_psf=x,y_psf=y,score=float(row.get("score",np.nan)),semimajor_cat=float(row.get("semimajor",np.nan)),mag_psf=float(row.get("mag_psf",np.nan)),axis=m["axis"],sigma_major_pix=m["sigma_major_pix"],length4_arcsec=m["length4_arcsec"],pa_pix=m["pa_pix"],pa_sky=pa_sky,frac_line=m["frac_line"],sn_peak=m["sn_peak"],centroid_off_arcsec=centroid_off_pix*PIX if np.isfinite(centroid_off_pix) else np.nan,dq_bad_7x7=dqbad,bright_n_5as=bright_n,bright_nearest_arcsec=bright_nearest,ctrl_axis1=ctrls[0]["axis"],ctrl_sn1=ctrls[0]["sn_peak"],ctrl_axis2=ctrls[1]["axis"],ctrl_sn2=ctrls[1]["sn_peak"],ctrl_ok=bool(ctrl_ok),wcs_offset_arcsec=wcs_off,pixel_pass=bool(pixel_pass(m)),passed_all=passed)
        results.append(rec)
        # save stamp png (small)
        try:
            fig,ax=plt.subplots(figsize=(3,3)); lo=np.nanpercentile(stamp,5); hi=np.nanpercentile(stamp,99.5)
            ax.imshow(np.nan_to_num(stamp),origin='lower',vmin=lo,vmax=(hi if hi>lo else lo+1),cmap='viridis'); ax.set_title(str(idx),fontsize=7); ax.axis('off')
            fig.tight_layout(pad=0.2); fig.savefig(f"{W}/pixels/stamps/stamp_{int(idx):03d}.png",dpi=60); plt.close(fig)
        except Exception: pass
    del img
R=pd.DataFrame(results); R.to_csv(f"{W}/pixel_results.csv",index=False)
print(R.to_string() if len(R) else "no results")
print("passed_all",int(R.get("passed_all",pd.Series(dtype=bool)).fillna(False).sum()) if len(R) else 0)
