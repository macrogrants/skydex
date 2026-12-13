import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np
FREQS=np.arange(3.0,80.0001,0.41)
def spectrum(t,y,w,filt,freqs=FREQS):
    # within-filter weighted demeaning of y and basis; chi0 from filter means
    filt=np.asarray(filt); uf=np.unique(filt)
    yw=y.copy(); chi0=0.0
    for f in uf:
        m=filt==f; wm=w[m].sum(); ym=(w[m]*y[m]).sum()/wm; yw[m]=y[m]-ym; chi0+=float((w[m]*(y[m]-ym)**2).sum())
    ph=2*np.pi*(freqs[:,None]*t[None,:]); C=np.cos(ph); S=np.sin(ph); del ph
    # demean basis per filter (weighted)
    for f in uf:
        m=(filt==f); wm=w[m].sum()
        C[:,m]-=((w[m]*C[:,m]).sum(axis=1,keepdims=True)/wm)
        S[:,m]-=((w[m]*S[:,m]).sum(axis=1,keepdims=True)/wm)
    Wyw=w*yw
    cc=(w[None,:]*C*C).sum(axis=1); ss=(w[None,:]*S*S).sum(axis=1); cs=(w[None,:]*C*S).sum(axis=1)
    cy=(Wyw[None,:]*C).sum(axis=1); sy=(Wyw[None,:]*S).sum(axis=1)
    det=cc*ss-cs*cs; ok=det>1e-12
    aa=np.where(ok,(cy*ss-sy*cs)/np.where(ok,det,1.0),0.0); bb=np.where(ok,(sy*cc-cy*cs)/np.where(ok,det,1.0),0.0)
    imp=np.where(ok,aa*cy+bb*sy,0.0); imp=np.clip(imp,0,None)
    return imp/max(chi0,1e-300),imp,aa,bb,chi0
def fit_at(t,y,w,filt,f):
    # returns dchi2, A_obs, a,b,chi0 using demeaned basis at single f
    pw,imp,aa,bb,chi0=spectrum(t,y,w,filt,np.array([f]))
    # model values at observed times (sinusoid part, demeaned basis approx): use raw cos/sin with a,b on demeaned basis -> fitted demeaned values
    # recompute: fitted = a*Cdem + b*Sdem
    filt=np.asarray(filt); C=np.cos(2*np.pi*f*t); S=np.sin(2*np.pi*f*t)
    Cd=C.copy(); Sd=S.copy()
    for ff in np.unique(filt):
        m=filt==ff; wm=w[m].sum(); Cd[m]-=(w[m]*C[m]).sum()/wm; Sd[m]-=(w[m]*S[m]).sum()/wm
    vals=aa[0]*Cd+bb[0]*Sd
    return float(imp[0]), float((vals.max()-vals.min())/2.0), float(aa[0]), float(bb[0]), float(chi0), vals
def best(t,y,w,filt):
    pw,imp,aa,bb,chi0=spectrum(t,y,w,filt); i=int(np.argmax(imp))
    vals=None
    # A_obs at best via fit_at logic
    d,A,a,b,c0,_=fit_at(t,y,w,filt,float(FREQS[i]))
    return dict(f_best=float(FREQS[i]),P_best=float(1.0/FREQS[i]),power=float(pw[i]),dchi2=float(imp[i]),A_obs=A,chi0=float(chi0),a=a,b=b,power_all=pw)
def top_peaks(power,freqs,npeak=5,minsep=2.0):
    order=np.argsort(power)[::-1]; ch=[]
    for i in order:
        if all(abs(freqs[i]-freqs[j])>=minsep for j in ch): ch.append(int(i))
        if len(ch)>=npeak: break
    return [(float(freqs[i]),float(1.0/freqs[i]),float(power[i])) for i in ch]
