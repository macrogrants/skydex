import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel verification of ALL TierP gate passers (15 <= cap 40) in visit-2 F158/F213 L2.
import sys, re, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_m13213excess")
import calcut
from common import read_remote_parquet_columns
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"
P=pd.read_parquet(f"{W}/passers_P.parquet")
print(f"pixel sample n={len(P)} (cap 40)",flush=True)
ex=pd.read_csv(f"{ROOT}/data/index/exposures_1055.csv").sort_values("start").reset_index(drop=True)
ex["filt_l"]=ex.filt.str.lower()
sizes={}
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if line.startswith("roman/public/1055/"):
        k=line.rstrip("\n").split("\t"); sizes[k[0]]=int(k[2])
def cat_exp_list(filt):
    return [e for e in ex[ex.filt==filt].exp.values if str(e).startswith("r0105502")]
print("visit2 F158 exps",cat_exp_list("F158")[:3],"... n=",len(cat_exp_list("F158")),flush=True)
print("visit2 F213 exps",cat_exp_list("F213")[:3],"... n=",len(cat_exp_list("F213")),flush=True)
cache={}
def nearest_in_exp(exp,detnum,filtl,ra,dec):
    kk=(exp,detnum,filtl)
    if kk not in cache:
        key=f"roman/public/1055/L4/{exp}_wfi{detnum:02d}_{filtl}_cat.parquet"
        if key not in sizes: return None
        cols,meta,nb=read_remote_parquet_columns(key,sizes[key],["ra","dec","x_psf","y_psf"])
        cache[kk]=(cols["ra"],cols["dec"],cols["x_psf"],cols["y_psf"])
    ras,decs,xs,ys=cache[kk]
    xy=np.c_[(np.asarray(ras)-ra)*np.cos(np.radians(dec)),np.asarray(decs)-dec]*3600.0
    d=np.hypot(xy[:,0],xy[:,1]); i=int(np.argmin(d))
    return float(xs[i]),float(ys[i]),float(d[i])
def meas(co):
    data=co["data"].astype(float); yy,xx=np.mgrid[0:data.shape[0],0:data.shape[1]]
    ann=(np.hypot(xx-15,yy-15)>=10)&np.isfinite(data)
    bg=float(np.nanmedian(data[ann])); sd=float(np.nanstd(data[ann]))
    cen=data[12:19,12:19]; peak=float(np.nanmax(cen)); pk=np.unravel_index(np.nanargmax(cen),cen.shape)
    off=float(np.hypot(pk[1]+12-15,pk[0]+12-15)); snr=(peak-bg)/sd if sd>0 else np.nan
    ap=np.hypot(xx-15,yy-15)<=3.0
    flux=float(np.nansum(data[ap]-bg))*float(co["njy_per_dn"])
    mag=31.4-2.5*np.log10(flux) if flux>0 else np.nan
    sat=int(np.nansum(data[12:19,12:19]*float(co["njy_per_dn"])>0))  # placeholder replaced below
    return bg,sd,peak,off,snr,mag
