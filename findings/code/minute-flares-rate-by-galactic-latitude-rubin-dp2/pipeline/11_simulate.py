import numpy as np,pandas as pd,time,sys
W=int(sys.argv[1])
from scipy.spatial import cKDTree
from astropy.coordinates import SkyCoord
import astropy.units as u
t0=time.time(); r=np.random.default_rng(5); N=60000
nu={b:2.998e14/w for b,w in dict(u=.368,g=.480,r=.622,i=.754,z=.869,y=.973).items()}; B=lambda n:n**3/(np.exp(4.799e-11*n/1e4)-1); K={b:B(n)/B(nu['g']) for b,n in nu.items()}
N=110000; ii=np.arange(N)+.5; smax=np.sin(np.radians(20)); sd=-1+(1+smax)*ii/N; ra=(np.pi*(1+5**.5)*ii)%(2*np.pi); de=np.arcsin(sd); P=np.c_[np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),sd]; apt=41253/2*(1+np.sin(np.radians(20)))/N
e=pd.read_parquet('work/expo.parquet'); e=e[(e.n>=3)&~e.bad&e.err.notna()].sort_values('mjd').reset_index(drop=True)
R=2*np.sin(np.radians(.125)/2); L=cKDTree(e[['X','Y','Z']].values).query_ball_point(P,R,workers=4); ln=np.array([len(x) for x in L]); print('covered area deg2',round((ln>0).sum()*apt))
b=np.abs(SkyCoord(np.degrees(ra)*u.deg,np.degrees(de)*u.deg).galactic.b.deg); M=e.mjd.values; NN=e.night.values; E_=e.err.values; BD=e.band.astype(str).values; k_=np.array([K[x] for x in BD])
def tpl(t): # Davenport 2014, t in FWHM
    return np.where(t<-1,0,np.where(t<0,1+1.941*t-.175*t**2-2.246*t**3-1.125*t**4,.6890*np.exp(-1.6*t)+.3030*np.exp(-.2783*t)))
G=np.arange(16,24.01,.5); FW=(1,3,10); edges=[0,5,10,15,30,90]; out=np.zeros((5,3,len(G))); expo=np.zeros(5); area=np.zeros(5); nd=4
rec=[];r=np.random.default_rng(100+W)
for p in np.where(ln>0)[0][W::4]:
    pe=np.zeros((3,len(G))); px=0
    J=np.sort(L[p]); k=np.searchsorted(edges,b[p])-1; area[k]+=apt
    for n in np.unique(NN[J]):
        j=J[NN[J]==n]
        if len(j)<3: continue
        m=M[j]*1440; er=E_[j]; bd=BD[j]; kk=k_[j]; T=m[-1]-m[0]
        expo[k]+=apt*T/60; px+=apt*T/60
        for iw,w in enumerate(FW):
            tp=r.uniform(m[0],m[-1],nd); f=tpl((m[None]-tp[:,None])/w)*kk  # nd x visits
            for ig,g in enumerate(G):
                F=f*10**((23.9-g)/2.5)*1000; D=F>6*er; ok=np.zeros(nd,bool)
                if D.sum()<3: continue
                for bb in np.unique(bd):
                    q=bd==bb
                    if q.sum()<4 or bb=='y': continue
                    mq=m[q]
                    Fq,Dq,eq=F[:,q],D[:,q],er[q]; up=np.where(Dq,Fq,5*eq); a=Fq.argmax(1); pk=Fq[np.arange(nd),a]; 
                    ok|=(Dq.sum(1)>=3)&(pk>10*eq[a])&(pk/up.min(1)>2)&(pk/up[:,-1]>2)&(a<=q.sum()-3)&((Dq&(mq[None]>mq[a][:,None])&(mq[None]<mq[a][:,None]+60)&(Fq<pk[:,None]/2)&((pk[:,None]-Fq)>4*np.hypot(eq[a][:,None],eq[None]))).any(1))
                out[k,iw,ig]+=ok.sum()*apt*T/60/nd; pe[iw,ig]+=ok.sum()*apt*T/60/nd
    rec.append(np.r_[P[p],b[p],px,pe.ravel()])
np.save(f'work/recF{W}.npy',np.array(rec)); print(time.time()-t0)
