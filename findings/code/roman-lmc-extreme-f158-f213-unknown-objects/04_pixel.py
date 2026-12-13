import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel verification of frozen cap-60 sample (here all TierP passers if <=60)
# on 1006 L2 cutouts F158/F213: peak rule + aperture colour + neighbour guard
# + latent2 bright-star predecessor test (primary) + frozen-form latent.
import sys, re, json, numpy as np, pandas as pd
sys.path.insert(0,"code/lmc")
from common import read_remote_parquet_columns
import calcut
ROOT="the project root"; W=f"{ROOT}/work/muse_lmc213excess"
CAP=60
P=pd.read_csv(f"{W}/passers_P.csv")
sel=P.sort_values("sigmin_ir",ascending=False).head(CAP).copy().reset_index(drop=True)
print(f"pixel sample n={len(sel)} of TierP passers {len(P)}",flush=True)
VIS="01001001"; IDX="047"
catkeys={}; calkeys={}
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "public/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cat",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            k,_,sz=line.rstrip("\n").split("\t"); catkeys[(m.group(4),m.group(5))]=(k,int(sz))
    if "public/1006/L2/" in line and "_cal.asdf" in line:
        m=re.search(r"r01006(\d{8})(\d{3})(\d{3})_\d{4}_wfi(\d\d)_(f\d+)_cal",line)
        if m and m.group(1)==VIS and m.group(3)==IDX:
            calkeys[(m.group(4),m.group(5))]=line.rstrip("\n").split("\t")[0]
print("catkeys",len(catkeys),"calkeys",len(calkeys),flush=True)
times=json.load(open(f"{ROOT}/work/muse_lmcbe/exposure_times.json"))
FILTS08=["f062","f087","f106","f129","f146","f158","f184","f213"]
def det_order(det):
    tt={f:times.get(f"wfi{det}_{f}","") for f in FILTS08}
    return [k for k,v in sorted(tt.items(),key=lambda kv: kv[1]) if v], tt
srcpos={}
def src_xy(det,filt,ra,dec):
    kk=(det,filt)
    if kk not in srcpos:
        k,sz=catkeys[kk]
        c,_,_=read_remote_parquet_columns(k,sz,["ra","dec","x_psf","y_psf"])
        srcpos[kk]=(c["ra"],c["dec"],c["x_psf"],c["y_psf"])
    ras,decs,xs,ys=srcpos[kk]
    xy=np.c_[(ras-ra)*np.cos(np.radians(dec)),decs-dec]*3600
    i=int(np.argmin(np.hypot(xy[:,0],xy[:,1])))
    return float(xs[i]),float(ys[i]),float(np.hypot(xy[i,0],xy[i,1]))
def meas(co):
    data=co["data"]; yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
    ann=(np.hypot(xx-15,yy-15)>=10)&(np.isfinite(data))
    bg=float(np.nanmedian(data[ann])); sd=float(np.nanstd(data[ann]))
    cen=data[12:19,12:19]; peak=float(np.nanmax(cen)); pk=np.unravel_index(np.nanargmax(cen),cen.shape)
    off=float(np.hypot(pk[1]+12-15,pk[0]+12-15)); snr=(peak-bg)/sd if sd>0 else np.nan
    apmask=np.hypot(xx-15,yy-15)<=3.0
    flux=float(np.nansum((data[apmask]-bg)))*float(co["njy_per_dn"])
    mag=31.4-2.5*np.log10(flux) if flux>0 else np.nan
    return bg,sd,peak,off,snr,mag
def detnum(v):
    s=str(v)
    if s.startswith("wfi"): return s[3:]
    return f"{int(float(s)):02d}"
