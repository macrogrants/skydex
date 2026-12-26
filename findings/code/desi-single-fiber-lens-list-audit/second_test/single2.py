# (a) again with every emission line as a possible reading and with galaxy and quasar templates at the single redshift
import sys; sys.path.insert(0,'code')
from summary import *
hq=fits.open('raw/templates/rrtemplate-qso-LOZ.fits')[0]; ql=hq.header['CRVAL1']+hq.header['CDELT1']*np.arange(hq.data.shape[1]); ql=10**ql if hq.header.get('LOGLAM',0) or ql[0]<10 else ql
def TQ(z,w,ws): return gaussian_filter1d(np.array([np.interp(w/(1+z),ql,v) for v in hq.data.astype(float)]),ws/(w[1]-w[0]),axis=1)
EX=dict(LINES,NeV1=3346.8,NeV2=3426.85,MgII=2799.1,HeII=4687.02); RD=[2799.1,3346.8,3426.85,3728.6,3869.86,3968.6,4102.89,4341.68,4364.44,4687.02,4862.68,4960.3,5008.24,5877.25,6302.05,6549.85,6564.61,6585.27,6718.29,6732.67,7137.77]
def E2(z,w,ws,sv=110):
    G=E(z,w,sv,ws); X=np.array([gauss(w,l*(1+z),v,ws) for l,v in ((3346.8,250),(3426.85,250),(2799.1,1000),(4687.02,250),(4862.68,900),(6564.61,900)) if w[0]+5<l*(1+z)<w[-1]-5]); return np.vstack([G,X]) if len(X) else G
def main(a,n):
    P=pickle.load(open('out/all.pkl','rb')); s,d=spectra(); w=d['wave']; dz=np.arange(-200,201,100)/C; out={}
    for i in [i for i in sorted(P) if i%n==a]:
        o=P[i]; ws=0.68; iv=d['ivar'][i].astype(float)/o['k']; sq=np.sqrt(iv); y=d['flux'][i]*sq; pr=lineprof(w,o['L0'],o['lpar'],ws); rng=np.random.default_rng(5000+i)
        q=proj(T(o['zf'],w,ws),sq); pair=fit(q,np.vstack([E2(o['zf'],w,ws),pr])*sq,y)[0]; res=[]
        for scrm in (0,1):
            b=(-np.inf,)
            for l in RD:
                f=1+scrm*rng.uniform(.01,.08)*rng.choice([-1,1]); z0=o['Lc']/(l*f)-1
                if z0<0: continue
                for z in (1+z0)*(1+dz)-1:
                    if abs(z-o['zf'])<0.003: continue
                    G=E2(z,w,ws); G=np.vstack([G,pr]) if scrm else G
                    for ty in 'GQ':
                        if ty=='Q' and not (0.05<z<1.9): continue
                        c=fit(proj(T(z,w,ws) if ty=='G' else TQ(z,w,ws),sq),G*sq,y)[0]
                        if pair-c>b[0]: b=(pair-c,z,l,ty)
            res.append(b)
        out[i]=res
        if len(out)%10==0: print(len(out),flush=True)
    pickle.dump(out,open(f'out/s2_{a}_{n}.pkl','wb'))
if __name__=='__main__': main(int(sys.argv[1]),int(sys.argv[2]))
