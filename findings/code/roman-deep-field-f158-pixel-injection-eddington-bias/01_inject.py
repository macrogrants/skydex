import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel-level injection + forced measurement. RULES.md frozen 2026-12-12 before
# any injection. usage: 01_inject.py <L2|L3> <prog>
import sys, glob, warnings, json, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/highz"); import l3io
sys.path.insert(0,"code/transients2"); import calio
from scipy.ndimage import gaussian_filter

TIER=sys.argv[1]; PROG=sys.argv[2]
assert TIER in ("L2","L3")
PIX = 0.055 if TIER=="L3" else 0.11          # arcsec/pixel
HALF = int(round(4.0/PIX))                    # stamp half-size, 4 arcsec
SZ = 2*HALF+1
QUOTA = 120 if TIER=="L3" else 150
PROFILES = [("point",0.15,0.30),("mid",0.40,0.60),("large",0.70,1.00)]  # name, FWHM", aper_r"
BETA=2.5
GRIDS = {
 ("L2","1049"): {"point":[22.5,23.0,23.5,24.0,24.5,25.0],"mid":[22.0,22.5,23.0,23.5,24.0,24.5],"large":[21.5,22.0,22.5,23.0,23.5,24.0]},
 ("L2","1062"): {"point":[24.0,24.5,25.0,25.5,26.0,26.5],"mid":[23.5,24.0,24.5,25.0,25.5,26.0],"large":[23.0,23.5,24.0,24.5,25.0,25.5]},
 ("L2","1084"): {"point":[24.5,25.0,25.5,26.0,26.5,27.0],"mid":[24.0,24.5,25.0,25.5,26.0,26.5],"large":[23.5,24.0,24.5,25.0,25.5,26.0]},
 ("L3","1049"): {"point":[23.5,24.0,24.5,25.0,25.5,26.0],"mid":[23.0,23.5,24.0,24.5,25.0,25.5],"large":[22.5,23.0,23.5,24.0,24.5,25.0]},
 ("L3","1062"): {"point":[24.5,25.0,25.5,26.0,26.5,27.0],"mid":[24.0,24.5,25.0,25.5,26.0,26.5],"large":[23.5,24.0,24.5,25.0,25.5,26.0]},
 ("L3","1084"): {"point":[25.0,25.5,26.0,26.5,27.0,27.5],"mid":[24.5,25.0,25.5,26.0,26.5,27.0],"large":[24.0,24.5,25.0,25.5,26.0,26.5]},
}
SEED = 20261212 + int(PROG) + (200000 if TIER=="L3" else 100000)
rng = np.random.default_rng(SEED)

# stamp geometry (arcsec grids relative to centre pixel)
yy,xx = np.mgrid[0:SZ,0:SZ]
r_as = np.hypot(xx-HALF, yy-HALF)*PIX
ANN = (r_as>=2.2)&(r_as<=3.8)
def moffat_alpha(fwhm): return fwhm/(2.0*np.sqrt(2.0**(1.0/BETA)-1.0))
def ee_moffat(r,fwhm):
    a=moffat_alpha(fwhm); return 1.0-(1.0+(r/a)**2)**(1.0-BETA)
GEOM={}
for name,fwhm,apr in PROFILES:
    fit_r = (r_as<=max(2.5*fwhm,0.5))
    ap = (r_as<=apr)
    GEOM[name]=dict(fwhm=fwhm,apr=apr,fit=fit_r,ap=ap,ee=float(ee_moffat(apr,fwhm)),
                   fy=np.where(fit_r)[0],fx=np.where(fit_r)[1])
def models(cx,cy,name):
    """cx,cy true centre in stamp pixel coords. returns (moffat_unit, gauss_unit) full stamp"""
    dx=(xx-cx)*PIX; dy=(yy-cy)*PIX; r2=dx*dx+dy*dy
    a=moffat_alpha(GEOM[name]["fwhm"])
    m=(1.0+r2/(a*a))**(-BETA); m=m/m.sum()
    s=GEOM[name]["fwhm"]/2.354820045030949; s2=s*s
    g=np.exp(-r2/(2*s2)); g=g/g.sum()
    return m,g
