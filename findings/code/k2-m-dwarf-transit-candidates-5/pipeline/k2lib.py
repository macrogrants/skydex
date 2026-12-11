import os, sys, io, json, time, shutil, subprocess, numpy as np, warnings, importlib.util
warnings.filterwarnings('ignore')
from astropy.io import fits
BASE='/workspace/k2-search'
API='https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:HLSP/'
spec=importlib.util.spec_from_file_location('s2','/workspace/exo-search/scripts/02_search.py')
S2=importlib.util.module_from_spec(spec); spec.loader.exec_module(S2)
from exolib import detrend, robust_std, single_events, binlc

def cdirs(c):
    c=int(c)
    if c==10: return ['102']
    if c==11: return ['111','112']
    return [f'{c:02d}']

def everest_uri(epic,cd):
    e=str(epic)
    return f"everest/v2/c{cd}/{e[:4]}00000/{e[4:]}/hlsp_everest_k2_llc_{e}-c{cd}_kepler_v2.0_lc.fits"

def k2sff_uri(epic,cd):
    e=str(epic)
    return f"k2sff/c{cd}/{e[:4]}00000/{e[4:]}/hlsp_k2sff_k2_lightcurve_{e}-c{cd}_kepler_v1_llc.fits"

def _get(url,rng=None,tmo=120):
    cmd=['curl','-s','-f','-L','--retry','2','-m',str(tmo)]
    if rng: cmd+=['-r',rng]
    p=subprocess.run(cmd+[url],capture_output=True)
    return p.stdout if p.returncode==0 else None

def fetch_everest(epic,cd):
    """range-fetch primary + ARRAYS HDU only (skip big PIXELS HDU)"""
    url=API+everest_uri(epic,cd)
    b=_get(url,'0-699999')
    if not b or len(b)<10000: return None
    # parse ext1 header to know its size
    try:
        off=0; hdrs=[]
        for k in range(2):
            h=fits.Header.fromstring(b[off:off+2880*40].split(b'END'+b' '*77)[0]+b'END'+b' '*77)
            nh=(len(h.tostring())+2879)//2880*2880
            size=abs(h.get('BITPIX',8))//8*int(np.prod([h.get(f'NAXIS{i}',0) for i in range(1,h.get('NAXIS',0)+1)])) if h.get('NAXIS',0)>0 else 0
            size+=h.get('PCOUNT',0)
            off+=nh+(size+2879)//2880*2880
        if off>len(b):
            b2=_get(url,f'{len(b)}-{off+2880}')
            if b2: b=b+b2
        h=fits.open(io.BytesIO(b[:off]+b'' ),ignore_missing_end=True,lazy_load_hdus=True)
        d=h[1].data
        out=dict(cad=np.array(d['CADN'],float),t=np.array(d['TIME'],float),f=np.array(d['FLUX'],float),e=np.array(d['FRAW_ERR'],float),q=np.array(d['QUALITY'],int),bkg=(np.array(d['BKG'],float) if 'BKG' in d.columns.names else np.full(len(d),np.nan)),fraw=np.array(d['FRAW'],float),kepmag=h[0].header.get('KEPMAG'),ra=h[0].header.get('RA_OBJ'),dec=h[0].header.get('DEC_OBJ'))
        return out
    except Exception as ex:
        return None

def fetch_k2sff(epic,cd):
    b=_get(API+k2sff_uri(epic,cd))
    if not b: return None
    try:
        h=fits.open(io.BytesIO(b)); d=h[1].data
        return dict(cad=np.array(d['CADENCENO'],float),t=np.array(d['T'],float),f=np.array(d['FCOR'],float),fraw=np.array(d['FRAW'],float),arc=np.array(d['ARCLENGTH'],float),moving=np.array(d['MOVING'],int))
    except Exception: return None

