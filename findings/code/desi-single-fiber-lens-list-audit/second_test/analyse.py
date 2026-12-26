import sys; sys.path.insert(0,'code')
from lib import *
from scipy.ndimage import median_filter
import pickle
ELN=[('OII1',),('OII2',),('NeIII',),('Hg',),('Hb',),('OIII1','OIII2'),('OI',),('Ha',),('NII1','NII2'),('SII1',),('SII2',)]
RAT={('OIII1','OIII2'):(1/2.98,1.),('NII1','NII2'):(1/3.05,1.)}
def E(z,w,sv,ws):
    G=[]
    for g in ELN:
        rr=RAT.get(g,(1.,)); G.append(sum(r*gauss(w,LINES[k]*(1+z),sv,ws) for r,k in zip(rr,g)))
    G=np.array(G); return G[[(w[0]+5<LINES[g[-1]]*(1+z)<w[-1]-5) for g in ELN]]
def proj(t,sq):                      # whitened orthonormal basis of the templates
    q,_=np.linalg.qr((t*sq).T); return q
def fit(q,G,y):                      # free templates + non-negative lines; returns chi2, line amplitudes, residual
    y1=y-q@(q.T@y)
    if len(G)==0: return y1@y1,np.zeros(0),y1
    G1=G.T-q@(q.T@G.T); n=np.sqrt((G1**2).sum(0)); ok=n>1e-9*np.sqrt((G.T**2).sum(0))+1e-12
    x=np.zeros(len(G)); H=G1[:,ok]/n[ok]; a,_=nnls(H.T@H,H.T@y1) if False else nnls_g(H,y1)
    x[ok]=a/n[ok]; r=y1-G1@x; return r@r,x,r
def nnls_g(H,y):                     # solve through the small normal equations (Cholesky), fast
    A=H.T@H+1e-9*np.eye(H.shape[1]); L=np.linalg.cholesky(A); return nnls(L.T,np.linalg.solve(L,H.T@y))
SV=(50,100,200)
def lineprof(w,L0,best,ws):          # claimed line profile, doublet
    sv,ra,dv,kind=best; l=L0*(1+dv/C)
    if kind=='d': k=l/3728.6; p=gauss(w,LINES['OII1']*k,sv,ws)+ra*gauss(w,LINES['OII2']*k,sv,ws); return p/(1+ra)
    return gauss(w,l,sv,ws)
def linefit(w,r,iv,L0,ws):           # local fit: doublet against one Gaussian
    m=np.abs(w-L0)<45; x=w[m]; sq=np.sqrt(iv[m]); y=r[m]*sq; P=np.linalg.qr(np.array([sq,sq*(x-L0)]).T)[0]; y=y-P@(P.T@y); out={}
    for kind,svs,ras in (('d',(20,35,50,70,95,130,170,220,280,350),(0.35,0.6,0.9,1.2,1.45)),('s',(20,35,50,70,95,130,170,220,280,350,430,520),(0,))):
        b=(-1,None,0)
        for sv in svs:
            for ra in ras:
                for dv in range(-200,201,20):
                    g=lineprof(x,L0,(sv,ra,dv,kind),ws)*sq; g=g-P@(P.T@g); n=g@g
                    if n<=0: continue
                    a=(g@y)/n
                    if a>0 and a*a*n>b[0]: b=(a*a*n,(sv,ra,dv,kind),a)
        out[kind]=b
    return out
# partner groups: (names or wavelengths, ratios, sign)
P_HA=[(('NII1','NII2'),(1/3.05,1)),(('SII1',),(1,)),(('SII2',),(1,)),(('Hb',),(1,)),(('OIII1','OIII2'),(1/2.98,1)),(('OII1','OII2'),(0.8,1))]
PART={'Ha':P_HA,'NII':[(('Ha',),(1,))]+[(('NII1',),(1,))]+P_HA[1:],'OIII5':[(('OIII1',),(1,)),(('Hb',),(1,)),(('Ha',),(1,)),(('NII1','NII2'),(1/3.05,1)),(('OII1','OII2'),(0.8,1))],
 'OIII4':[(('OIII2',),(1,)),(('Hb',),(1,)),(('Ha',),(1,)),(('NII1','NII2'),(1/3.05,1)),(('OII1','OII2'),(0.8,1))],'Hb':[(('OIII1','OIII2'),(1/2.98,1)),(('Ha',),(1,)),(('NII1','NII2'),(1/3.05,1)),(('OII1','OII2'),(0.8,1))]}
