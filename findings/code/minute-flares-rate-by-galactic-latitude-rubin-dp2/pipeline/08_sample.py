import pandas as pd,numpy as np
z=pd.read_parquet('z7.parquet'); l=pd.read_parquet('lc.parquet'); l=l[l.i.isin(z.i)].sort_values(['i','mjd'])
# T=10,000 K blackbody flux ratios relative to g, by band centre
nu={b:2.998e14/w for b,w in dict(u=.368,g=.480,r=.622,i=.754,z=.869,y=.973).items()}; B=lambda n:n**3/(np.exp(4.799e-11*n/1e4)-1); K={b:B(n)/B(nu['g']) for b,n in nu.items()}; print({b:round(float(-2.5*np.log10(k)),2) for b,k in K.items()})
rows=[]
for i,q in l.groupby('i'):
    d=q[q.det&(q.rel>.5)&(q.flux>0)]; best=None
    for b,y in d.groupby('band'):
        if len(y)<3: continue
        k=y.flux.values.argmax(); p=y.iloc[k]; w=q[(q.band==b)]
        after=w[(w.mjd>p.mjd)]; 
        if len(after)<2: continue
        last=after[after.det].flux; fall=p.flux/max(after.up.iloc[-1],1)
        a=after[after.det&(after.flux>0)]
        mono=np.mean(np.diff(np.r_[p.flux,a.flux.values])<2*np.hypot(np.r_[p.err,a.err.values][1:],np.r_[p.err,a.err.values][:-1])) if len(a) else 0
        h=(a.mjd.values[a.flux.values<p.flux/2].min()-p.mjd)*1440 if (a.flux.values<p.flux/2).any() else np.nan
        x=(i,b,len(y),p.flux/p.err,-2.5*np.log10(p.flux/1000/K[b])+23.9,fall,mono,h,(y.mjd.max()-y.mjd.min())*1440,(p.mjd-y.mjd.min())*1440)
        if best is None or x[3]>best[3]: best=x
    if best: rows.append(best)
s=pd.DataFrame(rows,columns=['i','pb','npb','psnr','geq','fall','mono','thalf','dur','trise']).merge(z,on='i')
s=s[(s.fall>2)&(s.mono>.8)&(s.psnr>10)&(s.contrast>2)&(s.trise<s.dur*.6)&(s.dur<240)]; s['has_star']=s.cls.isin(['red','blue','unknown'])
print('flare sample',len(s)); print(s.groupby([pd.cut(s.b.abs(),[0,5,10,15,30,90]),'cls'],observed=True).size().unstack(fill_value=0)); print(s[['geq','thalf','dur','trise','psnr','npb']].describe().round(2))
print('r-i median by class',s.groupby('cls')[['ri','iz','G_bp_rp']].median().round(2).to_string()); s.to_parquet('flares.parquet')
