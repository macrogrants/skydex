"""K2 vetting: python 07_vet.py EPIC [outdir]  -> vet/EPIC.json + figs/EPIC.png
uses best candidate from results/<outdir>/EPIC.json (periodic/long/linked snr>=7, else top single)"""
import sys, os, json, io, gzip, subprocess, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import k2lib
from exolib import detrend, robust_std
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
B='/workspace/k2-search'
epic=int(sys.argv[1]); od=sys.argv[2] if len(sys.argv)>2 else 'results/stars'
forced=json.loads(sys.argv[3]) if len(sys.argv)>3 else None
res=json.load(open(f'{B}/{od}/{epic}.json'))
meta=res.get('meta') or {}
camps=res['camps']
lc=k2lib.load_k2(epic,camps); lc,_=k2lib.apply_bad(lc)
t,f=lc['t'],lc['f']
fl,_=detrend(t,f,1.5); sig=robust_std(1-fl)
# choose candidate
c=None
if forced: c=forced
else:
    pool=[dict(x,kind='periodic') for x in res.get('periodic',[]) if x['snr']>=10 and x.get('sde',0)>=8]
    pool+=[dict(x,kind='long') for x in res.get('long',[]) if x['snr']>=10 and x.get('sde',0)>=8]
    pool+=[dict(x,kind='linked') for x in res.get('linked',[]) if x['snr']>=10]
    if pool: c=max(pool,key=lambda x:x['snr'])
    else:
        s=res['single'][0]; c=dict(kind='single',P=None,t0=s['tc'],D=s['D'],depth=s['depth'],snr=s['snr'])
P,t0,D=c.get('P'),c['t0'],c['D']
if P: n=np.arange(np.ceil((t.min()-t0)/P),np.floor((t.max()-t0)/P)+1); epochs=t0+n*P
else: epochs=np.array([t0])
epochs=[e for e in epochs if np.sum(np.abs(t-e)<D/2)>=2]
out=dict(epic=epic,cand=c,sig_ppm=sig*1e6,nep=len(epochs))
y=1-fl
dep_e=[float(np.nanmean(y[np.abs(t-e)<D/2])) for e in epochs]
out['ep_depths_ppm']=[d*1e6 for d in dep_e]
# raw-flux depth (EVEREST vs raw SAP-like FRAW) and K2SFF independent reduction
def local_depth(tt,ff,e,D):
    w=(np.abs(tt-e)<1.0); i=np.abs(tt-e)<D/2; o=w&~(np.abs(tt-e)<D)
    if i.sum()<2 or o.sum()<10: return np.nan
    p=np.polyfit(tt[o]-e,ff[o],2); r=ff-np.polyval(p,tt-e)
    return float(-np.nanmean(r[i])/np.nanmedian(ff[o]))
# gap proximity: distance from each transit edge to nearest data gap (>0.1 d)
gi=np.where(np.diff(t)>0.1)[0]; gedges=np.concatenate([t[gi],t[gi+1],[t.min(),t.max()]])
out['gap_dist_d']=[float(np.min(np.abs(gedges-e))-D/2) for e in epochs]
# red-noise SNR: scatter of D-binned detrended flux within +-4 d excluding transits
rn=[]
for e in epochs:
    w=(np.abs(t-e)<4)&np.isfinite(y)
    for e2 in epochs: w&=~(np.abs(t-e2)<D)
    if w.sum()<50: rn.append(np.nan); continue
    tt_=t[w]; yy=y[w]; k=np.floor((tt_-tt_.min())/D).astype(int)
    cnt=np.bincount(k); mb=np.bincount(k,yy)/np.maximum(cnt,1); mb=mb[cnt>=max(2,int(0.5*D/0.0204))]
    rn.append(float(1.4826*np.median(np.abs(mb-np.median(mb)))) if len(mb)>5 else np.nan)