rows=[]; cuts={}
for n,r in P.iterrows():
    ra=float(r.ra); dec=float(r.dec)
    row=dict(ra=ra,dec=dec,stratum=str(r.stratum),nn=float(r.nn),cat_y=float(r.y),cat_y2=float(r.y2),
             m_f213=float(r.m_f213),m_f158=float(r.m_f158),sigmin=float(r.sigmin),r_arcmin=float(r.r_arcmin))
    okpeak=True; latent2ok=True; apmag={}; det_used={}
    for FILT in ["F158","F213"]:
        filtl=FILT.lower(); found=None
        for exp in cat_exp_list(FILT):
            best=None
            for detnum in range(1,19):
                try: got=nearest_in_exp(exp,detnum,filtl,ra,dec)
                except Exception as e: got=None
                if got and (best is None or got[2]<best[2]): best=(got[0],got[1],got[2],detnum)
            if best and best[2]<1.0: found=(exp,best); break
        if not found:
            row[f"status_{filtl}"]="no_cat_match_lt1as"; okpeak=False; latent2ok=False; continue
        exp,(xc,yc,sep,detnum)=found
        row[f"exp_{filtl}"]=exp; row[f"det_{filtl}"]=f"wfi{detnum:02d}"; row[f"catsep_{filtl}"]=sep
        row[f"x_{filtl}"]=xc; row[f"y_{filtl}"]=yc
        calkey=f"roman/public/1055/L2/{exp}_wfi{detnum:02d}_{filtl}_cal.asdf"
        try:
            co=calcut.fetch_cutout(None,None,int(round(xc)),int(round(yc)),half=15,want_dq=False,key=calkey)
        except Exception as e:
            row[f"status_{filtl}"]=f"fetch_fail:{type(e).__name__}"; okpeak=False; latent2ok=False; continue
        bg,sd,peak,off,snr,mag=meas(co); apmag[filtl]=mag
        row[f"snr_{filtl}"]=float(snr); row[f"off_{filtl}"]=float(off); row[f"apmag_{filtl}"]=float(mag)
        row[f"peak_{filtl}"]=float(peak-bg)
        row[f"satpeak_{filtl}"]=bool(np.nanmax(co["data"].astype(float)[12:19,12:19])>0 and float(np.nanmax(co["data"].astype(float)[12:19,12:19]*co["njy_per_dn"]))>5.9e7)
        cuts[(int(n),filtl)]=(co["data"].astype(float))
        good=bool(np.isfinite(snr) and snr>=5 and off<=3.0 and sep<1.0); okpeak=okpeak and good
        # latent2: preceding exposure on same detector (reverse time in exposures table)
        pos=int(ex.index[ex.exp==exp][0])
        if pos>0:
            pexp=str(ex.exp.iloc[pos-1]); pfilt=str(ex.filt_l.iloc[pos-1])
            row[f"predexp_{filtl}"]=pexp; row[f"predfilt_{filtl}"]=pfilt
            pkey=f"roman/public/1055/L2/{pexp}_wfi{detnum:02d}_{pfilt}_cal.asdf"
            try:
                pc=calcut.fetch_cutout(None,None,int(round(xc)),int(round(yc)),half=15,want_dq=False,key=pkey)
                pbg,psd,ppeak,poff,psnr,pmag=meas(pc)
                row[f"predapmag_{filtl}"]=float(pmag); row[f"predpeak_{filtl}"]=float(ppeak-pbg)
                lok2=bool(np.isfinite(pmag) and pmag>17.5); latent2ok=latent2ok and lok2
                row[f"latent2_{filtl}"]=bool(lok2)
                row[f"latent_frozenform_{filtl}"]=bool((ppeak-pbg)<0.5*(peak-bg))
            except Exception as e:
                row[f"predapmag_{filtl}"]=np.nan; latent2ok=False; row[f"latent2_{filtl}"]=False
                print(f"row{n} {filtl} predecessor FAIL {type(e).__name__} {e}",flush=True)
        else:
            row[f"latent2_{filtl}"]=True
        det_used[filtl]=detnum
        print(f"row{n} {filtl} exp={exp} det={detnum} sep={sep:.2f} snr={snr:.1f} off={off:.1f} apmag={mag:.2f}",flush=True)
    apc=(apmag.get("f158",np.nan)-apmag.get("f213",np.nan)) if len(apmag)==2 else np.nan
    row["ap_y"]=float(apc) if apc==apc else np.nan
    okap=bool(np.isfinite(apc) and apc>=0.0 and abs(apc-float(r.y))<=0.40)
    oknn=bool(float(r.nn)>=1.0)
    row["peak_pass"]=bool(okpeak); row["ap_pass"]=okap; row["nn_pass"]=oknn; row["latent2_pass"]=bool(latent2ok)
    row["pixel_pass"]=bool(okpeak and okap and oknn and latent2ok)
    rows.append(row); print(f"row{n} pixel_pass={row[chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)]} ap_y={row[chr(97)+chr(112)+chr(95)+chr(121)]}",flush=True)
R=pd.DataFrame(rows); R.to_csv(f"{W}/pixel_checks.csv",index=False)
print(f"pixel pass {int(R.pixel_pass.sum()) if len(R) else 0}/{len(R)} peak={int(R.peak_pass.sum())} ap={int(R.ap_pass.sum())} latent2={int(R.latent2_pass.sum())}",flush=True)
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
items=list(R.index[:12]); ncol=4; nrow=int(np.ceil(len(items)/ncol)) if items else 1
fig,axes=plt.subplots(nrow,ncol,figsize=(10,2.5*nrow)); axes=np.atleast_1d(axes).ravel()
for j,n in enumerate(items):
    ax=axes[j]; ax.axis("off")
    if (int(n),"f158") in cuts:
        data=cuts[(int(n),"f158")]; v=np.nanpercentile(data,[1,99.5])
        ax.imshow(data,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower"); ax.plot(15,15,"r+",ms=8)
    else:
        ax.set_facecolor("#cccccc"); ax.text(0.5,0.5,"no F158 cutout",ha="center",va="center",fontsize=9,transform=ax.transAxes)
    rr=R.loc[n]; ax.set_title(f"{rr.ra:.4f} {rr.dec:+.4f} pass={rr.pixel_pass}",fontsize=7)
for ax in axes[len(items):]: ax.axis("off")
fig.tight_layout(); fig.savefig(f"{W}/pixel_montage.png",dpi=110)
print("wrote pixel_checks.csv + pixel_montage.png",flush=True)
