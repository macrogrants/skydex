"""Line lists (vacuum A), spectrum loading and the classification rules of TEST.md."""
import numpy as np,pandas as pd,glob
from scipy.ndimage import median_filter
C=299792.458; OII=3728.6
# emission lines that can support a redshift
M={'[NeV]3347':3346.8,'[NeV]3427':3426.9,'[OII]':3728.6,'[NeIII]3870':3869.9,'[NeIII]3969':3968.9,'Hd':4102.9,'Hg':4341.7,'[OIII]4364':4364.4,'HeII4687':4687.0,'Hb':4862.7,'[OIII]4960':4960.3,'[OIII]5008':5008.2,'HeI5877':5877.2,'[OI]6302':6302.0,'Ha':6564.6,'[NII]6585':6585.3,'[SII]6718':6718.3,'[SII]6733':6732.7,'[ArIII]7138':7137.8,'[SIII]9071':9071.1,'[SIII]9533':9533.2}
# foreground lines the authors did NOT mask (Table 1) - the FALSE-LINE list
F={'[NeV]3347':3346.8,'[NeV]3427':3426.9,'H11':3771.7,'H10':3799.0,'H9':3836.5,'H8/HeI':3889.8,'HeI4027':4027.3,'[SII]4070':4069.7,'[SII]4078':4077.5,'Hd':4102.9,'HeI4473':4472.7,'HeII4687':4687.0,'[ArIV]4713':4712.6,'[ArIV]4741':4741.5,'HeI4923':4923.3,'[FeVII]5160':5160.3,'[NI]5200':5200.5,'HeII5413':5413.0,'[ClIII]5519':5519.2,'[ClIII]5539':5539.4,'[FeVII]5722':5722.3,'HeI5877':5877.2,'[FeVII]6089':6088.7,'[SIII]6314':6313.8,'[FeX]6376':6376.3,'HeI6680':6680.0,'HeI7067':7067.1,'[ArIII]7138':7137.8,'[OII]7322':7321.5,'[OII]7332':7332.0,'[NiII]7380':7379.9,'[ArIII]7753':7753.2,'OI8449':8448.7,'CaII8500':8500.4,'CaII8544':8544.4,'[ClII]8581':8581.1,'[FeII]8619':8619.3,'CaII8664':8664.5,'Pa12':8752.9,'Pa11':8865.2,'Pa10':9017.4,'[SIII]9071':9071.1,'Pa9':9231.5,'[SIII]9533':9533.2}
MASK={'[OII]':3728.6,'Hg':4341.7,'[OIII]4364':4364.4,'Hb':4862.7,'[OIII]4960':4960.3,'[OIII]5008':5008.2,'[OI]6302':6302.0,'[OI]6366':6365.5,'[NII]6550':6549.9,'Ha':6564.6,'[NII]6585':6585.3,'[SII]6718':6718.3,'[SII]6733':6732.7}
ALLF={**F,**MASK,'[NeIII]3870':3869.9,'[NeIII]3969':3968.9}
def load(dirs='data/spec'):
    k=pd.read_parquet('data/cat.parquet').set_index('TARGETID'); S={}
    for f in sorted(glob.glob(dirs+'/chunk_*.npz')):
        z=np.load(f); w=z['wave']; fl,iv,mo=z['flux'],z['ivar'],z['model']
        for i,t in enumerate(z['specid']):
            t=int(t)
            if t not in k.index: continue
            r=k.loc[t]; same=(str(z['survey'][i])==str(r.SURVEY).strip())+(str(z['program'][i])==str(r.PROGRAM).strip()); q=(same,float(np.median(iv[i])))
            if t not in S or q>S[t][0]: S[t]=(q,w,fl[i].astype(float),iv[i].astype(float),mo[i].astype(float),float(z['z'][i]))
    return k,S
def filt(w,y,iv,sig=2.0):
    """matched-filter S/N and flux of a Gaussian emission line at every pixel; noise rescaled to the local robust scatter (never below 1)"""
    d=w[1]-w[0]; n=int(np.ceil(4*sig/d)); x=np.arange(-n,n+1)*d; g=np.exp(-.5*(x/sig)**2)/np.sqrt(2*np.pi)/sig
    a=np.convolve(y*iv,g[::-1],'same'); b=np.convolve(iv,(g*g)[::-1],'same'); ok=b>1e-9; F_=np.where(ok,a/np.where(ok,b,1),0); s=np.where(ok,a/np.sqrt(np.where(ok,b,1)),0)
    m=300; e=np.pad(s,m,mode='reflect'); st=np.lib.stride_tricks.sliding_window_view(e,2*m+1)[::25]; md=np.median(st,1); mad=1.4826*np.median(np.abs(st-md[:,None]),1); xi=np.arange(len(s)); g0=np.arange(len(md))*25; r=np.maximum(np.interp(xi,g0,mad),1.); s2=(s-np.interp(xi,g0,md))/r; return s2,F_
