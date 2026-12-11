#!/usr/bin/env python
# analyze.py : per-target pixel tests on boxes from extract.py
import numpy as np, glob, json, os, sys, asdf, pyarrow.parquet as pq, pandas as pd
from scipy import ndimage as nd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B='/var/tmp/roman-verify/boxes/'; OUT='/workspace/roman-verify/'; FIG=OUT+'figs/'; os.makedirs(FIG,exist_ok=True)
J=json.load(open(OUT+'targets.json')); TG={(t['obj_id'],t['det']):t for t in J['targets']}
H=25; yy,xx=np.mgrid[-H:H+1,-H:H+1]; RAP=2.5
# photometric conversion per filter
conv={}
for f in glob.glob('/var/tmp/roman-s3-big/data/L4/r0108301*_wfi01_*_cat.parquet')[:120]:
    m=pq.read_metadata(f).metadata; fl=m[b'roman.meta.instrument.optical_element'].decode()
    conv[fl]=(float(m[b'roman.meta.photometry.conversion_megajanskys']),float(m[b'roman.meta.photometry.pixel_area']))
WCS={}
def wcs(det):
    if det not in WCS:
        f=sorted(glob.glob('/var/tmp/roman-s3-big/data/L2cal/r0108301001001001001_0001_%s_f146_cal.asdf'%det))[0]
        a=asdf.open(f,lazy_load=True,memmap=False); WCS[det]=a.tree['roman']['meta']['wcs']
    return WCS[det]
ring=[(15*np.cos(a),15*np.sin(a)) for a in np.linspace(0,2*np.pi,16,endpoint=False)]+[(9*np.cos(a),9*np.sin(a)) for a in np.linspace(0.2,2*np.pi+0.2,8,endpoint=False)]
def apsum(img,cx,cy,r=RAP):
    m=((xx-cx)**2+(yy-cy)**2)<=r*r
    return np.nansum(img[m]), m.sum()
def ap_snr(img,cx=0.,cy=0.):
    f,_=apsum(img,cx,cy); rs=np.array([apsum(img,cx+dx,cy+dy)[0] for dx,dy in ring]); s=1.4826*np.median(np.abs(rs-np.median(rs)))
    return f/s if s>0 else np.nan, f, s