POII=[((3869.86,),(1,),1),((4341.68,),(1,),1),((4862.68,),(1,),1),((4960.30,5008.24),(1/2.98,1),1),((2796.35,2803.53),(1,0.8),-1),((2344.21,2374.46,2382.76),(.8,.5,1),-1),((2586.65,2600.17),(.8,1),-1)]
VETO={'OIII5':('OIII1',1/2.98),'OIII4':('OIII2',2.98),'NII':('NII1',1/3.05)}
DV=np.arange(-150,151,25)
class MF:                            # matched filter over the whole residual
    def __init__(s,w,r,iv,sv,ws):
        s.w0=w[0]; s.d=w[1]-w[0]; s.n=len(w); r=r-median_filter(r,151); s.a=np.zeros(s.n); s.e=np.full(s.n,np.inf)
        for lo in range(0,s.n,400):  # width in pixels changes slowly
            c=w[min(lo+200,s.n-1)]; sg=np.sqrt((c*sv/C)**2+ws**2)/s.d; h=int(5*sg)+2; k=np.exp(-0.5*(np.arange(-h,h+1)/sg)**2); k/=k.sum()*s.d
            i0,i1=max(lo-h,0),min(lo+400+h,s.n); num=np.convolve((r*iv)[i0:i1],k,'same'); den=np.convolve(iv[i0:i1],k*k,'same')
            j=slice(lo,min(lo+400,s.n)); q=slice(lo-i0,lo-i0+j.stop-lo); s.a[j]=num[q]/np.maximum(den[q],1e-30); s.e[j]=np.where(den[q]>0,1/np.sqrt(np.maximum(den[q],1e-30)),np.inf)
        sn=np.where(np.isfinite(s.e),s.a/s.e,0); mad=1.4826*median_filter(np.abs(sn),401); s.sc=np.maximum(mad,1); s.e=s.e*s.sc
        fr=np.convolve((iv>0).astype(float),np.ones(9)/9,'same'); s.e[fr<0.7]=np.inf; s.e[:15]=np.inf; s.e[-15:]=np.inf
    def at(s,l):
        i=np.rint((l-s.w0)/s.d).astype(int); g=(i>=0)&(i<s.n); i=np.clip(i,0,s.n-1); e=np.where(g,s.e[i],np.inf); return s.a[i],e
def score(mf,zL,groups,lam,veto=None,F0=0):
    """lam: per group array (nscr,nlines) of rest wavelengths. returns best sum of squared positive S/N per scramble and the S/N per group"""
    sh=(1+zL)*(1+DV/C); tot=0; sns=[]
    for (rat,sg),L in zip(groups,lam):
        num=0; den=0
        for j,r in enumerate(rat):
            a,e=mf.at(L[:,j,None]*sh[None]); num=num+r*a/e**2; den=den+(r/e)**2
        sn=sg*num/np.sqrt(np.maximum(den,1e-300)); sn=np.where(den>0,sn,0); sns.append(sn); tot=tot+np.clip(sn,0,None)**2
    if veto is not None:
        a,e=mf.at(veto[0][:,None]*sh[None]); bad=(a-veto[1]*F0)/e < -3; tot=np.where(bad&np.isfinite(e),0,tot)
    k=tot.argmax(1); I=np.arange(len(k)); return tot[I,k],np.array([x[I,k] for x in sns])
def scr(rng,L,n):                    # first row true, the rest shifted by 1 to 8 percent either way
    f=1+rng.uniform(0.01,0.08,(n,len(L)))*rng.choice([-1,1],(n,len(L))); f[0]=1; return np.array(L)[None]*f