def prep(w,fl,iv,mo):
    iv=np.where(np.isfinite(iv)&np.isfinite(fl),iv,0); fl=np.nan_to_num(fl); mo=np.nan_to_num(mo); edge=(w<3650)|(w>9790); sky=(abs(w-5578.9)<4); iv=np.where(edge|sky,0,iv)
    ra=fl-mo; ra=ra-median_filter(ra,151); rb=fl-median_filter(fl,151); sa,fa=filt(w,ra,iv); sb,fb=filt(w,rb,iv); return dict(w=w,iv=iv,ra=ra,rb=rb,sa=sa,fa=fa,sb=sb,fb=fb)
def at(p,lam,key='sb',dv=200.):
    """peak S/N within dv km/s of lam; None outside the range or without data"""
    w=p['w']
    if lam<3680 or lam>9760: return None
    m=np.abs(w-lam)<=max(lam*dv/C,1.0)
    if (p['iv'][m]>0).mean()<.5: return None
    s=np.where(p['iv'][m]>0,p[key][m],-9); return float(s.max())
near=lambda a,b,dv: abs(a/b-1)*C<dv
def classify(p,z,zb,ordered=True,cut=5.):
    lam=OII*(1+zb); rest=lam/(1+z); fgl=[l*(1+z) for l in ALLF.values()]; o=dict(rest=rest,sn_claim=at(p,lam,'sa'))
    # background confirmed by other lines
    c=[n for n in ('Hb','[OIII]4960','[OIII]5008','Hg','[NeIII]3870') if (s:=at(p,M[n]*(1+zb),'sa')) is not None and s>=4 and not any(near(M[n]*(1+zb),q,300) for q in fgl)]
    o['bg']=' '.join(c); conf=len(c)>=2
    # foreground lines
    d=[n for n,l in M.items() if (s:=at(p,l*(1+z))) is not None and s>=cut and not near(l*(1+z),lam,300)]
    o['fg']=' '.join(d); ref=('Ha' if M['Ha']*(1+z)<9760 else '[OIII]5008'); R=at(p,M[ref]*(1+z)); o['ref']=R; best=None
    def fl(l):
        i=np.argmin(abs(p['w']-l)); return p['fb'][max(0,i-3):i+4].max()
    m=[(abs(rest/l-1)*C,n) for n,l in F.items() if near(rest,l,200)]; o['line']=min(m)[1] if m else ''; o['rich']=bool(R is not None and R>=20 and fl(lam)<fl(M[ref]*(1+z)))
    # one redshift for everything
    B=('',0,0,0,'')
    for n,L in [('self@zbg',OII)]+[(n,l) for n,l in ALLF.items() if n!='[OII]']:
        zt=lam/L-1
        if zt<0.001 or near(1+zt,1+z,500): continue
        e=[(q,l*(1+zt)) for q,l in M.items() if not near(l*(1+zt),lam,300)]; det=[(q,l) for q,l in e if (s:=at(p,l)) is not None and s>=cut]
        dt=[q for q,l in det if not any(near(l,M[x]*(1+z),300) for x in d)]; sh=len(det)-len(dt); own=[x for x in d if not any(near(l,M[x]*(1+z),300) for _,l in det)]
        # lines shared with the published redshift count for neither side in the comparison, but do count as explained
        if (len(det),len(dt)-len(own))>(B[1],B[2]): B=(n,len(det),len(dt)-len(own),zt,' '.join(q for q,_ in det))
    o.update(zt_line=B[0],zt_n=B[1],zt_net=B[2],zt=B[3],zt_lines=B[4]); fr=B[1]>=3 and B[2]>0
    flin=bool(o['line']) and o['rich']
    o['cls']=('SURVIVES-CONFIRMED' if conf and ordered else 'FALSE-LINE' if flin else 'FALSE-REDSHIFT' if fr else 'SURVIVES'); return o
