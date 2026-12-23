"""Probable pulsating white dwarfs: check of each period.
  python check_cycles.py                every star: size of the wave and time of its peak, in Gaia and in ZTF separately (seconds)
  python check_cycles.py J0648+3414     blind search of one star, 2 to 90 minutes: both surveys together, 8 shuffled copies, then each survey alone (about two minutes, needs finufft)
Times are barycentric (TDB). Magnitudes are relative to the star's median in each band."""
import sys,glob,numpy as np,pandas as pd
P={'J0648+3414':207.050007,'J1716+1807':247.310340,'J1911+3357':254.339135,'J0913+7047':256.717754,'J1912+1908':259.103049,'J2048+1144':261.033783,'J1115+0915':263.724230,'J2338+5046':276.439736,'J0438-1909':279.737643,'J0827+3004':285.803671,'J0909-0927':291.531535,'J1828+3918':303.216576,'J0602+1543':312.731273,'J0323-0659':314.502643,'J0443-0704':317.480867,'J1439+2855':326.865384,'J1111+5105':328.989870,'J2219+2323':341.125029,'J0924+5149':343.898900,'J0841+2331':363.040702,'J0411+5102':414.694858,'J0131+0222':462.140953,'J0021+0831':569.639091}
D=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(sys.path[0]+'/epochs_*.csv'))]); T0=58600.
def bands(d):
    B={}
    for b,g in d.groupby('band'):
        y=g.mag.values; k=abs(y-np.median(y))<5*1.4826*np.median(abs(y-np.median(y))); B[b]=(g.mjd_tdb.values[k]-T0,y[k],1/(g.err.values[k]**2+.01**2))
    return B
def fit(t,y,w,f):
    X=np.c_[np.ones(len(t)),np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]; W=np.sqrt(w)[:,None]; c=np.linalg.lstsq(X*W,y*W[:,0],rcond=None)[0]; r=y-X@c; s=(w*r*r).sum(); C=np.linalg.inv((X*W).T@(X*W))*s/(len(t)-3); A=np.hypot(c[1],c[2]); e=np.sqrt((C[1,1]+C[2,2])/2)
    return A,e,(np.arctan2(-c[2],-c[1])/2/np.pi)%1,len(t)*np.log((w*(y-np.average(y,weights=w))**2).sum()/s)
def peaks(B,f):
    R={b:fit(*v,f) for b,v in B.items()}; z=sum(np.exp(2j*np.pi*R[b][2])*(R[b][0]/R[b][1])**2 for b in 'gr' if b in R); return R,(R['G'][2]-np.angle(z)/2/np.pi+.5)%1-.5,np.hypot(R['G'][1]/R['G'][0],1/np.sqrt(sum((R[b][0]/R[b][1])**2 for b in 'gr' if b in R)))/2/np.pi
def search(B,seed=0):
    import finufft; df=6e-5; F0=16.; NF=int(704/df); F=F0+df*np.arange(NF); rng=np.random.default_rng(seed)
    nu=lambda t,c,m: finufft.nufft1d1((2*np.pi*m*((df*t)%1))%(2*np.pi),(c*np.exp(-2j*np.pi*((m*(F0+df*(NF//2))*t)%1))).astype(complex),NF,isign=-1,eps=1e-7)
    Q={}
    for b,(t,y,w) in B.items(): w=w/w.sum(); W1=nu(t,w,1); W2=nu(t,w,2); c,s=W1.real,-W1.imag; CC=.5*(1+W2.real)-c*c; SS=.5*(1-W2.real)-s*s; CS=-.5*W2.imag-c*s; Q[b]=(w,CC,SS,CS,np.maximum(CC*SS-CS**2,1e-9))
    def gain(b,y): t=B[b][0]; w,CC,SS,CS,D=Q[b]; y=y-(w*y).sum(); y=y/np.sqrt((w*y*y).sum()); A=nu(t,w*y,1); a,q=A.real,-A.imag; return -len(t)*np.log(1-np.clip((SS*a*a+CC*q*q-2*CS*a*q)/D,0,.9999))
    S=sum(gain(b,B[b][1]) for b in B); j=S.argmax(); day=np.zeros(NF,bool)
    for s in (-3,-2,-1,1,2,3): day|=abs(F-F[j]-s*1.0027379)<.05
    far=(abs(F-F[j])>.05)&~day; return 86400/F[j],S[j],S[day].max(),S[far].max(),max(sum(gain(b,rng.permutation(B[b][1])) for b in B).max() for _ in range(8)),[(86400/F[Q_.argmax()],Q_.max()) for Q_ in (gain('G',B['G'][1]),sum(gain(b,B[b][1]) for b in B if b!='G'))]  # alone= Gaia, ZTF
if __name__=='__main__':
    if len(sys.argv)>1:
        r=search(bands(D[D.star==sys.argv[1]])); print('%s: best period %.4f s, strength %.0f; best copy a few cycles a day away %.0f; best elsewhere %.0f; highest in 8 shuffled copies %.0f'%((sys.argv[1],)+r[:5])); print('Gaia alone: %.4f s (strength %.0f); ZTF alone: %.4f s (strength %.0f)'%(r[5][0]+r[5][1])); sys.exit()
    print('star         period_s   half size, 0.001 mag: Gaia        ZTF g        ZTF r     Gaia peak minus ZTF peak (cycles)')
    for s,p in P.items():
        R,d,e=peaks(bands(D[D.star==s]),86400/p); print(f'{s} {p:10.4f}'+' '*22+'   '.join(f'{1000*R[b][0]:5.1f} +- {1000*R[b][1]:3.1f}' for b in 'Ggr' if b in R)+f'      {d:+.3f} +- {e:.3f}')