out['rednoise_ppm']=[x*1e6 for x in rn]
dd=np.array(dep_e); rr=np.array(rn)
out['red_snr']=float(np.nansum(dd/rr**2)/np.sqrt(np.nansum(1/rr**2))) if np.isfinite(rr).any() else None
if P:
    php=((t-t0)/P)%1.0; okp=np.isfinite(y); nb=int(np.clip(P/D,8,200)); kb=np.floor(php[okp]*nb).astype(int)
    cb=np.bincount(kb,minlength=nb); mb=np.bincount(kb,y[okp],minlength=nb)/np.maximum(cb,1)
    ctr=(np.arange(nb)+0.5)/nb; oot=(np.minimum(ctr,1-ctr)*P>D)&(cb>2)
    exp_=sig/np.sqrt(np.median(cb[oot])) if oot.any() else np.nan
    out['oot_rms_rel']=float(np.std(mb[oot])/max(c['depth'],1e-9)) if oot.sum()>3 else None
    out['oot_rms_over_noise']=float(np.std(mb[oot])/exp_) if oot.sum()>3 else None
out['fraw_depths_ppm']=[local_depth(t,lc['fraw'],e,D)*1e6 for e in epochs]
sff=[]
for cc in camps:
    for cd in k2lib.cdirs(cc):
        d=k2lib.fetch_k2sff(epic,cd)
        if d is not None:
            m=np.isfinite(d['f'])&(d['moving']==0); sff.append((d['t'][m],d['f'][m]/np.nanmedian(d['f'][m])))
if sff:
    ts=np.concatenate([a for a,_ in sff]); fs=np.concatenate([b for _,b in sff]); o=np.argsort(ts); ts,fs=ts[o],fs[o]
    out['k2sff_depths_ppm']=[local_depth(ts,fs,e,D)*1e6 for e in epochs]
else: ts=fs=None; out['k2sff_depths_ppm']=None
# bump: max positive excursion within +-3D (asteroid entering aperture / flare)
bump=[]
for e in epochs:
    w=(np.abs(t-e)<3*D)&~(np.abs(t-e)<D/2)
    if w.sum()<3: bump.append(np.nan); continue
    tw=t[w]; yw=fl[w]-1; kb=np.floor((tw-tw.min())/max(D/3,0.0205)).astype(int); cb=np.bincount(kb); mb=np.bincount(kb,np.nan_to_num(yw))/np.maximum(cb,1)
    bump.append(float(np.max(mb[cb>0])/max(c['depth'],1e-9)))
out['bump_ratio']=bump
# SkyBoT asteroid check per epoch (cone 60")
ra,dec=lc['hdr'].get('ra'),lc['hdr'].get('dec')
sb=[]
for e in epochs[:6]:
    jd=e+2454833.0
    url=f"https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep={jd:.5f}&-ra={ra}&-dec={dec}&-rd=0.0167&-mime=text&-output=basic&-loc=@kepler&-filter=0"
    p=subprocess.run(['curl','-s','-m','60',url],capture_output=True,text=True)
    lines=[l for l in p.stdout.splitlines() if l and not l.startswith('#')]
    keep=[]
    for l in lines:
        x=[z.strip() for z in l.split('|')]
        try:
            if float(x[5])<(meta.get('kp') or 15)+5 and float(x[7])<25: keep.append(l)
        except Exception: pass
    sb.append(keep[:5])
out['skybot']=sb
# TPF centroids
cent=[]
for cc in camps:
    for cd in k2lib.cdirs(cc):
        cn=f'c{int(cc)}' if int(cc) not in (10,11) else f'c{cd}'
        e=str(epic)
        url=f"https://archive.stsci.edu/missions/k2/target_pixel_files/{cn}/{e[:4]}00000/{e[4:6]}000/ktwo{e}-c{cd}_lpd-targ.fits.gz"
        p=subprocess.run(['curl','-s','-f','-m','300',url],capture_output=True)
        if p.returncode: cent.append(dict(camp=cd,err='notpf')); continue
        h=fits.open(io.BytesIO(gzip.decompress(p.stdout)))
        d=h[1].data; tt=d['TIME']; fx=d['FLUX']; q=d['QUALITY']
        img=np.nanmedian(fx,axis=0); yy,xx=np.indices(img.shape)
        jy,jx=np.unravel_index(np.nanargmax(img),img.shape)
        ap=((yy-jy)**2+(xx-jx)**2<=4)&np.isfinite(img)
        F=np.nansum(np.where(ap,fx,0),axis=(1,2))
        cx=np.nansum(np.where(ap,fx*xx,0),axis=(1,2))/F; cy=np.nansum(np.where(ap,fx*yy,0),axis=(1,2))/F
        pc1=np.nan_to_num(d['POS_CORR1']); pc2=np.nan_to_num(d['POS_CORR2'])
        good=np.isfinite(tt)&np.isfinite(cx)&((q&1130799)==0)
        for ep in epochs:
            w=good&(np.abs(tt-ep)<1.0); i=w&(np.abs(tt-ep)<D/2); o=w&~(np.abs(tt-ep)<D)
            if i.sum()<2 or o.sum()<10: continue
            r=[]
            for arr in (cx,cy):
                dt_=tt-ep; X=np.c_[np.ones_like(dt_),dt_,dt_**2,pc1,pc2,pc1**2,pc2**2,pc1*pc2]
                cf,*_=np.linalg.lstsq(X[o],arr[o],rcond=None); res_=arr-X@cf
                s_=robust_std(res_[o]); r.append((float(np.mean(res_[i])),float(s_/np.sqrt(i.sum()))))
            cent.append(dict(camp=cd,ep=float(ep),dx=r[0][0],ex=r[0][1],dy=r[1][0],ey=r[1][1],sig=float(np.hypot(r[0][0]/r[0][1],r[1][0]/r[1][1]))))
