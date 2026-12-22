"""Matched bandpass ratios with local controls."""
import pandas as pd,numpy as np
from scipy.optimize import linear_sum_assignment
from pathlib import Path
def build_pairs(z):
    out=[];a=z.query('star==0').sort_values('wave')
    for d in range(1,7):
        for i,j in [(0,1),(0,2),(1,2)]:
            p=a[(a.d==d)&(a.passid==i)];q=a[(a.d==d)&(a.passid==j)]
            delta=np.abs(p.wave.values[:,None]-q.wave.values[None,:])/((p.bw.values[:,None]+q.bw.values[None,:])*.5)
            u,v=linear_sum_assignment(np.where(delta<.75,delta,100.))
            for x,y in zip(u,v):
                if delta[x,y]>.75: continue
                one=p.iloc[x];two=q.iloc[y]
                out.append(dict(d=d,i=i,j=j,file1=one.file,file2=two.file,day1=int(one.t_min),day2=int(two.t_min),wave1=one.wave,wave2=two.wave,wave=(one.wave+two.wave)/2,delta=delta[x,y]))
    return pd.DataFrame(out)
def differential(z,pairs,stars):
    out=[]
    for ix,row in pairs.iterrows():
        p=z[z.file==row.file1].set_index('star')
        q=z[z.file==row.file2].set_index('star')
        g=p.index.intersection(q.index)
        z1,z2=p.loc[g],q.loc[g]
        # Apply the same S/N cutoff to target and controls
        keep=(z1.flux>5*z1.stat)&(z2.flux>5*z2.stat)&(z1.alt>0)&(z2.alt>0)&(z1.bw>0)&(z2.bw>0)
        z1,z2=z1.loc[keep],z2.loc[keep]
        idx=z1.index
        dist=stars.loc[idx].r
        changes=-2.5*np.log10(z2.flux/z1.flux);alts=-2.5*np.log10(z2.alt/z1.alt)
        ok=(dist>30)&((z1.wave-z2.wave).abs()<1.25*(z1.bw+z2.bw)*.5)
        X=changes[ok].to_numpy();Y=alts[ok].to_numpy();I=idx[ok].to_numpy()
        for star in idx:
            other=I!=star
            n=other.sum()
            if n<5: continue
            med=np.median(X[other]);altmed=np.median(Y[other])
            out.append(dict(pair=ix,star=star,ctrl=bool(ok[star]),nc=n,diff=changes[star]-med,raw=changes[star],alt=alts[star]-altmed,field=med,scatter=np.median(abs(X[other]-med))*1.483,f1=z1.loc[star,'flux'],f2=z2.loc[star,'flux'],dx1=z1.loc[star,'x']%1,dy1=z1.loc[star,'y']%1,dx2=z2.loc[star,'x']%1,dy2=z2.loc[star,'y']%1))
    return pd.DataFrame(out).merge(pairs,left_on='pair',right_index=True)
def summary(t):
    rows=[]
    for (d,i,j),h in t.groupby(['d','i','j']):
        p=h.query('star==0')
        if len(p)<5:continue
        c=h[h.ctrl&h.pair.isin(p.pair)].groupby('star')['diff'].agg(['median','size'])
        c=c[(c['size']>=5)&(c['size']>=len(p)/2)]
        med=p['diff'].median()
        leave=np.array([p.loc[p[col]!=day,'diff'].median() for col in ['day1','day2'] for day in p[col].unique()])
        a,b=np.array_split(p['diff'].to_numpy(),2)
        rows.append(dict(d=d,i=i,j=j,n=len(p),start=p.wave.min(),end=p.wave.max(),days1=p.day1.nunique(),days2=p.day2.nunique(),change=med,flux_ratio=10**(-.4*med),raw=p.raw.median(),alt=p.alt.median(),same=sum(p['diff']*med>0),lo=np.min(leave),hi=np.max(leave),blue=np.median(a),red=np.median(b),nc=len(c),larger=(np.abs(c['median'])>=abs(med)).sum(),field_max=c['median'].abs().max(),field_mad=c['median'].abs().median(),strict=p[p.delta<=.5]['diff'].median()))
    return pd.DataFrame(rows)
def main():
    z=pd.read_csv('flux.csv');stars=pd.read_csv('stars.csv').set_index('star')
    p=build_pairs(z)
    p.to_csv('pairs.csv',index=False,float_format='%.7g')
    d=differential(z,p,stars)
    d.to_csv('changes.csv',index=False,float_format='%.7g')
    s=summary(d)
    s.to_csv('summary.csv',index=False,float_format='%.7g')
    print(s.round(3).to_string(index=False))
if __name__=='__main__':main()
