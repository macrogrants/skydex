import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
# Pixel verification (RULES sec.5): L2 cutouts all subfield filters + latent (a) catalogue predecessor, (b) pixel predecessor in ref filter.
import sys, re, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/lmc")
import calcut
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgeagb"; CAT=f"{ROOT}/work/bulge/cat"
CAP=48
P=pd.read_parquet(f"{W}/passers_allcols.parquet") if os.path.exists(f"{W}/passers_allcols.parquet") else pd.DataFrame()
print("deduped passers",len(P),P.subfield.value_counts().to_dict() if len(P) else {},flush=True)
sel_idx=[]; pools={s:g.sort_values("sig",ascending=False) for s,g in P.groupby("subfield")} if len(P) else {}
order=["SC","SA","SB"]; ptr={s:0 for s in order}
while len(sel_idx)<CAP:
    prog=False
    for s in order:
        if ptr[s]<len(pools.get(s,[])): sel_idx.append(pools[s].index[ptr[s]]); ptr[s]+=1; prog=True
        if len(sel_idx)>=CAP: break
    if not prog: break
SEL=P.loc[sel_idx].copy() if sel_idx else P.copy(); SEL.to_csv(f"{W}/pixel_selection.csv",index=False)
print("selected",len(SEL),SEL.subfield.value_counts().to_dict() if len(SEL) else {},flush=True)
expos=pd.read_csv(f"{ROOT}/data/index/exposures_1054.csv"); expmjd={r.exp:float(r.mjd_mid) for _,r in expos.iterrows()}
timeline={}
for f in ("f062","f087","f184","f213"):
    try: idx=pd.read_csv(f"{CAT}/index_{f}.csv")
    except Exception as e: print("no index",f,e); continue
    for _,r in idx.iterrows(): timeline.setdefault(str(r.det),[]).append((float(r.mjd),str(r.file)))
for f in ("f106","f129","f146","f158"):
    for pth in glob.glob(f"{CAT}/{f}/*.npz"):
        b=os.path.basename(pth)[:-4]; m=re.search(r"^(.*)_(\d{4})_(wfi\d\d)_f\d+$",b)
        if not m: continue
        base=m.group(1)+"_"+m.group(2)
        if base in expmjd: timeline.setdefault(m.group(3),[]).append((expmjd[base],pth))
for d in timeline: timeline[d].sort()
cache={}
def pred_file(det,mjd):
    lst=timeline.get(det,[]); cand=[(mm,ff) for mm,ff in lst if mm<mjd-1e-9]
    return cand[-1] if cand else (np.nan,"none")
def pred_flux(det,mjd,x0,y0):
    mm,ff=pred_file(det,mjd)
    if ff=="none": return np.nan,"none",np.nan
    if ff not in cache:
        z=np.load(ff); cache[ff]=(z["x_psf"].astype(float),z["y_psf"].astype(float),z["psf_flux"].astype(float))
    xs,ys,fl=cache[ff]; sel=np.hypot(xs-x0,ys-y0)<6.0
    return (float(np.nanmax(fl[sel])) if sel.any() else 0.0),ff,float(mm)
def expbase(full): return re.sub(r"_wfi\d\d_f\d+$","",str(full))
def calkey(base,det,filt): return f"roman/public/1054/L2/{base}_{det}_{filt}_cal.asdf"
def parse_npz(ff):
    b=os.path.basename(str(ff))[:-4]; m=re.match(r"^(.*_(\d{4}))_(wfi\d\d)_(f\d+)$",b)
    return (m.group(1),m.group(3),m.group(4)) if m else (None,None,None)
