import os
import numpy as np, pandas as pd, warnings, sys, io, contextlib; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    from pl import rfit
rng=np.random.default_rng(1)
q=pd.read_parquet('rrl_clean_v2.parquet'); q=q[q.ogle_confirmed]
def fit(s,col,band=None):
    y=s[col].values.copy()
    if band: ok=s[band+'_ampscale'].between(0.2,3).values&(s[band+'_n']>=15).values; y[~ok]=np.nan
    f,_=rfit(s.logPF.values,y); return f
out=[]
# 1 shuffled-period null
for col,b in [('F146_mean',None),('F213_mean_1006','F213'),('F087_mean_1006','F087')]:
    real=fit(q,col,b); sl=[]
    for i in range(500):
        s=q.copy(); s['logPF']=rng.permutation(s.logPF.values); sl.append(fit(s,col,b)['slope'])
    sl=np.array(sl); out.append(('shuffle',col,real['slope'],np.mean(sl),np.std(sl),np.mean(np.abs(sl)>=abs(real['slope']))))
    print('SHUFFLE',col,'real %.3f  null mean %.3f sd %.3f  p=%.4f'%(real['slope'],sl.mean(),sl.std(),np.mean(np.abs(sl)>=abs(real['slope']))))
# 2 split halves
det=q.detector.astype(str).str.extract(r'(\d+)')[0].astype(int)
for name,m in [('WFI01-09',det<=9),('WFI10-18',det>=10),('RA<median',q.ra<q.ra.median()),('RA>=median',q.ra>=q.ra.median()),('RRab only',q.type=='RRab'),('RRc only',q.type=='RRc')]:
    s=q[m.values]
    r=[fit(s,c,b) for c,b in [('F146_mean',None),('F213_mean_1006','F213'),('F087_mean_1006','F087')]]
    print('SPLIT %-10s n=%3d  F146 %.2f±%.2f  F213 %.2f±%.2f  F087 %.2f±%.2f'%(name,len(s),r[0]['slope'],r[0]['slope_err'],r[1]['slope'],r[1]['slope_err'],r[2]['slope'],r[2]['slope_err']))
# 3 cut sensitivity on the parent table
R=pd.read_parquet('rrl_fit_ogle.parquet'); R=R[R.ogle_id.notna()&R.ogle_type.isin(['RRab','RRc'])].copy()
R['logPF']=np.log10(R.period)+np.where(R.ogle_type=='RRc',0.127,0)
base=dict(mag=(18.9,20.3),off=(-0.12,0.05),rms=0.045,amps=(0.7,1.4),amp=0.08)
vars_=[('baseline',{}),('rms<0.035',dict(rms=0.035)),('rms<0.06',dict(rms=0.06)),('amp>0.05',dict(amp=0.05)),('amp>0.12',dict(amp=0.12)),
 ('mag 18.7-20.5',dict(mag=(18.7,20.5))),('mag 19.0-20.1',dict(mag=(19.0,20.1))),('offset ±0.15',dict(off=(-0.15,0.15))),('ampscale 0.5-2',dict(amps=(0.5,2.0))),('no cuts but P',dict(mag=(0,99),off=(-9,9),rms=9,amps=(-9,99),amp=0))]
for name,v in vars_:
    c=dict(base,**v)
    m=R.period.between(0.2,0.95)&R.F146_mean.between(*c['mag'])&R.f146_1006_offset.between(*c['off'])&(R.rms<c['rms'])&R.F146_ampscale.between(*c['amps'])&(R.amp_f146>c['amp'])
    s=R[m]; r=[fit(s,cc,b) for cc,b in [('F146_mean',None),('F213_mean_1006','F213'),('F087_mean_1006','F087')]]
    print('CUTS %-14s n=%3d  F146 %.2f±%.2f rms %.3f  F213 %.2f±%.2f  F087 %.2f±%.2f'%(name,len(s),r[0]['slope'],r[0]['slope_err'],r[0]['rms'],r[1]['slope'],r[1]['slope_err'],r[2]['slope'],r[2]['slope_err']))
# 4 F213 RRab only (to compare with Fung) 
s=q[q.type=='RRab']; s=s.assign(logPF=np.log10(s.period)); f=fit(s,'F213_mean_1006','F213'); print('RRab F213 (logP) %.3f±%.3f rms %.3f n=%d'%(f['slope'],f['slope_err'],f['rms'],f['n']))
s=q[q.type=='RRc']; s=s.assign(logPF=np.log10(s.period)); f=fit(s,'F213_mean_1006','F213'); print('RRc F213 (logP) %.3f±%.3f rms %.3f n=%d'%(f['slope'],f['slope_err'],f['rms'],f['n']))
