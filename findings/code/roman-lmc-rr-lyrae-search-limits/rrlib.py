import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0,HERE)
import vlib_copy as V  # copied from code/lmcvar/vlib.py (read-only source)
ROOT="."
S1=os.path.join(ROOT,"work/lmcvar/s1")
LC=os.path.join(ROOT,"work/lmc/lc")
WORK=os.path.join(ROOT,"work/muse_lmcrrlyr")
DM=18.48
MAG_LO,MAG_HI=19.0,20.6
COL_LO,COL_HI=-0.90,0.30
F_MIN,F_MAX=1.0/1.00,1.0/0.18   # search grid c/d
P_CLAIM_LO,P_CLAIM_HI=0.20,0.90
_colors=None
def colors():
    global _colors
    if _colors is None:
        c=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/colors.parquet"),columns=["det","sid","m_f062","m_f106","m_f158"])
        c["col"]=c.m_f062-c.m_f158
        _colors=c
    return _colors
def load_pool(det,date=1):
    st=pd.read_parquet(os.path.join(S1,f"{det}_d{date}_stars.parquet"))
    st=st[st.searched].copy()
    if date==1:
        st=st.merge(colors()[["det","sid","col","m_f062","m_f106","m_f158"]],on=["det","sid"],how="left")
        pool=st[(st.mag>=MAG_LO)&(st.mag<=MAG_HI)&(st.col>=COL_LO)&(st.col<=COL_HI)].copy()
    else:
        pool=st.copy()
    return st.reset_index(drop=True), pool.reset_index(drop=True)
def row_index(det,date=1):
    st=pd.read_parquet(os.path.join(S1,f"{det}_d{date}_stars.parquet"),columns=["sid"])
    return {int(s):i for i,s in enumerate(st.sid.values)}
def get_Q(det,good,date=1):
    inf=pd.read_csv(os.path.join(LC,f"{det}_d{date}_exposures.csv"))
    nu=V.Nuisance(inf,good)
    return nu.Q, nu.npar, nu
def freq_grid(T):
    return np.arange(F_MIN,F_MAX+0.5/(8*T),1.0/(8*T))
class GLSLite:
    def __init__(self,tg,Q,npar):
        self.t=tg; self.Q=Q; self.npar=npar
        T=tg.max()-tg.min(); self.T=T
        self.f=freq_grid(T)
        ph=2*np.pi*np.outer(tg,self.f)
        C=np.cos(ph); S=np.sin(ph)
        n0=(C*C).sum(0)+(S*S).sum(0)
        Cp=Q@C; Sp=Q@S
        self.Cp=Cp.astype("f4"); self.Sp=Sp.astype("f4")
        self.ret=((Cp*Cp).sum(0)+(Sp*Sp).sum(0))/n0
        self.CC=(Cp*Cp).sum(0); self.SS=(Sp*Sp).sum(0); self.CS=(Cp*Sp).sum(0)
        self.den=self.CC*self.SS-self.CS**2
    def best(self,y):
        # y (n,ngood) already nuisance-projected/missing=nan
        n=len(y); k=np.argmax(np.zeros(len(self.f)))  # placeholder
        bf=np.full(n,np.nan); bp=np.full(n,np.nan); bret=np.full(n,np.nan)
        nv=np.isfinite(y[:, :]).sum(1)
        for s0 in range(0,n,4000):
            sl=slice(s0,min(n,s0+4000)); yy=np.nan_to_num(y[sl]).astype("f4")
            YY=(yy.astype("f8")**2).sum(1)
            YC=yy@self.Cp; YS=yy@self.Sp
            p=(self.SS*YC**2+self.CC*YS**2-2*self.CS*YC*YS)/(self.den*np.maximum(YY,1e-30)[:,None])
            kk=np.argmax(p,axis=1); bf[sl]=self.f[kk]; bp[sl]=p[np.arange(len(kk)),kk]; bret[sl]=self.ret[kk]
        Z=(nv-self.npar)/2.0*bp/np.maximum(1-bp,1e-9)
        return dict(f=bf,p=bp,Z=Z,ret=bret)
def amp_at(tg,y,f,Q=None,nharm=1):
    # projected sinfit via vlib when Q given (dateB), else plain
    if Q is not None:
        c,_,_,nn=V.sinfit(tg,y,f,nharm=nharm,Q=Q)
    else:
        c,_,_,nn=V.sinfit(tg,y,f,nharm=nharm)
    return c, nn
