"""Synthetic disc injection response on real stamps (RULES.md).
For each OK F158 stamp: build (a) pure exponential disc and (b) disc + compact
central core (35% of flux in a PSF Gaussian), at the stamp catalogue
ellipticity and r50pix scale, convolved with a Gaussian PSF sigma=1.3px,
scaled to the stamp r<=0.8 flux, then recompute Cpix16/Cpix40.
Reports separation of the injected populations against real ranked/control Cpix.
usage: 07_inject.py  outputs work/muse_expdisk/injections.csv, injections.txt"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
HALF=90; N=181
X=pd.read_csv("work/muse_expdisk/pixstats.csv"); T=pd.read_csv("work/muse_expdisk/targets.csv")
ell=dict(zip(T.code,T.ellipticity)); kind=dict(zip(T.code,T.kind))
yy,xx=np.mgrid[0:N,0:N]; r=np.hypot(xx-HALF,yy-HALF)*0.055
def conv_gauss(a,sig=1.3):
    fy=np.fft.fftfreq(N)[:,None]; fx=np.fft.fftfreq(N)[None,:]
    H=np.exp(-2*(np.pi**2)*(sig**2)*(fx**2+fy**2))
    return np.real(np.fft.ifft2(np.fft.fft2(a)*H))
def cpix(I):
    def fr(rr): return float(I[r<=rr].sum())
    return fr(0.16)/max(fr(0.80),1e-30), fr(0.40)/max(fr(0.80),1e-30)
rows=[]
for _,row in X[X.status=="OK"].iterrows():
    code=row.code; z=np.load("work/muse_expdisk/stamps/%s.npz"%code); st=z["s_f158"].astype(float)
    bg=np.nanmedian(st[(r>=3.0)&(r<=4.9)]); I=np.where(np.isfinite(st),st,bg)-bg
    flux80=float(np.clip(I,0,None)[r<=0.80].sum())
    if flux80<=0: continue
    e=float(np.clip(ell.get(code,0.3),0,0.9)); q=max(1-e,0.15)
    h=max(float(row.r50pix)/1.678,0.08)  # arcsec exponential scale from stamp r50
    # PA from second moments of clipped stamp within r<=2
    m=(r<=2.0); w=np.clip(I,0,None)*m
    if w.sum()>0:
        cx=(w*xx).sum()/w.sum()-HALF; cy=(w*yy).sum()/w.sum()-HALF
        dx=(xx-HALF-cx); dy=(yy-HALF-cy)
        mu20=(w*dx*dx).sum()/w.sum(); mu02=(w*dy*dy).sum()/w.sum(); mu11=(w*dx*dy).sum()/w.sum()
        pa=0.5*np.arctan2(2*mu11,mu20-mu02)
    else: cx=cy=0.0; pa=0.0
    dx=(xx-HALF-cx)*0.055; dy=(yy-HALF-cy)*0.055
    xp=dx*np.cos(pa)+dy*np.sin(pa); yp=-dx*np.sin(pa)+dy*np.cos(pa)
    rell=np.sqrt(xp**2+(yp/q)**2)
    disc=np.exp(-rell/h)
    for name,corefrac in [("pure_disc",0.0),("disc_plus_core",0.35)]:
        model=disc.copy()
        if corefrac>0:
            psf=np.exp(-(dx**2+dy**2)/(2*0.0715**2))  # sigma 1.3px = 0.0715 arcsec, unscalled core before conv
            # scale core so core/disc total ratio = corefrac/(1-corefrac) within r<=3
            mm=r<=3.0
            model=disc*(disc[mm].sum()) + psf*(psf[mm].sum())*(corefrac/(1-corefrac))*(disc[mm].sum()/max(psf[mm].sum(),1e-30))
            model=disc + psf*(corefrac/(1-corefrac))*(disc[mm].sum()/max(psf[mm].sum(),1e-30))
        model=conv_gauss(model,1.3)
        # scale to flux80 within r<=0.8 (positive part)
        tot=float(np.clip(model,0,None)[r<=0.80].sum())
        if tot<=0: continue
        model=model*(flux80/tot)
        c16,c40=cpix(np.clip(model,0,None))
        rows.append(dict(code=code,prog=row.prog,kind=kind.get(code),model=name,h_arcsec=h,e_cat=e,Cpix16_inj=c16,Cpix40_inj=c40,Cpix16_real=float(row.Cpix16),Cpix40_real=float(row.Cpix40)))
D=pd.DataFrame(rows); D.to_csv("work/muse_expdisk/injections.csv",index=False)
lines=[]
for name,g in D.groupby("model"):
    lines.append("%s n=%d Cpix16 med=%.3f q16-q84=%.3f-%.3f Cpix40 med=%.3f"%(name,len(g),g.Cpix16_inj.median(),g.Cpix16_inj.quantile(0.16),g.Cpix16_inj.quantile(0.84),g.Cpix40_inj.median()))
for k,g in D[D.model=="pure_disc"].groupby("kind"):
    lines.append("pure_disc on %s stamps: Cpix16 med=%.3f real med=%.3f"%(k,g.Cpix16_inj.median(),g.Cpix16_real.median()))
# separability: fraction pure with Cpix16 < disc_plus_core median, and vice versa
if len(D):
    mp=D[D.model=="pure_disc"].Cpix16_inj; mc=D[D.model=="disc_plus_core"].Cpix16_inj
    lines.append("pure below core-median Cpix16: %.2f ; core above pure-median: %.2f"%((mp<mc.median()).mean(),(mc>mp.median()).mean()))
open("work/muse_expdisk/injections.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