def measure(stamp, cx, cy, name, sigma_pix, bg):
    """template + aperture + peak measurement for one profile class on one stamp (nJy/pix)"""
    g = GEOM[name]
    dx=(g["fx"]-cx)*PIX; dy=(g["fy"]-cy)*PIX
    s=g["fwhm"]/2.354820045030949
    t=np.exp(-(dx*dx+dy*dy)/(2*s*s))
    # normalise by full-stamp template sum (analytic pixel sum over stamp grid)
    dxf=(xx-cx)*PIX; dyf=(yy-cy)*PIX
    tf=np.exp(-(dxf*dxf+dyf*dyf)/(2*s*s)); t=t/tf.sum()
    y=stamp[g["fy"],g["fx"]]
    fin=np.isfinite(y)  # Amendment A1 (2026-12-12): mask non-finite fit pixels
    if fin.sum()<10:
        return dict(templ_flux=np.nan,templ_snr=np.nan,aper_flux=np.nan,aper_snr=np.nan,peak_snr=np.nan,peak_off_as=np.nan)
    t=t[fin]; y=y[fin]
    A=np.column_stack([t,np.ones_like(t)])
    coef,res,rank,sv=np.linalg.lstsq(A,y,rcond=None)
    try: cov=np.linalg.inv(A.T@A)
    except np.linalg.LinAlgError: cov=np.full((2,2),np.nan)
    sig_flux=sigma_pix*np.sqrt(cov[0,0]) if np.isfinite(cov[0,0]) else np.nan
    tflux=float(coef[0]); tsnr=tflux/sig_flux if sig_flux and np.isfinite(sig_flux) and sig_flux>0 else np.nan
    apmask=g["ap"]&np.isfinite(stamp); npix=int(apmask.sum())
    aflux=float(np.nansum(stamp[apmask]-bg)/g["ee"]) if npix else np.nan
    asnr=aflux/(sigma_pix*np.sqrt(npix)/g["ee"]) if sigma_pix>0 else np.nan
    # peak: smoothed within 0.25 arcsec
    spx=max(s/PIX,0.7)
    sm=gaussian_filter(np.nan_to_num(stamp-bg),spx,mode="constant")
    rad=int(np.ceil(4*spx)); ky,kx=np.mgrid[-rad:rad+1,-rad:rad+1]
    kern=np.exp(-(kx*kx+ky*ky)/(2*spx*spx)); kern=kern/kern.sum()
    peak_noise=sigma_pix*np.sqrt(np.sum(kern*kern))
    win=(np.hypot(xx-cx,yy-cy)*PIX<=0.25)
    vals=np.where(win,sm,-np.inf); iy,ix=np.unravel_index(np.argmax(vals),vals.shape)
    peak_snr=float(sm[iy,ix]/peak_noise) if peak_noise>0 else np.nan
    peak_off=float(np.hypot(ix-cx,iy-cy)*PIX)
    return dict(templ_flux=tflux,templ_snr=float(tsnr),aper_flux=aflux,aper_snr=float(asnr),
                peak_snr=peak_snr,peak_off_as=peak_off)

