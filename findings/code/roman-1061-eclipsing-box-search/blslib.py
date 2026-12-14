import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np
FREQS=np.arange(3.5,80.0001,0.07)
NB=50
QBINS=(1,3,6)

def demean(y,w,filt):
    yd=y.copy(); chi0=0.0; means={}
    for f in np.unique(filt):
        m=filt==f; wm=w[m].sum(); ym=(w[m]*y[m]).sum()/wm; means[f]=ym
        yd[m]=y[m]-ym; chi0+=float((w[m]*yd[m]**2).sum())
    return yd,chi0,means

def bls_grid(t,y,w,filt,freqs=FREQS):
    """Binned BLS on per-filter demeaned y. Returns best dict + per-freq best SR."""
    yd,chi0,means=demean(y,w,filt)
    W=float(w.sum()); wy=w*yd
    best=dict(SR=-1.0,f_best=np.nan,q=np.nan,startbin=0,depth_grid=np.nan,n_in_grid=0)
    per_f=np.zeros(len(freqs))
    tt=t.astype(float)
    for fi,f in enumerate(freqs):
        b=((tt*f)%1.0*NB).astype(int)
        bw=np.bincount(b,weights=w,minlength=NB)
        by=np.bincount(b,weights=wy,minlength=NB)
        bc=np.bincount(b,minlength=NB).astype(float)
        bw2=np.concatenate([[0.0],np.cumsum(np.concatenate([bw,bw]))])
        by2=np.concatenate([[0.0],np.cumsum(np.concatenate([by,by]))])
        bc2=np.concatenate([[0.0],np.cumsum(np.concatenate([bc,bc]))])
        fbest=0.0
        for qb in QBINS:
            s=by2[qb:qb+NB]-by2[:NB]
            r=bw2[qb:qb+NB]-bw2[:NB]
            n_in=bc2[qb:qb+NB]-bc2[:NB]
            denom=r*(1.0-r/W)
            ok=(denom>1e-300)&(r>0)&(n_in>=2)&(r/W<0.9)
            sr=np.where(ok&(s>0), s*s/np.where(ok,denom,1.0), 0.0)
            j=int(np.argmax(sr))
            if sr[j]>fbest:
                fbest=float(sr[j])
                if sr[j]>best["SR"]:
                    best=dict(SR=float(sr[j]),f_best=float(f),q=float(qb/NB),startbin=int(j),
                              depth_grid=float(s[j]/r[j]) if r[j]>0 else np.nan,
                              n_in_grid=int(n_in[j]))
        per_f[fi]=fbest
    return best,per_f,chi0

def _in_mask(t,f,qfrac,startbin):
    phase=(t*f)%1.0
    start=startbin/NB
    return ((phase-start)%1.0)<qfrac, phase

def exact_fit(t,y,w,filt,f,qfrac,startbin):
    """Per-filter means + common faintward depth. Returns dict."""
    m_in,phase=_in_mask(t,f,qfrac,startbin)
    # within-filter weighted demeaning of y and indicator
    yd=y.copy(); ind=m_in.astype(float); idd=ind.copy()
    chi0=0.0
    for ff in np.unique(filt):
        m=filt==ff; wm=w[m].sum()
        ym=(w[m]*y[m]).sum()/wm; yd[m]=y[m]-ym; chi0+=float((w[m]*yd[m]**2).sum())
        im=(w[m]*ind[m]).sum()/wm; idd[m]=ind[m]-im
    denom=float((w*idd*idd).sum())
    if denom<=1e-300:
        return dict(D=0.0,sigma_D=np.inf,dchi2=0.0,chi0=float(chi0),n_in=int(m_in.sum()),
                    n_filt_in=0,n_cycles=0,in_mask=m_in)
    D=float((w*yd*idd).sum()/denom)
    dchi2=float(D*D*denom) if D>0 else -float(D*D*denom)
    sigD=float(1.0/np.sqrt(denom))
    cyc=np.floor(t[m_in]*f-(startbin/NB)).astype(int) if m_in.any() else np.array([],dtype=int)
    return dict(D=D,sigma_D=sigD,dchi2=dchi2,chi0=float(chi0),n_in=int(m_in.sum()),
                n_filt_in=int(len(np.unique(filt[m_in]))) if m_in.any() else 0,
                n_cycles=int(len(np.unique(cyc))) if len(cyc) else 0,
                in_mask=m_in,cycles_in=cyc)

def prescreen_ok(ex):
    return bool(ex["dchi2"]>=40 and ex["D"]>=0.15 and ex["D"]/max(ex["sigma_D"],1e-300)>=5
                and ex["n_in"]>=3 and ex["n_filt_in"]>=2 and ex["n_cycles"]>=2)

def prescreen_except_cycles(ex):
    return bool(ex["dchi2"]>=40 and ex["D"]>=0.15 and ex["D"]/max(ex["sigma_D"],1e-300)>=5
                and ex["n_in"]>=3 and ex["n_filt_in"]>=2)

def top_peaks(per_f,freqs,npeak=5,minsep=2.0):
    order=np.argsort(per_f)[::-1]; ch=[]
    for i in order:
        if all(abs(freqs[i]-freqs[j])>=minsep for j in ch): ch.append(int(i))
        if len(ch)>=npeak: break
    return [(float(freqs[i]),float(1.0/freqs[i]),float(per_f[i])) for i in ch]
