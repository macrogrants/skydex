import os
import numpy as np, pandas as pd, sys, warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pl import rfit
q=pd.read_parquet('rrl_clean_v2.parquet'); q=q[q.ogle_confirmed]; fits=pd.read_csv('pl_fits_v2.csv'); fits=fits[fits.sample_set=='ogle_confirmed']
B=['F062','F087','F106','F129','F146','F158','F184','F213']
TH={'F062':-1.349,'F087':-1.712,'F106':-1.825,'F129':-2.008,'F146':-1.943,'F158':-2.198,'F184':-2.243,'F213':-2.232}  # Marconi+2026 (F146,F213 global F+FO; others F-mode)
fig,ax=plt.subplots(2,4,figsize=(16,8),sharex=True)
for a,b in zip(ax.flat,B):
    col=b+'_mean_1006'; ok=q[b+'_ampscale'].between(0.2,3)&(q[b+'_n']>=15)
    s=q[ok]; c=np.where(s.type=='RRab','tab:red','tab:blue')
    a.scatter(s.logPF,s[col],s=8,c=c,alpha=.7)
    f=fits[(fits['sample']=='all_fundamentalized')&(fits.band==b+'_1006')].iloc[0]
    xx=np.linspace(-0.45,-0.05,10); a.plot(xx,f.zp_at_logP0+f.slope*xx,'k-',lw=1.5,label=f'Roman: {f.slope:.2f}±{f.slope_err:.2f}')
    mid=np.median(s.logPF); y0=f.zp_at_logP0+f.slope*mid
    a.plot(xx,y0+TH[b]*(xx-mid),'g--',lw=1.2,label=f'theory: {TH[b]:.2f}')
    a.invert_yaxis(); a.set_title(b+'  (n=%d)'%f.n); a.legend(fontsize=8,loc='lower left'); a.set_ylim(np.nanpercentile(s[col],99.5)+0.3,np.nanpercentile(s[col],0.5)-0.3)
for a in ax[1]: a.set_xlabel('log P (fundamentalized, days)')
for a in ax[:,0]: a.set_ylabel('intensity-mean AB mag')
fig.suptitle('RR Lyrae period-luminosity relations in the 8 Roman WFI filters - LMC bar (programs 1006, 1018). red=RRab, blue=RRc')
fig.tight_layout(); fig.savefig('fig/pl_8filters.png',dpi=110)
# F146 1018 PL + Bailey
fig,ax=plt.subplots(1,2,figsize=(12,5))
c=np.where(q.type=='RRab','tab:red','tab:blue')
ax[0].scatter(q.period,q.amp_f146,s=8,c=c); ax[0].set_xlabel('period (d)'); ax[0].set_ylabel('F146 peak-to-peak amplitude (mag)'); ax[0].set_title('Bailey diagram, Roman F146')
ax[1].scatter(q.logPF,q.F146_mean,s=8,c=c); f=fits[(fits['sample']=='all_fundamentalized')&(fits.band=='F146_1018')].iloc[0]
xx=np.linspace(-0.45,-0.05,10); ax[1].plot(xx,f.zp_at_logP0+f.slope*xx,'k-',label=f'Roman F146: slope {f.slope:.2f}±{f.slope_err:.2f}, rms {f.rms:.2f}')
mid=np.median(q.logPF); ax[1].plot(xx,f.zp_at_logP0+f.slope*mid+TH['F146']*(xx-mid),'g--',label='theory slope -1.94 (Marconi+2026)')
ax[1].invert_yaxis(); ax[1].set_xlabel('log P fundamentalized'); ax[1].set_ylabel('F146 intensity-mean AB'); ax[1].legend(fontsize=8); ax[1].set_title('F146 PL from 1018 time series (n=%d)'%f.n)
fig.tight_layout(); fig.savefig('fig/bailey_pl_f146.png',dpi=110)
# example folded light curves
l=pd.read_parquet('lc1018.parquet'); o=pd.read_parquet('phot_other.parquet')
ex=list(q[q.type=='RRab'].sort_values('amp_f146').source_id.iloc[[-5,len(q)//4,40]])+list(q[q.type=='RRc'].source_id.iloc[[3]])
fig,ax=plt.subplots(2,2,figsize=(13,9))
cols=dict(zip(B,plt.cm.rainbow(np.linspace(0,1,8))))
for a,sid in zip(ax.flat,ex):
    r=q[q.source_id==sid].iloc[0]; P=r.period
    g=l[(l.source_id==sid)&~l.flagged&(l.flux_njy>0)]; t=g.mjd_utc_start-61361
    a.scatter((t/P)%1,31.4-2.5*np.log10(g.flux_njy),s=3,c='k',alpha=.4,label='F146 (1018)')
    h=o[(o.source_id==sid)&(o.psf_flags==0)&(o.psf_flux>0)]
    for b in B:
        hb=h[h.filt==b]; off=r[b+'_mean_1006']-r.F146_mean if b!='F146' else 0
        a.scatter((hb.t/P)%1,31.4-2.5*np.log10(hb.psf_flux)-off,s=10,color=cols[b],label=f'{b} (1006, shifted {off:+.2f})')
    a.invert_yaxis(); a.set_title(f'{sid}  {r.type}  P={P:.5f} d'); a.set_xlabel('phase'); a.legend(fontsize=6,ncol=2)
fig.tight_layout(); fig.savefig('fig/example_lightcurves.png',dpi=110)
print(ex)
