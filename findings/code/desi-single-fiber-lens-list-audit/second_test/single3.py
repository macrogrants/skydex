# (a), fair swap: light of an object at the line's redshift z_s (quasar templates with reddening + lines) is allowed in both models; the galaxy templates sit at z_f (pair) or at z_s (single object).
# D3 = chi2(pair) - chi2(single). Scrambled: z_s from a shifted wavelength, claimed line fitted freely in both.
import sys; sys.path.insert(0,'code')
from single2 import *
RS={'[NeV]':3426.85,'OII':3728.6,'[NeIII]':3869.86,'Hb':4862.68,'OIII5':5008.24,'Ha':6564.61,'NII':6585.27}; EBV=(0,.3,.8)
def red(w,z,e): return 10**(-0.4*e*2.74*np.clip((w/(1+z)/5500.),.2,3)**-1.2*1.0)     # SMC-like power law
def fits3(w,sq,y,o,z,pr,free,eb=EBV):
    ws=.68; G=E2(z,w,ws); G=np.vstack([G,pr]) if free else G; tf=T(o['zf'],w,ws); ts=T(z,w,ws); Gf=np.vstack([G,E(o['zf'],w,110,ws)]); b1=b2=(np.inf,0)
    for e in eb:
        q=TQ(z,w,ws)*red(w,z,e); q=q/np.abs(q).max(1)[:,None]; n=lambda t:t/np.abs(t).max(1)[:,None]
        c1=fit(proj(np.vstack([n(tf),q]),sq),Gf*sq,y)[0]; c2=fit(proj(np.vstack([n(ts),q]),sq),G*sq,y)[0]; b1=min(b1,(c1,e)); b2=min(b2,(c2,e))
    return b1,b2
def main(a,n):
    P=pickle.load(open('out/all.pkl','rb')); s,d=spectra(); w=d['wave']; out={}
    for i in [i for i in sorted(P) if i%n==a]:
        o=P[i]; iv=d['ivar'][i].astype(float)/o['k']; sq=np.sqrt(iv); y=d['flux'][i]*sq; pr=lineprof(w,o['L0'],o['lpar'],.68); rng=np.random.default_rng(6000+i); res=[]
        for scrm in (0,1):
            b=(-np.inf,); top=np.inf
            zz={}
            for nme,l in RS.items():
                f=1+scrm*rng.uniform(.01,.08)*rng.choice([-1,1]); z0=o['Lc']/(l*f)-1
                if z0<0.02 or abs(z0-o['zf'])<.003: continue
                p,q=fits3(w,sq,y,o,z0,pr,scrm,(.3,)); zz[nme]=(p[0]-q[0],z0); top=min(top,p[0])
            for nme in sorted(zz,key=lambda k:-zz[k][0])[:2]:          # the two best readings in detail
                for dv in (-120,0,120):
                    z=(1+zz[nme][1])*(1+dv/C)-1
                    if abs(z-o['zf'])<.003: continue
                    p,q=fits3(w,sq,y,o,z,pr,scrm)
                    if p[0]-q[0]>b[0]: b=(p[0]-q[0],nme,z,q[1],q[0],p[0])
            res.append(b+(top,))
        out[i]=res
        if len(out)%10==0: print(len(out),flush=True)
    pickle.dump(out,open(f'out/s3_{a}_{n}.pkl','wb'))
if __name__=='__main__': main(int(sys.argv[1]),int(sys.argv[2]))