def analyze(npz):
    o,det=os.path.basename(npz)[:-4].rsplit('_',1); t=TG[(o,det)]
    z=np.load(npz); sci,tm,dq=z['sci'],z['tm'],z['dq']; x,y=z['x'],z['y']; mjd=z['mjd']; filt=np.char.upper(z['filt'].astype(str)); inside=z['inside']; ntm=z['ntm']
    ok=(ntm>=3)&np.isfinite(sci[:,H-5:H+6,H-5:H+6]).all((1,2))&np.isfinite(tm[:,H-5:H+6,H-5:H+6]).all((1,2))
    cm=np.array(t['mjd']); claimed=np.array([np.min(np.abs(cm-m_))<2e-4 for m_ in mjd])
    th=(mjd-mjd[0])*24
    dx=x-np.round(x); dy=y-np.round(y)
    D=[]; 
    for i in range(len(sci)):
        d=sci[i]-tm[i]; d=d-(np.nanmedian(d[(xx**2+yy**2)>36]) if np.isfinite(d).any() else 0); d=np.nan_to_num(d)
        D.append(nd.shift(d,(-dy[i],-dx[i]),order=1,mode='nearest'))   # centre object at (0,0)
    D=np.array(D); T=np.array([nd.shift(np.nan_to_num(tm[i]),(-dy[i],-dx[i]),order=1,mode='nearest') for i in range(len(tm))])
    sig=np.array([1.4826*np.median(np.abs(d[(xx**2+yy**2)>36])) for d in D]); w=np.where(ok&(sig>0),1/np.maximum(sig,1e-6)**2,0)
    per=[ap_snr(D[i]) if ok[i] else (np.nan,np.nan,np.nan) for i in range(len(D))]
    snr_i=np.array([p[0] for p in per]); flx=np.array([p[1] for p in per]); efl=np.array([p[2] for p in per])
    def stack(sel):
        ww=w*sel
        if ww.sum()==0: return None,np.nan
        S=(D*ww[:,None,None]).sum(0)/ww.sum(); return S, ap_snr(S)[0]
    res=dict(obj_id=o,det=det,group=t['group'],cls=t['cls'],status=t['status'],vetted=t['vetted'],n_claim=t['n_det_claim'],mag_claim=t['mag_claim'],speed=t['speed'],
             n_ep=int(ok.sum()),n_in=int((ok&inside).sum()),n_out=int((ok&~inside).sum()))
    S_all,res['snr_stack_in']=stack(inside); _,res['snr_stack_out']=stack(~inside)
    _,res['snr_stack_all']=stack(np.ones(len(D),bool))
    res['n_indep']=int((ok&~claimed).sum()); res['n_claimed_ep']=int((ok&claimed).sum()); _,res['snr_indep']=stack(~claimed); _,res['snr_indep_in']=stack(~claimed&inside)
    res['frac_indep_gt3']=float(np.nanmean(snr_i[ok&~claimed]>3)) if (ok&~claimed).sum() else np.nan
    for fl in ['F146','F106','F158']:
        Sf,res['snr_'+fl]=stack(inside&(filt==fl))
        sel=inside&ok&(filt==fl)
        if sel.sum()>=2:
            fsum=np.nansum(flx[sel]/efl[sel]**2)/np.nansum(1/efl[sel]**2); 
            c,pa=conv[fl]; fJy=fsum*c*1e6*pa/0.80   # approx aperture correction EE(r=2.5px)~0.8
            res['mag_'+fl]=-2.5*np.log10(fJy/3631) if fJy>0 else np.nan
            res['chi2r_'+fl]=float(np.nansum(((flx[sel]-fsum)/efl[sel])**2)/max(sel.sum()-1,1))
    # split half (in-span)
    ii=np.where(inside&ok)[0]
    if len(ii)>=4:
        h=len(ii)//2; s1=np.zeros(len(D),bool); s1[ii[:h]]=True; s2=np.zeros(len(D),bool); s2[ii[h:]]=True
        res['snr_half1']=stack(s1)[1]; res['snr_half2']=stack(s2)[1]
    res['frac_ep_gt3']=float(np.nanmean(snr_i[ok&inside]>3)) if (ok&inside).sum() else np.nan
    # static source under the track: template aperture S/N (median over epochs)
    st=[ap_snr(T[i]-np.nanmedian(T[i]))[0] for i in np.where(ok&inside)[0]]; res['static_snr_med']=float(np.nanmedian(st)) if st else np.nan
    res['static_snr_max']=float(np.nanmax(st)) if st else np.nan
    res['edge_min_px']=float(np.min(np.minimum.reduce([x,y,4087-x,4087-y])[inside])) if inside.any() else np.nan
    c3=dq[:,H-1:H+2,H-1:H+2]; BAD=np.uint32((1<<0)|(1<<1)|(1<<11)|(1<<12)|(1<<13)|(1<<15)); sel_=inside&ok
    res['bad_dq_frac']=float(np.mean(((c3[sel_]&BAD)!=0).any((1,2)))) if sel_.any() else np.nan
    res['jump_frac']=float(np.mean(((c3[sel_]&np.uint32(4))!=0).any((1,2)))) if sel_.any() else np.nan
    # rate grid: offsets dv (arcsec/h) -> pixel shift = dv*(t-tmid)/0.11
    sel=inside&ok
    tmid=np.average(th[sel],weights=w[sel]) if sel.any() else 0
    grid=np.arange(-0.24,0.2401,0.04); G=np.full((len(grid),len(grid)),np.nan)
    if sel.sum()>=4:
        for a,vx in enumerate(grid):
            for b,vy in enumerate(grid):
                sh=[nd.shift(D[i],(-vy*(th[i]-tmid)/0.11,-vx*(th[i]-tmid)/0.11),order=1,mode='constant') for i in np.where(sel)[0]]
                S=(np.array(sh)*w[sel][:,None,None]).sum(0)/w[sel].sum(); G[b,a]=ap_snr(S)[0]
        bb,aa=np.unravel_index(np.nanargmax(G),G.shape); res['rate_peak_off_ashr']=float(np.hypot(grid[aa],grid[bb])); res['rate_grid_max']=float(np.nanmax(G)); res['rate_grid_0']=float(G[len(grid)//2,len(grid)//2])
    # centroids -> own astrometric fit (pixels, in-span, snr>5)
    cs=[]
    for i in np.where(ok&(snr_i>5))[0]:
        d=nd.gaussian_filter(D[i],1.0); m=(xx**2+yy**2)<=16; k=np.argmax(np.where(m,d,-np.inf)); py,px=np.unravel_index(k,d.shape)
        sub=D[i][py-2:py+3,px-2:px+3]; sub=np.clip(sub,0,None)
        if sub.sum()<=0: continue
        cy=(sub*yy[py-2:py+3,px-2:px+3]).sum()/sub.sum(); cx=(sub*xx[py-2:py+3,px-2:px+3]).sum()/sub.sum()
        cs.append((th[i],x[i]+cx,y[i]+cy,filt[i],inside[i]))
    res['n_centroid']=len(cs)
    if len(cs)>=5:
        C=np.array([(c[0],c[1],c[2]) for c in cs]); W=wcs(det); ra,de=W.pixel_to_world_values(C[:,1],C[:,2]); ra=np.asarray(ra); de=np.asarray(de)
        xi=(ra-ra.mean())*np.cos(np.radians(de.mean()))*3600; et=(de-de.mean())*3600
        span=C[:,0].max()-C[:,0].min(); deg=2 if span>3 else 1
        rx=xi-np.polyval(np.polyfit(C[:,0],xi,deg),C[:,0]); ry=et-np.polyval(np.polyfit(C[:,0],et,deg),C[:,0])
        res['own_rms_mas']=float(np.sqrt(np.mean(rx**2+ry**2)/2)*1000)
        vx=np.polyfit(C[:,0],xi,1)[0]; vy=np.polyfit(C[:,0],et,1)[0]; res['own_rate_ra']=float(vx); res['own_rate_dec']=float(vy); res['own_speed']=float(np.hypot(vx,vy)); res['own_span_h']=float(span)
        # per-filter-block linear rates
        for fl in ['F146','F106','F158']:
            k=np.array([c[3]==fl for c in cs])
            if k.sum()>=4 and np.ptp(C[k,0])>0.5:
                res['own_speed_'+fl]=float(np.hypot(np.polyfit(C[k,0],xi[k],1)[0],np.polyfit(C[k,0],et[k],1)[0]))
        pd.DataFrame(dict(t_h=C[:,0],x=C[:,1],y=C[:,2],ra=ra,dec=de,filt=[c[3] for c in cs])).to_csv(OUT+'centroids/%s_%s.csv'%(o,det),index=False)
    # figure
    if not o.startswith('DECOY') or np.random.rand()<0.1:
        fig,ax=plt.subplots(2,5,figsize=(15,6.2)); ax=ax.ravel(); v=lambda S: dict(vmin=-3*np.nanstd(S[(xx**2+yy**2)>36]),vmax=6*np.nanstd(S[(xx**2+yy**2)>36]),cmap='gray',origin='lower')
        if S_all is not None: ax[0].imshow(S_all,**v(S_all)); ax[0].set_title('co-moving stack (in-span)\nS/N %.1f, n=%d'%(res['snr_stack_in'],res['n_in']))
        So,_=stack(~inside)
        if So is not None: ax[1].imshow(So,**v(So)); ax[1].set_title('beyond claimed arc\nS/N %.1f, n=%d'%(res['snr_stack_out'],res['n_out']))
        for k,fl in enumerate(['F146','F106','F158']):
            Sf,_=stack(inside&(filt==fl))
            if Sf is not None: ax[2+k].imshow(Sf,**v(Sf)); ax[2+k].set_title('%s S/N %.1f'%(fl,res.get('snr_'+fl,np.nan)))
        Ts=np.nanmedian(T[ok&inside],0) if (ok&inside).any() else T[0]; Ts=Ts-np.nanmedian(Ts); ax[5].imshow(Ts,origin='lower',cmap='gray',vmin=np.nanpercentile(Ts,5),vmax=np.nanpercentile(Ts,99.5)); ax[5].set_title('static sky at track\n(template), S/N %.1f'%res['static_snr_med'])
        if np.isfinite(G).any(): ax[6].imshow(G,origin='lower',extent=[grid[0],grid[-1],grid[0],grid[-1]]); ax[6].set_title('rate-offset grid S/N\n(peak should be at 0,0)')
        ax[7].scatter(th[ok],snr_i[ok],c=np.where(inside[ok],'k','orange'),s=8); ax[7].axhline(0,c='gray'); ax[7].set_title('per-epoch aperture S/N\n(black=in claimed arc)'); ax[7].set_xlabel('t [h]')
        ii=np.where(ok&inside)[0][:2]
        for k,i in enumerate(ii): ax[8+k].imshow(D[i],**v(D[i])); ax[8+k].set_title('single diff %s t=%.2fh'%(filt[i],th[i]))
        for a_ in ax:
            if a_ is not ax[7]: a_.set_xticks([]); a_.set_yticks([])
        fig.suptitle('%s %s  [%s] %s  claim n=%d AB %.1f  speed %.2f"/h'%(o,det,t['group'],t['cls'],t['n_det_claim'],t['mag_claim'],t['speed']))
        fig.tight_layout(); fig.savefig(FIG+'%s_%s.png'%(o,det),dpi=70); plt.close(fig)
    return res
os.makedirs(OUT+'centroids',exist_ok=True)
files=sorted(glob.glob(B+'*.npz')) if len(sys.argv)<2 else [B+a for a in sys.argv[1:]]
rows=[]
for f in files:
    try: rows.append(analyze(f))
    except Exception as e: print('ERR',f,repr(e))
df=pd.DataFrame(rows); df.to_csv(OUT+'pixel_tests.csv' if len(sys.argv)<2 else OUT+'pixel_tests_partial.csv',index=False)
print(df.drop(columns=['status','vetted']).round(2).to_string())