def load_images():
    """returns list of dicts: image_id, exptime, arr_njy (2-D float32 in nJy/pix), scale, n_cal, key"""
    out=[]
    if TIER=="L2":
        e=pd.read_csv(f"data/index/exposures_{PROG}.csv")
        e=e[(e.filt.astype(str).str.upper()=="F158")&(e.quality.astype(str)=="OK")].sort_values("exp")
        exp=str(e.iloc[0]["exp"]); exptime=float(e.iloc[0]["exptime"])
        for det in ["wfi01","wfi02","wfi03","wfi04","wfi05","wfi06"]:
            key=f"roman/public/{PROG}/L2/{exp}_{det}_f158_cal.asdf"
            t=time.time(); arr,meta=calio.read_cal(key,names=("data",))
            a=arr["data"].astype(np.float64)*float(meta["njy_per_pix"])
            out.append(dict(image_id=f"{exp}_{det}",exptime=float(meta.get("exptime") or exptime),
                            arr=a,scale=float(meta["njy_per_pix"]),n_cal=np.nan,key=key))
            print("L2 loaded",key,"sec",round(time.time()-t,1),"shape",a.shape,flush=True)
    else:
        sys.path.insert(0,"code/highz"); import cellwcs
        fam=set(cellwcs.cells(PROG).index.astype(str))
        m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"work/highz/cat/{PROG}/meta_*.csv")],ignore_index=True)
        m=m[(m.filt.astype(str).str.lower()=="f158")&(m.cell.astype(str).isin(fam))].copy()
        deep=m.loc[m.groupby(m.cell.astype(str)).exptime.idxmax()].copy()
        med=float(deep.exptime.median())
        deep=deep.reindex(deep.exptime.sub(med).abs().sort_values().index)
        chosen=deep.head(40)  # candidates; take first 8 that calibrate, record skips
        y61,x61=np.mgrid[0:61,0:61]; rr61=np.hypot(y61-30,x61-30)
        for row in chosen.itertuples():
            if len([o for o in out if o["image_id"]])>=8: break
            cell=str(row.cell); visit=str(row.visit)
            key=str(row.key).replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf")
            try: a=l3io.read_array(key,"data").astype(np.float64)
            except Exception as ex:
                print("L3 FETCH FAIL",cell,ex,flush=True); continue
            d=pd.read_parquet(f"work/highz/cat/{PROG}/{cell}.parquet")
            vmr=(visit.lstrip("0") or "0")
            d=d[(d.filt.astype(str).str.lower()=="f158")&(d.visit.astype(str).apply(lambda v: (str(v).lstrip("0") or "0")==vmr))&(d.psf_flux>=5000)&(d.nn_distance>2)]
            rats=[]
            for r in d.itertuples():
                xi,yi=int(round(r.x_centroid)),int(round(r.y_centroid))
                if not (40<=xi<4960 and 40<=yi<4960): continue
                s=a[yi-30:yi+31,xi-30:xi+31]
                if np.isfinite(s).mean()<0.9: continue
                bg=float(np.nanmedian(s[(rr61>20)&(rr61<=28)])); ap=float(np.nansum((s[rr61<=12]-bg)))
                if ap>0 and np.isfinite(r.aper08_flux): rats.append(float(r.aper08_flux)/ap)
            scale=np.nan; ncal=0
            if len(rats)>=3:
                rats=np.array(rats); md=np.median(rats); rats=rats[np.abs(rats-md)<=0.2*md]
                if len(rats)>=3: scale=float(np.median(rats)); ncal=int(len(rats))
            print("L3",cell,"visit",visit,"exptime",row.exptime,"scale",scale,"ncal",ncal,flush=True)
            if not np.isfinite(scale):
                out.append(dict(image_id=f"SKIP_{cell}_{visit}",exptime=float(row.exptime),arr=None,scale=np.nan,n_cal=ncal,key=key)); continue
            out.append(dict(image_id=f"{cell}_{visit}",exptime=float(row.exptime),arr=a*scale,scale=scale,n_cal=ncal,key=key))
            if len([o for o in out if o["arr"] is not None])>=8: break
    return out