out['centroid']=cent
# figure
nep=min(len(epochs),6)
fig,ax=plt.subplots(2,max(nep,2),figsize=(3.2*max(nep,2),6.5),squeeze=False)
for k,e in enumerate(epochs[:nep]):
    w=np.abs(t-e)<1.2
    a=ax[0,k]; a.plot(t[w]-e,f[w]/np.nanmedian(f[w]),'k.',ms=3,label='EVEREST')
    a.plot(t[w]-e,lc['fraw'][w]/np.nanmedian(lc['fraw'][w])-3*c['depth']-0.002,'.',c='gray',ms=2,label='raw')
    if ts is not None:
        ws=np.abs(ts-e)<1.2; a.plot(ts[ws]-e,fs[ws]/np.nanmedian(fs[ws])+3*c['depth']+0.002,'b.',ms=2,label='K2SFF')
    a.axvspan(-D/2,D/2,color='r',alpha=0.15); a.set_title(f'BKJD {e:.2f}',fontsize=8)
    if k==0: a.legend(fontsize=6)
a=ax[1,0]
if P:
    ph=((t-t0+0.5*P)%P)-0.5*P; s=np.abs(ph)<3*D
    a.plot(ph[s]*24,fl[s],'k.',ms=2); a.set_xlabel('hours from mid-transit'); a.set_title(f'fold P={P:.4f} d',fontsize=8)
    a=ax[1,1]; ph2=((t-t0)%P)-0.5*P; s=np.abs(ph2)<3*D; a.plot(ph2[s]*24,fl[s],'g.',ms=2); a.set_title('phase 0.5 (secondary?)',fontsize=8)
else:
    w=np.abs(t-t0)<5; a.plot(t[w]-t0,fl[w],'k.',ms=2); a.set_title('detrended +-5 d',fontsize=8)
    a=ax[1,1]; a.plot(t,fl,'k.',ms=1); a.axvline(t0,c='r',alpha=0.3); a.set_title('full detrended LC',fontsize=8)
for k in range(2,ax.shape[1]): ax[1,k].axis('off')
ax[1,2 if ax.shape[1]>2 else 1].text(0,0.5 if ax.shape[1]>2 else 0.1,json.dumps(dict(sig=round(sig*1e6),dep=round(c['depth']*1e6),snr=round(c['snr'],1),cent=[round(x['sig'],1) for x in cent if 'sig' in x][:6]),indent=0)[:300],fontsize=7,transform=ax[1,2 if ax.shape[1]>2 else 1].transAxes) if ax.shape[1]>2 else None
fig.suptitle(f'EPIC {epic} Kp={meta.get("kp")} R*={meta.get("rad")} {c["kind"]} depth={c["depth"]*1e6:.0f} ppm snr={c["snr"]:.1f}',fontsize=10)
fig.tight_layout(); os.makedirs(f'{B}/figs',exist_ok=True); fig.savefig(f'{B}/figs/EPIC{epic}.png',dpi=90)
os.makedirs(f'{B}/vet',exist_ok=True); json.dump(out,open(f'{B}/vet/{epic}.json','w'),default=float)
print(json.dumps(out,default=float)[:2500])