def load_k2(epic,camps,src='everest'):
    T,F,E,B,C,FR,CA=[],[],[],[],[],[],[]
    meta={}
    for c in camps:
        for cd in cdirs(c):
            if int(c)==19 or src=='k2sff':
                d=fetch_k2sff(epic,cd)
                if d is None: continue
                m=np.isfinite(d['t'])&np.isfinite(d['f'])&(d['moving']==0)
                if m.sum()<200: continue
                med=np.nanmedian(d['f'][m]); y=d['f'][m]/med
                CA.append(np.array(d.get('cad',np.full(len(d['t']),np.nan)))[m] if 'cad' in d else np.full(m.sum(),np.nan));T.append(d['t'][m]);F.append(y);E.append(np.full(m.sum(),robust_std(np.diff(y))/np.sqrt(2)));B.append(np.full(m.sum(),np.nan));C.append(np.full(m.sum(),int(c)));FR.append(d['fraw'][m]/np.nanmedian(d['fraw'][m]))
                continue
            d=fetch_everest(epic,cd)
            if d is None: continue
            meta.update(kepmag=d['kepmag'],ra=d['ra'],dec=d['dec'])
            m=np.isfinite(d['t'])&np.isfinite(d['f'])&((d['q'] & 1130799)==0)&(d['f']>0)
            if m.sum()<200: continue
            med=np.nanmedian(d['f'][m])
            CA.append(d['cad'][m]);T.append(d['t'][m]);F.append(d['f'][m]/med);E.append(d['e'][m]/med);B.append(d['bkg'][m]/med);C.append(np.full(m.sum(),int(c)));FR.append(d['fraw'][m]/np.nanmedian(d['fraw'][m]))
    if not T: return None
    o=np.argsort(np.concatenate(T))
    lc={k:np.concatenate(v)[o] for k,v in zip(['t','f','e','bkg','sec','fraw','cad'],[T,F,E,B,C,FR,CA])}
    # K2: drop first 1.5 d of each campaign (thermal settling)
    keep=np.ones(len(lc['t']),bool)
    for c in np.unique(lc['sec']):
        s=lc['sec']==c; keep&=~(s&(lc['t']<lc['t'][s].min()+1.5))
    lc={k:v[keep] for k,v in lc.items()}
    lc['dump']=np.array([]); lc['hdr']=meta
    return lc

_BAD=None
def badcads():
    global _BAD
    if _BAD is None:
        import glob
        bad=[]
        for f in glob.glob(BASE+'/meta/badcad/c*.npz'):
            z=np.load(f); n=np.maximum(z['n'],1)
            b=z['cad'][(z['n']>=12)&(((z['lo']/n)>0.06)|((z['a3']/n)>0.15))]
            bad.append(np.concatenate([b-1,b,b+1]))
        _BAD=set(np.concatenate(bad).astype(np.int64).tolist()) if bad else set()
    return _BAD

def apply_bad(lc):
    b=badcads()
    if not b: return lc,0
    m=np.array([int(c) not in b for c in np.nan_to_num(lc['cad'],nan=-1)])
    for k in list(lc):
        if isinstance(lc[k],np.ndarray) and len(lc[k])==len(m) and k!='dump': lc[k]=lc[k][m]
    return lc,int((~m).sum())