def main():
    os.makedirs("work/muse_eddington/results",exist_ok=True)
    images=load_images()
    grid=GRIDS[(TIER,PROG)]
    combos=[(p,m) for p in ["point","mid","large"] for m in grid[p]]
    man=[]; rows=[]
    lo = HALF+5; hi_margin = HALF+5
    for im in images:
        if im["arr"] is None:
            man.append(dict(tier=TIER,prog=PROG,image_id=im["image_id"],exptime=im["exptime"],scale_njy_per_unit=im["scale"],n_cal=im["n_cal"],key=im["key"],n_stamps=0,status="SKIPPED_NO_CAL")); continue
        arr=im["arr"]; H,W=arr.shape
        accepted=[]; tries=0; stamps=[]
        while len(accepted)<QUOTA and tries<20*QUOTA:
            tries+=1
            xi=int(rng.integers(lo,W-hi_margin)); yi=int(rng.integers(lo,H-hi_margin))
            if any((xi-ax)**2+(yi-ay)**2 < (2*HALF)**2 for ax,ay in accepted): continue
            s=arr[yi-HALF:yi+HALF+1, xi-HALF:xi+HALF+1]
            if s.shape!=(SZ,SZ): continue
            if np.isfinite(s).mean()<0.80 or np.isfinite(s[ANN]).mean()<0.80: continue
            accepted.append((xi,yi)); stamps.append(s)
        order=list(range(len(stamps))); rng.shuffle(order)
        combo_deal=[combos[i%len(combos)] for i in range(len(stamps))]
        # shuffle deal deterministically: rng permutation of combo multiset
        combo_deal=[combos[int(i)] for i in rng.permutation([i%len(combos) for i in range(len(stamps))])]
        for k,(xi,yi) in enumerate(accepted):
            s=stamps[k]
            bg=float(np.nanmedian(s[ANN]))
            sigma_pix=float(1.4826*np.nanmedian(np.abs(s[ANN]-bg)))
            ox,oy=float(rng.uniform(-0.5,0.5)),float(rng.uniform(-0.5,0.5))
            cx,cy=HALF+ox,HALF+oy
            prof,mag=combo_deal[k]
            ctrl={}
            for pn,_,_ in PROFILES:
                mm=measure(s,cx,cy,pn,sigma_pix,bg)
                ctrl[pn]=mm
            model,_g=models(cx,cy,prof)
            ftrue=float(10**((31.4-mag)/2.5))
            sinj=s+model*ftrue
            got=measure(sinj,cx,cy,prof,sigma_pix,bg)
            row=dict(tier=TIER,prog=PROG,image_id=im["image_id"],exptime=im["exptime"],scale_njy_per_unit=im["scale"],
                     stamp_id=k,x_px=xi,y_px=yi,offx_px=round(ox,4),offy_px=round(oy,4),profile=prof,mag_true=mag,
                     flux_true_njy=ftrue,sigma_pix_njy=sigma_pix,bg_njy=bg,
                     templ_flux=got["templ_flux"],templ_snr=got["templ_snr"],aper_flux=got["aper_flux"],aper_snr=got["aper_snr"],
                     peak_snr=got["peak_snr"],peak_off_as=got["peak_off_as"],
                     rec_primary=int(got["templ_snr"]>=5),rec_peak=int(got["peak_snr"]>=5))
            for pn,_,_ in PROFILES:
                row[f"ctrl_flux_{pn}"]=ctrl[pn]["templ_flux"]; row[f"ctrl_snr_{pn}"]=ctrl[pn]["templ_snr"]
                row[f"ctrl_aperflux_{pn}"]=ctrl[pn]["aper_flux"]; row[f"ctrl_apersnr_{pn}"]=ctrl[pn]["aper_snr"]
                row[f"ctrl_peaksnr_{pn}"]=ctrl[pn]["peak_snr"]
            row["ctrl_snr_assigned"]=ctrl[prof]["templ_snr"]
            rows.append(row)
        man.append(dict(tier=TIER,prog=PROG,image_id=im["image_id"],exptime=im["exptime"],scale_njy_per_unit=im["scale"],n_cal=im["n_cal"],key=im["key"],n_stamps=len(stamps),status="OK"))
        print(TIER,PROG,im["image_id"],"stamps",len(stamps),"tries",tries,flush=True)
        del im["arr"]
    R=pd.DataFrame(rows); R.to_csv(f"work/muse_eddington/results/inj_{TIER}_{PROG}.csv",index=False)
    pd.DataFrame(man).to_csv(f"work/muse_eddington/results/manifest_{TIER}_{PROG}.csv",index=False)
    print("WROTE",len(R),"rows; rec_primary overall",float(R.rec_primary.mean()) if len(R) else np.nan,flush=True)
    print(R.groupby(["profile","mag_true"]).rec_primary.agg(["size","mean"]).round(3).to_string(),flush=True)

if __name__=="__main__":
    main()
