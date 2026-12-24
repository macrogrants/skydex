import pandas as pd,numpy as np
s=pd.read_parquet('flares.parquet').sort_values('psnr',ascending=False).reset_index(drop=True); l=pd.read_parquet('lc.parquet')
eye=[223,265,281,290,302,307,308,311,316,319,321,322,323,324,325,326,327,328,257,251,170,314,313,317]
R=[]
for n,x in s.iterrows():
    w=l[(l.i==x.i)&(l.band==x.pb)&l.det&(l.flux>0)].sort_values('mjd'); k=w.flux.values.argmax(); p=w.iloc[k]; a=w.iloc[k+1:]; a=a[(a.mjd-p.mjd)<.17]
    sig=((p.flux-a.flux)/np.hypot(p.err,a.err)).max() if len(a) else 0; ratio=(p.flux/a.flux).max() if len(a) else 1
    R.append((n,x.pb,x.b,x.cls,len(w),sig,ratio,x.thalf,x.dur,x.night,n in eye))
r=pd.DataFrame(R,columns='n pb b cls nd sig ratio thalf dur night eye'.split())
pd.set_option('display.width',200); print(r[r.eye].round(2).to_string())
r['ok']=(r.sig>4)&(r.ratio>1.5)&(r.pb!='y')
print('fail rule',(~r.ok).sum(),'fail rule not eye'); print(r[~r.ok&~r.eye].round(2).to_string()); print('eye but pass',r[r.eye&r.ok].round(2).to_string())
r.to_parquet('obj.parquet')
s['blat']=s.b.abs(); print('5-10 bin:',s[s.blat.between(5,10)].index.tolist()); print(s.groupby('pb').size())