def run(epic,meta=None,keep=False,inject=None,outdir='results/stars',lc=None):
    t0w=time.time()
    out=f'{BASE}/{outdir}/{epic}.json'
    if inject is None and os.path.exists(out): return json.load(open(out))
    camps=[int(x) for x in str(meta.get('camps')).split(';')] if meta else []
    if lc is None:
        lc=load_k2(epic,camps)
        if lc is None:
            r=dict(epic=int(epic),error='nodata')
            if inject is None:
                os.makedirs(os.path.dirname(out),exist_ok=True); json.dump(r,open(out,'w'))
            return r
    lc,nbad=apply_bad(lc)
    if len(lc['t'])<500: return dict(epic=int(epic),error='fewpts')
    t=lc['t'].copy(); f=lc['f'].copy()
    if inject is not None: f=f*inject(t)
    # clip 6-sigma high outliers before detrend (flares)
    rho=1.0
    if meta and meta.get('rho') and np.isfinite(meta['rho']) and meta['rho']>0: rho=meta['rho']
    Dof=lambda P: 0.54*(P/365.)**(1/3)*rho**(-1/3)   # central-transit duration [d]
    w1=float(np.clip(3*Dof(30.),0.3,0.75)); w2=float(np.clip(3*Dof(1500.),0.4,1.5))
    fl,tr=detrend(t,f,w1); sig=robust_std(1-fl)
    fl2,tr2=detrend(t,f,w2); sig2=robust_std(1-fl2)
    sdurs=tuple(x for x in (0.06,0.1,0.15,0.22,0.3,0.45) if x<=max(0.1,1.3*Dof(1500.)))
    fl[fl>1+4*sig]=np.nan; fl2[fl2>1+4*sig2]=np.nan
    # also remove isolated single-cadence low outliers (cosmic/roll glitches)
    for arr,s in ((fl,sig),(fl2,sig2)):
        y=1-arr; lo=y>5*s
        iso=lo&~np.roll(lo,1)&~np.roll(lo,-1)
        arr[iso]=np.nan
    res=dict(win=[w1,w2],sdurs=sdurs,nbad=nbad,epic=int(epic),camps=sorted(set(int(s) for s in lc['sec'])),npts=int(len(t)),sig_ppm=float(sig*1e6),hdr=lc['hdr'],meta=meta)
    cands=[]; flm=fl.copy()
    for it in range(3):
        pk=S2.periodic(t,flm,sig,rho)
        itc=[]
        for c in pk:
            try:
                P,T0,D=S2.refine(t,flm,sig,c)
                ev=S2.evaluate(t,flm,sig,P,T0,D)
                if ev: ev['sde']=c['sde']; ev['iter']=it; itc.append(ev)
            except Exception: pass
        if not itc: break
        itc.sort(key=lambda c:-c['snr']); best=itc[0]
        for c in itc:
            if all(abs(c['P']/o['P']-1)>0.002 for o in cands): cands.append(c)
        if best['snr']<7 or best['D']/best['P']>=0.1: break
        ph=((t-best['t0']+0.5*best['P'])%best['P'])-0.5*best['P']
        flm[np.abs(ph)<1.0*best['D']]=np.nan
    cands=[S2.fix_harm(t,fl,sig,c) for c in cands]
    cands.sort(key=lambda c:-c['snr'])
    res['periodic']=cands[:6]
    for c in cands:
        if c['snr']>=7 and c['ntr']>=3 and c['D']/c['P']<0.1:
            ph=((t-c['t0']+0.5*c['P'])%c['P'])-0.5*c['P']; fl2[np.abs(ph)<1.0*c['D']]=np.nan
    ses,_=single_events(t,fl2,durs=sdurs,sig=sig2)
    tt=t[np.isfinite(fl2)]; ev2=[]
    for (tc,D,dep,snr,n) in ses[:15]:
        before=np.sum((tt>tc-D/2-1.5*D)&(tt<tc-D/2)); after=np.sum((tt>tc+D/2)&(tt<tc+D/2+1.5*D))
        ev2.append(dict(tc=float(tc),D=float(D),depth=float(dep),snr=float(snr),n=int(n),cov_b=int(before),cov_a=int(after),dump_dist=99.))
    res['single']=ev2
    try: res['long']=[S2.fix_harm(t,fl2,sig2,c) for c in S2.long_search(t,fl2,sig2,pmin=10.,pmax=100.)]
    except Exception as ex: res['long_err']=repr(ex)[:200]
    if len(res['camps'])>1:
        try: res['linked']=S2.link_events(t,fl2,sig2,ev2,pmin=10.,pmax=3000.)
        except Exception as ex: res['link_err']=repr(ex)[:200]
    res['runtime']=time.time()-t0w
    flag=any(c['snr']>=10 and c['sde']>=8 for c in cands) or any(e['snr']>=10 for e in ev2) or any(c['snr']>=10 and c.get('sde',0)>=8 for c in res.get('long',[])) or any(c['snr']>=10 for c in res.get('linked',[]))
    res['flag']=bool(flag)
    if inject is None:
        os.makedirs(os.path.dirname(out),exist_ok=True); json.dump(res,open(out,'w'))
        if flag or keep:
            d=f'{BASE}/data/lc'; os.makedirs(d,exist_ok=True)
            np.savez_compressed(f'{d}/{epic}.npz',**{k:(v.astype(np.float64) if k=='t' else v.astype(np.float32)) for k,v in lc.items() if k!='hdr'})
    return res
