"""Re-evaluate changes at identical wavelengths by interpolation between spectra."""
import pandas as pd,numpy as np
from pathlib import Path
def interp(z,w):
    x=z.wave.to_numpy()
    j=np.searchsorted(x,w)
    if j==0 or j==len(x):return np.nan
    a,b=z.iloc[j-1],z.iloc[j]
    if b.wave-a.wave>1.65*(a.bw+b.bw)/2:return np.nan
    return np.interp(w,[a.wave,b.wave],[a.flux,b.flux])
def run():
    stars=pd.read_csv('stars.csv').set_index('star')
    z=pd.read_csv('flux.csv')
    z=z[(z.flux>5*z.stat)&(z.alt>0)&(z.bw>0)].sort_values('wave')
    data=[]
    for det in range(1,6):
        t=z[(z.d==det)]
        for i,j in [(0,1),(0,2),(1,2)]:
            for a,b in [(i,j),(j,i)]:
                vals=[]
                for star,v in t.groupby('star'):
                    if star!=0 and stars.loc[star,'r']<=30:continue
                    p=v[v.passid==a];q=v[v.passid==b]
                    for ref in p.itertuples():
                        test=interp(q,ref.wave)
                        if not np.isfinite(test):continue
                        diff=-2.5*np.log10(test/ref.flux)*(1 if a==i else -1)
                        vals.append(dict(star=star,file=ref.file,wave=ref.wave,change=diff))
                lines=pd.DataFrame(vals)
                ctr=lines[lines.star>0].groupby('file').change.agg(['size','median'])
                for row in lines[lines.star==0].itertuples():
                    if row.file not in ctr.index or ctr.loc[row.file,'size']<5:continue
                    data.append(dict(d=det,i=i,j=j,on=a,wave=row.wave,file=row.file,raw=row.change,change=row.change-ctr.loc[row.file,'median'],nc=ctr.loc[row.file,'size']))
    r=pd.DataFrame(data)
    r.to_csv('common.csv',index=False,float_format='%.8g')
    print(r.groupby(['d','i','j','on']).change.agg(['size','median']).round(3).to_string())
if __name__=='__main__':run()
