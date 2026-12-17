import numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
r=pd.read_parquet('rrl_fit.parquet')
B=['F062','F087','F106','F129','F146','F158','F184','F213']
q=r[r.period.between(0.2,0.95)&r.F146_mean.between(18.9,20.3)&r.f146_1006_offset.between(-0.12,0.05)&(r.rms<0.045)&r.F146_ampscale.between(0.7,1.4)&(r.amp_f146>0.08)].copy()
q['type']=np.where((q.period<0.45)&(q.amp_f146<0.25),'RRc','RRab'); q=q[~((q.type=='RRab')&(q.period<0.40))]
q['logP']=np.log10(q.period); q['logPF']=q.logP+np.where(q.type=='RRc',0.127,0)
print(len(r),len(q)); print(q.type.value_counts())
def rfit(x,y,n=5):
    k=np.isfinite(x)&np.isfinite(y)
    for _ in range(n):
        b,a=np.polyfit(x[k],y[k],1); res=y-(a+b*x); s=1.4826*np.nanmedian(np.abs(res[k]))
        k=np.isfinite(res)&(np.abs(res)<3*s)
    b,a=np.polyfit(x[k],y[k],1); res=y[k]-(a+b*x[k])
    # bootstrap errors
    rng=np.random.default_rng(1); xs=x[k]; ys=y[k]; bs=[]
    for _ in range(500):
        i=rng.integers(0,len(xs),len(xs)); bs.append(np.polyfit(xs[i],ys[i],1))
    bs=np.array(bs)
    return dict(slope=b,zp_at_logP0=a,slope_err=bs[:,0].std(),zp_err=bs[:,1].std(),rms=res.std(),n=int(k.sum()),nclip=int((~k).sum())),k
if __name__=='__main__':
    rows=[]
    for samp,sel,xcol in [('RRab',q.type=='RRab','logP'),('RRc',q.type=='RRc','logP'),('all_fundamentalized',np.ones(len(q),bool),'logPF')]:
        s=q[sel]
        for b,col in [('F146_1018','F146_mean')]+[(bb+'_1006',bb+'_mean_1006') for bb in B]:
            if col not in s: continue
            y=s[col].values.copy()
            if b.endswith('_1006') and b!='F146_1006':
                ok=s[b[:4]+'_ampscale'].between(0.2,3.0).values & (s[b[:4]+'_n']>=15).values
                y[~ok]=np.nan
            f,k=rfit(s[xcol].values,y); f.update(sample=samp,band=b); rows.append(f)


    res=pd.DataFrame(rows)[['sample','band','n','nclip','slope','slope_err','zp_at_logP0','zp_err','rms']]
    pd.set_option('display.width',200); print(res.round(3).to_string())
    res.to_csv('pl_fits.csv',index=False); q.to_parquet('rrl_clean.parquet')