rows=[]; cuts={}
for n,r in SEL.iterrows():
    if r.subfield=="SC": filts=[("f106",r.exp106,r.x106,r.y106,r.f106),("f129",r.exp129,r.x129,r.y129,r.f129),("f158",r.exp158,r.x158,r.y158,r.f158)]; ref_filt="f158"
    elif r.subfield=="SA": filts=[("f062",r.exp_blue,r.x_blue,r.y_blue,r.f_blue),("f184",r.exp_ref,r.x_ref,r.y_ref,r.f_ref)]; ref_filt="f184"
    else: filts=[("f087",r.exp_blue,r.x_blue,r.y_blue,r.f_blue),("f213",r.exp_ref,r.x_ref,r.y_ref,r.f_ref)]; ref_filt="f213"
    det=str(r.det); row=dict(ra=r.ra,dec=r.dec,subfield=r.subfield,det=det,sig=r.sig); okall=True; lat_a=True
    ref_peak=None; ref_bg=None; ref_x=None; ref_y=None; ref_mjd=None; ref_flux=None
    for filt,expfull,xc,yc,fluxpass in filts:
        base=expbase(expfull)
        try:
            co=calcut.fetch_cutout(base,det,int(round(float(xc))),int(round(float(yc))),half=15,want_dq=False,key=calkey(base,det,filt))
            data=co["data"]; cen=data[12:19,12:19]
            yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]; ann=(np.hypot(xx-15,yy-15)>=10)&np.isfinite(data)
            bg=np.nanmedian(data[ann]); sd=np.nanstd(data[ann]); pk=np.unravel_index(np.nanargmax(cen),cen.shape); peak=float(cen[pk])
            off=float(np.hypot(pk[1]+12-15,pk[0]+12-15)); snr=float((peak-bg)/sd) if sd>0 else np.nan
            sat=bool(np.nanmax(cen)>=60000)
            row[f"snr_{filt}"]=snr; row[f"off_{filt}"]=off; row[f"peak_{filt}"]=peak; row[f"sat_{filt}"]=sat
            good=(snr>=5)&(off<=3.0)
            if filt==ref_filt: good=good and (not sat); cuts[(n,filt)]=data; ref_peak=peak; ref_bg=bg; ref_x=float(xc); ref_y=float(yc); ref_flux=float(fluxpass)
            okall=okall and bool(good)
            mj=expmjd.get(base,np.nan)
            if not np.isfinite(mj): mj=float(r.mjd_blue if filt in ("f062","f087","f106","f129") else r.mjd_ref) if "mjd_ref" in r else np.nan
            if filt==ref_filt: ref_mjd=float(mj)
            bf,ff,mm=pred_flux(det,float(mj),float(xc),float(yc)); lat=1.2e-4*bf if np.isfinite(bf) else np.nan
            latpass=bool(np.isfinite(lat) and lat<0.2*float(fluxpass)); row[f"latent_a_pass_{filt}"]=latpass; row[f"latent_flux_{filt}"]=float(lat); row[f"pred_file_{filt}"]=os.path.basename(str(ff))
            lat_a=lat_a and latpass
            print(f"pix {r.subfield} {r.ra:.4f} {filt} snr={snr:.1f} off={off:.1f} sat={sat}",flush=True)
        except Exception as ex:
            row[f"snr_{filt}"]=np.nan; okall=False; print(f"pix FAIL {filt} {type(ex).__name__} {ex}",flush=True)
    # latent (b) pixel predecessor, ref filter
    row["latent_b_pass"]=""; row["latent_b_peak_snr"]=""; row["latent_b_file"]=""
    if np.isfinite(ref_mjd) if ref_mjd is not None else False:
        mm2,ff2=pred_file(det,float(ref_mjd)); pb,pdet,pfilt=parse_npz(ff2)
        if pb:
            try:
                co=calcut.fetch_cutout(pb,pdet,int(round(ref_x)),int(round(ref_y)),half=15,want_dq=False,key=calkey(pb,pdet,pfilt))
                data=co["data"]; cen=data[12:19,12:19]
                yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]; ann=(np.hypot(xx-15,yy-15)>=10)&np.isfinite(data)
                bg=np.nanmedian(data[ann]); sd=np.nanstd(data[ann]); pkv=float(np.nanmax(cen)); psnr=float((pkv-bg)/sd) if sd>0 else np.nan
                row["latent_b_peak_snr"]=psnr; row["latent_b_file"]=os.path.basename(str(ff2))
                row["latent_b_pass"]=bool((psnr<5) or ((ref_peak-ref_bg)>0 and (pkv-bg)<0.2*(ref_peak-ref_bg)))
                print(f" latentB {r.ra:.4f} pred {pfilt} peak_snr={psnr:.1f} pass={row[chr(108)+chr(97)+chr(116)+chr(101)+chr(110)+chr(116)+chr(95)+chr(98)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)]}",flush=True)
            except Exception as ex: print("latentB FAIL",type(ex).__name__,ex,flush=True)
    row["pixel_pass"]=bool(okall); row["latent_pass"]=bool(lat_a and (row["latent_b_pass"] is True or row["latent_b_pass"]==""))
    rows.append(row)
R=pd.DataFrame(rows); R.to_csv(f"{W}/pixel_checks.csv",index=False)
print("pixel pass",int(R.pixel_pass.sum()) if len(R) else 0,"of",len(R),"latent pass",int((R.latent_pass==True).sum()) if len(R) else 0,flush=True)
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
items=list(cuts.keys())[:12]; fig,axes=plt.subplots(3,4,figsize=(10,7.5)); axes=axes.ravel()
for j,(n,filt) in enumerate(items):
    ax=axes[j]; ax.axis("off"); data=cuts[(n,filt)]; v=np.nanpercentile(data,[1,99.5]); ax.imshow(data,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower"); ax.plot(15,15,"r+",ms=8); rr=SEL.loc[n]; ax.set_title(f"{rr.subfield} {rr.ra:.4f} {rr.dec:+.4f}\n{rr.sig:.1f}sig {filt}",fontsize=7)
for ax in axes[len(items):]: ax.axis("off")
fig.tight_layout(); fig.savefig(f"{W}/pixel_montage.png",dpi=110); print("wrote pixel_checks.csv montage",flush=True)