FORE={'[NeIII]3870':3869.86,'[NeIII]3969':3968.59,'Hd':4102.89,'Hg':4341.68,'[OIII]4364':4364.44,'HeII4687':4687.02,'[ArIV]4741':4741.45,'Hb':4862.68,'[OIII]4960':4960.30,'[OIII]5008':5008.24,'[NI]5200':5200.53,'[NII]5756':5756.24,'HeI5877':5877.25,'[OI]6302':6302.05,'[OI]6365':6365.54,'[NII]6550':6549.85,'Ha':6564.61,'[NII]6585':6585.27,'HeI6680':6679.99,'[SII]6718':6718.29,'[SII]6732':6732.67,'HeI7067':7067.14,'[ArIII]7138':7137.77,'[OII]7322':7321.94,'[OII]7332':7332.21,'[ArIII]7753':7753.24,'[SIII]9071':9071.1,'HI9017':9017.4,'HI9232':9231.5}
STRONG=('Hb','[OIII]4960','[OIII]5008','[NII]6550','Ha','[NII]6585','[SII]6718','[SII]6732')
def single(w,sq,y,zlist,extra,ws):   # best one-redshift fit over a list of redshifts
    b=(np.inf,)
    for z in zlist:
        if z<-0.002: continue
        q=proj(T(z,w,ws),sq)
        for sv in (70,160):
            G=E(z,w,sv,ws)*sq
            if extra is not None: G=np.vstack([G,extra*sq])
            c,x,_=fit(q,G,y)
            if c<b[0]: b=(c,z,sv)
    return b
