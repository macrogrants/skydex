import os
import numpy as np, pandas as pd, warnings, sys; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pl import rfit
r=pd.read_parquet('rrl_fit_ogle.parquet')
B=['F062','F087','F106','F129','F146','F158','F184','F213']
base=r.period.between(0.2,0.95)&r.F146_mean.between(18.9,20.3)&r.f146_1006_offset.between(-0.12,0.05)&(r.rms<0.045)&r.F146_ampscale.between(0.7,1.4)&(r.amp_f146>0.08)
q=r[base].copy()
rt=np.where((q.period<0.45)&(q.amp_f146<0.25),'RRc','RRab')
q['type']=np.where(q.ogle_type.notna(),q.ogle_type,rt)
q=q[~((q.ogle_type.isna())&(q.type=='RRab')&(q.period<0.40))]
q=q[q.type.isin(['RRab','RRc'])]
q['logP']=np.log10(q.period); q['logPF']=q.logP+np.where(q.type=='RRc',0.127,0)
q['ogle_confirmed']=q.ogle_id.notna()
print('clean',len(q),q.type.value_counts().to_dict(),'OGLE-confirmed',q.ogle_confirmed.sum())
rows=[]
for tag,qq in [('ogle_confirmed',q[q.ogle_confirmed]),('all',q)]:
  for samp,sel,xcol in [('RRab',qq.type=='RRab','logP'),('RRc',qq.type=='RRc','logP'),('all_fundamentalized',np.ones(len(qq),bool),'logPF')]:
    s=qq[sel]
    for b,col in [('F146_1018','F146_mean')]+[(bb+'_1006',bb+'_mean_1006') for bb in B]:
        y=s[col].values.copy()
        if b!='F146_1006' and b.endswith('_1006'):
            ok=s[b[:4]+'_ampscale'].between(0.2,3.0).values&(s[b[:4]+'_n']>=15).values; y[~ok]=np.nan
        f,k=rfit(s[xcol].values,y); f.update(sample_set=tag,sample=samp,band=b); rows.append(f)
  W=qq.F146_mean_1006-0.760*(qq.F087_mean_1006-qq.F146_mean_1006); ok=qq.F087_ampscale.between(0.2,3)&(qq.F087_n>=15)
  f,k=rfit(qq.logPF.values[ok],W.values[ok]); f.update(sample_set=tag,sample='all_fundamentalized',band='W_F146_F087'); rows.append(f)
res=pd.DataFrame(rows)[['sample_set','sample','band','n','nclip','slope','slope_err','zp_at_logP0','zp_err','rms']]
pd.set_option('display.width',200); print(res[res['sample']!='RRc'].round(3).to_string())
res.to_csv('pl_fits_v2.csv',index=False); q.to_parquet('rrl_clean_v2.parquet')
