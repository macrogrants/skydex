"""Synthetic barred/unbarred disk stamps, frozen design (RULES 2026-12-12), blind codes INJ-01..18.
Truth written to inject_truth.csv; scorer (05) is a separate script/run step.
usage: 04_inject_gen.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
os.makedirs("work/muse_barfrac/inject",exist_ok=True); rng=np.random.default_rng(20261212)
PX=0.055; yy,xx=np.mgrid[0:181,0:181]; X=(xx-90)*PX; Y=(yy-90)*PX
def conv_fft(a,sig_px):
    fy=np.fft.fftfreq(181)[:,None]; fx=np.fft.fftfreq(181)[None,:]; k=np.exp(-2*(np.pi**2)*(sig_px**2)*((fx**2+fy**2)))
    return np.real(np.fft.ifft2(np.fft.fft2(a)*k))
def model(barred,i):
    pa_disk=rng.uniform(0,180); e_disk=rng.uniform(0.1,0.5); q=1-e_disk; h=rng.uniform(0.45,0.85)
    th=np.radians(pa_disk); xr=X*np.cos(th)+Y*np.sin(th); yr=-X*np.sin(th)+Y*np.cos(th); rell=np.sqrt(xr**2+(yr/q)**2)
    img=np.exp(-rell/h)
    bulge_amp=rng.uniform(0.2,0.6); img=img+bulge_amp*np.exp(-(X**2+Y**2)/(2*0.25**2))
    off=0.0; bf=0.0; blen=0.0
    if barred:
        off=rng.uniform(0,70); bf=rng.uniform(0.25,0.45); blen=rng.uniform(0.6,1.2)*h*2
        thb=np.radians(pa_disk+off); xb=X*np.cos(thb)+Y*np.sin(thb); yb=-X*np.sin(thb)+Y*np.cos(thb)
        bar=np.exp(-(xb/(blen/2))**4-(yb/0.13)**2); bar=bar/np.max(bar)
        img=img*(1-bf)+ (img.max()+bulge_amp)*bf*bar*(0.7+0.3*np.exp(-np.hypot(X,Y)/h))
    img=conv_fft(img,1.4)
    # empirical r50 of noiseless model
    flat=np.sort(img.ravel())[::-1]; cum=np.cumsum(flat); r=np.hypot(X,Y).ravel(); order=np.argsort(-img.ravel()); cumr=np.cumsum(flat); half=cumr>=0.5*cumr[-1]; r50=float(np.sqrt(np.median(r[order][half]**2))) if np.any(half) else 0.7
    r50=float(np.clip(r50,0.45,1.1)); noise=rng.uniform(0.015,0.045); img=img/np.max(img)*1000.0
    img=img+rng.normal(0,noise*1000.0,img.shape)
    return img.astype("f4"),dict(pa_disk=pa_disk,e_disk=e_disk,h=h,bar_offset=off,bar_fluxfrac=bf,bar_len=blen,r50_cat=r50,noise=1000*noise)
kinds=[True]*9+[False]*9; rng.shuffle(kinds); rows=[]
for i,b in enumerate(kinds):
    code=f"INJ-{i+1:02d}"; img,pars=model(b,i); np.savez_compressed(f"work/muse_barfrac/inject/{code}.npz",s_f158=img,n_f158=np.array(3))
    rows.append(dict(code=code,truly_barred=bool(b),**pars))
pd.DataFrame(rows).to_csv("work/muse_barfrac/inject_truth.csv",index=False); print(pd.DataFrame(rows)[["code","truly_barred","e_disk","bar_offset","bar_fluxfrac","r50_cat"]].to_string(index=False))