def one(w,f,iv,zf,zb,ws,seed,nscr=1000,nsing=1,do_a=True):
    rng=np.random.default_rng(seed); L0=3728.6*(1+zb); o={'L0':L0,'zf':zf,'zb':zb}; sq=np.sqrt(iv); y=f*sq; t=T(zf,w,ws); q=proj(t,sq); lm=np.abs(w-L0)<8
    b=min(((fit(q,np.vstack([E(zf,w,sv,ws),gauss(w,L0,100,ws)])*sq,y),sv) for sv in SV),key=lambda v:v[0][0]); (c,x,r),svf=b
    k=max(c/((iv>0).sum()-22),1e-9); iv=iv/k; sq=np.sqrt(iv); y=f*sq; o['k']=k
    G=E(zf,w,svf,ws); rr=np.where(iv>0,r/np.maximum(np.sqrt(iv*k),1e-30),0)+x[-1]*gauss(w,L0,100,ws)   # residual with the claimed line left in
    lf=linefit(w,rr,iv,L0,ws); o['dchi_d'],o['dchi_s']=lf['d'][0],lf['s'][0]; best=lf['d'][1] if lf['d'][0]>=lf['s'][0] else lf['s'][1]
    if best is None: best=(100,1.,0,'d')
    o['lpar']=best; o['flux']=max(lf['d'][2],lf['s'][2]); pr=lineprof(w,L0,best,ws); q=proj(t,sq)
    pair,x,r=fit(q,np.vstack([G,pr])*sq,y); noline,_,_=fit(q,G*sq,y); o['chi_pair']=pair; o['dchi_line']=noline-pair
    res=np.where(iv>0,r/np.maximum(sq,1e-30),0); sv=float(np.clip(best[0],40,250)); mf=MF(w,res,iv,sv,ws); o['res']=(res+0).astype('f4'); Lc=L0*(1+best[2]/C); o['Lc']=Lc
    mf2=MF(w,rr,iv,sv,ws); 
    # foreground lines seen
    rf=np.where(iv>0,(y-q@(q.T@y))/np.maximum(sq,1e-30),0); mfg=MF(w,rf,iv,120.,ws); o['fsn']={n:float((lambda a,e:a[0]/e[0])(*mfg.at(np.array([FORE[n]*(1+zf)])))) for n in STRONG}; a,e=mfg.at(np.array([3728.6*(1+zf)])); o['fsn']['[OII]']=float(a[0]/e[0])
    # (c)
    FL=np.array(list(FORE.values())); dv=(Lc/(1+zf)/FL-1)*C; j=np.abs(dv).argmin(); o['c']=(list(FORE)[j],float(dv[j]))
    sf=FL[None]*(1+rng.uniform(0.01,0.08,(nscr,len(FL)))*rng.choice([-1,1],(nscr,len(FL)))); o['c_scr']=np.abs((Lc/(1+zf)/sf-1)*C).min(1).astype('f4'); o['c_scrname']=np.abs(Lc/(1+zf)/sf-1).argmin(1)
    # (b)
    o['b']={}; allscr=[]
    for n in PART:
        zL=Lc/READ[n]-1
        if zL<0: continue
        gr=[(rt,1) for _,rt in PART[n]]; lam=[scr(rng,[LINES[m] for m in nm],nscr+1) for nm,_ in PART[n]]; v=None
        if n in VETO:
            nm,rt=VETO[n]; gi,ji=[(a,g[0].index(nm)) for a,g in enumerate(PART[n]) if nm in g[0]][0]; v=(lam[gi][:,ji],rt)
        s,sn=score(mf,zL,gr,lam,v,o['flux']); o['b'][n]=(float(s[0]),zL,sn[:,0].round(1).tolist()); allscr.append(s[1:])
    o['b_scr']=np.max(allscr,0).astype('f4') if allscr else np.zeros(nscr,'f4')
    lam=[scr(rng,L,nscr+1) for L,_,_ in POII]; s,sn=score(mf,Lc/3728.6-1,[(rt,sg) for _,rt,sg in POII],lam); o['oii']=(float(s[0]),float((s[1:]>=s[0]).mean()),sn[:,0].round(1).tolist()); o['oii_scr']=s[1:].astype('f4')
    # (a)
    dz=np.arange(-300,301,100)/C; o['a']={}
    for n,l in (READ.items() if do_a else []):
        z0=Lc/l-1
        if z0<0: continue
        b=single(w,sq,y,[z for z in (1+z0)*(1+dz)-1 if abs(z-zf)>0.003],None,ws)
        if len(b)>1:
            b=min(b,single(w,sq,y,[(1+b[1])*(1+v/C)-1 for v in (-50,50) if abs(b[1]-zf)>0.0035],None,ws),key=lambda v:v[0])
            o['a'][n]=(pair-b[0],b[1],b[2])
    o['a_scr']=[]
    for _ in range(nsing):           # scrambled readings: claimed line fitted freely, redshift from a shifted wavelength
        bb=-np.inf
        for n,l in READ.items():
            z0=Lc/(l*(1+rng.uniform(0.01,0.08)*rng.choice([-1,1])))-1
            if z0<0: continue
            b=single(w,sq,y,[z for z in (1+z0)*(1+dz)-1 if abs(z-zf)>0.003],pr,ws)
            if len(b)>1: bb=max(bb,pair-b[0])
        o['a_scr'].append(bb)
    return o
if __name__=='__main__':
    from multiprocessing import Pool
    a,n=int(sys.argv[1]),int(sys.argv[2]); s,d=spectra(); w=d['wave']; J=list(range(a,len(s),n)); out={}
    for i in J:
        ws=float(np.nanmedian(d['ws'][i])); ws=ws if 0.4<ws<1.2 else 0.68
        try: o=one(w,d['flux'][i].astype(float),d['ivar'][i].astype(float),float(s['Z'][i]),float(s['BGRND_Z'][i]),ws,int(s['TARGETID'][i])%2**32); o['name']=str(s['NAME'][i]); o['i']=i; out[i]=o
        except Exception as e: print('FAIL',i,repr(e),flush=True)
        if len(out)%10==0: print(len(out),len(J),flush=True)
    pickle.dump(out,open(f'out/res_{a}_{n}.pkl','wb'))