def fit_proj(t,y,freqs,Q):
    if Q is None:
        # plain: prepend constant handled by caller sites that need it; here no constant (y mean ~0)
        cols=[]
        for j in range(freqs.shape[1]):
            ph=2*np.pi*freqs[:,j][:,None]*t[None]
            cols+=[np.cos(ph),np.sin(ph)]
        M=np.stack(cols,-1); ok=np.isfinite(y); y0=np.where(ok,y,0.0); Mw=M*ok[...,None]
        A=np.einsum("nek,nel->nkl",Mw,M); b=np.einsum("nek,ne->nk",Mw,y0)
        A+=1e-9*np.eye(2*freqs.shape[1])[None]*np.maximum(np.trace(A,axis1=1,axis2=2),1e-12)[:,None,None]
        c=np.linalg.solve(A,b[...,None])[...,0]
        rss=(np.where(ok,y0-np.einsum("nek,nk->ne",M,c),0)**2).sum(1)
        return c,rss,ok.sum(1)
    cols=[]
    for j in range(freqs.shape[1]):
        ph=2*np.pi*freqs[:,j][:,None]*t[None]
        cols+=[np.cos(ph)@Q,np.sin(ph)@Q]
    M=np.stack(cols,-1); ok=np.isfinite(y); y0=np.where(ok,y,0.0); Mw=M*ok[...,None]
    A=np.einsum("nek,nel->nkl",Mw,M); b=np.einsum("nek,ne->nk",Mw,y0)
    A+=1e-9*np.eye(2*freqs.shape[1])[None]*np.maximum(np.trace(A,axis1=1,axis2=2),1e-12)[:,None,None]
    c=np.linalg.solve(A,b[...,None])[...,0]
    rss=(np.where(ok,y0-np.einsum("nek,nk->ne",M,c),0)**2).sum(1)
    return c,rss,ok.sum(1)
def model_curve(c,mult,nph=200):
    ph=np.arange(nph)/nph; m=np.zeros((len(c),nph))
    for j,mu in enumerate(mult):
        m+=c[:,2*j][:,None]*np.cos(2*np.pi*mu*ph)[None]+c[:,2*j+1][:,None]*np.sin(2*np.pi*mu*ph)[None]
    return m
def shape_stats(m):
    nph=m.shape[1]; imin=m.argmin(1); imax=m.argmax(1)
    rise=((imax-imin)%nph)/nph; mid=(m.max(1)+m.min(1))/2
    return m.max(1)-m.min(1),rise,(m<mid[:,None]).mean(1)
def refine_features(tg,y,f0,T,Q,npar):
    n=len(y); best=np.full(n,np.inf); fb=np.array(f0,dtype="f8").copy()
    for d in np.linspace(-0.6,0.6,49)/T:
        ft=f0+d
        _,rss,_=fit_proj(tg,y,np.c_[ft,2*ft,3*ft],Q)
        up=rss<best; best[up]=rss[up]; fb[up]=ft[up]
    c4,rss4,nn=fit_proj(tg,y,fb[:,None]*np.arange(1,5)[None],Q)
    A=np.hypot(c4[:,0::2],c4[:,1::2]); phi=np.arctan2(-c4[:,1::2],c4[:,0::2])
    m1=model_curve(c4,[1,2,3,4]); p2p,rise,w50=shape_stats(m1)
    dof=np.maximum(nn-npar-8,1); sres=np.sqrt(rss4/dof)
    # 2P odd terms
    mult=np.array([0.5,1,1.5,2,2.5,3])
    c6,rss6,_=fit_proj(tg,y,fb[:,None]*mult[None],Q)
    c3e,rss3e,_=fit_proj(tg,y,fb[:,None]*np.array([1,2,3])[None],Q)
    Fodd=((rss3e-rss6)/6)/(rss6/np.maximum(nn-npar-12,1))
    m2=model_curve(c6,[1,2,3,4,5,6]); nph=m2.shape[1]; h=nph//2; q=nph//4
    imin=m2.argmin(1); roll=np.array([np.roll(m2[i],-imin[i]) for i in range(n)])
    min1=roll[:,0]; min2=roll[:,q:3*q].min(1); max1=roll[:,:h].max(1); max2=roll[:,h:].max(1)
    top=np.maximum(max1,max2)
    p2p2,_,w50_2=shape_stats(m2)
    s2=A[:,1]/np.maximum(sres*np.sqrt(2.0/np.maximum(nn,1)),1e-12)
    return dict(f_ref=fb,A1=A[:,0],A2=A[:,1],R21=A[:,1]/np.maximum(A[:,0],1e-12),phi21=(phi[:,1]-2*phi[:,0])%(2*np.pi),
                p2p=p2p,rise=rise,w50=w50,sres=sres,Fodd=Fodd,depth1=top-min1,depth2=top-min2,p2p_2P=p2p2,w50_2P=w50_2,s2=s2,nn=nn)