rows=[]; cuts={}
# 1006 covering detector by sky position via the read-only lmcbe sample
from scipy.spatial import cKDTree as _KD
def _unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
_samp=pd.read_parquet(f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet",columns=["det","ra","dec"])
_stree=_KD(_unit(_samp.ra.values,_samp.dec.values))
_rad2=2*np.sin(np.radians(2.0/3600)/2)
det1006={}; sampsep={}
for _n,_r in sel.iterrows():
    _d,_j=_stree.query(_unit([float(_r.ra)],[float(_r.dec)])[0],distance_upper_bound=_rad2)
    if np.isfinite(_d):
        det1006[_n]=f"{int(_samp.det.values[_j]):02d}"; sampsep[_n]=float(np.degrees(2*np.arcsin(min(_d/2,1)))*3600)
print(f"det1006 coverage {len(det1006)}/{len(sel)} sampsep={sampsep}",flush=True)

for n,r in sel.iterrows():
    det1018=detnum(r.det)
    if n not in det1006:
        row=dict(ra=float(r.ra),dec=float(r.dec),det=det1018,det1018=det1018,nn=float(r.nn),cat_c158_213=float(r.c158_213),cat_m158=float(r.m_f158),sigmin_ir=float(r.sigmin_ir),no_coverage=True,peak_pass=False,ap_pass=False,nn_pass=False,latent_pass=False,latent2_pass=False,pixel_pass=False,pixel_pass_frozenform=False)
        rows.append(row); print(f"row{n} NO 1006/047 coverage within 2 arcsec in lmcbe sample",flush=True); continue
    det=det1006[n]
    row=dict(ra=float(r.ra),dec=float(r.dec),det=det,det1018=det1018,sid=int(r.sid),nn=float(r.nn),cat_c158_213=float(r.c158_213),cat_m158=float(r.m_f158),sigmin_ir=float(r.sigmin_ir),sample_sep_as=float(sampsep.get(n,np.nan)))
    order,tt=det_order(det)
    okpeak=True; latentok=True; latent2ok=True; apmag={}
    for f in ["f158","f213"]:
        try:
            xc,yc,sep=src_xy(det,f,float(r.ra),float(r.dec))
            co=calcut.fetch_cutout(None,f"wfi{det}",int(round(xc)),int(round(yc)),half=15,key=calkeys[(det,f)])
            bg,sd,peak,off,snr,mag=meas(co); apmag[f]=mag
            row[f"peak_{f}"]=peak; row[f"snr_{f}"]=float(snr); row[f"off_{f}"]=off; row[f"catsep_{f}"]=sep; row[f"apmag_{f}"]=float(mag)
            cuts[(n,f)]=(co["x0"],co["y0"],co["data"])
            good=(snr>=5)&(off<=3.0)&(sep<1.0); okpeak=okpeak and bool(good)
            posi=order.index(f) if f in order else -1
            if posi>0:
                pf=order[posi-1]
                try:
                    pc=calcut.fetch_cutout(None,f"wfi{det}",int(round(xc)),int(round(yc)),half=15,key=calkeys[(det,pf)])
                    pdata=pc["data"]; pyy,pxx=np.mgrid[0:pdata.shape[0],0:pdata.shape[1]]
                    pann=(np.hypot(pxx-15,pyy-15)>=10)&(np.isfinite(pdata)); pbg=float(np.nanmedian(pdata[pann]))
                    ppeak=float(np.nanmax(pdata[12:19,12:19]))
                    row[f"pred_filt_{f}"]=pf; row[f"predpeak_{f}"]=ppeak-pbg; row[f"detpeak_{f}"]=peak-bg
                    lok=(ppeak-pbg)<0.5*(peak-bg); latentok=latentok and bool(lok); row[f"latent_{f}"]=bool(lok)
                    pb2,ps2,ppk2,poff2,psnr2,pmag2=meas(pc)
                    row[f"predapmag_{f}"]=float(pmag2)
                    lok2=bool(np.isfinite(pmag2) and pmag2>17.5)
                    row[f"latent2_{f}"]=lok2; latent2ok=latent2ok and lok2
                except Exception as ex:
                    row[f"latent_{f}"]=False; row[f"latent2_{f}"]=False; latentok=False; latent2ok=False; print(f"row{n} {f} pred FAIL {type(ex).__name__} {ex}",flush=True)
            else:
                row[f"latent_{f}"]=True; row[f"latent2_{f}"]=True
            print(f"row{n} {f} snr={snr:.1f} off={off:.1f} sep={sep:.2f} apmag={mag:.2f}",flush=True)
        except Exception as ex:
            row[f"snr_{f}"]=np.nan; okpeak=False; latentok=False; latent2ok=False; print(f"row{n} {f} FAIL {type(ex).__name__} {ex}",flush=True)
    apc=(apmag.get("f158",np.nan)-apmag.get("f213",np.nan)) if len(apmag)==2 else np.nan
    row["ap_c158_213"]=float(apc) if apc==apc else np.nan
    okap=bool(np.isfinite(apc) and apc>=0.0 and abs(apc-float(r.c158_213))<=0.40)
    oknn=bool(float(r.nn)>=1.0)
    row["peak_pass"]=bool(okpeak); row["ap_pass"]=okap; row["nn_pass"]=oknn; row["latent_pass"]=bool(latentok)
    row["latent2_pass"]=bool(latent2ok)
    row["pixel_pass"]=bool(okpeak and okap and oknn and latent2ok)
    row["pixel_pass_frozenform"]=bool(okpeak and okap and oknn and latentok)
    rows.append(row)
R=pd.DataFrame(rows); R.to_csv(f"{W}/pixel_checks.csv",index=False)
print(f"pixel primary pass {int(R.pixel_pass.sum()) if len(R) else 0}/{len(R)} peak={int(R.peak_pass.sum()) if len(R) else 0} ap={int(R.ap_pass.sum()) if len(R) else 0} nn={int(R.nn_pass.sum()) if len(R) else 0} latent2={int(R.latent2_pass.sum()) if len(R) else 0} frozenform={int(R.pixel_pass_frozenform.sum()) if len(R) else 0}",flush=True)
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
items=list(R.index[:12])
ncol=4; nrow=int(np.ceil(len(items)/ncol)) if items else 1
fig2,axes2=plt.subplots(nrow,ncol,figsize=(10,2.5*nrow)); axes2=np.atleast_1d(axes2).ravel()
for j,n in enumerate(items):
    ax=axes2[j]; ax.axis("off")
    if (n,"f158") in cuts:
        x0,y0,data=cuts[(n,"f158")]
        v=np.nanpercentile(data,[1,99.5]); ax.imshow(data,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
        ax.plot(15,15,"r+",ms=8)
    else:
        ax.set_facecolor("#cccccc"); ax.text(0.5,0.5,"no 1006/047\ncoverage",ha="center",va="center",fontsize=9,transform=ax.transAxes)
    rr=R.loc[n]; ax.set_title(f"{rr.ra:.4f} {rr.dec:+.4f} pass={rr.pixel_pass}",fontsize=7)
for ax in axes2[len(items):]: ax.axis("off")
fig2.tight_layout(); fig2.savefig(f"{W}/pixel_montage.png",dpi=110)
print("wrote pixel_checks.csv + pixel_montage.png")
