"""add phase-folded (epoch-averaged) raw-FRAW and K2SFF depths to vet JSON: python 07b_folded.py vetdir"""
import sys, os, json, glob, numpy as np
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import k2lib
from exolib import detrend
from scipy.ndimage import median_filter
def hp(tt,ff,seg):
    out=np.full(len(ff),np.nan)
    for g in np.unique(seg):
        s=seg==g; x=ff[s].astype(float); x=x/np.nanmedian(x)
        tr=median_filter(np.where(np.isfinite(x),x,1.0),49,mode='nearest')
        out[s]=x/tr
    return out
vd=sys.argv[1]
def folded_depth(tt,ff,c,seg=None):
    P,t0,D=c.get('P'),c['t0'],c['D']
    m=np.isfinite(tt)&np.isfinite(ff)&(ff>0)
    tt,ff=tt[m],ff[m]
    if len(tt)<100: return np.nan
    ff=ff/np.nanmedian(ff)
    if P: ph=((tt-t0+0.5*P)%P)-0.5*P
    else: ph=tt-t0
    w=np.abs(ph)<3*D; i=np.abs(ph)<D/2; o=w&~(np.abs(ph)<D)
    if i.sum()<2 or o.sum()<8: return np.nan
    if seg is None: return float(np.nanmedian(ff[o])-np.nanmedian(ff[i]))
    ds=[];ns=[]
    for g in np.unique(seg):
        sg=seg==g; ii=i&sg; oo=o&sg
        if ii.sum()>=2 and oo.sum()>=6:
            ds.append(np.nanmedian(ff[oo])-np.nanmedian(ff[ii])); ns.append(ii.sum())
    if not ds: return float(np.nanmedian(ff[o])-np.nanmedian(ff[i]))
    return float(np.average(ds,weights=ns))
for f in sorted(glob.glob(f'{vd}/*.json')):
    v=json.load(open(f))
    if 'err' in v or 'cand' not in v: continue
    if 'fraw_folded_ppm' in v and '--force' not in sys.argv: continue
    c=v['cand']; epic=v['epic']
    camps=None
    for od in ('results/stars','results/validation'):
        p=f'/workspace/k2-search/{od}/{epic}.json'
        if os.path.exists(p): camps=json.load(open(p))['camps']; break
    lc=k2lib.load_k2(epic,camps)
    if lc is None: continue
    lc,_=k2lib.apply_bad(lc)
    v['fraw_folded_ppm']=folded_depth(lc['t'],hp(lc['t'],lc['fraw'],lc['sec']),c,lc['sec'])*1e6
    T,F=[],[]
    for cc in camps:
        for cd in k2lib.cdirs(cc):
            d=k2lib.fetch_k2sff(epic,cd)
            if d is not None:
                m=np.isfinite(d['f'])&(d['moving']==0)
                if m.sum()>50:
                    T.append(d['t'][m]); F.append(d['f'][m]/np.nanmedian(d['f'][m]))
    if T:
        ts=np.concatenate(T); fs=np.concatenate(F); o=np.argsort(ts)
        v['k2sff_folded_ppm']=folded_depth(ts[o],fs[o],c)*1e6
    else: v['k2sff_folded_ppm']=None
    try:
        fl_,_=detrend(lc['t'],lc['f'],1.0); yy=1-fl_
        inw=np.abs(lc['t']-c['t0'])<c['D']/2
        base=yy[(np.abs(lc['t']-c['t0'])>c['D'])&(np.abs(lc['t']-c['t0'])<4*c['D']+0.3)]
        lvl=np.nanmedian(base) if len(base) else 0
        v['n_low_cad']=int(np.sum(inw & (yy-lvl>0.5*c['depth'])))
        v['n_in_window']=int(np.sum(inw))
    except Exception as ex:
        v['n_low_cad']=None
    json.dump(v,open(f,'w'),default=float)
    print(os.path.basename(f), round(c['depth']*1e6), round(v['fraw_folded_ppm']), v['k2sff_folded_ppm'], flush=True)
